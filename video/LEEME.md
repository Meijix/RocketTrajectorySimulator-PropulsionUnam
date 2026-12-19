# Videos del simulador

Fuentes de dos videos hechos con [Manim](https://www.manim.community/).

| Video | Qué explica | Capítulos | Duración | Archivo en `salida/` |
| --- | --- | --- | --- | --- |
| El simulador | qué hace el repositorio, cómo lo hace y por qué: el modelo, las ecuaciones, los resultados y la interfaz | `c00.py` a `c14.py` | 31 min | `simulador-de-vuelo-propulsion-unam.mp4` |
| El código por dentro | cómo está escrito: qué función hace qué, cómo se conectan los módulos y cómo se guardan los datos, en la biblioteca y en la interfaz | `k00.py` a `k14.py` | 48 min | `el-codigo-por-dentro.mp4` |

Los dos llevan subtítulos en español incrustados (se pueden apagar en el reproductor). Junto a cada uno están sus subtítulos en `.srt`, una portada y `...-capitulos.txt`, la lista de capítulos con sus tiempos, que sirve tal cual para la descripción de YouTube. La carpeta `salida/` no se sube al repositorio, porque los videos pesan demasiado.

En el segundo video, el código que aparece en pantalla se lee de los archivos del repositorio al renderizar, con sus números de línea reales; solo se omiten comentarios, docstrings y líneas en blanco. Cada lámina comprueba que su primera línea siga conteniendo el texto esperado, así que si el código cambia, el render falla en lugar de mostrar otra cosa.

## Qué hay aquí

| Archivo | Contenido |
| --- | --- |
| `c00.py` a `c14.py` | primer video: un capítulo por archivo, con su narración escrita junto a las animaciones |
| `k00.py` a `k14.py` | segundo video: cada capítulo es una lista de láminas, y cada lámina un fragmento de código con los pasos que lo señalan |
| `comun.py` | colores y letras (los de PropulsionGUI en modo oscuro), el dibujo del cohete, las gráficas, los fragmentos de código (`fragmento`, `franja`) y las escenas base, que sincronizan cada animación con su frase |
| `datos.py` | corre el simulador y guarda en `datos/datos.json` lo que dibujan las escenas |
| `hacer_audio.py` | genera la narración, una frase por archivo, y escribe `guion.md` |
| `montar.py` | renderiza los capítulos en 1080p, los une y añade capítulos y subtítulos; con `--codigo`, el segundo video |
| `revisar.sh` | borrador rápido de un capítulo y hoja de contactos para revisarlo |
| `guion.md`, `guion-codigo.md` | el texto completo de la narración de cada video |

Todas las gráficas salen de datos reales: el vuelo del Xitle II que calcula el simulador con sus valores por omisión y las tablas de `articulo_boletin/tablas/`. Las capturas de la interfaz son las de `articulo_boletin/figuras/interfaz/oscuro/` y `docs/images/`.

## Cómo volver a hacerlo

Desde esta carpeta, salvo el primer paso. Hace falta `ffmpeg`, una instalación de LaTeX y macOS para la voz.

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python manim numpy scipy pandas matplotlib customtkinter tkintermapview tqdm seaborn

cd .. && video/.venv/bin/python video/datos.py && cd video   # datos del vuelo
for c in [ck][0-9]*.py; do .venv/bin/manim -ql -s $c $(echo ${c%.py} | tr a-z A-Z); done   # recoge las frases
.venv/bin/python hacer_audio.py                              # narración de los dos videos
.venv/bin/python montar.py                                   # primer video: render final y montaje
.venv/bin/python montar.py --codigo                          # segundo video
```

`montar.py C03 C07` vuelve a renderizar solo esos capítulos y une todo de nuevo; `montar.py --codigo K05`, lo mismo en el segundo video.

## Cambiar la voz

La narración usa la voz Paulina del sistema. Cada frase es un archivo `audio/<clave>.wav`, y las escenas esperan lo que dure. Para grabarla con otra voz:

1. Leer las frases de `guion.md` o de `guion-codigo.md`.
2. Sustituir los `.wav` de `audio/` por las grabaciones, con el mismo nombre.
3. Correr `hacer_audio.py`, que vuelve a medir las duraciones, y después `montar.py`.

La lista `PRONUNCIACION` de `hacer_audio.py` dice cómo se pronuncia lo que la voz sintética leería mal (Xitle, Dormand-Prince, SciPy). No cambia el texto de los subtítulos.

## Cambiar el texto o una animación

La narración de cada frase está en el propio capítulo, dentro de `with self.voz("..."):`. Las animaciones de ese bloque ocurren mientras se dice la frase. Después de cambiar un texto hay que correr `manim -ql -s` sobre ese capítulo, `hacer_audio.py` y `montar.py` con el nombre del capítulo.
