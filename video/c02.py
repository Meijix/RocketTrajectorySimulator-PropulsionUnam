from comun import *


class C02(Escena):
    numero, nombre = "02", "Qué hace y cómo está organizado"

    def escena(self):
        # --- Seis pasos
        pasos = [("1", "Armar\nel cohete", "piezas → masa,\nCG, CP, inercia"),
                 ("2", "Fijar\nel entorno", "atmósfera y viento\ndel sitio y del día"),
                 ("3", "Plantear\nlas ecuaciones", "8 ecuaciones\ndiferenciales"),
                 ("4", "Integrar", "del riel\nal impacto"),
                 ("5", "Calcular\nlo demás", "fuerzas, mapa,\ncargas"),
                 ("6", "Mostrar\no guardar", "interfaz,\nCSV y JSON")]
        cajas = VGroup()
        for n, titulo, detalle in pasos:
            caja = panel(2.05, 2.7)
            num = Tit(n, tam=34, color=ACENTO)
            tit = VGroup(*[T(l, tam=21, negrita=True) for l in titulo.split("\n")]).arrange(DOWN, buff=0.07)
            det = VGroup(*[T(l, tam=16, color=TENUE) for l in detalle.split("\n")]).arrange(DOWN, buff=0.07)
            contenido = VGroup(num, tit, det).arrange(DOWN, buff=0.22).move_to(caja)
            cajas.add(VGroup(caja, contenido))
        cajas.arrange(RIGHT, buff=0.22).move_to(UP * 0.3)
        flechas = VGroup(*[flecha(cajas[i].get_right(), cajas[i + 1].get_left(), color=ACENTO, grosor=2, punta=0.12)
                           for i in range(5)])
        titulo = self.subtitulo("Un vuelo se calcula en seis pasos")
        with self.voz("Un vuelo se calcula en seis pasos."):
            self.play(FadeIn(titulo), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.15) for x in cajas], lag_ratio=0.15), run_time=1.6)

        def enfocar(i):
            return AnimationGroup(*[cajas[j].animate.set_opacity(1.0 if j == i else 0.3) for j in range(6)],
                                  *[flechas[j].animate.set_opacity(0.3) for j in range(len(flechas))])

        frases = [
            "Uno: armar el cohete a partir de sus piezas, para conocer su masa, su centro de gravedad, su centro de presión y su inercia.",
            "Dos: fijar el entorno, es decir, la atmósfera y el viento del sitio y del día del lanzamiento.",
            "Tres: plantear las ecuaciones de movimiento. Son ocho ecuaciones diferenciales ordinarias.",
            "Cuatro: integrarlas en el tiempo, desde el reposo en el riel hasta el impacto.",
            "Cinco: con la trayectoria, calcular todo lo demás: las fuerzas, las coordenadas sobre el mapa y las cargas en la estructura.",
            "Y seis: mostrar los resultados en la interfaz, o guardarlos en archivos.",
        ]
        self.add(flechas)
        for i, frase in enumerate(frases):
            with self.voz(frase):
                self.play(enfocar(i), run_time=0.5)
        self.play(*[x.animate.set_opacity(1) for x in cajas], run_time=0.4)
        self.limpiar()

        # --- Mapa del repositorio
        def carpeta(nombre, detalle, color=TEXTO, sangria=0.0):
            n = Mono(nombre, tam=20, color=color)
            d = T(detalle, tam=18, color=TENUE)
            fila = VGroup(n, d)
            d.next_to(n, RIGHT, buff=0.3).align_to(n, DOWN)
            fila.shift(RIGHT * sangria)
            return fila

        def bloque(nombre, color, hijos):
            cab = Mono(nombre, tam=24, color=color)
            filas = VGroup(*[carpeta(a, b, sangria=0.0) for a, b in hijos]).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
            ancho_n = max(f[0].width for f in filas)
            for f in filas:
                f[1].set_x(f[0].get_left()[0] + ancho_n + 0.3 + f[1].width / 2)
            g = VGroup(cab, filas).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
            filas.shift(RIGHT * 0.4)
            caja = panel(g.width + 0.6, g.height + 0.5, borde=color)
            g.move_to(caja).align_to(caja, LEFT).shift(RIGHT * 0.3)
            return VGroup(caja, g)

        paquetes = bloque("Paquetes/", AZUL, [("PaqueteFisica/", "cohete, vuelo, atmósfera, viento, cargas"),
                                             ("PaqueteEDOs/", "integradores y catálogo de métodos"),
                                             ("utils/", "guardar, coordenadas, dibujo")])
        simulador = bloque("Simulador/", ACENTO, [("src/", "el Xitle II y los scripts de vuelo"),
                                                  ("GUI/", "las dos interfaces y su backend"),
                                                  ("Visualizacion/", "gráficas y animaciones"),
                                                  ("Resultados/", "corridas guardadas"),
                                                  ("CasosSimples/", "problemas con solución exacta")])
        capas = caber(VGroup(paquetes, simulador).arrange(DOWN, buff=0.7, aligned_edge=LEFT), 7.4).to_edge(LEFT, buff=0.4).shift(DOWN * 0.35)
        otros = VGroup(*[carpeta(a, b) for a, b in [("Archivos/", "curvas, tablas, vuelo real"),
                                                    ("tests/", "169 pruebas automáticas"),
                                                    ("articulo_boletin/", "experimentos del artículo"),
                                                    ("docs/", "documentación y reporte"),
                                                    ("empaquetado/", "receta del ejecutable")]])
        otros.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        ancho_n = max(f[0].width for f in otros)
        for f in otros:
            f[1].set_x(f[0].get_left()[0] + ancho_n + 0.3 + f[1].width / 2)
        caber(otros, 5.4).to_edge(RIGHT, buff=0.4).shift(DOWN * 0.3)
        titulo2 = self.subtitulo("El repositorio tiene dos capas")
        x_usa = simulador.get_left()[0] + 1.4
        usa = Arrow([x_usa, simulador.get_top()[1], 0], [x_usa, paquetes.get_bottom()[1], 0], color=TENUE, buff=0.04, stroke_width=3,
                    tip_length=0.15, max_tip_length_to_length_ratio=0.6)
        usa_t = T("usa", tam=16, color=TENUE).next_to(usa, RIGHT, buff=0.12)

        with self.voz("El repositorio tiene dos capas. Paquetes es la biblioteca: la física, los integradores y las utilidades. "
                      "No sabe nada de un cohete en particular."):
            self.play(FadeIn(titulo2), run_time=0.5)
            self.play(FadeIn(paquetes, shift=RIGHT * 0.2), run_time=1.0)
        with self.voz("Simulador es todo lo que usa esa biblioteca para el Xitle II: la definición del cohete, los scripts de vuelo, "
                      "la interfaz gráfica y los resultados guardados."):
            self.play(FadeIn(simulador, shift=RIGHT * 0.2), run_time=1.0)
            self.play(GrowArrow(usa), FadeIn(usa_t), run_time=0.8)
        with self.voz("Alrededor están los datos de entrada, las pruebas automáticas, los experimentos del artículo, "
                      "la documentación y la receta del ejecutable."):
            self.play(LaggedStart(*[FadeIn(x, shift=LEFT * 0.2) for x in otros], lag_ratio=0.6), run_time=6.0)
        nota = tarjeta("Por qué separarlo así", ["Un cohete distinto es un archivo", "de definición nuevo.", "La física no se toca."],
                       ancho=5.0, tam=19).next_to(otros, DOWN, buff=0.45).align_to(otros, LEFT)
        with self.voz("¿Por qué separarlo así? Porque un cohete distinto es solo un archivo de definición nuevo. La física no se toca."):
            self.play(otros.animate.shift(UP * 0.9), run_time=0.5)
            nota.next_to(otros, DOWN, buff=0.4).align_to(otros, LEFT)
            self.play(FadeIn(nota, shift=UP * 0.2), run_time=0.8)
            self.play(Indicate(paquetes[1][0], color=TEXTO, scale_factor=1.15), run_time=1.2)
        self.limpiar()
