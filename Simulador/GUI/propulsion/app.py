"""Ventana principal: parámetros compartidos, pestañas, simulación y configuración."""
import contextlib
import io
import json
import multiprocessing
import os
import time
import tkinter as tk
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image, ImageTk

from Simulador.GUI import backend
from .componentes import COMPONENTES
from .pestana_analisis import PestanaAnalisis
from .pestana_cargas import PestanaCargas
from .pestana_cohete import PestanaCohete
from .pestana_mapa import PestanaMapa
from .pestana_resultados import PestanaResultados
from .pestana_simulacion import PestanaSimulacion
from .pestana_tablas import TABLAS, PestanaTablas
from .tema import RECURSOS, Tema, a_numero, a_texto, aplicar, elegir_familias, fuente, guardar_modo, modo_guardado
from .widgets import Pestanas, boton, linea


class App(ctk.CTk):
    PESTANAS = (("Cohete", PestanaCohete), ("Tablas de Datos", PestanaTablas), ("Simulación", PestanaSimulacion),
                ("Análisis (CG-CP)", PestanaAnalisis), ("Resultados", PestanaResultados), ("Mapa", PestanaMapa),
                ("Cargas", PestanaCargas))
    ESPERA_MS = 300   # pausa tras el último cambio antes de recalcular CG y CP

    def __init__(self):
        super().__init__()
        aplicar(modo_guardado())
        elegir_familias()
        self.title("Simulador de vuelo · Propulsión UNAM")
        self.geometry("1400x900")
        self.minsize(1240, 720)
        self._poner_icono()
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Parámetros compartidos por todas las pestañas
        self.vars = {nombre: tk.StringVar(value=a_texto(valor)) for nombre, valor in backend.PARAMS_XITLE.items()}
        self.rutas = {clave: ruta if os.path.isfile(ruta) else None for clave, ruta in backend.RUTAS_XITLE.items()}
        self.hilos = ThreadPoolExecutor(max_workers=1)   # descargas del mapa del sitio
        self.proceso = self.tarea = None                 # simulación en curso
        self.resultado = None                            # (df, resumen) de la última simulación
        self.inicio = 0.0
        self._pendiente = None

        self._construir("Cohete")
        for variable in self.vars.values():
            variable.trace_add("write", lambda *_: self.al_cambiar())
        self.protocol("WM_DELETE_WINDOW", self.cerrar)

    # ------------------------------------------------------------ Estructura
    def _construir(self, pestana):
        """Crea el encabezado, las pestañas y la barra inferior con los colores del modo en uso.

        Los parámetros viven en self.vars y no en los controles, así que reconstruir todo no
        pierde nada de lo escrito.
        """
        self.configure(fg_color=Tema.FONDO)
        self._crear_encabezado()
        self.contenido = ctk.CTkFrame(self, fg_color="transparent")
        self.contenido.grid(row=1, column=0, sticky="nsew", padx=24, pady=(14, 14))
        self.contenido.grid_columnconfigure(0, weight=1)
        self.contenido.grid_rowconfigure(0, weight=1)
        self.pestanas = {nombre: clase(self.contenido, self) for nombre, clase in self.PESTANAS}
        self._crear_barra()

        self.navegacion.elegir(pestana)
        self.pestanas["Simulación"].sincronizar()
        if self.resultado is not None:
            self._mostrar_resultado(*self.resultado)
        if self.tarea is not None and not self.tarea.done():
            self.boton_simular.configure(state="disabled")
            self.progreso.configure(mode="indeterminate")
            self.progreso.start()
        self.refrescar()

    def cambiar_modo(self):
        """Pasa de modo oscuro a claro o al revés, y reconstruye la ventana con los colores nuevos."""
        modo = "claro" if Tema.modo == "oscuro" else "oscuro"
        guardar_modo(modo)
        pestana = self.navegacion.valor
        seleccion = self.pestanas["Cohete"].seleccion
        if self._pendiente is not None:
            self.after_cancel(self._pendiente)
            self._pendiente = None
        self.pestanas["Resultados"].detener()
        for parte in (self.encabezado, self.contenido, self.barra):
            parte.destroy()
        aplicar(modo)
        self._construir(pestana)
        self.pestanas["Cohete"].seleccionar(seleccion)

    def _crear_encabezado(self):
        self.encabezado = cabeza = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        cabeza.grid(row=0, column=0, sticky="ew")
        cabeza.grid_columnconfigure(2, weight=1)
        logo = Image.open(os.path.join(RECURSOS, Tema.LOGO))
        alto = 30
        self.logo = ctk.CTkImage(light_image=logo, dark_image=logo, size=(round(logo.width * alto / logo.height), alto))
        ctk.CTkLabel(cabeza, image=self.logo, text="").grid(row=0, column=0, sticky="w", padx=(24, 14), pady=(14, 0))
        ctk.CTkFrame(cabeza, width=1, height=26, corner_radius=0, fg_color=Tema.BORDE_CAMPO).grid(row=0, column=1, sticky="w", pady=(14, 0))
        ctk.CTkLabel(cabeza, text="Simulador de vuelo", font=fuente(13), text_color=Tema.TENUE, anchor="w").grid(
            row=0, column=2, sticky="w", padx=14, pady=(14, 0))
        self.boton_modo = boton(cabeza, "Modo claro" if Tema.modo == "oscuro" else "Modo oscuro", self.cambiar_modo,
                                width=120, height=30, font=fuente(12))
        self.boton_modo.grid(row=0, column=3, sticky="e", padx=24, pady=(14, 0))
        self.navegacion = Pestanas(cabeza, [n for n, _ in self.PESTANAS], self.mostrar_pestana)
        self.navegacion.grid(row=1, column=0, columnspan=4, sticky="w", padx=24, pady=(10, 0))
        linea(cabeza).grid(row=2, column=0, columnspan=4, sticky="ew")

    def _poner_icono(self):
        """Icono de la ventana: la P con el cohete del logo del equipo."""
        try:
            self._icono = ImageTk.PhotoImage(Image.open(os.path.join(RECURSOS, "icono.png")))
            self.iconphoto(True, self._icono)
        except (OSError, tk.TclError):
            pass

    def _crear_barra(self):
        self.barra = barra = ctk.CTkFrame(self, fg_color=Tema.BARRA, corner_radius=0, border_width=0)
        barra.grid(row=2, column=0, sticky="ew")
        barra.grid_columnconfigure(3, weight=1)
        linea(barra).grid(row=0, column=0, columnspan=4, sticky="ew")
        self.boton_simular = boton(barra, "Ejecutar simulación", self.simular, principal=True, height=40, width=200)
        self.boton_simular.grid(row=1, column=0, padx=(24, 8), pady=12)
        boton(barra, "Guardar datos", self.guardar_configuracion).grid(row=1, column=1, padx=4)
        boton(barra, "Cargar datos", self.cargar_configuracion).grid(row=1, column=2, padx=4)
        estado = ctk.CTkFrame(barra, fg_color="transparent")
        estado.grid(row=1, column=3, sticky="ew", padx=24)
        estado.grid_columnconfigure(0, weight=1)
        self.progreso = ctk.CTkProgressBar(estado, height=3, corner_radius=0, progress_color=Tema.ACENTO, fg_color=Tema.BORDE)
        self.progreso.set(1 if self.resultado is not None else 0)
        self.progreso.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        self.estado = ctk.CTkLabel(estado, text="Listo", font=fuente(12), text_color=Tema.TENUE, anchor="w")
        self.estado.grid(row=1, column=0, sticky="ew")

    def mostrar_pestana(self, nombre):
        for clave, pestana in self.pestanas.items():
            if clave == nombre:
                pestana.grid(row=0, column=0, sticky="nsew")
            else:
                pestana.grid_forget()

    def avisar(self, mensaje, color=None):
        self.estado.configure(text=mensaje, text_color=color or Tema.TENUE)

    # ------------------------------------------------------------ Parámetros
    def parametros(self):
        """Todos los parámetros como los espera el backend: números donde se puede, texto donde no."""
        return {nombre: a_numero(variable.get()) for nombre, variable in self.vars.items()}

    def numero(self, nombre):
        """Valor numérico de un parámetro. Lanza ValueError si el campo no tiene un número."""
        return float(self.vars[nombre].get())

    def restablecer_cohete(self):
        """Devuelve los campos de los componentes a los valores del Xitle II."""
        for comp in COMPONENTES:
            for c in comp.campos:
                self.vars[c.param].set(a_texto(backend.PARAMS_XITLE[c.param]))

    def al_cambiar(self):
        """Programa un recálculo. Varios cambios seguidos (al teclear) dan un solo recálculo."""
        if self._pendiente is not None:
            self.after_cancel(self._pendiente)
        self._pendiente = self.after(self.ESPERA_MS, self.refrescar)

    def calcular_estabilidad(self):
        """Devuelve (resultado de backend.analizar_estabilidad, None) o (None, mensaje de error)."""
        try:
            with contextlib.redirect_stdout(io.StringIO()):   # el motor imprime avisos al construir el cohete
                return backend.analizar_estabilidad(self.parametros(), self.rutas), None
        except Exception as error:
            return None, str(error)

    def refrescar(self):
        """Recalcula CG, CP y margen y actualiza las pestañas que dependen de los parámetros."""
        self._pendiente = None
        estabilidad, error = self.calcular_estabilidad()
        for nombre in ("Cohete", "Simulación", "Análisis (CG-CP)"):
            self.pestanas[nombre].refrescar(estabilidad)
        if self.tarea is None or self.tarea.done():
            self.avisar(f"Revisa los datos: {error}" if error else "Listo", Tema.ROJO if error else Tema.TENUE)

    # ------------------------------------------------------------ Simulación
    def simular(self):
        if self.tarea is not None and not self.tarea.done():
            return messagebox.showwarning("Simulación en curso", "Espere a que termine la simulación.")
        params = self.parametros()
        faltan = [t.nombre.lower() for t in TABLAS if not os.path.isfile(str(self.rutas.get(t.clave)))]
        if faltan:
            return messagebox.showerror("Faltan datos", "Cargue en 'Tablas de Datos' los archivos de: " + ", ".join(faltan) + ".")
        try:
            backend.validar_parametros(params)
        except ValueError as error:
            return messagebox.showerror("Error de validación", str(error))

        self.boton_simular.configure(state="disabled")
        self.resultado = None
        self.pestanas["Resultados"].limpiar("Simulando el vuelo...")
        self.pestanas["Mapa"].limpiar()
        self.pestanas["Cargas"].limpiar("Simulando el vuelo...")
        self.navegacion.elegir("Resultados")
        self.progreso.configure(mode="indeterminate")
        self.progreso.start()
        # La simulación corre en otro proceso: la ventana sigue respondiendo y el cálculo no comparte
        # memoria con Tk (ejecutar el simulador en un hilo de la interfaz no es seguro).
        self.proceso = ProcessPoolExecutor(max_workers=1, mp_context=multiprocessing.get_context("spawn"))
        self.tarea = self.proceso.submit(backend.ejecutar_simulacion, params, dict(self.rutas), None, True)
        self.inicio = time.time()
        self.after(200, self._esperar_simulacion)

    def _esperar_simulacion(self):
        if not self.tarea.done():
            self.avisar(f"Simulando el vuelo... {time.time() - self.inicio:.0f} s", Tema.TEXTO_2)
            self.after(200, self._esperar_simulacion)
            return
        self.proceso.shutdown(wait=False)
        self.progreso.stop()
        self.progreso.configure(mode="determinate")
        self.boton_simular.configure(state="normal")
        try:
            df, resumen = self.tarea.result()
        except Exception as error:
            self.progreso.set(0)
            self.pestanas["Resultados"].limpiar()
            self.avisar(f"Error: {error}", Tema.ROJO)
            messagebox.showerror("Error de simulación", f"Ocurrió un error en el simulador:\n\n{error}")
            return
        self.progreso.set(1)
        self.resultado = (df, resumen)
        self._mostrar_resultado(df, resumen)
        self.avisar(f"Simulación completada con {backend.etiqueta(resumen['integrador'])}: "
                    f"apogeo {resumen['apogeo']:.0f} m en t = {resumen['t_apogeo']:.1f} s", Tema.TEXTO_2)

    def _mostrar_resultado(self, df, resumen):
        self.pestanas["Resultados"].mostrar(df, resumen)
        self.pestanas["Mapa"].mostrar(df, resumen)
        self.pestanas["Cargas"].mostrar(resumen)

    # --------------------------------------------------------- Configuración
    def guardar_configuracion(self):
        """Guarda los parámetros y las rutas de las tablas, en el mismo formato que ModernGUI."""
        ruta = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")], title="Guardar configuración")
        if not ruta:
            return
        try:
            with open(ruta, "w", encoding="utf-8") as archivo:
                json.dump({**self.parametros(), **self.rutas}, archivo, indent=4, ensure_ascii=False)
        except OSError as error:
            return messagebox.showerror("Error al guardar", f"No se pudo guardar el archivo:\n{error}")
        self.avisar(f"Configuración guardada en {os.path.basename(ruta)}")

    def cargar_configuracion(self):
        ruta = filedialog.askopenfilename(filetypes=[("JSON", "*.json")], title="Cargar configuración")
        if not ruta:
            return
        try:
            with open(ruta, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except (OSError, ValueError) as error:
            return messagebox.showerror("Error al cargar", f"No se pudo leer el archivo:\n{error}")
        self.aplicar_configuracion(datos)
        self.avisar(f"Configuración cargada desde {os.path.basename(ruta)}")

    def aplicar_configuracion(self, datos):
        """Pone en los campos los valores de un diccionario de configuración."""
        for nombre, variable in self.vars.items():
            if nombre in datos:
                variable.set(a_texto(datos[nombre]))
        tablas = self.pestanas["Tablas de Datos"]
        for tabla in TABLAS:
            if datos.get(tabla.clave):
                tablas.cargar(tabla, datos[tabla.clave], avisar=False)
        if tablas.visible:
            tablas.visualizar(tablas.visible)
        self.pestanas["Simulación"].sincronizar()
        self.pestanas["Simulación"].cargar_mapa_sitio()
        self.refrescar()

    def cerrar(self):
        self.hilos.shutdown(wait=False, cancel_futures=True)
        if self.proceso is not None:
            self.proceso.shutdown(wait=False, cancel_futures=True)
        self.destroy()
