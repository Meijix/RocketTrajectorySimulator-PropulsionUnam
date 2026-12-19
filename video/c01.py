from comun import *


class C01(Escena):
    numero, nombre = "01", "El problema y el porqué"

    def escena(self):
        # --- El equipo y el cohete
        c = cohete(largo=10.0, exageracion=2.6, tramos=True).move_to(UP * 1.3)
        nombre = Tit("Xitle II", tam=40, color=ACENTO).next_to(c, UP, buff=0.5)
        with self.voz("Propulsión UNAM es un equipo de estudiantes que diseña, construye y vuela cohetes híbridos: "
                      "cohetes con combustible sólido y oxidante líquido."):
            self.play(Create(c), run_time=2.0)
            self.play(FadeIn(nombre, shift=DOWN * 0.15), run_time=0.6)

        datos = [("4.27 m", "de largo"), ("15.2 cm", "de diámetro"), ("46.6 kg", "al despegue"),
                 ("N₂O", "óxido nitroso como oxidante"), ("22 jun 2024", "Spaceport America, Nuevo México")]
        fichas = VGroup()
        for valor, texto in datos:
            fichas.add(VGroup(T(valor, tam=30, negrita=True), T(texto, tam=19, color=TENUE)).arrange(DOWN, buff=0.12))
        caber(fichas.arrange(RIGHT, buff=0.6), 13.2).move_to(DOWN * 1.2)
        with self.voz("El cohete de referencia es el Xitle II. Mide cuatro metros veintisiete, pesa cuarenta y seis kilos y medio "
                      "al despegue, usa óxido nitroso como oxidante, y voló el veintidós de junio de dos mil veinticuatro "
                      "en Spaceport America, en Nuevo México."):
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.2) for f in fichas], lag_ratio=0.9), run_time=9.0)

        # --- Cuatro preguntas
        preguntas = [("¿Es estable?", AZUL), ("¿Qué altura alcanza?", ACENTO), ("¿Qué cargas soporta?", ROJO), ("¿Dónde cae?", VERDE)]
        cajas = VGroup(*[caja_texto(p, tam=22, borde=col, negrita=True, margen=0.3) for p, col in preguntas])
        caber(cajas.arrange(RIGHT, buff=0.3), 13.2).move_to(DOWN * 1.4)
        with self.voz("Cada lanzamiento representa un esfuerzo grande. Por eso conviene saber antes, con una simulación, "
                      "cuatro cosas: si el cohete es estable, qué altura alcanza, qué cargas soporta y dónde cae."):
            self.play(FadeOut(fichas), run_time=0.5)
            self.wait(3.2)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in cajas], lag_ratio=0.8), run_time=5.0)
        self.limpiar()

        # --- Por qué uno propio
        otros = VGroup(caja_texto("OpenRocket", tam=28, color=TENUE), caja_texto("RocketPy", tam=28, color=TENUE))
        otros.arrange(RIGHT, buff=0.6).move_to(UP * 2.0)
        pregunta = Tit("¿Por qué escribir otro?", tam=40, color=ACENTO).move_to(UP * 0.5)
        with self.voz("Ya existen programas que responden esas preguntas, como OpenRocket y RocketPy. ¿Por qué escribir otro?"):
            self.play(FadeIn(otros, shift=DOWN * 0.2), run_time=1.0)
            self.wait(2.5)
            self.play(Write(pregunta), run_time=1.2)

        r1 = tarjeta("1 · Entender", ["Qué ecuaciones se resuelven,", "con qué hipótesis", "y con cuánto error."], ancho=4.0, tam=19, color=AZUL)
        r2 = tarjeta("2 · Poder cambiarlo", ["Otro integrador, otro viento,", "otro paracaídas, o un cálculo", "nuevo: las cargas estructurales."], ancho=4.0, tam=19, color=VERDE)
        r3 = tarjeta("3 · La pregunta de la tesis", ["¿Qué método numérico", "conviene para este", "problema?"], ancho=4.0, tam=19, color=ACENTO)
        razones = caber(VGroup(r1, r2, r3).arrange(RIGHT, buff=0.3, aligned_edge=UP), 13.2).move_to(DOWN * 1.6)
        with self.voz("La primera razón es entender qué hay detrás: qué ecuaciones se resuelven, con qué hipótesis y con cuánto error."):
            self.play(otros.animate.set_opacity(0.35), pregunta.animate.scale(0.7).move_to(UP * 0.7), run_time=0.7)
            self.play(FadeIn(r1, shift=UP * 0.2), run_time=0.8)
        with self.voz("La segunda es poder cambiarlo: probar otro integrador, otro modelo de viento o de paracaídas, "
                      "o añadir un cálculo nuevo, como el de las cargas estructurales."):
            self.play(FadeIn(r2, shift=UP * 0.2), run_time=0.8)
        with self.voz("Y hay una pregunta matemática de fondo, que es la de la tesis: qué método numérico conviene para este problema. "
                      "Para contestarla hace falta un simulador en el que el integrador se pueda cambiar y medir."):
            self.play(FadeIn(r3, shift=UP * 0.2), run_time=0.8)
            self.wait(2.0)
            self.play(r3.animate.scale(1.06), rate_func=there_and_back, run_time=1.2)
        self.limpiar()
