"""Base común de las escenas del video: colores, letras, narración y piezas que se repiten.

Los colores y las letras son los de la interfaz PropulsionGUI en modo oscuro
(Simulador/GUI/propulsion/tema.py).
"""
import hashlib
import json
import textwrap
import os
import re
from contextlib import contextmanager

import numpy as np
from manim import *

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
AUDIO = os.path.join(AQUI, "audio")
TIEMPOS = os.path.join(AQUI, "tiempos")

FONDO, PANEL, PANEL_2, BORDE = "#000000", "#111111", "#1A1A1A", "#2E2E2E"
TEXTO, TEXTO_2, TENUE, APAGADO = "#F2F2F2", "#D0D0D0", "#A6A6A6", "#5A5A5A"
ACENTO, AMARILLO, VERDE, ROJO, AZUL = "#F2A33A", "#F5D84A", "#3DDC4B", "#E8392B", "#4C7DF0"
MORADO, CIAN = "#B07CF0", "#4CC9D8"
F_TEXTO, F_TITULO, F_MONO = "Inter", "Futura", "Menlo"

config.background_color = FONDO
PAUSA = 0.45          # silencio después de cada frase narrada [s]
LETRAS_POR_SEGUNDO = 15.5   # para estimar la duración de una frase sin audio (borradores)

with open(os.path.join(AQUI, "datos", "datos.json"), encoding="utf-8") as _f:
    DATOS = json.load(_f)
try:
    with open(os.path.join(AUDIO, "duraciones.json"), encoding="utf-8") as _f:
        DURACIONES = json.load(_f)
except OSError:
    DURACIONES = {}


def huella(texto):
    return hashlib.sha1(" ".join(texto.split()).encode("utf-8")).hexdigest()[:14]


# ------------------------------------------------------------------ texto
def T(texto, tam=26, color=TEXTO, negrita=False, fuente=F_TEXTO, **kw):
    return Text(texto, font=fuente, font_size=tam, color=color, weight=BOLD if negrita else NORMAL, **kw)


def Tit(texto, tam=40, color=TEXTO):
    return Text(texto.upper(), font=F_TITULO, font_size=tam, color=color, weight=BOLD)


def Mono(texto, tam=20, color=TEXTO_2, **kw):
    return Text(texto, font=F_MONO, font_size=tam, color=color, **kw)


def M(*tex, tam=38, color=TEXTO, **kw):
    return MathTex(*tex, font_size=tam, color=color, **kw)


def parrafo(lineas, tam=24, color=TEXTO_2, sep=0.16, **kw):
    """Varias líneas de texto alineadas a la izquierda."""
    grupo = VGroup(*[T(l, tam=tam, color=color, **kw) for l in lineas])
    grupo.arrange(DOWN, aligned_edge=LEFT, buff=sep)
    return grupo


def vinetas(items, tam=24, color=TEXTO_2, sep=0.26, marca=ACENTO):
    """Lista con un cuadro de color delante de cada renglón. Un renglón puede ser una lista de líneas."""
    filas = VGroup()
    for item in items:
        lineas = [item] if isinstance(item, str) else item
        texto = parrafo(lineas, tam=tam, color=color, sep=0.1)
        cuadro = Square(0.11, color=marca, fill_color=marca, fill_opacity=1, stroke_width=0)
        cuadro.next_to(texto[0], LEFT, buff=0.22)
        filas.add(VGroup(cuadro, texto))
    filas.arrange(DOWN, aligned_edge=LEFT, buff=sep)
    return filas


# ------------------------------------------------------------------ cajas
def panel(ancho, alto, relleno=PANEL, borde=BORDE, radio=0.1, grosor=1.5):
    return RoundedRectangle(width=ancho, height=alto, corner_radius=radio, stroke_color=borde, stroke_width=grosor,
                            fill_color=relleno, fill_opacity=1)


def tarjeta(titulo, lineas, ancho=4.0, color=ACENTO, tam=20, tam_titulo=20, alto=None):
    """Caja con un título de color y unas líneas de texto."""
    cabeza = Tit(titulo, tam=tam_titulo, color=color)
    cuerpo = parrafo(lineas, tam=tam, color=TEXTO_2, sep=0.12)
    contenido = VGroup(cabeza, cuerpo).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
    caja = panel(max(ancho, contenido.width + 0.5), alto or contenido.height + 0.5)
    contenido.move_to(caja).align_to(caja, LEFT).shift(RIGHT * 0.25)
    contenido.align_to(caja, UP).shift(DOWN * 0.25)
    linea = Line(caja.get_corner(UL) + RIGHT * 0.1, caja.get_corner(UR) + LEFT * 0.1, color=color, stroke_width=2.5)
    return VGroup(caja, linea, contenido)


def caja_texto(texto, tam=22, color=TEXTO, relleno=PANEL, borde=BORDE, margen=0.22, negrita=False, ancho=None, fuente=F_TEXTO):
    """Rótulo dentro de una caja (para diagramas)."""
    lineas = texto.split("\n")
    t = VGroup(*[T(l, tam=tam, color=color, negrita=negrita, fuente=fuente) for l in lineas]).arrange(DOWN, buff=0.08)
    caja = panel(max(ancho or 0, t.width + 2 * margen), t.height + 2 * margen, relleno=relleno, borde=borde)
    t.move_to(caja)
    return VGroup(caja, t)


def caber(m, ancho=13.3, alto=None):
    """Encoge un objeto si no cabe en el ancho (y el alto) dados. Lo devuelve."""
    if m.width > ancho:
        m.scale(ancho / m.width)
    if alto and m.height > alto:
        m.scale(alto / m.height)
    return m


def codigo(texto, tam=18, ancho=None, color=TEXTO_2):
    """Bloque de código o de comandos."""
    renglones = texto.split("\n")
    lineas = VGroup(*[Mono(l.strip() if l.strip() else ".", tam=tam, color=(APAGADO if l.strip().startswith("#") else color))
                      for l in renglones])
    lineas.arrange(DOWN, aligned_edge=LEFT, buff=0.1)
    letra = Mono("MMMMMMMMMM", tam=tam).width / 10          # Pango quita los espacios iniciales: la sangría se pone a mano
    for l, m in zip(renglones, lineas):
        m.shift(RIGHT * letra * (len(l) - len(l.lstrip(" "))))
        if not l.strip():
            m.set_opacity(0)
    caja = panel((ancho or lineas.width + 0.7), lineas.height + 0.5, relleno="#0A0A0A")
    lineas.move_to(caja).align_to(caja, LEFT).shift(RIGHT * 0.3)
    return VGroup(caja, lineas)


def tabla(filas, anchos, tam=20, alto_fila=0.48, color_cabeza=ACENTO, alineacion=None, colores=None):
    """Tabla sencilla. `filas[0]` es el encabezado. Devuelve un VGroup con .filas (lista de VGroup)."""
    alineacion = alineacion or ["l"] + ["r"] * (len(anchos) - 1)
    total = sum(anchos)
    grupo, lista = VGroup(), []
    for i, fila in enumerate(filas):
        renglon = VGroup()
        x = -total / 2
        for j, (celda, ancho) in enumerate(zip(fila, anchos)):
            color = color_cabeza if i == 0 else (colores[i][j] if colores and colores[i] and colores[i][j] else TEXTO_2)
            t = celda if isinstance(celda, Mobject) else T(str(celda), tam=tam * (0.85 if i == 0 else 1), color=color, negrita=(i == 0))
            if alineacion[j] == "l":
                t.move_to([x + 0.12 + t.width / 2, -i * alto_fila, 0])
            elif alineacion[j] == "r":
                t.move_to([x + ancho - 0.12 - t.width / 2, -i * alto_fila, 0])
            else:
                t.move_to([x + ancho / 2, -i * alto_fila, 0])
            renglon.add(t)
            x += ancho
        raya = Line([-total / 2, -i * alto_fila - alto_fila / 2, 0], [total / 2, -i * alto_fila - alto_fila / 2, 0],
                    color=(TENUE if i == 0 else BORDE), stroke_width=1.2 if i == 0 else 0.8)
        renglon.add(raya)
        lista.append(renglon)
        grupo.add(renglon)
    grupo.filas = lista
    grupo.move_to(ORIGIN)
    return grupo


def flecha(a, b, color=TENUE, grosor=2.5, punta=0.18, **kw):
    return Arrow(a, b, color=color, stroke_width=grosor, buff=0.08, tip_length=punta,
                 max_tip_length_to_length_ratio=0.5, max_stroke_width_to_length_ratio=20, **kw)


# ------------------------------------------------------------------ gráficas
def ejes(x_rango, y_rango, ancho=6.0, alto=3.4, xlabel=None, ylabel=None, tam=16, numeros=True, decimales=(0, 0)):
    # Los ejes se construyen desde cero y se desplazan, para que siempre se crucen en la esquina inferior izquierda
    x0, y0 = x_rango[0], y_rango[0]
    ax = Axes(x_range=[0, x_rango[1] - x0, x_rango[2]], y_range=[0, y_rango[1] - y0, y_rango[2]], x_length=ancho, y_length=alto,
              tips=False, axis_config={"color": APAGADO, "stroke_width": 1.5, "include_ticks": True, "tick_size": 0.05})
    original = ax.coords_to_point
    ax.c2p = lambda x, y, z=0: original(x - x0, y - y0)
    grupo = VGroup(ax)
    if numeros:
        for valor in np.arange(x_rango[0], x_rango[1] + 1e-9, x_rango[2]):
            n = T(f"{valor:.{decimales[0]}f}", tam=tam, color=TENUE).next_to(ax.c2p(valor, y_rango[0]), DOWN, buff=0.12)
            grupo.add(n)
        for valor in np.arange(y_rango[0], y_rango[1] + 1e-9, y_rango[2]):
            n = T(f"{valor:.{decimales[1]}f}", tam=tam, color=TENUE).next_to(ax.c2p(x_rango[0], valor), LEFT, buff=0.12)
            grupo.add(n)
    if xlabel:
        grupo.add(T(xlabel, tam=tam + 2, color=TENUE).next_to(ax.c2p((x_rango[0] + x_rango[1]) / 2, y_rango[0]), DOWN, buff=0.48))
    if ylabel:
        rot = T(ylabel, tam=tam + 2, color=TENUE).rotate(PI / 2)
        rot.next_to(ax.c2p(x_rango[0], (y_rango[0] + y_rango[1]) / 2), LEFT, buff=0.75)
        grupo.add(rot)
    grupo.ax = ax
    return grupo


def curva(ax, xs, ys, color=ACENTO, grosor=3.0, maximo=500):
    xs, ys = np.asarray(xs, dtype=float), np.asarray(ys, dtype=float)
    if len(xs) > maximo:
        idx = np.unique(np.linspace(0, len(xs) - 1, maximo).astype(int))
        xs, ys = xs[idx], ys[idx]
    linea = VMobject(stroke_color=color, stroke_width=grosor)
    linea.set_points_as_corners([ax.c2p(x, y) for x, y in zip(xs, ys)])
    return linea


def rejilla(ax, xs, ys, x_rango, y_rango):
    """Líneas tenues de fondo en los valores dados."""
    g = VGroup()
    for x in xs:
        g.add(Line(ax.c2p(x, y_rango[0]), ax.c2p(x, y_rango[1]), color=BORDE, stroke_width=0.8))
    for y in ys:
        g.add(Line(ax.c2p(x_rango[0], y), ax.c2p(x_rango[1], y), color=BORDE, stroke_width=0.8))
    return g


# ------------------------------------------------------------------ cohete
# Xitle II: posiciones a lo largo del eje, en metros desde la punta (Simulador/GUI/backend.py)
XITLE = dict(largo=4.266, diametro=0.152, nariz=0.81, aleta_raiz=(3.846, 4.146), aleta_cuerda_punta=0.1, aleta_xr=0.2,
             aleta_alto=0.11, boattail=(4.146, 4.266), boattail_diam=0.132, cg=2.483, cp=2.901, cg_seco=2.259,
             tramos=[("Nariz", 0.0, 0.81), ("Coples", 0.81, 0.986), ("Tubo de recuperación", 0.986, 1.906),
                     ("Transferidor", 1.906, 2.156), ("Tanque", 2.156, 3.406), ("Válvulas", 3.406, 3.573),
                     ("Cámara de combustión", 3.573, 4.146), ("Boattail", 4.146, 4.266)])


def cohete(largo=6.0, exageracion=3.0, color=TEXTO, relleno="#1C1C1C", grosor=2.0, tramos=False):
    """Perfil del Xitle II con la punta a la izquierda y el eje horizontal.

    El diámetro se exagera para que se vea (el cohete es 28 veces más largo que ancho).
    `cohete.x(s)` da la coordenada horizontal del punto a s metros de la punta; el dibujo
    queda centrado en su centro de gravedad al despegue.
    """
    k = largo / XITLE["largo"]
    r = XITLE["diametro"] / 2 * k * exageracion
    x0 = -XITLE["cg"] * k
    X = lambda s: x0 + s * k
    n = XITLE["nariz"]
    ss = np.linspace(0, n, 30)
    rho = ((XITLE["diametro"] / 2) ** 2 + n ** 2) / (2 * (XITLE["diametro"] / 2))
    rr = (np.sqrt(np.clip(rho ** 2 - (n - ss) ** 2, 0, None)) + XITLE["diametro"] / 2 - rho) * k * exageracion
    b0, b1 = XITLE["boattail"]
    rb = XITLE["boattail_diam"] / 2 * k * exageracion
    arriba = [[X(s), y, 0] for s, y in zip(ss, rr)] + [[X(b0), r, 0], [X(b1), rb, 0]]
    abajo = [[p[0], -p[1], 0] for p in reversed(arriba)]
    cuerpo = Polygon(*arriba, *abajo, color=color, stroke_width=grosor, fill_color=relleno, fill_opacity=1)
    a0, a1 = XITLE["aleta_raiz"]
    alto = XITLE["aleta_alto"] * k * exageracion
    xr, ct = XITLE["aleta_xr"], XITLE["aleta_cuerda_punta"]
    aleta = Polygon([X(a0), r, 0], [X(a0 + xr), r + alto, 0], [X(a0 + xr + ct), r + alto, 0], [X(a1), r, 0],
                    color=color, stroke_width=grosor, fill_color=relleno, fill_opacity=1)
    aleta2 = aleta.copy().flip(RIGHT, about_point=ORIGIN)
    g = VGroup(aleta, aleta2, cuerpo)
    if tramos:
        for _, a, _b in XITLE["tramos"][1:]:
            g.add(Line([X(a), -r, 0], [X(a), r, 0], color=APAGADO, stroke_width=1))
    g.radio, g.escala = r, k
    # posición actual del punto a s metros de la punta (vale mientras el dibujo no se gire)
    g.x = lambda s: cuerpo.get_left()[0] + s * k
    g.p = lambda s, dy=0.0: np.array([cuerpo.get_left()[0] + s * k, cuerpo.get_center()[1] + dy, 0.0])
    return g


def cohete_chico(largo=0.7, color=TEXTO, relleno=ACENTO):
    """Cohete pequeño apuntando hacia +x, centrado, para moverlo sobre una trayectoria."""
    c = cohete(largo=largo, exageracion=3.5, color=color, relleno=relleno, grosor=1.2)
    c.rotate(PI, about_point=ORIGIN)      # la punta hacia +x
    c.move_to(ORIGIN)
    return c


def simbolo_cg(radio=0.13, color=AZUL):
    c = Circle(radio, color=color, stroke_width=2.5, fill_color=FONDO, fill_opacity=1)
    return VGroup(c, Line(LEFT * radio, RIGHT * radio, color=color, stroke_width=2),
                  Line(UP * radio, DOWN * radio, color=color, stroke_width=2))


def simbolo_cp(radio=0.13, color=ROJO):
    return VGroup(Circle(radio, color=color, stroke_width=2.5, fill_color=FONDO, fill_opacity=1),
                  Dot(radius=radio * 0.4, color=color))


# ------------------------------------------------------------------ imágenes
def imagen(ruta, alto=None, ancho=None):
    img = ImageMobject(os.path.join(RAIZ, ruta))
    if alto:
        img.scale_to_fit_height(alto)
    if ancho:
        img.scale_to_fit_width(ancho)
    return img


def marco(img, x0, y0, x1, y1, color=ACENTO, grosor=4):
    """Rectángulo sobre una imagen; las coordenadas son fracciones desde su esquina superior izquierda."""
    izq, arriba = img.get_left()[0], img.get_top()[1]
    w, h = img.width, img.height
    r = Rectangle(width=(x1 - x0) * w, height=(y1 - y0) * h, color=color, stroke_width=grosor)
    r.move_to([izq + (x0 + x1) / 2 * w, arriba - (y0 + y1) / 2 * h, 0])
    return r


def punto_img(img, x, y):
    return np.array([img.get_left()[0] + x * img.width, img.get_top()[1] - y * img.height, 0])


# ------------------------------------------------------------------ escena base
class Escena(MovingCameraScene):
    """Escena con narración. Cada capítulo define `numero`, `nombre` y el método `escena`."""
    numero = ""
    nombre = ""

    def setup(self):
        super().setup()
        self._marcas = []       # (texto, inicio, fin) de cada frase narrada
        self.cabecera = None

    def construct(self):
        if self.nombre:
            self.portada()
        self.escena()
        self.wait(0.4)
        os.makedirs(TIEMPOS, exist_ok=True)
        with open(os.path.join(TIEMPOS, type(self).__name__ + ".json"), "w", encoding="utf-8") as f:
            json.dump(self._marcas, f, ensure_ascii=False, indent=1)

    # --- narración
    @contextmanager
    def voz(self, texto, extra=0.0):
        """Reproduce la frase y, al salir del bloque, espera lo que le falte para terminar."""
        clave = huella(texto)
        ruta = os.path.join(AUDIO, clave + ".wav")
        duracion = DURACIONES.get(clave)
        inicio = self.renderer.time
        if duracion is not None and os.path.exists(ruta):
            self.add_sound(ruta)
        else:
            duracion = max(1.5, len(texto) / LETRAS_POR_SEGUNDO)
        self.duracion_voz = duracion
        yield duracion
        falta = duracion + PAUSA + extra - (self.renderer.time - inicio)
        if falta > 1 / 60:
            self.wait(falta)
        self._marcas.append([" ".join(texto.split()), inicio, inicio + duracion])

    def resto(self, deja=0.0):
        """Segundos que le quedan a la frase en curso (para repartir animaciones)."""
        return max(0.1, self.duracion_voz - deja)

    # --- piezas fijas
    def portada(self):
        numero = Tit(self.numero, tam=120, color=ACENTO)
        nombre = Tit(self.nombre, tam=46)
        raya = Line(LEFT * 0.6, RIGHT * 0.6, color=ACENTO, stroke_width=4)
        grupo = VGroup(numero, raya, nombre).arrange(DOWN, buff=0.35)
        self.play(FadeIn(numero, shift=UP * 0.2), Create(raya), run_time=0.6)
        self.play(FadeIn(nombre, shift=UP * 0.15), run_time=0.5)
        self.wait(1.0)
        cab = VGroup(Tit(self.numero, tam=18, color=ACENTO), Tit(self.nombre, tam=18, color=TENUE)).arrange(RIGHT, buff=0.2)
        cab.to_corner(UL, buff=0.35)
        self.play(FadeOut(raya), ReplacementTransform(VGroup(numero, nombre), cab), run_time=0.7)
        self.cabecera = cab

    def limpiar(self, *excepto, t=0.5):
        """Desvanece todo menos la cabecera y lo indicado."""
        conservar = set(excepto) | ({self.cabecera} if self.cabecera is not None else set())
        fuera = [m for m in self.mobjects if m not in conservar]
        if fuera:
            self.play(*[FadeOut(m) for m in fuera], run_time=t)

    def subtitulo(self, texto, color=TEXTO, tam=30):
        """Título de la parte en curso, arriba al centro."""
        return Tit(texto, tam=tam, color=color).to_edge(UP, buff=0.95)


# ------------------------------------------------------------------ código real del repositorio
_PALABRAS = ("def", "class", "return", "if", "elif", "else", "for", "while", "in", "not", "and", "or", "import", "from", "as",
             "with", "lambda", "None", "True", "False", "raise", "try", "except", "break", "continue", "is", "pass", "yield")
_PATRON = re.compile(r"(?P<com>#.*$)|(?P<cad>\"[^\"]*\"|'[^']*')|(?P<dec>@\w+)|(?P<num>\b\d+\.?\d*(?:e-?\d+)?\b)"
                     r"|(?P<pal>\b(?:" + "|".join(_PALABRAS) + r")\b)|(?P<yo>\bself\b)|(?P<fun>(?<=def )\w+|(?<=class )\w+)")
_COLOR_CODIGO = {"com": APAGADO, "cad": VERDE, "dec": AMARILLO, "num": CIAN, "pal": ACENTO, "yo": MORADO, "fun": AMARILLO}


def _escapar(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _colorear(linea):
    """Línea de Python con colores, como marcado de Pango."""
    partes, ultimo = [], 0
    for m in _PATRON.finditer(linea):
        partes.append(_escapar(linea[ultimo:m.start()]))
        partes.append(f'<span foreground="{_COLOR_CODIGO[m.lastgroup]}">{_escapar(m.group())}</span>')
        ultimo = m.end()
    partes.append(_escapar(linea[ultimo:]))
    return "".join(partes)


def _buscar(lineas, ancla, desde=0):
    """Número de línea (desde 1) de la primera línea, a partir de `desde`, que contiene el texto."""
    if isinstance(ancla, int):
        return ancla
    for i in range(desde, len(lineas)):
        if ancla in lineas[i]:
            return i + 1
    raise ValueError(f"No encontré {ancla!r}")


def fragmento(ruta, a, b, tam=17, quitar=(), max_letras=124, comentarios=False, ancla=None):
    """Líneas `a` a `b` de un archivo del repositorio, con sus números de línea reales.

    `a` y `b` pueden ser números o un texto que aparece en la línea. No se muestran las líneas
    en blanco, los comentarios (salvo `comentarios=True`), los docstrings ni las de `quitar`.
    `ancla` es un texto que debe estar en la línea `a`: si el archivo cambió, falla en vez de
    enseñar otra cosa. Devuelve un VGroup con `.renglon` (número de línea -> objeto) y `.letras`.
    """
    with open(os.path.join(RAIZ, ruta), encoding="utf-8") as f:
        todas = f.read().split("\n")
    a = _buscar(todas, a)
    b = _buscar(todas, b, a - 1)
    if ancla and ancla not in todas[a - 1]:
        raise ValueError(f"{ruta}:{a} ya no contiene {ancla!r}: {todas[a - 1]!r}")
    quitar = set(quitar)
    visibles, en_doc = [], False
    for n in range(a, b + 1):
        texto = todas[n - 1].rstrip()
        limpio = texto.strip()
        comillas = limpio.count('"""') + limpio.count("'''")
        if en_doc:
            en_doc = comillas == 0
            continue
        if limpio[:3] in ('"""', "'''"):
            en_doc = comillas == 1
            continue
        if not limpio or n in quitar or (limpio.startswith("#") and not comentarios):
            continue
        if not comentarios and " #" in texto:                     # comentario al final de la línea
            antes = texto[:texto.index(" #")]
            if antes.count('"') % 2 == 0 and antes.count("'") % 2 == 0:
                texto = antes.rstrip()
        visibles.append((n, texto))
    sangria = min(len(t) - len(t.lstrip(" ")) for _, t in visibles)
    letra = Mono("MMMMMMMMMM", tam=tam).width / 10
    paso = 0.0193 * tam
    grupo, renglones, mayor = VGroup(), {}, 0
    for k, (n, texto) in enumerate(visibles):
        texto = texto[sangria:]
        if len(texto) > max_letras:
            texto = texto[:max_letras - 1] + "…"
        mayor = max(mayor, len(texto))
        dentro = len(texto) - len(texto.lstrip(" "))
        num = Mono(str(n), tam=tam * 0.72, color=APAGADO)
        num.move_to([-0.25 - num.width / 2, -k * paso, 0])
        cod = MarkupText(_colorear(texto.strip()), font=F_MONO, font_size=tam, color=TEXTO_2)
        cod.move_to([letra * dentro + cod.width / 2, -k * paso, 0])
        fila = VGroup(num, cod)
        fila.y0 = -k * paso
        renglones[n] = fila
        grupo.add(fila)
    ancho = letra * mayor
    caja = panel(ancho + 1.25, len(visibles) * paso + 0.3, relleno="#0A0A0A")
    caja.move_to([ancho / 2 - 0.28, -(len(visibles) - 1) * paso / 2, 0])
    rotulo = Mono(ruta, tam=13, color=TENUE).next_to(caja, UP, buff=0.1).align_to(caja, LEFT)
    bloque = VGroup(caja, grupo, rotulo)
    bloque.caja, bloque.renglon, bloque.letras, bloque.inicio, bloque.todas, bloque.paso = caja, renglones, mayor, a, todas, paso
    return bloque


def franja(bloque, ini, fin=None, color=ACENTO):
    """Resalte de las líneas `ini` a `fin` de un fragmento (números o textos que aparecen en ellas)."""
    ini = _buscar(bloque.todas, ini, bloque.inicio - 1)
    fin = ini if fin is None else _buscar(bloque.todas, fin, ini - 1)
    filas = [f for n, f in bloque.renglon.items() if ini <= n <= fin]
    if not filas:
        raise ValueError(f"No hay líneas visibles entre {ini} y {fin}")
    arriba, abajo = filas[0][1].get_center()[1], filas[-1][1].get_center()[1]
    alto = arriba - abajo + bloque.paso * bloque.caja.height / (len(bloque.renglon) * bloque.paso + 0.3) * 0.95
    rect = Rectangle(width=bloque.caja.width - 0.06, height=alto, stroke_width=0, fill_color=color, fill_opacity=0.17)
    rect.move_to([bloque.caja.get_center()[0], (arriba + abajo) / 2, 0])
    barra = Rectangle(width=0.06, height=alto, stroke_width=0, fill_color=color, fill_opacity=1).move_to(rect.get_left() + RIGHT * 0.03)
    return VGroup(rect, barra)


class EscenaCodigo(Escena):
    """Capítulos del recorrido por el código: una lámina por fragmento, con pasos que lo van señalando."""

    def lamina(self, titulo, ruta, a, b, pasos, intro=None, quitar=(), comentarios=False, ancla=None, tam=17, cerrar=True):
        """Muestra un fragmento y recorre `pasos`: tuplas (inicio, fin, nota, frase narrada).

        Si las líneas son cortas, las notas van a la derecha; si son largas, el código ocupa
        todo el ancho y la nota va abajo.
        """
        bloque = fragmento(ruta, a, b, tam=tam, quitar=quitar, comentarios=comentarios, ancla=ancla)
        tit = Tit(titulo, tam=24, color=TEXTO)
        caber(tit, 13.2)
        tit.to_edge(UP, buff=0.82).to_edge(LEFT, buff=0.4)
        al_lado = bloque.letras <= 66
        if al_lado:
            caber(bloque, 8.9, 5.55)
            bloque.move_to([-7.1 + 0.3 + bloque.width / 2, 2.62 - bloque.height / 2, 0])
        else:
            caber(bloque, 13.5, 5.15)
            bloque.move_to([0, 2.62 - bloque.height / 2, 0])
        self.play(FadeIn(tit, shift=RIGHT * 0.15), FadeIn(bloque), run_time=0.7)
        if intro:
            with self.voz(intro):
                pass
        marca, notas = None, VGroup()
        y_nota = bloque.caja.get_top()[1]
        for ini, fin, nota, frase in pasos:
            nueva = franja(bloque, ini, fin)
            lineas = parrafo(textwrap.wrap(nota.replace("\n", " "), 31), tam=18, color=TEXTO, sep=0.09)
            if al_lado:
                punto = Square(0.13, color=ACENTO, fill_opacity=1, stroke_width=0)
                texto = VGroup(punto, lineas).arrange(RIGHT, buff=0.2, aligned_edge=UP)
                caber(texto, 13.5 - 8.9 - 0.75)
                texto.move_to([bloque.caja.get_right()[0] + 0.4, y_nota, 0], aligned_edge=UL)
                y_nota -= texto.height + 0.32
            else:
                texto = caber(parrafo(textwrap.wrap(nota.replace("\n", " "), 92), tam=20, color=TEXTO, sep=0.1), 13.0)
                texto.move_to([0, min((bloque.caja.get_bottom()[1] - 3.9) / 2, bloque.caja.get_bottom()[1] - 0.55), 0])
            with self.voz(frase):
                anims = [FadeIn(nueva)] if marca is None else [Transform(marca, nueva)]
                if not al_lado and len(notas):
                    anims.append(FadeOut(notas[-1]))
                elif al_lado and len(notas):
                    anims.append(notas[-1].animate.set_opacity(0.45))
                self.play(*anims, FadeIn(texto, shift=UP * 0.1), run_time=0.7)
                if marca is None:
                    marca = nueva
            notas.add(texto)
        if cerrar:
            self.limpiar(t=0.45)
        return bloque
