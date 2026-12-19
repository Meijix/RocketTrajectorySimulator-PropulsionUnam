from comun import *


class K00(EscenaCodigo):
    """Apertura del recorrido por el código."""

    def escena(self):
        logo = imagen("Simulador/GUI/propulsion/recursos/logo.png", ancho=3.4).to_edge(UP, buff=0.8)
        titulo = Tit("El código por dentro", tam=50)
        sub = T("Simulador de vuelo de cohetes  ·  función por función", tam=26, color=ACENTO)
        VGroup(titulo, sub).arrange(DOWN, buff=0.35).move_to(UP * 0.5)
        with self.voz("Este video recorre el código del simulador de vuelo de cohetes de Propulsión UNAM por dentro: "
                      "qué función hace qué, cómo lo hace y por qué está escrita así."):
            self.play(FadeIn(logo), run_time=0.7)
            self.play(Write(titulo), run_time=1.3)
            self.play(FadeIn(sub, shift=UP * 0.15), run_time=0.7)

        muestra = fragmento("Paquetes/PaqueteFisica/vuelo.py", "def calc_empuje", "return Tvec", tam=16)
        caber(muestra, 8.5).move_to(DOWN * 2.0)
        with self.voz("Todo el código que aparece en pantalla es el real: se lee de los archivos del repositorio, "
                      "con sus números de línea. Solo se omiten los comentarios y las líneas en blanco."):
            self.play(FadeIn(muestra, shift=UP * 0.2), run_time=0.8)
            self.wait(2.5)
            self.play(FadeIn(franja(muestra, "zbhat", "Tvec = Tmag")), run_time=0.6)
        self.limpiar()

        partes = [("La biblioteca", AZUL, ["Los módulos y cómo se conectan", "Componentes y cohete", "Atmósfera y viento",
                                           "La función de derivadas", "Los integradores", "El ciclo de simulación",
                                           "Cómo se guardan los datos", "Cargas y resistencia"]),
                  ("La interfaz", ACENTO, ["El backend", "La ventana principal", "Formularios, gráficas y mapa",
                                           "Pruebas y ejecutable", "Una simulación, de principio a fin"])]
        columnas, n = VGroup(), 1
        for nombre, color, temas in partes:
            filas = VGroup()
            for t in temas:
                filas.add(VGroup(Tit(f"{n:02d}", tam=20, color=color), T(t, tam=21, color=TEXTO_2)).arrange(RIGHT, buff=0.25))
                n += 1
            filas.arrange(DOWN, aligned_edge=LEFT, buff=0.26)
            columnas.add(VGroup(Tit(nombre, tam=26, color=color), filas).arrange(DOWN, aligned_edge=LEFT, buff=0.4))
        columnas.arrange(RIGHT, buff=1.3, aligned_edge=UP).move_to(DOWN * 0.3)
        with self.voz("Tiene dos partes. La primera es la biblioteca: la física, los integradores y la forma en que se guardan los "
                      "resultados. La segunda es la interfaz gráfica: cómo junta los datos, cómo lanza la simulación y cómo dibuja."):
            self.play(FadeIn(columnas[0][0]), LaggedStart(*[FadeIn(f, shift=RIGHT * 0.15) for f in columnas[0][1]], lag_ratio=0.2), run_time=3.0)
            self.wait(3.0)
            self.play(FadeIn(columnas[1][0]), LaggedStart(*[FadeIn(f, shift=RIGHT * 0.15) for f in columnas[1][1]], lag_ratio=0.2), run_time=2.5)
        with self.voz("El hilo conductor es una sola simulación: la vamos a seguir desde que se arma el cohete hasta que la ventana "
                      "dibuja las gráficas."):
            self.play(Indicate(columnas[1][1][-1][1], color=ACENTO, scale_factor=1.06), run_time=1.5)
        self.limpiar(t=0.6)
