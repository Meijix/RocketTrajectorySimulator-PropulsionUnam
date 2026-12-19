from comun import *

G = "Simulador/GUI/propulsion/"


class K12(EscenaCodigo):
    numero, nombre = "12", "Formularios, gráficas y mapa"

    def escena(self):
        self.lamina("tema.py: los colores del modo en uso", G + "tema.py", "def aplicar(modo):", "ctk.set_appearance_mode", [
            ("Tema.modo = modo", "setattr(Tema, nombre, valor)", "Copia la paleta del modo a los atributos de Tema",
             "Los colores están en un diccionario con dos paletas. Aplicar copia una de ellas a los atributos de la clase Tema. "
             "Todo control lee su color de ahí en el momento en que se crea; por eso cambiar de modo exige reconstruir la ventana."),
        ], ancla="def aplicar")

        self.lamina("componentes.py: el formulario como datos", G + "componentes.py", 11, 25, [
            (12, 16, "Campo: qué parámetro, qué etiqueta, qué unidad y, si es menú, qué opciones",
             "El formulario del cohete no está escrito control por control. Está descrito con datos. Un Campo dice qué parámetro del "
             "backend edita, su etiqueta, su unidad y, si es un menú, sus opciones."),
            (20, 25, "Componente: clave, nombre, grupo y sus campos",
             "Y un Componente agrupa campos, con su nombre y su grupo: externos, internos o propelentes."),
        ], ancla="@dataclass")

        self.lamina("componentes.py: la tabla", G + "componentes.py", 32, 56, [
            (32, 37, "Los seis tubos tienen los mismos campos: una función los genera",
             "Los seis tubos tienen los mismos campos, así que una función los genera a partir del prefijo."),
            (46, 50, "La nariz, con su menú de geometrías",
             "La tabla empieza con la nariz, que tiene un menú con las geometrías que acepta el backend."),
            (51, 56, "Y los tubos, una línea cada uno",
             "Y sigue con los tubos, una línea cada uno. Añadir un campo a la interfaz es añadir un Campo a esta tabla."),
        ], ancla="def _tubo", quitar=tuple(range(40, 46)))

        self.lamina("pestana_cohete: el formulario se genera", G + "pestana_cohete.py", 96, 112, [
            (97, 98, "Borra los campos de la pieza anterior",
             "La pestaña Cohete lee esa tabla. Al elegir una pieza, borra los campos de la anterior."),
            (103, 105, "Por cada Campo: la variable compartida y un control ligado a ella",
             "Y por cada Campo de la pieza toma su variable, la de la ventana principal, y crea un control ligado a ella. "
             "El control no guarda el valor: solo lo muestra y lo edita."),
            (107, 109, "El primer campo, la masa, lleva además un deslizador",
             "El primer campo de cada pieza es su masa, y lleva además un control deslizante ligado a la misma variable."),
        ], ancla="def _llenar_inspector")

        self.lamina("widgets.py: un campo", G + "widgets.py", "def campo(master", "return marco", [
            ("control = menu(marco, variable, opciones) if opciones else entrada(marco, variable)", None, "Con opciones: un menú. Sin ellas: una casilla",
             "El constructor de un campo decide en una línea: si hay opciones, crea un menú; si no, una casilla de texto. "
             "Los dos se ligan a la variable."),
            ("if unidad:", "padx=(6, 0))", "La unidad, a la derecha",
             "Y si hay unidad, la pone a la derecha. Todos los campos de la ventana salen de esta función, y por eso se ven iguales."),
        ], ancla="def campo")

        self.lamina("El esquema que se puede tocar", G + "pestana_cohete.py", 79, 85, [
            (81, 82, "Solo los clics dentro del dibujo",
             "El esquema del cohete es una figura de matplotlib. Cada pieza es un polígono que lleva, en su atributo gid, la clave de la pieza."),
            (83, 85, "Las piezas bajo el clic; se elige la que está dibujada encima",
             "Al hacer clic se buscan los polígonos que contienen ese punto. Si hay varios, porque una pieza interna está sobre un tubo, "
             "se elige el que está dibujado encima."),
        ], ancla="def _al_tocar")

        self.lamina("graficas.py: qué es una serie", G + "graficas.py", 18, 27, [
            (19, 27, "Serie: qué columnas del DataFrame, qué ejes, qué color y cómo se escribe el valor",
             "Las gráficas siguen la misma idea. Una Serie dice qué columnas de la tabla se grafican, los rótulos de los ejes, "
             "el color y el formato con que se escribe el valor."),
        ], ancla="@dataclass")

        self.lamina("graficas.py: la lista", G + "graficas.py", 31, 47, [
            (32, 37, "Las seis primeras son los paneles de la pestaña Resultados",
             "La lista empieza con seis series: altitud, velocidad, aceleración, Mach, ángulo de ataque y trayectoria. "
             "Son los seis paneles de la pestaña Resultados."),
            (38, 45, "Las demás se ven en la ventana ampliada",
             "Las demás se pueden elegir en la ventana ampliada. Añadir una gráfica es añadir una línea aquí."),
        ], ancla="SERIES = (")

        self.lamina("CapaMovil: mover el cursor sin redibujar", G + "graficas.py", 82, 110, [
            (82, 86, "Se conecta al evento de dibujo de la figura",
             "El cursor de tiempo tiene que moverse muchas veces por segundo. Redibujar seis gráficas con miles de puntos cada vez "
             "sería lento. La solución es esta clase, que se conecta al evento de dibujo de la figura."),
            (101, 103, "Cada dibujo completo guarda una copia de la imagen",
             "Cada vez que la figura se dibuja completa, guarda una copia de la imagen."),
            (105, 110, "Mover: repone la imagen, pinta los cursores y copia a la pantalla",
             "Y para mover los cursores repone esa imagen, pinta encima solo los cursores y copia el resultado a la pantalla. "
             "Las curvas no se vuelven a trazar."),
        ], ancla="def __init__(self, lienzo)", quitar=tuple(range(88, 100)))

        self.lamina("pestana_resultados: ir_a y la reproducción", G + "pestana_resultados.py", 144, 203, [
            (148, 152, "ir_a: acota el instante, mueve el control y todos los cursores",
             "Todo lo que mueve el tiempo pasa por una función, ir a. Acota el instante, mueve el control deslizante, "
             "mueve los seis cursores y actualiza la capa móvil."),
            (153, 154, "Y escribe la lectura: tiempo, altura, velocidad, Mach y cabeceo",
             "Y escribe la lectura de ese instante."),
            (197, 200, "Reproducir: avanza según el reloj real",
             "La reproducción avanza según el tiempo real transcurrido desde el cuadro anterior, multiplicado por la velocidad elegida. "
             "Así el vuelo dura lo mismo en una computadora rápida que en una lenta."),
        ], ancla="def ir_a", quitar=tuple(range(155, 193)) + (146, 147, 195, 196, 201, 202, 203))

        self.lamina("mapa.py: de latitud y longitud a píxeles", "Simulador/GUI/mapa.py", 28, 34, [
            (30, 33, "Proyección Web Mercator, la de los mapas en teselas",
             "El mapa de fondo son teselas de OpenStreetMap. Esta función convierte latitud y longitud a píxeles con la proyección "
             "Web Mercator, que es la de esas teselas. Con ella se dibuja la trayectoria justo encima del mapa."),
        ], ancla="def a_pixeles")

        self.lamina("mapa.py: descargar las teselas", "Simulador/GUI/mapa.py", 69, 88, [
            (69, 72, "El mayor zoom en que la zona cabe en pocas teselas",
             "Para descargar, se elige el mayor acercamiento en que la zona del vuelo cabe en una cuadrícula pequeña de teselas."),
            (77, 83, "Una petición por tesela, con un tiempo de espera",
             "Se pide cada tesela con un tiempo de espera. Todo va dentro de un try: sin conexión, la función devuelve None "
             "y la interfaz dibuja la trayectoria sobre un fondo liso."),
            (87, 88, "Se pegan en una sola imagen",
             "Y las teselas se pegan en una sola imagen."),
        ], ancla="zoom = _elegir_zoom")
