"""Corrida de OpenRocket con las condiciones del día, para la tabla de la validación.

Tres cosas:

    python -m articulo_boletin.openrocket
        Escribe datos/viento_halas_openrocket.csv, el viento del perfil HALAS en el formato que
        importa OpenRocket 24.12 (columnas altitude, speed, direction, stddev; altitud en metros
        sobre el nivel del mar, rapidez en m/s y dirección de donde viene el viento en grados).
        Añade un nivel en la altitud del sitio igual al nivel más bajo medido, que es lo que
        hace el simulador por debajo de ese nivel.

        Escribe también datos/MegPun28mayo.eng, el motor en el formato RASP que lee OpenRocket.
        Son los puntos de la prueba estática del 28 de mayo de 2024 tal como los usa el
        simulador, con las masas del motor del diseño Xitle5.ork. El guion comprueba que la
        huella del motor coincide con la que guarda ese diseño, de modo que OpenRocket lo
        reconoce al abrirlo.

    leer(ruta)
        Lee una exportación CSV de OpenRocket y devuelve la trayectoria con las columnas que
        usa validacion.py (t, z, vz, vh, dist). La exportación debe estar en metros y metros
        por segundo e incluir la fila con los nombres de las variables.

Las condiciones que hay que poner en OpenRocket están en condiciones_openrocket().
"""
import csv
import os

import numpy as np
import pandas as pd

import hashlib
import struct

from articulo_boletin.vuelo_xitle import AQUI, RAIZ, condiciones_halas

RUTA_VIENTO = os.path.join(AQUI, "datos", "viento_halas_openrocket.csv")
RUTA_EXPORTACION = os.path.join(AQUI, "datos", "openrocket_dia.csv")
RUTA_CURVA = os.path.join(RAIZ, "Archivos", "CurvasEmpuje", "pruebaestaica28mayo2024.csv")
RUTA_MOTOR = os.path.join(AQUI, "datos", "MegPun28mayo.eng")
# Motor del diseño Xitle5.ork (configuración MegPun28mayo), tal como lo guarda ese archivo
MOTOR = {"nombre": "MegPun28mayo", "fabricante": "PU", "diametro_mm": 98, "longitud_mm": 2200,
         "propelente_kg": 15.0, "total_kg": 27.0, "huella": "c522a2880bbbfcb99a74dfc806fe89b8"}
COLUMNAS = {"t": "Time (s)", "z": "Altitude (m)", "vz": "Vertical velocity (m/s)",
            "dist": "Lateral distance (m)", "vh": "Lateral velocity (m/s)"}


def condiciones_openrocket(c=None):
    """Valores que se capturan en la ventana «Edit simulation» de OpenRocket."""
    c = c or condiciones_halas()
    T0 = 288.15 - 0.0065 * c["sitio"]["altitud_m"] + c["atmosfera"]["delta_T_ISA_K"]     # K, en el sitio
    return {
        "Latitud (grados N)": round(c["sitio"]["latitud"], 4),
        "Longitud (grados E)": round(c["sitio"]["longitud"], 4),
        "Altitud del sitio (m)": c["sitio"]["altitud_m"],
        "Temperatura en el sitio (°C)": round(T0 - 273.15, 1),
        "Presión en el sitio (mbar)": round(c["atmosfera"]["presion_sitio_Pa"] / 100.0, 2),
        "Longitud del riel (m)": 10.0,
        "Ángulo del riel desde la vertical (grados)": round(90.0 - c["lanzamiento"]["elevacion_riel_grados"], 1),
        "Dirección del riel (grados desde el norte)": c["lanzamiento"]["azimut_riel_grados"],
    }


def escribir_viento(ruta=RUTA_VIENTO, c=None):
    c = c or condiciones_halas()
    niveles = c["viento"]["niveles"]
    filas = [(c["sitio"]["altitud_m"], niveles[0]["rapidez_ms"], niveles[0]["direccion_desde_grados"])]
    filas += [(n["altitud_msnm"], n["rapidez_ms"], n["direccion_desde_grados"]) for n in niveles]
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["altitude", "speed", "direction", "stddev"])
        for altitud, rapidez, direccion in filas:
            w.writerow([f"{altitud:.1f}", f"{rapidez:.2f}", f"{direccion:.0f}", "0"])
    return ruta, len(filas)


def huella_motor(tiempos, empujes, total_kg, propelente_kg):
    """Huella con la que OpenRocket reconoce un motor leído de un archivo .eng.

    Es el MD5 de los tiempos en milisegundos, la masa total y la masa vacía en décimas de gramo
    y los empujes en milinewtons, escritos como enteros de 32 bits (MotorDigest.java y
    RASPMotorLoader.java de OpenRocket 24.12). El archivo .ork guarda esta huella junto al motor.
    """
    md5 = hashlib.md5()

    def agrega(orden, factor, valores):
        def sig(v):
            return v + np.sign(v) * 1e-11
        enteros = [int(np.floor(sig(sig(float(v)) * factor) + 0.5)) for v in valores]
        md5.update(struct.pack(">i", orden))
        md5.update(struct.pack(">i", len(enteros)))
        for e in enteros:
            md5.update(struct.pack(">i", e))

    agrega(0, 1000, tiempos)
    agrega(1, 10000, [total_kg, total_kg - propelente_kg])
    agrega(5, 1000, empujes)
    return md5.hexdigest()


def escribir_motor(ruta=RUTA_MOTOR, curva=RUTA_CURVA):
    """Escribe la curva de la prueba estática en formato RASP (.eng) y comprueba su huella."""
    with open(curva, newline="", encoding="utf-8") as f:
        filas = [fila for fila in csv.reader(f) if fila][1:]            # sin la fila de nombres
    tiempos = [float(t) for t, _ in filas]
    empujes = [float(e) for _, e in filas]
    m = MOTOR
    huella = huella_motor(tiempos, empujes, m["total_kg"], m["propelente_kg"])
    if huella != m["huella"]:
        raise ValueError(f"La huella del motor ({huella}) no es la de Xitle5.ork ({m['huella']}); "
                         "la curva de empuje o las masas cambiaron.")
    with open(ruta, "w", newline="\n", encoding="ascii") as f:
        f.write("; Motor hibrido del Xitle II, Propulsion UNAM\n")
        f.write("; Prueba estatica del 28 de mayo de 2024 (Archivos/CurvasEmpuje/pruebaestaica28mayo2024.csv)\n")
        f.write("; nombre diametro[mm] longitud[mm] retardo propelente[kg] total[kg] fabricante\n")
        f.write(f"{m['nombre']} {m['diametro_mm']} {m['longitud_mm']} P "
                f"{m['propelente_kg']} {m['total_kg']} {m['fabricante']}\n")
        for t, e in filas:
            f.write(f"{t.strip()} {e.strip()}\n")
    impulso = float(np.sum(0.5 * (np.array(empujes[1:]) + np.array(empujes[:-1])) * np.diff(tiempos)))
    return ruta, len(filas), impulso


def leer(ruta=RUTA_EXPORTACION):
    """Trayectoria de una exportación de OpenRocket (t, z, vz, vh, dist), en SI."""
    nombres, datos = None, []
    with open(ruta, encoding="utf-8", errors="replace") as f:
        for linea in f:
            texto = linea.strip()
            if not texto:
                continue
            campos = [x.strip() for x in texto.lstrip("#").strip().split(",")]
            if nombres is None and COLUMNAS["t"] in campos:
                nombres = campos                      # fila con los nombres de las variables
                continue
            if texto.startswith("#"):
                continue                              # comentarios y eventos
            try:
                datos.append([float(x) if x not in ("NaN", "") else np.nan for x in campos])
            except ValueError:
                continue
    if nombres is None:
        raise ValueError("La exportación no trae la fila con los nombres de las variables "
                         "(activar «Include field descriptions» al exportar).")
    faltan = [n for n in COLUMNAS.values() if n not in nombres]
    if faltan:
        raise ValueError(f"Faltan variables en la exportación (o no están en m y m/s): {faltan}")
    d = np.array([fila[:len(nombres)] for fila in datos if len(fila) >= len(nombres)])
    return pd.DataFrame({clave: d[:, nombres.index(nombre)] for clave, nombre in COLUMNAS.items()})


if __name__ == "__main__":
    ruta, n = escribir_viento()
    print(f"{n} niveles de viento en {ruta}")
    ruta, n, impulso = escribir_motor()
    print(f"{n} puntos de empuje en {ruta} (impulso {impulso:.0f} N·s, huella igual a la de Xitle5.ork)")
    for nombre, valor in condiciones_openrocket().items():
        print(f"  {nombre}: {valor}")
