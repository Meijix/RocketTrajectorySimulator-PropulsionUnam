from comun import *


class C09(Escena):
    numero, nombre = "09", "Qué se genera"

    def escena(self):
        r = DATOS["libre"]["resumen"]

        # --- Los dos archivos
        csv_t = Tit("datos.csv", tam=24, color=ACENTO)
        columnas = ["t", "x  y  z", "vx  vy  vz", "theta  omega", "CG  CP", "masa", "viento", "empuje  arrastre  normal",
                    "aceleración", "torca", "ángulo de ataque", "Cd  Mach"]
        chips = VGroup(*[caja_texto(c, tam=16, fuente=F_MONO, margen=0.14, color=TEXTO_2) for c in columnas])
        chips.arrange_in_grid(rows=6, cols=2, buff=0.15, cell_alignment=LEFT)
        nota_csv = T("una fila por instante guardado · 38 columnas", tam=16, color=TENUE)
        izq = VGroup(csv_t, chips, nota_csv).arrange(DOWN, aligned_edge=LEFT, buff=0.3)

        json_t = Tit("datos.json", tam=24, color=AZUL)
        cod = codigo('{\n'
                     '  "nombre cohete": "Xitle",\n'
                     '  "t_MECO": 21.62,\n'
                     f'  "tiempo_salida_riel": {r["t_salida_riel"]:.2f},\n'
                     f'  "tiempo_apogeo": {r["t_apogeo"]:.2f},\n'
                     f'  "tiempo_impacto": {r["t_impacto"]:.2f},\n'
                     f'  "max_altitude": {r["apogeo"]:.1f},\n'
                     f'  "max_speed": {r["vel_max"]:.1f},\n'
                     f'  "max_acceleration_linear": {r["acel_max"]:.1f}\n'
                     '}', tam=17)
        nota_json = T("el resumen del vuelo", tam=16, color=TENUE)
        der = VGroup(json_t, cod, nota_json).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        ambos = caber(VGroup(izq, der).arrange(RIGHT, buff=1.0, aligned_edge=UP), 13.0, 5.9).move_to(DOWN * 0.35)
        with self.voz("Cada corrida desde los scripts deja dos archivos. Un CSV con una fila por instante guardado: posición, velocidad, "
                      "ángulos, masa, viento, fuerzas, número de Mach."):
            self.play(FadeIn(csv_t), run_time=0.5)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.1) for c in chips], lag_ratio=0.25), FadeIn(nota_csv), run_time=6.0)
        with self.voz("Y un JSON con el resumen: los tiempos de cada evento, el apogeo, la velocidad y las aceleraciones máximas."):
            self.play(FadeIn(json_t), FadeIn(cod, shift=UP * 0.15), FadeIn(nota_json), run_time=1.0)
        self.limpiar()

        # --- Gráficas y animaciones
        fig = imagen("docs/images/resultados-vuelo.png", alto=4.9).to_edge(LEFT, buff=0.7).shift(DOWN * 0.45)
        borde = SurroundingRectangle(fig, color=BORDE, buff=0.0, stroke_width=2)
        lista = vinetas([["Graficas.py", "todas las curvas del vuelo"], ["anim_trayectoria.py, anim_ang.py", "animaciones en mp4"],
                         ["real_vs_simulada.py", "contra la altura medida"], ["compare_integ.py", "los nueve métodos, uno contra otro"]],
                        tam=19, sep=0.35)
        for fila in lista:
            fila[1][0].set_color(TEXTO).set(font=F_MONO)
        caber(lista, 5.2).to_edge(RIGHT, buff=0.5).shift(DOWN * 0.3)
        titulo = Mono("Simulador/Visualizacion/", tam=22, color=ACENTO).next_to(lista, UP, buff=0.5).align_to(lista, LEFT)
        with self.voz("Los scripts de visualización leen esos archivos y hacen las gráficas, las animaciones y las comparaciones."):
            self.play(FadeIn(fig), Create(borde), run_time=1.0)
            self.play(FadeIn(titulo), LaggedStart(*[FadeIn(x, shift=LEFT * 0.15) for x in lista], lag_ratio=0.5), run_time=3.5)
        self.limpiar()

        # --- Coordenadas y mapa
        mapa = imagen("docs/images/mapa-vuelo.png", alto=5.3).to_edge(RIGHT, buff=0.5).shift(DOWN * 0.4)
        borde = SurroundingRectangle(mapa, color=BORDE, buff=0.0, stroke_width=2)
        O = LEFT * 3.9 + UP * 1.2
        norte = Arrow(O, O + UP * 1.5, color=TENUE, stroke_width=3, buff=0, tip_length=0.18)
        t_n = T("N", tam=18, color=TENUE).next_to(norte, UP, buff=0.08)
        az = np.deg2rad(220)
        dir_x = np.array([np.sin(az), np.cos(az), 0])
        eje_x = Arrow(O, O + dir_x * 2.3, color=ACENTO, stroke_width=4, buff=0, tip_length=0.2)
        t_x = T("x", tam=22, color=ACENTO, negrita=True).next_to(eje_x.get_end(), LEFT, buff=0.12)
        arco = Arc(radius=0.7, start_angle=PI / 2, angle=-az, arc_center=O, color=ACENTO, stroke_width=2)
        t_az = T("azimut 220°", tam=17, color=ACENTO).next_to(O, RIGHT, buff=0.85).shift(DOWN * 0.1)
        sitio = VGroup(Triangle(color=VERDE, fill_opacity=1, stroke_width=0).scale(0.13).move_to(O),
                       T("sitio (origen)", tam=16, color=VERDE).next_to(O, LEFT, buff=0.25))
        ecs = VGroup(M(r"\text{este}=x\,\sin a-y\,\cos a", tam=30), M(r"\text{norte}=x\,\cos a+y\,\sin a", tam=30),
                     M(r"\text{latitud}=\text{lat}_0+\frac{\text{norte}}{R_T}", tam=30),
                     M(r"\text{longitud}=\text{lon}_0+\frac{\text{este}}{R_T\cos(\text{lat}_0)}", tam=30))
        ecs.arrange(DOWN, aligned_edge=LEFT, buff=0.28)
        caber(ecs, 5.6).to_edge(LEFT, buff=0.7).to_edge(DOWN, buff=0.35)
        with self.voz("También da las coordenadas. El origen es el sitio de lanzamiento, y el eje x apunta hacia donde se inclina el riel. "
                      "Con ese rumbo, el azimut, cada punto de la trayectoria se convierte a latitud y longitud."):
            self.play(FadeIn(sitio), GrowArrow(norte), FadeIn(t_n), run_time=0.8)
            self.wait(2.0)
            self.play(GrowArrow(eje_x), FadeIn(t_x), Create(arco), FadeIn(t_az), run_time=1.2)
            self.wait(2.0)
            self.play(LaggedStart(*[FadeIn(e) for e in ecs], lag_ratio=0.5), run_time=3.0)
        with self.voz("Y se dibuja sobre un mapa real, junto con la trayectoria que midió el GPS. Para el Xitle II, el impacto simulado cae "
                      "a ochenta y cinco metros del último punto que registró el rastreador."):
            self.play(FadeIn(mapa), Create(borde), run_time=1.0)
        self.limpiar()
