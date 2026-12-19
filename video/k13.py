from comun import *


class K13(EscenaCodigo):
    numero, nombre = "13", "Pruebas y ejecutable"

    def escena(self):
        self.lamina("conftest.py: un vuelo para todas las pruebas", "tests/conftest.py", 17, 31, [
            (17, 21, "volar: el Xitle II por el backend, cambiando solo lo indicado",
             "Las pruebas usan el mismo camino que la ventana. Esta función simula el Xitle II a través del backend, con LSODA y una "
             "semilla fija para que el viento se repita, y permite cambiar solo los parámetros que la prueba necesite."),
            (24, 31, "Dos vuelos de sesión: se simulan una vez y se comparten",
             "Y hay dos vuelos preparados, uno libre y uno con paracaídas. Tienen alcance de sesión: se simulan una sola vez "
             "y todas las pruebas que los piden reciben el mismo resultado. Por eso ciento sesenta y nueve pruebas tardan un minuto."),
        ], ancla="def volar")

        self.lamina("Una prueba que cuida la interfaz", "tests/test_propulsion_gui.py", 15, 25, [
            (15, 16, "Todos los campos del formulario, sacados de la tabla",
             "Un ejemplo de prueba. Esta función reúne todos los campos del formulario, leyendo la tabla de componentes."),
            (19, 20, "Cada campo tiene que ser un parámetro del backend",
             "La primera prueba exige que cada campo sea un parámetro que el backend conoce."),
            (23, 25, "Y ningún parámetro puede quedarse sin campo, ni repetirse",
             "La segunda, lo contrario: que ningún parámetro del cohete se quede sin campo, y que ninguno esté dos veces. "
             "Si alguien añade un parámetro al backend y olvida el formulario, esta prueba falla y dice cuál."),
        ], ancla="def campos_del_cohete")

        self.lamina("Una prueba que cuida los nombres", "tests/test_metodos.py", 38, 39, [
            (38, 39, "La interfaz y el catálogo tienen que ofrecer los mismos métodos",
             "Otra, de dos líneas: la lista de integradores de la interfaz y la del catálogo tienen que ser la misma. "
             "Así un método nuevo no puede aparecer en un lado y faltar en el otro."),
        ], ancla="def test_el_simulador_y_la_gui")

        self.lamina("PropulsionGUI.py: la autoprueba", "Simulador/GUI/PropulsionGUI.py", "def autoprueba", "return codigo", [
            ("app = App()", "app.simular()", "Abre la ventana y lanza una simulación",
             "El archivo que abre la interfaz tiene una autoprueba. Crea la ventana, elige LSODA y lanza una simulación, "
             "igual que si se oprimiera el botón."),
            ("while (app.tarea is None", "time.sleep(0.05)", "Atiende la ventana mientras espera",
             "Mientras la simulación corre en el otro proceso, va atendiendo los eventos de la ventana, con un tiempo límite."),
            ("resumen = app.pestanas[\"Resultados\"].resumen", "codigo = 0", "Si hay resumen, todo funcionó: código 0",
             "Al final mira si la pestaña de resultados recibió un resumen. Si lo recibió, imprime el apogeo y devuelve cero. "
             "Sirve para comprobar un ejecutable recién construido."),
        ], ancla="def autoprueba")

        self.lamina("PropulsionGUI.py: el arranque", "Simulador/GUI/PropulsionGUI.py", "def main():", "    main()", [
            ("if \"--autoprueba\" in sys.argv", "sys.exit(autoprueba())", "Con --autoprueba, corre la prueba y sale",
             "El arranque es corto. Con el argumento autoprueba, corre la prueba y sale con su código."),
            ("from Simulador.GUI.propulsion.app import App", "App().mainloop()", "Si no, abre la ventana",
             "Si no, crea la ventana y entra a su ciclo de eventos."),
            ("multiprocessing.freeze_support()", None, "Indispensable en el ejecutable",
             "Y esta línea es indispensable en el ejecutable. Como la simulación lanza otro proceso, sin ella el programa congelado "
             "volvería a abrir una segunda ventana en lugar de simular."),
        ], ancla="def main")

        self.lamina("La receta del ejecutable", "empaquetado/PropulsionGUI.spec", 17, 43, [
            (17, 27, "Los archivos que la interfaz lee al arrancar, en su misma ruta relativa",
             "El ejecutable se construye con PyInstaller, a partir de esta receta. Lista los archivos que la interfaz lee al arrancar: "
             "las tablas del Xitle II, los materiales, las condiciones del día, el registro GPS y los logos."),
            (28, 29, "Se copian junto con los temas de customtkinter",
             "Se empaquetan en la misma ruta relativa que tienen en el repositorio, así el código los encuentra sin cambios."),
            (39, 39, "Lo que no se usa, fuera",
             "Se excluyen paquetes instalados que la interfaz no usa."),
            (42, 43, "Una carpeta, no un solo archivo",
             "Y el resultado es una carpeta, no un solo archivo: un archivo único se desempacaría de nuevo cada vez que la simulación "
             "lanza su proceso."),
        ], ancla="DATOS = [", quitar=tuple(range(30, 39)) + (40, 41))
