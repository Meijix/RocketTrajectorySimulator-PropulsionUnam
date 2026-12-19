from comun import *

INT = "Paquetes/PaqueteEDOs/integradores.py"
MET = "Paquetes/PaqueteEDOs/metodos.py"


class K06(EscenaCodigo):
    numero, nombre = "06", "Los integradores"

    def escena(self):
        self.lamina("Una interfaz común: step", INT, "class Euler:", "return state_new, dt", [
            ("def __init__(self, fun_derivs)", "self.fun_derivadas = fun_derivs", "Se construye con la función de derivadas",
             "Todos los integradores propios tienen la misma forma. Se construyen con la función de derivadas, y la guardan."),
            ("def step(self, t, state, dt)", "return state_new, dt", "step: recibe t, el estado y el paso; devuelve el estado nuevo y el paso que usó",
             "Y tienen un solo método, step. Recibe el instante, el estado y el paso, y devuelve el estado nuevo junto con el paso "
             "que realmente dio. Euler es una línea: el estado más el paso por la derivada."),
        ], ancla="class Euler")

        self.lamina("Runge-Kutta 4", INT, "class RungeKutta4:", "return new_state, dt", [
            ("k1 = self.fun_derivadas(t, state)", "k4 = self.fun_derivadas(t + dt, state + k3 * dt)", "Cuatro evaluaciones de la derivada por paso",
             "Runge-Kutta cuatro llama cuatro veces a la función de derivadas en cada paso: al inicio, dos veces a la mitad "
             "y una al final. Por eso importa que el viento y la masa sean funciones del tiempo: se piden en instantes intermedios."),
            ("new_state = state + dt * (k1 + 2*k2 + 2*k3 + k4) / 6", None, "Promedio pesado de las cuatro pendientes",
             "El estado nuevo usa el promedio pesado de las cuatro pendientes."),
        ], ancla="class RungeKutta4")

        self.lamina("_Adaptativo: el control de paso", INT, 101, 117, [
            (104, 104, "Un intento: la solución y una estimación de su error",
             "Los métodos adaptativos comparten una clase base. Su step es un ciclo. Hace un intento, que devuelve la solución "
             "y una estimación de su error."),
            (105, 106, "Error relativo a la tolerancia: atol + rtol·|y|",
             "Ese error se divide entre la tolerancia de cada variable, y se toma el mayor. Si el resultado es menor que uno, "
             "el paso cumple."),
            (110, 111, "Factor para el siguiente paso, acotado",
             "Con el error se calcula el factor por el que conviene multiplicar el paso, acotado para que no cambie de golpe."),
            (112, 114, "Si cumple: se acepta y se deja el paso sugerido",
             "Si cumple, se acepta, y el paso recomendado para la siguiente llamada queda guardado en un atributo."),
            (116, 117, "Si no: se cuenta el rechazo, se reduce el paso y se repite",
             "Si no cumple, se cuenta un rechazo, se reduce el paso y se repite. Por eso la función de derivadas puede ser llamada "
             "dos veces con el mismo instante."),
        ], ancla="def step")

        self.lamina("RKF45: la tabla y el intento", INT, 133, 153, [
            (133, 143, "Coeficientes de Fehlberg como atributos de la clase",
             "Runge-Kutta-Fehlberg solo tiene que definir su intento. Los coeficientes de Fehlberg están como atributos de la clase: "
             "los nodos, la matriz y dos renglones de pesos, uno de orden cuatro y otro de orden cinco."),
            (146, 150, "Seis etapas, cada una con las anteriores",
             "El intento calcula las seis etapas en un ciclo, cada una a partir de las anteriores."),
            (151, 153, "Dos soluciones: se propaga la de orden 5 y su diferencia estima el error",
             "Y arma dos soluciones con las mismas etapas. Devuelve la de orden cinco, y la diferencia entre las dos como estimación del error."),
        ], ancla="C = np.array")

        self.lamina("metodos.py: la ficha de cada método", MET, 27, 36, [
            (28, 36, "Nombre corto, clave de vuelo, nombre en la literatura, orden, tipo de paso, origen y clase",
             "El catálogo vive en otro archivo. Cada método es un registro inmutable con su nombre corto, la clave con la que se elige "
             "en el simulador, su nombre en la literatura, su orden, si es de paso fijo o adaptativo, de dónde viene y, "
             "si es propio, su clase."),
        ], ancla="@dataclass", comentarios=False)

        self.lamina("metodos.py: los nueve", MET, 39, 54, [
            (40, 43, "Los cuatro propios, con su clase",
             "Aquí están los nueve. Los cuatro propios llevan su clase."),
            (44, 48, "Los cinco de SciPy: la clave es lo que pide solve_ivp",
             "Los cinco de SciPy no llevan clase: su clave es el nombre que pide solve_ivp."),
            (45, 45, "DOPRI5 tiene clave RK45",
             "Y aquí está resuelta la confusión de nombres. El método se llama DOPRI5, Dormand-Prince cinco cuatro; su clave es RK45, "
             "porque así lo llama SciPy."),
            (51, 54, "Tres listas derivadas del catálogo",
             "De ese diccionario se derivan tres listas: los de paso fijo, los adaptativos y las claves de vuelo. "
             "La interfaz y las pruebas leen esas listas, no escriben los nombres a mano."),
        ], ancla="METODOS = {")

        self.lamina("resolver: una sola forma de usarlos", MET, 171, 200, [
            (171, 173, "Busca el método; uno de paso fijo exige dt",
             "La función resolver integra cualquier problema con cualquier método del catálogo. Lo busca por nombre, y si es de paso "
             "fijo exige el paso."),
            (179, 183, "Envuelve f para contar las evaluaciones",
             "Envuelve la función del usuario en otra que cuenta las llamadas: de ahí sale el número de evaluaciones."),
            (186, 193, "SciPy: solve_ivp con la clave",
             "Si el método es de SciPy, llama a solve_ivp con su clave."),
            (195, 197, "Propio: el ciclo de _propio",
             "Si es propio, usa su propio ciclo, que llama a step hasta llegar al final o hasta un evento."),
            (198, 200, "Repite y se queda con la corrida más rápida",
             "Todo eso se repite tres veces y se conserva la corrida más rápida, para que el tiempo de cómputo no dependa "
             "de lo que estuviera haciendo la computadora."),
        ], ancla="m = metodo(nombre)")
