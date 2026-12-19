from comun import *


class C12(Escena):
    numero, nombre = "12", "¿Se puede confiar?"

    def escena(self):
        med, sim, opr, cd = DATOS["medido"], DATOS["simulado_halas"], DATOS["openrocket"], DATOS["cd"]
        val = DATOS["validacion"]
        ap = "Apogeo sobre la plataforma (m)"

        # --- Cuatro comprobaciones
        comp = [("169", "pruebas automáticas", ACENTO), ("3", "problemas con solución exacta", AZUL),
                ("1", "referencia de alta precisión", VERDE), ("1", "vuelo real", ROJO)]
        cajas = VGroup()
        for n, texto, color in comp:
            caja = panel(3.0, 2.2, borde=color)
            num = Tit(n, tam=54, color=color)
            t = VGroup(*[T(l, tam=18) for l in texto.replace(" con ", "\ncon ").replace(" de alta", "\nde alta").split("\n")]).arrange(DOWN, buff=0.06)
            VGroup(num, t).arrange(DOWN, buff=0.25).move_to(caja)
            cajas.add(VGroup(caja, num, t))
        cajas.arrange(RIGHT, buff=0.3).move_to(UP * 0.4)
        with self.voz("¿Qué tanto se puede confiar en el resultado? Hay cuatro comprobaciones."):
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in cajas], lag_ratio=0.3), run_time=2.5)
        temas = T("atmósfera contra la estándar · integradores contra soluciones exactas · vigas que se resuelven a mano · vuelos completos",
                  tam=17, color=TENUE)
        caber(temas, 13.0).move_to(DOWN * 1.9)
        with self.voz("La primera: ciento sesenta y nueve pruebas automáticas. Comparan la atmósfera con la estándar, los integradores con "
                      "soluciones exactas, las cargas con vigas que se resuelven a mano, y vuelos completos entre sí."):
            self.play(*[cajas[i].animate.set_opacity(0.3) for i in (1, 2, 3)], FadeIn(temas), run_time=0.6)
        with self.voz("La segunda y la tercera son para los integradores: tres problemas con solución conocida, y el vuelo completo contra "
                      "una referencia de muy alta precisión. Su resultado ya lo vimos."):
            self.play(cajas[0].animate.set_opacity(0.3), cajas[1].animate.set_opacity(1), cajas[2].animate.set_opacity(1), FadeOut(temas), run_time=0.6)
        self.limpiar()

        # --- El vuelo real
        g = ejes([0, 90, 15], [0, 8000, 2000], ancho=7.6, alto=4.4, xlabel="Tiempo desde el despegue (s)", ylabel="Altura sobre la plataforma (m)")
        g.to_edge(LEFT, buff=1.1).shift(DOWN * 0.45)
        ax = g.ax
        puntos = VGroup(*[Dot(ax.c2p(t, z), color=AZUL, radius=0.045) for t, z in zip(med["t"], med["z"])])
        n_sim = int(np.searchsorted(sim["t"], med["t"][-1] + 1.5))
        c_sim = curva(ax, sim["t"][:n_sim], sim["z"][:n_sim], color=ACENTO)
        n_or = int(np.searchsorted(opr["t"], 78.0))
        c_or = curva(ax, opr["t"][:n_or], opr["z"][:n_or], color=MORADO)

        def cifra(valor, texto, color, extra=None):
            lineas = [T(valor, tam=30, color=color, negrita=True), T(texto, tam=17, color=TENUE)]
            if extra:
                lineas.append(T(extra, tam=19, color=color))
            return VGroup(*lineas).arrange(DOWN, aligned_edge=LEFT, buff=0.08)

        c_med = cifra(f"{val['Medido (GPS)'][ap]:.0f} m", "apogeo medido (GPS)", AZUL)
        c_si = cifra(f"{val['Simulador'][ap]:.0f} m", "simulador", ACENTO, "+7.7 %")
        c_op = cifra(f"{val['OpenRocket'][ap]:.0f} m", "OpenRocket 24.12", MORADO, "−6.7 %")
        cifras = VGroup(c_med, c_si, c_op).arrange(DOWN, aligned_edge=LEFT, buff=0.45).to_edge(RIGHT, buff=0.7).shift(DOWN * 0.2)
        titulo = self.subtitulo("El vuelo del 22 de junio de 2024")
        with self.voz("La cuarta es la que importa: el vuelo real del veintidós de junio de dos mil veinticuatro. Los puntos son la altura "
                      "que midió el rastreador GPS, una muestra por segundo, hasta que se perdió la señal todavía en el aire."):
            self.play(FadeIn(titulo), FadeIn(g), run_time=0.8)
            self.wait(4.0)
            self.play(LaggedStart(*[GrowFromCenter(p) for p in puntos], lag_ratio=0.03), run_time=4.0)
            self.play(FadeIn(c_med), run_time=0.6)
        with self.voz("El simulador, con la atmósfera y el viento medidos ese día, da un apogeo de siete mil setenta y ocho metros. "
                      "El medido fue de seis mil quinientos setenta. Siete punto siete por ciento por arriba."):
            self.play(Create(c_sim), run_time=3.0, rate_func=linear)
            self.play(FadeIn(c_si), run_time=0.6)
        with self.voz("OpenRocket, con las mismas condiciones, da seis mil ciento treinta y dos: seis punto siete por ciento por abajo. "
                      "El vuelo real quedó entre los dos."):
            self.play(Create(c_or), run_time=3.0, rate_func=linear)
            self.play(FadeIn(c_op), run_time=0.6)
        nota = T("Distancia horizontal en el apogeo: 2504 m medidos, 2539 m simulados (+1.4 %)", tam=17, color=TEXTO_2).to_edge(DOWN, buff=0.12)
        with self.voz("Lo que sí coincide es la trayectoria sobre el terreno: la distancia horizontal en el apogeo difiere en uno punto "
                      "cuatro por ciento. El punto de caída también coincide, pero la elevación del riel se ajustó justamente para eso, "
                      "así que no cuenta como predicción."):
            self.play(FadeIn(nota), run_time=0.6)
        self.limpiar()

        # --- Las dos curvas de arrastre
        gm = ejes([0, 1.2, 0.2], [0.2, 0.9, 0.1], ancho=7.2, alto=4.2, xlabel="Número de Mach", ylabel="Coeficiente de arrastre", decimales=(1, 1))
        gm.to_edge(LEFT, buff=1.2).shift(DOWN * 0.45)
        mach = np.array(cd["mach"])
        ok = mach <= 1.2
        c1 = curva(gm.ax, mach[ok], np.array(cd["simulador"])[ok], color=ACENTO)
        c2 = curva(gm.ax, mach[ok], np.clip(np.array(cd["openrocket"])[ok], 0.2, 0.9), color=MORADO)
        zona = Rectangle(width=(gm.ax.c2p(0.9, 0) - gm.ax.c2p(0.3, 0))[0], height=4.2, stroke_width=0, fill_color=TEXTO, fill_opacity=0.07)
        zona.move_to((gm.ax.c2p(0.3, 0.2) + gm.ax.c2p(0.9, 0.9)) / 2)
        l1 = T("tabla del simulador", tam=17, color=ACENTO).next_to(gm.ax.c2p(0.45, 0.33), DOWN, buff=0.1)
        l2 = T("OpenRocket", tam=17, color=MORADO).next_to(gm.ax.c2p(0.45, 0.55), UP, buff=0.1)
        dif = VGroup(T("30 a 61 %", tam=40, color=MORADO, negrita=True), parrafo(["mayor, entre", "Mach 0.3 y 0.9"], tam=19, sep=0.08)).arrange(DOWN, buff=0.2)
        dif.to_edge(RIGHT, buff=0.9).shift(UP * 0.9)
        cruce = parrafo(["Simulador con el arrastre", "de OpenRocket: 6175 m", "(OpenRocket: 6132 m)"], tam=17, color=TENUE, sep=0.08)
        cruce.next_to(dif, DOWN, buff=0.6)
        titulo = self.subtitulo("¿Por qué difieren los dos programas?")
        with self.voz("¿Por qué difieren los dos programas? Casi solo por el arrastre. Entre Mach cero punto tres y cero punto nueve, "
                      "el coeficiente que calcula OpenRocket es de treinta a sesenta por ciento mayor que el de la tabla del simulador."):
            self.play(FadeIn(titulo), FadeIn(gm), run_time=0.8)
            self.play(Create(c1), FadeIn(l1), run_time=1.5)
            self.play(Create(c2), FadeIn(l2), run_time=1.5)
            self.wait(2.0)
            self.play(FadeIn(zona), FadeIn(dif), run_time=0.8)
        with self.voz("Si al simulador se le da el arrastre de OpenRocket, su apogeo queda a menos de uno por ciento del de OpenRocket."):
            self.play(FadeIn(cruce), run_time=0.6)
        self.limpiar()

        # --- Balance de energía
        ec = M(r"m\,\Delta e=-\int \tfrac{1}{2}\,\rho\,C_d\,A\,|\mathbf{v}_{rel}|\,(\mathbf{v}_{rel}\cdot\mathbf{v})\,dt", r"\qquad e=\tfrac{1}{2}v^{2}+g\,h", tam=34)
        caber(ec, 12.5).move_to(UP * 1.9)
        idea = T("Con el motor apagado: energía mecánica perdida = trabajo del arrastre", tam=20, color=TENUE).next_to(ec, DOWN, buff=0.4)
        titulo = self.subtitulo("¿Cuál curva tiene razón? El vuelo lo dice")
        with self.voz("¿Cuál de las dos curvas tiene razón? El vuelo lo dice, al menos en parte. Con el motor apagado solo actúan el peso "
                      "y el arrastre. Entonces la energía mecánica que pierde el cohete entre dos muestras del GPS es el trabajo del arrastre."):
            self.play(FadeIn(titulo), run_time=0.5)
            self.wait(5.5)
            self.play(FadeIn(idea), run_time=0.6)
            self.play(Write(ec), run_time=2.5)
        fila = DATOS["arrastre_vuelo"][0]
        datos = [("El vuelo", fila["cd_vuelo"], AZUL), ("Tabla del simulador", fila["cd_medio_simulador"], ACENTO), ("OpenRocket", fila["cd_medio_openrocket"], MORADO)]
        barras = VGroup()
        for i, (nombre, valor, color) in enumerate(datos):
            b = Rectangle(width=valor * 11.0, height=0.5, stroke_width=0, fill_color=color, fill_opacity=0.9)
            b.move_to([-2.4, -0.7 - i * 0.85, 0], aligned_edge=LEFT)
            barras.add(VGroup(T(nombre, tam=19, color=TEXTO_2).next_to(b, LEFT, buff=0.25), b,
                              T(f"{valor:.3f}", tam=24, color=color, negrita=True, fuente=F_MONO).next_to(b, RIGHT, buff=0.2)))
        pie = T("Coeficiente de arrastre medio en el descenso (Mach 0.23 a 0.80), con la masa sin propelente de 31.5 kg", tam=16, color=TENUE)
        caber(pie, 13.0).to_edge(DOWN, buff=0.3)
        with self.voz("En el descenso, el coeficiente que explica esa pérdida es cero punto tres cinco cuatro. La tabla del simulador da "
                      "cero punto tres cinco tres. OpenRocket, cero punto cinco dos."):
            self.play(FadeIn(pie), FadeIn(barras[0][0]), GrowFromEdge(barras[0][1], LEFT), FadeIn(barras[0][2]), run_time=1.2)
            self.wait(3.0)
            self.play(FadeIn(barras[1][0]), GrowFromEdge(barras[1][1], LEFT), FadeIn(barras[1][2]), run_time=1.2)
            self.wait(2.0)
            self.play(FadeIn(barras[2][0]), GrowFromEdge(barras[2][1], LEFT), FadeIn(barras[2][2]), run_time=1.2)
        self.limpiar()

        # --- La pregunta abierta
        titulo = self.subtitulo("Entonces, ¿de dónde sale el exceso de apogeo?")
        a = tarjeta("Hipótesis 1", ["El motor empujó menos en vuelo", "que en la prueba estática.", "Con 5 % menos de empuje: 6601 m,", "a 0.5 % del medido."],
                    ancho=5.6, tam=19, color=ACENTO)
        b = tarjeta("Hipótesis 2", ["El arrastre cerca de Mach 1", "es mayor que el de la tabla.", "Ahí el vuelo no lo puede probar:", "el motor estaba encendido."],
                    ancho=5.6, tam=19, color=MORADO)
        par = VGroup(a, b).arrange(RIGHT, buff=0.5, aligned_edge=UP).move_to(DOWN * 0.5)
        abierta = T("Es una pregunta abierta.", tam=24, color=AMARILLO, negrita=True).to_edge(DOWN, buff=0.5)
        with self.voz("Entonces, ¿de dónde sale el exceso de apogeo? Por encima de Mach cero punto ocho el motor estaba encendido, "
                      "y el empuje en vuelo no se midió: ahí no se pueden separar el empuje y el arrastre."):
            self.play(FadeIn(titulo), run_time=0.6)
        with self.voz("O el motor empujó menos que en la prueba estática: con cinco por ciento menos de empuje, el apogeo coincide. "
                      "O el arrastre cerca de Mach uno es mayor que el de la tabla. Es una pregunta abierta."):
            self.play(FadeIn(a, shift=UP * 0.2), run_time=0.8)
            self.wait(5.0)
            self.play(FadeIn(b, shift=UP * 0.2), run_time=0.8)
            self.wait(3.0)
            self.play(FadeIn(abierta), run_time=0.6)
        self.limpiar()
