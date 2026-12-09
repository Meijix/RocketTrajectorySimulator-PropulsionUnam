"""Figura de la sección 5: vuelo medido contra la simulación.

Lee lo que deja validacion.py en tablas/.   Uso:   python -m articulo_boletin.figura_validacion
"""
import os

import pandas as pd

from articulo_boletin.estilo import MEDIDO, OPENROCKET, SIMULADOR, TINTA_2, aplicar, guardar, plt
from articulo_boletin.validacion import TABLAS

FIGURAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")


def figura():
    gps = pd.read_csv(os.path.join(TABLAS, "vuelo_medido.csv"))
    sim = pd.read_csv(os.path.join(TABLAS, "trayectoria_simulada.csv"))
    sim = sim[sim["t"] <= 84]
    ruta_or = os.path.join(TABLAS, "trayectoria_openrocket.csv")     # solo existe si ya se corrió OpenRocket con las condiciones del día
    openrocket = pd.read_csv(ruta_or) if os.path.exists(ruta_or) else None
    paneles = [("z", "Altura sobre\nla plataforma (m)"), ("vz", "Velocidad\nvertical (m/s)"), ("dist", "Distancia\nhorizontal (m)")]

    fig, ejes = plt.subplots(3, 1, figsize=(7.2, 8.6), sharex=True, gridspec_kw=dict(hspace=0.12))
    for ax, (columna, etiqueta) in zip(ejes, paneles):
        if openrocket is not None:
            ax.plot(openrocket["t"], openrocket[columna], color=OPENROCKET, marker="None", linestyle=(0, (5, 2)), label="OpenRocket")
        ax.plot(sim["t"], sim[columna], color=SIMULADOR, marker="None", label="Simulador")
        ax.plot(gps["t"], gps[columna], linestyle="None", marker="o", markersize=4.6, color=MEDIDO,
                markeredgecolor="white", markeredgewidth=0.6, label="Medido (GPS)", zorder=5)
        ax.set_ylabel(etiqueta)
        ax.set_xlim(0, 85)
    ejes[1].axhline(0, color=TINTA_2, linewidth=0.8)
    ejes[0].set_ylim(0, 8000)
    ejes[2].set_ylim(0, 5000)
    ejes[2].set_xlabel("Tiempo desde el despegue (s)")
    asas, nombres = ejes[0].get_legend_handles_labels()
    ejes[0].legend(asas[::-1], nombres[::-1], loc="lower center", handlelength=1.8, borderaxespad=0.8)
    guardar(fig, FIGURAS, "fig5_validacion")


if __name__ == "__main__":
    aplicar()
    figura()
    print("figura en", FIGURAS)
