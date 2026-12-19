"""Datos reales para el video: corre el simulador y guarda lo que las escenas dibujan.

    video/.venv/bin/python video/datos.py        (desde la raíz del repositorio)

Escribe video/datos/datos.json. Todo sale del código del repositorio con sus valores por
omisión (Xitle II, condiciones del 22 de junio de 2024, Dormand-Prince 5(4), semilla 2024)
y de las tablas de articulo_boletin/tablas/.
"""
import contextlib
import io
import json
import os
import sys

import numpy as np
import pandas as pd

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, RAIZ)
SALIDA = os.path.join(RAIZ, "video", "datos")

from Paquetes.PaqueteFisica.atmosfera import atmosfera  # noqa: E402
from Simulador.GUI import backend  # noqa: E402


def lista(a, n=4):
    return [round(float(v), n) for v in np.asarray(a, dtype=float)]


def volar(**cambios):
    params = dict(backend.PARAMS_XITLE, wind_seed=2024)
    params.update(cambios)
    with contextlib.redirect_stdout(io.StringIO()):
        return backend.ejecutar_simulacion(params, backend.RUTAS_XITLE)


def muestrear(df, columnas, paso):
    t = np.arange(0.0, df["t"].iloc[-1], paso)
    t = np.append(t, df["t"].iloc[-1])
    return {"t": lista(t, 3), **{c: lista(np.interp(t, df["t"], df[c])) for c in columnas}}


def escalares(resumen):
    return {k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
            for k, v in resumen.items() if isinstance(v, (int, float, np.floating, str, type(None)))}


def main():
    os.makedirs(SALIDA, exist_ok=True)
    d = {}

    # --- Vuelo libre
    df, r = volar()
    d["libre"] = muestrear(df, ["x", "y", "z", "vx", "vz", "theta", "velocidad", "aceleracion", "masa", "CG", "CP",
                                "margen", "mach", "cd", "alpha", "empuje", "arrastre", "normal", "viento"], 0.05)
    d["libre"]["resumen"] = escalares(r)
    d["libre"]["t_meco"] = 21.62

    # --- Cargas y resistencia (del mismo vuelo)
    env = r["cargas"]
    d["cargas"] = {
        "s": lista(env["s"]),
        "compresion": lista(env["compresion_max"], 1), "cortante": lista(env["cortante_max"], 2),
        "momento": lista(env["momento_max"], 2),
        "cortante_rafaga": lista(env["con_rafaga"]["cortante_max"], 2),
        "momento_rafaga": lista(env["con_rafaga"]["momento_max"], 2),
        "maximos": env["maximos"], "maximos_rafaga": env["con_rafaga"]["maximos"],
        "secciones": [[n, float(a), float(b)] for n, a, b in env["secciones"]],
    }
    res = r["resistencia"]
    d["resistencia"] = {
        "fuselaje": [{k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in f.items()}
                     for f in res["fuselaje"]],
        "flameo": {k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in res["flameo"].items()},
    }

    # --- Recuperación en dos etapas y solo drogue
    df2, r2 = volar(recovery=backend.RECUPERACION[2])
    d["dos_etapas"] = muestrear(df2, ["x", "z", "velocidad", "fuerza_paracaidas", "vz"], 0.1)
    d["dos_etapas"]["resumen"] = escalares(r2)
    # apertura del principal con detalle
    tp = r2["t_principal"]
    cerca = df2[(df2["t"] > tp - 0.5) & (df2["t"] < tp + 2.0)]
    d["apertura"] = {"t": lista(cerca["t"] - tp, 3), "fuerza": lista(cerca["fuerza_paracaidas"], 1),
                     "velocidad": lista(cerca["velocidad"], 2)}
    _, r2i = volar(recovery=backend.RECUPERACION[2], main_fill=0)
    d["apertura"]["instantanea"] = escalares(r2i)

    # --- Estabilidad por componente
    with contextlib.redirect_stdout(io.StringIO()):
        est = backend.analizar_estabilidad(dict(backend.PARAMS_XITLE), backend.RUTAS_XITLE)
    d["estabilidad"] = json.loads(json.dumps(est, default=lambda o: float(o) if isinstance(o, np.floating) else str(o)))

    # --- Tablas del motor y de arrastre
    empuje = pd.read_csv(backend.RUTAS_XITLE["thrust"])
    d["empuje"] = {"t": lista(empuje["time"], 3), "T": lista(empuje["thrust"], 1)}
    masa = pd.read_csv(backend.RUTAS_XITLE["mass"])
    d["masa_motor"] = {"t": lista(masa["Time (s)"], 3), "oxi": lista(masa["Oxidizer Mass (kg)"], 3),
                       "grano": lista(masa["Fuel Mass (kg)"], 3)}
    curvas = pd.read_csv(os.path.join(RAIZ, "articulo_boletin", "tablas", "arrastre_curvas.csv"))
    d["cd"] = {"mach": lista(curvas["mach"], 3), "simulador": lista(curvas["cd_simulador"], 4),
               "openrocket": lista(curvas["cd_openrocket"], 4)}

    # --- Atmósfera: estándar al nivel del mar y la del día en el sitio
    z = np.linspace(0, 9000, 91)
    estandar, dia = atmosfera(), backend.crear_atmosfera(dict(backend.PARAMS_XITLE))
    d["atmosfera"] = {
        "z": lista(z, 0),
        "rho_estandar_sitio": lista([estandar.calc_propiedades(h + 1395.0)[1] for h in z]),
        "rho_estandar_mar": lista([estandar.calc_propiedades(h)[1] for h in z]),
        "rho_dia": lista([dia.calc_propiedades(h)[1] for h in z]),
        "T_dia": lista([dia.calc_propiedades(h)[0] for h in z], 2),
        "cs_dia": lista([dia.calc_propiedades(h)[3] for h in z], 2),
    }

    # --- Viento: perfil del día y una serie con ráfagas
    with contextlib.redirect_stdout(io.StringIO()):
        viento = backend.crear_viento(dict(backend.PARAMS_XITLE, wind_seed=2024))
    viento.reiniciar_rafagas()
    tv = np.arange(0, 40.01, 0.1)
    d["viento"] = {"t": lista(tv, 2), "rapidez": lista([np.linalg.norm(viento.vector_en(t, 500.0)) for t in tv], 3)}
    con = json.load(open(os.path.join(RAIZ, "Archivos", "DatosVuelo", "condiciones_2024-06-22.json"), encoding="utf-8"))
    d["viento"]["niveles"] = [[n["altitud_msnm"] - 1395, n["rapidez_ms"], n["direccion_desde_grados"]] for n in con["viento"]["niveles"]]

    # --- Vuelo medido, simulación y OpenRocket (artículo)
    tablas = os.path.join(RAIZ, "articulo_boletin", "tablas")
    for clave, archivo in (("medido", "vuelo_medido.csv"), ("simulado_halas", "trayectoria_simulada.csv"),
                           ("openrocket", "trayectoria_openrocket.csv")):
        t = pd.read_csv(os.path.join(tablas, archivo))
        if len(t) > 900:
            t = t.iloc[::max(1, len(t) // 800)]
        d[clave] = {c: lista(t[c], 3) for c in ("t", "z", "vz", "dist") if c in t.columns}
    d["validacion"] = pd.read_csv(os.path.join(tablas, "validacion_magnitudes.csv"), index_col=0).to_dict()
    d["arrastre_vuelo"] = pd.read_csv(os.path.join(tablas, "arrastre_vuelo.csv")).to_dict(orient="records")

    # --- Integradores en el vuelo completo y autovalores
    rig = pd.read_csv(os.path.join(tablas, "rigidez_integradores.csv"))
    d["rigidez"] = rig[["metodo", "modo", "rtol", "pasos", "evaluaciones", "error_rms_m"]].replace({np.nan: None}).to_dict(orient="records")
    auto = pd.read_csv(os.path.join(tablas, "rigidez_autovalores.csv"))
    d["autovalores"] = {"t": lista(auto["t"], 2), "modulo": lista(auto["modulo_max"], 3)}
    d["decision"] = pd.read_csv(os.path.join(tablas, "decision.csv"), index_col=0).to_dict()

    with open(os.path.join(SALIDA, "datos.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    r_ = d["libre"]["resumen"]
    print("apogeo", r_["apogeo"], "t_apogeo", r_["t_apogeo"], "vel_max", r_["vel_max"], "mach", r_["mach_max"],
          "t_imp", r_["t_impacto"], "dist", r_["distancia"])
    print({k: v for k, v in d["libre"]["resumen"].items() if not isinstance(v, str)})
    print("dos etapas", {k: v for k, v in d["dos_etapas"]["resumen"].items() if "principal" in k or "drogue" in k or k in ("t_impacto", "vel_impacto")})
    print("instantanea", d["apertura"]["instantanea"].get("fuerza_apertura_principal"))
    print("flameo", d["resistencia"]["flameo"])
    print("maximos", d["cargas"]["maximos"], d["cargas"]["maximos_rafaga"])
    print("estabilidad", {k: v for k, v in d["estabilidad"].items() if k != "filas"}, d["estabilidad"]["filas"][:2])
    print("autovalor max", max(d["autovalores"]["modulo"]))


if __name__ == "__main__":
    main()
