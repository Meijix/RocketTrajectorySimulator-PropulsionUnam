"""Figura de trabajo contra precisión en el vuelo completo del Xitle II.

Lee tablas/rigidez_integradores.csv (lo genera rigidez.py).
Uso:   python -m articulo_boletin.figura_integradores_vuelo
"""
import os

import pandas as pd

from articulo_boletin.estilo import ESTILO, ORDEN, TINTA_2, aplicar, guardar, plt
from articulo_boletin.rigidez import TABLAS

FIGURAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")


def figura():
    d = pd.read_csv(os.path.join(TABLAS, "rigidez_integradores.csv")).dropna(subset=["evaluaciones"])
    d = d[d["error_rms_m"] < 1e3]                     # sin las corridas que se saltaron el encendido
    fig, ax = plt.subplots(figsize=(7.2, 5.0))
    for m in ORDEN:
        e = ESTILO[m]
        barrido = d[(d["metodo"] == m) & (d["modo"].str.startswith("paso máximo 1 s") | d["modo"].str.startswith("paso fijo"))]
        ax.plot(barrido.sort_values("evaluaciones")["evaluaciones"], barrido.sort_values("evaluaciones")["error_rms_m"],
                color=e["color"], marker=e["marker"], label=e["nombre"])
        tope = d[(d["metodo"] == m) & (d["modo"] == "paso máximo 0.01 s")]
        if len(tope):                                  # la misma fórmula con paso máximo de 0.01 s: marca hueca
            ax.plot(tope["evaluaciones"], tope["error_rms_m"], linestyle="None", marker=e["marker"], markersize=10,
                    markerfacecolor="white", markeredgecolor=e["color"], markeredgewidth=2.2)
    ax.text(8.0e4, 0.045, "marcas huecas:\npaso máximo de 0.01 s", ha="center", va="center", fontsize=9.5, color=TINTA_2)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(1.2e3, 2e5); ax.set_ylim(5e-4, 2e2)
    ax.set_xlabel("Evaluaciones de las derivadas")
    ax.set_ylabel("Error de posición en el vuelo (m)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, columnspacing=1.6, handlelength=2.2)
    guardar(fig, FIGURAS, "fig_vuelo_trabajo_precision")


if __name__ == "__main__":
    aplicar()
    figura()
    print("figura en", FIGURAS)
