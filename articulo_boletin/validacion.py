"""Validación con el vuelo real del Xitle II (sección 5 del artículo).

Compara el vuelo medido por el GPS con la simulación hecha con las condiciones de ese día
(datos/condiciones_halas_2024-06-22.json): atmósfera y viento medidos por HALAS y una
elevación de lanzamiento de 82.5 grados.

Esa elevación no es una medición. Se estimó con la trayectoria GPS: es la elevación con la
que la simulación pasa por la altura del último punto GPS a la distancia horizontal medida
(función elevacion_estimada). Por eso la distancia horizontal en el punto final no cuenta
como resultado de la validación; sí cuentan la distancia en el apogeo y la velocidad
horizontal máxima, que no se usaron en la estimación.

Todas las cantidades se miden igual en el vuelo y en la simulación:
    - el tiempo se cuenta desde el despegue y la altura desde la posición en la plataforma;
    - el registro GPS termina en el aire (a unos 395 m sobre la plataforma, bajando), así
      que no hay tiempo ni lugar de impacto medidos: el punto final de la comparación es el
      paso, en bajada, por la altura de la última muestra GPS.

Uso (desde la raíz del repositorio):   python -m articulo_boletin.validacion
"""
import csv
import json
import os

import numpy as np
import pandas as pd
from scipy.optimize import brentq

from articulo_boletin import openrocket
from articulo_boletin.vuelo_xitle import (AQUI, RAIZ, CONFIGURACION_ANTERIOR, condiciones_halas, crear_vuelo, integrar, medido,
                                          trayectoria)

TABLAS = os.path.join(AQUI, "tablas")
MAGNITUDES = [
    ("apogeo", "Apogeo sobre la plataforma (m)"),
    ("t_apogeo", "Tiempo al apogeo (s)"),
    ("vz_max", "Velocidad vertical máxima (m/s)"),
    ("t_vz_max", "Instante de la velocidad vertical máxima (s)"),
    ("vh_max", "Velocidad horizontal máxima (m/s)"),
    ("dist_apogeo", "Distancia horizontal en el apogeo (m)"),
    ("t_final", "Tiempo al punto final (s)"),
    ("dist_final", "Distancia horizontal en el punto final (m)"),
    ("vz_final", "Velocidad vertical en el punto final (m/s)"),
]


def _cruce(t, y, nivel, desde):
    """Primer instante, a partir del índice `desde`, en que y baja de `nivel` (interpolación lineal)."""
    for k in range(desde, len(y) - 1):
        if y[k] >= nivel > y[k + 1]:
            return t[k] + (y[k] - nivel) / (y[k] - y[k + 1]) * (t[k + 1] - t[k])
    return float(t[-1])


def magnitudes(df, z_final):
    """Las magnitudes de la tabla para una trayectoria con columnas t, z, vz, vh, dist."""
    t, z, vz = df["t"].to_numpy(), df["z"].to_numpy(), df["vz"].to_numpy()
    i = int(np.argmax(z))
    j = int(np.argmax(vz))
    t_ap = _cruce(t, vz, 0.0, j)                    # el apogeo es donde la velocidad vertical cruza cero
    t_fin = _cruce(t, z, z_final, i) if z[-1] < z_final else float(t[-1])
    en = lambda columna, instante: float(np.interp(instante, t, df[columna].to_numpy()))
    return dict(apogeo=float(max(z[i], en("z", t_ap))), t_apogeo=float(t_ap), vz_max=float(vz[j]), t_vz_max=float(t[j]),
                vh_max=float(df["vh"].max()), dist_apogeo=en("dist", t_ap),
                t_final=float(t_fin), dist_final=en("dist", t_fin), vz_final=en("vz", t_fin))


def vuelo_medido():
    """Vuelo GPS con la altura contada desde la plataforma, y sus magnitudes."""
    gps, info = medido()
    gps["z"] = gps["z"] - info["altura_plataforma"]
    return gps, info, magnitudes(gps, gps["z"].iloc[-1])


def simular(elevacion, **opciones):
    """Vuelo simulado con las condiciones del día y la configuración de integración elegida."""
    vuelo, estado0 = crear_vuelo(elevacion, **opciones)
    return trayectoria(integrar(vuelo, estado0, densa=True))


def elevacion_estimada(z_final, dist_final):
    """Elevación de lanzamiento con la que la simulación pasa por z_final, en bajada, a dist_final de la plataforma."""
    return float(brentq(lambda e: magnitudes(simular(e), z_final)["dist_final"] - dist_final, 80.0, 88.0, xtol=0.01))


def openrocket_archivo():
    """Trayectoria del archivo de OpenRocket que está en el repositorio (Archivos/OpenRocketViento.csv).

    Ojo: esa corrida usó la atmósfera estándar al nivel del mar y lanzamiento vertical, así
    que NO es comparable con la simulación de arriba. Se lista solo como referencia, hasta
    tener una corrida de OpenRocket con las condiciones del día.
    """
    with open(os.path.join(RAIZ, "Archivos", "OpenRocketViento.csv"), encoding="utf-8") as f:
        filas = [r for r in csv.reader(f)][1:]
    d = np.array([[float(x) if x not in ("NaN", "") else np.nan for x in r] for r in filas if len(r) > 11])
    return pd.DataFrame({"t": d[:, 0], "z": d[:, 1], "vz": d[:, 2], "vh": d[:, 10], "dist": d[:, 8]})


if __name__ == "__main__":
    os.makedirs(TABLAS, exist_ok=True)
    gps, info, m_gps = vuelo_medido()
    z_final = float(gps["z"].iloc[-1])
    elevacion = condiciones_halas()["lanzamiento"]["elevacion_riel_grados"]
    estimada = elevacion_estimada(z_final, m_gps["dist_final"])

    simulacion = simular(elevacion)
    corridas = {
        "Medido (GPS)": m_gps,
        "Simulador": magnitudes(simulacion, z_final),
        "Simulador, empuje −5 %": magnitudes(simular(elevacion, factor_empuje=0.95), z_final),
    }
    # OpenRocket: la corrida con las condiciones del día, si ya está exportada en datos/openrocket_dia.csv
    # (ver openrocket.py); si no, la corrida vieja del repositorio, que no es comparable
    ruta_trayectoria_or = os.path.join(TABLAS, "trayectoria_openrocket.csv")
    revision = openrocket.comprobar() if os.path.exists(openrocket.RUTA_EXPORTACION) else None
    if revision is not None and revision["coincide"].all():
        trayectoria_or = openrocket.leer()
        corridas["OpenRocket"] = magnitudes(trayectoria_or, z_final)
        trayectoria_or.to_csv(ruta_trayectoria_or, index=False)
        revision.to_csv(os.path.join(TABLAS, "openrocket_condiciones.csv"), index=False)
    else:
        if revision is not None:
            print("La exportación de OpenRocket no es de una corrida con las condiciones del día y no se usa:")
            print(revision.to_string(index=False))
        if os.path.exists(ruta_trayectoria_or):
            os.remove(ruta_trayectoria_or)
        corridas["OpenRocket (archivo del repositorio; no comparable)"] = magnitudes(openrocket_archivo(), z_final)
    # La misma simulación con la configuración anterior del simulador (DOP853, paso máximo 0.01 s): debe dar lo mismo
    vuelo, estado0 = crear_vuelo(elevacion)
    anterior = magnitudes(trayectoria(integrar(vuelo, estado0, densa=True, **CONFIGURACION_ANTERIOR)), z_final)

    tabla = pd.DataFrame(corridas).rename(index=dict(MAGNITUDES)).loc[[n for _, n in MAGNITUDES]]
    errores = tabla.drop(columns="Medido (GPS)").apply(lambda col: 100 * (col - tabla["Medido (GPS)"]) / tabla["Medido (GPS)"].abs())
    tabla.round(2).to_csv(os.path.join(TABLAS, "validacion_magnitudes.csv"))
    errores.round(2).to_csv(os.path.join(TABLAS, "validacion_errores_pct.csv"))
    gps.to_csv(os.path.join(TABLAS, "vuelo_medido.csv"), index=False)
    simulacion.to_csv(os.path.join(TABLAS, "trayectoria_simulada.csv"), index=False)
    with open(os.path.join(TABLAS, "validacion_resumen.json"), "w", encoding="utf-8") as f:
        json.dump(dict(elevacion=elevacion, elevacion_estimada_con_gps=round(estimada, 2), elevacion_nominal_del_riel=88.0,
                       despegue_reloj_s=info["reloj_despegue"], altura_plataforma_m=info["altura_plataforma"],
                       altura_ultimo_punto_m=z_final,
                       apogeo_con_la_configuracion_anterior_del_simulador=round(anterior["apogeo"], 2)), f, indent=2, ensure_ascii=False)
    pd.set_option("display.width", 250)
    print(tabla.round(1).to_string())
    print()
    print(errores.round(1).to_string())
    print(f"\nelevación de las condiciones del día: {elevacion:g}°; estimada ahora con el GPS: {estimada:.2f}°")
    print(f"apogeo con la configuración elegida: {corridas['Simulador']['apogeo']:.2f} m; con la configuración anterior del simulador: {anterior['apogeo']:.2f} m")
