from comun import *

CAP = "articulo_boletin/figuras/interfaz/oscuro/"
COLORES = [ACENTO, AZUL, VERDE, AMARILLO]


class C11(Escena):
    numero, nombre = "11", "La interfaz gráfica"

    def colocar(self, ruta):
        img = imagen(ruta, ancho=10.3)
        img.to_edge(LEFT, buff=0.2).shift(DOWN * 0.42)
        return img

    def pestana(self, ruta, nombre, partes, previa=None):
        """Muestra una captura y va señalando sus partes. `partes`: lista de (x0, y0, x1, y1, rótulo, frase)."""
        img = self.colocar(ruta)
        tit = caber(Tit(nombre, tam=21, color=ACENTO), 3.2)
        tit.move_to([3.72, 2.75, 0], aligned_edge=LEFT)
        if previa is None:
            self.play(FadeIn(img), FadeIn(tit), run_time=0.8)
        else:
            self.play(FadeOut(previa[1]), FadeOut(previa[2]), FadeIn(img), FadeIn(tit), run_time=0.7)
            self.remove(previa[0])
        rotulos, marcos = VGroup(), VGroup()
        y = 2.1
        for i, (x0, y0, x1, y1, rotulo, frase) in enumerate(partes):
            color = COLORES[i % len(COLORES)]
            m = marco(img, x0, y0, x1, y1, color=color, grosor=4)
            lineas = parrafo(rotulo.split("\n"), tam=16, color=TEXTO_2, sep=0.07)
            punto = Square(0.16, color=color, fill_opacity=1, stroke_width=0)
            fila = VGroup(punto, lineas).arrange(RIGHT, buff=0.2, aligned_edge=UP)
            caber(fila, 3.25)
            fila.move_to([3.72, y, 0], aligned_edge=UL)
            y -= fila.height + 0.32
            with self.voz(frase):
                self.play(Create(m), FadeIn(fila, shift=LEFT * 0.15), run_time=0.9)
            self.play(m.animate.set_stroke(width=1.5, opacity=0.6), run_time=0.25)
            rotulos.add(fila)
            marcos.add(m)
        return img, VGroup(tit, rotulos), marcos

    def escena(self):
        # --- Entrada
        img0 = self.colocar(CAP + "1_cohete.png")
        cod = codigo("python -m Simulador.GUI.PropulsionGUI", tam=17)
        caber(cod, 3.2)
        cod.move_to([3.72, 1.6, 0], aligned_edge=LEFT)
        ejec = parrafo(["o como ejecutable:", "macOS, Windows y Linux,", "sin instalar Python"], tam=16, color=TENUE, sep=0.08).next_to(cod, DOWN, buff=0.35).align_to(cod, LEFT)
        tabs = marco(img0, 0.012, 0.055, 0.475, 0.098, color=ACENTO, grosor=3)
        with self.voz("Todo lo anterior se puede usar sin tocar el código, con la interfaz gráfica. Se abre con un comando, o como un "
                      "ejecutable que no necesita Python instalado. Tiene siete pestañas."):
            self.play(FadeIn(img0), run_time=1.0)
            self.wait(3.0)
            self.play(FadeIn(cod), run_time=0.6)
            self.wait(1.5)
            self.play(FadeIn(ejec), run_time=0.6)
            self.wait(1.5)
            self.play(Create(tabs), run_time=0.8)
        self.play(FadeOut(cod), FadeOut(ejec), FadeOut(tabs), run_time=0.4)

        # --- Las siete pestañas
        p = self.pestana(CAP + "1_cohete.png", "1 · Cohete", [
            (0.017, 0.119, 0.212, 0.913, "Lista de piezas", "La primera es Cohete. A la izquierda, la lista de piezas, en tres grupos: externas, internas y propelentes."),
            (0.218, 0.119, 0.760, 0.788, "Esquema: se toca\nuna pieza para elegirla", "Al centro, el esquema, dibujado como un plano. Se puede tocar una pieza para elegirla."),
            (0.767, 0.119, 0.983, 0.913, "Campos de la pieza:\nmasa, dimensiones,\nposición y material", "A la derecha, los campos de la pieza elegida: masa, dimensiones, posición y material."),
            (0.218, 0.804, 0.760, 0.913, "Masa, CG, CP y margen:\nse recalculan al escribir", "Y abajo, el resultado: masa, centro de gravedad, centro de presión y margen estático. "
                                                                                         "Se recalculan solos al escribir, sin oprimir ningún botón."),
        ], previa=(img0, VGroup(), VGroup()))
        self.remove(img0)
        p = self.pestana(CAP + "2_tablas.png", "2 · Tablas de datos", [
            (0.017, 0.119, 0.983, 0.290, "Empuje, arrastre\ny masa del motor", "En Tablas de Datos se cargan las tres tablas: la curva de empuje, el arrastre contra Mach y la masa del motor."),
            (0.017, 0.300, 0.983, 0.913, "Importar otro CSV\ny verlo graficado", "Se puede importar otro archivo, con las mismas columnas, y verlo graficado."),
        ], previa=p)
        p = self.pestana(CAP + "3_simulacion.png", "3 · Simulación", [
            (0.021, 0.126, 0.332, 0.887, "Sitio y atmósfera\ndel día", "En Simulación, a la izquierda, el sitio de lanzamiento y la atmósfera del día."),
            (0.341, 0.126, 0.651, 0.887, "Viento y riel,\ncon una brújula", "Al centro, el viento y el riel, con una brújula que muestra hacia dónde apunta el riel y de dónde viene el viento."),
            (0.660, 0.126, 0.971, 0.620, "Integrador, paso\ny recuperación", "A la derecha, los parámetros de la corrida: el método de integración, el paso y el modo de recuperación."),
            (0.671, 0.636, 0.960, 0.800, "¿Listo para simular?", "Y una lista que dice si todo está listo para simular, o qué dato hay que corregir."),
        ], previa=p)
        p = self.pestana(CAP + "4_analisis.png", "4 · Análisis (CG-CP)", [
            (0.017, 0.119, 0.645, 0.480, "Tabla por componente", "Análisis muestra la tabla por componente, con la masa, el centro de gravedad y el centro de presión de cada pieza."),
            (0.650, 0.160, 0.985, 0.640, "Margen estático:\nal despegue o\nsin propelente", "Y el margen estático, al despegue o sin propelente, con una barra que dice si cae en la zona inestable, marginal o estable."),
            (0.017, 0.940, 0.160, 0.987, "Ejecutar simulación", "El botón naranja, siempre a la vista, corre la simulación. Mientras tanto, la ventana sigue respondiendo."),
        ], previa=p)
        p = self.pestana(CAP + "5_resultados.png", "5 · Resultados", [
            (0.012, 0.115, 0.988, 0.225, "Cifras del vuelo", "En Resultados, arriba, las cifras del vuelo: apogeo, velocidad máxima, salida del riel e impacto."),
            (0.017, 0.240, 0.983, 0.298, "Control de tiempo:\narrastrar o reproducir", "En medio, un control de tiempo. Se puede arrastrar, o reproducir el vuelo a una, cinco o veinte veces la velocidad real."),
            (0.017, 0.310, 0.983, 0.913, "Seis gráficas con\nun cursor común", "Y seis gráficas con un cursor común, que también se mueve al pasar el ratón. Un doble clic abre cualquiera en grande."),
        ], previa=p)
        p = self.pestana("docs/images/propulsion-pestana-mapa.png", "6 · Mapa", [
            (0.017, 0.160, 0.636, 0.906, "Trayectoria simulada\ny trayectoria GPS", "El Mapa dibuja la trayectoria sobre el terreno, con el lanzamiento, el apogeo y el impacto. Si se lanza desde el sitio "
                                                                                    "del vuelo real, aparece también la trayectoria que midió el GPS."),
            (0.640, 0.160, 0.985, 0.700, "Coordenadas,\nlistas para copiar", "A la derecha, las coordenadas del impacto, listas para copiar."),
        ], previa=p)
        p = self.pestana(CAP + "7_cargas.png", "7 · Cargas", [
            (0.017, 0.310, 0.983, 0.913, "Compresión, cortante\ny momento", "Y Cargas muestra la compresión, el cortante y el momento a lo largo del cohete."),
            (0.012, 0.115, 0.988, 0.225, "Veredicto: verde si\ncumple, rojo si no", "Arriba, el veredicto. El pandeo del fuselaje en verde, porque cumple. El flameo de las aletas en rojo, porque no."),
        ], previa=p)

        claro = self.colocar("articulo_boletin/figuras/interfaz/1_cohete.png")
        nota = parrafo(["Modo oscuro y modo claro.", "La configuración completa", "se guarda y se carga", "como JSON."], tam=17, sep=0.1)
        nota.move_to([3.72, 1.5, 0], aligned_edge=UL)
        with self.voz("Hay modo oscuro y modo claro. Y la configuración completa se guarda y se carga como un archivo JSON."):
            self.play(FadeOut(p[1]), FadeOut(p[2]), FadeIn(claro), FadeIn(nota), run_time=1.0)
            self.remove(p[0])
        self.limpiar()

        # --- Cómo está hecha y por qué
        ventana = caja_texto("Ventana\npestañas y controles", tam=19, borde=ACENTO, margen=0.28)
        variables = caja_texto("App.vars\nun valor por parámetro", tam=19, borde=AMARILLO, margen=0.28)
        backend = caja_texto("backend.py\nsin tkinter", tam=19, borde=AZUL, margen=0.28)
        paquetes = caja_texto("Paquetes\nfísica e integradores", tam=19, borde=VERDE, margen=0.28)
        fila = VGroup(ventana, variables, backend, paquetes).arrange(RIGHT, buff=0.85)
        caber(fila, 13.0).move_to(UP * 1.6)
        f1 = flecha(ventana.get_right(), variables.get_left(), color=TENUE)
        f2 = flecha(variables.get_right(), backend.get_left(), color=TENUE)
        f3 = flecha(backend.get_right(), paquetes.get_left(), color=TENUE)
        with self.voz("¿Cómo está hecha por dentro, y por qué? La ventana solo junta valores y dibuja resultados. Todo el cálculo está en "
                      "un módulo aparte, el backend, que no usa tkinter."):
            self.play(FadeIn(ventana), run_time=0.6)
            self.wait(3.0)
            self.play(FadeIn(variables), GrowArrow(f1), run_time=0.7)
            self.wait(1.0)
            self.play(FadeIn(backend), GrowArrow(f2), FadeIn(paquetes), GrowArrow(f3), run_time=1.0)
        cod = codigo("from Simulador.GUI import backend\n"
                     "\n"
                     "params = dict(backend.PARAMS_XITLE, integrator=\"LSODA\", wind_seed=1)\n"
                     "df, resumen = backend.ejecutar_simulacion(params, backend.RUTAS_XITLE)\n"
                     "print(resumen[\"apogeo\"], resumen[\"lat_impacto\"], resumen[\"lon_impacto\"])", tam=17)
        caber(cod, 12.0).move_to(DOWN * 1.3)
        with self.voz("Por eso se puede probar y usar desde un script, sin abrir ninguna ventana. Las pruebas automáticas y los experimentos "
                      "del artículo entran por ahí."):
            self.play(backend.animate.scale(1.1), rate_func=there_and_back, run_time=1.0)
            self.play(FadeIn(cod, shift=UP * 0.2), run_time=0.8)

        razones = [
            ("Los valores viven en un solo lugar", ["Están en App.vars, no en los controles.", "Cambiar de modo reconstruye la ventana", "sin perder nada de lo escrito."], AMARILLO,
             "Los valores viven en un solo diccionario de variables, no en los controles. Por eso cambiar de modo reconstruye toda la ventana "
             "sin perder nada de lo escrito."),
            ("Espera de 300 ms", ["Tras la última tecla, recalcula", "la estabilidad: un cálculo", "por número, no uno por tecla."], ACENTO,
             "Al escribir, la ventana espera trescientos milisegundos después de la última tecla, y entonces recalcula: "
             "un cálculo por número, no uno por tecla."),
            ("Simulación en otro proceso", ["Llamar al simulador desde un hilo", "de la interfaz no es seguro con Tk.", "La ventana pregunta cada 200 ms."], AZUL,
             "La simulación corre en un proceso aparte, porque llamar al simulador desde un hilo de la interfaz no es seguro con Tk. "
             "La ventana pregunta cada doscientos milisegundos si ya terminó, y mientras tanto sigue respondiendo."),
            ("Ejecutable en carpeta", ["Cada simulación lanza un proceso.", "Un archivo único se desempacaría", "cada vez."], VERDE,
             "Y el ejecutable es una carpeta y no un solo archivo, por la misma razón: cada simulación lanza un proceso, "
             "y un archivo único se desempacaría cada vez."),
        ]
        tarjetas = VGroup(*[tarjeta(t, lineas, ancho=3.2, tam=19, tam_titulo=18, color=col) for t, lineas, col, _ in razones])
        caber(tarjetas.arrange_in_grid(rows=2, cols=2, buff=0.25, cell_alignment=UL), 13.0, 4.2).move_to(DOWN * 1.55)
        self.play(FadeOut(cod), run_time=0.4)
        for tj, (_, _, _, frase) in zip(tarjetas, razones):
            with self.voz(frase):
                self.play(FadeIn(tj, shift=UP * 0.2), run_time=0.8)
        self.limpiar()
