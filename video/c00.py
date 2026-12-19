from comun import *


class C00(Escena):
    """Apertura."""

    def escena(self):
        logo = imagen("Simulador/GUI/propulsion/recursos/logo.png", ancho=4.2).shift(UP * 2.2)
        titulo = Tit("Simulador de vuelo de cohetes", tam=46)
        sub = T("Tres grados de libertad  ·  Propulsión UNAM", tam=28, color=ACENTO)
        VGroup(titulo, sub).arrange(DOWN, buff=0.35).shift(UP * 0.2)
        c = cohete(largo=9.0, exageracion=2.6).shift(DOWN * 2.2 + RIGHT * 0.9)

        with self.voz("Este video explica, de principio a fin, el simulador de vuelo de cohetes de Propulsión UNAM: "
                      "qué hace, cómo lo hace y por qué está hecho así."):
            self.play(FadeIn(logo, shift=DOWN * 0.2), run_time=0.8)
            self.play(Write(titulo), run_time=1.4)
            self.play(FadeIn(sub, shift=UP * 0.15), Create(c), run_time=1.6)

        autora = parrafo(["Natalia Edith Mejia Bautista",
                          "Tesis de licenciatura en Matemáticas  ·  Facultad de Ciencias, UNAM",
                          "«Simulación numérica de la dinámica de un cohete híbrido»"], tam=24, sep=0.2)
        autora[0].set_color(TEXTO).scale(1.15, about_edge=LEFT)
        autora[2].set_color(TENUE)
        autora.arrange(DOWN, buff=0.22).move_to(DOWN * 0.1)
        with self.voz("Lo escribí como parte de mi tesis de licenciatura en Matemáticas, en la Facultad de Ciencias de la UNAM, "
                      "trabajando con el equipo Propulsión UNAM de la Facultad de Ingeniería."):
            self.play(FadeOut(titulo), FadeOut(sub), run_time=0.5)
            self.play(FadeIn(autora, shift=UP * 0.2), run_time=1.0)

        partes = ["El problema y el porqué", "Qué hace y cómo está organizado", "El cohete, pieza por pieza",
                  "El motor y la masa", "La atmósfera y el viento", "Las ecuaciones de movimiento",
                  "Los métodos numéricos", "Un vuelo completo", "Qué se genera", "Cargas y resistencia",
                  "La interfaz gráfica", "¿Se puede confiar?", "Por qué así, y sus límites", "Cómo usarlo"]
        celdas = VGroup()
        for i, nombre in enumerate(partes, start=1):
            n = Tit(f"{i:02d}", tam=22, color=ACENTO)
            t = T(nombre, tam=22, color=TEXTO_2)
            celdas.add(VGroup(n, t).arrange(RIGHT, buff=0.25))
        izq = VGroup(*celdas[:7]).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        der = VGroup(*celdas[7:]).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
        indice = VGroup(izq, der).arrange(RIGHT, buff=1.4, aligned_edge=UP).move_to(DOWN * 0.3)
        cab = Tit("El recorrido", tam=30).to_edge(UP, buff=0.7)
        with self.voz("El recorrido tiene catorce partes. Primero, el problema y el cohete. Después, las ecuaciones "
                      "y los métodos numéricos que las resuelven. Luego, lo que el programa produce y cómo se usa su interfaz. "
                      "Y al final, qué tanto se puede confiar en el resultado."):
            self.play(FadeOut(autora), FadeOut(c), logo.animate.scale(0.45).to_corner(UR, buff=0.4), run_time=0.8)
            self.play(FadeIn(cab), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(x, shift=RIGHT * 0.2) for x in celdas], lag_ratio=0.12), run_time=5.0)
            resalte = SurroundingRectangle(VGroup(*celdas[0:3]), color=ACENTO, buff=0.15, stroke_width=2, corner_radius=0.08)
            self.play(Create(resalte), run_time=0.6)
            for grupo in (celdas[3:7], celdas[7:11], celdas[11:14]):
                self.wait(1.6)
                self.play(Transform(resalte, SurroundingRectangle(VGroup(*grupo), color=ACENTO, buff=0.15, stroke_width=2,
                                                                  corner_radius=0.08)), run_time=0.6)
        self.limpiar(t=0.6)
