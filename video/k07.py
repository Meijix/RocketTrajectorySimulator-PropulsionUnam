from comun import *

VUE = "Paquetes/PaqueteFisica/vuelo.py"


class K07(EscenaCodigo):
    numero, nombre = "07", "El ciclo de simulación"

    def escena(self):
        firma = Mono("tiempos, sim, ... = vuelo.simular_vuelo(estado, t_max, dt, dt_out, integrador)", tam=19)
        caber(firma, 13.0).move_to(UP * 1.6)
        fases = VGroup(*[caja_texto(t, tam=20, borde=col, margen=0.28) for t, col in
                         [("1 · Reiniciar", TENUE), ("2 · Integrar", ACENTO), ("3 · Recalcular todo\nsobre la trayectoria", AZUL), ("4 · Devolver\n19 listas", VERDE)]])
        fases.arrange(RIGHT, buff=0.6).move_to(DOWN * 0.6)
        flechas = VGroup(*[flecha(fases[i].get_right(), fases[i + 1].get_left(), color=TENUE) for i in range(3)])
        with self.voz("La función que corre un vuelo completo es simular vuelo. Recibe el estado inicial, el tiempo máximo, el paso, "
                      "el intervalo de salida y el nombre del integrador. Hace cuatro cosas, en orden."):
            self.play(FadeIn(firma), run_time=0.8)
            self.wait(4.5)
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.15) for f in fases], lag_ratio=0.5), FadeIn(flechas), run_time=3.0)
        self.limpiar()

        self.lamina("simular_vuelo: reiniciar y elegir el ciclo", VUE, 509, 531, [
            (509, 518, "Borra los eventos y cierra los paracaídas",
             "Primero deja todo como nuevo: borra los tiempos de los eventos y cierra los paracaídas. Así el mismo objeto puede simular "
             "varios vuelos seguidos."),
            (519, 522, "Masa en t = 0, ráfagas nuevas y contadores en cero",
             "Pone la masa del instante cero, reinicia las ráfagas y pone en cero los contadores de pasos y de evaluaciones."),
            (524, 531, "Integradores propios o de SciPy: dos ciclos distintos",
             "Y según el nombre del integrador elige uno de dos ciclos: el de los métodos propios o el de SciPy. "
             "Un nombre desconocido lanza un error."),
        ], ancla="self.tiempo_salida_riel = None", quitar=(525, 528))

        self.lamina("_integrar_propio: el paso", VUE, "while t < t_max - eps:", "altitud = nuevo_estado[2]", [
            ("next_tout = min(n_out * dt_out, t_max)", "h = next_tout - t", "El paso nunca cruza un tiempo de salida",
             "El ciclo propio avanza paso a paso. Antes de cada paso mira cuál es el siguiente tiempo de salida, y recorta el paso "
             "para caer exactamente ahí."),
            ("nuevo_estado, usado = Integracion.step(t, estado, h)", "t_nuevo = t + usado", "Un paso del integrador",
             "Da el paso, llamando a step, y avanza el tiempo con el paso que realmente se usó."),
            ("if adaptativo:", "dt_siguiente = Integracion.dt_sugerido", "En RKF45: el paso sugerido para la siguiente vuelta",
             "Si el método es adaptativo, toma el paso que el integrador sugiere para la siguiente vuelta."),
        ], ancla="while t < t_max")

        self.lamina("_integrar_propio: los eventos", VUE, "if self.tiempo_apogeo is None and altitud > 5", "n_out += 1", [
            ("if self.tiempo_apogeo is None and altitud > 5", "self._en_apogeo(t_nuevo, nuevo_estado)", "Apogeo: el primer paso en que la altura baja",
             "Después de cada paso revisa los eventos. El apogeo es el primer paso, por encima de cinco metros, en que la altura disminuye."),
            ("elif self.tiempo_apogeo is not None", "self._abrir_main(t_nuevo, nuevo_estado)", "Principal: al bajar por su altura de despliegue",
             "Después del apogeo, si hay paracaídas principal pendiente y el cohete ya bajó a su altura de despliegue, lo abre."),
            ("if altitud < 0 and t_nuevo > 1", "break", "Impacto: interpola dentro del paso hasta z = 0 y termina",
             "Si la altura ya es negativa, hubo impacto dentro del paso. Interpola linealmente para encontrar el instante en que la altura "
             "vale cero, guarda ese punto y sale del ciclo."),
            ("if en_salida:", "n_out += 1", "Solo se guardan los puntos que caen en un tiempo de salida",
             "Y solo guarda el estado cuando el paso cayó en un tiempo de salida. Por eso el archivo de resultados tiene puntos "
             "igualmente espaciados aunque el paso varíe."),
        ], ancla="if self.tiempo_apogeo is None")

        self.lamina("_integrar_scipy: una fase por evento", VUE, "while t0 < t_max:", "dense_output=True)", [
            ("fase = []", "fase.append((\"impacto\"", "Eventos de la fase: apogeo, o altura del principal; y siempre el impacto",
             "El ciclo de SciPy trabaja por fases. Para cada fase arma su lista de eventos: el apogeo si todavía no ocurre; si ya ocurrió "
             "y hay principal pendiente, su altura de despliegue; y siempre, el impacto."),
            ("primer_paso = min(dt, cota, t_max - t0)", None, "El primer paso es pequeño: el dt configurado",
             "El primer paso de cada fase es el paso configurado. Es la guía para que el método no arranque con un paso enorme."),
            ("solucion = solve_ivp", "dense_output=True)", "solve_ivp con eventos terminales, tolerancias y salida densa",
             "Y llama a solve_ivp con la función de derivadas, los eventos, las tolerancias, el paso máximo y la salida densa activada."),
        ], ancla="while t0 < t_max")

        self.lamina("_integrar_scipy: los puntos de salida", VUE, "ultimo = int(np.ceil", "t0, y0 = t_fin, solucion.y[:, -1]", [
            ("ultimo = int(np.ceil", "n_out = ultimo + 1", "Puntos de salida: con el interpolante del método, sin acortar pasos",
             "Los puntos de salida no vienen de los pasos, sino de la salida densa: el interpolante continuo del método, "
             "evaluado en los múltiplos del intervalo de salida."),
            ("tiempos.append(float(t_fin))", "t0, y0 = t_fin, solucion.y[:, -1]", "Más el instante exacto del evento; ahí empieza la fase siguiente",
             "Se añade el instante exacto en que terminó la fase, y ese estado es el punto de partida de la siguiente."),
        ], ancla="ultimo = int")

        self.lamina("_integrar_scipy: qué evento ocurrió", VUE, "ocurridos = [nombre", "break   # se alcanzo t_max sin eventos", [
            ("ocurridos = [nombre", None, "Los eventos que se dispararon en esta fase",
             "Luego mira qué evento terminó la fase."),
            ("if \"impacto\" in ocurridos", "break", "Impacto: guarda el tiempo y termina",
             "Con el impacto, guarda el tiempo y sale del ciclo."),
            ("if \"apogeo\" in ocurridos", "self._abrir_main(t0, y0)", "Apogeo o altura del principal: abre el paracaídas y sigue",
             "Con el apogeo, registra el apogeo y abre el drogue. Con la altura del principal, lo abre. En los dos casos vuelve al "
             "inicio del ciclo, y la fase siguiente ya se integra con el paracaídas abierto."),
        ], ancla="ocurridos = ")

        self.lamina("Los eventos y la apertura", VUE, "def _evento_apogeo", "self._abrir_main(t, estado)", [
            ("def _evento_apogeo", "return state[5] if state[2] > 5 else 1.0", "Apogeo: la velocidad vertical cruza cero, por encima de 5 m",
             "Los eventos son funciones que cambian de signo. El del apogeo devuelve la velocidad vertical, pero solo por encima de "
             "cinco metros, para no confundirlo con el arranque, cuando el cohete también está quieto."),
            ("def _evento_impacto", "return state[2] if t > 1 else 1.0", "Impacto: la altura cruza cero, después del primer segundo",
             "El del impacto devuelve la altura, después del primer segundo."),
            ("def _en_apogeo", "self._abrir_main(t, estado)", "En el apogeo: guarda el tiempo y la altura, y abre el drogue",
             "Y esta función es la que se ejecuta en el apogeo: guarda el tiempo y la altura, activa el drogue y registra con qué "
             "velocidad se abrió, porque de ella depende el tiempo de llenado."),
        ], ancla="def _evento_apogeo")

        self.lamina("Después de integrar: recalcular sobre la trayectoria", VUE, 543, 558, [
            (543, 548, "Recorre cada punto guardado",
             "Al terminar la integración solo se tienen tiempos y estados. Para tener las fuerzas, el Mach o el ángulo de ataque, "
             "la función recorre cada punto guardado."),
            (550, 558, "Repone la masa, los paracaídas y el viento de ese instante",
             "En cada punto repone lo mismo que vio el integrador: la masa de ese instante, qué paracaídas estaban abiertos "
             "y el viento. Como el viento es función del tiempo, da exactamente el mismo valor que durante la integración."),
        ], ancla="for t, estado in zip(tiempos, sim)")

        self.lamina("El resultado: diecinueve listas", VUE, 577, 600, [
            (577, 579, "Las mismas funciones que usó la integración",
             "Y calcula las fuerzas con las mismas funciones que usó la integración. No hay un segundo modelo para los resultados."),
            (590, 594, "Aceleración y giro, con la misma regla del riel",
             "La aceleración se recalcula igual, con la misma restricción del riel."),
            (600, 600, "Tiempos, estados y diecisiete listas más, en un orden fijo",
             "Al final devuelve una tupla de diecinueve listas en un orden fijo: tiempos, estados, centros de presión y de gravedad, "
             "masa, viento, los tres vectores de fuerza, aceleraciones, ángulos, torcas, coeficiente de arrastre y Mach."),
        ], ancla="Tvec = self.calc_empuje", quitar=(580, 581, 582, 583, 584, 585, 595, 596, 597, 598))
