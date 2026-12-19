from comun import *

CAR = "Paquetes/PaqueteFisica/cargas.py"
RES = "Paquetes/PaqueteFisica/resistencia.py"


class K09(EscenaCodigo):
    numero, nombre = "09", "Cargas y resistencia"

    def escena(self):
        self.lamina("distribucion_de_masa: el cohete como viga", CAR, 67, 85, [
            (67, 68, "La viga se corta en tramos; dm es la masa de cada uno",
             "Para calcular cargas, el cohete se corta en cuatrocientos tramos. Esta función reparte la masa: devuelve cuánta masa "
             "hay en cada tramo."),
            (78, 80, "Densidad lineal a + b·u, que respeta la masa y el CG de la pieza",
             "Cada componente se reparte sobre su longitud con una densidad que varía linealmente. Los dos coeficientes se eligen "
             "para que la masa y el centro de gravedad sean los de la pieza."),
            (82, 84, "Masa acumulada en los cortes, y su diferencia",
             "La masa de cada tramo sale de la masa acumulada en los cortes, restando un corte del siguiente."),
        ], ancla="bordes = np.asarray")

        self.lamina("cargas_viga: aceleraciones de cuerpo rígido", CAR, 102, 120, [
            (104, 108, "Masa total, centro de gravedad e inercia de la viga",
             "Con la masa repartida, esta función resuelve la viga. Primero obtiene su masa total, su centro de gravedad y su inercia."),
            (111, 116, "Las fuerzas aplicadas dan tres aceleraciones: axial, transversal y angular",
             "Luego suma las fuerzas aplicadas y obtiene las aceleraciones que producen: a lo largo del eje, transversal y angular."),
            (119, 120, "Carga neta de cada tramo: peso menos masa por aceleración",
             "Y con ellas, la carga neta de cada tramo: su peso menos su masa por su aceleración. Es el principio de d'Alembert: "
             "la inercia se trata como una fuerza más."),
        ], ancla="bordes = np.asarray")

        self.lamina("cargas_viga: sumar desde la punta", CAR, 122, 146, [
            (124, 128, "Sumas acumuladas de las cargas que quedan delante de cada corte",
             "Las cargas internas son sumas acumuladas. Para cada corte se suma todo lo que queda delante: la carga axial, "
             "la transversal y su momento."),
            (131, 136, "Las fuerzas puntuales entran en los cortes que quedan detrás de ellas",
             "Las fuerzas puntuales, como el empuje o el arrastre, se añaden a todos los cortes que quedan detrás de su punto de aplicación."),
            (139, 143, "Compresión, cortante y momento: lo opuesto a la carga neta de la parte delantera",
             "El resultado es un diccionario: la compresión, el cortante y el momento en cada corte. Llevan signo menos porque la parte "
             "trasera ejerce sobre la delantera lo opuesto a su carga neta."),
        ], ancla="n = len(bordes)")

        self.lamina("cargas_en_instante: tomar las fuerzas del vuelo", CAR, 172, 198, [
            (172, 175, "Ejes del cohete y gravedad en esos ejes",
             "Esta función conecta la viga con el vuelo. Arma los ejes del cohete, a lo largo y transversal, y descompone la gravedad en ellos."),
            (177, 178, "El viento del vuelo más, si se pide, una ráfaga lateral",
             "Toma el viento del vuelo y le suma, si se pide, una ráfaga perpendicular al eje. Es la ráfaga de diseño."),
            (184, 186, "Las fuerzas salen de las mismas funciones del simulador",
             "Y las fuerzas no se vuelven a programar: salen de las mismas funciones del vuelo, calc aero y el empuje."),
            (188, 188, "Axiales: la aerodinámica en la punta y el empuje en la cola",
             "Aquí están las hipótesis. La fuerza aerodinámica axial se aplica en la posición cero, la punta, y el empuje en el extremo del fuselaje."),
            (192, 198, "En el riel: sin cargas laterales, y la base sostiene al cohete",
             "En el riel no hay cargas transversales, y si el empuje aún no vence al peso se añade la reacción de la base."),
        ], ancla="eje = np.array")

        self.lamina("cargas_en_instante: repartir la fuerza normal", CAR, 199, 213, [
            (200, 202, "Las piezas con CN se reparten la fuerza transversal",
             "Fuera del riel, la fuerza transversal se reparte entre las piezas que tienen coeficiente de fuerza normal, en proporción a él."),
            (205, 209, "Cada una en su centro de presión, con su parte del amortiguamiento",
             "Cada parte se aplica en el centro de presión de su pieza, y se le resta su parte del amortiguamiento aerodinámico."),
            (210, 211, "Y el chorro del motor, en la tobera",
             "El amortiguamiento del chorro entra como una fuerza en la tobera."),
            (213, 213, "Con todo eso se resuelve la viga",
             "Y con las dos listas de fuerzas se llama a la función anterior."),
        ], ancla="else:")

        self.lamina("envolvente: lo peor de todo el ascenso", CAR, "t_fin = vuelo.tiempo_apogeo", "return resultado", [
            ("t_fin = vuelo.tiempo_apogeo", None, "Solo el ascenso: hasta el apogeo",
             "La función que usa la interfaz es envolvente. Recorre solo el ascenso, hasta el apogeo."),
            ("bordes = np.linspace", "estados = np.column_stack", "Instantes cada 0.05 s, con los estados interpolados",
             "Toma instantes cada cinco centésimas de segundo e interpola los estados de la trayectoria en ellos."),
            ("resultado.update(_recorrer", "resultado[\"con_rafaga\"]", "Dos recorridos: con el viento simulado y con la ráfaga de diseño",
             "Y recorre el ascenso dos veces: una con el viento simulado y otra con la ráfaga de diseño. En cada corte se queda con el "
             "valor más grande de cada carga, y con el instante en que ocurrió."),
        ], ancla="t_fin = vuelo.tiempo_apogeo")

        self.lamina("verificar_tubo: pandeo y resistencia", RES, 72, 99, [
            (74, 80, "Geometría del tubo y esfuerzos: axial y de flexión",
             "La comprobación de resistencia parte de esas cargas. Para un tubo, calcula el área y la inercia de su sección, "
             "y con ellas el esfuerzo axial y el de flexión."),
            (82, 83, "Pandeo clásico y los dos factores de reducción",
             "Calcula el esfuerzo de pandeo clásico y los dos factores de reducción, uno para compresión y otro para flexión."),
            (85, 86, "Cuánto de la capacidad se está usando",
             "Luego mide qué fracción de la capacidad se usa: una para el pandeo, combinando compresión y flexión, y otra para "
             "la resistencia del material."),
            (88, 89, "El margen: 1 / (factor × uso) − 1",
             "Y de cada fracción sale un margen. Si no hay carga, el margen es infinito."),
        ], ancla="def verificar_tubo", quitar=tuple(range(91, 100)))

        self.lamina("velocidad_flameo", RES, 133, 141, [
            (135, 137, "Área, alargamiento y conicidad de la aleta",
             "Para las aletas, una función calcula la velocidad de flameo. Primero la geometría: el área, el alargamiento y la conicidad."),
            (138, 141, "La fórmula de NACA TN 4197, con la opción del factor 2",
             "Y después la fórmula. El argumento factor dos existe porque muchas calculadoras la usan con un dos adicional; "
             "aquí está apagado, que es la forma conservadora."),
        ], ancla="def velocidad_flameo")
