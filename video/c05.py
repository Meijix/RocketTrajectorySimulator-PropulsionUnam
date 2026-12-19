from comun import *


class C05(Escena):
    numero, nombre = "05", "La atmósfera y el viento"

    def escena(self):
        a, v = DATOS["atmosfera"], DATOS["viento"]

        # --- Qué se necesita del aire
        rho = VGroup(M(r"\rho", tam=64, color=ACENTO), T("densidad", tam=22), M(r"\text{fuerza aerodinámica}\ \propto\ \rho\,v^2", tam=30, color=TENUE))
        cs = VGroup(M(r"c_s", tam=64, color=AZUL), T("velocidad del sonido", tam=22), M(r"M=\frac{v}{c_s}", tam=32, color=TENUE))
        rho.arrange(DOWN, buff=0.3)
        cs.arrange(DOWN, buff=0.3)
        par = VGroup(rho, cs).arrange(RIGHT, buff=2.2, aligned_edge=UP).move_to(UP * 0.2)
        with self.voz("El aire entra en el modelo por dos cantidades. La densidad, de la que depende toda fuerza aerodinámica. "
                      "Y la velocidad del sonido, que da el número de Mach."):
            self.play(FadeIn(rho, shift=UP * 0.2), run_time=1.0)
            self.wait(3.0)
            self.play(FadeIn(cs, shift=UP * 0.2), run_time=1.0)
        self.limpiar()

        # --- ISA ajustada
        datos = VGroup(*[VGroup(T(val, tam=28, negrita=True, color=col), T(txt, tam=18, color=TENUE)).arrange(DOWN, buff=0.12)
                         for val, txt, col in [("1395 m", "altitud del sitio", TEXTO), ("+20 °C", "respecto a la estándar", ACENTO),
                                               ("868.5 hPa", "presión medida en el sitio", TEXTO)]])
        datos.arrange(RIGHT, buff=1.0).move_to(UP * 1.7)
        ecs = VGroup(M(r"\frac{dp}{dz}=-\rho\,g", tam=42), M(r"\rho=\frac{p}{R\,T}", tam=42)).arrange(RIGHT, buff=1.6).move_to(DOWN * 0.6)
        nombres = VGroup(T("equilibrio hidrostático", tam=18, color=TENUE).next_to(ecs[0], DOWN, buff=0.3),
                         T("gas ideal", tam=18, color=TENUE).next_to(ecs[1], DOWN, buff=0.3))
        titulo = self.subtitulo("Atmósfera estándar, ajustada al sitio y al día")
        with self.voz("El modelo es la atmósfera estándar internacional, por capas, ajustada con tres datos: la altitud del sitio, "
                      "la diferencia de temperatura respecto a la estándar, y la presión medida."):
            self.play(FadeIn(titulo), run_time=0.6)
            self.wait(3.5)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in datos], lag_ratio=0.9), run_time=5.0)
        with self.voz("La presión a cada altura sale de integrar el equilibrio hidrostático desde el sitio. "
                      "Y la densidad, de la ecuación de gas ideal."):
            self.play(Write(ecs[0]), FadeIn(nombres[0]), run_time=1.5)
            self.wait(2.0)
            self.play(Write(ecs[1]), FadeIn(nombres[1]), run_time=1.5)
        self.limpiar()

        # --- Densidad: nivel del mar contra el día
        g = ejes([0, 9, 1], [0.3, 1.3, 0.2], ancho=7.6, alto=4.0, xlabel="Altura sobre el punto de partida (km)", ylabel="Densidad (kg/m³)",
                 decimales=(0, 1))
        g.move_to(LEFT * 2.0 + DOWN * 0.5)
        z = np.array(a["z"]) / 1000
        c_mar = curva(g.ax, z, a["rho_estandar_mar"], color=TENUE)
        c_dia = curva(g.ax, z, a["rho_dia"], color=ACENTO)
        l_mar = T("estándar, desde el nivel del mar", tam=17, color=TENUE).next_to(g.ax.c2p(1.2, 1.12), RIGHT, buff=0.1)
        l_dia = T("22 de junio de 2024, desde el sitio", tam=17, color=ACENTO).move_to(g.ax.c2p(2.7, 0.5))
        cifra = VGroup(T("17 %", tam=54, color=ACENTO, negrita=True), parrafo(["menos denso en", "la plataforma"], tam=20, color=TEXTO_2, sep=0.08))
        cifra.arrange(DOWN, buff=0.2).to_edge(RIGHT, buff=0.9).shift(UP * 0.5)
        with self.voz("Spaceport America está a mil trescientos noventa y cinco metros, y ese día hubo unos veinte grados más que en la "
                      "atmósfera estándar. En la plataforma, el aire era diecisiete por ciento menos denso que al nivel del mar."):
            self.play(FadeIn(g), run_time=0.6)
            self.play(Create(c_mar), FadeIn(l_mar), run_time=2.0)
            self.wait(2.5)
            self.play(Create(c_dia), FadeIn(l_dia), run_time=2.0)
            self.wait(1.5)
            self.play(FadeIn(cifra, shift=UP * 0.2), run_time=0.8)
        nota = T("La primera versión del código suponía el nivel del mar.", tam=19, color=TENUE).to_edge(DOWN, buff=0.35)
        with self.voz("La primera versión del código suponía el nivel del mar. Por eso las cifras de la tesis no coinciden con las de ahora."):
            self.play(FadeIn(nota), run_time=0.6)
        self.limpiar()

        # --- Viento: perfil
        titulo = self.subtitulo("El viento: una base y ráfagas")
        gp = ejes([0, 8, 2], [0, 7, 1], ancho=3.6, alto=4.2, xlabel="Rapidez (m/s)", ylabel="Altura sobre el sitio (km)")
        gp.move_to(LEFT * 4.2 + DOWN * 0.7)
        niv = v["niveles"]
        perfil = curva(gp.ax, [n[1] for n in niv], [n[0] / 1000 for n in niv], color=AZUL)
        pts = VGroup(*[Dot(gp.ax.c2p(n[1], n[0] / 1000), color=AZUL, radius=0.07) for n in niv])
        with self.voz("El viento es horizontal y tiene dos partes. La primera es una base que cambia con la altura: "
                      "el perfil del día, con seis niveles. Cerca del suelo soplaba a uno o dos metros por segundo; arriba de seis kilómetros, a siete."):
            self.play(FadeIn(titulo), FadeIn(gp), run_time=0.8)
            self.wait(4.0)
            self.play(LaggedStart(*[GrowFromCenter(p) for p in pts], lag_ratio=0.3), Create(perfil), run_time=3.0)

        gr = ejes([0, 40, 10], [0, 4, 1], ancho=6.6, alto=2.4, xlabel="Tiempo (s)", ylabel="Rapidez (m/s)")
        gr.move_to(RIGHT * 3.0 + UP * 0.45)
        serie = curva(gr.ax, v["t"], v["rapidez"], color=ACENTO, grosor=2.5)
        sorteos = VGroup(*[Dot(gr.ax.c2p(t, np.interp(t, v["t"], v["rapidez"])), color=TEXTO, radius=0.04) for t in range(0, 41)])
        r_t = T("Serie de ráfagas a 500 m de altura (semilla 2024)", tam=16, color=TENUE).next_to(gr, UP, buff=0.15)
        with self.voz("La segunda son las ráfagas. Cada segundo se sortea una ráfaga, que se suma a la rapidez base, "
                      "y una pequeña desviación de la dirección. Entre un sorteo y el siguiente se interpola."):
            self.play(FadeIn(gr), FadeIn(r_t), run_time=0.8)
            self.play(LaggedStart(*[GrowFromCenter(p) for p in sorteos], lag_ratio=0.08), run_time=4.0)
            self.play(Create(serie), run_time=3.5, rate_func=linear)

        porque = tarjeta("Por qué interpolar y no sortear cada vez",
                         ["Un integrador evalúa las ecuaciones varias veces", "por paso, y a veces repite el paso.",
                          "El viento tiene que ser el mismo cada vez", "que se pregunta por el mismo instante."], ancho=6.6, tam=17)
        porque.next_to(gr, DOWN, buff=0.75).align_to(gr, LEFT).shift(LEFT * 0.4)
        with self.voz("¿Por qué no sortear un número nuevo cada vez que se pregunta por el viento? Porque un integrador evalúa las "
                      "ecuaciones varias veces en cada paso, y a veces repite el paso. El viento tiene que ser el mismo cada vez "
                      "que se pregunta por el mismo instante."):
            porque.to_edge(DOWN, buff=0.2).set_x(3.0)
            self.play(FadeIn(porque, shift=UP * 0.2), run_time=0.8)
        with self.voz("Con una semilla, además, la corrida se repite idéntica. Sin ella, cada corrida tiene sus propias ráfagas."):
            self.play(Indicate(r_t, color=ACENTO, scale_factor=1.05), run_time=1.5)
        self.limpiar()
