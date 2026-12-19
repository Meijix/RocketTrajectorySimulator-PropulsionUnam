from comun import *


class C04(Escena):
    numero, nombre = "04", "El motor y la masa"

    def escena(self):
        e, lib, mm = DATOS["empuje"], DATOS["libre"], DATOS["masa_motor"]

        # --- Curva de empuje
        g = ejes([0, 22, 5], [0, 2500, 500], ancho=7.4, alto=4.0, xlabel="Tiempo (s)", ylabel="Empuje (N)")
        g.move_to(LEFT * 2.4 + DOWN * 0.5)
        ax = g.ax
        cur = curva(ax, e["t"], e["T"], color=ROJO)
        area = Polygon(*[ax.c2p(t, v) for t, v in zip(e["t"], e["T"])], ax.c2p(e["t"][-1], 0), ax.c2p(0, 0),
                       stroke_width=0, fill_color=ROJO, fill_opacity=0.22)
        with self.voz("El empuje no se calcula: se mide. Es la curva de una prueba estática del motor, del veintiocho de mayo "
                      "de dos mil veinticuatro. Dura veintiún segundos y medio, y su máximo es de dos mil cuatrocientos newtons."):
            self.play(FadeIn(g), run_time=0.8)
            self.play(Create(cur), run_time=6.0, rate_func=linear)
            pico = Dot(ax.c2p(2.4, 2390), color=TEXTO, radius=0.06)
            pico_t = T("2390 N", tam=18).next_to(pico, UR, buff=0.08)
            self.play(FadeIn(pico), FadeIn(pico_t), run_time=0.5)

        imp = VGroup(M(r"I=\int_0^{t_f} T\,dt", tam=40), T("21 139 N·s", tam=30, color=ROJO, negrita=True)).arrange(DOWN, buff=0.3)
        imp.to_edge(RIGHT, buff=0.9).shift(UP * 0.9)
        l90 = DashedLine(ax.c2p(10.4, 0), ax.c2p(10.4, 2300), color=TENUE, stroke_width=1.5)
        l90_t = parrafo(["90 % del impulso", "a los 10.4 s"], tam=16, color=TENUE, sep=0.06).next_to(ax.c2p(10.4, 2000), RIGHT, buff=0.15)
        with self.voz("El área bajo la curva es el impulso total: veintiún mil ciento cuarenta newton segundo. "
                      "A los diez segundos y medio el motor ya entregó el noventa por ciento."):
            self.play(FadeIn(area), Write(imp[0]), run_time=1.2)
            self.play(FadeIn(imp[1]), run_time=0.6)
            self.wait(2.5)
            self.play(Create(l90), FadeIn(l90_t), run_time=0.8)
        self.limpiar()

        # --- El problema de las dos tablas
        eje = NumberLine([0, 22, 5], length=9.0, color=APAGADO, stroke_width=1.5, include_tip=False).move_to(DOWN * 0.2 + RIGHT * 0.8)
        nums = VGroup(*[T(f"{v} s", tam=16, color=TENUE).next_to(eje.n2p(v), DOWN, buff=0.15) for v in (0, 5, 10, 15, 20)])
        b1 = Rectangle(width=eje.n2p(21.62)[0] - eje.n2p(0)[0], height=0.5, stroke_width=0, fill_color=ROJO, fill_opacity=0.8)
        b1.move_to(eje.n2p(0) + UP * 1.6, aligned_edge=LEFT)
        b2 = Rectangle(width=eje.n2p(10.0)[0] - eje.n2p(0)[0], height=0.5, stroke_width=0, fill_color=AZUL, fill_opacity=0.8)
        b2.move_to(eje.n2p(0) + UP * 0.75, aligned_edge=LEFT)
        t1 = parrafo(["Curva de empuje", "prueba estática"], tam=18, sep=0.06).next_to(b1, LEFT, buff=0.3)
        t2 = parrafo(["Tabla de masa", "simulación del motor"], tam=18, sep=0.06).next_to(b2, LEFT, buff=0.3)
        d1 = T("21.6 s", tam=20, negrita=True).next_to(b1, RIGHT, buff=0.2)
        d2 = T("10 s", tam=20, negrita=True).next_to(b2, RIGHT, buff=0.2)
        with self.voz("La masa también cambia: durante el quemado se consumen quince kilos de propelente. Y aquí hay un problema. "
                      "La tabla de masa del motor viene de una simulación que dura diez segundos. La curva de empuje, "
                      "de una prueba que dura veintiuno y medio."):
            self.play(FadeIn(eje), FadeIn(nums), run_time=0.6)
            self.wait(5.5)
            self.play(GrowFromEdge(b2, LEFT), FadeIn(t2), FadeIn(d2), run_time=1.2)
            self.wait(2.0)
            self.play(GrowFromEdge(b1, LEFT), FadeIn(t1), FadeIn(d1), run_time=1.2)
        hueco = Rectangle(width=b1.width - b2.width, height=0.5, stroke_color=AMARILLO, stroke_width=2).move_to(b2.get_right() + RIGHT * (b1.width - b2.width) / 2)
        hueco_t = T("11.6 s con el motor encendido y la masa quieta", tam=18, color=AMARILLO).next_to(eje, DOWN, buff=0.8)
        with self.voz("Con la tabla tal cual, la masa dejaría de bajar a los diez segundos, con el motor todavía encendido."):
            self.play(Create(hueco), FadeIn(hueco_t), run_time=1.0)
        self.limpiar()

        # --- Solución: según el impulso
        ec = M(r"m(t)=m_0-\Delta m\,\frac{I(t)}{I_{\text{total}}}", r"\qquad I(t)=\int_0^{t}T\,d\tau", tam=40).to_edge(UP, buff=1.0)
        gm = ejes([0, 25, 5], [30, 48, 6], ancho=7.5, alto=3.3, xlabel="Tiempo (s)", ylabel="Masa (kg)").move_to(DOWN * 1.0 + LEFT * 1.6)
        seca = lib["masa"][0] - (mm["oxi"][0] + mm["grano"][0])
        tt = np.linspace(0, 25, 251)
        m_tabla = seca + np.interp(tt, mm["t"], mm["oxi"]) + np.interp(tt, mm["t"], mm["grano"])
        c_tabla = DashedVMobject(curva(gm.ax, tt, m_tabla, color=TENUE, grosor=2.5), num_dashes=60)
        n = int(25 / 0.05)
        c_imp = curva(gm.ax, lib["t"][:n], lib["masa"][:n], color=ACENTO)
        ley = VGroup(VGroup(Line(ORIGIN, RIGHT * 0.5, color=ACENTO, stroke_width=3), T("según el impulso", tam=18)).arrange(RIGHT, buff=0.15),
                     VGroup(DashedLine(ORIGIN, RIGHT * 0.5, color=TENUE, stroke_width=2.5), T("tabla tal cual", tam=18, color=TENUE)).arrange(RIGHT, buff=0.15))
        ley.arrange(DOWN, aligned_edge=LEFT, buff=0.2).to_edge(RIGHT, buff=0.7).shift(DOWN * 0.3)
        extremos = parrafo(["46.6 kg al despegue", "31.5 kg sin propelente"], tam=18, color=TENUE).next_to(ley, DOWN, buff=0.5).align_to(ley, LEFT)
        with self.voz("La solución es consumir el propelente en proporción al impulso entregado. Se conservan las masas inicial y final "
                      "de la tabla, y el ritmo lo marca el empuje."):
            self.play(Write(ec[0]), run_time=1.6)
            self.play(FadeIn(ec[1]), FadeIn(gm), run_time=0.8)
            self.play(Create(c_tabla), FadeIn(ley[1]), run_time=1.5)
            self.play(Create(c_imp), FadeIn(ley[0]), run_time=2.5)
            self.play(FadeIn(extremos), run_time=0.5)
        with self.voz("Equivale a suponer que el motor tiene un impulso específico constante."):
            self.play(Indicate(ec[0], color=ACENTO, scale_factor=1.05), run_time=1.5)
        self.limpiar()

        # --- La forma del propelente
        tanque = Rectangle(width=5.2, height=1.3, stroke_color=TEXTO, stroke_width=2).move_to(LEFT * 3.4 + UP * 1.0)
        frac = ValueTracker(1.0)

        def columna():
            w = 5.0 * max(frac.get_value(), 0.02)
            return Rectangle(width=w, height=1.1, stroke_width=0, fill_color=AZUL, fill_opacity=0.6).move_to(
                tanque.get_right() + LEFT * (0.1 + w / 2))
        col = always_redraw(columna)
        centro = always_redraw(lambda: Dot(col.get_center(), color=TEXTO, radius=0.07))
        t_tanque = T("Oxidante: la columna se acorta", tam=20).next_to(tanque, UP, buff=0.3)
        punta = T("← nariz", tam=16, color=APAGADO).next_to(tanque, LEFT, buff=0.2)
        cola = T("cola →", tam=16, color=APAGADO).next_to(tanque, RIGHT, buff=0.2)

        fuera = Circle(1.15, color=TEXTO, stroke_width=2).move_to(RIGHT * 3.9 + UP * 0.9)
        r_int = ValueTracker(0.25)
        anillo = always_redraw(lambda: Annulus(inner_radius=r_int.get_value(), outer_radius=1.13, color=ROJO, fill_opacity=0.55,
                                               stroke_width=0).move_to(fuera))
        t_grano = T("Grano: el canal se ensancha", tam=20).next_to(fuera, UP, buff=0.3)
        ec_g = M(r"r_{\text{int}}^2=r_{\text{ext}}^2-\left(r_{\text{ext}}^2-r_0^2\right)\frac{m}{m_0}", tam=32).next_to(fuera, DOWN, buff=0.4)
        with self.voz("También cambia la forma. El oxidante líquido se asienta contra el fondo del tanque: la columna se acorta, "
                      "y su centro se corre hacia la cola."):
            self.play(FadeIn(tanque), FadeIn(col), FadeIn(centro), FadeIn(t_tanque), FadeIn(punta), FadeIn(cola), run_time=0.8)
            self.play(frac.animate.set_value(0.12), run_time=6.0, rate_func=smooth)
        with self.voz("El grano de combustible se quema desde su canal central: el diámetro exterior no cambia, y el canal se ensancha."):
            self.play(FadeIn(fuera), FadeIn(anillo), FadeIn(t_grano), run_time=0.8)
            self.play(r_int.animate.set_value(0.85), FadeIn(ec_g), run_time=5.0, rate_func=smooth)

        gc = ejes([0, 25, 5], [2.2, 2.5, 0.1], ancho=5.0, alto=1.7, xlabel="Tiempo (s)", ylabel="CG (m)", decimales=(0, 1))
        gc.move_to(LEFT * 3.2 + DOWN * 2.1)
        c_cg = curva(gc.ax, lib["t"][:n], lib["CG"][:n], color=AZUL)
        with self.voz("Con todo eso, el centro de gravedad y el momento de inercia del cohete se recalculan en cada instante."):
            self.play(FadeIn(gc), run_time=0.6)
            self.play(Create(c_cg), run_time=3.0)
        porque = tarjeta("Por qué dentro de las derivadas", ["Un integrador evalúa las ecuaciones", "en instantes intermedios del paso.",
                                                             "En todos tiene que ver la masa correcta."], ancho=6.0, tam=19)
        porque.move_to(RIGHT * 3.3 + DOWN * 2.3)
        with self.voz("Y se recalculan dentro de la función de derivadas. ¿Por qué ahí? Porque un integrador evalúa las ecuaciones "
                      "en instantes intermedios de cada paso, y en todos tiene que ver la masa correcta."):
            self.play(FadeOut(ec_g), run_time=0.4)
            self.play(FadeIn(porque, shift=UP * 0.2), run_time=0.8)
        self.limpiar()
