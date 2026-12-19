from comun import *

VUE = "Paquetes/PaqueteFisica/vuelo.py"


class K05(EscenaCodigo):
    numero, nombre = "05", "La función de derivadas"

    def escena(self):
        ec = M(r"\dot{\mathbf{y}}=f(t,\mathbf{y})", tam=56, color=ACENTO).move_to(UP * 1.2)
        firma = Mono("derivs = vuelo.fun_derivs(t, state)", tam=24).next_to(ec, DOWN, buff=0.6)
        nota = parrafo(["state   = [x, y, z, vx, vy, vz, theta, omega]", "derivs  = [vx, vy, vz, ax, ay, az, omega, alfa]"], tam=20, fuente=F_MONO, color=TENUE)
        nota.next_to(firma, DOWN, buff=0.5)
        with self.voz("Este es el centro de todo el programa: la función de derivadas. Recibe un instante y un estado de ocho números, "
                      "y devuelve la derivada de ese estado. Es lo único que los integradores necesitan conocer."):
            self.play(Write(ec), run_time=1.5)
            self.play(FadeIn(firma), run_time=0.6)
            self.wait(3.0)
            self.play(FadeIn(nota), run_time=0.8)
        self.limpiar()

        self.lamina("fun_derivs: desempacar y preparar", VUE, "def fun_derivs", "v_rel = vel - v_viento", [
            ("self.evaluaciones += 1", "self.t_actual = t", "Cuenta la evaluación y guarda el instante",
             "Lo primero es contar la evaluación: ese contador es el que mide cuánto trabajo hizo cada integrador. "
             "También guarda el instante, que los paracaídas necesitan para saber cuánto llevan abiertos."),
            ("pos = state[0:3]", "z = pos[2]", "Desempaca el estado",
             "Después desempaca el estado: posición, velocidad, ángulo de cabeceo y velocidad angular."),
            ("self.vehiculo.actualizar_masa(t)", None, "La masa, el CG y la inercia de este instante",
             "Y aquí está la llamada que vimos en el cohete: actualiza la masa, el centro de gravedad y la inercia para este instante. "
             "Está dentro de las derivadas para que todo integrador, en cada etapa, vea la masa correcta."),
            ("v_viento = self.viento.vector_en(t, z)", "v_rel = vel - v_viento", "Viento en (t, z) y velocidad respecto al aire",
             "Luego pide el viento en ese instante y a esa altura, y lo resta de la velocidad: lo que queda es la velocidad respecto al aire."),
        ], ancla="def fun_derivs")

        self.lamina("fun_derivs: fuerzas, riel y resultado", VUE, "Dvec, Nvec = self.calc_aero(pos, v_rel, theta)", "return derivs", [
            ("Dvec, Nvec = self.calc_aero", "Tvec = self.calc_empuje", "Arrastre, normal y empuje, como vectores",
             "Con eso calcula tres vectores de fuerza: el arrastre y la normal, que dependen del aire, y el empuje."),
            ("grav = calc_gravedad", "Gvec = np.array", "Gravedad: a la altura sobre el nivel del mar",
             "La gravedad se evalúa a la altura sobre el nivel del mar: la del cohete más la altitud del sitio."),
            ("accel = Gvec", None, "Segunda ley de Newton",
             "Y la aceleración es la segunda ley de Newton en una línea: gravedad más la suma de las fuerzas entre la masa."),
            ("if self.en_riel(pos)", "self.accangular(theta", "En el riel: sin giro y solo a lo largo del eje. Fuera: aceleración angular",
             "Aquí se decide el giro. Si el cohete sigue en el riel, la velocidad y la aceleración angular son cero, y la aceleración se "
             "restringe al eje. Si ya salió, se calcula la aceleración angular."),
            ("derivs = np.concatenate", "return derivs", "La derivada: velocidad, aceleración, omega y aceleración angular",
             "El resultado es un arreglo de ocho números, en el mismo orden que el estado: la velocidad, la aceleración, "
             "la velocidad angular y la aceleración angular."),
        ], ancla="Dvec, Nvec")

        self.lamina("calc_arrastre_normal: las magnitudes", VUE, "def calc_arrastre_normal", "return f_arrastre, f_normal, Cd, mach", [
            ("_, rho, _, cs = self.atmosfera.calc_propiedades", "Cd = self.vehiculo.calc_Cd(mach)", "Densidad y velocidad del sonido; Mach; Cd de la tabla",
             "Las magnitudes salen de esta función. Pide a la atmósfera la densidad y la velocidad del sonido, calcula el número de Mach "
             "y con él interpola el coeficiente de arrastre de la tabla."),
            ("f_arrastre = (0.5", None, "Arrastre: ½ ρ v² A Cd",
             "El arrastre es la fórmula de siempre: un medio de la densidad por la velocidad al cuadrado, por el área y el coeficiente."),
            ("f_normal = (0.5", None, "Normal: ½ ρ v² A CN |sen α|",
             "La fuerza normal es igual, con el coeficiente de fuerza normal y el valor absoluto del seno del ángulo de ataque."),
            ("f_paracaidas = 0.0", "self.fuerza_paracaidas = f_paracaidas", "Cada paracaídas abierto suma su arrastre",
             "Y si hay paracaídas abiertos, cada uno suma su arrastre, con el área que tenga en ese momento del inflado. "
             "Esa fuerza se guarda aparte, porque de ahí sale la carga de apertura."),
        ], ancla="def calc_arrastre_normal")

        self.lamina("calc_aero: las direcciones", VUE, "def calc_aero", "return Dvec, Nvec", [
            ("if np.linalg.norm(v_rel) == 0", "return np.zeros(3), np.zeros(3)", "Sin velocidad relativa, o fuera de la atmósfera: cero",
             "Esta otra función pone las direcciones. Si no hay velocidad respecto al aire, o el cohete está por encima de la atmósfera "
             "definida, devuelve cero."),
            ("Dvec = - Dmag * v_rel_hat", None, "El arrastre va contra la velocidad relativa",
             "El arrastre apunta contra la velocidad relativa."),
            ("v_plano = math.hypot", "Nvec = Nmag * Nhat", "La normal: perpendicular a la velocidad, en el plano de cabeceo, del lado que endereza",
             "La normal es perpendicular a esa velocidad, dentro del plano de cabeceo. El signo lo da el seno del ángulo de ataque, "
             "y no el ángulo mismo, porque el ángulo no está acotado y puede dar varias vueltas."),
        ], ancla="def calc_aero")

        self.lamina("accangular: el giro", VUE, "palanca_b = self.vehiculo.CP - self.vehiculo.CG", "return palanca, accang, Torca", [
            ("palanca_b = self.vehiculo.CP - self.vehiculo.CG", "palanca = M_rot @ palanca_b", "Brazo de palanca: del CG al CP, girado a coordenadas del suelo",
             "Para el giro se necesita el brazo de palanca: el vector que va del centro de gravedad al centro de presión. "
             "Está en coordenadas del cohete, así que se gira con una matriz a coordenadas del suelo."),
            ("tau_D = np.cross(palanca, Dvec)", "tau_N = np.cross(palanca, Nvec)", "Torca del arrastre y de la normal",
             "La torca es el producto cruz de ese brazo con cada fuerza aerodinámica."),
            ("Torca = -tau_tot[1]", None, "Se toma la componente perpendicular al plano de vuelo",
             "De la torca total interesa una sola componente, la perpendicular al plano de vuelo."),
            ("if self.amortiguamiento", "Torca += self.torca_amortiguamiento", "Más el amortiguamiento del cabeceo",
             "A eso se suma el amortiguamiento, que se puede apagar con una bandera."),
            ("accang = Torca / self.vehiculo.Ix", None, "Aceleración angular: torca entre inercia",
             "Y la aceleración angular es la torca entre el momento de inercia, que ya está actualizado para este instante."),
        ], ancla="palanca_b", quitar=())

        self.lamina("torca_amortiguamiento", VUE, "c_aero = 0.0", "return -(c_aero + c_chorro) * omega", [
            ("c_aero = 0.0", "self.vehiculo.coef_amortiguamiento_aero()", "Aerodinámico: ½ ρ v A por la suma de CN·d²",
             "El amortiguamiento tiene dos coeficientes. El aerodinámico: un medio de la densidad, por la velocidad, por el área, "
             "por un factor geométrico que el cohete calcula sumando sobre sus piezas."),
            ("c_chorro = 0.0", "self.vehiculo.flujo_masico(t) * brazo_tobera**2", "Del chorro: flujo másico por distancia de la tobera al CG, al cuadrado",
             "Y el del chorro: el flujo de masa del motor por el cuadrado de la distancia de la tobera al centro de gravedad."),
            ("return -(c_aero + c_chorro) * omega", None, "Siempre contra la velocidad angular",
             "El momento resultante siempre se opone a la velocidad angular."),
        ], ancla="c_aero = 0.0")

        self.lamina("restringir_al_riel", VUE, "def en_riel", "return a_eje * eje", [
            ("def en_riel", "return np.linalg.norm(pos) <= self.vehiculo.riel.longitud", "En el riel: mientras no haya recorrido su longitud",
             "El riel son dos funciones cortas. La primera pregunta si el cohete sigue en el riel: si su distancia al origen "
             "no pasa de la longitud del riel."),
            ("eje = np.array", "a_eje = float(np.dot(accel, eje))", "Solo queda la componente de la aceleración a lo largo del eje",
             "La segunda proyecta la aceleración sobre el eje del riel. Todo lo perpendicular se descarta: lo absorbe el riel."),
            ("en_la_base = ", "a_eje = 0.0", "En la base y sin empuje suficiente: no se mueve",
             "Y si el cohete está en la base y esa aceleración es negativa, se pone en cero. Así el cohete espera, quieto, "
             "hasta que el empuje vence al peso."),
        ], ancla="def en_riel")
