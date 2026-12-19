from comun import *


def modulo(nombre, detalle, color, ancho=2.9):
    n = Mono(nombre, tam=16, color=color)
    d = T(detalle, tam=13, color=TENUE)
    contenido = VGroup(n, d).arrange(DOWN, buff=0.07)
    caja = panel(max(ancho, contenido.width + 0.3), contenido.height + 0.26, borde=color)
    contenido.move_to(caja)
    return VGroup(caja, contenido)


def une(a, b, color=APAGADO, lado_a=DOWN, lado_b=UP):
    """Flecha de `a` a `b`: a importa a b."""
    return Arrow(a.get_edge_center(lado_a), b.get_edge_center(lado_b), color=color, stroke_width=2, buff=0.06, tip_length=0.13,
                 max_tip_length_to_length_ratio=0.5, max_stroke_width_to_length_ratio=20)


class K01(EscenaCodigo):
    numero, nombre = "01", "Los módulos y cómo se conectan"

    def escena(self):
        # --- Biblioteca
        componentes = modulo("componentes.py", "Cono, Cilindro, Aletas, Boattail", AZUL)
        cohete = modulo("cohete.py", "Cohete, Parachute", AZUL)
        atmosfera = modulo("atmosfera.py", "atmosfera", AZUL, 2.2)
        viento = modulo("viento.py", "Viento", AZUL, 2.0)
        riel = modulo("riel.py", "Torrelanzamiento", AZUL, 2.2)
        vuelo = modulo("vuelo.py", "Vuelo: ecuaciones y ciclo", ACENTO, 3.2)
        integradores = modulo("integradores.py", "Euler, RK2, RK4, RKF45", VERDE)
        metodos = modulo("metodos.py", "catálogo y resolver", VERDE, 2.6)
        cargas = modulo("cargas.py", "compresión, cortante, momento", ROJO)
        resistencia = modulo("resistencia.py", "pandeo y flameo", ROJO, 2.6)
        funciones = modulo("utils/funciones.py", "constantes, gravedad, guardar", TENUE)
        geografia = modulo("utils/geografia.py", "x, y → latitud, longitud", TENUE)

        fila1 = VGroup(componentes, cohete, atmosfera, viento, riel).arrange(RIGHT, buff=0.3)
        fila2 = VGroup(integradores, vuelo, funciones).arrange(RIGHT, buff=0.9)
        fila3 = VGroup(metodos, cargas, resistencia, geografia).arrange(RIGHT, buff=0.45)
        mapa = VGroup(fila1, fila2, fila3).arrange(DOWN, buff=1.0)
        caber(mapa, 13.3).move_to(DOWN * 0.55)
        titulo = Tit("Paquetes/  ·  la biblioteca", tam=24, color=AZUL).to_edge(UP, buff=0.85).to_edge(LEFT, buff=0.4)

        f_comp = une(cohete, componentes, lado_a=LEFT, lado_b=RIGHT)
        f_v = VGroup(*[une(vuelo, m, lado_a=UP, lado_b=DOWN) for m in (cohete, atmosfera, viento, riel)])
        f_int = une(vuelo, integradores, lado_a=LEFT, lado_b=RIGHT)
        f_fun = une(vuelo, funciones, lado_a=RIGHT, lado_b=LEFT)
        f_met = une(metodos, integradores, lado_a=UP, lado_b=DOWN)
        f_car = une(cargas, vuelo, lado_a=UP, lado_b=DOWN)
        f_res = une(resistencia, cargas, lado_a=LEFT, lado_b=RIGHT)

        with self.voz("Empecemos por el mapa. La biblioteca está en la carpeta Paquetes, y su centro es la física. "
                      "Un cohete se arma con componentes: la clase Cohete recibe un diccionario de piezas y las suma."):
            self.play(FadeIn(titulo), run_time=0.5)
            self.wait(3.5)
            self.play(FadeIn(componentes), FadeIn(cohete), run_time=0.8)
            self.play(GrowArrow(f_comp), run_time=0.6)
        with self.voz("Alrededor están el entorno y la plataforma: la atmósfera, el viento y el riel. Son clases independientes; "
                      "ninguna sabe de las otras."):
            self.play(LaggedStart(FadeIn(atmosfera), FadeIn(viento), FadeIn(riel), lag_ratio=0.4), run_time=2.0)
        with self.voz("Quien las junta es la clase Vuelo. Recibe un cohete, una atmósfera y un viento, contiene las ecuaciones de "
                      "movimiento y el ciclo de simulación, y usa los integradores."):
            self.play(FadeIn(vuelo), run_time=0.6)
            self.play(LaggedStart(*[GrowArrow(f) for f in f_v], lag_ratio=0.2), run_time=1.5)
            self.wait(3.0)
            self.play(FadeIn(integradores), GrowArrow(f_int), FadeIn(funciones), GrowArrow(f_fun), run_time=1.0)
        with self.voz("Los integradores propios están en un archivo, y el catálogo de los nueve métodos en otro. "
                      "Las cargas estructurales trabajan sobre un vuelo ya simulado, y la comprobación de resistencia, sobre esas cargas."):
            self.play(FadeIn(metodos), GrowArrow(f_met), run_time=0.8)
            self.wait(3.5)
            self.play(FadeIn(cargas), GrowArrow(f_car), run_time=0.8)
            self.play(FadeIn(resistencia), GrowArrow(f_res), FadeIn(geografia), run_time=0.8)
        nota = T("Una flecha de A a B significa: A importa a B.", tam=17, color=TENUE).to_edge(DOWN, buff=0.2)
        with self.voz("Las flechas van en un solo sentido. La física no importa nada de la interfaz, y por eso se puede usar sola."):
            self.play(FadeIn(nota), run_time=0.5)
        self.limpiar()

        # --- Lo que usa la biblioteca
        lib = modulo("Paquetes/", "la biblioteca", AZUL, 3.0)
        xitle = modulo("src/XitleFile.py", "define al Xitle II", ACENTO, 3.0)
        cond = modulo("src/condiciones_init.py", "riel, sitio, viento, integrador", ACENTO, 3.4)
        dia = modulo("src/dia_de_vuelo.py", "condiciones del 22-jun-2024", ACENTO, 3.2)
        scripts = modulo("src/VueloLibre.py", "corre y guarda CSV y JSON", ACENTO, 3.2)
        backend = modulo("GUI/backend.py", "formularios → objetos → resultados", VERDE, 3.6)
        app = modulo("GUI/propulsion/app.py", "ventana principal", AMARILLO, 3.0)
        pest = modulo("GUI/propulsion/pestana_*.py", "una pestaña por archivo", AMARILLO, 3.4)
        pruebas = modulo("tests/", "169 pruebas", TENUE, 2.2)
        articulo = modulo("articulo_boletin/", "experimentos", TENUE, 2.6)

        lib.move_to(UP * 1.9)
        izq = VGroup(xitle, cond, dia).arrange(DOWN, buff=0.3)
        izq.move_to(LEFT * 4.6 + DOWN * 0.6)
        scripts.next_to(izq, DOWN, buff=0.5)
        backend.move_to(RIGHT * 0.9 + DOWN * 0.1)
        VGroup(app, pest).arrange(DOWN, buff=0.4).move_to(RIGHT * 4.9 + DOWN * 1.6)
        VGroup(pruebas, articulo).arrange(RIGHT, buff=0.3).move_to(RIGHT * 0.9 + DOWN * 2.6)
        titulo = Tit("Simulador/  ·  lo que usa la biblioteca", tam=24, color=ACENTO).to_edge(UP, buff=0.85).to_edge(LEFT, buff=0.4)

        with self.voz("La carpeta Simulador es todo lo que usa esa biblioteca. Hay dos caminos para llegar a ella. El primero son los "
                      "scripts: un archivo define al Xitle II pieza por pieza, otro fija las condiciones del lanzamiento, y un tercero "
                      "corre el vuelo y guarda los resultados."):
            self.play(FadeIn(titulo), FadeIn(lib), run_time=0.7)
            self.wait(4.0)
            self.play(LaggedStart(FadeIn(xitle), FadeIn(cond), FadeIn(dia), lag_ratio=0.5), run_time=3.0)
            self.play(FadeIn(scripts), GrowArrow(une(scripts, izq, lado_a=UP, lado_b=DOWN)), run_time=0.8)
            self.play(GrowArrow(une(izq, lib, lado_a=UP, lado_b=LEFT)), run_time=0.6)
        with self.voz("El segundo camino es la interfaz. Entre la ventana y la biblioteca hay un solo módulo, el backend: convierte lo "
                      "que hay en los formularios en objetos del simulador, corre el vuelo y devuelve tablas."):
            self.play(FadeIn(backend), run_time=0.6)
            self.play(GrowArrow(une(backend, lib, lado_a=UP, lado_b=DOWN)), run_time=0.6)
            self.wait(3.0)
            self.play(FadeIn(app), FadeIn(pest), run_time=0.6)
            self.play(GrowArrow(une(app, backend, lado_a=LEFT, lado_b=RIGHT)), GrowArrow(une(pest, app, lado_a=UP, lado_b=DOWN)), run_time=0.6)
        with self.voz("Las pruebas y los experimentos del artículo entran por ese mismo backend. Así ejercitan exactamente el mismo "
                      "camino que la ventana."):
            self.play(FadeIn(pruebas), FadeIn(articulo), run_time=0.6)
            self.play(GrowArrow(une(pruebas, backend, lado_a=UP, lado_b=DOWN)), run_time=0.6)
        self.limpiar()
