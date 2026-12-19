# Guion del video

Texto de la narración, capítulo por capítulo, tal como aparece en los subtítulos.

## C00

Este video explica, de principio a fin, el simulador de vuelo de cohetes de Propulsión UNAM: qué hace, cómo lo hace y por qué está hecho así.

Lo escribí como parte de mi tesis de licenciatura en Matemáticas, en la Facultad de Ciencias de la UNAM, trabajando con el equipo Propulsión UNAM de la Facultad de Ingeniería.

El recorrido tiene catorce partes. Primero, el problema y el cohete. Después, las ecuaciones y los métodos numéricos que las resuelven. Luego, lo que el programa produce y cómo se usa su interfaz. Y al final, qué tanto se puede confiar en el resultado.


## C01

Propulsión UNAM es un equipo de estudiantes que diseña, construye y vuela cohetes híbridos: cohetes con combustible sólido y oxidante líquido.

El cohete de referencia es el Xitle II. Mide cuatro metros veintisiete, pesa cuarenta y seis kilos y medio al despegue, usa óxido nitroso como oxidante, y voló el veintidós de junio de dos mil veinticuatro en Spaceport America, en Nuevo México.

Cada lanzamiento representa un esfuerzo grande. Por eso conviene saber antes, con una simulación, cuatro cosas: si el cohete es estable, qué altura alcanza, qué cargas soporta y dónde cae.

Ya existen programas que responden esas preguntas, como OpenRocket y RocketPy. ¿Por qué escribir otro?

La primera razón es entender qué hay detrás: qué ecuaciones se resuelven, con qué hipótesis y con cuánto error.

La segunda es poder cambiarlo: probar otro integrador, otro modelo de viento o de paracaídas, o añadir un cálculo nuevo, como el de las cargas estructurales.

Y hay una pregunta matemática de fondo, que es la de la tesis: qué método numérico conviene para este problema. Para contestarla hace falta un simulador en el que el integrador se pueda cambiar y medir.


## C02

Un vuelo se calcula en seis pasos.

Uno: armar el cohete a partir de sus piezas, para conocer su masa, su centro de gravedad, su centro de presión y su inercia.

Dos: fijar el entorno, es decir, la atmósfera y el viento del sitio y del día del lanzamiento.

Tres: plantear las ecuaciones de movimiento. Son ocho ecuaciones diferenciales ordinarias.

Cuatro: integrarlas en el tiempo, desde el reposo en el riel hasta el impacto.

Cinco: con la trayectoria, calcular todo lo demás: las fuerzas, las coordenadas sobre el mapa y las cargas en la estructura.

Y seis: mostrar los resultados en la interfaz, o guardarlos en archivos.

El repositorio tiene dos capas. Paquetes es la biblioteca: la física, los integradores y las utilidades. No sabe nada de un cohete en particular.

Simulador es todo lo que usa esa biblioteca para el Xitle II: la definición del cohete, los scripts de vuelo, la interfaz gráfica y los resultados guardados.

Alrededor están los datos de entrada, las pruebas automáticas, los experimentos del artículo, la documentación y la receta del ejecutable.

¿Por qué separarlo así? Porque un cohete distinto es solo un archivo de definición nuevo. La física no se toca.


## C03

El cohete se describe como una lista de piezas. Por fuera: la nariz, los tubos del fuselaje, las aletas y el boattail, que es el cono de la cola.

Por dentro: la aviónica, la carga útil, los dos paracaídas, el oxidante y el grano de combustible.

Cada pieza calcula su masa, su centro de gravedad y su momento de inercia. Y las que desvían el aire, su centro de presión y su coeficiente de fuerza normal.

El centro de gravedad del cohete es el promedio de los centros de las piezas, pesado por su masa. Al despegue queda a dos metros cuarenta y ocho de la punta.

El centro de presión es el punto donde actúa la fuerza lateral del aire. Es otro promedio, pesado ahora por el coeficiente de fuerza normal de cada pieza. Solo cuentan la nariz, las aletas y el boattail: un tubo recto no aporta.

Esos coeficientes salen de las fórmulas de Barrowman. La nariz vale dos. El de las aletas depende de cuántas son, de su envergadura y de sus cuerdas. Y el boattail aporta un valor negativo, porque el cuerpo se estrecha; eso adelanta un poco el centro de presión.

Lo que importa es la distancia entre los dos, medida en diámetros del cohete: el margen estático. El Xitle II tiene dos punto setenta y cinco calibres al despegue.

¿Por qué importa? Si el centro de presión queda detrás del centro de gravedad, cuando el cohete se desvía el aire lo empuja de regreso, como a una flecha. Si quedara adelante, el aire lo voltearía.

Durante el quemado el propelente se consume, el centro de gravedad se corre hacia la nariz, y el margen crece hasta cuatro punto dos calibres.

Una advertencia: las fórmulas de Barrowman valen a velocidades subsónicas y con ángulos de ataque pequeños. El simulador las usa sin corrección hasta Mach uno. Es una de sus limitaciones.


## C04

El empuje no se calcula: se mide. Es la curva de una prueba estática del motor, del veintiocho de mayo de dos mil veinticuatro. Dura veintiún segundos y medio, y su máximo es de dos mil cuatrocientos newtons.

El área bajo la curva es el impulso total: veintiún mil ciento cuarenta newton segundo. A los diez segundos y medio el motor ya entregó el noventa por ciento.

La masa también cambia: durante el quemado se consumen quince kilos de propelente. Y aquí hay un problema. La tabla de masa del motor viene de una simulación que dura diez segundos. La curva de empuje, de una prueba que dura veintiuno y medio.

Con la tabla tal cual, la masa dejaría de bajar a los diez segundos, con el motor todavía encendido.

La solución es consumir el propelente en proporción al impulso entregado. Se conservan las masas inicial y final de la tabla, y el ritmo lo marca el empuje.

Equivale a suponer que el motor tiene un impulso específico constante.

También cambia la forma. El oxidante líquido se asienta contra el fondo del tanque: la columna se acorta, y su centro se corre hacia la cola.

El grano de combustible se quema desde su canal central: el diámetro exterior no cambia, y el canal se ensancha.

Con todo eso, el centro de gravedad y el momento de inercia del cohete se recalculan en cada instante.

Y se recalculan dentro de la función de derivadas. ¿Por qué ahí? Porque un integrador evalúa las ecuaciones en instantes intermedios de cada paso, y en todos tiene que ver la masa correcta.


## C05

El aire entra en el modelo por dos cantidades. La densidad, de la que depende toda fuerza aerodinámica. Y la velocidad del sonido, que da el número de Mach.

El modelo es la atmósfera estándar internacional, por capas, ajustada con tres datos: la altitud del sitio, la diferencia de temperatura respecto a la estándar, y la presión medida.

La presión a cada altura sale de integrar el equilibrio hidrostático desde el sitio. Y la densidad, de la ecuación de gas ideal.

Spaceport America está a mil trescientos noventa y cinco metros, y ese día hubo unos veinte grados más que en la atmósfera estándar. En la plataforma, el aire era diecisiete por ciento menos denso que al nivel del mar.

La primera versión del código suponía el nivel del mar. Por eso las cifras de la tesis no coinciden con las de ahora.

El viento es horizontal y tiene dos partes. La primera es una base que cambia con la altura: el perfil del día, con seis niveles. Cerca del suelo soplaba a uno o dos metros por segundo; arriba de seis kilómetros, a siete.

La segunda son las ráfagas. Cada segundo se sortea una ráfaga, que se suma a la rapidez base, y una pequeña desviación de la dirección. Entre un sorteo y el siguiente se interpola.

¿Por qué no sortear un número nuevo cada vez que se pregunta por el viento? Porque un integrador evalúa las ecuaciones varias veces en cada paso, y a veces repite el paso. El viento tiene que ser el mismo cada vez que se pregunta por el mismo instante.

Con una semilla, además, la corrida se repite idéntica. Sin ella, cada corrida tiene sus propias ráfagas.


## C06

El estado del cohete son ocho números: tres de posición, tres de velocidad, el ángulo de cabeceo y la velocidad angular.

Son tres grados de libertad en el plano de vuelo, que es el plano vertical que contiene al riel: avance, altura y cabeceo. La coordenada lateral solo cambia cuando el viento cruzado arrastra al cohete de lado.

Sobre el cohete actúan cuatro fuerzas. El empuje va a lo largo del eje, y su magnitud se lee de la curva del motor.

Para la aerodinámica lo que importa es la velocidad respecto al aire: la del cohete menos la del viento. El ángulo entre esa velocidad y el eje es el ángulo de ataque.

El arrastre se opone a esa velocidad. Crece con la densidad del aire y con el cuadrado de la velocidad, y su coeficiente se lee de una tabla contra el número de Mach.

La fuerza normal es perpendicular a la velocidad, y proporcional al seno del ángulo de ataque. Actúa en el centro de presión, detrás del centro de gravedad, y por eso endereza al cohete.

Y el peso, con una gravedad que disminuye con la altura.

La segunda ley de Newton da la aceleración: la suma de las fuerzas entre la masa. Para el giro es lo mismo: el momento de las fuerzas aerodinámicas respecto al centro de gravedad, entre el momento de inercia.

Al giro se le oponen dos amortiguamientos. El aerodinámico: cuando el cohete gira, cada pieza se mueve de lado y eso cambia su fuerza normal. Y el del chorro: los gases que salen por la tobera se llevan momento angular, mientras el motor está encendido.

Mientras el cohete está en el riel, no gira, y solo puede deslizarse a lo largo de su eje: el riel absorbe las fuerzas laterales. Y no se mueve hasta que el empuje vence al peso.

En el descenso, cada paracaídas abierto suma su propio arrastre. No se abre de golpe: su área crece durante un tiempo de llenado; casi nada al principio, y de golpe al final.

Con apertura instantánea, la carga de apertura del paracaídas principal saldría de dos mil doscientos newtons. Con el inflado, es de mil setecientos.

Todo cabe en una sola función, fun_derivs. Recibe el tiempo y el estado, y devuelve la derivada del estado. Es el lado derecho de un sistema de ocho ecuaciones diferenciales ordinarias.

¿Por qué tres grados de libertad y no seis? Porque alcanzan para el apogeo, el alcance, la estabilidad en cabeceo y el punto de caída. Queda fuera el giro sobre el eje y la guiñada. Pasar a seis grados es un pendiente.


## C07

Para ese sistema no hay fórmula: el empuje viene de una tabla y el arrastre de otra. La solución se construye paso a paso.

El método más simple es el de Euler: toma la pendiente al inicio del paso, y supone que no cambia. Es de orden uno: con la mitad del paso, la mitad del error.

Runge-Kutta de orden cuatro evalúa la pendiente cuatro veces en cada paso, y las combina. Con el mismo paso queda casi encima de la solución exacta. Y con la mitad del paso, el error baja dieciséis veces.

Los métodos adaptativos calculan en cada paso dos soluciones de distinto orden. La diferencia entre ellas estima el error. Con esa estimación se acepta o se repite el paso, y se elige el tamaño del siguiente.

El simulador ofrece nueve métodos. Cuatro los programé yo para la tesis: Euler, Heun, Runge-Kutta de orden cuatro y Runge-Kutta-Fehlberg. Los otros cinco son de SciPy.

Cuidado con un nombre. Lo que SciPy llama RK45 no es Runge-Kutta-Fehlberg: es Dormand-Prince cinco cuatro. Los dos son pares de orden cuatro y cinco, pero con coeficientes distintos.

Para que no se confundan hay un solo catálogo de métodos. De ahí leen el simulador, la interfaz, las comparaciones y las pruebas: un nombre es el mismo método en todas partes.

¿Hace falta un método implícito? Solo si el problema es rígido, es decir, si mezcla escalas de tiempo muy distintas. Se midió con los autovalores del jacobiano a lo largo del vuelo: el más grande es de ocho punto cinco por segundo. El modelo no es rígido, y basta un método explícito.

Esta gráfica compara los métodos en el vuelo completo del Xitle II. Hacia la derecha, más evaluaciones de las ecuaciones, es decir, más trabajo. Hacia abajo, menos error respecto a una solución de referencia.

Con tolerancia de diez a la menos seis, Dormand-Prince cinco cuatro da veintiún centímetros de error con seis mil cuatrocientas evaluaciones. Es el más barato con una precisión que sobra, y por eso es el método por omisión.

LSODA llega a tres milímetros con nueve mil doscientas evaluaciones: conviene para comparar contra el vuelo real. Runge-Kutta cuatro, con paso fijo de una centésima de segundo, da catorce centímetros, pero con cinco veces más evaluaciones. Y Euler, con ese mismo paso, se equivoca por siete metros.

Con los métodos de SciPy, el vuelo se integra por fases. La primera termina en el apogeo, donde se abre el drogue. La segunda, cuando el cohete baja a la altura del paracaídas principal. La última, en el impacto. Así cada paracaídas actúa desde el instante exacto de su evento.

Un último detalle. En el instante cero el cohete está quieto en el riel, y todas las derivadas valen cero. Sin un primer paso pequeño y un tope de un segundo, un método adaptativo puede dar un paso enorme y saltarse el encendido del motor. LSODA daba uno de cien segundos.


## C08

Este es el vuelo libre del Xitle II, con el sitio, la atmósfera y el viento del día del lanzamiento.

Sale del riel de diez metros en un segundo, a veinticinco metros por segundo.

El motor empuja veintiún segundos y medio. La velocidad máxima, trescientos cuarenta y tres metros por segundo, que es Mach uno, llega a los diez segundos.

Después sube por inercia hasta el apogeo: siete mil ochenta y tres metros sobre el sitio, a los cuarenta y dos segundos.

Sin paracaídas, cae, y toca el suelo a los ochenta y tres segundos, a cuatro kilómetros y medio del sitio y a doscientos ochenta y cinco metros por segundo.

De la misma corrida salen todas las demás curvas: la velocidad, el número de Mach, la aceleración, la masa, el margen estático. Las líneas punteadas marcan el fin del quemado y el apogeo.

Con recuperación en dos etapas, el drogue se abre en el apogeo y el cohete baja a treinta y cuatro metros por segundo.

A cuatrocientos cincuenta metros sobre el sitio se abre el paracaídas principal, y el cohete aterriza a doce metros por segundo, a los doscientos cincuenta segundos del despegue.


## C09

Cada corrida desde los scripts deja dos archivos. Un CSV con una fila por instante guardado: posición, velocidad, ángulos, masa, viento, fuerzas, número de Mach.

Y un JSON con el resumen: los tiempos de cada evento, el apogeo, la velocidad y las aceleraciones máximas.

Los scripts de visualización leen esos archivos y hacen las gráficas, las animaciones y las comparaciones.

También da las coordenadas. El origen es el sitio de lanzamiento, y el eje x apunta hacia donde se inclina el riel. Con ese rumbo, el azimut, cada punto de la trayectoria se convierte a latitud y longitud.

Y se dibuja sobre un mapa real, junto con la trayectoria que midió el GPS. Para el Xitle II, el impacto simulado cae a ochenta y cinco metros del último punto que registró el rastreador.


## C10

Con la trayectoria ya simulada se calcula lo que soporta la estructura. El cohete se trata como una viga libre, sin apoyos.

En cada instante se reparten sobre ella las fuerzas del simulador, se obtienen las aceleraciones que producen y, con las fuerzas de inercia, las cargas internas en cada corte: la compresión, el cortante y el momento flector.

Dónde actúa cada fuerza es una hipótesis. El empuje entra por la cola. El arrastre se pone en la punta de la nariz, que es el reparto más desfavorable para la compresión. Y la fuerza normal se reparte entre la nariz, las aletas y el boattail.

Esta es la compresión máxima en cada sección durante el ascenso. Crece hacia la cola, porque cada sección empuja a todo lo que tiene delante. El máximo, dos mil cuatrocientos newtons, ocurre junto a la cola a los dos punto cuatro segundos: el instante de empuje máximo.

Con el viento simulado el ángulo de ataque es muy pequeño, y casi no hay flexión: cinco newton metro.

Por eso se calcula además un caso de diseño: una ráfaga lateral de nueve metros por segundo que llega de golpe, sin que el cohete alcance a girar. Con ella el momento sube a cincuenta y siete newton metro, cerca de Mach uno.

El análisis es cuasiestático: no incluye vibraciones ni la deformación elástica del fuselaje.

Con esas cargas se comprueba la resistencia. El resultado se da como un margen: la resistencia, entre la carga multiplicada por un factor de seguridad de uno punto cinco, menos uno. Si es positivo, cumple.

Para el fuselaje, el modo de falla es el pandeo de un tubo de pared delgada. La fórmula clásica se reduce con un factor empírico de la NASA, porque los tubos reales tienen imperfecciones y pandean mucho antes.

El fuselaje del Xitle II queda lejísimos del pandeo. El tramo más cargado, el tanque, tiene un margen de más ochenta: pandearía con unos trescientos noventa kilonewtons, y en vuelo recibe uno punto ocho.

Para las aletas, el riesgo es el flameo: una vibración que se alimenta del aire y puede arrancarlas. Se compara la velocidad del cohete con la velocidad de flameo, que depende de la rigidez del material, de la forma de la aleta y de la presión del aire.

Las aletas del Xitle II, de tejido de carbono de tres milímetros, flamearían a doscientos sesenta y cinco metros por segundo. El cohete llega a trescientos cuarenta y dos. No cumplen.

Harían falta cuatro punto siete milímetros de espesor, o un laminado con capas a cuarenta y cinco grados, que es mucho más rígido a cortante.

Con dos advertencias: las propiedades del material son de catálogo, no del laminado real, y la fórmula es solo orientativa cerca de Mach uno.


## C11

Todo lo anterior se puede usar sin tocar el código, con la interfaz gráfica. Se abre con un comando, o como un ejecutable que no necesita Python instalado. Tiene siete pestañas.

La primera es Cohete. A la izquierda, la lista de piezas, en tres grupos: externas, internas y propelentes.

Al centro, el esquema, dibujado como un plano. Se puede tocar una pieza para elegirla.

A la derecha, los campos de la pieza elegida: masa, dimensiones, posición y material.

Y abajo, el resultado: masa, centro de gravedad, centro de presión y margen estático. Se recalculan solos al escribir, sin oprimir ningún botón.

En Tablas de Datos se cargan las tres tablas: la curva de empuje, el arrastre contra Mach y la masa del motor.

Se puede importar otro archivo, con las mismas columnas, y verlo graficado.

En Simulación, a la izquierda, el sitio de lanzamiento y la atmósfera del día.

Al centro, el viento y el riel, con una brújula que muestra hacia dónde apunta el riel y de dónde viene el viento.

A la derecha, los parámetros de la corrida: el método de integración, el paso y el modo de recuperación.

Y una lista que dice si todo está listo para simular, o qué dato hay que corregir.

Análisis muestra la tabla por componente, con la masa, el centro de gravedad y el centro de presión de cada pieza.

Y el margen estático, al despegue o sin propelente, con una barra que dice si cae en la zona inestable, marginal o estable.

El botón naranja, siempre a la vista, corre la simulación. Mientras tanto, la ventana sigue respondiendo.

En Resultados, arriba, las cifras del vuelo: apogeo, velocidad máxima, salida del riel e impacto.

En medio, un control de tiempo. Se puede arrastrar, o reproducir el vuelo a una, cinco o veinte veces la velocidad real.

Y seis gráficas con un cursor común, que también se mueve al pasar el ratón. Un doble clic abre cualquiera en grande.

El Mapa dibuja la trayectoria sobre el terreno, con el lanzamiento, el apogeo y el impacto. Si se lanza desde el sitio del vuelo real, aparece también la trayectoria que midió el GPS.

A la derecha, las coordenadas del impacto, listas para copiar.

Y Cargas muestra la compresión, el cortante y el momento a lo largo del cohete.

Arriba, el veredicto. El pandeo del fuselaje en verde, porque cumple. El flameo de las aletas en rojo, porque no.

Hay modo oscuro y modo claro. Y la configuración completa se guarda y se carga como un archivo JSON.

¿Cómo está hecha por dentro, y por qué? La ventana solo junta valores y dibuja resultados. Todo el cálculo está en un módulo aparte, el backend, que no usa tkinter.

Por eso se puede probar y usar desde un script, sin abrir ninguna ventana. Las pruebas automáticas y los experimentos del artículo entran por ahí.

Los valores viven en un solo diccionario de variables, no en los controles. Por eso cambiar de modo reconstruye toda la ventana sin perder nada de lo escrito.

Al escribir, la ventana espera trescientos milisegundos después de la última tecla, y entonces recalcula: un cálculo por número, no uno por tecla.

La simulación corre en un proceso aparte, porque llamar al simulador desde un hilo de la interfaz no es seguro con Tk. La ventana pregunta cada doscientos milisegundos si ya terminó, y mientras tanto sigue respondiendo.

Y el ejecutable es una carpeta y no un solo archivo, por la misma razón: cada simulación lanza un proceso, y un archivo único se desempacaría cada vez.


## C12

¿Qué tanto se puede confiar en el resultado? Hay cuatro comprobaciones.

La primera: ciento sesenta y nueve pruebas automáticas. Comparan la atmósfera con la estándar, los integradores con soluciones exactas, las cargas con vigas que se resuelven a mano, y vuelos completos entre sí.

La segunda y la tercera son para los integradores: tres problemas con solución conocida, y el vuelo completo contra una referencia de muy alta precisión. Su resultado ya lo vimos.

La cuarta es la que importa: el vuelo real del veintidós de junio de dos mil veinticuatro. Los puntos son la altura que midió el rastreador GPS, una muestra por segundo, hasta que se perdió la señal todavía en el aire.

El simulador, con la atmósfera y el viento medidos ese día, da un apogeo de siete mil setenta y ocho metros. El medido fue de seis mil quinientos setenta. Siete punto siete por ciento por arriba.

OpenRocket, con las mismas condiciones, da seis mil ciento treinta y dos: seis punto siete por ciento por abajo. El vuelo real quedó entre los dos.

Lo que sí coincide es la trayectoria sobre el terreno: la distancia horizontal en el apogeo difiere en uno punto cuatro por ciento. El punto de caída también coincide, pero la elevación del riel se ajustó justamente para eso, así que no cuenta como predicción.

¿Por qué difieren los dos programas? Casi solo por el arrastre. Entre Mach cero punto tres y cero punto nueve, el coeficiente que calcula OpenRocket es de treinta a sesenta por ciento mayor que el de la tabla del simulador.

Si al simulador se le da el arrastre de OpenRocket, su apogeo queda a menos de uno por ciento del de OpenRocket.

¿Cuál de las dos curvas tiene razón? El vuelo lo dice, al menos en parte. Con el motor apagado solo actúan el peso y el arrastre. Entonces la energía mecánica que pierde el cohete entre dos muestras del GPS es el trabajo del arrastre.

En el descenso, el coeficiente que explica esa pérdida es cero punto tres cinco cuatro. La tabla del simulador da cero punto tres cinco tres. OpenRocket, cero punto cinco dos.

Entonces, ¿de dónde sale el exceso de apogeo? Por encima de Mach cero punto ocho el motor estaba encendido, y el empuje en vuelo no se midió: ahí no se pueden separar el empuje y el arrastre.

O el motor empujó menos que en la prueba estática: con cinco por ciento menos de empuje, el apogeo coincide. O el arrastre cerca de Mach uno es mayor que el de la tabla. Es una pregunta abierta.


## C13

Para cerrar, las decisiones de diseño, cada una con su razón.

En el modelo: el propelente se consume según el impulso, porque las dos tablas del motor duran distinto. La masa se actualiza dentro de las derivadas, para que todo integrador la vea bien. Y las ráfagas se interpolan, para que el viento sea el mismo en el mismo instante.

En lo numérico: un solo catálogo de métodos, para que un nombre sea un método. Dormand-Prince cinco cuatro por omisión, porque el problema no es rígido y es el más barato con precisión de sobra. E integración por fases, para que cada paracaídas se abra en su instante exacto.

Y en el programa: la biblioteca separada del cohete, para que otro cohete sea solo otro archivo. El cálculo fuera de la ventana, para poder probarlo. Y la simulación en otro proceso, para que la ventana no se congele.

También hay que saber qué no hace. El modelo es plano: no hay alabeo ni guiñada. Las fórmulas de Barrowman se usan hasta Mach uno, fuera de su intervalo. Y el empuje es el de la prueba estática, sin corregir por la altura.

El inflado del paracaídas y la comprobación de la estructura son estimaciones. Y el apogeo del Xitle II queda casi ocho por ciento por arriba del medido.

Quedan tres pendientes: pasar a seis grados de libertad; hacer análisis de dispersión por Monte Carlo; y comprobar el resto de la estructura: las uniones, los herrajes de recuperación y el tanque a presión.


## C14

Para usarlo se clona el repositorio, se crea un entorno de Python y se instalan las dependencias.

La interfaz se abre con un comando. Un vuelo sin interfaz, con otro. Hay comandos para comparar los integradores y para calcular las cargas. Y las pruebas se corren con pytest. Todo, desde la carpeta raíz del repositorio.

La documentación está en tres lugares. El README, que explica qué hace, cómo y por qué. La carpeta docs, con una página por sección del código. Y el reporte de diseño del Xitle II.

El simulador es parte de mi tesis, dirigida por la doctora Ursula Iturrarán Viveros y el doctor Juan Claudio Toledo Roy. El cohete, las pruebas del motor y los datos del vuelo son de Propulsión UNAM.

El código es abierto, con licencia MIT, y está en GitHub. Gracias por ver.
