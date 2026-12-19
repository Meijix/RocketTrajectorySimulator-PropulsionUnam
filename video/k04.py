from comun import *

ATM = "Paquetes/PaqueteFisica/atmosfera.py"
VIE = "Paquetes/PaqueteFisica/viento.py"


class K04(EscenaCodigo):
    numero, nombre = "04", "Atmósfera y viento"

    def escena(self):
        self.lamina("atmosfera: las capas y el sitio", ATM, 43, 68, [
            (43, 52, "Ocho capas: altura base, presión, temperatura y gradiente de cada una",
             "La atmósfera estándar es una tabla de ocho capas. Para cada una: la altura a la que empieza, su presión, su temperatura "
             "y cuánto cambia la temperatura por metro."),
            (58, 61, "Altitud del sitio y desviación de temperatura. h_max: hasta dónde hay atmósfera",
             "El constructor guarda la altitud del sitio y la desviación de temperatura del día. Y calcula h max: la altura, "
             "medida desde el sitio, hasta la que la atmósfera está definida."),
            (64, 68, "Presión de referencia: la medida en el sitio, o la estándar a esa altitud",
             "La presión de referencia es la del sitio. Si no se dio una medida, se calcula la estándar a esa altitud, "
             "integrando desde el nivel del mar."),
        ], ancla="self.capas = {", quitar=(55,))

        self.lamina("_presion_desde: el equilibrio hidrostático, capa por capa", ATM, 86, 106, [
            (89, 94, "Avanza de la altura conocida a la pedida, una capa a la vez",
             "Esta función integra el equilibrio hidrostático. Parte de una altura con presión conocida y avanza hacia la altura "
             "pedida, hacia arriba o hacia abajo, deteniéndose en el límite de cada capa."),
            (99, 104, "Capa isoterma: exponencial. Con gradiente: una potencia",
             "En cada tramo usa una de dos fórmulas. Si la capa es isoterma, la presión cae de forma exponencial. "
             "Si tiene gradiente de temperatura, cae como una potencia del cociente de temperaturas."),
        ], ancla="def _presion_desde")

        self.lamina("calc_propiedades: lo que pide el vuelo", ATM, 115, 125, [
            (117, 118, "z se mide desde el sitio: se suma su altitud y se pasa a altura geopotencial",
             "El vuelo solo llama a esta función. La altura llega medida desde el sitio; se le suma la altitud del sitio "
             "y se convierte a altura geopotencial."),
            (120, 123, "Temperatura de la capa, presión integrada, gas ideal y velocidad del sonido",
             "Luego, cuatro líneas: la temperatura de la capa más la desviación del día; la presión, integrada desde el sitio; "
             "la densidad, por gas ideal; y la velocidad del sonido."),
            (125, 125, "Devuelve una tupla de cuatro: T, densidad, presión y velocidad del sonido",
             "Devuelve una tupla de cuatro valores. Quien la llama toma los que necesita."),
        ], ancla="def calc_propiedades")

        self.lamina("Viento: el generador y el perfil", VIE, 51, 63, [
            (51, 54, "Un generador aleatorio con semilla y una lista de muestras, vacía al empezar",
             "El viento guarda un generador de números aleatorios, creado con la semilla, y una lista de muestras que empieza vacía."),
            (57, 63, "El perfil se guarda por componentes: vx y vy en cada nivel",
             "Si hay un perfil con la altura, se ordena y se guarda por componentes: la parte en x y la parte en y de cada nivel. "
             "Así se interpolan componentes y no ángulos, que darían saltos al pasar de trescientos sesenta a cero."),
        ], ancla="self.dt_rafaga", comentarios=False)

        self.lamina("vector_en: el viento como función del tiempo", VIE, 109, 125, [
            (118, 119, "En qué intervalo de ráfaga cae t",
             "Esta es la función clave. Divide el tiempo entre el intervalo de ráfaga: la parte entera dice entre qué dos muestras "
             "está, y el resto, qué tan cerca de cada una."),
            (120, 121, "Sortea solo las muestras que faltan",
             "Si esas muestras todavía no existen, las sortea y las agrega a la lista. Si ya existen, no sortea nada."),
            (122, 123, "Interpola entre las dos muestras",
             "Después interpola linealmente entre las dos. Por eso pedir dos veces el mismo instante da exactamente el mismo viento, "
             "que es lo que necesita un integrador."),
            (124, 125, "Arma el vector con el viento base a esa altura",
             "Y arma el vector: el viento base a la altura del cohete, más la ráfaga interpolada."),
        ], ancla="def vector_en")

        self.lamina("La semilla", VIE, 99, 107, [
            (105, 107, "Al empezar cada simulación: lista vacía y, con semilla, el generador se reinicia",
             "Al empezar cada simulación se vacía la lista. Si hay semilla, el generador se crea de nuevo con ella, y la serie "
             "de ráfagas se repite idéntica. Sin semilla, cada corrida sortea una serie distinta."),
        ], ancla="def reiniciar_rafagas")
