"""Vuelo del Xitle II (22 de junio de 2024): datos medidos, condiciones del día y simulación.

Funciones comunes de validacion.py y rigidez.py.

    medido()             trayectoria del rastreador GPS, con el tiempo contado desde el despegue
    leer_halas(ruta)     perfil atmosférico medido en el sitio por el sistema HALAS (archivo .SH4)
    condiciones_halas()  condiciones del día guardadas en datos/condiciones_halas_2024-06-22.json
    crear_vuelo(...)     cohete, atmósfera y viento del simulador para esas condiciones
    integrar(...)        integra el vuelo con el método, las tolerancias y el paso máximo que se pidan
"""
import contextlib
import io
import json
import os
import sys
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, RAIZ)
from Paquetes.PaqueteEDOs.metodos import clave_scipy  # noqa: E402
from Paquetes.PaqueteFisica.atmosfera import atmosfera  # noqa: E402
from Paquetes.PaqueteFisica.riel import Torrelanzamiento  # noqa: E402
from Paquetes.PaqueteFisica.viento import Viento  # noqa: E402
from Paquetes.PaqueteFisica.vuelo import Vuelo  # noqa: E402
from Paquetes.utils.geografia import direccion_viento_simulador, distancia_y_rumbo  # noqa: E402
from Simulador.GUI import backend  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
RUTA_GPS = os.path.join(RAIZ, "Archivos", "DatosVuelo", "FTW.csv")
RUTA_CONDICIONES = os.path.join(AQUI, "datos", "condiciones_halas_2024-06-22.json")
PIE, NUDO = 0.3048, 0.514444


# ------------------------------------------------------------------ vuelo medido
def medido():
    """Vuelo medido por el rastreador GPS Featherweight.

    Devuelve (DataFrame, info). El DataFrame tiene una fila por muestra en vuelo:
        t      s desde el despegue          z      altura sobre el punto de referencia del GPS (m)
        vz     velocidad vertical (m/s)     vh     velocidad horizontal (m/s)
        dist   distancia horizontal a la plataforma (m)      rumbo   grados desde el norte

    El GPS da una muestra por segundo, así que el instante del despegue no se mide: se estima
    con las dos primeras muestras en vuelo, suponiendo aceleración constante al salir
    (h = a (t - t0)^2 / 2). Su incertidumbre es de alrededor de medio segundo.
    """
    gps = pd.read_csv(RUTA_GPS)
    gps.columns = [c.strip() for c in gps.columns]
    partes = gps["TIME"].astype(str).str.split(":", expand=True).astype(float)
    reloj = (partes[0] * 60 + partes[1]).to_numpy()
    reloj = reloj + 3600 * np.cumsum(np.concatenate(([0], np.diff(reloj) < -1800)))   # el reloj da minutos y segundos
    altura = (gps["Alt AGL (ft)"] * PIE).to_numpy()
    i_ap = int(np.argmax(altura))
    en_plataforma = np.where(altura[:i_ap] < 5.0)[0]
    i0 = int(en_plataforma[-1])                       # última muestra en la plataforma
    h_plataforma = float(np.median(altura[i0 - 30:i0 + 1]))
    lat0 = float(gps["TRACKER Lat"].iloc[i0 - 30:i0 + 1].median())
    lon0 = float(gps["TRACKER Lon"].iloc[i0 - 30:i0 + 1].median())
    h1, h2 = altura[i0 + 1] - h_plataforma, altura[i0 + 2] - h_plataforma
    r = np.sqrt(h2 / h1)
    t_despegue = (reloj[i0 + 1] * r - reloj[i0 + 2]) / (r - 1)

    tramo = gps.iloc[i0 + 1:].copy()
    dist, rumbo = zip(*[distancia_y_rumbo(lat0, lon0, la, lo) for la, lo in zip(tramo["TRACKER Lat"], tramo["TRACKER Lon"])])
    df = pd.DataFrame({
        "t": reloj[i0 + 1:] - t_despegue, "z": altura[i0 + 1:],
        "vz": tramo["VERTV"].to_numpy() * PIE, "vh": tramo["HORZV"].to_numpy() * PIE,
        "dist": dist, "rumbo": rumbo,
        "lat": tramo["TRACKER Lat"].to_numpy(), "lon": tramo["TRACKER Lon"].to_numpy(),
    }).reset_index(drop=True)
    info = dict(lat0=lat0, lon0=lon0, altura_plataforma=h_plataforma, reloj_despegue=float(t_despegue % 3600),
                muestras=len(df))
    return df, info


# ------------------------------------------------------------------ condiciones del día
def leer_halas(ruta):
    """Lee un perfil HALAS en formato .SH4: altitud en pies sobre el nivel del mar, dirección de
    donde viene el viento (grados), rapidez (nudos), temperatura (°C), presión (hPa) y densidad (g/m3)."""
    filas, hora = [], None
    with open(ruta, encoding="utf-8", errors="replace") as f:
        for linea in f:
            p = linea.split()
            if len(p) >= 3 and p[0].endswith("Z") and p[0][:-1].isdigit():
                hora = " ".join(p)
            if len(p) == 14 and p[0].isdigit():
                v = [float(x) for x in p]
                filas.append(dict(altitud_ft=v[0], direccion=v[1], nudos=v[2], temperatura_C=v[4], presion_hPa=v[6], densidad_g_m3=v[9]))
    df = pd.DataFrame(filas)
    df["altitud_m"] = df["altitud_ft"] * PIE
    df["rapidez_ms"] = df["nudos"] * NUDO
    return df, hora


def condiciones_halas(ruta=RUTA_CONDICIONES):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------ simulación
def callado(funcion, *args, **kwargs):
    """Llama al simulador sin que imprima sus avisos."""
    with contextlib.redirect_stdout(io.StringIO()):
        return funcion(*args, **kwargs)


def crear_vuelo(riel_grados, condiciones=None, factor_empuje=1.0, viento=True):
    """Vuelo del Xitle II sin paracaídas con las condiciones del día. Devuelve (vuelo, estado inicial).

    El viento es el perfil medido, sin ráfagas (resultado determinista). factor_empuje escala
    la curva de empuje de la prueba estática (para el análisis de sensibilidad).
    """
    c = condiciones or condiciones_halas()
    params = dict(backend.PARAMS_XITLE, rail_angle=riel_grados, rail_azimuth=c["lanzamiento"]["azimut_riel_grados"])
    riel = Torrelanzamiento(params["rail_len"], riel_grados)
    cohete = callado(backend.construir_cohete, params, backend.RUTAS_XITLE, riel, "Xitle II")
    if factor_empuje != 1.0:
        cohete._empuje = cohete._empuje * factor_empuje
    atm = atmosfera(altitud_sitio=c["sitio"]["altitud_m"], delta_T=c["atmosfera"]["delta_T_ISA_K"],
                    presion_sitio=c["atmosfera"]["presion_sitio_Pa"])
    azimut = c["lanzamiento"]["azimut_riel_grados"]
    if viento:
        perfil = [(max(n["altitud_msnm"] - c["sitio"]["altitud_m"], 0.0), n["rapidez_ms"],
                   direccion_viento_simulador(n["direccion_desde_grados"], azimut)) for n in c["viento"]["niveles"]]
        v = Viento(vel_base=perfil[0][1], ang_base=perfil[0][2], vel_mean=0.0, vel_var=0.0, var_ang=0.0, perfil=perfil, semilla=1)
    else:
        v = Viento(vel_base=0.0, ang_base=0.0, vel_mean=0.0, vel_var=0.0, var_ang=0.0, semilla=1)
    v.actualizar_viento3D()
    vuelo = Vuelo(cohete, atm, v)
    estado0 = np.array([0, 0, 0, 0, 0, 0, np.deg2rad(riel_grados), 0], dtype=float)
    return vuelo, estado0


def _reiniciar(vuelo):
    """Lo mismo que hace Vuelo.simular_vuelo antes de integrar."""
    vuelo.tiempo_salida_riel = vuelo.tiempo_apogeo = vuelo.tiempo_impacto = None
    vuelo.apogeo = vuelo.impacto = None
    vuelo.vehiculo.parachute_active1 = False
    vuelo.vehiculo.main_active = False
    vuelo.tiempo_despliegue_main = vuelo.apertura_drogue = vuelo.apertura_main = None
    vuelo.vehiculo.actualizar_masa(0.0)
    vuelo.viento.reiniciar_rafagas()
    vuelo.pasos = vuelo.evaluaciones = 0


# Configuración elegida en el artículo para integrar el vuelo (ver rigidez.py): Dormand-Prince 5(4)
# con el paso controlado por el error. Es también la que usa por omisión el simulador (Vuelo.rtol,
# Vuelo.atol y Vuelo.paso_maximo). La configuración anterior del simulador era DOP853 con
# rtol = 1e-3, atol = 1e-6 y paso máximo de 0.01 s; da la misma trayectoria (difiere menos de 1 m)
# con unas veinte veces más evaluaciones de las derivadas.
METODO, RTOL, ATOL, PASO_MAX = "DOPRI5", 1e-6, 1e-9, 1.0   # Dormand-Prince 5(4); en SciPy, "RK45"
CONFIGURACION_ANTERIOR = dict(metodo="DOP853", rtol=1e-3, atol=1e-6, paso_max=0.01)


def integrar(vuelo, estado0, metodo=METODO, rtol=RTOL, atol=ATOL, paso_max=PASO_MAX, t_max=200.0, densa=False):
    """Integra el vuelo hasta el impacto con solve_ivp y las mismas derivadas del simulador.

    Por defecto usa la configuración elegida en el artículo. Con integrar(vuelo, estado0,
    **CONFIGURACION_ANTERIOR) hace lo que hacía el simulador antes de adoptarla. Devuelve la solución de
    solve_ivp con dos campos más: `evaluaciones` (de las derivadas) y `segundos` (de cómputo).
    """
    _reiniciar(vuelo)
    impacto = lambda t, y: vuelo._evento_impacto(t, y)
    impacto.direction, impacto.terminal = -1, True
    inicio = perf_counter()
    with contextlib.redirect_stdout(io.StringIO()):
        sol = solve_ivp(vuelo.fun_derivs, (0.0, t_max), estado0, method=clave_scipy(metodo), events=[impacto], rtol=rtol, atol=atol,
                        max_step=paso_max, first_step=min(paso_max, 0.01), dense_output=densa)
    sol.segundos = perf_counter() - inicio
    sol.evaluaciones = vuelo.evaluaciones
    return sol


def trayectoria(sol, dt=0.01):
    """DataFrame con la trayectoria de una solución de integrar().

    Si la solución trae salida densa (densa=True) se muestrea cada dt segundos; si no, se
    devuelven los nodos del integrador.
    """
    if sol.sol is not None:
        t = np.append(np.arange(0.0, sol.t[-1], dt), sol.t[-1])
        y = sol.sol(t)
    else:
        t, y = sol.t, sol.y
    return pd.DataFrame({"t": t, "x": y[0], "y": y[1], "z": y[2], "vx": y[3], "vy": y[4], "vz": y[5],
                         "theta": np.rad2deg(y[6]), "omega": y[7],
                         "dist": np.hypot(y[0], y[1]), "vh": np.hypot(y[3], y[4])})
