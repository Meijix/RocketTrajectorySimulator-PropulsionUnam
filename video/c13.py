from comun import *


class C13(Escena):
    numero, nombre = "13", "Por qué así, y sus límites"

    def escena(self):
        grupos = [
            ("El modelo", AZUL, [("Propelente según el impulso", "las dos tablas del motor duran distinto"),
                                 ("Masa dentro de las derivadas", "todo integrador ve la masa correcta"),
                                 ("Ráfagas interpoladas", "el mismo viento en el mismo instante")]),
            ("Lo numérico", ACENTO, [("Un solo catálogo de métodos", "un nombre es un método"),
                                     ("Dormand-Prince 5(4) por omisión", "no es rígido; el más barato con precisión de sobra"),
                                     ("Integración por fases", "cada paracaídas, en su instante exacto")]),
            ("El programa", VERDE, [("Biblioteca separada del cohete", "otro cohete es solo otro archivo"),
                                    ("Cálculo fuera de la ventana", "se prueba sin abrir la interfaz"),
                                    ("Simulación en otro proceso", "la ventana no se congela")]),
        ]
        bloques = VGroup()
        for nombre, color, filas in grupos:
            cab = Tit(nombre, tam=22, color=color)
            renglones = VGroup()
            for decision, razon in filas:
                d = T(decision, tam=20, negrita=True)
                r = T(razon, tam=18, color=TENUE)
                renglones.add(VGroup(d, r))
            for ren in renglones:
                ren[0].move_to(ORIGIN, aligned_edge=LEFT)
                ren[1].move_to(RIGHT * 5.2, aligned_edge=LEFT)
            renglones.arrange(DOWN, aligned_edge=LEFT, buff=0.22)
            bloques.add(VGroup(cab, renglones).arrange(DOWN, aligned_edge=LEFT, buff=0.22))
        bloques.arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        caber(bloques, 12.6, 5.6).move_to(DOWN * 0.45)
        cab_d = T("decisión", tam=15, color=APAGADO).next_to(bloques, UP, buff=0.15).align_to(bloques[0][1][0][0], LEFT)
        cab_r = T("razón", tam=15, color=APAGADO).next_to(bloques, UP, buff=0.15).align_to(bloques[0][1][0][1], LEFT)
        with self.voz("Para cerrar, las decisiones de diseño, cada una con su razón."):
            self.play(FadeIn(cab_d), FadeIn(cab_r), *[FadeIn(b[0]) for b in bloques], run_time=1.0)
        frases = [
            "En el modelo: el propelente se consume según el impulso, porque las dos tablas del motor duran distinto. La masa se actualiza "
            "dentro de las derivadas, para que todo integrador la vea bien. Y las ráfagas se interpolan, para que el viento sea el mismo "
            "en el mismo instante.",
            "En lo numérico: un solo catálogo de métodos, para que un nombre sea un método. Dormand-Prince cinco cuatro por omisión, porque "
            "el problema no es rígido y es el más barato con precisión de sobra. E integración por fases, para que cada paracaídas se abra "
            "en su instante exacto.",
            "Y en el programa: la biblioteca separada del cohete, para que otro cohete sea solo otro archivo. El cálculo fuera de la ventana, "
            "para poder probarlo. Y la simulación en otro proceso, para que la ventana no se congele.",
        ]
        for bloque, frase in zip(bloques, frases):
            with self.voz(frase):
                dur = self.duracion_voz
                for ren in bloque[1]:
                    self.play(FadeIn(ren, shift=RIGHT * 0.15), run_time=0.7)
                    self.wait(dur / 3 - 0.9)
        self.limpiar()

        # --- Límites
        titulo = self.subtitulo("Lo que no hace")
        limites = vinetas([["Modelo plano: sin alabeo ni guiñada.", "El viento cruzado desplaza al cohete, pero no lo gira."],
                           ["Barrowman hasta Mach 1, fuera de su intervalo."],
                           ["Empuje de la prueba estática, sin corregir por la altura."],
                           ["Inflado del paracaídas: un modelo sencillo."],
                           ["Estructura: análisis cuasiestático, con materiales de catálogo."],
                           ["Apogeo del Xitle II: casi 8 % por arriba del medido."]], tam=21, marca=AMARILLO, sep=0.3)
        caber(limites, 12.0, 4.6).move_to(DOWN * 0.5)
        with self.voz("También hay que saber qué no hace. El modelo es plano: no hay alabeo ni guiñada. Las fórmulas de Barrowman se usan "
                      "hasta Mach uno, fuera de su intervalo. Y el empuje es el de la prueba estática, sin corregir por la altura."):
            self.play(FadeIn(titulo), run_time=0.5)
            self.wait(2.0)
            self.play(LaggedStart(*[FadeIn(x, shift=RIGHT * 0.15) for x in limites[:3]], lag_ratio=0.9), run_time=9.0)
        with self.voz("El inflado del paracaídas y la comprobación de la estructura son estimaciones. Y el apogeo del Xitle II queda "
                      "casi ocho por ciento por arriba del medido."):
            self.play(LaggedStart(*[FadeIn(x, shift=RIGHT * 0.15) for x in limites[3:]], lag_ratio=0.9), run_time=6.0)
        self.limpiar()

        titulo = self.subtitulo("Pendientes")
        pend = VGroup(*[tarjeta(t, lineas, ancho=3.9, tam=19, color=col) for t, lineas, col in
                        [("Seis grados de libertad", ["Alabeo, guiñada y", "movimiento fuera del plano."], AZUL),
                         ("Monte Carlo", ["Dispersión del punto de caída", "ante datos inciertos."], ACENTO),
                         ("Más estructura", ["Uniones atornilladas, herrajes", "de recuperación, tanque a presión."], VERDE)]])
        caber(pend.arrange(RIGHT, buff=0.3, aligned_edge=UP), 13.0).move_to(DOWN * 0.3)
        with self.voz("Quedan tres pendientes: pasar a seis grados de libertad; hacer análisis de dispersión por Monte Carlo; "
                      "y comprobar el resto de la estructura: las uniones, los herrajes de recuperación y el tanque a presión."):
            self.play(FadeIn(titulo), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in pend], lag_ratio=0.9), run_time=8.0)
        self.limpiar()
