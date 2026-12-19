from comun import *


class K14(EscenaCodigo):
    numero, nombre = "14", "Una simulación, de principio a fin"

    def escena(self):
        lineas = [
            (0, "clic en «Ejecutar simulación»", TENUE, ""),
            (0, "App.simular()", AMARILLO, "app.py"),
            (1, "backend.validar_parametros(params)", VERDE, "backend.py"),
            (1, "ProcessPoolExecutor.submit(...)", AMARILLO, "otro proceso"),
            (2, "backend.ejecutar_simulacion(params, rutas)", VERDE, "backend.py"),
            (3, "construir_cohete()  →  Cono, Cilindro, Aletas  →  Cohete", AZUL, "componentes.py, cohete.py"),
            (3, "crear_viento(), crear_atmosfera()  →  Vuelo", AZUL, "viento.py, atmosfera.py"),
            (3, "Vuelo.simular_vuelo(estado, t_max, dt, dt_out, integrador)", ACENTO, "vuelo.py"),
            (4, "solve_ivp(fun_derivs, eventos)     una vez por fase", ACENTO, "SciPy"),
            (5, "fun_derivs(t, y)     miles de veces", ACENTO, "vuelo.py"),
            (6, "actualizar_masa · vector_en · calc_aero · calc_empuje", AZUL, ""),
            (4, "recalcula fuerzas, Mach y ángulos sobre la trayectoria", ACENTO, "vuelo.py"),
            (3, "DataFrame + resumen", VERDE, "backend.py"),
            (3, "cargas.envolvente()  →  resistencia.verificar()", ROJO, "cargas.py, resistencia.py"),
            (0, "App._esperar_simulacion()     cada 200 ms", AMARILLO, "app.py"),
            (1, "Resultados.mostrar · Mapa.mostrar · Cargas.mostrar", AMARILLO, "pestana_*.py"),
        ]
        filas = VGroup()
        for nivel, texto, color, donde in lineas:
            t = Mono(texto, tam=21, color=color)
            t.shift(RIGHT * (0.42 * nivel - t.get_left()[0]))
            filas.add(t)
        filas.arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        for t, (nivel, _, _, _) in zip(filas, lineas):
            t.shift(RIGHT * 0.42 * nivel)
        archivos = VGroup(*[T(d, tam=17, color=APAGADO) for _, _, _, d in lineas])
        bloque = VGroup(filas, archivos)
        for t, a in zip(filas, archivos):
            a.move_to([filas.get_right()[0] + 0.6 + a.width / 2, t.get_center()[1], 0])
        caber(bloque, 13.3, 6.2).move_to(DOWN * 0.35)

        def mostrar(a, b):
            return AnimationGroup(*[FadeIn(filas[i], shift=RIGHT * 0.15) for i in range(a, b)], *[FadeIn(archivos[i]) for i in range(a, b)], lag_ratio=0.25)

        with self.voz("Juntemos todo. Esto es lo que pasa, función por función, desde que se oprime el botón. La ventana valida los "
                      "parámetros y le encarga la simulación a otro proceso."):
            self.wait(2.5)
            self.play(mostrar(0, 4), run_time=4.0)
        with self.voz("En ese proceso, el backend construye el cohete con sus piezas, crea el viento y la atmósfera, "
                      "arma el objeto Vuelo y llama a simular vuelo."):
            self.play(mostrar(4, 8), run_time=5.0)
        with self.voz("Simular vuelo llama al integrador una vez por fase. El integrador llama miles de veces a la función de derivadas, "
                      "y esta, en cada llamada, actualiza la masa, pide el viento y calcula las fuerzas."):
            self.play(mostrar(8, 11), run_time=5.0)
        with self.voz("Al terminar se recalculan las fuerzas sobre la trayectoria. El backend arma la tabla y el resumen, "
                      "y calcula las cargas y la resistencia."):
            self.play(mostrar(11, 14), run_time=4.5)
        with self.voz("Y de regreso en la ventana, que no dejó de responder, la función que pregunta cada doscientos milisegundos "
                      "recoge el resultado y lo reparte a las pestañas."):
            self.play(mostrar(14, 16), run_time=3.0)
        self.limpiar()

        # --- Dónde tocar
        cambios = [("Otro cohete", "los campos de la interfaz, o una copia de XitleFile.py"),
                   ("Otra fuerza u otro modelo", "Vuelo.fun_derivs y las funciones que llama"),
                   ("Otro integrador", "una clase con step en integradores.py y una línea en metodos.py"),
                   ("Otro campo en la interfaz", "PARAMS_XITLE y un Campo en COMPONENTES; una prueba avisa si falta"),
                   ("Otra gráfica", "una Serie en graficas.py"),
                   ("Otro material", "una entrada en estructura_xitle.json")]
        filas = VGroup()
        for quiero, toco in cambios:
            a = T(quiero, tam=22, negrita=True, color=ACENTO)
            b = T(toco, tam=20, color=TEXTO_2)
            a.move_to(ORIGIN, aligned_edge=LEFT)
            b.move_to(RIGHT * 4.3, aligned_edge=LEFT)
            filas.add(VGroup(a, b))
        filas.arrange(DOWN, aligned_edge=LEFT, buff=0.42)
        caber(filas, 13.0).move_to(DOWN * 0.5)
        titulo = Tit("Dónde tocar para cambiar algo", tam=26).to_edge(UP, buff=0.9)
        with self.voz("Con ese mapa en la cabeza, es fácil saber dónde tocar. Para otro cohete: los campos de la interfaz, o una copia "
                      "del archivo que define al Xitle II. Para otra fuerza: la función de derivadas. Para otro integrador: una clase "
                      "con el método step, y una línea en el catálogo."):
            self.play(FadeIn(titulo), run_time=0.5)
            self.wait(2.5)
            self.play(LaggedStart(*[FadeIn(f, shift=RIGHT * 0.15) for f in filas[:3]], lag_ratio=0.9), run_time=10.0)
        with self.voz("Para otro campo en la interfaz: un parámetro en el backend y un Campo en la tabla de componentes. "
                      "Para otra gráfica: una Serie. Y para otro material: una entrada en el archivo de la estructura."):
            self.play(LaggedStart(*[FadeIn(f, shift=RIGHT * 0.15) for f in filas[3:]], lag_ratio=0.9), run_time=8.0)
        self.limpiar(t=0.6)
        if self.cabecera is not None:
            self.play(FadeOut(self.cabecera), run_time=0.3)
            self.cabecera = None

        logo = imagen("Simulador/GUI/propulsion/recursos/logo.png", ancho=3.4).to_edge(UP, buff=0.9)
        cierre = VGroup(T("Natalia Edith Mejia Bautista", tam=26, negrita=True),
                        T("Simulador de vuelo de cohetes  ·  Propulsión UNAM", tam=20, color=TENUE),
                        Mono("github.com/Meijix/RocketTrajectorySimulator-PropulsionUnam", tam=19, color=ACENTO),
                        T("El primer video explica el modelo y sus razones; este, el código.", tam=19, color=TENUE))
        cierre.arrange(DOWN, buff=0.4).move_to(DOWN * 0.6)
        with self.voz("Ese es el código por dentro. El otro video explica el modelo y sus razones; este, cómo está escrito. "
                      "El repositorio es abierto, con licencia MIT. Gracias por ver."):
            self.play(FadeIn(logo), run_time=0.7)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in cierre], lag_ratio=0.6), run_time=4.0)
        self.wait(2.0)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.2)
