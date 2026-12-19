from comun import *

FUN = "Paquetes/utils/funciones.py"
BACK = "Simulador/GUI/backend.py"
APP = "Simulador/GUI/propulsion/app.py"


class K08(EscenaCodigo):
    numero, nombre = "08", "Cómo se guardan los datos"

    def escena(self):
        # --- Mapa de los datos
        def columna(titulo, color, filas):
            cab = Tit(titulo, tam=22, color=color)
            cuerpo = VGroup(*[VGroup(Mono(a, tam=15, color=TEXTO), T(b, tam=14, color=TENUE)).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
                              for a, b in filas]).arrange(DOWN, aligned_edge=LEFT, buff=0.24)
            g = VGroup(cab, cuerpo).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
            caja = panel(g.width + 0.5, g.height + 0.5, borde=color)
            g.move_to(caja)
            return VGroup(caja, g)

        entra = columna("Entra", AZUL, [("pruebaestaica28mayo2024.csv", "empuje: time, thrust"), ("cdmachXitle.csv", "arrastre: mach, cd"),
                                        ("MegaPunisherFatMasadot.csv", "masa del motor"), ("condiciones_2024-06-22.json", "sitio, atmósfera y viento"),
                                        ("estructura_xitle.json", "materiales y espesores")])
        memoria = columna("En memoria", ACENTO, [("tupla de 19 listas", "lo que devuelve simular_vuelo"), ("DataFrame", "una fila por instante (interfaz)"),
                                                 ("resumen: dict", "eventos, apogeo, cargas, mapa"), ("App.vars", "un StringVar por parámetro")])
        sale = columna("Sale", VERDE, [("datos.csv, datos.json", "scripts: una carpeta por corrida"), ("exportar CSV", "interfaz: la trayectoria o las cargas"),
                                       ("configuración .json", "parámetros y rutas de tablas"), ("~/.propulsion_unam_gui.json", "el modo claro u oscuro")])
        mapa = caber(VGroup(entra, memoria, sale).arrange(RIGHT, buff=0.7, aligned_edge=UP), 13.3).move_to(DOWN * 0.4)
        f1 = flecha(entra.get_right(), memoria.get_left(), color=TENUE)
        f2 = flecha(memoria.get_right(), sale.get_left(), color=TENUE)
        with self.voz("¿Dónde viven los datos? Hay tres momentos. Lo que entra son archivos de texto: tres tablas CSV, y dos archivos "
                      "JSON con las condiciones del día y los materiales."):
            self.play(FadeIn(entra, shift=UP * 0.2), run_time=1.0)
        with self.voz("Durante la corrida todo está en memoria. La biblioteca devuelve una tupla de listas. La interfaz la convierte en una "
                      "tabla de pandas y un diccionario de resumen."):
            self.play(GrowArrow(f1), FadeIn(memoria, shift=UP * 0.2), run_time=1.0)
        with self.voz("Y lo que sale depende del camino. Los scripts escriben una carpeta por corrida. La interfaz no escribe nada "
                      "por su cuenta: exporta cuando se le pide."):
            self.play(GrowArrow(f2), FadeIn(sale, shift=UP * 0.2), run_time=1.0)
        self.limpiar()

        self.lamina("Las condiciones del día: un JSON con sus fuentes", "Simulador/src/dia_de_vuelo.py", 17, 34, [
            (17, 19, "Lee el archivo y devuelve un diccionario",
             "La entrada más sencilla. Las condiciones del día son un archivo JSON, que se lee tal cual a un diccionario."),
            (22, 26, "Con tres valores construye la atmósfera",
             "De ese diccionario salen los tres argumentos de la atmósfera: la altitud del sitio, la desviación de temperatura y la presión."),
            (29, 34, "Los niveles de viento: de altitud sobre el mar a altura sobre el sitio, y de rumbo meteorológico a ángulo del simulador",
             "Y los niveles de viento se convierten: de altitud sobre el nivel del mar a altura sobre el sitio, y de la dirección "
             "meteorológica, de dónde viene el viento, al ángulo que usa el simulador."),
        ], ancla="def cargar_condiciones")

        self.lamina("Scripts: de la tupla a columnas", "Simulador/src/VueloLibre.py", "posiciones = np.array", "wind_zs = ", [
            ("posiciones = np.array", "omegas = np.array", "Los estados se separan en posiciones, velocidades y ángulos",
             "En los scripts, la tupla se desarma a mano. Los estados se separan en posiciones, velocidades, ángulo y velocidad angular."),
            ("Tmags = np.array", "Nmags = np.array", "Magnitud de cada fuerza",
             "De cada vector de fuerza se saca su magnitud."),
            ("Txs, Tys, Tzs", "wind_zs = ", "Y sus componentes, para tener columnas simples",
             "Y sus componentes, una por columna, porque un archivo CSV no guarda bien vectores."),
        ], ancla="posiciones = np.array")

        self.lamina("guardar_datos_csv: la carpeta de la corrida", FUN, 163, 173, [
            (163, 164, "Carpeta: tipo de vuelo, integrador y eficiencia",
             "La función que guarda arma una tabla de pandas con treinta y ocho columnas y decide la carpeta: el tipo de vuelo, "
             "el integrador y un número que hoy siempre es cien. Por ejemplo, VueloLibre, RK45, cien."),
            (167, 168, "La crea si no existe",
             "Si la carpeta no existe, la crea."),
            (171, 173, "datos.csv: una corrida nueva reemplaza a la anterior",
             "Y escribe datos punto CSV. Una corrida nueva con el mismo integrador reemplaza a la anterior."),
        ], ancla="nombre_carpeta")

        self.lamina("guardar_datos_json: el resumen", FUN, 177, 190, [
            (178, 184, "Nombre, diámetro, fin del quemado y los tiempos de los eventos, tomados del objeto Vuelo",
             "El resumen es un diccionario pequeño. El nombre y el diámetro salen del cohete; los tiempos de los eventos, del objeto Vuelo, "
             "que los fue guardando durante la simulación."),
            (185, 188, "Apogeo, velocidad máxima y aceleraciones máximas",
             "Y los máximos: la altura, la velocidad y las aceleraciones lineal y angular."),
        ], ancla="datos_a_guardar = {")

        self.lamina("Interfaz: de la tupla a un DataFrame", BACK, 363, 381, [
            (364, 367, "Tiempo y estado; el ángulo, ya en grados",
             "En la interfaz, el backend hace lo mismo pero en memoria. Arma una tabla con el tiempo y el estado, con el ángulo "
             "convertido a grados."),
            (368, 372, "Magnitudes y el margen estático en cada instante",
             "Añade magnitudes ya calculadas: la rapidez, la aceleración, y el margen estático de cada instante, que es la distancia "
             "entre los dos centros entre el diámetro."),
            (374, 374, "El ángulo de ataque, llevado al intervalo de −180° a 180°",
             "El ángulo de ataque se pasa por un arco tangente para llevarlo al intervalo de menos ciento ochenta a ciento ochenta grados."),
            (376, 380, "Fuerzas, viento y fuerza del paracaídas",
             "Y las fuerzas, el viento y la fuerza de los paracaídas. Más abajo se añaden la latitud y la longitud de cada punto."),
        ], ancla="df = pd.DataFrame")

        self.lamina("La configuración: un JSON plano", APP, 250, 287, [
            (256, 257, "Guardar: los parámetros y las rutas de las tablas, juntos",
             "La configuración de la interfaz es un solo diccionario: todos los parámetros, más las rutas de las tres tablas. "
             "Se escribe como JSON."),
            (274, 278, "Cargar: cada valor regresa a su variable",
             "Al cargar, cada valor regresa a su variable. Si en el archivo falta un parámetro, esa variable se queda como estaba; "
             "por eso un archivo viejo sigue sirviendo."),
            (279, 287, "Se recargan las tablas y se refresca todo",
             "Luego se recargan las tablas, se sincroniza la pestaña de simulación y se refresca la ventana."),
        ], ancla="def guardar_configuracion", quitar=tuple(range(251, 256)) + tuple(range(258, 274)))

        self.lamina("La preferencia de modo", "Simulador/GUI/propulsion/tema.py", "def modo_guardado", "        pass", [
            ("def modo_guardado", "return modo if modo in PALETAS else \"oscuro\"", "Lee el modo; si el archivo no existe o está mal, oscuro",
             "El último dato que se guarda es mínimo: si la ventana estaba en modo claro u oscuro. Se lee de un archivo en la carpeta "
             "del usuario. Si no existe o está dañado, se usa el oscuro."),
            ("def guardar_modo", "        pass", "Lo escribe; si no se puede, no pasa nada",
             "Y se escribe al cambiar de modo. Si no se puede escribir, la interfaz sigue funcionando: solo no lo recuerda."),
        ], ancla="def modo_guardado")
