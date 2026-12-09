"""Estilo común de las figuras del artículo: un color y un marcador fijos por método."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# Color y marcador de cada método, siempre los mismos en todas las figuras.
# (Paleta comprobada para daltonismo; el marcador distingue a los métodos también en gris.)
ESTILO = {
    "DOP853": dict(color="#257de0", marker="o", nombre="Dormand–Prince 8(5,3)"),
    "DOPRI5": dict(color="#f47230", marker="s", nombre="Dormand–Prince 5(4)"),
    "RK4":    dict(color="#00b894", marker="^", nombre="Runge–Kutta 4"),
    "Euler":  dict(color="#f2a600", marker="D", nombre="Euler"),
    "BDF":    dict(color="#ee7fac", marker="v", nombre="BDF"),
    "LSODA":  dict(color="#008a17", marker="P", nombre="LSODA"),
}
ORDEN = ["DOP853", "DOPRI5", "RK4", "Euler", "BDF", "LSODA"]
TINTA, TINTA_2, REJILLA = "#191919", "#666666", "#e3e3e3"
MEDIDO, SIMULADOR, OPENROCKET = "#191919", "#257de0", "#f47230"


def aplicar():
    plt.rcParams.update({
        "font.size": 11, "axes.labelsize": 12, "axes.titlesize": 12, "legend.fontsize": 10,
        "xtick.labelsize": 10.5, "ytick.labelsize": 10.5,
        "font.family": "DejaVu Sans", "axes.edgecolor": TINTA_2, "axes.labelcolor": TINTA,
        "xtick.color": TINTA_2, "ytick.color": TINTA_2, "text.color": TINTA,
        "axes.grid": True, "grid.color": REJILLA, "grid.linewidth": 0.8, "grid.linestyle": "-",
        "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
        "lines.linewidth": 2.0, "lines.markersize": 7.5, "lines.markeredgecolor": "white",
        "lines.markeredgewidth": 1.2, "legend.frameon": False,
        "savefig.dpi": 300, "savefig.bbox": "tight", "figure.dpi": 110,
        "axes.formatter.use_locale": False,
    })


def guardar(fig, carpeta, nombre):
    """Guarda la figura en PNG (300 dpi) y en PDF."""
    import os
    os.makedirs(carpeta, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(carpeta, f"{nombre}.{ext}"))
    plt.close(fig)
