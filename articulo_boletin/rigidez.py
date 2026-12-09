"""¿Es rígido el modelo completo de vuelo? (sección 3 del artículo)

Los problemas de referencia no bastan para descartar rigidez en el vuelo completo, así
que aquí se prueba directamente sobre el vuelo del Xitle II, de tres maneras:

    1. Autovalores del jacobiano de las ecuaciones a lo largo de la trayectoria. Dan las
       escalas de tiempo del modelo y el paso máximo que tolera un método explícito por
       estabilidad; se compara con el paso que el método elige por precisión.
    2. El mismo vuelo con métodos explícitos (DOP853 y DOPRI5, que en SciPy es "RK45"), con el implícito BDF y con
       LSODA, para seis tolerancias: pasos, evaluaciones de las derivadas, tiempo de
       cómputo y diferencia con una solución de referencia (trabajo contra precisión).
       El paso se deja al control de error, con un tope amplio de 1 s. (El tope hace
       falta: en t = 0 el cohete está quieto en el riel y las derivadas valen cero; sin
       tope, LSODA da un paso de 100 s y se salta el encendido del motor.) Se incluyen
       también Euler y RK4 de paso fijo y la configuración con paso máximo de 0.01 s.
    3. LSODA elige en cada paso entre su método no rígido (Adams) y el rígido (BDF): se
       cuenta cuántos pasos da con cada uno.

Uso (desde la raíz del repositorio):   python -m articulo_boletin.rigidez
"""
import contextlib
import io
import json
import os
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.integrate import LSODA

from articulo_boletin.vuelo_xitle import AQUI, _reiniciar, crear_vuelo, integrar

TABLAS = os.path.join(AQUI, "tablas")
TOLERANCIAS = [(10.0 ** -k, 10.0 ** -(k + 3)) for k in range(3, 9)]     # (rtol, atol), de 1e-3 a 1e-8
TOPE = 1.0                      # s: paso máximo de las corridas con paso controlado por el error
MALLA = np.arange(0.5, 80.01, 0.5)   # instantes comunes para medir el error de posición (s)
PASOS_FIJOS = {"RK4": (0.1, 0.05, 0.02, 0.01), "Euler": (0.05, 0.02, 0.01, 0.005)}
METODOS = ["DOP853", "DOPRI5", "LSODA", "BDF"]


def resumen_vuelo(sol):
    """Apogeo, instante del apogeo, instante del impacto y distancia horizontal en el impacto."""
    z = sol.y[2]
    i = int(np.argmax(z))
    if getattr(sol, "sol", None) is not None:   # apogeo sobre la salida densa, no solo en los nodos
        a, b = sol.t[max(i - 1, 0)], sol.t[min(i + 1, len(sol.t) - 1)]
        tt = np.linspace(a, b, 2001)
        zz = sol.sol(tt)[2]
        k = int(np.argmax(zz))
        apogeo, t_ap = float(zz[k]), float(tt[k])
    else:
        apogeo, t_ap = float(z[i]), float(sol.t[i])
    return dict(apogeo=apogeo, t_apogeo=t_ap, t_impacto=float(sol.t[-1]), dist_impacto=float(np.hypot(sol.y[0, -1], sol.y[1, -1])))


def posiciones(sol):
    """Posición (x, y, z) en los instantes de MALLA: con la salida densa, o con los nodos si es paso fijo."""
    if getattr(sol, "sol", None) is not None:
        return sol.sol(MALLA)[:3]
    idx = [int(np.argmin(np.abs(sol.t - tj))) for tj in MALLA]
    assert np.allclose(sol.t[idx], MALLA, atol=1e-6), "los nodos no caen en la malla común"
    return sol.y[:3, idx]


def error_rms(sol, ref):
    """Raíz del promedio de los cuadrados de la distancia a la referencia en los instantes de MALLA (m)."""
    d = np.linalg.norm(posiciones(sol) - ref.sol(MALLA)[:3], axis=0)
    return float(np.sqrt(np.mean(d ** 2)))


def jacobiano(vuelo, t, y):
    """Jacobiano de las derivadas por diferencias centradas."""
    n = len(y)
    J = np.zeros((n, n))
    for j in range(n):
        h = 1e-6 * max(1.0, abs(y[j]))
        mas, menos = y.copy(), y.copy()
        mas[j] += h
        menos[j] -= h
        J[:, j] = (vuelo.fun_derivs(t, mas) - vuelo.fun_derivs(t, menos)) / (2 * h)
    return J


def autovalores(vuelo, ref, dt=0.25):
    """Autovalores del jacobiano cada dt segundos, del final del riel al impacto."""
    filas = []
    t_riel = next(t for t, y in zip(ref.t, ref.y.T) if not vuelo.en_riel(y[:3]))
    for t in np.arange(np.ceil((t_riel + 0.05) / dt) * dt, ref.t[-1], dt):
        lam = np.linalg.eigvals(jacobiano(vuelo, t, ref.sol(t)))
        rapido = lam[np.argmax(np.abs(lam))]
        filas.append(dict(t=t, modulo_max=float(np.abs(rapido)), real_del_mas_rapido=float(rapido.real),
                          imag_del_mas_rapido=float(abs(rapido.imag)), real_mas_negativa=float(lam.real.min())))
    return pd.DataFrame(filas)


class _Corrida:
    """Resultado de una corrida de paso fijo, con los mismos campos que usa resumen_vuelo."""


def paso_fijo(vuelo, estado0, dt, nombre="RK4", t_max=200.0):
    """Vuelo con un método de paso fijo del simulador (Euler o RK4)."""
    clave, etapas = {"RK4": ("RungeKutta4", 4), "Euler": ("Euler", 1)}[nombre]
    inicio = perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        salida = vuelo.simular_vuelo(estado0, t_max, dt, dt, clave)
    c = _Corrida()
    c.segundos = perf_counter() - inicio
    c.t, c.y, c.sol = np.array(salida[0]), np.array(salida[1]).T, None
    c.evaluaciones = etapas * vuelo.pasos
    return c


def lsoda_modos(vuelo, estado0, rtol, atol, t_max=200.0):
    """Pasos que da LSODA con su método no rígido (Adams) y con el rígido (BDF)."""
    _reiniciar(vuelo)
    with contextlib.redirect_stdout(io.StringIO()):
        solver = LSODA(vuelo.fun_derivs, 0.0, estado0, t_max, rtol=rtol, atol=atol, first_step=0.01, max_step=TOPE)
        adams = bdf = 0
        while solver.status == "running":
            solver.step()
            if solver._lsoda_solver._integrator.iwork[18] == 2:
                bdf += 1
            else:
                adams += 1
            if solver.t > 1 and solver.y[2] < 0:
                break
    return adams, bdf


if __name__ == "__main__":
    with open(os.path.join(TABLAS, "validacion_resumen.json"), encoding="utf-8") as f:
        elevacion = json.load(f)["elevacion"]
    vuelo, estado0 = crear_vuelo(elevacion)

    # Referencia: DOP853 con tolerancia muy estricta y paso máximo pequeño
    ref = integrar(vuelo, estado0, metodo="DOP853", rtol=1e-10, atol=1e-10, paso_max=0.005, densa=True)
    r = resumen_vuelo(ref)
    ref2 = integrar(vuelo, estado0, metodo="DOP853", rtol=1e-8, atol=1e-8, paso_max=0.01, densa=True)
    r2 = resumen_vuelo(ref2)
    print(f"referencia: apogeo {r['apogeo']:.4f} m, impacto a los {r['t_impacto']:.4f} s; "
          f"con otra tolerancia y otro paso cambia {abs(r['apogeo'] - r2['apogeo']):.1e} m y {abs(r['t_impacto'] - r2['t_impacto']):.1e} s")

    # 1. Autovalores
    lam = autovalores(vuelo, ref)
    lam.to_csv(os.path.join(TABLAS, "rigidez_autovalores.csv"), index=False)
    k = lam["modulo_max"].idxmax()
    print(f"autovalor de mayor módulo: {lam['modulo_max'][k]:.2f} 1/s a los {lam['t'][k]:.1f} s "
          f"(parte real {lam['real_del_mas_rapido'][k]:.3f}, imaginaria {lam['imag_del_mas_rapido'][k]:.2f}); "
          f"parte real más negativa de todo el vuelo: {lam['real_mas_negativa'].min():.3f} 1/s")

    # 2. Métodos explícitos e implícitos sobre el mismo vuelo
    filas = []

    def anotar(nombre, modo, rtol, sol):
        m = resumen_vuelo(sol)
        filas.append(dict(metodo=nombre, modo=modo, rtol=rtol, pasos=len(sol.t) - 1, evaluaciones=sol.evaluaciones,
                          jacobianos=int(getattr(sol, "njev", 0) or 0), segundos=round(sol.segundos, 2),
                          paso_medio=float(sol.t[-1] / (len(sol.t) - 1)), paso_maximo=float(np.max(np.diff(sol.t))),
                          error_rms_m=error_rms(sol, ref),
                          error_apogeo_m=abs(m["apogeo"] - r["apogeo"]), error_t_impacto_s=abs(m["t_impacto"] - r["t_impacto"]),
                          error_dist_impacto_m=abs(m["dist_impacto"] - r["dist_impacto"])))

    for nombre in ("DOP853", "DOPRI5"):
        anotar(nombre, "paso máximo 0.01 s", 1e-3, integrar(vuelo, estado0, metodo=nombre, rtol=1e-3, atol=1e-6, paso_max=0.01, densa=True))
    for nombre, pasos in PASOS_FIJOS.items():
        for dt in pasos:
            anotar(nombre, f"paso fijo {dt:g} s", np.nan, paso_fijo(vuelo, estado0, dt, nombre))
    fallas = []
    for nombre in METODOS:
        for rtol, atol in TOLERANCIAS:
            try:
                anotar(nombre, f"paso máximo {TOPE:g} s", rtol, integrar(vuelo, estado0, metodo=nombre, rtol=rtol, atol=atol, paso_max=TOPE, densa=True))
            except Exception as error:      # el método no pudo terminar el vuelo con esa tolerancia
                fallas.append(dict(metodo=nombre, rtol=rtol, error=type(error).__name__))
                filas.append(dict(metodo=nombre, modo=f"paso máximo {TOPE:g} s: no terminó", rtol=rtol))
    tabla = pd.DataFrame(filas)
    tabla.to_csv(os.path.join(TABLAS, "rigidez_integradores.csv"), index=False)

    # 3. LSODA: pasos con Adams y con BDF
    modos = {f"{rtol:g}": lsoda_modos(vuelo, estado0, rtol, atol) for rtol, atol in (TOLERANCIAS[0], TOLERANCIAS[3])}
    with open(os.path.join(TABLAS, "rigidez_lsoda.json"), "w", encoding="utf-8") as f:
        json.dump({k: dict(pasos_adams=a, pasos_bdf=b) for k, (a, b) in modos.items()}, f, indent=2)

    pd.set_option("display.width", 250)
    print(tabla.to_string(index=False, float_format=lambda v: f"{v:.3g}"))
    print("LSODA (pasos con Adams, pasos con BDF):", modos)
    print("corridas que no terminaron:", fallas)
