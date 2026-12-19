# Experimentos del artículo del boletín

Scripts que generan los resultados numéricos, las tablas y las figuras de la versión corregida
del artículo «Simulación numérica de la dinámica de vuelo de un cohete suborbital». Usan el
código del simulador tal como está en este repositorio. Todos se corren desde la raíz.

Responden tres preguntas. La primera es qué integrador conviene: se mide en tres problemas de
referencia y se decide con reglas escritas de antemano. La segunda es si el modelo del vuelo
completo es rígido, porque de eso depende que baste un método explícito. La tercera es qué tan
cerca queda la simulación del vuelo medido, y por qué OpenRocket da otro apogeo con las mismas
condiciones. De la segunda salen el integrador y las tolerancias que el simulador usa por omisión.

| Orden | Comando | Qué hace | Sección |
| --- | --- | --- | --- |
| 1 | `python -m articulo_boletin.casos_referencia` | Tres problemas de referencia, 40 configuraciones más un barrido de tolerancias; error medido en una malla común | 3 |
| 2 | `python -m articulo_boletin.decision` | Tabla de decisión con reglas explícitas | 3 |
| 3 | `python -m articulo_boletin.figuras_referencia` | Figuras de convergencia y de trabajo contra precisión | 3 |
| 4 | `python -m articulo_boletin.validacion` | Vuelo medido contra la simulación, con las condiciones de ese día | 5 |
| 5 | `python -m articulo_boletin.figura_validacion` | Figura de la validación | 5 |
| — | `python -m articulo_boletin.openrocket` | Escribe el viento del día y el motor en los formatos que lee OpenRocket e imprime las condiciones que hay que capturar ahí | 5 |
| — | `python -m articulo_boletin.arrastre` | Compara la tabla de arrastre del simulador con la de OpenRocket y prueba las dos con los tramos del vuelo sin motor | 5 |
| 6 | `python -m articulo_boletin.rigidez` | Rigidez y comparación de integradores sobre el vuelo completo (tarda unos tres minutos) | 3 |
| 7 | `python -m articulo_boletin.figura_integradores_vuelo` | Figura de trabajo contra precisión en el vuelo completo | 3 |
| 8 | `xvfb-run -a -s "-screen 0 2800x1800x24" python -m articulo_boletin.capturas_interfaz` | Capturas de la interfaz; las pestañas de resultados, mapa y cargas muestran el vuelo de la sección 5 (en una computadora con pantalla basta `python -m ...`) | 4 |

`python -m articulo_boletin.condiciones_dia ruta/HALAS_20240622160436_avg.SH4` vuelve a generar
`datos/condiciones_halas_2024-06-22.json` a partir del perfil medido por HALAS. El archivo HALAS
no está en el repositorio.

## Qué hay en cada carpeta

- `tablas/` resultados en CSV y JSON. `decision.csv` es la tabla de decisión;
  `validacion_magnitudes.csv` y `validacion_errores_pct.csv` son la tabla de la validación;
  `rigidez_integradores.csv` es la comparación de integradores en el vuelo completo y
  `rigidez_autovalores.csv` los autovalores del jacobiano a lo largo del vuelo;
  `openrocket_condiciones.csv` es la revisión de la corrida de OpenRocket; las cuatro tablas
  `arrastre_*.csv` son la comparación del arrastre.
- `figuras/` figuras en PNG (300 dpi) y PDF. `figuras/interfaz/` tiene las capturas en modo
  claro y `figuras/interfaz/oscuro/` en modo oscuro.
- `datos/` condiciones del día del vuelo, el viento y el motor en los formatos de OpenRocket, y
  lo que se exportó de OpenRocket: la corrida con las condiciones del día y su coeficiente de
  arrastre contra el número de Mach.

## Cómo se mide cada cosa

- **Error en los problemas de referencia.** Todos los métodos se comparan en los mismos
  instantes, t = 1, 2, ..., T segundos. Los de paso fijo tienen nodos ahí; los adaptativos se
  evalúan con su salida densa. El error es la raíz del promedio de los cuadrados de la distancia.
- **Referencia del arrastre cuadrático.** No tiene solución elemental. La referencia es una
  integración con DOP853 y tolerancia 1e-13. Coincide con Radau a 3e-12 m y reproduce a 1e-12 m
  la solución cerrada del tiro vertical con arrastre cuadrático.
- **Vuelo medido.** El tiempo se cuenta desde el despegue y la altura desde la posición en la
  plataforma. El registro GPS termina en el aire, a unos 395 m, así que la comparación termina
  ahí y no en el impacto.
- **Elevación de lanzamiento.** Las condiciones del día usan 82.5°. No es una medición: es la
  elevación con la que la simulación reproduce la distancia horizontal del último punto GPS
  (`validacion.elevacion_estimada` da 82.55°). El ángulo nominal del riel era de 88°.
- **Integración del vuelo.** Los scripts integran con Dormand-Prince 5(4), tolerancia relativa
  1e-6 y paso máximo de 1 s, que es la configuración que sale mejor en `rigidez.py` y la que el
  simulador usa por omisión desde diciembre de 2026. Antes traía DOP853 con paso máximo de
  0.01 s, que da el mismo apogeo (difiere 0.06 m) con unas veinte veces más evaluaciones.
  `vuelo_xitle.CONFIGURACION_ANTERIOR` reproduce esa configuración.
- **Cuánto cambian las cifras del vuelo completo.** El lado derecho de las ecuaciones no es suave
  (tablas, salida del riel, apagado del motor), así que una diferencia en el último dígito del
  redondeo cambia qué pasos acepta un método de paso variable y, con ello, su error. Las corridas
  de paso fijo no cambian. `tablas/rigidez_integradores.csv` es la corrida del artículo; las
  tablas `rigidez_integradores_SkylakeX.csv` y `rigidez_integradores_Sandybridge.csv` son la misma
  corrida en la misma máquina con otros dos núcleos de OpenBLAS, que solo alteran ese redondeo
  (`OPENBLAS_CORETYPE=SkylakeX python -m articulo_boletin.rigidez`; la del artículo corresponde a
  `Haswell`). Con `rtol = 1e-6` el número de evaluaciones cambia menos de 3 % y el error queda
  entre 0.06 y 0.21 m con Dormand-Prince 5(4), entre 0.02 y 0.26 m con Dormand-Prince 8(5,3),
  entre 0.006 y 0.044 m con BDF y entre 0.003 y 0.005 m con LSODA. En otra máquina o con otra
  versión de NumPy saldrán valores distintos dentro de esos órdenes de magnitud.
- **Capturas de la interfaz.** `capturas_interfaz.py` las hace en modo claro (`figuras/interfaz/`),
  que es el que usa el artículo; con el argumento `oscuro` las hace en modo oscuro
  (`figuras/interfaz/oscuro/`).
- **OpenRocket.** Para compararlo hay que correrlo con las mismas condiciones (las imprime
  `openrocket.py`) y exportar la simulación a `datos/openrocket_dia.csv`, en metros y metros por
  segundo y con la fila de nombres de las variables (en inglés o en español). Antes de usarla,
  `openrocket.comprobar` revisa que la corrida tenga el sitio, la atmósfera, el viento, el riel,
  la masa y el paso de tiempo del día del vuelo; `python -m articulo_boletin.openrocket ruta.csv`
  imprime esa revisión para cualquier archivo. El diseño es `Xitle5.ork` con el motor
  `MegPun28mayo`, que es la curva de la prueba estática que usa el simulador;
  `datos/MegPun28mayo.eng` es ese motor en el formato de OpenRocket y su huella coincide con la
  que guarda el diseño. Con ese archivo en su lugar,
  `validacion.py` añade la columna de OpenRocket a las tablas y `figura_validacion.py` su curva
  a la figura. `datos/openrocket_dia.csv` es la corrida de OpenRocket 24.12 con las condiciones del día
  (`tablas/openrocket_condiciones.csv` guarda su revisión). La exportación vieja del repositorio (`Archivos/OpenRocketViento.csv`) usó la
  atmósfera estándar al nivel del mar y lanzamiento vertical, y no es comparable.
- **Arrastre.** El simulador usa la tabla `Archivos/cdmachXitle.csv`. `datos/openrocket_cd_mach.csv`
  es el coeficiente que calcula OpenRocket 24.12 para `Xitle5.ork` (Herramientas > Análisis de
  componentes > Plot / Export, Mach de 0 a 3 en pasos de 0.03); entre Mach 0.3 y 0.9 es de 30 a
  61 % mayor que el de la tabla. `arrastre.py` prueba las dos curvas con el vuelo. Después del
  quemado solo actúan el peso y el arrastre, así que la energía mecánica que pierde el cohete
  entre dos muestras del GPS es el trabajo del arrastre. En el descenso (34 muestras, Mach de
  0.23 a 0.80) el coeficiente que explica la pérdida es 0.354; la tabla da 0.353 en promedio y
  OpenRocket 0.522. Lo que mide el vuelo es C_D A / m, así que esa cifra es proporcional a la
  masa después del quemado (31.5 kg). Por encima de Mach 0.8 no hay prueba, porque el motor
  estaba encendido. Con el arrastre de OpenRocket el simulador da un apogeo de 6175 m, a 0.7 %
  del de OpenRocket (6132 m). Resultados en `tablas/arrastre_*.csv` y `figuras/fig_arrastre`.
