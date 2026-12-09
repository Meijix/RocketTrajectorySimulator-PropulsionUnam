"""Pestaña Mapa."""
import webbrowser
from tkinter import messagebox

import customtkinter as ctk
import matplotlib.patheffects as efectos
import numpy as np

from Simulador.GUI import backend, mapa
from .tema import Tema, fuente
from .widgets import Tarjeta, boton, colocar_figura, figura, imagen_mapa, nota, panel, titulo


class PestanaMapa(ctk.CTkFrame):
    """Mapa real con el sitio, la trayectoria simulada, el impacto y la trayectoria GPS del vuelo real."""

    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.df = self.resumen = None
        self.capas = {"simulada": [], "real": []}
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        marco = panel(self)
        marco.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        marco.grid_columnconfigure(0, weight=1)
        marco.grid_rowconfigure(1, weight=1)
        titulo(marco, "Trayectoria sobre el terreno").grid(row=0, column=0, sticky="w", padx=16, pady=(12, 4))
        capas = ctk.CTkFrame(marco, fg_color="transparent")
        capas.grid(row=0, column=0, sticky="e", padx=16, pady=(12, 4))
        self.interruptores = {}
        for clave, texto, color in (("simulada", "Simulada", Tema.ACENTO), ("real", "Vuelo real (GPS)", Tema.AZUL)):
            s = ctk.CTkSwitch(capas, text=texto, font=fuente(12), text_color=Tema.TEXTO, progress_color=color,
                              fg_color=Tema.BORDE_CAMPO, button_color=Tema.TEXTO, button_hover_color=Tema.TEXTO_2,
                              command=self._aplicar_capas)
            s.select()
            s.pack(side="left", padx=8)
            self.interruptores[clave] = s
        self.fig = figura(8, 6)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.lienzo = colocar_figura(self.fig, marco)
        self.lienzo.get_tk_widget().grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.lienzo.mpl_connect("resize_event", lambda _: self._redibujar())
        self._encuadre = None

        lado = ctk.CTkFrame(self, fg_color="transparent")
        lado.grid(row=0, column=1, sticky="nsew")
        lado.grid_columnconfigure(0, weight=1)
        self.lanzamiento = Tarjeta(lado, "Lanzamiento")
        self.impacto = Tarjeta(lado, "Impacto simulado", destacada=True)
        self.real = Tarjeta(lado, "Vuelo real · último punto GPS")
        for i, tarjeta in enumerate((self.lanzamiento, self.impacto, self.real)):
            tarjeta.valor.configure(font=fuente(15, mono=True))
            tarjeta.detalle.configure(wraplength=290, justify="left")
            tarjeta.grid(row=i, column=0, sticky="ew", pady=(0, 14))
        self.copiar = boton(lado, "Copiar coordenadas de impacto", self.copiar_coordenadas, state="disabled")
        self.copiar.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        self.abrir = boton(lado, "Abrir mapa interactivo", self.abrir_en_navegador, state="disabled")
        self.abrir.grid(row=4, column=0, sticky="ew")
        nota(lado, "El fondo del mapa necesita conexión a internet. Sin ella la trayectoria se dibuja sobre un fondo liso.",
             wraplength=290).grid(row=5, column=0, sticky="w", pady=8)
        self.limpiar()

    def limpiar(self):
        self.df = self.resumen = None
        self.ax.clear()
        self.ax.set_facecolor(Tema.PANEL)
        for lado in self.ax.spines.values():
            lado.set_visible(False)
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.ax.text(0.5, 0.5, "Ejecute una simulación para ver dónde despega y dónde cae el cohete.",
                     color=Tema.TENUE, ha="center", va="center", fontsize=11, transform=self.ax.transAxes)
        self.lienzo.draw_idle()
        for tarjeta in (self.lanzamiento, self.impacto, self.real):
            tarjeta.fijar("--")
        self.copiar.configure(state="disabled", text="Copiar coordenadas de impacto")
        self.abrir.configure(state="disabled")

    def copiar_coordenadas(self):
        self.clipboard_clear()
        self.clipboard_append(f"{self.resumen['lat_impacto']:.6f}, {self.resumen['lon_impacto']:.6f}")
        self.copiar.configure(text="Coordenadas copiadas")

    def abrir_en_navegador(self):
        try:
            ruta = mapa.escribir_html(backend.datos_mapa_interactivo(self.df, self.resumen))
            webbrowser.open("file://" + ruta)
        except Exception as error:
            messagebox.showerror("Mapa", f"No se pudo abrir el mapa interactivo:\n{error}")

    def _aplicar_capas(self):
        for clave, artistas in self.capas.items():
            for artista in artistas:
                artista.set_visible(bool(self.interruptores[clave].get()))
        self.lienzo.draw_idle()

    def _redibujar(self):
        """Vuelve a encuadrar el mapa si cambió la forma del panel (por ejemplo, al mostrar la pestaña)."""
        ancho, alto = self.fig.get_size_inches()
        if self.resumen is None or alto <= 0 or self._encuadre == round(ancho / alto, 2):
            return
        self._dibujar(self.df, self.resumen, self.resumen.get("vuelo_real"),
                      "Impacto simulado" if self.resumen["t_impacto"] is not None else "Punto final (sin impacto)")
        self.lienzo.draw_idle()

    def mostrar(self, df, r):
        self.df, self.resumen = df, r
        real = r.get("vuelo_real")
        final = "Impacto simulado" if r["t_impacto"] is not None else "Punto final (sin impacto)"
        self.lanzamiento.fijar(f"{r['lat_lanzamiento']:.5f}°, {r['lon_lanzamiento']:.5f}°",
                               f"{r['altitud_sitio']:.0f} m s. n. m. · azimut {r['azimut_riel']:.0f}°")
        self.impacto.fijar(f"{r['lat_impacto']:.5f}°, {r['lon_impacto']:.5f}°",
                           f"a {r['distancia']:.0f} m del sitio · rumbo {r['rumbo_impacto']:.0f}°"
                           + ("" if r["t_impacto"] is not None else "\nPunto final: no hubo impacto en el tiempo simulado"))
        if real:
            ultimo = real["ultimo"]
            distancia, rumbo = backend.distancia_y_rumbo(r["lat_lanzamiento"], r["lon_lanzamiento"], ultimo["lat"], ultimo["lon"])
            separacion, _ = backend.distancia_y_rumbo(r["lat_impacto"], r["lon_impacto"], ultimo["lat"], ultimo["lon"])
            self.real.fijar(f"{ultimo['lat']:.5f}°, {ultimo['lon']:.5f}°",
                            f"a {distancia:.0f} m del sitio · rumbo {rumbo:.0f}°\n{ultimo['nota']}\n"
                            f"a {separacion:.0f} m del impacto simulado", Tema.AZUL)
        else:
            self.real.fijar("--", "Solo se muestra si el lanzamiento es desde el sitio del vuelo real.")
        self.copiar.configure(state="normal", text="Copiar coordenadas de impacto")
        self.abrir.configure(state="normal")
        try:
            self._dibujar(df, r, real, final)
        except Exception as error:
            messagebox.showerror("Mapa", f"No se pudo dibujar el mapa:\n{error}")

    def _dibujar(self, df, r, real, final):
        ax, fondo = self.ax, r.get("mapa")
        zoom = fondo["zoom"] if fondo else 14
        pixeles = lambda lat, lon: mapa.a_pixeles(lat, lon, zoom)
        halo = Tema.FONDO                     # contorno de líneas y letras para que se lean sobre el mapa
        contorno = lambda ancho: [efectos.Stroke(linewidth=ancho, foreground=halo), efectos.Normal()]
        letra = dict(fontsize=8.5, color=Tema.TEXTO, path_effects=[efectos.withStroke(linewidth=3, foreground=halo)])
        marca = dict(markeredgecolor=halo, markeredgewidth=1.5, linestyle="none", zorder=6)

        ax.clear()
        ax.set_facecolor(Tema.CAMPO)
        if fondo:
            ax.imshow(imagen_mapa(fondo["imagen"]), extent=fondo["extent"], interpolation="bilinear", zorder=0)

        x_sim, y_sim = pixeles(df["latitud"], df["longitud"])
        x_lan, y_lan = pixeles(r["lat_lanzamiento"], r["lon_lanzamiento"])
        x_apo, y_apo = pixeles(r["lat_apogeo"], r["lon_apogeo"])
        x_imp, y_imp = pixeles(r["lat_impacto"], r["lon_impacto"])
        simulada = ax.plot(x_sim, y_sim, color=Tema.ACENTO, linewidth=2.4, solid_capstyle="round", zorder=4,
                           path_effects=contorno(5), label="Trayectoria simulada")
        simulada += ax.plot(x_apo, y_apo, marker="o", color=Tema.ACENTO, markersize=9, label=f"Apogeo ({r['apogeo']:.0f} m)", **marca)
        simulada += ax.plot(x_imp, y_imp, marker="X", color=Tema.ACENTO, markersize=12, label=final, **marca)
        simulada.append(ax.annotate(f"Apogeo  {r['apogeo']:.0f} m", (x_apo, y_apo), xytext=(10, 6), textcoords="offset points", **letra))
        simulada.append(ax.annotate(f"{final}  ·  {r['distancia']:.0f} m", (x_imp, y_imp), xytext=(10, -14),
                                    textcoords="offset points", **letra))
        puntos_x, puntos_y = [x_sim, [x_lan]], [y_sim, [y_lan]]
        reales = []
        if real:
            gps = np.array(real["trayectoria"])
            x_gps, y_gps = pixeles(gps[:, 0], gps[:, 1])
            x_ult, y_ult = pixeles(real["ultimo"]["lat"], real["ultimo"]["lon"])
            reales += ax.plot(x_gps, y_gps, color=Tema.AZUL, linewidth=2, linestyle=(0, (5, 3)), zorder=3,
                              path_effects=contorno(4.5), label="Vuelo real (GPS)")
            reales += ax.plot(x_ult, y_ult, marker="X", color=Tema.AZUL, markersize=11, label="Último punto GPS", **marca)
            reales.append(ax.annotate("Último punto GPS", (x_ult, y_ult), xytext=(-10, -14), textcoords="offset points",
                                      ha="right", **letra))
            puntos_x.append(x_gps)
            puntos_y.append(y_gps)
        ax.plot(x_lan, y_lan, marker="^", color=Tema.VERDE, markersize=12, label="Lanzamiento", **marca)
        ax.annotate("Lanzamiento", (x_lan, y_lan), xytext=(10, 6), textcoords="offset points", **letra)
        self.capas = {"simulada": simulada, "real": reales}

        self._encuadrar(np.concatenate([np.ravel(v) for v in puntos_x]), np.concatenate([np.ravel(v) for v in puntos_y]),
                        fondo["extent"] if fondo else None)
        for lado in ax.spines.values():
            lado.set_visible(False)
        ax.set_xticks([])
        ax.set_yticks([])
        self._dibujar_escala(r["lat_lanzamiento"], zoom, letra)
        ax.annotate("N", xy=(0.04, 0.95), xytext=(0.04, 0.86), xycoords="axes fraction", ha="center", va="center",
                    fontsize=10, fontweight="bold", color=Tema.TEXTO, path_effects=letra["path_effects"],
                    arrowprops=dict(arrowstyle="-|>", color=Tema.TEXTO, linewidth=1.4))
        if fondo:
            ax.text(0.995, 0.008, fondo["atribucion"], transform=ax.transAxes, ha="right", va="bottom", fontsize=7,
                    color=Tema.TENUE, path_effects=letra["path_effects"])
        else:
            ax.text(0.5, 0.02, "Sin conexión: no se pudo descargar el mapa de fondo", transform=ax.transAxes,
                    ha="center", fontsize=9, color=Tema.TENUE)
        lineas = [artista for artista in (simulada[:1] + reales[:1])]   # los puntos ya llevan su nombre
        leyenda = ax.legend(handles=lineas, loc="best", fontsize=8, facecolor=Tema.PANEL, edgecolor=Tema.BORDE, framealpha=0.9,
                            labelcolor=Tema.TEXTO, borderpad=0.8, handlelength=2.2)
        leyenda.get_frame().set_boxstyle("square")
        self._aplicar_capas()

    def _encuadrar(self, xs, ys, extension):
        """Ajusta la vista a los puntos con un margen y a la forma del panel, para que el mapa lo llene.

        Si hay mapa de fondo, la vista se recorre (sin achicarse) para quedar dentro de las teselas.
        """
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        margen = 0.18 * max(x1 - x0, y1 - y0, 60)
        x0, x1, y0, y1 = x0 - margen, x1 + margen, y0 - margen, y1 + margen
        caja = self.ax.get_position(original=True)   # la del panel completo, no la ya ajustada
        ancho_fig, alto_fig = self.fig.get_size_inches()
        self._encuadre = round(ancho_fig / alto_fig, 2)
        proporcion = (caja.width * ancho_fig) / (caja.height * alto_fig)     # ancho / alto del panel
        if (x1 - x0) / (y1 - y0) < proporcion:
            extra = (y1 - y0) * proporcion - (x1 - x0)
            x0, x1 = x0 - extra / 2, x1 + extra / 2
        else:
            extra = (x1 - x0) / proporcion - (y1 - y0)
            y0, y1 = y0 - extra / 2, y1 + extra / 2
        if extension:
            izq, der, abajo, arriba = extension                              # en píxeles; arriba < abajo
            x0, x1 = _dentro(x0, x1, izq, der)
            y0, y1 = _dentro(y0, y1, arriba, abajo)
        self.ax.set_xlim(x0, x1)
        self.ax.set_ylim(y1, y0)          # en Web Mercator la y crece hacia el sur
        self.ax.set_aspect("equal", adjustable="box")

    def _dibujar_escala(self, latitud, zoom, letra):
        """Barra de escala abajo a la izquierda, de 500 m, 1 km o 2 km según el tamaño de la vista."""
        ax = self.ax
        metros_por_pixel = 156543.03392 * np.cos(np.radians(latitud)) / 2 ** zoom
        (x0, x1), (y_abajo, y_arriba) = ax.get_xlim(), ax.get_ylim()
        largo = next((m for m in (500, 1000, 2000, 5000, 10000) if m / metros_por_pixel > 0.12 * (x1 - x0)), 10000)
        bx, by = x0 + 0.04 * (x1 - x0), y_abajo - 0.05 * (y_abajo - y_arriba)
        ax.plot([bx, bx + largo / metros_por_pixel], [by, by], color=Tema.TEXTO, linewidth=3, solid_capstyle="butt",
                zorder=7, path_effects=[efectos.Stroke(linewidth=5.5, foreground=Tema.FONDO), efectos.Normal()])
        ax.annotate(f"{largo / 1000:g} km" if largo >= 1000 else f"{largo} m", (bx, by), xytext=(0, 6),
                    textcoords="offset points", va="bottom", zorder=7, **letra)


def _dentro(a, b, minimo, maximo):
    """Recorre el intervalo [a, b] para que quede dentro de [minimo, maximo], si cabe."""
    if b - a > maximo - minimo:
        return a, b
    desplazamiento = max(minimo - a, 0) - max(b - maximo, 0)
    return a + desplazamiento, b + desplazamiento
