"""Figuras de la sección 3: convergencia y trabajo-precisión en el problema P3.

Lee tablas/casos_referencia.csv.   Uso:   python -m articulo_boletin.figuras_referencia
"""
import os

import numpy as np
import pandas as pd

from articulo_boletin.casos_referencia import PISO, TABLAS
from articulo_boletin.estilo import ESTILO, ORDEN, TINTA_2, aplicar, guardar, plt

FIGURAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")


def _piso(ax, x_texto):
    ax.axhspan(1e-14, PISO, color="#f1f1f1", zorder=0)
    ax.text(x_texto, 2.5e-13, "redondeo", color=TINTA_2, fontsize=9.5, va="center")


def _guia(ax, x0, x1, y0, orden, texto, x_texto, y_texto):
    """Recta de pendiente dada, como guía del orden teórico."""
    xs = np.array([x0, x1])
    ax.plot(xs, y0 * (xs / x0) ** orden, color=TINTA_2, linewidth=1.0, marker="None", zorder=1)
    ax.text(x_texto, y_texto, texto, color=TINTA_2, fontsize=9.5, va="center", ha="center")


def figura_convergencia(df, clave="P3"):
    """Error de posición contra el paso: paso fijo y paso máximo (líneas), paso libre (marcas a la derecha)."""
    d = df[df["problema"] == clave]
    fig, ax = plt.subplots(figsize=(7.2, 5.0))
    x_libre = {"DOP853": 1.15, "DOPRI5": 1.48, "BDF": 1.9, "LSODA": 2.45}   # separados para que no se encimen
    for m in ORDEN:
        e = ESTILO[m]
        sub = d[(d["metodo"] == m) & d["modo"].isin(["paso fijo", "paso máximo"])].sort_values("dt")
        ax.plot(sub["dt"], np.clip(sub["error_pos"], PISO / 4, None), color=e["color"], marker=e["marker"], label=e["nombre"])
        libre = d[(d["metodo"] == m) & (d["modo"] == "paso libre")]
        if len(libre):
            ax.plot([x_libre[m]], libre["error_pos"], color=e["color"], marker=e["marker"], markersize=9,
                    markeredgecolor="white", markeredgewidth=1.2, linestyle="None")
    _piso(ax, 0.0085)
    _guia(ax, 0.02, 0.08, 2.2e-2, 1, "orden 1", 0.047, 1.6e-2)
    _guia(ax, 0.02, 0.06, 2e-8, 4, "orden 4", 0.05, 2.2e-8)
    ax.axvline(0.85, color=TINTA_2, linewidth=0.8)
    ax.text(1.68, 2.2e1, "paso libre", ha="center", va="bottom", fontsize=10, color=TINTA_2)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(0.0075, 3.2); ax.set_ylim(1e-13, 1e2)
    ax.set_xticks([0.01, 0.02, 0.05, 0.1, 0.2, 0.5]); ax.set_xticklabels(["0.01", "0.02", "0.05", "0.1", "0.2", "0.5"])
    ax.minorticks_off()
    ax.set_yticks([10.0 ** k for k in range(-12, 3, 2)])
    ax.set_xlabel("Paso de tiempo Δt (s): paso fijo o paso máximo")
    ax.set_ylabel("Error de posición (m)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, columnspacing=1.6, handlelength=2.2)
    guardar(fig, FIGURAS, "fig3a_convergencia")


def figura_trabajo_precision(df, clave="P3"):
    """Error de posición contra evaluaciones de f: paso fijo (6 pasos) y adaptativos en paso libre (3 tolerancias)."""
    d = df[df["problema"] == clave]
    fig, ax = plt.subplots(figsize=(7.2, 5.0))
    for m in ORDEN:
        e = ESTILO[m]
        if m in ("Euler", "RK4"):
            sub = d[(d["metodo"] == m) & (d["modo"] == "paso fijo")].sort_values("nfev")
        else:
            sub = d[(d["metodo"] == m) & d["modo"].isin(["paso libre", "barrido de tolerancia"])].sort_values("nfev")
        ax.plot(sub["nfev"], np.clip(sub["error_pos"], PISO / 4, None), color=e["color"], marker=e["marker"], label=e["nombre"])
    _piso(ax, 11)
    ax.axhline(1e-3, color=TINTA_2, linewidth=0.8)
    ax.text(2650, 1.5e-3, "1 mm", color=TINTA_2, fontsize=9.5, va="bottom", ha="right")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(9, 3000); ax.set_ylim(1e-13, 1e2)
    ax.set_yticks([10.0 ** k for k in range(-12, 3, 2)])
    ax.set_xlabel("Evaluaciones de f")
    ax.set_ylabel("Error de posición (m)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, columnspacing=1.6, handlelength=2.2)
    guardar(fig, FIGURAS, "fig3b_trabajo_precision")


if __name__ == "__main__":
    aplicar()
    datos = pd.read_csv(os.path.join(TABLAS, "casos_referencia.csv"))
    figura_convergencia(datos)
    figura_trabajo_precision(datos)
    print("figuras en", FIGURAS)
