from comun import *


def cohete_en(P, theta, largo=5.2, exageracion=2.6, **kw):
    """Cohete con su centro de gravedad en P y el eje a un ángulo theta de la horizontal (la punta adelante)."""
    c = cohete(largo=largo, exageracion=exageracion, **kw)
    c.shift(-c.p(XITLE["cg"]))
    c.rotate(theta + PI, about_point=ORIGIN)
    c.shift(P)
    return c


def vec(a, d, largo, color, grosor=5):
    return Arrow(a, a + np.asarray(d) * largo, color=color, stroke_width=grosor, buff=0, tip_length=0.22,
                 max_tip_length_to_length_ratio=0.4, max_stroke_width_to_length_ratio=30)


class C06(Escena):
    numero, nombre = "06", "Las ecuaciones de movimiento"

    def escena(self):
        lib = DATOS["libre"]

        # --- El estado
        est = M(r"\mathbf{y}=\big(", r"x,\ y,\ z", r",\ ", r"v_x,\ v_y,\ v_z", r",\ ", r"\theta", r",\ ", r"\omega", r"\big)", tam=56)
        est.move_to(UP * 1.6)
        partes = [(1, ACENTO, "posición"), (3, AZUL, "velocidad"), (5, VERDE, "cabeceo"), (7, ROJO, "velocidad\nangular")]
        notas = VGroup()
        for i, color, nombre in partes:
            est[i].set_color(color)
            llave = Brace(est[i], DOWN, color=color, buff=0.15)
            t = VGroup(*[T(l, tam=20, color=color) for l in nombre.split("\n")]).arrange(DOWN, buff=0.06).next_to(llave, DOWN, buff=0.12)
            if i == 5:
                t.shift(LEFT * 0.35)
            if i == 7:
                t.shift(RIGHT * 0.75)
            notas.add(VGroup(llave, t))
        with self.voz("El estado del cohete son ocho números: tres de posición, tres de velocidad, el ángulo de cabeceo y la velocidad angular."):
            self.play(Write(est), run_time=2.0)
            self.play(LaggedStart(*[FadeIn(n, shift=UP * 0.1) for n in notas], lag_ratio=0.8), run_time=4.5)

        # Plano de vuelo, con la trayectoria real a escala
        O = LEFT * 5.2 + DOWN * 3.4
        k = 3.6 / 7100.0
        tray = VMobject(stroke_color=TENUE, stroke_width=2).set_points_as_corners(
            [O + np.array([x * k, z * k, 0]) for x, z in zip(lib["x"][::8], lib["z"][::8])])
        ex = Arrow(O, O + RIGHT * 3.6, color=ACENTO, stroke_width=3, buff=0, tip_length=0.18)
        ez = Arrow(O, O + UP * 4.1, color=ACENTO, stroke_width=3, buff=0, tip_length=0.18)
        tx = T("x: hacia donde se inclina el riel", tam=17, color=ACENTO).next_to(ex, DOWN, buff=0.1).align_to(ex, LEFT)
        tz = T("z: altura", tam=17, color=ACENTO).next_to(ez, UP, buff=0.08)
        i20 = int(14 / 0.05)
        Pc = O + np.array([lib["x"][i20] * k, lib["z"][i20] * k, 0])
        th = np.deg2rad(lib["theta"][i20])
        mini = cohete_en(Pc, th, largo=0.9, exageracion=3.2, relleno=ACENTO, grosor=1)
        horiz = DashedLine(Pc, Pc + RIGHT * 1.0, color=VERDE, stroke_width=1.5)
        arco = Arc(radius=0.6, start_angle=0, angle=th, arc_center=Pc, color=VERDE, stroke_width=2)
        t_th = M(r"\theta", tam=30, color=VERDE).move_to(Pc + 0.85 * np.array([np.cos(th / 2), np.sin(th / 2), 0]))
        plano = VGroup(tray, ex, ez, tx, tz, mini, horiz, arco, t_th)
        gdl = vinetas(["avance", "altura", "cabeceo"], tam=22, marca=VERDE).move_to(RIGHT * 2.0 + DOWN * 1.2)
        gdl_t = Tit("3 grados de libertad", tam=24, color=VERDE).next_to(gdl, UP, buff=0.35).align_to(gdl, LEFT)
        lateral = parrafo(["+ deriva lateral (y):", "solo cambia con viento cruzado"], tam=19, color=TENUE).next_to(gdl, DOWN, buff=0.45).align_to(gdl, LEFT)
        with self.voz("Son tres grados de libertad en el plano de vuelo, que es el plano vertical que contiene al riel: "
                      "avance, altura y cabeceo. La coordenada lateral solo cambia cuando el viento cruzado arrastra al cohete de lado."):
            self.play(VGroup(est, notas).animate.scale(0.62).to_edge(UP, buff=0.75).shift(RIGHT * 1.9), run_time=0.8)
            self.play(Create(ex), Create(ez), FadeIn(tx), FadeIn(tz), run_time=1.0)
            self.play(Create(tray), run_time=1.5)
            self.play(FadeIn(mini), Create(horiz), Create(arco), FadeIn(t_th), FadeIn(gdl_t), FadeIn(gdl), run_time=1.5)
            self.wait(3.5)
            self.play(FadeIn(lateral), run_time=0.8)
        self.limpiar()

        # --- Diagrama de fuerzas
        P = LEFT * 3.4 + DOWN * 0.9
        theta, alpha = np.deg2rad(55), np.deg2rad(22)
        gamma = theta - alpha
        eje = np.array([np.cos(theta), np.sin(theta), 0])
        vhat = np.array([np.cos(gamma), np.sin(gamma), 0])
        nhat = np.array([-np.sin(gamma), np.cos(gamma), 0])
        c = cohete_en(P, theta, largo=5.4)
        kk = c.escala
        Pcp = P - eje * (XITLE["cp"] - XITLE["cg"]) * kk
        cg, cp = simbolo_cg(0.12).move_to(P), simbolo_cp(0.12).move_to(Pcp)
        linea_eje = DashedLine(P - eje * 2.6, P + eje * 3.2, color=APAGADO, stroke_width=1)

        Pnariz = P + eje * XITLE["cg"] * kk
        fT = vec(Pnariz, eje, 1.5, ACENTO)
        tT = M(r"\mathbf{T}", tam=38, color=ACENTO).next_to(fT.get_end(), RIGHT, buff=0.12)
        fv = DashedVMobject(Line(P, P + vhat * 3.0, color=VERDE, stroke_width=3), num_dashes=16)
        punta_v = Triangle(color=VERDE, fill_opacity=1, stroke_width=0).scale(0.11).rotate(gamma - PI / 2).move_to(P + vhat * 3.0)
        tv = M(r"\mathbf{v}_{rel}", tam=34, color=VERDE).next_to(P + vhat * 3.0, RIGHT, buff=0.15)
        arco_a = Arc(radius=1.7, start_angle=gamma, angle=alpha, arc_center=P, color=AMARILLO, stroke_width=2.5)
        ta = M(r"\alpha", tam=34, color=AMARILLO).move_to(P + 2.0 * np.array([np.cos(gamma + alpha / 2), np.sin(gamma + alpha / 2), 0]))
        fD = vec(Pcp, -vhat, 1.9, ROJO)
        tD = M(r"\mathbf{D}", tam=38, color=ROJO).next_to(fD.get_end(), DOWN, buff=0.1)
        fN = vec(Pcp, nhat, 1.2, AZUL)
        tN = M(r"\mathbf{N}", tam=38, color=AZUL).next_to(fN.get_end(), LEFT, buff=0.1)
        fW = vec(P, DOWN, 1.5, TEXTO)
        tW = M(r"m\,\mathbf{g}", tam=36).next_to(fW.get_end(), RIGHT, buff=0.12)

        ecs = VGroup(
            M(r"\mathbf{T}=T(t)\,(\cos\theta,\ 0,\ \sin\theta)", tam=32),
            M(r"\mathbf{v}_{rel}=\mathbf{v}-\mathbf{w}", r"\qquad \alpha=\theta-\gamma_{rel}", tam=32),
            M(r"D=\tfrac{1}{2}\,\rho\,v_{rel}^{2}\,A\,C_d(M)", tam=32),
            M(r"N=\tfrac{1}{2}\,\rho\,v_{rel}^{2}\,A\,C_N\,|\sin\alpha|", tam=32),
            M(r"g(h)=\frac{G\,M_T}{(R_T+h)^{2}}", tam=32),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.5).to_edge(RIGHT, buff=0.6).shift(DOWN * 0.2)
        ecs[0][0][0].set_color(ACENTO)
        ecs[1][0][:4].set_color(VERDE)
        ecs[1][1][0].set_color(AMARILLO)
        ecs[2][0][0].set_color(ROJO)
        ecs[3][0][0].set_color(AZUL)

        with self.voz("Sobre el cohete actúan cuatro fuerzas. El empuje va a lo largo del eje, y su magnitud se lee de la curva del motor."):
            self.play(FadeIn(c), Create(linea_eje), FadeIn(cg), run_time=1.0)
            self.wait(1.5)
            self.play(GrowArrow(fT), FadeIn(tT), FadeIn(ecs[0]), run_time=1.0)
        with self.voz("Para la aerodinámica lo que importa es la velocidad respecto al aire: la del cohete menos la del viento. "
                      "El ángulo entre esa velocidad y el eje es el ángulo de ataque."):
            self.play(Create(fv), FadeIn(punta_v), FadeIn(tv), FadeIn(ecs[1][0]), run_time=1.2)
            self.wait(3.8)
            self.play(Create(arco_a), FadeIn(ta), FadeIn(ecs[1][1]), run_time=1.0)
        with self.voz("El arrastre se opone a esa velocidad. Crece con la densidad del aire y con el cuadrado de la velocidad, "
                      "y su coeficiente se lee de una tabla contra el número de Mach."):
            self.play(FadeIn(cp), GrowArrow(fD), FadeIn(tD), FadeIn(ecs[2]), run_time=1.0)
        with self.voz("La fuerza normal es perpendicular a la velocidad, y proporcional al seno del ángulo de ataque. "
                      "Actúa en el centro de presión, detrás del centro de gravedad, y por eso endereza al cohete."):
            self.play(GrowArrow(fN), FadeIn(tN), FadeIn(ecs[3]), run_time=1.0)
            self.wait(4.5)
            giro = Arc(radius=1.0, start_angle=theta + 0.75, angle=-0.6, arc_center=P + eje * 2.4, color=AZUL, stroke_width=3).add_tip(tip_length=0.15)
            self.play(Create(giro), run_time=1.0)
        with self.voz("Y el peso, con una gravedad que disminuye con la altura."):
            self.play(GrowArrow(fW), FadeIn(tW), FadeIn(ecs[4]), run_time=1.0)
        self.limpiar()

        # --- Ecuaciones del movimiento
        mov = VGroup(
            M(r"\dot{\mathbf{r}}=\mathbf{v}", tam=40),
            M(r"m\,\dot{\mathbf{v}}=\mathbf{T}+\mathbf{D}+\mathbf{N}+m\,\mathbf{g}", tam=40),
            M(r"\dot{\theta}=\omega", tam=40),
            M(r"I\,\dot{\omega}=\tau", r"-\left(C_{aero}+C_{chorro}\right)\omega", tam=40),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.42).move_to(LEFT * 3.2 + UP * 0.6)
        tau = M(r"\tau=\big[(\mathbf{r}_{CP}-\mathbf{r}_{CG})\times(\mathbf{D}+\mathbf{N})\big]_y", tam=30, color=TENUE)
        tau.next_to(mov, DOWN, buff=0.55).align_to(mov, LEFT)
        marco_mov = SurroundingRectangle(VGroup(mov, tau), color=BORDE, buff=0.3, corner_radius=0.1, stroke_width=1.5)
        with self.voz("La segunda ley de Newton da la aceleración: la suma de las fuerzas entre la masa. Para el giro es lo mismo: "
                      "el momento de las fuerzas aerodinámicas respecto al centro de gravedad, entre el momento de inercia."):
            self.play(FadeIn(mov[0]), run_time=0.6)
            self.play(Write(mov[1]), run_time=1.5)
            self.wait(3.0)
            self.play(FadeIn(mov[2]), Write(mov[3][0]), run_time=1.2)
            self.play(FadeIn(tau), Create(marco_mov), run_time=1.0)

        am1 = tarjeta("Amortiguamiento aerodinámico", [], ancho=5.4, color=AZUL)
        e1 = M(r"C_{aero}=\tfrac{1}{2}\,\rho\,v\,A\sum_i C_{N,i}\,d_i^{2}", tam=30)
        am2 = tarjeta("Amortiguamiento del chorro", [], ancho=5.4, color=ACENTO)
        e2 = M(r"C_{chorro}=\dot{m}\,l^{2}", tam=30)
        b1 = VGroup(am1[2][0], e1, T("al girar, cada pieza se mueve de lado", tam=16, color=TENUE)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        b2 = VGroup(am2[2][0], e2, T("los gases se llevan momento angular", tam=16, color=TENUE)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        cajas = VGroup()
        for b, color in ((b1, AZUL), (b2, ACENTO)):
            caja = panel(5.6, b.height + 0.5)
            b.move_to(caja).align_to(caja, LEFT).shift(RIGHT * 0.25)
            cajas.add(VGroup(caja, Line(caja.get_corner(UL) + RIGHT * 0.1, caja.get_corner(UR) + LEFT * 0.1, color=color, stroke_width=2.5), b))
        cajas.arrange(DOWN, buff=0.35).to_edge(RIGHT, buff=0.5).shift(UP * 0.2)
        with self.voz("Al giro se le oponen dos amortiguamientos. El aerodinámico: cuando el cohete gira, cada pieza se mueve de lado "
                      "y eso cambia su fuerza normal. Y el del chorro: los gases que salen por la tobera se llevan momento angular, "
                      "mientras el motor está encendido."):
            self.play(Write(mov[3][1]), run_time=1.2)
            self.wait(1.5)
            self.play(FadeIn(cajas[0], shift=LEFT * 0.2), run_time=0.8)
            self.wait(4.5)
            self.play(FadeIn(cajas[1], shift=LEFT * 0.2), run_time=0.8)
        self.limpiar()

        # --- El riel
        B = LEFT * 3.5 + DOWN * 3.0
        th_r = np.deg2rad(83)
        eje_r = np.array([np.cos(th_r), np.sin(th_r), 0])
        suelo = Line(LEFT * 6.5 + DOWN * 3.0, RIGHT * 0.2 + DOWN * 3.0, color=APAGADO, stroke_width=2)
        riel = Line(B, B + eje_r * 5.2, color=TENUE, stroke_width=6)
        cr = cohete_en(B + eje_r * 1.2 + np.array([-np.sin(th_r), np.cos(th_r), 0]) * -0.32, th_r, largo=2.2, exageracion=2.6)
        t_riel = T("riel de 10 m a 83°", tam=18, color=TENUE).next_to(riel.get_center(), LEFT, buff=0.5).shift(UP * 1.6)
        lat = Arrow(B + eje_r * 2.4 + LEFT * 2.2, B + eje_r * 2.4 + LEFT * 0.5, color=AZUL, stroke_width=4, buff=0, tip_length=0.2)
        lat_t = T("viento", tam=18, color=AZUL).next_to(lat, UP, buff=0.35)
        cruz = VGroup(Line(UL * 0.25, DR * 0.25, color=ROJO, stroke_width=5), Line(UR * 0.25, DL * 0.25, color=ROJO, stroke_width=5)).move_to(lat)
        reglas = vinetas(["No gira: θ se queda en el ángulo del riel.",
                          ["Solo cuenta la aceleración", "a lo largo del eje."],
                          ["El riel absorbe las fuerzas laterales."],
                          ["No se mueve hasta que el empuje", "vence al peso."]], tam=21).to_edge(RIGHT, buff=0.7).shift(UP * 0.2)
        with self.voz("Mientras el cohete está en el riel, no gira, y solo puede deslizarse a lo largo de su eje: el riel absorbe "
                      "las fuerzas laterales. Y no se mueve hasta que el empuje vence al peso."):
            self.play(Create(suelo), Create(riel), FadeIn(cr), FadeIn(t_riel), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(x, shift=LEFT * 0.2) for x in reglas[:2]], lag_ratio=0.6), run_time=2.0)
            self.play(GrowArrow(lat), FadeIn(lat_t), run_time=0.7)
            self.play(Create(cruz), FadeIn(reglas[2]), run_time=0.7)
            self.play(FadeIn(reglas[3]), run_time=0.6)
            self.play(cr.animate.shift(eje_r * 2.9), run_time=2.2, rate_func=rate_functions.ease_in_quad)
        self.limpiar()

        # --- Paracaídas
        ap = DATOS["apertura"]
        fs = VGroup(M(r"t_{llenado}=\frac{8\,D}{v^{0.9}}", tam=38), T("Knacke: D en pies, v en pies por segundo", tam=16, color=TENUE),
                    M(r"C_dA(t)=C_dA\left(\frac{t}{t_{llenado}}\right)^{6}", tam=38), T("Ludtke: paracaídas de tela maciza", tam=16, color=TENUE))
        fs.arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        fs[2].shift(DOWN * 0.3)
        fs[3].shift(DOWN * 0.3)
        fs.to_edge(LEFT, buff=0.7).shift(DOWN * 0.2)
        gp = ejes([-0.5, 2.0, 0.5], [0, 2500, 500], ancho=5.6, alto=3.6, xlabel="Tiempo desde la apertura (s)", ylabel="Fuerza del paracaídas (N)",
                  decimales=(1, 0))
        gp.to_edge(RIGHT, buff=0.6).shift(DOWN * 0.3)
        cf = curva(gp.ax, ap["t"], ap["fuerza"], color=ACENTO)
        inst = ap["instantanea"]["fuerza_apertura_principal"]
        l_inst = DashedLine(gp.ax.c2p(-0.5, inst), gp.ax.c2p(2.0, inst), color=ROJO, stroke_width=2)
        t_inst = T(f"apertura instantánea: {inst:.0f} N", tam=17, color=ROJO).next_to(l_inst, UP, buff=0.08).align_to(l_inst, RIGHT)
        t_real = T(f"con inflado: {max(ap['fuerza']):.0f} N", tam=17, color=ACENTO).move_to(gp.ax.c2p(1.35, 1650))
        titulo = self.subtitulo("El paracaídas no se abre de golpe")
        with self.voz("En el descenso, cada paracaídas abierto suma su propio arrastre. No se abre de golpe: su área crece durante "
                      "un tiempo de llenado; casi nada al principio, y de golpe al final."):
            self.play(FadeIn(titulo), run_time=0.5)
            self.play(FadeIn(fs[0]), FadeIn(fs[1]), run_time=1.0)
            self.wait(3.5)
            self.play(FadeIn(fs[2]), FadeIn(fs[3]), run_time=1.0)
        with self.voz("Con apertura instantánea, la carga de apertura del paracaídas principal saldría de dos mil doscientos newtons. "
                      "Con el inflado, es de mil setecientos."):
            self.play(FadeIn(gp), run_time=0.6)
            self.play(Create(l_inst), FadeIn(t_inst), run_time=1.0)
            self.wait(2.2)
            self.play(Create(cf), run_time=2.5, rate_func=linear)
            self.play(FadeIn(t_real), run_time=0.5)
        self.limpiar()

        # --- Todo en una función
        cod = codigo("def fun_derivs(t, estado):\n"
                     "    cohete.actualizar_masa(t)        # masa, CG e inercia\n"
                     "    v_rel = v - viento(t, z)\n"
                     "    D, N  = aerodinamica(v_rel, theta)\n"
                     "    T     = empuje(t, theta)\n"
                     "    a     = g + (T + D + N) / m\n"
                     "    alfa  = momento / I              # en el riel: 0\n"
                     "    return [v, a, omega, alfa]", tam=19)
        cod.move_to(DOWN * 0.7)
        edo = M(r"\dot{\mathbf{y}}=f(t,\mathbf{y})", tam=54, color=ACENTO).to_edge(UP, buff=1.0)
        with self.voz("Todo cabe en una sola función, fun_derivs. Recibe el tiempo y el estado, y devuelve la derivada del estado. "
                      "Es el lado derecho de un sistema de ocho ecuaciones diferenciales ordinarias."):
            self.play(FadeIn(cod, shift=UP * 0.2), run_time=1.0)
            self.wait(4.5)
            self.play(Write(edo), run_time=1.5)
        porque = tarjeta("Por qué tres grados de libertad y no seis",
                         ["Alcanzan para el apogeo, el alcance, la estabilidad", "en cabeceo y el punto de caída.",
                          "Queda fuera el giro sobre el eje y la guiñada.", "Seis grados de libertad es un pendiente."], ancho=7.4, tam=20)
        with self.voz("¿Por qué tres grados de libertad y no seis? Porque alcanzan para el apogeo, el alcance, la estabilidad en cabeceo "
                      "y el punto de caída. Queda fuera el giro sobre el eje y la guiñada. Pasar a seis grados es un pendiente."):
            self.play(FadeOut(cod), run_time=0.5)
            self.play(FadeIn(porque.move_to(DOWN * 0.6), shift=UP * 0.2), run_time=0.8)
        self.limpiar()
