# Guion del video del código

Texto de la narración, capítulo por capítulo, tal como aparece en los subtítulos.

## K00

Este video recorre el código del simulador de vuelo de cohetes de Propulsión UNAM por dentro: qué función hace qué, cómo lo hace y por qué está escrita así.

Todo el código que aparece en pantalla es el real: se lee de los archivos del repositorio, con sus números de línea. Solo se omiten los comentarios y las líneas en blanco.

Tiene dos partes. La primera es la biblioteca: la física, los integradores y la forma en que se guardan los resultados. La segunda es la interfaz gráfica: cómo junta los datos, cómo lanza la simulación y cómo dibuja.

El hilo conductor es una sola simulación: la vamos a seguir desde que se arma el cohete hasta que la ventana dibuja las gráficas.


## K01

Empecemos por el mapa. La biblioteca está en la carpeta Paquetes, y su centro es la física. Un cohete se arma con componentes: la clase Cohete recibe un diccionario de piezas y las suma.

Alrededor están el entorno y la plataforma: la atmósfera, el viento y el riel. Son clases independientes; ninguna sabe de las otras.

Quien las junta es la clase Vuelo. Recibe un cohete, una atmósfera y un viento, contiene las ecuaciones de movimiento y el ciclo de simulación, y usa los integradores.

Los integradores propios están en un archivo, y el catálogo de los nueve métodos en otro. Las cargas estructurales trabajan sobre un vuelo ya simulado, y la comprobación de resistencia, sobre esas cargas.

Las flechas van en un solo sentido. La física no importa nada de la interfaz, y por eso se puede usar sola.

La carpeta Simulador es todo lo que usa esa biblioteca. Hay dos caminos para llegar a ella. El primero son los scripts: un archivo define al Xitle II pieza por pieza, otro fija las condiciones del lanzamiento, y un tercero corre el vuelo y guarda los resultados.

El segundo camino es la interfaz. Entre la ventana y la biblioteca hay un solo módulo, el backend: convierte lo que hay en los formularios en objetos del simulador, corre el vuelo y devuelve tablas.

Las pruebas y los experimentos del artículo entran por ese mismo backend. Así ejercitan exactamente el mismo camino que la ventana.


## K02

Todo empieza con la clase Componente. Guarda tres datos: el nombre, la masa y la posición del frente de la pieza, medida desde la punta de la nariz.

Y reserva lugar para tres resultados, en coordenadas de la propia pieza: el centro de gravedad, el centro de presión y el momento de inercia.

Cada tipo de pieza es una subclase. El Cono, que es la nariz, añade su longitud, su diámetro y su forma.

Fíjate en bottom: es la posición del extremo trasero. Sirve para colocar la pieza siguiente.

Y el constructor termina llamando a tres métodos. Cuando la pieza existe, ya tiene calculados su centro de gravedad, su centro de presión y su inercia. No hay que acordarse de pedirlos.

El centro de gravedad de la nariz se pone a tres cuartos de su longitud.

El centro de presión depende de la forma: un factor para la cónica, otro para la ojiva, la parabólica y la elíptica. Una forma que no está en la lista lanza un error. El coeficiente de fuerza normal vale dos para todas.

Y la inercia es la de un cono, respecto a su propio centro de gravedad.

El Cilindro tiene diámetro exterior e interior. Sirve para los tubos del fuselaje y, con diámetro interior cero, para las piezas macizas de adentro: aviónica, carga útil, paracaídas plegados.

Su coeficiente de fuerza normal es cero: un tubo recto no aporta al centro de presión.

Y su inercia es la de un cilindro hueco, que depende de los dos radios y de la longitud.

Las aletas son donde están las fórmulas de Barrowman. Primero se obtiene el largo de la línea media de la aleta, a partir de la envergadura, las cuerdas y el retraso de la punta.

Después, la posición del centro de presión sobre la cuerda.

Y al final el coeficiente de fuerza normal: el factor de interferencia con el cuerpo, por el término que depende del número de aletas y de su envergadura.

Así se usa. Este es el archivo que define al Xitle II. La nariz empieza en la posición cero.

Y cada tubo se coloca donde termina el anterior, leyendo su atributo bottom. Si cambia la longitud de una pieza, todas las de atrás se recorren solas.

La cámara de combustión tiene un diámetro interior menor, y el boattail cierra el fuselaje.


## K03

La clase Cohete recibe un diccionario con todas las piezas, otro con las externas, las rutas de tres tablas y el riel de lanzamiento.

En el constructor suma las piezas: calcula el área de referencia, la masa, el momento de inercia, el centro de presión y el coeficiente de fuerza normal del cohete completo.

La longitud total es la posición del extremo del boattail. Por eso el diccionario tiene que traer una pieza con ese nombre.

Y al final lee las tablas: empuje, masa del motor y coeficiente de arrastre.

La masa total es una suma sobre el diccionario de componentes.

El centro de gravedad es el promedio pesado. Cada pieza aporta su posición más su centro de gravedad local, multiplicado por su masa.

Y el momento de inercia usa el teorema de ejes paralelos: la inercia propia de cada pieza, más su masa por el cuadrado de su distancia al centro de gravedad del cohete.

El centro de presión es el mismo promedio, pero pesado por el coeficiente de fuerza normal. Las piezas con coeficiente cero, los tubos, simplemente no cuentan.

Y el coeficiente del cohete es la suma de los de sus piezas.

Las tablas se leen con pandas. De la curva de empuje sale el instante en que se apaga el motor: el último tiempo de la tabla.

La tabla de masa trae, contra el tiempo, la masa de oxidante y la de combustible.

Después se copian a arreglos de NumPy. ¿Por qué? Porque se van a interpolar en cada evaluación de las derivadas, miles de veces por vuelo, y con arreglos es mucho más rápido que con una tabla de pandas.

El impulso total es la integral de la curva, con la regla del trapecio.

Aquí está la decisión sobre la masa. Si la tabla de masa y la curva de empuje difieren en su duración más de cinco por ciento, se enciende una bandera: masa según impulso.

En ese caso se calcula, para cada punto de la curva, qué fracción del impulso total se ha entregado hasta ahí. Es un arreglo que va de cero a uno.

Y se imprime un aviso, para que quien corra el programa sepa que la escala de tiempo de la tabla de masa no se está usando.

Esta función pone la masa del propelente para un instante dado. Con la bandera encendida, interpola la fracción de impulso y va de la masa inicial a la final de la tabla.

Si las tablas duran lo mismo, interpola la tabla de masa tal cual.

La misma función cambia después la forma. La longitud del oxidante se reduce en proporción a la masa que queda, y su posición se recorre para que el fondo no se mueva.

El radio interior del grano crece según la masa que queda.

Y se recalcula la inercia propia de las dos piezas, porque cambiaron su masa y su forma.

Lo que el vuelo llama es esta función, de cuatro líneas: actualiza el propelente, y vuelve a sumar la masa, el centro de gravedad y la inercia. El centro de presión no se recalcula, porque no depende de la masa.

El paracaídas es una clase pequeña. Guarda su coeficiente de arrastre, su área y las constantes del modelo de inflado. El diámetro nominal se deduce del área.

El tiempo de llenado usa la relación empírica de Knacke, que está en pies; por eso divide entre la constante PIE. Con constante cero, la apertura es instantánea, y hay un tope de tres segundos.

Y el área de arrastre crece con la sexta potencia del tiempo transcurrido, hasta llegar al valor completo. El vuelo le pregunta cuánto tiempo lleva abierto.


## K04

La atmósfera estándar es una tabla de ocho capas. Para cada una: la altura a la que empieza, su presión, su temperatura y cuánto cambia la temperatura por metro.

El constructor guarda la altitud del sitio y la desviación de temperatura del día. Y calcula h max: la altura, medida desde el sitio, hasta la que la atmósfera está definida.

La presión de referencia es la del sitio. Si no se dio una medida, se calcula la estándar a esa altitud, integrando desde el nivel del mar.

Esta función integra el equilibrio hidrostático. Parte de una altura con presión conocida y avanza hacia la altura pedida, hacia arriba o hacia abajo, deteniéndose en el límite de cada capa.

En cada tramo usa una de dos fórmulas. Si la capa es isoterma, la presión cae de forma exponencial. Si tiene gradiente de temperatura, cae como una potencia del cociente de temperaturas.

El vuelo solo llama a esta función. La altura llega medida desde el sitio; se le suma la altitud del sitio y se convierte a altura geopotencial.

Luego, cuatro líneas: la temperatura de la capa más la desviación del día; la presión, integrada desde el sitio; la densidad, por gas ideal; y la velocidad del sonido.

Devuelve una tupla de cuatro valores. Quien la llama toma los que necesita.

El viento guarda un generador de números aleatorios, creado con la semilla, y una lista de muestras que empieza vacía.

Si hay un perfil con la altura, se ordena y se guarda por componentes: la parte en x y la parte en y de cada nivel. Así se interpolan componentes y no ángulos, que darían saltos al pasar de trescientos sesenta a cero.

Esta es la función clave. Divide el tiempo entre el intervalo de ráfaga: la parte entera dice entre qué dos muestras está, y el resto, qué tan cerca de cada una.

Si esas muestras todavía no existen, las sortea y las agrega a la lista. Si ya existen, no sortea nada.

Después interpola linealmente entre las dos. Por eso pedir dos veces el mismo instante da exactamente el mismo viento, que es lo que necesita un integrador.

Y arma el vector: el viento base a la altura del cohete, más la ráfaga interpolada.

Al empezar cada simulación se vacía la lista. Si hay semilla, el generador se crea de nuevo con ella, y la serie de ráfagas se repite idéntica. Sin semilla, cada corrida sortea una serie distinta.


## K05

Este es el centro de todo el programa: la función de derivadas. Recibe un instante y un estado de ocho números, y devuelve la derivada de ese estado. Es lo único que los integradores necesitan conocer.

Lo primero es contar la evaluación: ese contador es el que mide cuánto trabajo hizo cada integrador. También guarda el instante, que los paracaídas necesitan para saber cuánto llevan abiertos.

Después desempaca el estado: posición, velocidad, ángulo de cabeceo y velocidad angular.

Y aquí está la llamada que vimos en el cohete: actualiza la masa, el centro de gravedad y la inercia para este instante. Está dentro de las derivadas para que todo integrador, en cada etapa, vea la masa correcta.

Luego pide el viento en ese instante y a esa altura, y lo resta de la velocidad: lo que queda es la velocidad respecto al aire.

Con eso calcula tres vectores de fuerza: el arrastre y la normal, que dependen del aire, y el empuje.

La gravedad se evalúa a la altura sobre el nivel del mar: la del cohete más la altitud del sitio.

Y la aceleración es la segunda ley de Newton en una línea: gravedad más la suma de las fuerzas entre la masa.

Aquí se decide el giro. Si el cohete sigue en el riel, la velocidad y la aceleración angular son cero, y la aceleración se restringe al eje. Si ya salió, se calcula la aceleración angular.

El resultado es un arreglo de ocho números, en el mismo orden que el estado: la velocidad, la aceleración, la velocidad angular y la aceleración angular.

Las magnitudes salen de esta función. Pide a la atmósfera la densidad y la velocidad del sonido, calcula el número de Mach y con él interpola el coeficiente de arrastre de la tabla.

El arrastre es la fórmula de siempre: un medio de la densidad por la velocidad al cuadrado, por el área y el coeficiente.

La fuerza normal es igual, con el coeficiente de fuerza normal y el valor absoluto del seno del ángulo de ataque.

Y si hay paracaídas abiertos, cada uno suma su arrastre, con el área que tenga en ese momento del inflado. Esa fuerza se guarda aparte, porque de ahí sale la carga de apertura.

Esta otra función pone las direcciones. Si no hay velocidad respecto al aire, o el cohete está por encima de la atmósfera definida, devuelve cero.

El arrastre apunta contra la velocidad relativa.

La normal es perpendicular a esa velocidad, dentro del plano de cabeceo. El signo lo da el seno del ángulo de ataque, y no el ángulo mismo, porque el ángulo no está acotado y puede dar varias vueltas.

Para el giro se necesita el brazo de palanca: el vector que va del centro de gravedad al centro de presión. Está en coordenadas del cohete, así que se gira con una matriz a coordenadas del suelo.

La torca es el producto cruz de ese brazo con cada fuerza aerodinámica.

De la torca total interesa una sola componente, la perpendicular al plano de vuelo.

A eso se suma el amortiguamiento, que se puede apagar con una bandera.

Y la aceleración angular es la torca entre el momento de inercia, que ya está actualizado para este instante.

El amortiguamiento tiene dos coeficientes. El aerodinámico: un medio de la densidad, por la velocidad, por el área, por un factor geométrico que el cohete calcula sumando sobre sus piezas.

Y el del chorro: el flujo de masa del motor por el cuadrado de la distancia de la tobera al centro de gravedad.

El momento resultante siempre se opone a la velocidad angular.

El riel son dos funciones cortas. La primera pregunta si el cohete sigue en el riel: si su distancia al origen no pasa de la longitud del riel.

La segunda proyecta la aceleración sobre el eje del riel. Todo lo perpendicular se descarta: lo absorbe el riel.

Y si el cohete está en la base y esa aceleración es negativa, se pone en cero. Así el cohete espera, quieto, hasta que el empuje vence al peso.


## K06

Todos los integradores propios tienen la misma forma. Se construyen con la función de derivadas, y la guardan.

Y tienen un solo método, step. Recibe el instante, el estado y el paso, y devuelve el estado nuevo junto con el paso que realmente dio. Euler es una línea: el estado más el paso por la derivada.

Runge-Kutta cuatro llama cuatro veces a la función de derivadas en cada paso: al inicio, dos veces a la mitad y una al final. Por eso importa que el viento y la masa sean funciones del tiempo: se piden en instantes intermedios.

El estado nuevo usa el promedio pesado de las cuatro pendientes.

Los métodos adaptativos comparten una clase base. Su step es un ciclo. Hace un intento, que devuelve la solución y una estimación de su error.

Ese error se divide entre la tolerancia de cada variable, y se toma el mayor. Si el resultado es menor que uno, el paso cumple.

Con el error se calcula el factor por el que conviene multiplicar el paso, acotado para que no cambie de golpe.

Si cumple, se acepta, y el paso recomendado para la siguiente llamada queda guardado en un atributo.

Si no cumple, se cuenta un rechazo, se reduce el paso y se repite. Por eso la función de derivadas puede ser llamada dos veces con el mismo instante.

Runge-Kutta-Fehlberg solo tiene que definir su intento. Los coeficientes de Fehlberg están como atributos de la clase: los nodos, la matriz y dos renglones de pesos, uno de orden cuatro y otro de orden cinco.

El intento calcula las seis etapas en un ciclo, cada una a partir de las anteriores.

Y arma dos soluciones con las mismas etapas. Devuelve la de orden cinco, y la diferencia entre las dos como estimación del error.

El catálogo vive en otro archivo. Cada método es un registro inmutable con su nombre corto, la clave con la que se elige en el simulador, su nombre en la literatura, su orden, si es de paso fijo o adaptativo, de dónde viene y, si es propio, su clase.

Aquí están los nueve. Los cuatro propios llevan su clase.

Los cinco de SciPy no llevan clase: su clave es el nombre que pide solve_ivp.

Y aquí está resuelta la confusión de nombres. El método se llama DOPRI5, Dormand-Prince cinco cuatro; su clave es RK45, porque así lo llama SciPy.

De ese diccionario se derivan tres listas: los de paso fijo, los adaptativos y las claves de vuelo. La interfaz y las pruebas leen esas listas, no escriben los nombres a mano.

La función resolver integra cualquier problema con cualquier método del catálogo. Lo busca por nombre, y si es de paso fijo exige el paso.

Envuelve la función del usuario en otra que cuenta las llamadas: de ahí sale el número de evaluaciones.

Si el método es de SciPy, llama a solve_ivp con su clave.

Si es propio, usa su propio ciclo, que llama a step hasta llegar al final o hasta un evento.

Todo eso se repite tres veces y se conserva la corrida más rápida, para que el tiempo de cómputo no dependa de lo que estuviera haciendo la computadora.


## K07

La función que corre un vuelo completo es simular vuelo. Recibe el estado inicial, el tiempo máximo, el paso, el intervalo de salida y el nombre del integrador. Hace cuatro cosas, en orden.

Primero deja todo como nuevo: borra los tiempos de los eventos y cierra los paracaídas. Así el mismo objeto puede simular varios vuelos seguidos.

Pone la masa del instante cero, reinicia las ráfagas y pone en cero los contadores de pasos y de evaluaciones.

Y según el nombre del integrador elige uno de dos ciclos: el de los métodos propios o el de SciPy. Un nombre desconocido lanza un error.

El ciclo propio avanza paso a paso. Antes de cada paso mira cuál es el siguiente tiempo de salida, y recorta el paso para caer exactamente ahí.

Da el paso, llamando a step, y avanza el tiempo con el paso que realmente se usó.

Si el método es adaptativo, toma el paso que el integrador sugiere para la siguiente vuelta.

Después de cada paso revisa los eventos. El apogeo es el primer paso, por encima de cinco metros, en que la altura disminuye.

Después del apogeo, si hay paracaídas principal pendiente y el cohete ya bajó a su altura de despliegue, lo abre.

Si la altura ya es negativa, hubo impacto dentro del paso. Interpola linealmente para encontrar el instante en que la altura vale cero, guarda ese punto y sale del ciclo.

Y solo guarda el estado cuando el paso cayó en un tiempo de salida. Por eso el archivo de resultados tiene puntos igualmente espaciados aunque el paso varíe.

El ciclo de SciPy trabaja por fases. Para cada fase arma su lista de eventos: el apogeo si todavía no ocurre; si ya ocurrió y hay principal pendiente, su altura de despliegue; y siempre, el impacto.

El primer paso de cada fase es el paso configurado. Es la guía para que el método no arranque con un paso enorme.

Y llama a solve_ivp con la función de derivadas, los eventos, las tolerancias, el paso máximo y la salida densa activada.

Los puntos de salida no vienen de los pasos, sino de la salida densa: el interpolante continuo del método, evaluado en los múltiplos del intervalo de salida.

Se añade el instante exacto en que terminó la fase, y ese estado es el punto de partida de la siguiente.

Luego mira qué evento terminó la fase.

Con el impacto, guarda el tiempo y sale del ciclo.

Con el apogeo, registra el apogeo y abre el drogue. Con la altura del principal, lo abre. En los dos casos vuelve al inicio del ciclo, y la fase siguiente ya se integra con el paracaídas abierto.

Los eventos son funciones que cambian de signo. El del apogeo devuelve la velocidad vertical, pero solo por encima de cinco metros, para no confundirlo con el arranque, cuando el cohete también está quieto.

El del impacto devuelve la altura, después del primer segundo.

Y esta función es la que se ejecuta en el apogeo: guarda el tiempo y la altura, activa el drogue y registra con qué velocidad se abrió, porque de ella depende el tiempo de llenado.

Al terminar la integración solo se tienen tiempos y estados. Para tener las fuerzas, el Mach o el ángulo de ataque, la función recorre cada punto guardado.

En cada punto repone lo mismo que vio el integrador: la masa de ese instante, qué paracaídas estaban abiertos y el viento. Como el viento es función del tiempo, da exactamente el mismo valor que durante la integración.

Y calcula las fuerzas con las mismas funciones que usó la integración. No hay un segundo modelo para los resultados.

La aceleración se recalcula igual, con la misma restricción del riel.

Al final devuelve una tupla de diecinueve listas en un orden fijo: tiempos, estados, centros de presión y de gravedad, masa, viento, los tres vectores de fuerza, aceleraciones, ángulos, torcas, coeficiente de arrastre y Mach.


## K08

¿Dónde viven los datos? Hay tres momentos. Lo que entra son archivos de texto: tres tablas CSV, y dos archivos JSON con las condiciones del día y los materiales.

Durante la corrida todo está en memoria. La biblioteca devuelve una tupla de listas. La interfaz la convierte en una tabla de pandas y un diccionario de resumen.

Y lo que sale depende del camino. Los scripts escriben una carpeta por corrida. La interfaz no escribe nada por su cuenta: exporta cuando se le pide.

La entrada más sencilla. Las condiciones del día son un archivo JSON, que se lee tal cual a un diccionario.

De ese diccionario salen los tres argumentos de la atmósfera: la altitud del sitio, la desviación de temperatura y la presión.

Y los niveles de viento se convierten: de altitud sobre el nivel del mar a altura sobre el sitio, y de la dirección meteorológica, de dónde viene el viento, al ángulo que usa el simulador.

En los scripts, la tupla se desarma a mano. Los estados se separan en posiciones, velocidades, ángulo y velocidad angular.

De cada vector de fuerza se saca su magnitud.

Y sus componentes, una por columna, porque un archivo CSV no guarda bien vectores.

La función que guarda arma una tabla de pandas con treinta y ocho columnas y decide la carpeta: el tipo de vuelo, el integrador y un número que hoy siempre es cien. Por ejemplo, VueloLibre, RK45, cien.

Si la carpeta no existe, la crea.

Y escribe datos punto CSV. Una corrida nueva con el mismo integrador reemplaza a la anterior.

El resumen es un diccionario pequeño. El nombre y el diámetro salen del cohete; los tiempos de los eventos, del objeto Vuelo, que los fue guardando durante la simulación.

Y los máximos: la altura, la velocidad y las aceleraciones lineal y angular.

En la interfaz, el backend hace lo mismo pero en memoria. Arma una tabla con el tiempo y el estado, con el ángulo convertido a grados.

Añade magnitudes ya calculadas: la rapidez, la aceleración, y el margen estático de cada instante, que es la distancia entre los dos centros entre el diámetro.

El ángulo de ataque se pasa por un arco tangente para llevarlo al intervalo de menos ciento ochenta a ciento ochenta grados.

Y las fuerzas, el viento y la fuerza de los paracaídas. Más abajo se añaden la latitud y la longitud de cada punto.

La configuración de la interfaz es un solo diccionario: todos los parámetros, más las rutas de las tres tablas. Se escribe como JSON.

Al cargar, cada valor regresa a su variable. Si en el archivo falta un parámetro, esa variable se queda como estaba; por eso un archivo viejo sigue sirviendo.

Luego se recargan las tablas, se sincroniza la pestaña de simulación y se refresca la ventana.

El último dato que se guarda es mínimo: si la ventana estaba en modo claro u oscuro. Se lee de un archivo en la carpeta del usuario. Si no existe o está dañado, se usa el oscuro.

Y se escribe al cambiar de modo. Si no se puede escribir, la interfaz sigue funcionando: solo no lo recuerda.


## K09

Para calcular cargas, el cohete se corta en cuatrocientos tramos. Esta función reparte la masa: devuelve cuánta masa hay en cada tramo.

Cada componente se reparte sobre su longitud con una densidad que varía linealmente. Los dos coeficientes se eligen para que la masa y el centro de gravedad sean los de la pieza.

La masa de cada tramo sale de la masa acumulada en los cortes, restando un corte del siguiente.

Con la masa repartida, esta función resuelve la viga. Primero obtiene su masa total, su centro de gravedad y su inercia.

Luego suma las fuerzas aplicadas y obtiene las aceleraciones que producen: a lo largo del eje, transversal y angular.

Y con ellas, la carga neta de cada tramo: su peso menos su masa por su aceleración. Es el principio de d'Alembert: la inercia se trata como una fuerza más.

Las cargas internas son sumas acumuladas. Para cada corte se suma todo lo que queda delante: la carga axial, la transversal y su momento.

Las fuerzas puntuales, como el empuje o el arrastre, se añaden a todos los cortes que quedan detrás de su punto de aplicación.

El resultado es un diccionario: la compresión, el cortante y el momento en cada corte. Llevan signo menos porque la parte trasera ejerce sobre la delantera lo opuesto a su carga neta.

Esta función conecta la viga con el vuelo. Arma los ejes del cohete, a lo largo y transversal, y descompone la gravedad en ellos.

Toma el viento del vuelo y le suma, si se pide, una ráfaga perpendicular al eje. Es la ráfaga de diseño.

Y las fuerzas no se vuelven a programar: salen de las mismas funciones del vuelo, calc aero y el empuje.

Aquí están las hipótesis. La fuerza aerodinámica axial se aplica en la posición cero, la punta, y el empuje en el extremo del fuselaje.

En el riel no hay cargas transversales, y si el empuje aún no vence al peso se añade la reacción de la base.

Fuera del riel, la fuerza transversal se reparte entre las piezas que tienen coeficiente de fuerza normal, en proporción a él.

Cada parte se aplica en el centro de presión de su pieza, y se le resta su parte del amortiguamiento aerodinámico.

El amortiguamiento del chorro entra como una fuerza en la tobera.

Y con las dos listas de fuerzas se llama a la función anterior.

La función que usa la interfaz es envolvente. Recorre solo el ascenso, hasta el apogeo.

Toma instantes cada cinco centésimas de segundo e interpola los estados de la trayectoria en ellos.

Y recorre el ascenso dos veces: una con el viento simulado y otra con la ráfaga de diseño. En cada corte se queda con el valor más grande de cada carga, y con el instante en que ocurrió.

La comprobación de resistencia parte de esas cargas. Para un tubo, calcula el área y la inercia de su sección, y con ellas el esfuerzo axial y el de flexión.

Calcula el esfuerzo de pandeo clásico y los dos factores de reducción, uno para compresión y otro para flexión.

Luego mide qué fracción de la capacidad se usa: una para el pandeo, combinando compresión y flexión, y otra para la resistencia del material.

Y de cada fracción sale un margen. Si no hay carga, el margen es infinito.

Para las aletas, una función calcula la velocidad de flameo. Primero la geometría: el área, el alargamiento y la conicidad.

Y después la fórmula. El argumento factor dos existe porque muchas calculadoras la usan con un dos adicional; aquí está apagado, que es la forma conservadora.


## K10

Pasamos a la interfaz, y empezamos por lo que no se ve: el backend. Es un módulo sin ventanas. Recibe un diccionario de parámetros, construye los objetos de la biblioteca, corre el vuelo y devuelve una tabla y un resumen.

Todos los parámetros están en un solo diccionario plano. Cada clave tiene un prefijo, que dice la pieza, y un sufijo, que dice la cantidad: nose len, coples mass, y así.

No todos son números. El material de cada tramo es un texto.

Y los valores por omisión son los del Xitle II. Por eso la ventana abre lista para simular.

Todos los parámetros numéricos se leen con esta función. Si el parámetro falta en el diccionario, toma el valor por omisión.

Y si lo que hay no se puede convertir a número, lanza un error que nombra el campo. Ese mensaje es el que la ventana muestra en la barra de abajo.

Antes de construir el cohete se validan los parámetros. Hay una lista de los que deben ser positivos, y un ciclo que los revisa.

Las masas no pueden ser negativas: se buscan por el sufijo de la clave.

El diámetro interior de cada tubo tiene que ser menor que el exterior.

Y hay reglas sueltas: al menos tres aletas, y un riel con elevación entre cero y noventa grados. Cada falla es un mensaje en español, no una traza de error.

Esta función traduce el diccionario a objetos. Valida, comprueba que existan las tres tablas y define un atajo, ene, para leer números.

Crea la nariz como un Cono.

Los seis tubos del fuselaje se crean en un ciclo sobre una tabla de prefijos: el mismo código sirve para los seis.

Las piezas internas, igual. Y una pieza interna con masa cero se salta: así funciona el campo de la masa inerte del motor, que en el Xitle II vale cero.

El oxidante y el grano entran con esos nombres exactos, porque la clase Cohete los busca así para cambiar su masa.

Luego las aletas y el boattail.

Y se llama al mismo constructor de Cohete que usan los scripts. La interfaz no tiene una física aparte.

Esta es la función que se ejecuta cada vez que se cambia un campo. Construye el cohete y define el margen estático.

Pone las masas del instante cero y arma una fila por componente: nombre, masa, centro de gravedad y, si lo tiene, centro de presión.

Después avanza la masa hasta un segundo después del fin del quemado y repite la cuenta: es el cohete sin propelente.

Y esta es la función grande. Crea el riel y construye el cohete.

Según el modo de recuperación elegido agrega el drogue, o el drogue y el principal, con su área calculada a partir del diámetro.

Crea el viento y la atmósfera, y con los tres arma el objeto Vuelo.

El estado inicial es reposo en el origen, con el ángulo del riel. Y llama a simular vuelo, la función que vimos, desempacando sus diecinueve listas.

Después de armar la tabla y el resumen, calcula la envolvente de cargas con la ráfaga de diseño.

La comprobación de resistencia va dentro de un try. Si algo falla ahí, el resultado queda vacío, pero la simulación no se pierde.

La trayectoria GPS del vuelo real se añade solo si el sitio de lanzamiento está a menos de un kilómetro del real.

Si se pidió, descarga el mapa de fondo. Y devuelve dos cosas: la tabla y el resumen.


## K11

La ventana es la clase App. Al crearse aplica el modo guardado, claro u oscuro, y busca qué letras hay instaladas.

Esta línea es la más importante de la interfaz. Crea una variable de texto por cada parámetro del backend, con los mismos nombres y los valores del Xitle II. Todos los controles se ligan a esas variables.

Guarda también las rutas de las tres tablas, un hilo para descargar el mapa del sitio, y lugar para la simulación en curso y su último resultado.

Luego construye la ventana y pone un vigilante en cada variable: cuando cualquiera cambia, se llama a al cambiar.

Cambiar de modo muestra por qué las variables viven fuera de los controles. Se elige el otro modo y se guarda.

Se recuerda qué pestaña y qué pieza estaban elegidas, y se cancela cualquier recálculo pendiente.

Y se destruye todo: el encabezado, las pestañas y la barra de abajo.

Se aplica la otra paleta y se vuelve a construir la ventana completa. Lo escrito no se pierde, porque nunca estuvo en los controles: sigue en las variables.

Esta es la cadena completa cuando se escribe en un campo. La tecla cambia la variable. La variable avisa a al cambiar. Se espera trescientos milisegundos, y entonces refrescar le pide al backend el análisis de estabilidad y se lo pasa a las pestañas.

En el código. Parámetros convierte las variables de texto en el diccionario que espera el backend: número donde se puede, texto donde no.

Al cambiar cancela el recálculo que estuviera programado y programa uno nuevo, dentro de trescientos milisegundos. Si se teclea rápido, solo sobrevive el último.

Y refrescar calcula la estabilidad y se la da a tres pestañas: Cohete, Simulación y Análisis. Cada pestaña tiene su propio método refrescar.

Si un campo tiene algo que no es un número, el resultado llega vacío, las pestañas conservan su último dibujo y la barra de abajo dice qué revisar.

El botón naranja llama a simular. Si ya hay una simulación en curso, avisa y no hace nada.

Toma los parámetros y comprueba que las tres tablas existan.

Y valida con la función del backend. Si algo no tiene sentido, el mensaje aparece en un cuadro de diálogo y no se lanza nada.

Si todo está bien, desactiva el botón, limpia las pestañas de resultados y enciende la barra de progreso.

Aquí está la decisión de diseño. Crea un proceso nuevo, con el método spawn: un intérprete de Python aparte, que no comparte memoria con la ventana.

A ese proceso le encarga la función ejecutar simulación del backend, con los parámetros y una copia de las rutas. Por eso el backend no puede depender de tkinter: se ejecuta en un proceso donde no hay ventana.

Y programa una pregunta para dentro de doscientos milisegundos.

Esa pregunta es esta función. Si la tarea no ha terminado, actualiza el contador de segundos y se vuelve a programar. Mientras tanto, la ventana sigue atendiendo al usuario.

Cuando termina, cierra el proceso, detiene la barra y reactiva el botón.

El resultado se pide dentro de un try. Si el simulador lanzó un error en el otro proceso, llega aquí y se muestra.

Si todo salió bien, guarda la tabla y el resumen, y los reparte: a Resultados y a Mapa, las dos cosas; a Cargas, el resumen.


## K12

Los colores están en un diccionario con dos paletas. Aplicar copia una de ellas a los atributos de la clase Tema. Todo control lee su color de ahí en el momento en que se crea; por eso cambiar de modo exige reconstruir la ventana.

El formulario del cohete no está escrito control por control. Está descrito con datos. Un Campo dice qué parámetro del backend edita, su etiqueta, su unidad y, si es un menú, sus opciones.

Y un Componente agrupa campos, con su nombre y su grupo: externos, internos o propelentes.

Los seis tubos tienen los mismos campos, así que una función los genera a partir del prefijo.

La tabla empieza con la nariz, que tiene un menú con las geometrías que acepta el backend.

Y sigue con los tubos, una línea cada uno. Añadir un campo a la interfaz es añadir un Campo a esta tabla.

La pestaña Cohete lee esa tabla. Al elegir una pieza, borra los campos de la anterior.

Y por cada Campo de la pieza toma su variable, la de la ventana principal, y crea un control ligado a ella. El control no guarda el valor: solo lo muestra y lo edita.

El primer campo de cada pieza es su masa, y lleva además un control deslizante ligado a la misma variable.

El constructor de un campo decide en una línea: si hay opciones, crea un menú; si no, una casilla de texto. Los dos se ligan a la variable.

Y si hay unidad, la pone a la derecha. Todos los campos de la ventana salen de esta función, y por eso se ven iguales.

El esquema del cohete es una figura de matplotlib. Cada pieza es un polígono que lleva, en su atributo gid, la clave de la pieza.

Al hacer clic se buscan los polígonos que contienen ese punto. Si hay varios, porque una pieza interna está sobre un tubo, se elige el que está dibujado encima.

Las gráficas siguen la misma idea. Una Serie dice qué columnas de la tabla se grafican, los rótulos de los ejes, el color y el formato con que se escribe el valor.

La lista empieza con seis series: altitud, velocidad, aceleración, Mach, ángulo de ataque y trayectoria. Son los seis paneles de la pestaña Resultados.

Las demás se pueden elegir en la ventana ampliada. Añadir una gráfica es añadir una línea aquí.

El cursor de tiempo tiene que moverse muchas veces por segundo. Redibujar seis gráficas con miles de puntos cada vez sería lento. La solución es esta clase, que se conecta al evento de dibujo de la figura.

Cada vez que la figura se dibuja completa, guarda una copia de la imagen.

Y para mover los cursores repone esa imagen, pinta encima solo los cursores y copia el resultado a la pantalla. Las curvas no se vuelven a trazar.

Todo lo que mueve el tiempo pasa por una función, ir a. Acota el instante, mueve el control deslizante, mueve los seis cursores y actualiza la capa móvil.

Y escribe la lectura de ese instante.

La reproducción avanza según el tiempo real transcurrido desde el cuadro anterior, multiplicado por la velocidad elegida. Así el vuelo dura lo mismo en una computadora rápida que en una lenta.

El mapa de fondo son teselas de OpenStreetMap. Esta función convierte latitud y longitud a píxeles con la proyección Web Mercator, que es la de esas teselas. Con ella se dibuja la trayectoria justo encima del mapa.

Para descargar, se elige el mayor acercamiento en que la zona del vuelo cabe en una cuadrícula pequeña de teselas.

Se pide cada tesela con un tiempo de espera. Todo va dentro de un try: sin conexión, la función devuelve None y la interfaz dibuja la trayectoria sobre un fondo liso.

Y las teselas se pegan en una sola imagen.


## K13

Las pruebas usan el mismo camino que la ventana. Esta función simula el Xitle II a través del backend, con LSODA y una semilla fija para que el viento se repita, y permite cambiar solo los parámetros que la prueba necesite.

Y hay dos vuelos preparados, uno libre y uno con paracaídas. Tienen alcance de sesión: se simulan una sola vez y todas las pruebas que los piden reciben el mismo resultado. Por eso ciento sesenta y nueve pruebas tardan un minuto.

Un ejemplo de prueba. Esta función reúne todos los campos del formulario, leyendo la tabla de componentes.

La primera prueba exige que cada campo sea un parámetro que el backend conoce.

La segunda, lo contrario: que ningún parámetro del cohete se quede sin campo, y que ninguno esté dos veces. Si alguien añade un parámetro al backend y olvida el formulario, esta prueba falla y dice cuál.

Otra, de dos líneas: la lista de integradores de la interfaz y la del catálogo tienen que ser la misma. Así un método nuevo no puede aparecer en un lado y faltar en el otro.

El archivo que abre la interfaz tiene una autoprueba. Crea la ventana, elige LSODA y lanza una simulación, igual que si se oprimiera el botón.

Mientras la simulación corre en el otro proceso, va atendiendo los eventos de la ventana, con un tiempo límite.

Al final mira si la pestaña de resultados recibió un resumen. Si lo recibió, imprime el apogeo y devuelve cero. Sirve para comprobar un ejecutable recién construido.

El arranque es corto. Con el argumento autoprueba, corre la prueba y sale con su código.

Si no, crea la ventana y entra a su ciclo de eventos.

Y esta línea es indispensable en el ejecutable. Como la simulación lanza otro proceso, sin ella el programa congelado volvería a abrir una segunda ventana en lugar de simular.

El ejecutable se construye con PyInstaller, a partir de esta receta. Lista los archivos que la interfaz lee al arrancar: las tablas del Xitle II, los materiales, las condiciones del día, el registro GPS y los logos.

Se empaquetan en la misma ruta relativa que tienen en el repositorio, así el código los encuentra sin cambios.

Se excluyen paquetes instalados que la interfaz no usa.

Y el resultado es una carpeta, no un solo archivo: un archivo único se desempacaría de nuevo cada vez que la simulación lanza su proceso.


## K14

Juntemos todo. Esto es lo que pasa, función por función, desde que se oprime el botón. La ventana valida los parámetros y le encarga la simulación a otro proceso.

En ese proceso, el backend construye el cohete con sus piezas, crea el viento y la atmósfera, arma el objeto Vuelo y llama a simular vuelo.

Simular vuelo llama al integrador una vez por fase. El integrador llama miles de veces a la función de derivadas, y esta, en cada llamada, actualiza la masa, pide el viento y calcula las fuerzas.

Al terminar se recalculan las fuerzas sobre la trayectoria. El backend arma la tabla y el resumen, y calcula las cargas y la resistencia.

Y de regreso en la ventana, que no dejó de responder, la función que pregunta cada doscientos milisegundos recoge el resultado y lo reparte a las pestañas.

Con ese mapa en la cabeza, es fácil saber dónde tocar. Para otro cohete: los campos de la interfaz, o una copia del archivo que define al Xitle II. Para otra fuerza: la función de derivadas. Para otro integrador: una clase con el método step, y una línea en el catálogo.

Para otro campo en la interfaz: un parámetro en el backend y un Campo en la tabla de componentes. Para otra gráfica: una Serie. Y para otro material: una entrada en el archivo de la estructura.

Ese es el código por dentro. El otro video explica el modelo y sus razones; este, cómo está escrito. El repositorio es abierto, con licencia MIT. Gracias por ver.
