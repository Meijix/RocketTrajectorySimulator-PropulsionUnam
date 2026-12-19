from comun import *


class C14(Escena):
    numero, nombre = "14", "Cómo usarlo"

    def escena(self):
        inst = codigo("git clone https://github.com/Meijix/RocketTrajectorySimulator-PropulsionUnam.git\n"
                      "cd RocketTrajectorySimulator-PropulsionUnam\n"
                      "python -m venv venv\n"
                      "source venv/bin/activate\n"
                      "pip install -r requirements.txt", tam=18)
        caber(inst, 12.6).move_to(UP * 0.5)
        req = T("Python 3 con tkinter · numpy, scipy, pandas, matplotlib, customtkinter", tam=18, color=TENUE).next_to(inst, DOWN, buff=0.4)
        with self.voz("Para usarlo se clona el repositorio, se crea un entorno de Python y se instalan las dependencias."):
            self.play(FadeIn(inst, shift=UP * 0.2), run_time=0.8)
            self.play(FadeIn(req), run_time=0.6)
        self.limpiar()

        usos = [("La interfaz", "python -m Simulador.GUI.PropulsionGUI", ACENTO),
                ("Un vuelo sin interfaz", "python -m Simulador.src.VueloLibre\npython -m Simulador.src.VueloParacaidas", AZUL),
                ("Comparar los integradores", "python -m Simulador.Visualizacion.compare_integ", VERDE),
                ("Cargas estructurales", "python -m Simulador.Resultados.cargas_estructurales", ROJO),
                ("Las pruebas", "python -m pytest tests", MORADO)]
        filas = VGroup()
        for nombre, comando, color in usos:
            n = T(nombre, tam=20, color=color, negrita=True)
            c = VGroup(*[Mono(l, tam=18) for l in comando.split("\n")]).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
            n.move_to(ORIGIN, aligned_edge=LEFT)
            c.move_to(RIGHT * 4.4, aligned_edge=LEFT)
            filas.add(VGroup(n, c))
        filas.arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        caber(filas, 12.6).move_to(DOWN * 0.4)
        with self.voz("La interfaz se abre con un comando. Un vuelo sin interfaz, con otro. Hay comandos para comparar los integradores "
                      "y para calcular las cargas. Y las pruebas se corren con pytest. Todo, desde la carpeta raíz del repositorio."):
            self.play(LaggedStart(*[FadeIn(f, shift=RIGHT * 0.15) for f in filas], lag_ratio=0.9), run_time=9.0)
        self.limpiar()

        docs = VGroup(*[tarjeta(t, lineas, ancho=3.9, tam=18, color=col) for t, lineas, col in
                        [("README.md", ["Qué hace, cómo lo hace", "y por qué. Instalación, uso", "y comparación con el vuelo."], ACENTO),
                         ("docs/", ["Una página por sección", "del código: física, integradores,", "interfaz, datos, pruebas."], AZUL),
                         ("Reporte de diseño", ["Lo que el simulador dice", "del Xitle II y de su vuelo,", "en PDF."], VERDE)]])
        caber(docs.arrange(RIGHT, buff=0.3, aligned_edge=UP), 13.0).move_to(DOWN * 0.2)
        with self.voz("La documentación está en tres lugares. El README, que explica qué hace, cómo y por qué. La carpeta docs, con una "
                      "página por sección del código. Y el reporte de diseño del Xitle II."):
            self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.2) for x in docs], lag_ratio=0.9), run_time=8.0)
        self.limpiar(t=0.6)
        if self.cabecera is not None:
            self.play(FadeOut(self.cabecera), run_time=0.3)
            self.cabecera = None

        # --- Créditos
        logo = imagen("Simulador/GUI/propulsion/recursos/logo.png", ancho=3.6).to_edge(UP, buff=0.7)
        cred = VGroup(
            VGroup(T("Autora", tam=17, color=TENUE), T("Natalia Edith Mejia Bautista", tam=26, negrita=True)).arrange(DOWN, buff=0.1),
            VGroup(T("Asesores de tesis", tam=17, color=TENUE), T("Dra. Ursula X. Iturrarán Viveros", tam=22),
                   T("Dr. Juan Claudio Toledo Roy", tam=22)).arrange(DOWN, buff=0.1),
            VGroup(T("Cohete, pruebas del motor y datos del vuelo", tam=17, color=TENUE), T("Propulsión UNAM", tam=22)).arrange(DOWN, buff=0.1),
        ).arrange(DOWN, buff=0.45).move_to(DOWN * 0.5)
        with self.voz("El simulador es parte de mi tesis, dirigida por la doctora Ursula Iturrarán Viveros y el doctor Juan Claudio "
                      "Toledo Roy. El cohete, las pruebas del motor y los datos del vuelo son de Propulsión UNAM."):
            self.play(FadeIn(logo), run_time=0.8)
            self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in cred], lag_ratio=0.8), run_time=5.0)
        url = Mono("github.com/Meijix/RocketTrajectorySimulator-PropulsionUnam", tam=20, color=ACENTO)
        lic = T("Código abierto · licencia MIT", tam=20, color=TENUE)
        fin = VGroup(url, lic).arrange(DOWN, buff=0.3).to_edge(DOWN, buff=0.6)
        with self.voz("El código es abierto, con licencia MIT, y está en GitHub. Gracias por ver."):
            self.play(cred.animate.shift(UP * 0.25), FadeIn(fin, shift=UP * 0.15), run_time=1.0)
        self.wait(2.0)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.2)
