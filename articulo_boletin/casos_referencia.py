"""Problemas de referencia para elegir el integrador (sección 3 del artículo).

Tres problemas de valor inicial, del más sencillo al más exigente:

    P1  tiro vertical con gravedad                    (solución exacta)
    P2  tiro parabólico con arrastre lineal           (solución exacta)
    P3  tiro parabólico con arrastre cuadrático       (sin solución elemental: referencia
                                                       numérica de alta precisión)

Para cada uno se corren las 40 configuraciones del artículo:

    Euler y RK4 (propios del simulador), paso fijo, 6 valores de dt      2 x 6 = 12
    DOPRI5, DOP853, BDF, LSODA (SciPy), paso máximo, 6 valores de dt     4 x 6 = 24
    DOPRI5, DOP853, BDF, LSODA (SciPy), paso libre                             4

y, aparte, un barrido de tolerancias de los cuatro adaptativos en paso libre.

El error se mide igual para todos: en los mismos instantes t_j = 1, 2, ..., T segundos.
Los métodos de paso fijo tienen nodos en esos instantes; los adaptativos se evalúan ahí
con su salida densa. El error de posición es la raíz del promedio de los cuadrados de la
distancia a la referencia en esos instantes; el de velocidad, lo mismo con la velocidad.

Uso (desde la raíz del repositorio):   python -m articulo_boletin.casos_referencia
"""
import os
import sys
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, RAIZ)
from Paquetes.PaqueteEDOs.metodos import clave_scipy, resolver  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
TABLAS = os.path.join(AQUI, "tablas")

# ---------------------------------------------------------------- parámetros declarados
G = 9.81                       # m/s^2
M = 1.0                        # kg
V0 = 50.0                      # m/s (cada componente)
K_LINEAL = 0.1                 # kg/s
K_CUADRATICO = 0.01            # kg/m
DT_VALS = [0.01, 0.02, 0.05, 0.1, 0.2, 0.5]
FIJOS = ["Euler", "RK4"]
ADAPTATIVOS = ["DOPRI5", "DOP853", "BDF", "LSODA"]
RTOL, ATOL = 1e-3, 1e-6        # tolerancias por defecto de solve_ivp (las de las 40 configuraciones)
TOLERANCIAS = [(1e-3, 1e-6), (1e-6, 1e-9), (1e-9, 1e-12)]   # barrido en paso libre
PISO = 1e-11                   # m; por debajo de esto el error es redondeo


# ---------------------------------------------------------------- los tres problemas
def f1(t, u):                                   # u = (z, v)
    return np.array([u[1], -G])


def exacta1(t):
    t = np.asarray(t, dtype=float)
    return np.array([V0 * t - 0.5 * G * t**2, V0 - G * t])


def f2(t, u):                                   # u = (x, z, vx, vz)
    a = K_LINEAL / M
    return np.array([u[2], u[3], -a * u[2], -G - a * u[3]])


def exacta2(t):
    t = np.asarray(t, dtype=float)
    a = K_LINEAL / M
    e = np.exp(-a * t)
    vt = G / a
    return np.array([V0 / a * (1 - e), ((V0 + vt) * (1 - e) - G * t) / a, V0 * e, (V0 + vt) * e - vt])


def f3(t, u):                                   # u = (x, z, vx, vz)
    a = K_CUADRATICO / M
    v = np.hypot(u[2], u[3])
    return np.array([u[2], u[3], -a * v * u[2], -G - a * v * u[3]])


def referencia_numerica(f, u0, T, metodo="DOP853", tol=1e-13):
    sol = solve_ivp(f, (0.0, T), u0, method=clave_scipy(metodo), rtol=tol, atol=tol, dense_output=True)
    return sol.sol


PROBLEMAS = {
    "P1": dict(nombre="Tiro vertical con gravedad", f=f1, u0=[0.0, V0], T=10, pos=[0], vel=[1]),
    "P2": dict(nombre="Tiro parabólico con arrastre lineal", f=f2, u0=[0.0, 0.0, V0, V0], T=8, pos=[0, 1], vel=[2, 3]),
    "P3": dict(nombre="Tiro parabólico con arrastre cuadrático", f=f3, u0=[0.0, 0.0, V0, V0], T=6, pos=[0, 1], vel=[2, 3]),
}


def referencia(clave):
    p = PROBLEMAS[clave]
    if clave == "P1":
        return exacta1
    if clave == "P2":
        return exacta2
    return referencia_numerica(p["f"], p["u0"], p["T"])


# ---------------------------------------------------------------- medición del error
def energia(p, u):
    """Energía mecánica (cinética más potencial) del estado u; la altura es la última coordenada de posición."""
    u = np.asarray(u, dtype=float)
    return 0.5 * M * np.sum(u[p["vel"]] ** 2, axis=0) + M * G * u[p["pos"][-1]]


def errores(p, ref, t, u):
    """Errores en los instantes t (u tiene forma (dim, n)).

    Devuelve el error RMS de posición, el error RMS de velocidad y el error de la energía
    mecánica en el último instante, relativo a la energía inicial.
    """
    r = np.asarray(ref(t))
    d_pos = np.linalg.norm(u[p["pos"]] - r[p["pos"]], axis=0)
    d_vel = np.linalg.norm(u[p["vel"]] - r[p["vel"]], axis=0)
    e_energia = abs(energia(p, u[:, -1]) - energia(p, r[:, -1])) / energia(p, np.array(p["u0"]))
    return float(np.sqrt(np.mean(d_pos**2))), float(np.sqrt(np.mean(d_vel**2))), float(e_energia)


def correr_fijo(nombre, p, ref, dt, malla):
    sol = resolver(nombre, p["f"], (0.0, p["T"]), p["u0"], dt=dt, repeticiones=5)
    idx = [int(np.argmin(np.abs(sol.t - tj))) for tj in malla]
    assert np.allclose(sol.t[idx], malla, atol=1e-9), "los nodos no caen en la malla común"
    with np.errstate(all="ignore"):
        e_pos, e_vel, e_en = errores(p, ref, malla, sol.y[:, idx])
    return dict(pasos=sol.pasos, nfev=sol.nfev, tiempo_ms=sol.tiempo * 1e3, error_pos=e_pos, error_vel=e_vel, error_energia=e_en)


def correr_scipy(nombre, p, ref, malla, paso_max=np.inf, rtol=RTOL, atol=ATOL):
    cuenta = [0]

    def f(t, u):
        cuenta[0] += 1
        return p["f"](t, u)

    sol = solve_ivp(f, (0.0, p["T"]), p["u0"], method=clave_scipy(nombre), max_step=paso_max, rtol=rtol, atol=atol, dense_output=True)
    if sol.status != 0:
        raise RuntimeError(f"{nombre}: {sol.message}")
    nfev = cuenta[0]
    e_pos, e_vel, e_en = errores(p, ref, malla, sol.sol(malla))
    mejor = np.inf                      # tiempo de cómputo: el menor de 5 corridas sin salida densa
    for _ in range(5):
        inicio = perf_counter()
        solve_ivp(p["f"], (0.0, p["T"]), p["u0"], method=clave_scipy(nombre), max_step=paso_max, rtol=rtol, atol=atol)
        mejor = min(mejor, perf_counter() - inicio)
    return dict(pasos=len(sol.t) - 1, nfev=nfev, tiempo_ms=mejor * 1e3, error_pos=e_pos, error_vel=e_vel, error_energia=e_en)


def experimento():
    filas = []
    for clave, p in PROBLEMAS.items():
        ref = referencia(clave)
        malla = np.arange(1, p["T"] + 1, dtype=float)
        for nombre in FIJOS:
            for dt in DT_VALS:
                filas.append(dict(problema=clave, metodo=nombre, modo="paso fijo", dt=dt, rtol=np.nan,
                                  **correr_fijo(nombre, p, ref, dt, malla)))
        for nombre in ADAPTATIVOS:
            for dt in DT_VALS:
                filas.append(dict(problema=clave, metodo=nombre, modo="paso máximo", dt=dt, rtol=RTOL,
                                  **correr_scipy(nombre, p, ref, malla, paso_max=dt)))
            filas.append(dict(problema=clave, metodo=nombre, modo="paso libre", dt=np.nan, rtol=RTOL,
                              **correr_scipy(nombre, p, ref, malla)))
            for rtol, atol in TOLERANCIAS[1:]:
                filas.append(dict(problema=clave, metodo=nombre, modo="barrido de tolerancia", dt=np.nan, rtol=rtol,
                                  **correr_scipy(nombre, p, ref, malla, rtol=rtol, atol=atol)))
    return pd.DataFrame(filas)


def orden_observado(dts, errs):
    """Pendiente de log(error) contra log(dt), solo con los puntos por encima del redondeo."""
    dts, errs = np.asarray(dts, float), np.asarray(errs, float)
    ok = np.isfinite(errs) & (errs > 5 * PISO)
    if ok.sum() < 2:
        return np.nan
    return float(np.polyfit(np.log(dts[ok]), np.log(errs[ok]), 1)[0])


def tabla_ordenes(df):
    filas = []
    for (clave, nombre), sub in df[df["modo"].isin(["paso fijo", "paso máximo"])].groupby(["problema", "metodo"], sort=False):
        sub = sub.sort_values("dt")
        filas.append(dict(problema=clave, metodo=nombre, orden_observado=orden_observado(sub["dt"], sub["error_pos"])))
    return pd.DataFrame(filas)


def comprobar_referencia():
    """Cuánto vale el error de la referencia numérica de P3.

    (a) Dos integradores distintos (DOP853 y Radau) con tolerancia estricta deben coincidir.
    (b) El mismo procedimiento, aplicado al tiro VERTICAL con arrastre cuadrático, que sí
        tiene solución cerrada (tangente en el ascenso, tangente hiperbólica en la caída),
        debe reproducirla.
    """
    p = PROBLEMAS["P3"]
    malla = np.arange(1, p["T"] + 1, dtype=float)
    a = referencia_numerica(p["f"], p["u0"], p["T"])(malla)
    b = referencia_numerica(p["f"], p["u0"], p["T"], metodo="Radau", tol=1e-12)(malla)
    dif = float(np.max(np.linalg.norm(a[:2] - b[:2], axis=0)))

    k, vt = K_CUADRATICO / M, np.sqrt(G * M / K_CUADRATICO)
    t_ap = vt / G * np.arctan(V0 / vt)
    z_ap = vt**2 / (2 * G) * np.log(1 + (V0 / vt) ** 2)

    def cerrada(t):
        t = np.asarray(t, float)
        sube = vt**2 / G * np.log(np.cos(np.arctan(V0 / vt) - G * np.minimum(t, t_ap) / vt) / np.cos(np.arctan(V0 / vt)))
        baja = z_ap - vt**2 / G * np.log(np.cosh(G * np.maximum(t - t_ap, 0) / vt))
        return np.where(t <= t_ap, sube, baja)

    def f_vertical(t, u):
        return np.array([u[1], -G - k * abs(u[1]) * u[1]])

    num = referencia_numerica(f_vertical, [0.0, V0], 6)(malla)[0]
    return dif, float(np.max(np.abs(num - cerrada(malla))))


if __name__ == "__main__":
    os.makedirs(TABLAS, exist_ok=True)
    df = experimento()
    df.to_csv(os.path.join(TABLAS, "casos_referencia.csv"), index=False)
    ordenes = tabla_ordenes(df)
    ordenes.to_csv(os.path.join(TABLAS, "ordenes_observados.csv"), index=False)
    dif, cerr = comprobar_referencia()
    with open(os.path.join(TABLAS, "comprobacion_referencia.txt"), "w", encoding="utf-8") as f:
        f.write(f"P3: diferencia maxima entre las referencias DOP853 (1e-13) y Radau (1e-12): {dif:.3e} m\n")
        f.write(f"Tiro vertical con arrastre cuadratico: referencia numerica contra solucion cerrada: {cerr:.3e} m\n")
    pd.set_option("display.width", 200)
    print(ordenes.pivot(index="metodo", columns="problema", values="orden_observado").round(2))
    print(f"referencia P3: DOP853 vs Radau {dif:.2e} m; vertical vs cerrada {cerr:.2e} m")
