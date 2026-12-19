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
        por segundo e incluir la fila con los nombres de las variables, en inglés o en español.

    comprobar(ruta)   o   python -m articulo_boletin.openrocket ruta.csv
        Revisa que la exportación venga de una corrida con las condiciones del día: sitio,
        temperatura y presión, viento por niveles, ángulo y dirección del riel, masa, paso de
        tiempo y paracaídas. validacion.py solo usa la exportación si pasa esta revisión.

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
# Nombre de cada variable en la exportación de OpenRocket 24.12, en inglés y en español
COLUMNAS = {"t": ("Time", "Tiempo"), "z": ("Altitude", "Altitud"),
            "vz": ("Vertical velocity", "Velocidad vertical"),
            "dist": ("Lateral distance", "Distancia lateral"),
            "vh": ("Lateral velocity", "Velocidad horizontal")}
UNIDADES_TRAYECTORIA = {"t": "s", "z": "m", "vz": "m/s", "dist": "m", "vh": "m/s"}
OTRAS = {"latitud": ("Latitude", "Latitud"), "longitud": ("Longitude", "Longitud"),
         "altitud_msnm": ("Altitude above sea level",),
         "temperatura": ("Air temperature", "Temperatura del aire"),
         "presion": ("Air pressure", "Presión del aire"),
         "viento": ("Wind velocity", "Wind speed", "Velocidad del viento"),
         "direccion_viento": ("Wind direction", "Dirección del viento"),
         "zenit": ("Vertical orientation (zenith)", "Orientación vertical (zenit)"),
         "azimut": ("Lateral orientation (azimuth)", "Orientación lateral (azimut)"),
         "masa": ("Mass", "Masa"),
         "paso": ("Simulation time step", "Intervalos de tiempo en la Simulación")}
A_SI = {"s": 1.0, "m": 1.0, "km": 1000.0, "ft": 0.3048, "m/s": 1.0, "km/h": 1 / 3.6, "ft/s": 0.3048,
        "Pa": 1.0, "mbar": 100.0, "kPa": 1000.0, "bar": 1e5, "atm": 101325.0,
        "kg": 1.0, "g": 1e-3, "°": 1.0, "rad": 180.0 / np.pi, "K": 1.0}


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


def _tabla(ruta):
    """Exportación de OpenRocket: variables (nombre, unidad), datos y eventos."""
    cabecera, datos, eventos = None, [], {}
    with open(ruta, encoding="utf-8", errors="replace") as f:
        for linea in f:
            texto = linea.strip()
            if not texto:
                continue
            if texto.startswith("#"):
                cuerpo = texto.lstrip("#").strip()
                partes = cuerpo.split()
                if cuerpo.startswith("Event ") and "t=" in cuerpo:           # «Event APOGEE occurred at t=37.9 seconds»
                    eventos.setdefault(partes[1], float(cuerpo.split("t=")[1].split()[0]))
                elif cabecera is None and "," in cuerpo and "(" in cuerpo:
                    cabecera = [x.strip() for x in cuerpo.split(",")]        # fila con los nombres de las variables
                continue
            campos = [x.strip() for x in texto.split(",")]
            try:
                datos.append([float(x) if x not in ("NaN", "") else np.nan for x in campos])
            except ValueError:
                if cabecera is None and "(" in texto:
                    cabecera = campos                                        # nombres sin carácter de comentario
    if cabecera is None:
        raise ValueError("La exportación no trae la fila con los nombres de las variables "
                         "(activar «Include field descriptions» al exportar).")
    variables = [(c[:c.rindex("(")].strip(), c[c.rindex("(") + 1:].rstrip(") ").strip()) if "(" in c else (c, "")
                 for c in cabecera]
    d = np.array([fila[:len(variables)] for fila in datos if len(fila) >= len(variables)])
    return variables, d, eventos


def _columna(variables, d, nombres, obligatoria=True):
    """Valores de la variable, en SI (temperatura en K, ángulos en grados), o None si no está."""
    for i, (nombre, unidad) in enumerate(variables):
        if nombre in nombres:
            if unidad == "°C":
                return d[:, i] + 273.15
            if unidad in ("° N", "° E", "°N", "°E"):
                return d[:, i]
            if unidad not in A_SI:
                raise ValueError(f"Unidad «{unidad}» de «{nombre}» no reconocida; exportar en unidades métricas.")
            return d[:, i] * A_SI[unidad]
    if obligatoria:
        raise ValueError(f"Falta la variable {nombres[0]} en la exportación.")
    return None


def leer(ruta=RUTA_EXPORTACION):
    """Trayectoria de una exportación de OpenRocket (t, z, vz, vh, dist), en SI."""
    variables, d, _ = _tabla(ruta)
    return pd.DataFrame({clave: _columna(variables, d, nombres) for clave, nombres in COLUMNAS.items()})


def comprobar(ruta=RUTA_EXPORTACION, c=None):
    """Revisa que la exportación sea de una corrida con las condiciones del día del vuelo.

    Devuelve una tabla con lo esperado, lo que trae el archivo y si coincide.
    """
    c = c or condiciones_halas()
    variables, d, eventos = _tabla(ruta)
    x = {clave: _columna(variables, d, nombres, obligatoria=False) for clave, nombres in {**COLUMNAS, **OTRAS}.items()}
    sitio, lanz = c["sitio"], c["lanzamiento"]
    T0 = 288.15 - 0.0065 * sitio["altitud_m"] + c["atmosfera"]["delta_T_ISA_K"]
    niveles = c["viento"]["niveles"]
    filas = []

    def revisa(nombre, esperado, encontrado, tolerancia, formato="{:.2f}", angulo=False):
        if encontrado is None or not np.isfinite(encontrado):
            filas.append((nombre, formato.format(esperado), "no está en el archivo", False))
            return
        diferencia = abs((encontrado - esperado + 180.0) % 360.0 - 180.0) if angulo else abs(encontrado - esperado)
        filas.append((nombre, formato.format(esperado), formato.format(encontrado), bool(diferencia <= tolerancia)))

    def inicial(clave):
        return None if x[clave] is None else float(x[clave][0])

    revisa("Latitud del sitio (°)", sitio["latitud"], inicial("latitud"), 0.002, "{:.4f}")
    revisa("Longitud del sitio (°)", sitio["longitud"], inicial("longitud"), 0.002, "{:.4f}")
    revisa("Altitud del sitio (m s. n. m.)", sitio["altitud_m"], inicial("altitud_msnm"), 1.0, "{:.1f}")
    revisa("Temperatura en el sitio (°C)", T0 - 273.15, None if x["temperatura"] is None else inicial("temperatura") - 273.15, 0.2)
    revisa("Presión en el sitio (mbar)", c["atmosfera"]["presion_sitio_Pa"] / 100,
           None if x["presion"] is None else inicial("presion") / 100, 0.5)
    revisa("Viento en el sitio (m/s)", niveles[0]["rapidez_ms"], inicial("viento"), 0.05)
    revisa("Dirección del viento en el sitio (°)", niveles[0]["direccion_desde_grados"], inicial("direccion_viento"), 2.0,
           "{:.0f}", angulo=True)
    if x["viento"] is not None and x["altitud_msnm"] is not None:
        # Viento del perfil a la altitud de cada punto del ascenso (OpenRocket interpola el vector entre niveles)
        alt = np.array([sitio["altitud_m"]] + [n["altitud_msnm"] for n in niveles])
        rap = np.array([niveles[0]["rapidez_ms"]] + [n["rapidez_ms"] for n in niveles])
        ang = np.radians([niveles[0]["direccion_desde_grados"]] + [n["direccion_desde_grados"] for n in niveles])
        sube = slice(0, int(np.nanargmax(x["z"])) + 1)
        h = x["altitud_msnm"][sube]
        perfil = np.hypot(np.interp(h, alt, rap * np.sin(ang)), np.interp(h, alt, rap * np.cos(ang)))
        revisa("Viento a lo largo del ascenso, diferencia máxima con el perfil (m/s)", 0.0,
               float(np.nanmax(np.abs(x["viento"][sube] - perfil))), 0.1)
    revisa("Elevación del riel (°)", lanz["elevacion_riel_grados"], inicial("zenit"), 0.2)
    revisa("Dirección del riel (°)", lanz["azimut_riel_grados"], inicial("azimut"), 1.0, "{:.0f}", angulo=True)
    revisa("Masa al despegue (kg)", 46.6, inicial("masa"), 0.05)
    if "LAUNCHROD" in eventos:
        z_riel = float(np.interp(eventos["LAUNCHROD"], x["t"], x["z"]))
        revisa("Altura al dejar el riel de 10 m (m)", 10.0 * np.sin(np.radians(lanz["elevacion_riel_grados"])), z_riel, 0.6)
    if x["paso"] is not None:
        revisa("Paso de tiempo máximo (s)", 0.01, float(np.nanmax(x["paso"])), 0.0005, "{:.3f}")
    sin_paracaidas = "RECOVERY_DEVICE_DEPLOYMENT" not in eventos and float(x["vz"][-1]) < -100.0
    filas.append(("Paracaídas", "sin despliegue", "sin despliegue" if sin_paracaidas else "se desplegó", sin_paracaidas))
    return pd.DataFrame(filas, columns=["condición", "esperado", "en el archivo", "coincide"])


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:                       # revisar una exportación:  python -m articulo_boletin.openrocket ruta.csv
        revision = comprobar(sys.argv[1])
        print(revision.to_string(index=False))
        print("\nLa exportación corresponde a las condiciones del día." if revision["coincide"].all()
              else "\nLa exportación NO corresponde a las condiciones del día.")
        sys.exit(0 if revision["coincide"].all() else 1)
    ruta, n = escribir_viento()
    print(f"{n} niveles de viento en {ruta}")
    ruta, n, impulso = escribir_motor()
    print(f"{n} puntos de empuje en {ruta} (impulso {impulso:.0f} N·s, huella igual a la de Xitle5.ork)")
    for nombre, valor in condiciones_openrocket().items():
        print(f"  {nombre}: {valor}")
