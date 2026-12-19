"""Arrastre del Xitle II: la tabla del simulador, OpenRocket y el vuelo real.

Compara las dos curvas del coeficiente de arrastre contra el número de Mach y las prueba con los
tramos del vuelo en los que el motor ya no empuja, donde solo actúan el peso y el arrastre.

    1. Curvas.  La tabla del simulador (Archivos/cdmachXitle.csv) y la de OpenRocket 24.12 para el
       diseño Xitle5.ork (datos/openrocket_cd_mach.csv, exportada de Herramientas > Análisis de
       componentes > Plot / Export, con Mach de 0 a 3 en pasos de 0.03). Se comprueba que el
       coeficiente de la corrida de OpenRocket con las condiciones del día (datos/openrocket_dia.csv)
       es esa misma curva.
    2. Balance de energía.  Entre dos muestras del GPS sin empuje, la energía mecánica que pierde el
       cohete es el trabajo del arrastre,
            m (e2 - e1) = - integral de  (1/2) rho C_D A |v_rel| (v_rel . v) dt ,
       con e = v^2/2 + energía potencial. De ahí salen el C_D medio del vuelo y el factor por el
       que habría que multiplicar cada curva para explicar la pérdida medida (1 = la curva acierta).
    3. Caída desde el apogeo medido.  Una masa puntual que parte de la posición y la velocidad
       medidas en el apogeo, con cada curva, la atmósfera del día y el viento del perfil.
    4. El simulador con el arrastre de OpenRocket, para comparar los dos programas con las mismas
       entradas.

Lo que mide el vuelo es el cociente C_D A / m, así que el C_D del vuelo es proporcional a la masa
después del quemado que se suponga (la del simulador, 31.5 kg). La prueba cubre el intervalo de
Mach de los tramos sin motor (de 0.2 a 0.8). Por encima de eso el motor estaba encendido y, como el
empuje en vuelo no se midió, no se puede separar del arrastre.

Uso (desde la raíz del repositorio):   python -m articulo_boletin.arrastre
"""
import os

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

from articulo_boletin import openrocket, validacion
from articulo_boletin.estilo import MEDIDO, OPENROCKET, SIMULADOR, aplicar, guardar, plt
from articulo_boletin.vuelo_xitle import AQUI, RAIZ, condiciones_halas, crear_vuelo, integrar, trayectoria
from Paquetes.utils.funciones import R_Tierra, calc_gravedad  # noqa: E402  (vuelo_xitle agrega la raíz a la ruta)

TABLAS = os.path.join(AQUI, "tablas")
FIGURAS = os.path.join(AQUI, "figuras")
RUTA_TABLA = os.path.join(RAIZ, "Archivos", "cdmachXitle.csv")
RUTA_OPENROCKET = os.path.join(AQUI, "datos", "openrocket_cd_mach.csv")
AREA_OPENROCKET = np.pi * (0.1524 / 2) ** 2    # m2; área de referencia de OpenRocket (diámetro del diseño Xitle5.ork)
T_INERCIA = 24.7                               # s; inicio del tramo de inercia, tres segundos después del fin del empuje de la prueba estática
trapecio = getattr(np, "trapezoid", None) or np.trapz


# ------------------------------------------------------------------ las dos curvas
def curva_simulador():
    t = pd.read_csv(RUTA_TABLA, usecols=[0, 1])
    t.columns = ["mach", "cd"]
    return t


def curva_openrocket(ruta=RUTA_OPENROCKET):
    """C_D total de OpenRocket contra el número de Mach (análisis de componentes, ángulo de ataque 0).

    Se descarta el renglón de Mach 0: con velocidad nula el número de Reynolds es cero y OpenRocket
    da un coeficiente de fricción (1.79) que no corresponde a ningún instante del vuelo.
    """
    t = pd.read_csv(ruta, comment="#", header=None, names=["mach", "cd"])
    return t[t["mach"] > 0].reset_index(drop=True)


def comparar_curvas():
    sim, orr = curva_simulador(), curva_openrocket()
    d = pd.DataFrame({"mach": orr["mach"], "cd_simulador": np.interp(orr["mach"], sim["mach"], sim["cd"]), "cd_openrocket": orr["cd"]})
    d["openrocket_entre_simulador"] = d["cd_openrocket"] / d["cd_simulador"]
    return d


def cd_de_la_corrida(ruta=openrocket.RUTA_EXPORTACION):
    """Diferencia máxima entre el C_D de la corrida de OpenRocket con las condiciones del día y el de
    su curva al mismo Mach, fuera del riel y con ángulo de ataque menor de 2 grados. Devuelve
    (diferencia máxima, Mach mínimo, Mach máximo)."""
    variables, datos, _ = openrocket._tabla(ruta)
    nombres = [n for n, _ in variables]
    col = lambda *alias: datos[:, next(nombres.index(a) for a in alias if a in nombres)]
    t, mach = col("Time", "Tiempo"), col("Mach number", "Número Mach")
    cd, ataque = col("Drag coefficient", "Coeficiente de rozamiento"), col("Angle of attack", "Ángulo de ataque")
    curva = curva_openrocket()
    m = (t > 1.2) & (ataque < 2.0) & (mach >= curva["mach"].min()) & np.isfinite(cd)
    return float(np.max(np.abs(cd[m] - np.interp(mach[m], curva["mach"], curva["cd"])))), float(mach[m].min()), float(mach[m].max())


# ------------------------------------------------------------------ el vuelo sin motor
def vuelo_sin_motor():
    """Vuelo medido, con lo que hace falta para el balance de energía.

    Devuelve (gps, extra). gps lleva la posición local (xe, yn, z), la velocidad (ve, vn, vz; la
    rapidez horizontal es la que da el rastreador y su rumbo el de la traza), el número de Mach, la
    energía mecánica por kilogramo (e) y la potencia del arrastre por unidad de C_D A (p). extra
    lleva la atmósfera y el viento del día, la masa después del quemado, el área de referencia del
    simulador, la muestra del apogeo y las magnitudes del vuelo medido.
    """
    gps, info, magnitudes = validacion.vuelo_medido()
    c = condiciones_halas()
    vuelo, _ = crear_vuelo(c["lanzamiento"]["elevacion_riel_grados"])
    cohete, atm, sitio = vuelo.vehiculo, vuelo.atmosfera, c["sitio"]["altitud_m"]
    cohete.actualizar_masa(cohete.t_MECO + 1.0)
    masa = float(cohete.masa)
    cohete.actualizar_masa(0.0)

    niveles = c["viento"]["niveles"]                       # el viento sopla hacia el rumbo opuesto al de donde viene
    h = np.array([max(n["altitud_msnm"] - sitio, 0.0) for n in niveles])
    desde = np.deg2rad([n["direccion_desde_grados"] for n in niveles])
    rapidez = np.array([n["rapidez_ms"] for n in niveles])
    viento = lambda z: np.array([np.interp(z, h, -rapidez * np.sin(desde)), np.interp(z, h, -rapidez * np.cos(desde)), 0.0])
    aire = lambda z: atm.calc_propiedades(float(max(z, 0.0)))    # temperatura, densidad, presión, velocidad del sonido

    gps["xe"] = np.deg2rad(gps["lon"] - info["lon0"]) * R_Tierra * np.cos(np.deg2rad(info["lat0"]))
    gps["yn"] = np.deg2rad(gps["lat"] - info["lat0"]) * R_Tierra
    dx, dy = np.gradient(gps["xe"], gps["t"]), np.gradient(gps["yn"], gps["t"])
    norma = np.maximum(np.hypot(dx, dy), 1e-9)
    gps["ve"], gps["vn"] = gps["vh"] * dx / norma, gps["vh"] * dy / norma

    r0 = R_Tierra + sitio
    potencial = calc_gravedad(sitio) * r0 ** 2 * (1 / r0 - 1 / (r0 + gps["z"]))
    rho = np.array([aire(z)[1] for z in gps["z"]])
    sonido = np.array([aire(z)[3] for z in gps["z"]])
    v = gps[["ve", "vn", "vz"]].to_numpy()
    v_rel = v - np.array([viento(z) for z in gps["z"]])
    rapidez_rel = np.linalg.norm(v_rel, axis=1)
    gps["mach"] = rapidez_rel / sonido
    gps["e"] = 0.5 * (gps["vz"] ** 2 + gps["vh"] ** 2) + potencial
    gps["p"] = 0.5 * rho * rapidez_rel * np.einsum("ij,ij->i", v_rel, v)
    extra = dict(aire=aire, viento=viento, masa=masa, area=float(cohete.A), sitio=sitio,
                 i_apogeo=int(gps["z"].idxmax()), magnitudes=magnitudes)
    return gps, extra


def balance(gps, i0, i1, masa, curvas):
    """Balance de energía entre las muestras i0 e i1 (sin empuje).

    curvas: {nombre: función Mach -> C_D A}. Devuelve el C_D del vuelo (referido al área de
    OpenRocket) y, para cada curva, su C_D medio en el tramo y el factor por el que habría que
    multiplicarla para explicar la energía perdida.
    """
    t, p, mach = (gps[k].to_numpy()[i0:i1 + 1] for k in ("t", "p", "mach"))
    perdida = -masa * (gps["e"].iloc[i1] - gps["e"].iloc[i0])
    trabajo = trapecio(p, t)
    fila = {"desde_s": t[0], "hasta_s": t[-1], "muestras": len(t), "mach_min": mach.min(), "mach_max": mach.max(), "masa_kg": masa,
            "energia_perdida_kJ_kg": perdida / masa / 1000, "cd_vuelo": perdida / trabajo / AREA_OPENROCKET}
    for nombre, cda in curvas.items():
        con_curva = trapecio(cda(mach) * p, t)
        fila[f"cd_medio_{nombre}"] = con_curva / trabajo / AREA_OPENROCKET
        fila[f"factor_{nombre}"] = perdida / con_curva
    return fila


def caida(gps, extra, i0, cda, t_fin):
    """Masa puntual desde la posición y la velocidad medidas en la muestra i0, con el arrastre cda (Mach -> C_D A)."""
    aire, viento, masa, sitio = extra["aire"], extra["viento"], extra["masa"], extra["sitio"]

    def f(t, y):
        _, rho, _, sonido = aire(y[2])
        v_rel = y[3:] - viento(max(y[2], 0.0))
        s = np.linalg.norm(v_rel)
        a = -0.5 * rho * s * cda(s / sonido) / masa * v_rel
        a[2] -= calc_gravedad(y[2] + sitio)
        return np.r_[y[3:], a]

    y0 = gps.loc[i0, ["xe", "yn", "z", "ve", "vn", "vz"]].to_numpy(float)
    return solve_ivp(f, (float(gps["t"].iloc[i0]), t_fin), y0, rtol=1e-8, atol=1e-8, max_step=0.2, dense_output=True)


# ------------------------------------------------------------------ el simulador con otro arrastre
def simulador_con_arrastre(curva=None):
    """Vuelo con las condiciones del día y la configuración del artículo. Si se da una curva
    (mach, cd de OpenRocket), sustituye a la tabla del simulador con el mismo C_D A que en OpenRocket."""
    vuelo, estado0 = crear_vuelo(condiciones_halas()["lanzamiento"]["elevacion_riel_grados"])
    if curva is not None:
        vuelo.vehiculo._mach = np.asarray(curva["mach"], float)
        vuelo.vehiculo._cd = np.asarray(curva["cd"], float) * AREA_OPENROCKET / vuelo.vehiculo.A
    return trayectoria(integrar(vuelo, estado0, densa=True))


# ------------------------------------------------------------------ todo junto
def calcular():
    sim, orr = curva_simulador(), curva_openrocket()
    gps, extra = vuelo_sin_motor()
    masa, i_ap, n = extra["masa"], extra["i_apogeo"], len(gps)
    curvas = {"simulador": lambda m: np.interp(m, sim["mach"], sim["cd"]) * extra["area"],
              "openrocket": lambda m: np.interp(m, orr["mach"], orr["cd"]) * AREA_OPENROCKET}
    en = lambda instante: int(np.argmin(np.abs(gps["t"] - instante)))

    tramos = [("descenso", i_ap, n - 1, masa), ("descenso, masa +5 %", i_ap, n - 1, 1.05 * masa),
              ("descenso, masa -5 %", i_ap, n - 1, 0.95 * masa), ("descenso desde 50 s", en(50.0), n - 1, masa),
              ("inercia", en(T_INERCIA), i_ap, masa), ("inercia y descenso", en(T_INERCIA), n - 1, masa)]
    energia = pd.DataFrame([dict(tramo=nombre, **balance(gps, i0, i1, m, curvas)) for nombre, i0, i1, m in tramos])

    # caída desde el apogeo medido y vuelo por inercia desde T_INERCIA, con cada curva
    t_gps = gps["t"].to_numpy()
    filas, descensos = [], {}
    for nombre, cda in curvas.items():
        sol = caida(gps, extra, i_ap, cda, float(t_gps[-1]))
        y = sol.sol(t_gps[i_ap:])
        descensos[nombre] = pd.DataFrame({"t": t_gps[i_ap:], "z": y[2], "vz": y[5], "vh": np.hypot(y[3], y[4])})
        i0 = en(T_INERCIA)
        t_fino = np.linspace(t_gps[i0], t_gps[i0] + 30.0, 3001)
        yi = caida(gps, extra, i0, cda, float(t_fino[-1])).sol(t_fino)
        k = int(np.argmax(yi[2]))
        filas.append({"curva": nombre, "z_final_m": y[2, -1], "vz_final_ms": y[5, -1], "vh_final_ms": np.hypot(y[3, -1], y[4, -1]),
                      "error_z_descenso_m": float(np.sqrt(np.mean((y[2] - gps["z"].to_numpy()[i_ap:]) ** 2))),
                      "error_vz_descenso_ms": float(np.sqrt(np.mean((y[5] - gps["vz"].to_numpy()[i_ap:]) ** 2))),
                      "apogeo_desde_inercia_m": yi[2, k], "t_apogeo_desde_inercia_s": t_fino[k]})
    filas.append({"curva": "medido (GPS)", "z_final_m": gps["z"].iloc[-1], "vz_final_ms": gps["vz"].iloc[-1], "vh_final_ms": gps["vh"].iloc[-1],
                  "apogeo_desde_inercia_m": extra["magnitudes"]["apogeo"], "t_apogeo_desde_inercia_s": extra["magnitudes"]["t_apogeo"]})
    pruebas = pd.DataFrame(filas)

    # el simulador con el arrastre de OpenRocket, junto a OpenRocket y al vuelo
    z_final = float(gps["z"].iloc[-1])
    columnas = {"Medido (GPS)": extra["magnitudes"],
                "Simulador": validacion.magnitudes(simulador_con_arrastre(), z_final),
                "Simulador con el arrastre de OpenRocket": validacion.magnitudes(simulador_con_arrastre(orr), z_final)}
    if os.path.exists(openrocket.RUTA_EXPORTACION):
        columnas["OpenRocket"] = validacion.magnitudes(openrocket.leer(), z_final)
    programas = pd.DataFrame(columnas).rename(index=dict(validacion.MAGNITUDES)).loc[[nombre for _, nombre in validacion.MAGNITUDES]]
    return dict(curvas=comparar_curvas(), energia=energia, pruebas=pruebas, programas=programas, descensos=descensos, gps=gps, extra=extra)


def dibujar(r):
    """Las dos curvas con el coeficiente que pide el vuelo (a) y el descenso medido con cada curva (b)."""
    sim, orr, gps, i_ap = curva_simulador(), curva_openrocket(), r["gps"], r["extra"]["i_apogeo"]
    e = r["energia"].set_index("tramo")
    sim, orr = sim[sim["mach"] <= 1.2], orr[orr["mach"] <= 1.2]      # el vuelo no pasa de Mach 1
    nota = plt.rcParams["legend.fontsize"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.8), gridspec_kw=dict(wspace=0.5))

    m0, m1 = e.loc["descenso", "mach_min"], e.loc["descenso", "mach_max"]
    a.fill_between([m0, m1], e.loc["descenso, masa -5 %", "cd_vuelo"], e.loc["descenso, masa +5 %", "cd_vuelo"], color=MEDIDO, alpha=0.18, linewidth=0)
    a.plot([m0, m1], [e.loc["descenso", "cd_vuelo"]] * 2, color=MEDIDO, marker="None", linewidth=1.4)
    a.plot(orr["mach"], orr["cd"], color=OPENROCKET, marker="None", linestyle=(0, (5, 2)))
    a.plot(sim["mach"], sim["cd"], color=SIMULADOR, marker="None")
    a.set_xlim(0, 1.25)
    a.set_ylim(0.28, 0.70)
    a.set_xlabel("Número de Mach")
    a.set_ylabel("Coeficiente de arrastre")
    a.set_title("OpenRocket da más arrastre\nque la tabla bajo Mach 1", loc="left")
    a.text(0.20, 0.545, "OpenRocket", color=OPENROCKET, ha="left", va="bottom", fontsize=nota)
    a.text(0.33, 0.398, "tabla del\nsimulador", color=SIMULADOR, ha="left", va="bottom", fontsize=nota)
    a.text(0.24, 0.322, "vuelo real (descenso)", color=MEDIDO, ha="left", va="top", fontsize=nota)

    for nombre, color, estilo in (("openrocket", OPENROCKET, (0, (5, 2))), ("simulador", SIMULADOR, "-")):
        b.plot(r["descensos"][nombre]["t"], r["descensos"][nombre]["vz"], color=color, marker="None", linestyle=estilo)
    b.plot(gps["t"].iloc[i_ap:], gps["vz"].iloc[i_ap:], linestyle="None", marker="o", markersize=4.2, color=MEDIDO,
           markeredgecolor="white", markeredgewidth=0.6, zorder=5)
    b.set_xlim(37, 97)
    b.set_ylim(-315, 15)
    b.set_xlabel("Tiempo desde el despegue (s)")
    b.set_ylabel("Velocidad vertical (m/s)")
    b.set_title("En el descenso, el vuelo sigue\nla curva de la tabla", loc="left")
    fin = lambda nombre: float(r["descensos"][nombre]["vz"].iloc[-1])
    b.text(82.4, fin("openrocket") + 8, "OpenRocket", color=OPENROCKET, ha="left", va="center", fontsize=nota)
    b.text(82.4, fin("simulador") - 10, "tabla", color=SIMULADOR, ha="left", va="center", fontsize=nota)
    b.text(40, -272, "GPS (un punto\npor segundo)", color=MEDIDO, ha="left", va="center", fontsize=nota)
    for eje, letra in ((a, "a"), (b, "b")):
        eje.text(-0.2, 1.03, letra, transform=eje.transAxes, fontweight="bold", fontsize=plt.rcParams["axes.titlesize"] + 1, ha="left", va="bottom")
    return fig


if __name__ == "__main__":
    os.makedirs(TABLAS, exist_ok=True)
    r = calcular()
    r["curvas"].round(4).to_csv(os.path.join(TABLAS, "arrastre_curvas.csv"), index=False)
    r["energia"].round(4).to_csv(os.path.join(TABLAS, "arrastre_vuelo.csv"), index=False)
    r["pruebas"].round(3).to_csv(os.path.join(TABLAS, "arrastre_caida.csv"), index=False)
    r["programas"].round(2).to_csv(os.path.join(TABLAS, "arrastre_programas.csv"))

    pd.set_option("display.width", 250)
    c = r["curvas"]
    print("C_D en las dos curvas:")
    print(c[c["mach"].round(2).isin([0.03, 0.09, 0.21, 0.3, 0.51, 0.69, 0.81, 0.9, 0.99, 1.05, 1.2, 2.01, 3.0])].round(3).to_string(index=False))
    if os.path.exists(openrocket.RUTA_EXPORTACION):
        diferencia, m_min, m_max = cd_de_la_corrida()
        print(f"\nLa corrida de OpenRocket con las condiciones del día usa esa misma curva: diferencia máxima {diferencia:.4f} entre Mach {m_min:.2f} y {m_max:.2f}")
    print("\nBalance de energía con el GPS (factor = por cuánto hay que multiplicar la curva para explicar la pérdida medida):")
    print(r["energia"].round(3).to_string(index=False))
    e = r["energia"].set_index("tramo").loc["descenso"]
    print(f"\nMasa con la que el arrastre de OpenRocket explicaría el descenso: {e['masa_kg'] / e['factor_openrocket']:.1f} kg")
    print("\nCaída desde el apogeo medido y vuelo por inercia desde %.1f s:" % T_INERCIA)
    print(r["pruebas"].round(2).to_string(index=False))
    print("\nLos dos programas:")
    print(r["programas"].round(2).to_string())
    aplicar()
    guardar(dibujar(r), FIGURAS, "fig_arrastre")
    print("\ntablas en", TABLAS, "y figura en", FIGURAS)
