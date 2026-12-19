from comun import *

BACK = "Simulador/GUI/backend.py"


class K10(EscenaCodigo):
    numero, nombre = "10", "El backend de la interfaz"

    def escena(self):
        izq = caja_texto("Formularios\ntexto y números", tam=20, borde=AMARILLO, margen=0.3)
        centro = caja_texto("backend.py\nsin tkinter", tam=22, borde=VERDE, margen=0.35, negrita=True)
        der = caja_texto("Paquetes\nCohete, Vuelo, cargas", tam=20, borde=AZUL, margen=0.3)
        fila = VGroup(izq, centro, der).arrange(RIGHT, buff=1.6).move_to(UP * 0.6)
        ida = VGroup(flecha(izq.get_right() + UP * 0.2, centro.get_left() + UP * 0.2, color=TENUE), flecha(centro.get_right() + UP * 0.2, der.get_left() + UP * 0.2, color=TENUE))
        vuelta = VGroup(flecha(der.get_left() + DOWN * 0.2, centro.get_right() + DOWN * 0.2, color=ACENTO), flecha(centro.get_left() + DOWN * 0.2, izq.get_right() + DOWN * 0.2, color=ACENTO))
        t_ida = Mono("params: dict", tam=16, color=TENUE).next_to(ida[0], UP, buff=0.1)
        t_vuelta = Mono("df, resumen", tam=16, color=ACENTO).next_to(vuelta[1], DOWN, buff=0.1)
        with self.voz("Pasamos a la interfaz, y empezamos por lo que no se ve: el backend. Es un módulo sin ventanas. Recibe un diccionario "
                      "de parámetros, construye los objetos de la biblioteca, corre el vuelo y devuelve una tabla y un resumen."):
            self.play(FadeIn(centro), run_time=0.7)
            self.wait(3.5)
            self.play(FadeIn(izq), GrowArrow(ida[0]), FadeIn(t_ida), run_time=0.8)
            self.play(FadeIn(der), GrowArrow(ida[1]), run_time=0.8)
            self.wait(1.5)
            self.play(GrowArrow(vuelta[0]), GrowArrow(vuelta[1]), FadeIn(t_vuelta), run_time=1.0)
        self.limpiar()

        self.lamina("PARAMS_XITLE: un diccionario plano", BACK, 61, 75, [
            (63, 64, "Una clave por campo: prefijo de la pieza y sufijo de la cantidad",
             "Todos los parámetros están en un solo diccionario plano. Cada clave tiene un prefijo, que dice la pieza, y un sufijo, "
             "que dice la cantidad: nose len, coples mass, y así."),
            (66, 67, "También hay textos: el material de cada tramo",
             "No todos son números. El material de cada tramo es un texto."),
            (68, 75, "Los valores por omisión son el Xitle II",
             "Y los valores por omisión son los del Xitle II. Por eso la ventana abre lista para simular."),
        ], ancla="PARAMS_XITLE = {", comentarios=False)

        self.lamina("_num: leer un número", BACK, 113, 119, [
            (115, 115, "Si falta, se usa el valor del Xitle II",
             "Todos los parámetros numéricos se leen con esta función. Si el parámetro falta en el diccionario, toma el valor por omisión."),
            (116, 119, "Si no es un número, un error que dice qué campo",
             "Y si lo que hay no se puede convertir a número, lanza un error que nombra el campo. Ese mensaje es el que la ventana "
             "muestra en la barra de abajo."),
        ], ancla="def _num")

        self.lamina("validar_parametros: antes de construir nada", BACK, 200, 222, [
            (202, 207, "Longitudes, diámetros y pasos: mayores que cero",
             "Antes de construir el cohete se validan los parámetros. Hay una lista de los que deben ser positivos, y un ciclo que los revisa."),
            (208, 211, "Ninguna masa negativa",
             "Las masas no pueden ser negativas: se buscan por el sufijo de la clave."),
            (213, 217, "El hueco de un tubo no puede ser más ancho que el tubo",
             "El diámetro interior de cada tubo tiene que ser menor que el exterior."),
            (218, 222, "Al menos tres aletas; elevación entre 0° y 90°",
             "Y hay reglas sueltas: al menos tres aletas, y un riel con elevación entre cero y noventa grados. Cada falla es un mensaje "
             "en español, no una traza de error."),
        ], ancla="def validar_parametros")

        self.lamina("construir_cohete: del diccionario a los objetos", BACK, 258, 281, [
            (260, 262, "Valida, comprueba las tablas y define un atajo para leer números",
             "Esta función traduce el diccionario a objetos. Valida, comprueba que existan las tres tablas y define un atajo, ene, "
             "para leer números."),
            (266, 267, "La nariz: un Cono",
             "Crea la nariz como un Cono."),
            (271, 275, "Los seis tubos, con una tabla de prefijos",
             "Los seis tubos del fuselaje se crean en un ciclo sobre una tabla de prefijos: el mismo código sirve para los seis."),
            (277, 281, "Las piezas internas; con masa cero, no se incluyen",
             "Las piezas internas, igual. Y una pieza interna con masa cero se salta: así funciona el campo de la masa inerte del motor, "
             "que en el Xitle II vale cero."),
        ], ancla="def construir_cohete")

        self.lamina("construir_cohete: propelentes, aletas y el objeto", BACK, 283, 297, [
            (283, 286, "Oxidante y grano: las claves que el Cohete espera",
             "El oxidante y el grano entran con esos nombres exactos, porque la clase Cohete los busca así para cambiar su masa."),
            (287, 293, "Aletas y boattail",
             "Luego las aletas y el boattail."),
            (295, 297, "El mismo constructor que usan los scripts",
             "Y se llama al mismo constructor de Cohete que usan los scripts. La interfaz no tiene una física aparte."),
        ], ancla="componentes[\"oxidante\"]")

        self.lamina("analizar_estabilidad: lo que se recalcula al escribir", BACK, 300, 320, [
            (302, 306, "Construye el cohete y define el margen",
             "Esta es la función que se ejecuta cada vez que se cambia un campo. Construye el cohete y define el margen estático."),
            (308, 312, "Masas en t = 0 y una fila por componente",
             "Pone las masas del instante cero y arma una fila por componente: nombre, masa, centro de gravedad y, si lo tiene, "
             "centro de presión."),
            (318, 319, "Y el cohete sin propelente",
             "Después avanza la masa hasta un segundo después del fin del quemado y repite la cuenta: es el cohete sin propelente."),
        ], ancla="def analizar_estabilidad")

        self.lamina("ejecutar_simulacion: armar y volar", BACK, 332, 356, [
            (333, 334, "Riel y cohete",
             "Y esta es la función grande. Crea el riel y construye el cohete."),
            (336, 344, "Según la recuperación: sin paracaídas, drogue, o drogue y principal",
             "Según el modo de recuperación elegido agrega el drogue, o el drogue y el principal, con su área calculada a partir del diámetro."),
            (346, 347, "Viento, atmósfera y el objeto Vuelo",
             "Crea el viento y la atmósfera, y con los tres arma el objeto Vuelo."),
            (349, 356, "Estado inicial en reposo, con el ángulo del riel; y simular_vuelo",
             "El estado inicial es reposo en el origen, con el ángulo del riel. Y llama a simular vuelo, la función que vimos, "
             "desempacando sus diecinueve listas."),
        ], ancla="avisar(\"Construyendo el cohete...\")", quitar=(353,))

        self.lamina("ejecutar_simulacion: cargas, resistencia y mapa", BACK, 440, 471, [
            (441, 441, "La envolvente de cargas",
             "Después de armar la tabla y el resumen, calcula la envolvente de cargas con la ráfaga de diseño."),
            (445, 452, "La comprobación de resistencia; si falla, no tumba la simulación",
             "La comprobación de resistencia va dentro de un try. Si algo falla ahí, el resultado queda vacío, pero la simulación "
             "no se pierde."),
            (455, 459, "El vuelo real, solo si se lanza desde el mismo sitio",
             "La trayectoria GPS del vuelo real se añade solo si el sitio de lanzamiento está a menos de un kilómetro del real."),
            (461, 471, "El mapa de fondo, si se pidió; y devuelve la tabla y el resumen",
             "Si se pidió, descarga el mapa de fondo. Y devuelve dos cosas: la tabla y el resumen."),
        ], ancla="avisar(\"Calculando las cargas", quitar=(451, 463, 470))
