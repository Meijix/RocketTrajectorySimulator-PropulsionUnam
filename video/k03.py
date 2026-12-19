from comun import *

COH = "Paquetes/PaqueteFisica/cohete.py"


class K03(EscenaCodigo):
    numero, nombre = "03", "El cohete"

    def escena(self):
        self.lamina("Cohete.__init__: qué recibe y qué hace", COH, 17, 58, [
            (17, 25, "Recibe el diccionario de piezas, las piezas externas, tres rutas de tablas y el riel",
             "La clase Cohete recibe un diccionario con todas las piezas, otro con las externas, las rutas de tres tablas "
             "y el riel de lanzamiento."),
            (44, 48, "Suma las piezas: área, masa, inercia, CP y CN",
             "En el constructor suma las piezas: calcula el área de referencia, la masa, el momento de inercia, el centro de presión "
             "y el coeficiente de fuerza normal del cohete completo."),
            (50, 50, "La longitud total sale del boattail",
             "La longitud total es la posición del extremo del boattail. Por eso el diccionario tiene que traer una pieza con ese nombre."),
            (57, 58, "Lee las tablas del motor y la de arrastre",
             "Y al final lee las tablas: empuje, masa del motor y coeficiente de arrastre."),
        ], ancla="def __init__", quitar=tuple(range(26, 44)) + (52, 53, 54))

        self.lamina("Masa, centro de gravedad e inercia", COH, 142, 161, [
            (142, 145, "Masa: la suma de las piezas",
             "La masa total es una suma sobre el diccionario de componentes."),
            (148, 153, "CG: cada pieza en su posición más su CG local, pesada por su masa",
             "El centro de gravedad es el promedio pesado. Cada pieza aporta su posición más su centro de gravedad local, "
             "multiplicado por su masa."),
            (157, 161, "Inercia: la propia de cada pieza más masa por distancia al cuadrado",
             "Y el momento de inercia usa el teorema de ejes paralelos: la inercia propia de cada pieza, más su masa por el cuadrado "
             "de su distancia al centro de gravedad del cohete."),
        ], ancla="def calc_masa")

        self.lamina("Centro de presión", COH, 163, 175, [
            (163, 169, "El mismo promedio, pesado ahora por CN",
             "El centro de presión es el mismo promedio, pero pesado por el coeficiente de fuerza normal. Las piezas con coeficiente "
             "cero, los tubos, simplemente no cuentan."),
            (171, 175, "CN del cohete: la suma",
             "Y el coeficiente del cohete es la suma de los de sus piezas."),
        ], ancla="def calc_CP", quitar=(174,))

        self.lamina("Las tablas del motor", COH, "def cargar_tablas_motor", "self.I_total = trapecio", [
            ("self.motorThrustTable = pd.read_csv", "self.t_MECO", "Curva de empuje: columnas time y thrust. El último tiempo es el fin del quemado",
             "Las tablas se leen con pandas. De la curva de empuje sale el instante en que se apaga el motor: el último tiempo de la tabla."),
            ("self.motorMassTable = pd.read_csv", "self.motorMassTable['grano']", "Tabla de masa: oxidante y combustible contra el tiempo",
             "La tabla de masa trae, contra el tiempo, la masa de oxidante y la de combustible."),
            ("self._t_empuje", "self._masa_grano =", "Copias en arreglos de NumPy",
             "Después se copian a arreglos de NumPy. ¿Por qué? Porque se van a interpolar en cada evaluación de las derivadas, "
             "miles de veces por vuelo, y con arreglos es mucho más rápido que con una tabla de pandas."),
            ("trapecio = getattr", "self.I_total", "Impulso total: regla del trapecio",
             "El impulso total es la integral de la curva, con la regla del trapecio."),
        ], ancla="def cargar_tablas_motor")

        self.lamina("Cuando las dos tablas no duran lo mismo", COH, "self.masa_segun_impulso = abs", "El propelente se consumira", [
            ("self.masa_segun_impulso = abs", None, "Bandera: las duraciones difieren más de 5 %",
             "Aquí está la decisión sobre la masa. Si la tabla de masa y la curva de empuje difieren en su duración más de cinco por ciento, "
             "se enciende una bandera: masa según impulso."),
            ("tramos = 0.5", "self._fraccion_impulso", "Fracción del impulso entregada hasta cada instante, de 0 a 1",
             "En ese caso se calcula, para cada punto de la curva, qué fracción del impulso total se ha entregado hasta ahí. "
             "Es un arreglo que va de cero a uno."),
            ("print(f\"Aviso", "El propelente se consumira", "Y avisa en la consola",
             "Y se imprime un aviso, para que quien corra el programa sepa que la escala de tiempo de la tabla de masa no se está usando."),
        ], ancla="self.masa_segun_impulso")

        self.lamina("actualizar_masas_motor: la masa en el instante t", COH, "def actualizar_masas_motor", "grano.masa = np.interp(t, self._t_masa", [
            ("if self.masa_segun_impulso", "grano.masa = self._masa_grano[0] + f", "Según el impulso: interpola la fracción y va de la masa inicial a la final",
             "Esta función pone la masa del propelente para un instante dado. Con la bandera encendida, interpola la fracción de impulso "
             "y va de la masa inicial a la final de la tabla."),
            ("else:", "grano.masa = np.interp(t, self._t_masa", "Si las tablas coinciden: la tabla tal cual",
             "Si las tablas duran lo mismo, interpola la tabla de masa tal cual."),
        ], ancla="def actualizar_masas_motor")

        self.lamina("actualizar_masas_motor: la forma del propelente", COH, "masa_llena = self._masa_oxi[0]", "grano.calc_Ix()", [
            ("masa_llena = self._masa_oxi[0]", "oxidante.calc_CG()", "Oxidante: la columna se acorta y su frente se recorre",
             "La misma función cambia después la forma. La longitud del oxidante se reduce en proporción a la masa que queda, "
             "y su posición se recorre para que el fondo no se mueva."),
            ("if self.grano_con_regresion", "grano.diam_int =", "Grano: el radio del canal crece",
             "El radio interior del grano crece según la masa que queda."),
            ("oxidante.calc_Ix()", "grano.calc_Ix()", "Y se recalcula la inercia de las dos piezas",
             "Y se recalcula la inercia propia de las dos piezas, porque cambiaron su masa y su forma."),
        ], ancla="masa_llena")

        self.lamina("actualizar_masa: lo que llama el vuelo", COH, "def actualizar_masa(self, t)", "self.calc_mom_inercia_total()", [
            ("def actualizar_masa(self, t)", "self.calc_mom_inercia_total()", "Cuatro llamadas: propelente, masa, CG e inercia. El CP no cambia: no depende de la masa",
             "Lo que el vuelo llama es esta función, de cuatro líneas: actualiza el propelente, y vuelve a sumar la masa, "
             "el centro de gravedad y la inercia. El centro de presión no se recalcula, porque no depende de la masa."),
        ], ancla="def actualizar_masa")

        self.lamina("Parachute: el tiempo de llenado", COH, "def __init__(self, cd, area_trans", "return min(t, self.T_LLENADO_MAX)", [
            ("def __init__(self, cd, area_trans", "self.diametro =", "Coeficiente, área y las constantes del modelo de inflado",
             "El paracaídas es una clase pequeña. Guarda su coeficiente de arrastre, su área y las constantes del modelo de inflado. "
             "El diámetro nominal se deduce del área."),
            ("def tiempo_llenado", "return min(t, self.T_LLENADO_MAX)", "Tiempo de llenado: k·D / v^0.9, en pies",
             "El tiempo de llenado usa la relación empírica de Knacke, que está en pies; por eso divide entre la constante PIE. "
             "Con constante cero, la apertura es instantánea, y hay un tope de tres segundos."),
        ], ancla="def __init__(self, cd")

        self.lamina("Parachute: el área que crece", COH, "def area_arrastre", "(transcurrido / t_llenado) ** self.exponente", [
            ("def area_arrastre", "(transcurrido / t_llenado) ** self.exponente", "Área de arrastre: crece como (t / t_llenado)^6",
             "Y el área de arrastre crece con la sexta potencia del tiempo transcurrido, hasta llegar al valor completo. "
             "El vuelo le pregunta cuánto tiempo lleva abierto."),
        ], ancla="def area_arrastre")
