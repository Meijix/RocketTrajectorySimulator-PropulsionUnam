# Experimentos del artículo del boletín

Scripts que generan los resultados numéricos, las tablas y las figuras de la versión corregida
del artículo «Simulación numérica de la dinámica de vuelo de un cohete suborbital». Usan el
código del simulador tal como está en este repositorio. Todos se corren desde la raíz.

| Orden | Comando | Qué hace | Sección |
| --- | --- | --- | --- |
| 1 | `python -m articulo_boletin.casos_referencia` | Tres problemas de referencia, 40 configuraciones más un barrido de tolerancias; error medido en una malla común | 3 |
| 2 | `python -m articulo_boletin.decision` | Tabla de decisión con reglas explícitas | 3 |
| 3 | `python -m articulo_boletin.figuras_referencia` | Figuras de convergencia y de trabajo contra precisión | 3 |
| 4 | `python -m articulo_boletin.validacion` | Vuelo medido contra la simulación, con las condiciones de ese día | 5 |
| 5 | `python -m articulo_boletin.figura_validacion` | Figura de la validación | 5 |
| — | `python -m articulo_boletin.openrocket` | Escribe el viento del día y el motor en los formatos que lee OpenRocket e imprime las condiciones que hay que capturar ahí | 5 |
| 6 | `python -m articulo_boletin.rigidez` | Rigidez y comparación de integradores sobre el vuelo completo (tarda unos tres minutos) | 3 |
| 7 | `python -m articulo_boletin.figura_integradores_vuelo` | Figura de trabajo contra precisión en el vuelo completo | 3 |
| 8 | `xvfb-run -a -s "-screen 0 2800x1800x24" python -m articulo_boletin.capturas_interfaz` | Capturas de la interfaz; las pestañas de resultados, mapa y cargas muestran el vuelo de la sección 5 (en una computadora con pantalla basta `python -m ...`) | 4 |

`python -m articulo_boletin.condiciones_dia ruta/HALAS_20240622160436_avg.SH4` vuelve a generar
`datos/condiciones_halas_2024-06-22.json` a partir del perfil medido por HALAS. El archivo HALAS
no está en el repositorio.

## Qué hay en cada carpeta

- `tablas/` resultados en CSV y JSON. `decision.csv` es la tabla de decisión;
  `validacion_magnitudes.csv` y `validacion_errores_pct.csv` son la tabla de la validación;
  `rigidez_integradores.csv` es la comparación de integradores en el vuelo completo.
- `figuras/` figuras en PNG (300 dpi) y PDF. `figuras/interfaz/` tiene las capturas.
- `datos/` condiciones del día del vuelo, y el viento y el motor en los formatos de OpenRocket.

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
- **OpenRocket.** Para compararlo hay que correrlo con las mismas condiciones (las imprime
  `openrocket.py`) y exportar la simulación a `datos/openrocket_dia.csv`, en metros y metros por
  segundo y con la fila de nombres de las variables. El diseño es `Xitle5.ork` con el motor
  `MegPun28mayo`, que es la curva de la prueba estática que usa el simulador;
  `datos/MegPun28mayo.eng` es ese motor en el formato de OpenRocket y su huella coincide con la
  que guarda el diseño. Con ese archivo en su lugar,
  `validacion.py` añade la columna de OpenRocket a las tablas y `figura_validacion.py` su curva
  a la figura. La exportación vieja del repositorio (`Archivos/OpenRocketViento.csv`) usó la
  atmósfera estándar al nivel del mar y lanzamiento vertical, y no es comparable.
