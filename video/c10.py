from comun import *


class C10(Escena):
    numero, nombre = "10", "Cargas y resistencia"

    def escena(self):
        ca, re = DATOS["cargas"], DATOS["resistencia"]

        # --- La viga libre
        c = cohete(largo=9.5, exageracion=2.8, tramos=True)
        c.move_to(UP * 1.0)
        r = c.radio
        empuje = Arrow(c.p(4.266) + RIGHT * 1.6, c.p(4.266), color=ACENTO, stroke_width=6, buff=0.05, tip_length=0.25)
        t_emp = T("empuje", tam=18, color=ACENTO).next_to(empuje, UP, buff=0.1)
        arrastre = Arrow(c.p(0) + LEFT * 1.3, c.p(0), color=ROJO, stroke_width=6, buff=0.05, tip_length=0.25)
        t_arr = T("arrastre", tam=18, color=ROJO).next_to(arrastre, UP, buff=0.1)
        normales = VGroup(*[Arrow(c.p(s, -r - 1.0), c.p(s, -r), color=AZUL, stroke_width=4, buff=0.03, tip_length=0.18)
                            for s in (0.377, 3.984)])
        t_nor = T("fuerza normal", tam=18, color=AZUL).next_to(normales, DOWN, buff=0.1)
        inercia = VGroup(*[Arrow(c.p(s, r + 0.55), c.p(s, r + 0.1), color=TENUE, stroke_width=2, buff=0, tip_length=0.1)
                           for s in np.linspace(0.3, 3.7, 12)])
        t_in = T("fuerzas de inercia (masa × aceleración), repartidas", tam=16, color=TENUE).next_to(inercia, UP, buff=0.1)
        with self.voz("Con la trayectoria ya simulada se calcula lo que soporta la estructura. El cohete se trata como una viga libre, "
                      "sin apoyos."):
            self.play(Create(c), run_time=1.5)
        corte = DashedLine(c.p(2.6, r + 0.4), c.p(2.6, -r - 0.4), color=AMARILLO, stroke_width=3)
        t_corte = T("corte", tam=16, color=AMARILLO).next_to(corte, DOWN, buff=0.08)
        internas = VGroup(*[caja_texto(t, tam=20, borde=col, negrita=True) for t, col in
                            [("Compresión  (N)", ACENTO), ("Cortante  (N)", AZUL), ("Momento flector  (N·m)", ROJO)]])
        internas.arrange(RIGHT, buff=0.4).move_to(DOWN * 2.4)
        with self.voz("En cada instante se reparten sobre ella las fuerzas del simulador, se obtienen las aceleraciones que producen y, "
                      "con las fuerzas de inercia, las cargas internas en cada corte: la compresión, el cortante y el momento flector."):
            self.play(GrowArrow(empuje), FadeIn(t_emp), GrowArrow(arrastre), FadeIn(t_arr), run_time=1.0)
            self.play(LaggedStart(*[GrowArrow(n) for n in normales], lag_ratio=0.3), FadeIn(t_nor), run_time=1.0)
            self.wait(2.0)
            self.play(LaggedStart(*[GrowArrow(i) for i in inercia], lag_ratio=0.05), FadeIn(t_in), run_time=1.5)
            self.wait(1.5)
            self.play(Create(corte), FadeIn(t_corte), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.15) for x in internas], lag_ratio=0.6), run_time=2.5)
        with self.voz("Dónde actúa cada fuerza es una hipótesis. El empuje entra por la cola. El arrastre se pone en la punta de la nariz, "
                      "que es el reparto más desfavorable para la compresión. Y la fuerza normal se reparte entre la nariz, las aletas y el boattail."):
            self.play(Indicate(VGroup(empuje, t_emp), color=ACENTO, scale_factor=1.1), run_time=1.5)
            self.wait(1.5)
            self.play(Indicate(VGroup(arrastre, t_arr), color=ROJO, scale_factor=1.1), run_time=1.5)
            self.wait(3.5)
            self.play(Indicate(VGroup(normales, t_nor), color=AZUL, scale_factor=1.1), run_time=1.5)
        self.limpiar()

        # --- Compresión a lo largo del cohete
        def base(yr, ylabel, alto=3.2):
            g = ejes([0, 4.4, 1], yr, ancho=9.0, alto=alto, xlabel="Posición desde la punta de la nariz (m)", ylabel=ylabel)
            g.move_to(LEFT * 0.9 + DOWN * 1.0)
            silueta = cohete(largo=(g.ax.c2p(4.266, 0) - g.ax.c2p(0, 0))[0], exageracion=2.2, grosor=1.5)
            silueta.shift(g.ax.c2p(0, yr[1]) + UP * 0.75 - silueta.p(0))
            sec = VGroup(*[DashedLine(g.ax.c2p(a, yr[0]), g.ax.c2p(a, yr[1]), color=BORDE, stroke_width=1) for _, a, _b in ca["secciones"][1:]])
            return g, silueta, sec

        g1, sil1, sec1 = base([0, 2500, 500], "Compresión máxima (N)")
        comp = curva(g1.ax, ca["s"], ca["compresion"], color=ACENTO)
        mx = ca["maximos"]["compresion"]
        p_mx = Dot(g1.ax.c2p(mx["s"], mx["valor"]), color=TEXTO, radius=0.07)
        t_mx = parrafo([f"{mx['valor']:.0f} N", f"a los {mx['t']:.1f} s"], tam=17, sep=0.06).next_to(p_mx, RIGHT, buff=0.2)
        with self.voz("Esta es la compresión máxima en cada sección durante el ascenso. Crece hacia la cola, porque cada sección empuja "
                      "a todo lo que tiene delante. El máximo, dos mil cuatrocientos newtons, ocurre junto a la cola a los dos punto cuatro "
                      "segundos: el instante de empuje máximo."):
            self.play(FadeIn(g1), FadeIn(sil1), FadeIn(sec1), run_time=1.0)
            self.play(Create(comp), run_time=4.0, rate_func=linear)
            self.wait(3.0)
            self.play(FadeIn(p_mx), FadeIn(t_mx), run_time=0.6)
        self.limpiar()

        # --- Momento flector: viento simulado y ráfaga de diseño
        g2, sil2, sec2 = base([0, 60, 20], "Momento flector máximo (N·m)")
        mom = curva(g2.ax, ca["s"], ca["momento"], color=ACENTO)
        mom_r = DashedVMobject(curva(g2.ax, ca["s"], ca["momento_rafaga"], color=ROJO), num_dashes=50)
        l1 = T("viento simulado: 5 N·m", tam=17, color=ACENTO).next_to(g2.ax.c2p(0.9, 6), UP, buff=0.05)
        mr = ca["maximos_rafaga"]["momento"]
        l2 = T(f"ráfaga de 9 m/s: {mr['valor']:.0f} N·m", tam=17, color=ROJO).next_to(g2.ax.c2p(mr["s"], mr["valor"]), UP, buff=0.12)
        with self.voz("Con el viento simulado el ángulo de ataque es muy pequeño, y casi no hay flexión: cinco newton metro."):
            self.play(FadeIn(g2), FadeIn(sil2), FadeIn(sec2), run_time=1.0)
            self.play(Create(mom), FadeIn(l1), run_time=2.0)
        rafaga = VGroup(*[Arrow(sil2.p(s, 1.1), sil2.p(s, 0.42), color=ROJO, stroke_width=3, buff=0, tip_length=0.14) for s in (0.6, 1.6, 2.6, 3.6)])
        with self.voz("Por eso se calcula además un caso de diseño: una ráfaga lateral de nueve metros por segundo que llega de golpe, "
                      "sin que el cohete alcance a girar. Con ella el momento sube a cincuenta y siete newton metro, cerca de Mach uno."):
            self.play(LaggedStart(*[GrowArrow(a) for a in rafaga], lag_ratio=0.2), run_time=1.2)
            self.wait(3.5)
            self.play(Create(mom_r), run_time=2.5)
            self.play(FadeIn(l2), run_time=0.5)
        limite = T("Análisis cuasiestático: sin vibraciones ni deformación del fuselaje.", tam=17, color=TENUE).to_edge(DOWN, buff=0.15)
        with self.voz("El análisis es cuasiestático: no incluye vibraciones ni la deformación elástica del fuselaje."):
            self.play(FadeIn(limite), run_time=0.6)
        self.limpiar()

        # --- Margen y pandeo
        margen = M(r"\text{margen}=\frac{\text{resistencia}}{1.5\times\text{carga}}-1", tam=44).move_to(UP * 1.9)
        cumple = T("positivo: cumple", tam=22, color=VERDE).next_to(margen, DOWN, buff=0.35)
        with self.voz("Con esas cargas se comprueba la resistencia. El resultado se da como un margen: la resistencia, entre la carga "
                      "multiplicada por un factor de seguridad de uno punto cinco, menos uno. Si es positivo, cumple."):
            self.play(Write(margen), run_time=2.5)
            self.wait(6.0)
            self.play(FadeIn(cumple), run_time=0.6)
        pandeo = VGroup(M(r"\sigma_{cl}=\frac{E\,t}{R\,\sqrt{3\,(1-\nu^{2})}}", tam=36),
                        M(r"\gamma=1-0.901\left(1-e^{-\phi}\right),\quad \phi=\tfrac{1}{16}\sqrt{R/t}", tam=32))
        pandeo.arrange(RIGHT, buff=1.0)
        nombres = VGroup(T("pandeo clásico de un cilindro de pared delgada", tam=16, color=TENUE).next_to(pandeo[0], DOWN, buff=0.25),
                         T("factor de reducción por imperfecciones (NASA SP-8007)", tam=16, color=TENUE).next_to(pandeo[1], DOWN, buff=0.25))
        bloque = caber(VGroup(pandeo, nombres), 13.0).move_to(DOWN * 1.3)
        with self.voz("Para el fuselaje, el modo de falla es el pandeo de un tubo de pared delgada. La fórmula clásica se reduce con un "
                      "factor empírico de la NASA, porque los tubos reales tienen imperfecciones y pandean mucho antes."):
            self.play(VGroup(margen, cumple).animate.scale(0.75).to_edge(UP, buff=0.9), run_time=0.6)
            self.play(Write(pandeo[0]), FadeIn(nombres[0]), run_time=1.5)
            self.wait(2.5)
            self.play(Write(pandeo[1]), FadeIn(nombres[1]), run_time=1.5)
        tanque = next(f for f in re["fuselaje"] if "Tanque" in f["tramo"])
        barras = VGroup()
        for nombre, valor, color, ancho in (("En vuelo", f"{tanque['compresion'] / 1000:.1f} kN", ACENTO, 0.07),
                                            ("Para pandear", f"{tanque['carga_pandeo_axial'] / 1000:.0f} kN", VERDE, 9.0)):
            barra = Rectangle(width=ancho, height=0.45, stroke_width=0, fill_color=color, fill_opacity=0.9)
            barras.add(VGroup(T(nombre, tam=19, color=TEXTO_2), barra, T(valor, tam=22, negrita=True, color=color)))
        for b in barras:
            b[0].move_to(LEFT * 5.9, aligned_edge=LEFT)
            b[1].move_to(LEFT * 3.9, aligned_edge=LEFT)
            b[2].next_to(b[1], RIGHT, buff=0.2)
        barras[1].shift(DOWN * 0.8)
        barras.move_to(DOWN * 1.0).set_x(0)
        res_t = T(f"Tanque de oxidante: margen de pandeo {tanque['margen_pandeo']:+.0f}", tam=22, color=VERDE).next_to(barras, DOWN, buff=0.5)
        with self.voz("El fuselaje del Xitle II queda lejísimos del pandeo. El tramo más cargado, el tanque, tiene un margen de más ochenta: "
                      "pandearía con unos trescientos noventa kilonewtons, y en vuelo recibe uno punto ocho."):
            self.play(FadeOut(bloque), run_time=0.5)
            self.play(FadeIn(barras[0]), run_time=0.6)
            self.play(FadeIn(barras[1][0]), GrowFromEdge(barras[1][1], LEFT), FadeIn(barras[1][2]), run_time=2.0)
            self.wait(1.0)
            self.play(FadeIn(res_t), run_time=0.6)
        self.limpiar()

        # --- Flameo de las aletas
        fl = re["flameo"]
        ec_f = M(r"V_f=a\,\sqrt{\frac{G}{\dfrac{1.337\,AR^{3}\,p\,(\lambda+1)}{(AR+2)\,(t/c)^{3}}}}", tam=38).to_edge(LEFT, buff=0.8).shift(UP * 0.9)
        ley = parrafo(["a  velocidad del sonido   ·   p  presión del aire", "G  módulo de cortante del material",
                       "AR  alargamiento   ·   λ  conicidad   ·   t/c  espesor entre cuerda"], tam=15, color=TENUE, sep=0.12)
        ley.next_to(ec_f, DOWN, buff=0.4).align_to(ec_f, LEFT)
        ref = T("NACA TN 4197 (Martin, 1958)", tam=15, color=APAGADO).next_to(ley, DOWN, buff=0.3).align_to(ley, LEFT)
        titulo = self.subtitulo("Aletas: flameo")
        with self.voz("Para las aletas, el riesgo es el flameo: una vibración que se alimenta del aire y puede arrancarlas. Se compara "
                      "la velocidad del cohete con la velocidad de flameo, que depende de la rigidez del material, de la forma de la aleta "
                      "y de la presión del aire."):
            self.play(FadeIn(titulo), run_time=0.5)
            self.wait(4.0)
            self.play(Write(ec_f), run_time=2.5)
            self.play(FadeIn(ley), FadeIn(ref), run_time=1.0)

        esc = 3.6 / 400.0
        base_y = -2.9
        cols = VGroup()
        for i, (nombre, valor, color) in enumerate((("flameo", fl["velocidad_flameo"], ROJO), ("cohete", fl["velocidad_cohete"], TEXTO))):
            barra = Rectangle(width=1.1, height=valor * esc, stroke_width=0, fill_color=color, fill_opacity=0.9)
            barra.move_to([3.4 + i * 1.9, base_y + valor * esc / 2, 0])
            cols.add(VGroup(barra, T(f"{valor:.0f} m/s", tam=22, negrita=True, color=color).next_to(barra, UP, buff=0.12),
                            T(nombre, tam=18, color=TENUE).next_to(barra, DOWN, buff=0.12)))
        veredicto = T("NO CUMPLEN", tam=26, color=ROJO, negrita=True).next_to(cols, UP, buff=0.4)
        with self.voz("Las aletas del Xitle II, de tejido de carbono de tres milímetros, flamearían a doscientos sesenta y cinco metros "
                      "por segundo. El cohete llega a trescientos cuarenta y dos. No cumplen."):
            self.play(GrowFromEdge(cols[0][0], DOWN), FadeIn(cols[0][1]), FadeIn(cols[0][2]), run_time=1.2)
            self.wait(4.0)
            self.play(GrowFromEdge(cols[1][0], DOWN), FadeIn(cols[1][1]), FadeIn(cols[1][2]), run_time=1.2)
            self.wait(1.2)
            self.play(FadeIn(veredicto, scale=1.2), run_time=0.6)
        arreglo = tarjeta("Qué haría falta", [f"Aletas de {fl['espesor_minimo'] * 1000:.1f} mm, o", "un laminado con capas a ±45°:",
                                              "flameo a 503 m/s con 3 mm."], ancho=4.6, tam=19, color=VERDE)
        arreglo.to_edge(LEFT, buff=0.8).to_edge(DOWN, buff=0.3)
        with self.voz("Harían falta cuatro punto siete milímetros de espesor, o un laminado con capas a cuarenta y cinco grados, "
                      "que es mucho más rígido a cortante."):
            self.play(FadeOut(ley), FadeOut(ref), run_time=0.4)
            self.play(FadeIn(arreglo, shift=UP * 0.2), run_time=0.8)
        aviso = T("Propiedades de catálogo · fórmula solo orientativa cerca de Mach 1", tam=16, color=AMARILLO)
        aviso.next_to(arreglo, RIGHT, buff=0.3).align_to(arreglo, DOWN)
        with self.voz("Con dos advertencias: las propiedades del material son de catálogo, no del laminado real, y la fórmula es solo "
                      "orientativa cerca de Mach uno."):
            caber(aviso, 6.5)
            aviso.to_edge(DOWN, buff=0.05).set_x(3.6)
            self.play(FadeIn(aviso), run_time=0.6)
        self.limpiar()
