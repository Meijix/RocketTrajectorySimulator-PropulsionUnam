from comun import *

APP = "Simulador/GUI/propulsion/app.py"


class K11(EscenaCodigo):
    numero, nombre = "11", "La ventana principal"

    def escena(self):
        self.lamina("App.__init__: el estado de la ventana", APP, "def __init__(self):", "self.protocol(\"WM_DELETE_WINDOW\"", [
            ("aplicar(modo_guardado())", "elegir_familias()", "Colores del modo guardado y letras disponibles",
             "La ventana es la clase App. Al crearse aplica el modo guardado, claro u oscuro, y busca qué letras hay instaladas."),
            ("self.vars = {", None, "Un StringVar por cada parámetro del backend",
             "Esta línea es la más importante de la interfaz. Crea una variable de texto por cada parámetro del backend, "
             "con los mismos nombres y los valores del Xitle II. Todos los controles se ligan a esas variables."),
            ("self.rutas = {", "self._pendiente = None", "Rutas de las tablas, un hilo para el mapa, y la simulación en curso",
             "Guarda también las rutas de las tres tablas, un hilo para descargar el mapa del sitio, y lugar para la simulación "
             "en curso y su último resultado."),
            ("self._construir(\"Cohete\")", "variable.trace_add", "Construye la ventana y vigila cada variable",
             "Luego construye la ventana y pone un vigilante en cada variable: cuando cualquiera cambia, se llama a al cambiar."),
        ], ancla="def __init__", quitar=())

        self.lamina("_construir y cambiar_modo", APP, "def cambiar_modo(self):", "self.pestanas[\"Cohete\"].seleccionar(seleccion)", [
            ("modo = \"claro\" if Tema.modo == \"oscuro\" else \"oscuro\"", "guardar_modo(modo)", "El otro modo, y se guarda la preferencia",
             "Cambiar de modo muestra por qué las variables viven fuera de los controles. Se elige el otro modo y se guarda."),
            ("pestana = self.navegacion.valor", "self.pestanas[\"Resultados\"].detener()", "Recuerda la pestaña y la pieza elegidas; cancela lo pendiente",
             "Se recuerda qué pestaña y qué pieza estaban elegidas, y se cancela cualquier recálculo pendiente."),
            ("for parte in (self.encabezado, self.contenido, self.barra)", "parte.destroy()", "Destruye el encabezado, las pestañas y la barra",
             "Y se destruye todo: el encabezado, las pestañas y la barra de abajo."),
            ("aplicar(modo)", "self.pestanas[\"Cohete\"].seleccionar(seleccion)", "Aplica la paleta y vuelve a construir",
             "Se aplica la otra paleta y se vuelve a construir la ventana completa. Lo escrito no se pierde, porque nunca estuvo "
             "en los controles: sigue en las variables."),
        ], ancla="def cambiar_modo")

        # --- La cadena de actualización en vivo
        pasos = [("tecla", TENUE), ("StringVar", AMARILLO), ("al_cambiar", ACENTO), ("espera 300 ms", TENUE), ("refrescar", ACENTO),
                 ("backend.analizar_estabilidad", VERDE), ("pestañas.refrescar", AZUL)]
        cajas = VGroup(*[caja_texto(t, tam=17, borde=col, margen=0.2, fuente=F_MONO) for t, col in pasos])
        cajas.arrange(RIGHT, buff=0.42)
        caber(cajas, 13.3).move_to(UP * 0.4)
        flechas = VGroup(*[flecha(cajas[i].get_right(), cajas[i + 1].get_left(), color=TENUE, grosor=2, punta=0.12) for i in range(len(pasos) - 1)])
        titulo = Tit("Actualización en vivo", tam=24).to_edge(UP, buff=0.82).to_edge(LEFT, buff=0.4)
        with self.voz("Esta es la cadena completa cuando se escribe en un campo. La tecla cambia la variable. La variable avisa a al cambiar. "
                      "Se espera trescientos milisegundos, y entonces refrescar le pide al backend el análisis de estabilidad "
                      "y se lo pasa a las pestañas."):
            self.play(FadeIn(titulo), run_time=0.4)
            for i, c in enumerate(cajas):
                self.play(FadeIn(c), *([GrowArrow(flechas[i - 1])] if i else []), run_time=0.9)
        self.limpiar()

        self.lamina("al_cambiar y refrescar", APP, 156, 191, [
            (156, 158, "parametros(): de las variables al diccionario del backend",
             "En el código. Parámetros convierte las variables de texto en el diccionario que espera el backend: número donde se puede, "
             "texto donde no."),
            (170, 174, "al_cambiar: cancela el recálculo pendiente y programa otro",
             "Al cambiar cancela el recálculo que estuviera programado y programa uno nuevo, dentro de trescientos milisegundos. "
             "Si se teclea rápido, solo sobrevive el último."),
            (184, 189, "refrescar: calcula la estabilidad y la reparte a tres pestañas",
             "Y refrescar calcula la estabilidad y se la da a tres pestañas: Cohete, Simulación y Análisis. Cada pestaña tiene su propio "
             "método refrescar."),
            (190, 191, "Si hay error, lo dice en la barra de estado",
             "Si un campo tiene algo que no es un número, el resultado llega vacío, las pestañas conservan su último dibujo y "
             "la barra de abajo dice qué revisar."),
        ], ancla="def parametros", quitar=tuple(range(160, 169)) + tuple(range(176, 183)))

        self.lamina("simular: validar antes de lanzar", APP, 194, 204, [
            (195, 196, "Una simulación a la vez",
             "El botón naranja llama a simular. Si ya hay una simulación en curso, avisa y no hace nada."),
            (197, 200, "Los parámetros y las tres tablas",
             "Toma los parámetros y comprueba que las tres tablas existan."),
            (201, 204, "La misma validación del backend, con el mensaje en un cuadro de diálogo",
             "Y valida con la función del backend. Si algo no tiene sentido, el mensaje aparece en un cuadro de diálogo "
             "y no se lanza nada."),
        ], ancla="def simular")

        self.lamina("simular: otro proceso", APP, 206, 219, [
            (206, 213, "Desactiva el botón, limpia las pestañas y enciende la barra de progreso",
             "Si todo está bien, desactiva el botón, limpia las pestañas de resultados y enciende la barra de progreso."),
            (216, 216, "Un proceso nuevo, creado con spawn",
             "Aquí está la decisión de diseño. Crea un proceso nuevo, con el método spawn: un intérprete de Python aparte, "
             "que no comparte memoria con la ventana."),
            (217, 217, "Le encarga backend.ejecutar_simulacion, con copias de los datos",
             "A ese proceso le encarga la función ejecutar simulación del backend, con los parámetros y una copia de las rutas. "
             "Por eso el backend no puede depender de tkinter: se ejecuta en un proceso donde no hay ventana."),
            (218, 219, "Y pregunta dentro de 200 ms",
             "Y programa una pregunta para dentro de doscientos milisegundos."),
        ], ancla="self.boton_simular.configure(state=\"disabled\")")

        self.lamina("_esperar_simulacion: recoger el resultado", APP, 221, 247, [
            (222, 225, "Si no ha terminado: actualiza el reloj y vuelve a preguntar",
             "Esa pregunta es esta función. Si la tarea no ha terminado, actualiza el contador de segundos y se vuelve a programar. "
             "Mientras tanto, la ventana sigue atendiendo al usuario."),
            (226, 229, "Al terminar: cierra el proceso y reactiva el botón",
             "Cuando termina, cierra el proceso, detiene la barra y reactiva el botón."),
            (230, 237, "Si el simulador falló, el error llega aquí",
             "El resultado se pide dentro de un try. Si el simulador lanzó un error en el otro proceso, llega aquí y se muestra."),
            (238, 247, "Guarda el resultado y lo reparte a Resultados, Mapa y Cargas",
             "Si todo salió bien, guarda la tabla y el resumen, y los reparte: a Resultados y a Mapa, las dos cosas; a Cargas, el resumen."),
        ], ancla="def _esperar_simulacion", quitar=(241, 242))
