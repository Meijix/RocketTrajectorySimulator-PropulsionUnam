from comun import *

FILAS = DATOS["estabilidad"]["filas"]        # [nombre, masa, cg, cp]
INTERNOS = [("Aviónica", 0.20, 0.41, AZUL), ("Carga útil", 0.50, 0.80, AZUL), ("Drogue", 1.00, 1.17, AZUL),
            ("Principal", 1.40, 1.70, AZUL), ("Oxidante", 2.20, 3.38, ROJO), ("Grano", 3.60, 4.08, ROJO)]


class C03(Escena):
    numero, nombre = "03", "El cohete, pieza por pieza"

    def escena(self):
        Y = 1.75
        c = cohete(largo=11.0, exageracion=2.8, tramos=True)
        c.move_to([0, Y, 0])
        r = c.radio

        # --- Piezas
        rotulos = VGroup()
        nombres = [("Nariz", 0.40), ("Coples", 0.90), ("Tubo de recuperación", 1.45), ("Transferidor", 2.03),
                   ("Tanque de oxidante", 2.78), ("Válvulas", 3.49), ("Cámara de combustión", 3.86), ("Boattail", 4.21)]
        for i, (nombre, s) in enumerate(nombres):
            arriba = i % 2 == 0
            p = c.p(s, r if arriba else -r)
            t = T(nombre, tam=15, color=TENUE)
            t.move_to(p + (UP if arriba else DOWN) * (0.75 if arriba else 0.55))
            rotulos.add(VGroup(Line(p, t.get_bottom() + DOWN * 0.05 if arriba else t.get_top() + UP * 0.05, color=APAGADO, stroke_width=1), t))
        aletas_t = T("Aletas", tam=15, color=TENUE).next_to(c[0], RIGHT, buff=0.15)
        rotulos.add(VGroup(aletas_t))
        dentro = VGroup()
        for nombre, a, b, color in INTERNOS:
            caja = Rectangle(width=(b - a) * c.escala, height=1.25 * r, stroke_color=color, stroke_width=1.5,
                             fill_color=color, fill_opacity=0.28).move_to(c.p((a + b) / 2))
            t = T(nombre, tam=11, color=TEXTO).move_to(caja)
            if t.width > caja.width * 0.95:
                t.scale(caja.width * 0.9 / t.width)
            dentro.add(VGroup(caja, t))

        with self.voz("El cohete se describe como una lista de piezas. Por fuera: la nariz, los tubos del fuselaje, las aletas y el boattail, "
                      "que es el cono de la cola."):
            self.play(Create(c), run_time=1.8)
            self.play(LaggedStart(*[FadeIn(x) for x in rotulos], lag_ratio=0.35), run_time=4.5)
        with self.voz("Por dentro: la aviónica, la carga útil, los dos paracaídas, el oxidante y el grano de combustible."):
            self.play(LaggedStart(*[FadeIn(x) for x in dentro], lag_ratio=0.5), run_time=5.0)

        chips = VGroup(*[caja_texto(t, tam=20, borde=col) for t, col in
                         [("masa", TENUE), ("centro de gravedad", AZUL), ("momento de inercia", TENUE),
                          ("centro de presión", ROJO), ("coeficiente de fuerza normal", ROJO)]])
        caber(chips.arrange(RIGHT, buff=0.25), 13.2).move_to(DOWN * 1.0)
        with self.voz("Cada pieza calcula su masa, su centro de gravedad y su momento de inercia. Y las que desvían el aire, "
                      "su centro de presión y su coeficiente de fuerza normal."):
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.15) for x in chips], lag_ratio=0.9), run_time=7.0)
        self.play(FadeOut(chips), FadeOut(rotulos), run_time=0.5)

        # --- Centro de gravedad
        puntos = VGroup(*[Dot(c.p(cg), radius=0.035 + 0.035 * np.sqrt(m), color=AZUL, fill_opacity=0.75) for _, m, cg, _ in FILAS])
        cg = simbolo_cg(0.17).move_to(c.p(XITLE["cg"]))
        cg_t = T("CG  2.48 m", tam=18, color=AZUL, negrita=True).next_to(cg, DOWN, buff=r + 0.25).shift(LEFT * 0.75)
        ec_cg = M(r"x_{CG}=\frac{\sum_i m_i\,x_i}{\sum_i m_i}", tam=44)
        ec_cg[0][:3].set_color(AZUL)
        ec_cg.move_to(LEFT * 3.6 + DOWN * 1.5)
        with self.voz("El centro de gravedad del cohete es el promedio de los centros de las piezas, pesado por su masa. "
                      "Al despegue queda a dos metros cuarenta y ocho de la punta."):
            self.play(dentro.animate.set_opacity(0.25), run_time=0.4)
            self.play(LaggedStart(*[GrowFromCenter(p) for p in puntos], lag_ratio=0.1), Write(ec_cg), run_time=2.5)
            self.wait(1.5)
            self.play(ReplacementTransform(puntos, cg), FadeIn(cg_t), run_time=1.4)

        # --- Centro de presión
        aero = [f for f in FILAS if f[3] is not None]
        marcas = VGroup(*[Dot(c.p(f[3]), radius=0.1, color=ROJO, fill_opacity=0.8) for f in aero])
        cp = simbolo_cp(0.17).move_to(c.p(XITLE["cp"]))
        cp_t = T("CP  2.90 m", tam=18, color=ROJO, negrita=True).next_to(cp, DOWN, buff=r + 0.25).shift(RIGHT * 0.75)
        ec_cp = M(r"x_{CP}=\frac{\sum_i C_{N,i}\,x_i}{\sum_i C_{N,i}}", tam=44)
        ec_cp[0][:3].set_color(ROJO)
        ec_cp.move_to(RIGHT * 3.4 + DOWN * 1.5)
        with self.voz("El centro de presión es el punto donde actúa la fuerza lateral del aire. Es otro promedio, pesado ahora por el "
                      "coeficiente de fuerza normal de cada pieza. Solo cuentan la nariz, las aletas y el boattail: un tubo recto no aporta."):
            self.play(Write(ec_cp), run_time=1.5)
            self.wait(3.5)
            self.play(LaggedStart(*[GrowFromCenter(m) for m in marcas], lag_ratio=0.5), run_time=2.0)
            self.wait(1.0)
            self.play(ReplacementTransform(marcas, cp), FadeIn(cp_t), run_time=1.2)

        # --- Barrowman
        b_nariz = VGroup(T("Nariz", tam=20, color=TENUE), M(r"C_N = 2", tam=34)).arrange(DOWN, buff=0.25)
        b_aletas = VGroup(T("Aletas", tam=20, color=TENUE),
                          M(r"C_N=\left(1+\frac{R}{s+R}\right)\frac{4\,n\,(s/d)^2}{1+\sqrt{1+\left(\frac{2\,l}{c_r+c_t}\right)^2}}", tam=34)).arrange(DOWN, buff=0.25)
        b_boat = VGroup(T("Boattail", tam=20, color=TENUE), M(r"C_N = 2\left[\left(\frac{d_R}{d}\right)^2-1\right]<0", tam=34)).arrange(DOWN, buff=0.25)
        barrow = caber(VGroup(b_nariz, b_aletas, b_boat).arrange(RIGHT, buff=0.9), 13.0).move_to(DOWN * 1.7)
        leyenda = T("n aletas · s envergadura · R radio del cuerpo · d diámetro · c cuerdas de raíz y de punta · l largo de la línea media",
                    tam=14, color=APAGADO)
        caber(leyenda, 13).next_to(barrow, DOWN, buff=0.3)
        with self.voz("Esos coeficientes salen de las fórmulas de Barrowman. La nariz vale dos. El de las aletas depende de cuántas son, "
                      "de su envergadura y de sus cuerdas. Y el boattail aporta un valor negativo, porque el cuerpo se estrecha; "
                      "eso adelanta un poco el centro de presión."):
            self.play(FadeOut(ec_cg), FadeOut(ec_cp), run_time=0.5)
            self.play(FadeIn(b_nariz), run_time=0.8)
            self.wait(2.2)
            self.play(FadeIn(b_aletas), FadeIn(leyenda), run_time=0.8)
            self.wait(4.0)
            self.play(FadeIn(b_boat), run_time=0.8)
        self.play(FadeOut(barrow), FadeOut(leyenda), run_time=0.5)

        # --- Margen estático
        llave = BraceBetweenPoints(cg.get_center() + DOWN * (r + 0.9), cp.get_center() + DOWN * (r + 0.9), color=VERDE)
        ec_me = M(r"\text{margen}=\frac{x_{CP}-x_{CG}}{d}=\frac{2.90-2.48}{0.152}=2.75\ \text{calibres}", tam=40).move_to(DOWN * 1.9)
        ec_me[0][-12:].set_color(VERDE)
        with self.voz("Lo que importa es la distancia entre los dos, medida en diámetros del cohete: el margen estático. "
                      "El Xitle II tiene dos punto setenta y cinco calibres al despegue."):
            self.play(GrowFromCenter(llave), run_time=0.8)
            self.play(Write(ec_me), run_time=2.0)
        self.limpiar()

        # --- Por qué importa: el aire endereza
        P = LEFT * 2.6 + UP * 0.6
        c2 = cohete(largo=6.5, exageracion=2.8)
        c2.shift(P - c2.p(XITLE["cg"]))
        cg2 = simbolo_cg(0.14).move_to(c2.p(XITLE["cg"]))
        cp2 = simbolo_cp(0.14).move_to(c2.p(XITLE["cp"]))
        grupo = VGroup(c2, cg2, cp2)
        aire = VGroup(*[Arrow([-6.9, y, 0], [-5.4, y, 0], color=APAGADO, stroke_width=2, buff=0, tip_length=0.15)
                        for y in (2.3, 1.45, 0.6, -0.25, -1.1)])
        aire_t = T("aire", tam=18, color=APAGADO).next_to(aire, UP, buff=0.15)
        ang = ValueTracker(0.0)
        grupo.previo = 0.0

        def girar(m):
            a = ang.get_value()
            m.rotate(a - m.previo, about_point=P)
            m.previo = a
        grupo.add_updater(girar)

        def fuerza():
            q = cp2.get_center()
            dy = q[1] - P[1]
            if abs(dy) < 0.02:
                return VGroup()
            return Arrow(q, q + DOWN * dy * 2.6, color=ROJO, stroke_width=5, buff=0, tip_length=0.2,
                         max_tip_length_to_length_ratio=0.5)
        f = always_redraw(fuerza)
        nota = tarjeta("Estable", ["El CP está detrás del CG:", "la fuerza del aire regresa", "al cohete a su rumbo."], ancho=4.4, tam=20, color=VERDE)
        nota.to_edge(RIGHT, buff=0.5).shift(UP * 1.3)
        with self.voz("¿Por qué importa? Si el centro de presión queda detrás del centro de gravedad, cuando el cohete se desvía "
                      "el aire lo empuja de regreso, como a una flecha. Si quedara adelante, el aire lo voltearía."):
            self.play(FadeIn(grupo), FadeIn(aire), FadeIn(aire_t), run_time=0.8)
            self.add(f)
            self.play(ang.animate.set_value(0.30), run_time=1.3)
            self.play(FadeIn(nota), run_time=0.5)
            for valor, t in ((-0.20, 1.3), (0.12, 1.1), (-0.06, 0.9), (0.0, 0.8)):
                self.play(ang.animate.set_value(valor), run_time=t, rate_func=smooth)
        grupo.clear_updaters()

        g = ejes([0, 25, 5], [2, 5, 1], ancho=4.2, alto=2.0, xlabel="Tiempo (s)", ylabel="Margen (cal)")
        g.to_edge(RIGHT, buff=0.6).shift(DOWN * 1.9)
        d = DATOS["libre"]
        n = int(25 / 0.05)
        cur = curva(g.ax, d["t"][21:n], d["margen"][21:n], color=VERDE)
        with self.voz("Durante el quemado el propelente se consume, el centro de gravedad se corre hacia la nariz, "
                      "y el margen crece hasta cuatro punto dos calibres."):
            self.play(FadeIn(g), run_time=0.6)
            self.play(Create(cur), cg2.animate.move_to(c2.p(XITLE["cg_seco"])), run_time=4.5)

        limite = tarjeta("Límite del modelo", ["Barrowman vale en régimen subsónico", "y con ángulos de ataque pequeños.",
                                               "Aquí se usa sin corrección hasta Mach 1."], ancho=5.6, tam=19, color=AMARILLO)
        limite.to_corner(DL, buff=0.5)
        with self.voz("Una advertencia: las fórmulas de Barrowman valen a velocidades subsónicas y con ángulos de ataque pequeños. "
                      "El simulador las usa sin corrección hasta Mach uno. Es una de sus limitaciones."):
            self.play(FadeIn(limite, shift=UP * 0.2), run_time=0.8)
        self.limpiar()
