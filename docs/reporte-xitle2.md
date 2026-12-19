# Reporte de diseño del Xitle II

Este reporte reúne lo que el simulador dice del Xitle II, el cohete híbrido de Propulsión UNAM que voló en Spaceport America el 22 de junio de 2024. Cada sección da los números, explica de dónde salen físicamente y dice qué implican para el diseño. Al final comparo con el vuelo real.

Todos los valores salen del código de este repositorio con la configuración por defecto (`Simulador/src/XitleFile.py` y `Simulador/GUI/backend.py`), el sitio y la atmósfera del día del vuelo, vuelo libre y la semilla de viento 2024. El integrador es Dormand-Prince 5(4), el que el simulador usa por omisión (su clave es `RK45`). Las variaciones de la tabla de sensibilidad y los vuelos con paracaídas los corrí con LSODA. La última sección explica cómo repetirlos.

Las capturas de la interfaz son de otra corrida, con DOP853 y ráfagas sin semilla. Por eso muestran un apogeo de 7081 m y no de 7083 m.

## Resumen

| Cantidad | Valor |
| --- | --- |
| Longitud y diámetro | 4.266 m y 0.152 m |
| Masa al despegue y sin propelente | 46.6 kg y 31.5 kg |
| Impulso total del motor | 21 139 N·s |
| Margen estático al despegue y al fin del quemado | 2.75 y 4.22 calibres |
| Velocidad al salir del riel | 25.2 m/s |
| Aceleración máxima | 44.9 m/s² (4.6 g) |
| Velocidad máxima | 343 m/s (Mach 1.01) |
| Apogeo sobre el sitio | 7083 m a los 41.7 s |
| Apogeo medido en el vuelo real | 6573 m |

Lo que más pesa del análisis:

1. **El cohete es estable en todo el vuelo**, con margen de sobra. El margen crece de 2.75 a 4.22 calibres conforme se vacían los tanques.
2. **El motor entrega casi todo su impulso en la primera mitad del quemado.** A los 10.4 s ya dio el 90 %. Los 11 s restantes empujan menos que el arrastre.
3. **El cohete llega justo a Mach 1**, que es donde el arrastre es mayor y donde las fórmulas de estabilidad dejan de ser confiables.
4. **El fuselaje está muy lejos de su límite estructural**, con márgenes de +80 o más. Las aletas no: con las propiedades de catálogo, el cohete vuela nueve segundos por encima de su velocidad de flameo.
5. **El paracaídas principal es chico para la masa del cohete.** Con las dos etapas el cohete aterriza a 12.3 m/s.
6. **El simulador da un apogeo 7.8 % mayor que el medido.** La diferencia se acumula toda entre los 5 y los 15 s de vuelo, durante el quemado. Después de los 20 s la velocidad simulada y la medida coinciden. OpenRocket, con las condiciones de ese día, queda 6.7 % por debajo.

## El cohete

El Xitle II tiene 4.266 m de largo y 0.152 m de diámetro, una relación de 28 a 1. Es un cohete muy esbelto.

![Esquema del Xitle II con su centro de gravedad y su centro de presión](reporte-latex/figuras/esquema-cohete.png)

| Componente | Masa (kg) | Centro de gravedad (m desde la punta) |
| --- | --- | --- |
| Nariz (ojiva, 0.81 m) | 0.80 | 0.61 |
| Aviónica | 1.80 | 0.31 |
| Carga útil | 4.30 | 0.65 |
| Coples | 1.50 | 0.90 |
| Paracaídas drogue | 0.60 | 1.09 |
| Tubo de recuperación | 2.30 | 1.45 |
| Paracaídas principal | 1.70 | 1.55 |
| Transferidor | 1.00 | 2.03 |
| Tanque de oxidante, vacío | 8.70 | 2.78 |
| Oxidante (N₂O) | 13.34 | 2.82 |
| Válvulas | 2.40 | 3.49 |
| Grano de combustible | 2.51 | 3.83 |
| Cámara de combustión | 4.30 | 3.86 |
| Aletas (4) | 1.10 | 4.04 |
| Boattail | 0.25 | 4.21 |
| **Total al despegue** | **46.60** | **2.48** |

![La pestaña Cohete de la interfaz, con la lista de piezas, el esquema y los campos de la pieza elegida](reporte-latex/figuras/propulsion-pestana-cohete.png)

**Reparto de la masa.** El propelente es el 34 % de la masa al despegue (15.85 kg). El tanque vacío, con 8.7 kg, es la pieza estructural más pesada, casi el 28 % de la masa seca. La carga útil y la aviónica suman 6.1 kg en los primeros 80 cm.

**Qué dice del diseño.** La masa pesada de adelante (carga útil y aviónica) y el tanque al centro dejan el centro de gravedad a 2.48 m, el 58 % de la longitud. Eso ayuda a la estabilidad sin necesidad de lastre. El oxidante está casi sobre el centro de gravedad, así que al consumirse cambia poco el equilibrio. El grano y la cámara están atrás, y al quemarse el grano el centro de gravedad se mueve hacia la nariz, de 2.48 a 2.26 m.

El momento de inercia transversal baja de 59.3 a 50.5 kg·m² durante el quemado.

## El motor

El empuje viene de la prueba estática del 28 de mayo de 2024.

| Cantidad | Valor |
| --- | --- |
| Impulso total | 21 139 N·s |
| Duración | 21.6 s |
| Empuje máximo | 2390 N a los 2.4 s |
| Empuje medio en todo el quemado | 978 N |
| Empuje medio en los primeros 10 s | 1867 N |
| Propelente consumido | 15.07 kg (12.75 de oxidante, 2.32 de grano) |
| Impulso específico | 143 s |
| Relación empuje a peso al despegue | 4.1 |

![Curva de empuje de la prueba estática e impulso entregado](reporte-latex/figuras/motor.png)

**Clase del motor.** Con 21 139 N·s el motor es de clase O, apenas 3 % arriba del límite entre N y O (20 480 N·s).

**Forma de la curva.** El empuje es regresivo. Sube a 2390 N en 2.4 s, se mantiene cerca de 1900 N hasta los 10 s y cae. A los 5.3 s el motor ya entregó la mitad del impulso y a los 10.4 s el 90 %. De ahí hasta los 21.6 s queda una cola de unos 80 a 100 N.

**Qué dice del diseño.** Esa cola no ayuda. Al final del quemado el empuje es de 86 N, el arrastre de 105 N y el peso de 309 N, así que el cohete ya va frenando. Es el comportamiento de un tanque de óxido nitroso que se queda sin líquido y termina expulsando gas. Para el vuelo, el motor es en la práctica uno de 10 s.

La relación empuje a peso de 4.1 es cómoda para salir del riel. La aceleración máxima es de 4.6 g a los 2.4 s, baja para la electrónica y la carga útil.

**Impulso específico.** Los 143 s son pocos para un híbrido de óxido nitroso. Hay que tomarlo con cuidado, porque el impulso viene de la prueba estática y la masa consumida de una simulación del motor que dura 10 s. Si las dos tablas no corresponden al mismo motor, el número no significa mucho. Vale la pena pesar el propelente antes y después de una prueba.

**Velocidad ideal contra la real.** Con ese impulso y esa masa, la ecuación del cohete da 548 m/s. El cohete alcanza 343 m/s. Los 205 m/s que faltan se van en vencer la gravedad y el arrastre durante el quemado.

## Estabilidad

| | Al despegue | Sin propelente |
| --- | --- | --- |
| Centro de gravedad | 2.48 m | 2.26 m |
| Centro de presión | 2.90 m | 2.90 m |
| Margen estático | 2.75 calibres | 4.22 calibres |
| Distancia entre ambos | 0.42 m (9.8 % de la longitud) | 0.64 m (15 %) |

![Masa, centro de gravedad, centro de presión y margen estático durante el quemado](reporte-latex/figuras/estabilidad.png)

El centro de presión sale de las fórmulas de Barrowman. Las aletas aportan un coeficiente de fuerza normal de 5.26, la nariz 2.00 y el boattail resta 0.49.

**Interpretación.** El cohete es estable porque el centro de presión está detrás del centro de gravedad. Si el viento lo desvía, la fuerza normal lo regresa. El margen se mide en calibres, es decir, en diámetros del cohete. La regla usual pide al menos 1.5.

En un cohete tan esbelto conviene ver también el margen como fracción de la longitud. Los 2.75 calibres son el 9.8 % del largo, un valor normal. El número en calibres se ve alto porque el diámetro es pequeño.

**Qué dice del diseño.**

- El margen crece durante el vuelo, de 2.75 a 4.22 calibres. Nunca baja del valor de despegue, que es la condición más exigente porque ahí el cohete va lento.
- Hacia el final del quemado el cohete queda sobrado de estabilidad. Un cohete así gira con facilidad hacia el viento. Con 8 m/s de viento de frente el apogeo baja a 6279 m, 11 % menos.
- Las aletas no están sobradas. Con tres aletas en lugar de cuatro el margen cae a 1.03 calibres. Con 9 cm de envergadura en lugar de 11 cae a 0.64. El tamaño actual es el que se necesita.
- La carga útil importa. Con 2 kg menos adelante el margen baja a 2.21 calibres. Volar sin carga útil o con una más ligera pide revisar la estabilidad.

**Dos advertencias.**

La posición de las aletas la supuse. En el modelo, la raíz termina donde empieza el boattail. Antes estaba 30 cm más atrás y el margen salía de 4.24 calibres. El margen depende mucho de esa medida, así que hay que tomarla del cohete real.

Las fórmulas de Barrowman valen en régimen subsónico y con ángulos de ataque pequeños. El cohete llega a Mach 1.01. Cerca de Mach 1 el centro de presión real se mueve, y el modelo no lo considera.

## El vuelo simulado

![Altitud, velocidad, aceleración, Mach, ángulo de ataque y trayectoria del vuelo simulado](reporte-latex/figuras/resultados-vuelo.png)

| Instante | Tiempo (s) | Altura (m) | Velocidad (m/s) | Mach | Masa (kg) |
| --- | --- | --- | --- | --- | --- |
| Salida del riel | 1.05 | 10 | 25.2 | 0.07 | 45.5 |
| Empuje máximo | 2.4 | 77 | 77 | 0.22 | 43.4 |
| Presión dinámica máxima | 10.1 | 1768 | 342 | 1.01 | 33.2 |
| Velocidad máxima | 10.4 | 1862 | 343 | 1.01 | 33.0 |
| Fin del quemado | 21.6 | 5007 | 228 | 0.70 | 31.5 |
| Apogeo | 41.7 | 7083 | 59 | 0.21 | 31.5 |
| Impacto (sin paracaídas) | 83.2 | 0 | 285 | 0.82 | 31.5 |

![Empuje, arrastre y peso durante el ascenso, en escala logarítmica](reporte-latex/figuras/fuerzas.png)

La figura anterior compara las tres fuerzas. El empuje domina hasta los 10 s. Después cae por debajo del peso y, hacia el final del quemado, también por debajo del arrastre.

**En el riel.** El cohete recorre los 10 m del riel en 1.05 s y sale a 25.2 m/s. A esa velocidad las aletas ya trabajan. Con un riel de 5 m saldría a 17.8 m/s, que es justo. El riel de 10 m está bien elegido.

**Ascenso con motor.** La aceleración máxima es de 44.9 m/s² a los 2.4 s. La velocidad máxima, 343 m/s, llega a los 10.4 s, cuando el empuje cae. Ahí también ocurre la presión dinámica máxima, 50.2 kPa a 1.77 km de altura. Es el momento de mayor carga aerodinámica.

**El paso por Mach 1.** El coeficiente de arrastre sube de 0.36 en subsónico a 0.45 en Mach 1.01. El arrastre máximo es de 407 N. El cohete toca Mach 1 y no pasa de ahí, así que vuela varios segundos en la zona donde el arrastre es mayor. Con 5 % menos de empuje se queda en Mach 0.95.

**Ascenso sin motor.** Del fin del quemado al apogeo el cohete sube otros 2076 m en 20 s, solo con la velocidad que lleva. El 29 % de la altura se gana sin empuje.

**Apogeo.** A los 41.7 s el cohete está a 7083 m y a 2471 m de distancia horizontal. Todavía lleva 59 m/s, casi todo horizontal, porque el riel está inclinado a 83°.

**Ángulo de ataque.** Se mantiene entre −1.0° y 2.2° en todo el ascenso. Con el viento de ese día, de 1.5 m/s en superficie, el cohete vuela casi alineado con el aire.

![La pestaña Resultados de la interfaz, con el vuelo detenido a los 7.2 s](reporte-latex/figuras/propulsion-pestana-resultados.png)

**Efecto de la altitud del sitio.** El sitio está a 1395 m y ese día hacía calor. El aire tenía una densidad de 1.01 kg/m³ contra los 1.225 del nivel del mar. Desde el nivel del mar con atmósfera estándar el mismo cohete llegaría a 6649 m, 434 m menos.

## Qué tanto cambia el apogeo

Cada renglón cambia una sola cosa respecto al caso base.

| Cambio | Apogeo (m) | Diferencia | Distancia de caída (m) |
| --- | --- | --- | --- |
| Caso base | 7083 | | 4500 |
| Empuje −5 % | 6592 | −490 | 4339 |
| Empuje +5 % | 7389 | +306 | 4551 |
| Arrastre +10 % | 6890 | −193 | 4310 |
| Arrastre +25 % | 6608 | −474 | 4046 |
| Arrastre −10 % | 7288 | +205 | 4708 |
| Carga útil +2 kg | 6715 | −368 | 4479 |
| Carga útil −2 kg | 7295 | +212 | 4400 |
| Riel a 80° | 6808 | −275 | 6154 |
| Riel a 85° | 7218 | +136 | 3290 |
| Riel a 87° | 7312 | +229 | 2004 |
| Riel a 90° | 7369 | +286 | 68 |
| Viento de 8 m/s cruzado | 7110 | +27 | 4424 |
| Viento de 8 m/s de frente | 6279 | −804 | 7673 |

![Cambio del apogeo al variar un parámetro a la vez](reporte-latex/figuras/sensibilidad.png)

**Qué dice del diseño.**

- **El empuje manda.** Un 5 % de empuje vale unos 400 m de apogeo, tanto como un 20 % de arrastre. Conocer bien la curva de empuje importa más que afinar la tabla de arrastre.
- **Cada kilogramo cuesta unos 150 m.** Es la referencia para decidir si vale la pena aligerar una pieza.
- **El ángulo del riel casi no cambia el apogeo y cambia mucho dónde cae.** Entre 83° y 87° el apogeo sube 229 m y la caída se acerca de 4.5 a 2.0 km. El ángulo se elige por la zona de recuperación.
- **El viento de frente es el peor caso.** El cohete gira hacia el viento, vuela más tendido y pierde 800 m. El viento cruzado casi no afecta al apogeo.

## Recuperación

| | Vuelo libre | Solo drogue | Drogue y principal |
| --- | --- | --- | --- |
| Velocidad de descenso a 3000 m | | 38 m/s | 38 m/s |
| Velocidad de impacto | 285 m/s | 33 m/s | 12.3 m/s |
| Tiempo de vuelo | 83 s | 228 s | 249 s |
| Distancia de caída | 4500 m | 2391 m | 2395 m |
| Fuerza de apertura del drogue | | 628 N (2.0 g) | 628 N (2.0 g) |
| Fuerza de apertura del principal | | | 1700 N (5.5 g) |

![Altura contra tiempo y velocidad de descenso con las tres opciones de recuperación](reporte-latex/figuras/recuperacion.png)

El drogue tiene 0.944 m de diámetro y coeficiente de arrastre de 0.8. El principal tiene 1.514 m y coeficiente de 2.0, y se abre a 450 m sobre el sitio.

**Interpretación.** El drogue se abre en el apogeo, cuando el cohete va a 59 m/s, y lo estabiliza a 33 a 38 m/s. Baja rápido a propósito para que el viento no lo arrastre lejos. El principal se abre a baja altura y frena para el aterrizaje.

**Qué dice del diseño.**

- **El principal es chico.** Aterrizar a 12.3 m/s equivale a caer desde 7.7 m de altura. Lo usual es buscar entre 5 y 9 m/s. Para llegar a 7 m/s con los 31.5 kg de masa seca haría falta un paracaídas de unos 2.7 m de diámetro con el mismo coeficiente.
- **La apertura del principal es la carga más fuerte de la recuperación.** Son unos 1700 N, 5.5 veces el peso del cohete. Los herrajes y las cuerdas deben soportarla con margen.
- **El drogue acerca el punto de caída.** Con paracaídas el cohete cae a 2.4 km del sitio y sin él a 4.5 km, porque deja de avanzar al abrirse.
- **Sin recuperación el cohete se pierde.** Llega al suelo a 285 m/s, Mach 0.82.

Las fuerzas de apertura dependen de la constante de llenado de cada paracaídas, que es un valor supuesto. La del principal es un pico de medio segundo y cambia unos 20 N según el integrador, de 1684 N con DOP853 a 1702 N con LSODA. Por eso la doy redondeada.

## Análisis estructural

Esta sección responde a una pregunta: si el fuselaje y las aletas aguantan las fuerzas del vuelo. Tiene cuatro partes. Primero las cargas, luego el fuselaje, las aletas y la recuperación. Al final hay dos comprobaciones que hice a mano, fuera del simulador, y que marco como tales.

### Cómo se calculan las cargas

El cohete se trata como una viga libre, sin apoyos. En cada instante del ascenso se toman del simulador las fuerzas externas y se colocan sobre la viga.

- El empuje entra por el extremo trasero.
- El arrastre actúa en la punta de la nariz. Es el reparto más desfavorable para la compresión de los tramos delanteros.
- La fuerza normal se reparte entre la nariz, las aletas y el boattail según su coeficiente, cada una en su centro de presión.
- El peso de cada pieza se reparte a lo largo de su longitud.

Esas fuerzas aceleran al cohete. La aceleración produce fuerzas de inercia sobre cada tramo, proporcionales a su masa. Al cortar la viga en un punto y sumar todo lo que hay de un lado, se obtiene lo que una mitad le hace a la otra. De ahí salen tres cargas internas.

| Carga | Qué es | Qué hace sobre el tubo |
| --- | --- | --- |
| Compresión | fuerza a lo largo del eje | lo aplasta y puede pandearlo |
| Cortante | fuerza transversal | tiende a cizallarlo |
| Momento flector | giro alrededor de un eje transversal | lo dobla, comprime un lado y estira el otro |

El análisis es cuasiestático. Supone que el cohete responde como cuerpo rígido en cada instante. No incluye vibraciones.

### Los instantes más exigentes

| Instante | Tiempo (s) | Presión dinámica (Pa) | Mach | Compresión máxima (N) | Momento máximo (N·m) |
| --- | --- | --- | --- | --- | --- |
| Salida del riel | 1.05 | 324 | 0.07 | 1968 | 0.0 |
| Empuje máximo | 2.4 | 3008 | 0.22 | 2387 | 2.6 |
| Momento máximo con el viento del día | 5.5 | 19 473 | 0.58 | 1887 | 4.6 |
| Presión dinámica máxima | 10.1 | 50 028 | 1.01 | 939 | 0.3 |
| Ráfaga lateral de 9 m/s | 10.5 | 50 000 | 1.01 | 939 | 57 |

**Interpretación.** Hay dos momentos críticos y son distintos. La compresión manda al principio, cuando el empuje es máximo y el cohete está más pesado. La flexión manda a los 10 s, cuando la presión dinámica es máxima, porque cualquier ángulo de ataque produce ahí la mayor fuerza lateral.

Con el viento del día el cohete vuela casi alineado con el aire y la flexión es mínima, apenas 5 N·m. Ese día no es representativo. Por eso se calcula un caso de diseño con una ráfaga lateral de 9 m/s que llega de golpe, sin que el cohete alcance a girar. La ráfaga da un ángulo de ataque de 1.5° y multiplica el momento por doce.

### Cargas a lo largo del cohete

![Compresión, cortante y momento flector máximos en cada sección del cohete durante el ascenso](reporte-latex/figuras/cargas.png)

| Carga máxima | Con el viento del día | Con ráfaga lateral de 9 m/s |
| --- | --- | --- |
| Compresión | 2387 N junto a la cola, a los 2.4 s | igual |
| Cortante | 8 N | 101 N a 3.98 m de la punta |
| Momento flector | 5 N·m | 57 N·m a 2.53 m de la punta |

**Cómo leer la figura.**

- **La compresión crece hacia la cola.** Cada sección empuja toda la masa que tiene delante, así que la que más carga es la última. Los 400 N que aparecen desde la punta son el arrastre. El tramo donde la curva sube más rápido es el tanque, porque ahí está la masa del oxidante.
- **El cortante salta en dos puntos.** A 0.38 m está el centro de presión de la nariz y a 3.98 m el de las aletas. Son los dos lugares donde el aire empuja de lado. Entre ellos el cortante cambia poco a poco por la inercia de la masa.
- **El momento es máximo cerca del centro.** La nariz y las aletas empujan en los extremos y la masa del centro se resiste. El cohete se dobla como una regla sostenida por las puntas. El máximo cae a 2.53 m, dentro del tanque.

![La pestaña Cargas de la interfaz, con las tarjetas de compresión, momento, pandeo y flameo](reporte-latex/figuras/propulsion-pestana-cargas.png)

### Fuselaje

Cada tramo cilíndrico se comprueba con la compresión y el momento que soporta. La compresión se reparte en toda la pared y da un esfuerzo axial. El momento da un esfuerzo de flexión, máximo en el lado comprimido. Los dos se suman.

Un tubo de pared delgada falla por pandeo mucho antes de que el material se rompa. La pared se arruga, como una lata al pisarla. La fórmula clásica da el esfuerzo de pandeo de un cilindro perfecto, y la monografía NASA SP-8007 da un factor que lo reduce por las imperfecciones de un tubo real.

Para los tubos del Xitle II, con radio de 75 mm y pared de 1.5 mm:

| Cantidad | Valor |
| --- | --- |
| Relación entre radio y espesor | 50 |
| Esfuerzo de pandeo clásico (fibra de carbono) | 810 MPa |
| Factor de reducción en compresión | 0.68 |
| Factor de reducción en flexión | 0.74 |
| Carga axial de pandeo | 389 kN |
| Factor de seguridad aplicado a las cargas | 1.5 |

![Esfuerzos en cada tramo del fuselaje y margen de seguridad al pandeo](reporte-latex/figuras/esfuerzos.png)

| Tramo | Material | Compresión (N) | Momento (N·m) | Esfuerzo axial (MPa) | Esfuerzo de flexión (MPa) | Margen al pandeo | Margen de resistencia |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Coples | aluminio 6061-T6 | 622 | 25.6 | 0.88 | 0.97 | +214 | +99 |
| Tubo de recuperación | fibra de carbono | 794 | 50.6 | 1.12 | 1.92 | +126 | +124 |
| Transferidor | fibra de carbono | 839 | 54.8 | 1.18 | 2.07 | +118 | +116 |
| Tanque | fibra de carbono | 1792 | 57.4 | 2.53 | 2.17 | +80 | +80 |
| Válvulas | fibra de carbono | 1970 | 40.1 | 2.78 | 1.52 | +87 | +87 |
| Cámara de combustión | fibra de carbono | 2369 | 29.5 | 0.24 | 0.11 | más de +1000 | más de +1000 |

El margen es la resistencia dividida entre la carga multiplicada por el factor de seguridad, menos uno. Un margen positivo significa que cumple. Un margen de +80 significa que el tramo aguantaría 81 veces la carga de diseño.

**Interpretación.** El tramo más exigido es el tanque. Tiene mucha compresión por estar atrás y el momento máximo por estar al centro. Aun así trabaja a 4.7 MPa, cuando el pandeo llegaría cerca de 550 MPa. La flexión de la ráfaga pesa tanto como la compresión del empuje en los tramos delanteros, y en el tanque los dos efectos son casi iguales.

La cámara de combustión tiene una pared de 25 mm en el modelo, y por eso sus esfuerzos son diez veces menores.

**Qué dice del diseño.** Las cargas de vuelo no dimensionan el fuselaje. Un tubo con la tercera parte de la pared seguiría cumpliendo por pandeo. Lo que define los espesores es otra cosa. En el tanque es la presión interna. En los demás tubos son la fabricación, las uniones y el manejo en tierra.

### Aletas

El flameo es una vibración de la aleta que se alimenta del aire. A cierta velocidad, la torsión y la flexión de la aleta se acoplan y la oscilación crece hasta romperla en una fracción de segundo. La velocidad a la que empieza depende de la rigidez a torsión del material, del espesor, de la forma de la aleta y de la presión del aire.

Las aletas del Xitle II tienen 11 cm de envergadura, cuerda de raíz de 30 cm, cuerda de punta de 10 cm y 3 mm de espesor. El espesor es el 1 % de la cuerda de raíz. El material es fibra de carbono tejida a 0/90, con un módulo de cortante de 5 GPa.

![Velocidad del cohete durante el ascenso y velocidad de flameo de las aletas con tres configuraciones](reporte-latex/figuras/flameo.png)

| Configuración | Velocidad de flameo a 1.77 km | Cociente con la velocidad del cohete |
| --- | --- | --- |
| 0/90 con 3 mm (actual) | 265 m/s | 0.78 |
| 0/90 con 4.7 mm | 520 m/s | 1.52 |
| Con capas a ±45° y 3 mm | 503 m/s | 1.47 |

**Interpretación.** La velocidad de flameo sube con la altura porque el aire es menos denso. La del cohete sube mucho más rápido al principio. Las dos curvas se cruzan. El cohete va por encima de la velocidad de flameo entre los 7 y los 16 s de vuelo, de los 840 a los 3600 m de altura. Son nueve segundos.

El tejido a 0/90 es rígido a lo largo y a lo ancho de la aleta, pero blando a torsión, porque ninguna fibra va en diagonal. La torsión es justo lo que gobierna el flameo.

**Qué dice del diseño.** Es el punto débil que señala el análisis. Hay dos salidas y dan casi el mismo resultado.

- Subir el espesor a 4.7 mm. La velocidad de flameo crece con el espesor elevado a 1.5. El costo es un 57 % más de masa en las aletas, unos 0.6 kg en la cola, que además mueven el centro de gravedad hacia atrás.
- Agregar capas a ±45°. El módulo de cortante sube a unos 18 GPa con los mismos 3 mm y la misma masa.

La segunda opción es mejor. No cuesta masa ni estabilidad.

**Cautelas.** Hay que leer esto como una alerta y no como un veredicto.

- Las propiedades del material son de catálogo, no del laminado real.
- La fórmula viene de NACA TN 4197 y es una estimación para aletas delgadas.
- Existe otra forma de la misma fórmula, muy usada, que da una velocidad 41 % mayor. Con ella el flameo empieza a 375 m/s y el cociente es 1.10. Cumpliría sin el factor de seguridad y por poco.
- El cohete voló el 22 de junio de 2024 con rumbo constante de principio a fin. Si hubiera perdido una aleta en el ascenso, la trayectoria se habría desviado. Los datos no muestran eso.

Lo que corresponde es medir el módulo de cortante del laminado real y repetir la cuenta.

### Cargas de la recuperación

| Evento | Fuerza | En veces el peso |
| --- | --- | --- |
| Apertura del drogue en el apogeo | 628 N | 2.0 |
| Apertura del principal a 450 m | 1700 N | 5.5 |
| Empuje máximo, como referencia | 2390 N | 5.2 |

**Interpretación.** La apertura del principal es una carga del mismo orden que el empuje máximo. La diferencia es el sentido. El empuje comprime el fuselaje. El paracaídas lo jala y lo pone en tracción.

Repartida en la pared del tubo de recuperación, esa fuerza da solo 2.4 MPa. El tubo no es el problema. La carga entra por un punto, el herraje donde se amarra la cuerda, y ahí se concentra. Lo que hay que dimensionar con esos 1700 N son el herraje, su unión al fuselaje, la cuerda y las costuras del paracaídas. Con el factor de seguridad de 1.5 son 2550 N.

Estas fuerzas dependen de la constante de llenado de cada paracaídas, que es un valor supuesto. Un paracaídas que se infla más rápido da una fuerza mayor.

### Dos comprobaciones fuera del simulador

Estas dos cuentas las hice a mano con los datos del modelo. No salen del programa.

**Presión del tanque.** El óxido nitroso se guarda como líquido a su presión de vapor, que ronda los 51 bar a 20 °C y los 63 bar a 30 °C. El día del vuelo hubo 30 °C. La presión estira la pared a lo largo de la circunferencia. En un tubo de 1.5 mm de pared y 75 mm de radio, ese esfuerzo es de 250 a 310 MPa.

Eso es unas cien veces el esfuerzo que producen las cargas de vuelo en el mismo tramo. Confirma que el tanque se dimensiona por presión. También dice que la pared de 1.5 mm que usa el modelo no es la del tanque real, porque con ella quedaría poco margen para un recipiente a presión.

**Espesor que sugieren las masas.** El modelo toma el espesor de pared de los diámetros, que dan 1.5 mm en todos los tubos. Las masas cuentan otra historia.

| Tramo | Masa (kg) | Longitud (m) | Espesor que daría esa masa |
| --- | --- | --- | --- |
| Tubo de recuperación | 2.3 | 0.92 | 3.3 mm de fibra de carbono |
| Transferidor | 1.0 | 0.25 | 5.3 mm de fibra de carbono |
| Tanque | 8.7 | 1.25 | 9.2 mm de fibra de carbono o 5.4 mm de aluminio |

Las masas incluyen tapas, anillos y herrajes, así que el espesor real de pared es menor que el de la tabla. Aun así, las piezas pesan entre dos y seis veces lo que pesaría un tubo de 1.5 mm.

**Qué dice del diseño.** Los márgenes de pandeo de esta sección son conservadores si las paredes reales son más gruesas. Y hay masa estructural que las cargas de vuelo no justifican. Antes de aligerar hay que saber qué la justifica: la presión, las uniones o la fabricación. El tanque, con 8.7 kg, es donde más hay que ganar.

### Qué no cubre este análisis

- La presión interna del tanque y de la cámara de combustión, salvo la estimación anterior.
- Las uniones entre tramos, los tornillos y los coples. En cohetes de este tipo suelen fallar antes que los tubos.
- La unión de las aletas al fuselaje y la flexión de la aleta por la fuerza normal.
- Vibraciones, golpes de encendido y cargas de transporte.
- El impacto al aterrizar.
- El calentamiento. A Mach 1 es pequeño, pero la cámara de combustión trabaja caliente.
- El carácter ortótropo de la fibra de carbono. El pandeo se calcula como si el material fuera isótropo.

## El vuelo del 22 de junio de 2024

El Xitle II voló en Spaceport America, Nuevo México, hacia las 12:20 hora local. Los registros del rastreador GPS están fechados el 22 de junio de 2024.

### Qué se midió

| Registro | Contenido |
| --- | --- |
| Rastreador GPS Featherweight | 74 puntos durante el vuelo, uno por segundo, con posición, altura y velocidad |
| Telemetría ASYB | altura, presión, temperatura y aceleraciones |
| Curva de altura contra tiempo | la altura cada segundo |

| Cantidad medida | Valor |
| --- | --- |
| Apogeo sobre el sitio | 6573 m (GPS) y 6569 m (curva de altura) |
| Tiempo al apogeo | 42 s |
| Velocidad vertical máxima | 282 m/s a los 14 s, a 2577 m de altura |
| Rumbo de la trayectoria | 220° |
| Distancia horizontal en el apogeo | 2532 m |
| Último punto GPS | a los 80 s, a 399 m de altura y 4553 m del sitio |
| Velocidad en el último punto | 273 m/s hacia abajo |

**El cohete bajó sin paracaídas.** El último punto lo muestra a 399 m de altura cayendo a 273 m/s. La velocidad vertical creció sin interrupción desde el apogeo, sin el frenado que produciría un paracaídas. El sistema de recuperación no actuó. Con los datos del repositorio no puedo decir por qué.

### Condiciones del día

| Dato | Valor |
| --- | --- |
| Sitio | 32.94753° N, 106.91019° O, a 1395 m sobre el nivel del mar |
| Temperatura en superficie | 29.8 °C, unos 20 °C arriba de la atmósfera estándar |
| Presión en el sitio | 868.5 hPa |
| Viento en superficie | 1.5 m/s del oeste-noroeste |
| Viento en altura | 3.3 m/s a 5.9 km y 7.4 m/s a 7.7 km, del suroeste |
| Riel | azimut de 220°, elevación de 83° |

Los datos del tiempo son de modelo (reanálisis ERA5), no mediciones en la plataforma. El ángulo del riel no quedó registrado. Los 83° son el valor que reproduce la trayectoria GPS.

Hay además un perfil de atmósfera y viento medido en el sitio ese día por el sistema HALAS. La comparación con ese perfil está más abajo, en la sección sobre las condiciones medidas y OpenRocket, y da casi lo mismo.

### Simulación contra medición

![Trayectoria simulada y trayectoria GPS del vuelo real sobre el mapa](reporte-latex/figuras/mapa-vuelo.png)

| | Medido | Simulado |
| --- | --- | --- |
| Apogeo sobre el sitio | 6573 m | 7083 m |
| Tiempo al apogeo | 42 s | 41.7 s |
| Distancia horizontal en el apogeo | 2532 m | 2471 m |
| Rumbo | 220° | 221° |
| Velocidad al pasar por 399 m de altura | 273 m/s | 283 m/s |
| Punto final | 4553 m del sitio (aún en el aire) | 4500 m (impacto) |

La trayectoria sobre el terreno coincide. El impacto simulado queda a 85 m del último punto GPS. No es una predicción independiente, porque el ángulo del riel se ajustó para eso.

El apogeo simulado es 510 m mayor, un 7.8 %.

### Dónde aparece la diferencia

Comparé la altura y la velocidad vertical segundo a segundo.

| Tiempo (s) | Altura medida (m) | Altura simulada (m) | Velocidad vertical medida (m/s) | Velocidad vertical simulada (m/s) |
| --- | --- | --- | --- | --- |
| 5 | 458 | 414 | 158 | 180 |
| 10 | 1495 | 1728 | 244 | 333 |
| 15 | 2860 | 3326 | 279 | 294 |
| 20 | 4169 | 4643 | 236 | 234 |
| 30 | 5913 | 6397 | 118 | 119 |
| 40 | 6562 | 7068 | 16 | 17 |
| 50 | 6231 | 6754 | −80 | −79 |
| 60 | 4989 | 5513 | −166 | −167 |
| 70 | 2965 | 3481 | −234 | −236 |
| 80 | 399 | 894 | −273 | −277 |

![Altura y velocidad vertical simuladas y medidas, y la diferencia de altura entre ambas](reporte-latex/figuras/vuelo-real.png)

**Lo que se ve.**

- De los 20 s en adelante la velocidad simulada y la medida coinciden con diferencias de 1 a 4 m/s, en el ascenso y en la caída.
- La diferencia de altura a los 20 s es de 474 m y se mantiene casi igual hasta el final. Toda la diferencia de apogeo ya existía a los 20 s.
- La diferencia nace entre los 5 y los 15 s. En el simulador la velocidad vertical máxima llega a los 10.3 s y es de 335 m/s. En el vuelo llegó a los 14 s y fue de 282 m/s.

**Interpretación.** El modelo del vuelo sin motor es bueno. Si el arrastre estuviera mal, las velocidades se separarían durante el ascenso libre y la caída, y no lo hacen. Eso descarta a la atmósfera y a la tabla de arrastre en el intervalo de esos tramos, que va de Mach 0.2 a Mach 0.8.

El problema está en el quemado. En vuelo, el cohete aceleró menos entre los 5 y los 10 s y siguió acelerando hasta los 14 s. Es lo que pasaría si el motor hubiera dado menos empuje que en la prueba estática durante más tiempo. Un motor que entrega su impulso más despacio pierde más contra la gravedad y deja al cohete más abajo con la misma velocidad final, que es justo lo que muestran los datos.

Esto es consistente con la tabla de sensibilidad. Bajar el empuje 5 % deja el apogeo en 6592 m, a 19 m del medido.

Hay otra explicación que estos datos no descartan. El cohete pasó de Mach 0.8 con el motor encendido, y en ese tramo la tabla de arrastre no se puede comprobar. Un arrastre mayor que el de la tabla cerca de Mach 1 también lo habría frenado, aunque no explica que siguiera acelerando hasta los 14 s.

**Cautelas.** El GPS da un punto por segundo, así que el instante del despegue tiene una incertidumbre de alrededor de un segundo. La velocidad que reporta un GPS puede retrasarse cuando la aceleración es alta. Las dos cosas afectan la comparación en los primeros segundos. No afectan lo que pasa después de los 20 s, que es la parte más firme del análisis.

### Con las condiciones medidas y con OpenRocket

Después de escribir este reporte repetí la comparación de dos maneras. Los scripts y las tablas están en la carpeta `articulo_boletin/` del repositorio.

**Con la atmósfera y el viento medidos.** El sistema HALAS midió en el sitio el perfil de temperatura, presión y viento unas dos horas antes del despegue. Con ese perfil en lugar de los datos de modelo, la elevación que reproduce la trayectoria GPS es de 82.5° y el apogeo simulado es de 7078 m, 5 m menos que con las condiciones del resto de este reporte. En esa comparación la altura se cuenta desde la posición del cohete en la plataforma, y el apogeo medido queda en 6570 m. La diferencia es de 7.7 %, casi la misma que antes.

**OpenRocket.** La cifra de OpenRocket que daba la primera versión de este reporte, 5955 m, venía de una corrida al nivel del mar, con atmósfera estándar y lanzamiento vertical. No se podía comparar con el vuelo. Con OpenRocket 24.12 y las condiciones medidas ese día, el mismo diseño llega a 6132 m.

| | Apogeo (m) | Diferencia con el medido |
| --- | --- | --- |
| Medido (GPS) | 6570 | |
| Simulador | 7078 | +7.7 % |
| Simulador con el empuje reducido 5 % | 6601 | +0.5 % |
| OpenRocket | 6132 | −6.7 % |
| Simulador con el arrastre de OpenRocket | 6175 | −6.0 % |

Los dos programas difieren casi solo en el arrastre. Entre Mach 0.3 y 0.9 el coeficiente que calcula OpenRocket es de 30 a 61 % mayor que el de la tabla que usa el simulador. Con el arrastre de OpenRocket, el apogeo del simulador queda a 0.7 % del de OpenRocket.

**Cuál de las dos curvas de arrastre acierta.** Con el motor apagado solo actúan el peso y el arrastre, así que la energía mecánica que pierde el cohete entre dos muestras del GPS es el trabajo del arrastre. En el descenso, con Mach de 0.23 a 0.80, el coeficiente que explica esa pérdida es 0.354. La tabla del simulador da 0.353 en promedio y OpenRocket 0.522. Es la conclusión de la sección anterior, ahora con un número: por debajo de Mach 0.8 la tabla del simulador coincide con el vuelo. La cifra supone la masa sin propelente del modelo, 31.5 kg, porque lo que mide el vuelo es el cociente entre el arrastre y la masa.

Por encima de Mach 0.8 no hay prueba. El motor estaba encendido y el empuje en vuelo no se midió, así que ahí no se pueden separar el empuje y el arrastre. Lo que falta por explicar está en el quemado: o el motor empujó menos que en la prueba estática, o el arrastre cerca de Mach 1 es mayor que el de la tabla.

### Qué dejó el vuelo

- El cohete voló estable y recto. El rumbo se mantuvo en 220° de principio a fin.
- Alcanzó 6573 m sobre el sitio, 7968 m sobre el nivel del mar.
- La recuperación falló y el cohete se perdió.
- Durante el quemado el cohete aceleró menos de lo que predice el modelo. O el motor no se comportó igual que en la prueba estática, o el arrastre cerca de Mach 1 es mayor que el de la tabla.
- En el vuelo sin motor, por debajo de Mach 0.8, el arrastre medido coincide con el de la tabla del simulador.

## Qué dice todo esto del diseño

**Lo que está bien resuelto.**

- La estabilidad. Hay margen en todo el vuelo y crece con el tiempo.
- La salida del riel. Los 25 m/s dan control desde el primer instante.
- La aceleración. Los 4.6 g son suaves para la carga y la electrónica.
- La resistencia del fuselaje a las cargas de vuelo.

**Lo que conviene revisar, en orden de importancia.**

1. **La recuperación.** Falló en el vuelo y el paracaídas principal es chico. Es lo que decide si el cohete se recupera.
2. **Las aletas.** Hay que medir el laminado real y confirmar el flameo. Si el resultado se sostiene, agregar capas a ±45° lo resuelve sin aumentar el espesor ni la masa.
3. **El motor.** La cola de 11 s no aporta, y el empuje en vuelo parece distinto al de la prueba estática. Medir la presión de cámara o el empuje en vuelo cerraría la duda, y dejaría comprobar también el arrastre por encima de Mach 0.8.
4. **El paso por Mach 1.** El cohete vuela en la zona de mayor arrastre y donde el modelo de estabilidad es menos confiable. Un diseño que se quede claramente abajo o pase claramente arriba es más fácil de predecir.
5. **La masa estructural.** Las piezas pesan varias veces lo que las cargas de vuelo piden. El tanque es la más pesada. Cada kilogramo vale unos 150 m de apogeo.
6. **Los herrajes de la recuperación.** Deben soportar 1700 N de apertura, 2550 N con el factor de seguridad.

**Lo que hay que medir para confiar más en estos números.**

- La posición real de las aletas sobre el fuselaje.
- La masa del cohete armado y la del propelente cargado.
- Las propiedades del laminado de las aletas y del fuselaje.
- El ángulo del riel el día del lanzamiento.

## Límites de este análisis

- El modelo tiene tres grados de libertad. No hay giro sobre el eje ni guiñada.
- El centro de presión y los coeficientes de fuerza normal son los de Barrowman, sin corrección cerca de Mach 1.
- El empuje es el de la prueba estática, sin corregir por la menor presión del aire en altura.
- La masa del propelente se reparte según el impulso entregado, porque la tabla de masa y la curva de empuje no duran lo mismo.
- El análisis estructural es cuasiestático. No incluye vibraciones ni la presión interna del tanque.
- Las propiedades de los materiales y las constantes de llenado de los paracaídas son valores supuestos.
- El viento y la temperatura del día son datos de modelo. Con el perfil medido por HALAS el apogeo cambia 5 m.
- La tabla de arrastre solo está comprobada con el vuelo entre Mach 0.2 y 0.8.

## Cómo repetir los números

Con la interfaz, todos los valores aparecen al abrirla y ejecutar la simulación.

```bash
python -m Simulador.GUI.PropulsionGUI
```

| Sección del reporte | Dónde verla |
| --- | --- |
| El cohete y la estabilidad | pestañas Cohete y Análisis (CG-CP) |
| El motor | pestaña Tablas de Datos |
| El vuelo simulado | pestaña Resultados |
| Recuperación | pestaña Simulación, opción de recuperación |
| Análisis estructural | pestaña Cargas |
| Vuelo real | pestaña Mapa |

Las figuras de este reporte se generan con `python docs/reporte-latex/generar_figuras.py`. Las variaciones de la tabla de sensibilidad se obtienen cambiando un campo a la vez. Para el empuje y el arrastre hay que importar un CSV con la columna escalada. Los datos medidos están en `Archivos/DatosVuelo/`, y las condiciones del día en `condiciones_2024-06-22.json`.

La comparación con las condiciones medidas por HALAS y con OpenRocket se repite con `python -m articulo_boletin.validacion`, y el balance de energía del arrastre con `python -m articulo_boletin.arrastre`. El archivo `articulo_boletin/LEEME.md` explica cómo se mide cada cosa.

Usé la semilla de viento 2024. Con la semilla vacía las ráfagas cambian en cada corrida y el apogeo varía unas decenas de metros.
