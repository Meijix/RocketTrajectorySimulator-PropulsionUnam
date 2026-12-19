from comun import *


class C08(Escena):
    numero, nombre = "08", "Un vuelo completo"

    def escena(self):
        d = DATOS["libre"]
        r = d["resumen"]
        t_arr = np.array(d["t"])
        col = {k: np.array(d[k]) for k in ("x", "z", "theta", "velocidad", "mach", "aceleracion", "masa", "margen")}
        T_RIEL, T_MECO, T_AP, T_IMP = r["t_salida_riel"], d["t_meco"], r["t_apogeo"], r["t_impacto"]

        # --- Trayectoria animada con los datos reales
        g = ejes([0, 5000, 1000], [0, 8000, 2000], ancho=5.6, alto=4.9, xlabel="Distancia horizontal (m)", ylabel="Altura sobre el sitio (m)")
        g.to_edge(LEFT, buff=1.0).shift(DOWN * 0.45)
        ax = g.ax
        sx = (ax.c2p(1, 0) - ax.c2p(0, 0))[0]
        sy = (ax.c2p(0, 1) - ax.c2p(0, 0))[1]
        tr = ValueTracker(0.0)

        def val(nombre):
            return float(np.interp(tr.get_value(), t_arr, col[nombre]))

        def camino():
            n = int(np.searchsorted(t_arr, tr.get_value()))
            if n < 2:
                return VMobject()
            xs, zs = list(col["x"][:n]), list(col["z"][:n])
            xs.append(val("x")); zs.append(val("z"))
            return curva(ax, xs, zs, color=ACENTO, grosor=3, maximo=300)

        def nave():
            th = np.deg2rad(val("theta"))
            ang = np.arctan2(np.sin(th) * sy, np.cos(th) * sx)
            return cohete_chico(largo=0.75).rotate(ang).move_to(ax.c2p(val("x"), val("z")))

        def lectura(etiqueta, fn, color=TEXTO):
            return VGroup(T(etiqueta, tam=17, color=TENUE), always_redraw(lambda: T(fn(), tam=34, color=color, negrita=True, fuente=F_MONO)))

        lecturas = VGroup(
            lectura("TIEMPO", lambda: f"{tr.get_value():5.1f} s", ACENTO),
            lectura("ALTURA", lambda: f"{val('z'):5.0f} m"),
            lectura("VELOCIDAD", lambda: f"{val('velocidad'):5.1f} m/s"),
            lectura("MACH", lambda: f"{val('mach'):5.2f}"),
        )
        for i, l in enumerate(lecturas):
            base = np.array([2.2, 2.2 - i * 1.25, 0])
            l[0].move_to(base, aligned_edge=LEFT)
            fn_pos = base + DOWN * 0.48
            l[1].add_updater(lambda m, p=fn_pos: m.move_to(p, aligned_edge=LEFT))
            l[1].update()

        # línea de tiempo con los eventos
        lt = NumberLine([0, 90, 30], length=4.6, color=APAGADO, stroke_width=2, include_ticks=False).move_to([4.5, -2.9, 0])
        cursor = always_redraw(lambda: Triangle(color=ACENTO, fill_opacity=1, stroke_width=0).scale(0.09).rotate(PI).move_to(lt.n2p(tr.get_value()) + UP * 0.14))
        eventos = [(T_RIEL, "riel", TENUE), (T_MECO, "fin del quemado", ROJO), (T_AP, "apogeo", VERDE), (T_IMP, "impacto", TEXTO)]
        marcas = VGroup()
        for i, (te, nombre, color) in enumerate(eventos):
            raya = Line(lt.n2p(te) + UP * 0.1, lt.n2p(te) + DOWN * 0.1, color=color, stroke_width=3)
            txt = T(nombre, tam=14, color=color).next_to(raya, DOWN, buff=0.1 + (0.25 if i == 1 else 0))
            if i == 0:
                txt.shift(LEFT * 0.1)
            marcas.add(VGroup(raya, txt))

        def punto_evento(te, texto, color, lado):
            p = ax.c2p(float(np.interp(te, t_arr, col["x"])), float(np.interp(te, t_arr, col["z"])))
            return VGroup(Dot(p, color=color, radius=0.07), T(texto, tam=15, color=color).next_to(p, lado, buff=0.15))

        with self.voz("Este es el vuelo libre del Xitle II, con el sitio, la atmósfera y el viento del día del lanzamiento."):
            self.play(FadeIn(g), FadeIn(lecturas), FadeIn(lt), FadeIn(marcas), run_time=1.2)
            self.add(always_redraw(camino), always_redraw(nave), cursor)
        with self.voz("Sale del riel de diez metros en un segundo, a veinticinco metros por segundo."):
            self.play(tr.animate.set_value(3.0), run_time=self.duracion_voz, rate_func=linear)
        with self.voz("El motor empuja veintiún segundos y medio. La velocidad máxima, trescientos cuarenta y tres metros por segundo, "
                      "que es Mach uno, llega a los diez segundos."):
            self.play(tr.animate.set_value(T_MECO), run_time=self.duracion_voz, rate_func=linear)
            self.add(punto_evento(T_MECO, "fin del quemado", ROJO, RIGHT))
        with self.voz("Después sube por inercia hasta el apogeo: siete mil ochenta y tres metros sobre el sitio, a los cuarenta y dos segundos."):
            self.play(tr.animate.set_value(T_AP), run_time=self.duracion_voz, rate_func=linear)
            self.add(punto_evento(T_AP, "apogeo · 7083 m", VERDE, UP))
        with self.voz("Sin paracaídas, cae, y toca el suelo a los ochenta y tres segundos, a cuatro kilómetros y medio del sitio "
                      "y a doscientos ochenta y cinco metros por segundo."):
            self.play(tr.animate.set_value(T_IMP), run_time=self.duracion_voz, rate_func=linear)
            self.add(punto_evento(T_IMP, "impacto · 4500 m", TEXTO, UL))
        self.wait(0.5)
        for m in list(self.mobjects):
            m.clear_updaters()
        self.limpiar()

        # --- Todas las curvas de la misma corrida
        paneles = [("Altura (m)", "z", [0, 8000, 4000], ACENTO), ("Velocidad (m/s)", "velocidad", [0, 400, 200], AZUL),
                   ("Número de Mach", "mach", [0, 1.2, 0.6], VERDE), ("Aceleración (m/s²)", "aceleracion", [0, 50, 25], ROJO),
                   ("Masa (kg)", "masa", [30, 50, 10], MORADO), ("Margen estático (cal)", "margen", [2, 5, 1], CIAN)]
        rejas, curvas = VGroup(), VGroup()
        for i, (titulo, clave, yr, color) in enumerate(paneles):
            gi = ejes([0, 90, 30], yr, ancho=3.3, alto=1.75, tam=13, decimales=(0, 1 if yr[1] < 10 else 0))
            tit = T(titulo, tam=16, color=color).next_to(gi, UP, buff=0.12).align_to(gi.ax, LEFT)
            bloque = VGroup(gi, tit)
            bloque.move_to([-4.4 + (i % 3) * 4.45, 1.35 - (i // 3) * 2.95, 0])
            n0 = 21 if clave == "margen" else 0
            ci = curva(gi.ax, t_arr[n0:], col[clave][n0:], color=color, grosor=2.5, maximo=350)
            lineas = VGroup(DashedLine(gi.ax.c2p(T_MECO, yr[0]), gi.ax.c2p(T_MECO, yr[1]), color=ROJO, stroke_width=1, dash_length=0.06),
                            DashedLine(gi.ax.c2p(T_AP, yr[0]), gi.ax.c2p(T_AP, yr[1]), color=VERDE, stroke_width=1, dash_length=0.06))
            rejas.add(VGroup(bloque, lineas))
            curvas.add(ci)
        pie = T("Líneas punteadas: fin del quemado (rojo) y apogeo (verde) · eje horizontal: tiempo, de 0 a 90 s", tam=15, color=TENUE).to_edge(DOWN, buff=0.25)
        with self.voz("De la misma corrida salen todas las demás curvas: la velocidad, el número de Mach, la aceleración, la masa, "
                      "el margen estático. Las líneas punteadas marcan el fin del quemado y el apogeo."):
            self.play(LaggedStart(*[FadeIn(x) for x in rejas], lag_ratio=0.15), FadeIn(pie), run_time=1.5)
            self.play(LaggedStart(*[Create(c) for c in curvas], lag_ratio=0.25), run_time=6.0)
        self.limpiar()

        # --- Recuperación en dos etapas
        d2 = DATOS["dos_etapas"]
        r2 = d2["resumen"]
        gr = ejes([0, 250, 50], [0, 8000, 2000], ancho=8.2, alto=4.3, xlabel="Tiempo (s)", ylabel="Altura sobre el sitio (m)")
        gr.to_edge(LEFT, buff=1.1).shift(DOWN * 0.5)
        libre = DashedVMobject(curva(gr.ax, t_arr, col["z"], color=TENUE, grosor=2), num_dashes=40)
        rec = curva(gr.ax, d2["t"], d2["z"], color=ACENTO, grosor=3, maximo=500)
        p_ap = Dot(gr.ax.c2p(r2["t_apogeo"], r2["apogeo"]), color=AZUL, radius=0.08)
        p_pr = Dot(gr.ax.c2p(r2["t_principal"], r2["altura_principal"]), color=VERDE, radius=0.08)
        t_ap = parrafo(["apogeo:", "se abre el drogue"], tam=16, color=AZUL, sep=0.06).next_to(p_ap, RIGHT, buff=0.2)
        t_pr = parrafo(["450 m:", "se abre el principal"], tam=16, color=VERDE, sep=0.06).next_to(p_pr, UR, buff=0.2).shift(LEFT * 0.5 + UP * 0.2)
        t_lib = T("vuelo libre", tam=15, color=TENUE).next_to(gr.ax.c2p(80, 2500), RIGHT, buff=0.1)
        vel = VGroup(VGroup(T("34 m/s", tam=30, negrita=True, color=AZUL), T("con el drogue", tam=17, color=TENUE)).arrange(DOWN, buff=0.1),
                     VGroup(T("12 m/s", tam=30, negrita=True, color=VERDE), T("al aterrizar", tam=17, color=TENUE)).arrange(DOWN, buff=0.1),
                     VGroup(T("250 s", tam=30, negrita=True), T("de vuelo", tam=17, color=TENUE)).arrange(DOWN, buff=0.1))
        vel.arrange(DOWN, buff=0.5).to_edge(RIGHT, buff=0.9).shift(DOWN * 0.2)
        titulo = self.subtitulo("Recuperación en dos etapas")
        with self.voz("Con recuperación en dos etapas, el drogue se abre en el apogeo y el cohete baja a treinta y cuatro metros por segundo."):
            self.play(FadeIn(titulo), FadeIn(gr), Create(libre), FadeIn(t_lib), run_time=1.2)
            n_ap = int(r2["t_apogeo"] / 0.1)
            parte1 = curva(gr.ax, d2["t"][:n_ap + 1], d2["z"][:n_ap + 1], color=ACENTO, grosor=3)
            parte2 = curva(gr.ax, d2["t"][n_ap:], d2["z"][n_ap:], color=ACENTO, grosor=3, maximo=400)
            self.play(Create(parte1), run_time=1.5, rate_func=linear)
            self.play(FadeIn(p_ap), FadeIn(t_ap), run_time=0.5)
            self.play(Create(parte2), FadeIn(vel[0]), run_time=3.0, rate_func=linear)
        with self.voz("A cuatrocientos cincuenta metros sobre el sitio se abre el paracaídas principal, y el cohete aterriza a doce metros "
                      "por segundo, a los doscientos cincuenta segundos del despegue."):
            self.play(FadeIn(p_pr), FadeIn(t_pr), run_time=0.8)
            self.wait(2.5)
            self.play(FadeIn(vel[1]), run_time=0.6)
            self.wait(1.5)
            self.play(FadeIn(vel[2]), run_time=0.6)
        self.limpiar()
