from scipy.integrate import solve_ivp

from comun import *

G, K, V0, TF = 9.81, 0.004, 70.0, 9.0


def f(t, y):
    return np.array([y[1], -G - K * y[1] * abs(y[1])])


def paso_fijo(metodo, h):
    t, y = 0.0, np.array([0.0, V0])
    ts, ys = [t], [y.copy()]
    while t < TF - 1e-9:
        if metodo == "euler":
            y = y + h * f(t, y)
        else:
            k1 = f(t, y); k2 = f(t + h / 2, y + h / 2 * k1); k3 = f(t + h / 2, y + h / 2 * k2); k4 = f(t + h, y + h * k3)
            y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        t += h
        ts.append(t); ys.append(y.copy())
    return np.array(ts), np.array(ys)[:, 0]


class C07(Escena):
    numero, nombre = "07", "Los métodos numéricos"

    def escena(self):
        # --- Problema de ejemplo
        exacta = solve_ivp(f, (0, TF), [0.0, V0], rtol=1e-11, atol=1e-12, dense_output=True)
        tt = np.linspace(0, TF, 300)
        zz = exacta.sol(tt)[0]
        te, ze = paso_fijo("euler", 1.5)
        tr, zr = paso_fijo("rk4", 1.5)
        g = ejes([0, 9, 1.5], [0, 200, 50], ancho=6.6, alto=4.0, xlabel="Tiempo (s)", ylabel="Altura (m)", decimales=(1, 0))
        g.to_edge(LEFT, buff=0.8).shift(DOWN * 0.5)
        ax = g.ax
        c_ex = curva(ax, tt, zz, color=TEXTO, grosor=3)
        l_ex = T("solución exacta", tam=17).next_to(ax.c2p(4.9, zz.max()), UP, buff=0.5).shift(LEFT * 1.6)
        prob = VGroup(T("Ejemplo: tiro vertical con arrastre", tam=20, color=TENUE),
                      M(r"\dot z=v,\qquad \dot v=-g-k\,v\,|v|", tam=32)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        prob.move_to(UP * 2.0)
        prob.shift(RIGHT * (1.25 - prob.get_left()[0]))
        with self.voz("Para ese sistema no hay fórmula: el empuje viene de una tabla y el arrastre de otra. "
                      "La solución se construye paso a paso."):
            self.play(FadeIn(g), FadeIn(prob), run_time=0.8)
            self.play(Create(c_ex), FadeIn(l_ex), run_time=2.5)

        ec_e = VGroup(Tit("Euler · orden 1", tam=22, color=ROJO), M(r"y_{n+1}=y_n+h\,f(t_n,y_n)", tam=34)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        ec_e.next_to(prob, DOWN, buff=0.6).align_to(prob, LEFT)
        segs = VGroup(*[Line(ax.c2p(te[i], ze[i]), ax.c2p(te[i + 1], ze[i + 1]), color=ROJO, stroke_width=3) for i in range(len(te) - 1)])
        pts = VGroup(*[Dot(ax.c2p(a, b), color=ROJO, radius=0.06) for a, b in zip(te, ze)])
        with self.voz("El método más simple es el de Euler: toma la pendiente al inicio del paso, y supone que no cambia. "
                      "Es de orden uno: con la mitad del paso, la mitad del error."):
            self.play(FadeIn(ec_e), FadeIn(pts[0]), run_time=0.8)
            for i in range(len(segs)):
                self.play(Create(segs[i]), FadeIn(pts[i + 1]), run_time=0.9)

        ec_r = VGroup(Tit("Runge-Kutta 4 · orden 4", tam=22, color=VERDE),
                      M(r"y_{n+1}=y_n+\tfrac{h}{6}\,(k_1+2k_2+2k_3+k_4)", tam=32)).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        caber(ec_r, 5.6).next_to(ec_e, DOWN, buff=0.5).align_to(prob, LEFT)
        pr = VGroup(*[Dot(ax.c2p(a, b), color=VERDE, radius=0.08) for a, b in zip(tr, zr)])
        with self.voz("Runge-Kutta de orden cuatro evalúa la pendiente cuatro veces en cada paso, y las combina. Con el mismo paso "
                      "queda casi encima de la solución exacta. Y con la mitad del paso, el error baja dieciséis veces."):
            self.play(FadeIn(ec_r), run_time=0.8)
            self.wait(3.0)
            self.play(LaggedStart(*[GrowFromCenter(p) for p in pr], lag_ratio=0.35), run_time=3.0)

        # --- Paso adaptativo
        ad = solve_ivp(f, (0, TF), [0.0, V0], method="RK45", rtol=1e-3, atol=1e-6)
        pa = VGroup(*[Dot(ax.c2p(a, b), color=AMARILLO, radius=0.07) for a, b in zip(ad.t, ad.y[0])])
        marcas = VGroup(*[Line(ax.c2p(a, 0), ax.c2p(a, 9), color=AMARILLO, stroke_width=2) for a in ad.t])
        ec_a = VGroup(Tit("Paso adaptativo", tam=22, color=AMARILLO),
                      M(r"h_{\text{nuevo}}=h\cdot S\left(\frac{1}{2\,e}\right)^{\frac{1}{p+1}}", tam=34),
                      T("e: error estimado entre la tolerancia · S = 0.9", tam=15, color=TENUE)).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        ec_a.next_to(prob, DOWN, buff=0.6).align_to(prob, LEFT)
        with self.voz("Los métodos adaptativos calculan en cada paso dos soluciones de distinto orden. La diferencia entre ellas estima "
                      "el error. Con esa estimación se acepta o se repite el paso, y se elige el tamaño del siguiente."):
            self.play(FadeOut(ec_e), FadeOut(ec_r), FadeOut(segs), FadeOut(pts), FadeOut(pr), run_time=0.6)
            self.play(FadeIn(ec_a[0]), run_time=0.5)
            self.wait(4.0)
            self.play(LaggedStart(*[GrowFromCenter(p) for p in pa], lag_ratio=0.3), FadeIn(marcas), run_time=2.5)
            self.play(Write(ec_a[1]), FadeIn(ec_a[2]), run_time=1.5)
        self.limpiar()

        # --- Catálogo
        filas = [["Nombre", "Método", "Orden", "Paso", "Origen"],
                 ["Euler", "Euler explícito", "1", "fijo", "propio"],
                 ["RK2", "Heun", "2", "fijo", "propio"],
                 ["RK4", "Runge-Kutta clásico", "4", "fijo", "propio"],
                 ["RKF45", "Runge-Kutta-Fehlberg", "4(5)", "adaptativo", "propio"],
                 ["RK23", "Bogacki-Shampine", "3(2)", "adaptativo", "SciPy"],
                 ["DOPRI5", "Dormand-Prince", "5(4)", "adaptativo", "SciPy"],
                 ["DOP853", "Dormand-Prince", "8(5,3)", "adaptativo", "SciPy"],
                 ["LSODA", "Adams y BDF, con cambio automático", "variable", "adaptativo", "SciPy"],
                 ["BDF", "Diferenciación hacia atrás", "1 a 5", "adaptativo", "SciPy"]]
        colores = [None] + [[TEXTO, None, None, None, ACENTO if f_[4] == "propio" else AZUL] for f_ in filas[1:]]
        tb = tabla(filas, [1.7, 5.4, 1.6, 2.0, 1.5], tam=19, alto_fila=0.47, alineacion=["l", "l", "c", "c", "c"], colores=colores)
        tb.move_to(DOWN * 0.25)
        with self.voz("El simulador ofrece nueve métodos. Cuatro los programé yo para la tesis: Euler, Heun, Runge-Kutta de orden cuatro "
                      "y Runge-Kutta-Fehlberg. Los otros cinco son de SciPy."):
            self.play(FadeIn(tb.filas[0]), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.1) for r in tb.filas[1:5]], lag_ratio=0.5), run_time=4.5)
            self.wait(2.0)
            self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.1) for r in tb.filas[5:]], lag_ratio=0.3), run_time=2.5)

        m1 = SurroundingRectangle(VGroup(*tb.filas[6][:5]), color=AMARILLO, buff=0.08, stroke_width=2.5, corner_radius=0.06)
        m2 = SurroundingRectangle(VGroup(*tb.filas[4][:5]), color=TENUE, buff=0.08, stroke_width=2, corner_radius=0.06)
        aviso = VGroup(Mono('solve_ivp(..., method="RK45")', tam=20, color=AMARILLO),
                       T("es Dormand-Prince 5(4), no Fehlberg", tam=20)).arrange(RIGHT, buff=0.35).to_edge(DOWN, buff=0.35)
        with self.voz("Cuidado con un nombre. Lo que SciPy llama RK45 no es Runge-Kutta-Fehlberg: "
                      "es Dormand-Prince cinco cuatro. Los dos son pares de orden cuatro y cinco, pero con coeficientes distintos."):
            self.play(tb.animate.shift(UP * 0.3), run_time=0.4)
            m1 = SurroundingRectangle(VGroup(*tb.filas[6][:5]), color=AMARILLO, buff=0.08, stroke_width=2.5, corner_radius=0.06)
            m2 = SurroundingRectangle(VGroup(*tb.filas[4][:5]), color=TENUE, buff=0.08, stroke_width=2, corner_radius=0.06)
            self.play(Create(m1), FadeIn(aviso), run_time=1.0)
            self.wait(3.0)
            self.play(Create(m2), run_time=0.8)
        cat = VGroup(Mono("Paquetes/PaqueteEDOs/metodos.py", tam=20, color=ACENTO),
                     T("un solo catálogo: un nombre es el mismo método en todas partes", tam=19)).arrange(RIGHT, buff=0.35)
        caber(cat, 13.2).to_edge(DOWN, buff=0.35)
        with self.voz("Para que no se confundan hay un solo catálogo de métodos. De ahí leen el simulador, la interfaz, "
                      "las comparaciones y las pruebas: un nombre es el mismo método en todas partes."):
            self.play(FadeOut(aviso), run_time=0.4)
            self.play(FadeIn(cat, shift=UP * 0.15), run_time=0.8)
        self.limpiar()

        # --- ¿Es rígido?
        au = DATOS["autovalores"]
        ga = ejes([0, 80, 20], [0, 10, 2], ancho=5.8, alto=3.6, xlabel="Tiempo de vuelo (s)", ylabel="Autovalor más grande (1/s)")
        ga.to_edge(LEFT, buff=0.9).shift(DOWN * 0.5)
        c_au = curva(ga.ax, au["t"], au["modulo"], color=CIAN)
        i_max = int(np.argmax(au["modulo"]))
        p_max = Dot(ga.ax.c2p(au["t"][i_max], au["modulo"][i_max]), color=TEXTO, radius=0.07)
        t_max = T("8.5 por segundo", tam=18).next_to(p_max, UR, buff=0.1)
        titulo = self.subtitulo("¿Hace falta un método implícito?")
        concl = tarjeta("No es rígido", ["Las escalas de tiempo del modelo", "no son muy distintas entre sí.", "Basta un método explícito."],
                        ancho=4.8, tam=20, color=VERDE).to_edge(RIGHT, buff=0.6).shift(DOWN * 0.3)
        with self.voz("¿Hace falta un método implícito? Solo si el problema es rígido, es decir, si mezcla escalas de tiempo muy distintas. "
                      "Se midió con los autovalores del jacobiano a lo largo del vuelo: el más grande es de ocho punto cinco por segundo. "
                      "El modelo no es rígido, y basta un método explícito."):
            self.play(FadeIn(titulo), run_time=0.5)
            self.wait(5.0)
            self.play(FadeIn(ga), run_time=0.6)
            self.play(Create(c_au), run_time=3.0)
            self.play(FadeIn(p_max), FadeIn(t_max), run_time=0.6)
            self.wait(1.5)
            self.play(FadeIn(concl, shift=UP * 0.2), run_time=0.8)
        self.limpiar()

        # --- Trabajo contra precisión, en el vuelo completo
        X0, X1, Y0, Y1 = 3.0, 5.2, -3.4, 2.0
        gw = ejes([X0, X1, 1], [Y0, Y1, 1], ancho=7.2, alto=4.5, numeros=False)
        gw.to_edge(LEFT, buff=1.5).shift(DOWN * 0.45)
        aw = gw.ax
        marcas = VGroup()
        for e in (3, 4, 5):
            marcas.add(M(rf"10^{{{e}}}", tam=24, color=TENUE).next_to(aw.c2p(e, Y0), DOWN, buff=0.15))
        for e, txt in ((-3, "1 mm"), (-2, "1 cm"), (-1, "10 cm"), (0, "1 m"), (1, "10 m"), (2, "100 m")):
            marcas.add(T(txt, tam=16, color=TENUE).next_to(aw.c2p(X0, e), LEFT, buff=0.15))
            marcas.add(Line(aw.c2p(X0, e), aw.c2p(X1, e), color=BORDE, stroke_width=0.8))
        marcas.add(T("Evaluaciones de las ecuaciones  →  más trabajo", tam=17, color=TENUE).next_to(aw.c2p((X0 + X1) / 2, Y0), DOWN, buff=0.6))
        ylab = T("Error de posición", tam=17, color=TENUE).rotate(PI / 2).next_to(aw.c2p(X0, (Y0 + Y1) / 2), LEFT, buff=1.0)
        marcas.add(ylab)

        def serie(metodo, modo_prefijo, color, forma="punto"):
            datos = [(r["evaluaciones"], r["error_rms_m"]) for r in DATOS["rigidez"]
                     if r["metodo"] == metodo and r["modo"].startswith(modo_prefijo) and r["error_rms_m"] and r["evaluaciones"]]
            datos = sorted([d for d in datos if 10 ** Y0 < d[1] < 10 ** Y1 and 10 ** X0 < d[0] < 10 ** X1])
            pts = [aw.c2p(np.log10(a), np.log10(b)) for a, b in datos]
            linea = VMobject(stroke_color=color, stroke_width=2.5).set_points_as_corners(pts) if len(pts) > 1 else VMobject()
            if forma == "punto":
                marc = VGroup(*[Dot(p, color=color, radius=0.065) for p in pts])
            else:
                marc = VGroup(*[Square(0.13, color=color, fill_opacity=1, stroke_width=0).move_to(p) for p in pts])
            return VGroup(linea, marc), dict(datos)

        s_dp, d_dp = serie("DOPRI5", "paso máximo 1 s", ACENTO)
        s_d8, _ = serie("DOP853", "paso máximo 1 s", AZUL)
        s_ls, d_ls = serie("LSODA", "paso máximo 1 s", VERDE)
        s_bd, _ = serie("BDF", "paso máximo 1 s", MORADO)
        s_rk, d_rk = serie("RK4", "paso fijo", TEXTO, "cuadro")
        s_eu, d_eu = serie("Euler", "paso fijo", ROJO, "cuadro")
        ley = VGroup(*[VGroup(Dot(color=col, radius=0.07) if punto else Square(0.13, color=col, fill_opacity=1, stroke_width=0),
                              T(txt, tam=18, color=TEXTO_2)).arrange(RIGHT, buff=0.2)
                       for txt, col, punto in [("DOPRI5 · Dormand-Prince 5(4)", ACENTO, True), ("DOP853", AZUL, True), ("LSODA", VERDE, True),
                                               ("BDF", MORADO, True), ("RK4, paso fijo", TEXTO, False), ("Euler, paso fijo", ROJO, False)]])
        ley.arrange(DOWN, aligned_edge=LEFT, buff=0.2).to_edge(RIGHT, buff=0.5).shift(UP * 1.35)
        titulo = self.subtitulo("Los métodos, en el vuelo completo del Xitle II")
        with self.voz("Esta gráfica compara los métodos en el vuelo completo del Xitle II. Hacia la derecha, más evaluaciones de las "
                      "ecuaciones, es decir, más trabajo. Hacia abajo, menos error respecto a una solución de referencia."):
            self.play(FadeIn(titulo), FadeIn(gw), FadeIn(marcas), run_time=1.0)
            self.play(LaggedStart(*[FadeIn(s) for s in (s_eu, s_rk, s_bd, s_d8, s_ls, s_dp)], lag_ratio=0.5), FadeIn(ley), run_time=5.0)

        def resaltar(datos, ev, texto, color, lado=UR):
            p = aw.c2p(np.log10(ev), np.log10(datos[ev]))
            anillo = Circle(0.17, color=color, stroke_width=3).move_to(p)
            rot = caja_texto(texto, tam=16, borde=color, margen=0.12).next_to(anillo, lado, buff=0.08)
            return VGroup(anillo, rot)

        cifras = VGroup(*[VGroup(T(a, tam=15, color=TENUE), T(b, tam=18, color=col, negrita=True)).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
                          for a, b, col in [("DOPRI5, tolerancia 1e-6", "21 cm con 6 409", ACENTO), ("LSODA, tolerancia 1e-6", "3 mm con 9 212", VERDE),
                                            ("RK4, paso de 0.01 s", "14 cm con 33 260", TEXTO), ("Euler, paso de 0.01 s", "7 m con 8 316", ROJO)]])
        cifras.arrange(DOWN, aligned_edge=LEFT, buff=0.2).next_to(ley, DOWN, buff=0.45).align_to(ley, LEFT)
        r_dp = resaltar(d_dp, 6409.0, "21 cm · 6 409 evaluaciones", ACENTO, UR)
        with self.voz("Con tolerancia de diez a la menos seis, Dormand-Prince cinco cuatro da veintiún centímetros de error con seis mil "
                      "cuatrocientas evaluaciones. Es el más barato con una precisión que sobra, y por eso es el método por omisión."):
            self.play(Create(r_dp[0]), FadeIn(cifras[0]), run_time=1.0)
        r_ls = resaltar(d_ls, 9212.0, "3 mm · 9 212", VERDE, DR)
        r_rk = resaltar(d_rk, 33260.0, "14 cm · 33 260", TEXTO, UR)
        r_eu = resaltar(d_eu, 8316.0, "7 m · 8 316", ROJO, UR)
        with self.voz("LSODA llega a tres milímetros con nueve mil doscientas evaluaciones: conviene para comparar contra el vuelo real. "
                      "Runge-Kutta cuatro, con paso fijo de una centésima de segundo, da catorce centímetros, pero con cinco veces más "
                      "evaluaciones. Y Euler, con ese mismo paso, se equivoca por siete metros."):
            self.play(Create(r_ls[0]), FadeIn(cifras[1]), run_time=1.0)
            self.wait(6.5)
            self.play(Create(r_rk[0]), FadeIn(cifras[2]), run_time=1.0)
            self.wait(6.0)
            self.play(Create(r_eu[0]), FadeIn(cifras[3]), run_time=1.0)
        self.limpiar()

        # --- Integración por fases
        fases = [("Ascenso", ACENTO), ("Descenso con el drogue", AZUL), ("Descenso con el principal", VERDE)]
        cajas = VGroup(*[caja_texto(n, tam=20, borde=col, margen=0.3, negrita=True) for n, col in fases])
        cajas.arrange(RIGHT, buff=1.5).move_to(UP * 0.6)
        eventos = [("Apogeo", "se abre el drogue", cajas[0], cajas[1]), ("Baja a 450 m", "se abre el principal", cajas[1], cajas[2])]
        ev = VGroup()
        for nombre, efecto, a, b in eventos:
            p = (a.get_right() + b.get_left()) / 2
            rombo = Square(0.28, color=AMARILLO, fill_opacity=1, stroke_width=0).rotate(PI / 4).move_to(p)
            ev.add(VGroup(Line(a.get_right(), b.get_left(), color=APAGADO, stroke_width=2), rombo,
                          T(nombre, tam=18, color=AMARILLO, negrita=True).next_to(rombo, UP, buff=0.25),
                          T(efecto, tam=16, color=TENUE).next_to(rombo, DOWN, buff=0.25)))
        inicio = VGroup(Dot(color=TEXTO, radius=0.08), T("riel, t = 0", tam=16, color=TENUE)).arrange(DOWN, buff=0.15)
        fin = VGroup(Square(0.28, color=ROJO, fill_opacity=1, stroke_width=0).rotate(PI / 4), T("Impacto", tam=18, color=ROJO, negrita=True)).arrange(DOWN, buff=0.2)
        todo = VGroup(cajas, ev)
        caber(todo, 11.0)
        inicio.next_to(cajas[0], LEFT, buff=0.5)
        fin.next_to(cajas[2], RIGHT, buff=0.5)
        caber(VGroup(todo, inicio, fin), 13.3).move_to(UP * 0.5)
        sub = Mono("solve_ivp(...)   una llamada por fase, que termina en su evento", tam=18, color=TENUE).move_to(DOWN * 1.6)
        titulo = self.subtitulo("Con SciPy, el vuelo se integra por fases")
        with self.voz("Con los métodos de SciPy, el vuelo se integra por fases. La primera termina en el apogeo, donde se abre el drogue. "
                      "La segunda, cuando el cohete baja a la altura del paracaídas principal. La última, en el impacto. "
                      "Así cada paracaídas actúa desde el instante exacto de su evento."):
            self.play(FadeIn(titulo), FadeIn(inicio), FadeIn(cajas[0]), run_time=1.0)
            self.wait(2.5)
            self.play(FadeIn(ev[0]), run_time=0.8)
            self.wait(2.0)
            self.play(FadeIn(cajas[1]), run_time=0.6)
            self.play(FadeIn(ev[1]), run_time=0.8)
            self.wait(2.0)
            self.play(FadeIn(cajas[2]), FadeIn(fin), run_time=0.8)
            self.play(FadeIn(sub), run_time=0.6)
        self.limpiar()

        # --- El primer paso
        e = DATOS["empuje"]
        gt = ejes([0, 100, 20], [0, 2500, 1250], ancho=9.0, alto=2.4, xlabel="Tiempo (s)", ylabel="Empuje (N)")
        gt.move_to(DOWN * 0.9)
        ce = curva(gt.ax, e["t"], e["T"], color=ROJO, grosor=2.5)
        salto = ArcBetweenPoints(gt.ax.c2p(0, 0), gt.ax.c2p(100, 0), angle=-PI / 2.2, color=AMARILLO, stroke_width=4).add_tip(tip_length=0.2)
        t_salto = T("un paso de 100 s: se salta todo el quemado", tam=19, color=AMARILLO).next_to(salto, UP, buff=0.12)
        arreglo = VGroup(Mono("first_step = 0.01 s", tam=20, color=VERDE), Mono("max_step = 1 s", tam=20, color=VERDE)).arrange(RIGHT, buff=1.0)
        arreglo.to_edge(DOWN, buff=0.3)
        titulo = self.subtitulo("Un detalle: el primer paso")
        with self.voz("Un último detalle. En el instante cero el cohete está quieto en el riel, y todas las derivadas valen cero. "
                      "Sin un primer paso pequeño y un tope de un segundo, un método adaptativo puede dar un paso enorme "
                      "y saltarse el encendido del motor. LSODA daba uno de cien segundos."):
            self.play(FadeIn(titulo), FadeIn(gt), Create(ce), run_time=1.5)
            self.wait(6.0)
            self.play(Create(salto), FadeIn(t_salto), run_time=1.5)
            self.wait(3.0)
            self.play(FadeIn(arreglo, shift=UP * 0.15), run_time=0.8)
        self.limpiar()
