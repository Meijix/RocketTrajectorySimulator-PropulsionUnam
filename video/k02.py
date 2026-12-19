from comun import *

COMP = "Paquetes/PaqueteFisica/componentes.py"


class K02(EscenaCodigo):
    numero, nombre = "02", "Componentes"

    def escena(self):
        self.lamina("Componente: la clase base", COMP, 6, 13, [
            (7, 10, "Nombre, masa y la posición de su frente, medida desde la punta de la nariz",
             "Todo empieza con la clase Componente. Guarda tres datos: el nombre, la masa y la posición del frente de la pieza, "
             "medida desde la punta de la nariz."),
            (11, 13, "Tres resultados, en coordenadas de la propia pieza: CG, CP e inercia",
             "Y reserva lugar para tres resultados, en coordenadas de la propia pieza: el centro de gravedad, el centro de presión "
             "y el momento de inercia."),
        ], ancla="class Componente")

        self.lamina("Cono: el constructor ya calcula todo", COMP, 17, 33, [
            (20, 26, "Geometría propia: longitud, diámetro y forma",
             "Cada tipo de pieza es una subclase. El Cono, que es la nariz, añade su longitud, su diámetro y su forma."),
            (23, 23, "bottom: dónde termina la pieza",
             "Fíjate en bottom: es la posición del extremo trasero. Sirve para colocar la pieza siguiente."),
            (31, 33, "Al crear la pieza se calculan CG, CP e inercia",
             "Y el constructor termina llamando a tres métodos. Cuando la pieza existe, ya tiene calculados su centro de gravedad, "
             "su centro de presión y su inercia. No hay que acordarse de pedirlos."),
        ], ancla="class Cono")

        self.lamina("Cono: los tres cálculos", COMP, 36, 57, [
            (36, 37, "CG a tres cuartos de la longitud, desde la punta",
             "El centro de gravedad de la nariz se pone a tres cuartos de su longitud."),
            (40, 53, "El CP depende de la forma; CN vale 2 para todas",
             "El centro de presión depende de la forma: un factor para la cónica, otro para la ojiva, la parabólica y la elíptica. "
             "Una forma que no está en la lista lanza un error. El coeficiente de fuerza normal vale dos para todas."),
            (56, 57, "Inercia respecto a su propio CG",
             "Y la inercia es la de un cono, respecto a su propio centro de gravedad."),
        ], ancla="def calc_CG")

        self.lamina("Cilindro: tubos y piezas macizas", COMP, 61, 87, [
            (63, 70, "Diámetro exterior e interior",
             "El Cilindro tiene diámetro exterior e interior. Sirve para los tubos del fuselaje y, con diámetro interior cero, "
             "para las piezas macizas de adentro: aviónica, carga útil, paracaídas plegados."),
            (82, 84, "Un tubo recto no desvía el aire: CN = 0",
             "Su coeficiente de fuerza normal es cero: un tubo recto no aporta al centro de presión."),
            (86, 87, "Inercia de un cilindro hueco",
             "Y su inercia es la de un cilindro hueco, que depende de los dos radios y de la longitud."),
        ], ancla="class Cilindro", quitar=(71, 72, 73, 74))

        self.lamina("Aletas: Barrowman en el código", COMP, 130, 138, [
            (131, 133, "Barrido y largo de la línea media, a partir de la geometría",
             "Las aletas son donde están las fórmulas de Barrowman. Primero se obtiene el largo de la línea media de la aleta, "
             "a partir de la envergadura, las cuerdas y el retraso de la punta."),
            (137, 137, "Posición del CP sobre la cuerda",
             "Después, la posición del centro de presión sobre la cuerda."),
            (138, 138, "CN: factor de interferencia del cuerpo por la fórmula de las aletas",
             "Y al final el coeficiente de fuerza normal: el factor de interferencia con el cuerpo, por el término que depende "
             "del número de aletas y de su envergadura."),
        ], ancla="def calc_CP")

        self.lamina("Encadenar las piezas", "Simulador/src/XitleFile.py", 26, 37, [
            (26, 26, "La nariz empieza en cero",
             "Así se usa. Este es el archivo que define al Xitle II. La nariz empieza en la posición cero."),
            (27, 29, "Cada tubo empieza donde termina el anterior: bottom[2]",
             "Y cada tubo se coloca donde termina el anterior, leyendo su atributo bottom. Si cambia la longitud de una pieza, "
             "todas las de atrás se recorren solas."),
            (35, 37, "La cámara tiene pared gruesa; el boattail cierra",
             "La cámara de combustión tiene un diámetro interior menor, y el boattail cierra el fuselaje."),
        ], ancla="nariz = Cono", quitar=(30, 32, 34, 36))
