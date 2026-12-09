"""Construye datos/condiciones_halas_2024-06-22.json a partir del perfil medido por HALAS.

HALAS es el sistema de Honeywell que midió el perfil de la atmósfera en Spaceport America
durante la competencia. Se usa el perfil de las 16:26 UTC del 22 de junio de 2024, el más
cercano al despegue (alrededor de las 18:20 UTC).

    Atmósfera   La del simulador es la estándar más una diferencia de temperatura constante
                y con la presión del sitio. La diferencia de temperatura es el promedio de
                (T medida - T estándar) entre 5500 y 27000 ft; la presión del sitio es la que
                mejor reproduce las presiones medidas en esos niveles.
    Lanzamiento La elevación no es una medición: se estimó con la trayectoria GPS.
    Viento      Niveles medidos cada 1000 ft, de 8000 a 27000 ft sobre el nivel del mar. Por
                debajo de 8000 ft no hay medición: el simulador usa el nivel más bajo.

Uso:   python -m articulo_boletin.condiciones_dia  ruta/al/HALAS_20240622160436_avg.SH4
"""
import json
import sys

import numpy as np
from scipy.optimize import least_squares

from articulo_boletin.vuelo_xitle import RUTA_CONDICIONES, atmosfera, leer_halas, medido

ALTITUD_SITIO = 1395.0      # m sobre el nivel del mar (altitud de la estación de tierra del GPS)
AZIMUT = 220.0              # rumbo de la trayectoria GPS durante el ascenso
ELEVACION = 82.5            # elevación de lanzamiento estimada con la trayectoria GPS (ver validacion.py)


def ajustar_atmosfera(perfil):
    d = perfil[(perfil["altitud_ft"] >= 5500) & (perfil["altitud_ft"] <= 27000) & perfil["temperatura_C"].notna()]
    z = d["altitud_m"].to_numpy() - ALTITUD_SITIO
    estandar = atmosfera(altitud_sitio=ALTITUD_SITIO)
    delta_T = float(np.mean(d["temperatura_C"].to_numpy() - np.array([estandar.calc_propiedades(h)[0] - 273.15 for h in z])))

    def residuo(p):
        a = atmosfera(altitud_sitio=ALTITUD_SITIO, delta_T=delta_T, presion_sitio=p[0])
        return np.array([a.calc_propiedades(h)[2] for h in z]) / (d["presion_hPa"].to_numpy() * 100) - 1

    presion = float(least_squares(residuo, [86000.0]).x[0])
    a = atmosfera(altitud_sitio=ALTITUD_SITIO, delta_T=delta_T, presion_sitio=presion)
    con_densidad = d[d["densidad_g_m3"].notna()]
    rho = np.array([a.calc_propiedades(h)[1] for h in con_densidad["altitud_m"].to_numpy() - ALTITUD_SITIO])
    error_densidad = rho / (con_densidad["densidad_g_m3"].to_numpy() / 1000) - 1
    return delta_T, presion, float(np.max(np.abs(error_densidad))), float(np.mean(error_densidad))


if __name__ == "__main__":
    ruta = sys.argv[1]
    perfil, hora = leer_halas(ruta)
    delta_T, presion, err_max, err_medio = ajustar_atmosfera(perfil)
    _, info = medido()
    niveles = perfil[(perfil["altitud_ft"] % 1000 == 0) & (perfil["altitud_ft"] <= 27000) & perfil["nudos"].notna()]
    condiciones = {
        "descripcion": "Condiciones del vuelo del Xitle II (Spaceport America Cup, 22 de junio de 2024) a partir del perfil medido por HALAS",
        "fuente": f"Honeywell HALAS, perfil '{hora}' ({ruta.split('/')[-1]}); el despegue fue hacia las 18:20 UTC (12:20 hora local)",
        "sitio": {"latitud": round(info["lat0"], 5), "longitud": round(info["lon0"], 5), "altitud_m": ALTITUD_SITIO,
                  "fuente": "posición del rastreador GPS en la plataforma; altitud de la estación de tierra"},
        "lanzamiento": {"fecha": "2024-06-22", "azimut_riel_grados": AZIMUT, "elevacion_riel_grados": ELEVACION,
                        "nota": "azimut: rumbo de la trayectoria GPS en el ascenso. Elevación: estimada con la trayectoria GPS; es la elevación con la que la simulación pasa por la altura del último punto GPS a la distancia horizontal medida (validacion.elevacion_estimada). El ángulo nominal del riel era de 88 grados"},
        "atmosfera": {"delta_T_ISA_K": round(delta_T, 2), "presion_sitio_Pa": round(presion, 0),
                      "error_densidad_max": round(err_max, 4), "error_densidad_medio": round(err_medio, 4),
                      "nota": "delta_T: promedio de (T medida - T estándar) de 5500 a 27000 ft; presión del sitio: la que mejor reproduce las presiones medidas; error_densidad: densidad del modelo entre la medida, menos 1"},
        "viento": {"rafagas": "ninguna (viento medio del perfil)",
                   "niveles": [{"altitud_msnm": round(float(n["altitud_m"]), 1), "rapidez_ms": round(float(n["rapidez_ms"]), 2),
                                "direccion_desde_grados": float(n["direccion"])} for _, n in niveles.iterrows()],
                   "nota": "direccion_desde: de dónde viene el viento, en grados desde el norte en sentido horario; sin medición por debajo de 8000 ft"},
    }
    with open(RUTA_CONDICIONES, "w", encoding="utf-8") as f:
        json.dump(condiciones, f, ensure_ascii=False, indent=2)
    print(f"delta_T = {delta_T:.2f} K, presión del sitio = {presion/100:.1f} hPa, error de densidad máx {err_max*100:.2f} %")
    print(len(condiciones["viento"]["niveles"]), "niveles de viento ->", RUTA_CONDICIONES)
