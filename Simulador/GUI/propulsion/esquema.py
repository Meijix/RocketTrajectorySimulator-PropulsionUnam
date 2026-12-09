"""Dibujo del cohete con matplotlib, como un plano: perfil exterior, piezas internas
punteadas, eje del cohete y los símbolos del CG y el CP con el margen estático entre ellos."""
import matplotlib.patches as patches
import numpy as np

from .componentes import COMPONENTES, TUBOS
from .tema import Tema

EXAGERACION = 3.4   # cuántas veces se estira el eje vertical respecto al horizontal
NOMBRES = {c.clave: c.nombre for c in COMPONENTES}


def perfil_nariz(forma, largo, radio, puntos=40):
    """Radio de la nariz a lo largo de su eje, desde la punta. Devuelve (x, r)."""
    x = np.linspace(0, largo, puntos)
    forma = str(forma).lower()
    if "c" == forma[:1] and "ni" in forma:                       # cónico
        r = radio * x / largo
    elif "el" in forma:                                          # elíptico
        r = radio * np.sqrt(np.clip(1 - ((largo - x) / largo) ** 2, 0, 1))
    elif "par" in forma:                                         # parabólico
        s = x / largo
        r = radio * (2 * s - s ** 2)
    else:                                                        # ojiva tangente
        rho = (radio ** 2 + largo ** 2) / (2 * radio)
        r = np.sqrt(np.clip(rho ** 2 - (largo - x) ** 2, 0, None)) + radio - rho
    return x, np.clip(r, 0, radio)


def dibujar_cohete(ax, valor, seleccion, estabilidad, forma_nariz="ogiva"):
    """Dibuja el cohete acostado, con la nariz a la izquierda. Devuelve la longitud total.

    valor(nombre) da el número de un parámetro. Cada pieza es un parche con `gid` igual a la
    clave del componente, para saber cuál se tocó.
    """
    ax.clear()
    oscuro, claro, borde = Tema.PIEZA_OSCURA, Tema.PIEZA_CLARA, Tema.TENUE

    def parche(clave, puntos, relleno, orden=2, **estilo):
        elegida = clave == seleccion
        estilo.setdefault("edgecolor", Tema.ACENTO if elegida else borde)
        estilo.setdefault("linewidth", 1.6 if elegida else 0.7)
        ax.add_patch(patches.Polygon(puntos, closed=True, facecolor=Tema.ACENTO if elegida else relleno,
                                     zorder=orden, gid=clave, joinstyle="round", **estilo))

    def rectangulo(z, largo, radio):
        return [(z, radio), (z + largo, radio), (z + largo, -radio), (z, -radio)]

    # Nariz, con la geometría elegida
    z0, largo, radio = valor("nose_pos_z"), valor("nose_len"), valor("nose_diam") / 2
    x, r = perfil_nariz(forma_nariz, largo, radio)
    parche("nose", list(zip(z0 + x, r)) + list(zip(z0 + x[::-1], -r[::-1])), oscuro)
    total, radio_max = z0 + largo, radio

    # Tubos del fuselaje: el frente oscuro, la cola clara y el transferidor punteado, como el cohete real
    tonos = {"coples": oscuro, "tubo_recup": oscuro, "transfer": oscuro, "tanque_vacio": claro,
             "valvulas": claro, "cc": claro}
    for pref in TUBOS:
        z, largo, r = valor(f"{pref}_pos_z"), valor(f"{pref}_len"), valor(f"{pref}_diam_ext") / 2
        trama = dict(hatch="....", edgecolor=Tema.TENUE) if pref == "transfer" and seleccion != pref else {}
        parche(pref, rectangulo(z, largo, r), tonos[pref], **trama)
        total, radio_max = max(total, z + largo), max(radio_max, r)

    z, largo = valor("bt_pos_z"), valor("bt_len")
    r1, r2 = valor("bt_diam_front") / 2, valor("bt_diam_rear") / 2
    parche("bt", [(z, r1), (z + largo, r2), (z + largo, -r2), (z, -r1)], claro)
    total = max(total, z + largo)

    alto_aletas = radio_max
    if valor("fin_num") > 0:
        z, raiz, punta = valor("fin_pos_z"), valor("fin_root_chord"), valor("fin_tip_chord")
        ancho, retraso, r = valor("fin_span"), valor("fin_xr"), valor("cc_diam_ext") / 2
        aleta = [(z, r), (z + raiz, r), (z + retraso + punta, r + ancho), (z + retraso, r + ancho)]
        parche("fin", aleta, claro, orden=1)
        parche("fin", [(x, -y) for x, y in aleta], claro, orden=1)
        total, alto_aletas = max(total, z + max(raiz, retraso + punta)), r + ancho

    # Piezas internas y propelentes: contorno punteado del color de su grupo, con su nombre si cabe
    internas = [("avionics", "avionics_len", "AZUL"), ("cu", "cu_len", "AZUL"), ("drogue", "drogue_len", "AZUL"),
                ("main", "main_len", "AZUL"), ("oxidante", "oxidante_len", "ROJO"), ("grano", "grano_length", "ROJO")]
    if valor("motor_mass_inert") > 0:
        internas.append(("motor", "motor_len", "AZUL"))
    alto_interno = radio_max * 0.55
    for clave, nombre_largo, grupo in internas:
        z, largo = valor(f"{clave}_pos_z"), valor(nombre_largo)
        color = getattr(Tema, grupo)
        relleno = getattr(Tema, f"{grupo}_SUAVE")
        parche(clave, rectangulo(z, largo, alto_interno), relleno, orden=3, edgecolor=color,
               linestyle=(0, (3, 2)) if clave != seleccion else "solid")
        nombre = NOMBRES.get(clave, clave)
        if largo > 0.045 * len(nombre) * (total / 4.3):
            # Arriba del eje, para que no lo tapen los símbolos del CG y el CP
            ax.text(z + largo / 2, alto_interno * 0.5, nombre, fontsize=7, ha="center", va="center", zorder=6,
                    color=Tema.SOBRE_ACENTO if clave == seleccion else Tema.TEXTO)

    # Eje del cohete
    ax.plot([-0.05, total + 0.08], [0, 0], color=Tema.TENUE, linewidth=0.6, linestyle=(0, (8, 3, 1, 3)), zorder=5)

    # CG y CP: símbolos sobre el eje, su posición arriba y el margen estático debajo
    tope = alto_aletas * 1.35
    if estabilidad:
        cg, cp = estabilidad["cg"], estabilidad["cp"]
        for nombre, posicion, color, ha in (("CG", cg, Tema.AZUL, "right"), ("CP", cp, Tema.ROJO, "left")):
            ax.plot([posicion, posicion], [0, tope * 0.92], color=color, linewidth=0.8, linestyle=(0, (2, 2)), zorder=4)
            ax.text(posicion + (-0.03 if ha == "right" else 0.03), tope * 0.92, f"{nombre}  {posicion:.2f} m",
                    color=color, fontsize=8.5, fontweight="bold", ha=ha, va="center", zorder=6)
        # Símbolo del CG: círculo con una cruz; del CP: círculo con un punto
        ax.plot(cg, 0, marker="o", markersize=12, markerfacecolor=Tema.PANEL, markeredgecolor=Tema.AZUL,
                markeredgewidth=1.6, zorder=7)
        ax.plot([cg], [0], marker="+", markersize=10, color=Tema.AZUL, markeredgewidth=1.6, zorder=8)
        ax.plot(cp, 0, marker="o", markersize=12, markerfacecolor=Tema.PANEL, markeredgecolor=Tema.ROJO,
                markeredgewidth=1.6, zorder=7)
        ax.plot(cp, 0, marker="o", markersize=3.5, color=Tema.ROJO, zorder=8)

        abajo = -alto_aletas * 1.2
        ax.annotate("", xy=(cg, abajo), xytext=(cp, abajo), zorder=6,
                    arrowprops=dict(arrowstyle="|-|", color=Tema.TENUE, linewidth=0.9, mutation_scale=4))
        ax.text((cg + cp) / 2, abajo - alto_aletas * 0.12, f"margen {estabilidad['margen']:.2f} cal",
                color=Tema.TEXTO_2, fontsize=8, ha="center", va="top", zorder=6)

    # Plano: solo la regla de distancias abajo, sin marco
    # El cohete llena el ancho; el alto se calcula con la forma del panel para que el eje vertical
    # quede estirado EXAGERACION veces (o más, si el dibujo no cabe)
    x0, x1 = -0.12, total + 0.15
    y0, y1 = -alto_aletas * 1.7, tope * 1.15
    caja = ax.get_position(original=True)
    ancho_fig, alto_fig = ax.figure.get_size_inches()
    alto_relativo = (caja.height * alto_fig) / (caja.width * ancho_fig)
    falta = (x1 - x0) * alto_relativo / EXAGERACION - (y1 - y0)
    if falta > 0:
        y0, y1 = y0 - falta / 2, y1 + falta / 2
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_facecolor(ax.figure.get_facecolor())
    ax.set_yticks([])
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
    ax.spines["bottom"].set_color(Tema.BORDE_CAMPO)
    ax.tick_params(axis="x", colors=Tema.TENUE, labelsize=8, length=3)
    ax.set_xlabel("Distancia desde la punta de la nariz (m)", color=Tema.TENUE, fontsize=8)
    ax.grid(False)
    return total
