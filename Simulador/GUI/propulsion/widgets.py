"""Constructores de los controles de la interfaz, todos con el mismo estilo.

El estilo sigue a los documentos del equipo y no a una plantilla: esquinas casi rectas,
superficies planas sin bordes ni sombras, títulos en mayúsculas pequeñas y el naranja
reservado para la acción principal y la pestaña activa.
"""
import customtkinter as ctk
import matplotlib
from matplotlib import font_manager
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import numpy as np
from matplotlib.colors import hsv_to_rgb, rgb_to_hsv, to_hex
from matplotlib.figure import Figure

from .tema import Tema, a_numero, fuente

# Misma letra en las gráficas que en el resto de la interfaz, si matplotlib la encuentra
_disponibles = {f.name for f in font_manager.fontManager.ttflist}
matplotlib.rcParams["font.family"] = [f for f in ("Inter", "Avenir Next", "DejaVu Sans") if f in _disponibles]

ESQUINA = 4      # radio de las esquinas de botones y casillas
ALTO = 34        # alto de botones y casillas


def panel(master, **opciones):
    """Superficie plana para agrupar una sección."""
    return ctk.CTkFrame(master, fg_color=Tema.PANEL, border_width=0, corner_radius=6, **opciones)


def titulo(master, texto, tam=13):
    """Título de sección en mayúsculas, como en los documentos del equipo."""
    return ctk.CTkLabel(master, text=texto.upper(), font=fuente(tam, negrita=True, titulo=True),
                        text_color=Tema.TEXTO, anchor="w")


def nota(master, texto, **opciones):
    return ctk.CTkLabel(master, text=texto, font=fuente(11), text_color=Tema.TENUE, anchor="w",
                        justify="left", **opciones)


def linea(master, color=None, grosor=1):
    """Raya horizontal para separar zonas sin encerrarlas en cajas."""
    return ctk.CTkFrame(master, width=1, height=grosor, corner_radius=0, fg_color=color or Tema.BORDE)


def boton(master, texto, comando, principal=False, **opciones):
    """Botón naranja si es la acción principal; de contorno gris si no."""
    estilo = dict(corner_radius=ESQUINA, height=ALTO, border_width=1)
    if principal:
        estilo.update(fg_color=Tema.ACENTO, hover_color=Tema.ACENTO_CLARO, text_color=Tema.SOBRE_ACENTO,
                      border_color=Tema.ACENTO, font=fuente(14, negrita=True))
    else:
        estilo.update(fg_color="transparent", hover_color=Tema.BORDE, text_color=Tema.TEXTO,
                      text_color_disabled=Tema.APAGADO, border_color=Tema.BORDE_CAMPO, font=fuente(13))
    estilo.update(opciones)
    return ctk.CTkButton(master, text=texto, command=comando, **estilo)


def entrada(master, variable, **opciones):
    return ctk.CTkEntry(master, textvariable=variable, fg_color=Tema.CAMPO, border_color=Tema.BORDE_CAMPO, border_width=1,
                        text_color=Tema.TEXTO, corner_radius=ESQUINA, height=ALTO, font=fuente(13), **opciones)


def menu(master, variable=None, valores=(), **opciones):
    """Menú desplegable con el mismo aspecto que las casillas."""
    estilo = dict(values=list(valores), fg_color=Tema.CAMPO, button_color=Tema.BORDE, button_hover_color=Tema.BORDE_CAMPO,
                  text_color=Tema.TEXTO, dropdown_fg_color=Tema.PANEL, dropdown_text_color=Tema.TEXTO,
                  dropdown_hover_color=Tema.BORDE, corner_radius=ESQUINA, height=ALTO, font=fuente(13),
                  dropdown_font=fuente(13))
    if variable is not None:
        estilo["variable"] = variable
    estilo.update(opciones)
    return ctk.CTkOptionMenu(master, **estilo)


def campo(master, etiqueta, variable, unidad="", opciones=None):
    """Etiqueta arriba y, debajo, una casilla (o un menú si se dan opciones) con su unidad."""
    marco = ctk.CTkFrame(master, fg_color="transparent")
    marco.grid_columnconfigure(0, weight=1)
    ctk.CTkLabel(marco, text=etiqueta, font=fuente(12), text_color=Tema.TENUE, anchor="w").grid(
        row=0, column=0, columnspan=2, sticky="w")
    control = menu(marco, variable, opciones) if opciones else entrada(marco, variable)
    control.grid(row=1, column=0, sticky="ew")
    if unidad:
        ctk.CTkLabel(marco, text=unidad, font=fuente(12), text_color=Tema.TENUE, width=24).grid(row=1, column=1, padx=(6, 0))
    marco.control = control
    return marco


def deslizador(master, variable, desde, hasta, pasos, formato="{:.0f}", **opciones):
    """Control deslizante ligado a una variable de texto (la misma que usa la casilla)."""
    control = ctk.CTkSlider(master, from_=desde, to=hasta, number_of_steps=pasos, width=120, height=14,
                            progress_color=Tema.TENUE, button_color=Tema.TEXTO, button_hover_color=Tema.ACENTO,
                            fg_color=Tema.BORDE, command=lambda valor: variable.set(formato.format(valor)), **opciones)

    def seguir_variable(*_):
        valor = a_numero(variable.get())
        if isinstance(valor, float) and control.winfo_exists():
            control.set(min(max(valor, desde), hasta))

    # La variable vive más que el control (los campos del cohete se reconstruyen al cambiar de pieza)
    rastro = variable.trace_add("write", seguir_variable)
    control.bind("<Destroy>", lambda _: variable.trace_remove("write", rastro))
    seguir_variable()
    return control


class Selector(ctk.CTkFrame):
    """Grupo de botones del que solo uno está elegido (modos, recuperación). La opción elegida
    se invierte (fondo del color del texto), como una casilla marcada en papel."""

    def __init__(self, master, opciones, al_elegir, vertical=False, alto=ALTO, ancho=140):
        """`ancho` es el ancho mínimo de cada botón; si el texto no cabe, el botón crece."""
        super().__init__(master, fg_color="transparent")
        self.al_elegir = al_elegir
        self.valor = None
        self.botones = {}
        for i, (valor, texto) in enumerate(opciones):
            b = ctk.CTkButton(self, text=texto, corner_radius=ESQUINA, height=alto, width=ancho, border_width=1,
                              font=fuente(13), command=lambda v=valor: self.elegir(v))
            if vertical:
                b.grid(row=i, column=0, sticky="ew", pady=2)
                self.grid_columnconfigure(0, weight=1)
            else:
                b.grid(row=0, column=i, sticky="ew", padx=2)
            self.botones[valor] = b

    def elegir(self, valor, avisar=True):
        self.valor = valor
        for clave, b in self.botones.items():
            if clave == valor:
                b.configure(fg_color=Tema.TEXTO, hover_color=Tema.TEXTO, text_color=Tema.FONDO, border_color=Tema.TEXTO)
            else:
                b.configure(fg_color="transparent", hover_color=Tema.BORDE, text_color=Tema.TEXTO_2,
                            border_color=Tema.BORDE_CAMPO)
        if avisar:
            self.al_elegir(valor)


class Pestanas(ctk.CTkFrame):
    """Pestañas de texto; la activa se marca con una raya naranja debajo."""

    def __init__(self, master, nombres, al_elegir):
        super().__init__(master, fg_color="transparent")
        self.al_elegir = al_elegir
        self.valor = None
        self.etiquetas, self.rayas = {}, {}
        for i, nombre in enumerate(nombres):
            separacion = (0 if i == 0 else 26, 0)
            etiqueta = ctk.CTkLabel(self, text=nombre, font=fuente(13), text_color=Tema.TENUE, cursor="hand2")
            etiqueta.grid(row=0, column=i, padx=separacion, pady=(0, 8))
            raya = ctk.CTkFrame(self, width=1, height=2, corner_radius=0, fg_color="transparent")
            raya.grid(row=1, column=i, sticky="ew", padx=separacion)
            etiqueta.bind("<Button-1>", lambda _, n=nombre: self.elegir(n))
            etiqueta.bind("<Enter>", lambda _, n=nombre: self._resaltar(n, True))
            etiqueta.bind("<Leave>", lambda _, n=nombre: self._resaltar(n, False))
            self.etiquetas[nombre], self.rayas[nombre] = etiqueta, raya

    def _resaltar(self, nombre, encima):
        if nombre != self.valor:
            self.etiquetas[nombre].configure(text_color=Tema.TEXTO if encima else Tema.TENUE)

    def elegir(self, nombre, avisar=True):
        self.valor = nombre
        for clave, etiqueta in self.etiquetas.items():
            activa = clave == nombre
            etiqueta.configure(text_color=Tema.TEXTO if activa else Tema.TENUE, font=fuente(13, negrita=activa))
            self.rayas[clave].configure(fg_color=Tema.ACENTO if activa else "transparent")
        if avisar:
            self.al_elegir(nombre)


class Tarjeta(ctk.CTkFrame):
    """Un dato con su nombre y una línea de detalle, como una ficha técnica: raya arriba,
    nombre en mayúsculas pequeñas, valor y detalle. Sin caja alrededor."""

    def __init__(self, master, nombre, destacada=False):
        super().__init__(master, fg_color="transparent", corner_radius=0)
        self.color = Tema.TEXTO
        linea(self, Tema.ACENTO if destacada else Tema.BORDE_CAMPO, 2 if destacada else 1).pack(fill="x")
        ctk.CTkLabel(self, text=nombre.upper(), font=fuente(10, titulo=True), text_color=Tema.TENUE, anchor="w").pack(
            fill="x", pady=(8, 0))
        self.valor = ctk.CTkLabel(self, text="--", font=fuente(19, negrita=True), text_color=self.color, anchor="w")
        self.valor.pack(fill="x")
        self.detalle = ctk.CTkLabel(self, text="", font=fuente(11), text_color=Tema.TENUE, anchor="w", justify="left")
        self.detalle.pack(fill="x", pady=(0, 4))

    def fijar(self, valor, detalle="", color=None):
        self.valor.configure(text=valor, text_color=color or self.color)
        self.detalle.configure(text=detalle)


def figura(ancho, alto, fondo=None):
    return Figure(figsize=(ancho, alto), dpi=100, facecolor=fondo or Tema.PANEL)


def estilo_ejes(ax, titulo_ejes="", xlabel="", ylabel=""):
    """Aplica los colores del modo en uso a unos ejes de matplotlib: sin marco arriba ni a la
    derecha y una rejilla tenue, como en las gráficas de un informe."""
    ax.set_facecolor(ax.figure.get_facecolor())
    ax.set_title(titulo_ejes, color=Tema.TEXTO, fontsize=10, loc="left")
    ax.set_xlabel(xlabel, color=Tema.TENUE, fontsize=8)
    ax.set_ylabel(ylabel, color=Tema.TENUE, fontsize=8)
    ax.tick_params(colors=Tema.TENUE, labelsize=8, length=3)
    ax.grid(True, color=Tema.BORDE, linewidth=0.6)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color(Tema.BORDE_CAMPO)


def colocar_figura(fig, master):
    """Pone la figura en un widget que se adapta al espacio que le dé la rejilla."""
    lienzo = FigureCanvasTkAgg(fig, master=master)
    # Tamaño pedido pequeño: así la figura se encoge en pantallas chicas en vez de salirse de la ventana
    lienzo.get_tk_widget().configure(bg=to_hex(fig.get_facecolor()),highlightthickness=0, width=240, height=120)
    return lienzo


def barra_herramientas(lienzo, master):
    """Barra de matplotlib (zoom, desplazar, guardar) con los colores del modo en uso."""
    barra = NavigationToolbar2Tk(lienzo, master, pack_toolbar=False)
    for parte in (barra, *barra.winfo_children()):
        try:
            parte.configure(background=Tema.PANEL)
            parte.configure(foreground=Tema.TENUE)
        except Exception:
            pass
    return barra


_mapas_oscuros = {}


def imagen_mapa(imagen):
    """Imagen del mapa de fondo para el modo en uso. En modo oscuro se invierte la luz sin cambiar
    los colores (el agua sigue azul y los parques verdes) y se atenúa, para que no deslumbre."""
    if Tema.modo != "oscuro":
        return imagen
    clave = id(imagen)
    if clave not in _mapas_oscuros:
        tono = rgb_to_hsv(1.0 - np.clip(imagen[..., :3], 0, 1))
        tono[..., 0] = (tono[..., 0] + 0.5) % 1.0      # devuelve cada color a su tono original
        tono[..., 1] *= 0.6
        tono[..., 2] = 0.08 + 0.62 * tono[..., 2]
        _mapas_oscuros.clear()                          # solo se guarda el último
        _mapas_oscuros[clave] = hsv_to_rgb(tono)
    return _mapas_oscuros[clave]
