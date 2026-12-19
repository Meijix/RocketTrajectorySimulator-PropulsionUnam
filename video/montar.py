"""Render final y montaje del video.

    .venv/bin/python montar.py            renderiza todos los capítulos en 1080p y los une
    .venv/bin/python montar.py C03 C07    vuelve a renderizar solo esos y une todo de nuevo
    .venv/bin/python montar.py --unir     solo une lo ya renderizado
    .venv/bin/python montar.py --codigo   lo mismo para el segundo video, el del código (capítulos k00 a k14)

Deja en salida/: el video (con subtítulos incrustados), los subtítulos .srt, la lista de
capítulos con sus tiempos y una portada. Antes hay que tener la narración (hacer_audio.py).
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))
os.chdir(AQUI)
sys.path.insert(0, AQUI)
SERIE = "K" if "--codigo" in sys.argv else "C"
CAPITULOS = [f"{SERIE}{i:02d}" for i in range(15)]
NOMBRES_K = ["Apertura", "Los módulos y cómo se conectan", "Componentes", "El cohete", "Atmósfera y viento", "La función de derivadas",
             "Los integradores", "El ciclo de simulación", "Cómo se guardan los datos", "Cargas y resistencia", "El backend de la interfaz",
             "La ventana principal", "Formularios, gráficas y mapa", "Pruebas y ejecutable", "Una simulación, de principio a fin"]
NOMBRES = NOMBRES_K if SERIE == "K" else ["Apertura", "El problema y el porqué", "Qué hace y cómo está organizado", "El cohete, pieza por pieza", "El motor y la masa",
           "La atmósfera y el viento", "Las ecuaciones de movimiento", "Los métodos numéricos", "Un vuelo completo", "Qué se genera",
           "Cargas y resistencia", "La interfaz gráfica", "¿Se puede confiar?", "Por qué así, y sus límites", "Cómo usarlo"]
TITULO = "El código por dentro · Simulador de vuelo de cohetes" if SERIE == "K" else "Simulador de vuelo de cohetes · Propulsión UNAM"
SALIDA = os.path.join(AQUI, "salida")
FINAL = os.path.join(SALIDA, "el-codigo-por-dentro.mp4" if SERIE == "K" else "simulador-de-vuelo-propulsion-unam.mp4")


def ruta(cap):
    return os.path.join("media", "videos", cap.lower(), "1080p30", cap + ".mp4")


def renderizar(cap):
    r = subprocess.run([".venv/bin/manim", "-qh", "--fps", "30", "--disable_caching", cap.lower() + ".py", cap],
                       capture_output=True, text=True)
    ok = r.returncode == 0 and os.path.exists(ruta(cap))
    print(("listo  " if ok else "FALLÓ  ") + cap, flush=True)
    if not ok:
        print(r.stdout[-1500:], r.stderr[-3000:])
    return ok


def duracion(archivo):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", archivo],
                                capture_output=True, text=True).stdout)


def marca(t):
    h, resto = divmod(t, 3600)
    m, s = divmod(resto, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}"


def partir(texto, ancho=62):
    """Corta una frase en renglones de subtítulo."""
    palabras, lineas, actual = texto.split(), [], ""
    for p in palabras:
        if len(actual) + len(p) + 1 > ancho and actual:
            lineas.append(actual)
            actual = p
        else:
            actual = (actual + " " + p).strip()
    lineas.append(actual)
    return lineas


def unir():
    from comun import DURACIONES, huella
    os.makedirs(SALIDA, exist_ok=True)
    faltan = [c for c in CAPITULOS if not os.path.exists(ruta(c))]
    if faltan:
        sys.exit(f"Faltan capítulos: {faltan}")
    inicio, srt, meta, n, sin_audio = 0.0, [], [], 0, []
    with open(os.path.join(SALIDA, "lista.txt"), "w") as f:
        for cap, nombre in zip(CAPITULOS, NOMBRES):
            f.write(f"file '{os.path.abspath(ruta(cap))}'\n")
            d = duracion(ruta(cap))
            m, seg = divmod(int(inicio), 60)
            meta.append(f"{m:02d}:{seg:02d} {nombre}")
            for texto, a, b in json.load(open(os.path.join("tiempos", cap + ".json"), encoding="utf-8")):
                if huella(texto) not in DURACIONES:
                    sin_audio.append((cap, texto[:50]))
                # una frase larga se reparte en varios subtítulos de dos renglones
                # se reparte en bloques parejos, para que no quede un renglón suelto al final
                n_bloques = max(1, -(-len(texto) // 118))
                palabras, bloques, meta_letras = texto.split(), [], len(texto) / n_bloques
                actual = []
                for p in palabras:
                    actual.append(p)
                    if len(" ".join(actual)) >= meta_letras and len(bloques) < n_bloques - 1:
                        bloques.append(partir(" ".join(actual)))
                        actual = []
                if actual:
                    bloques.append(partir(" ".join(actual)))
                letras = [sum(len(l) for l in bl) for bl in bloques]
                t = a
                for bl, k in zip(bloques, letras):
                    dt = (b - a) * k / sum(letras)
                    n += 1
                    srt.append(f"{n}\n{marca(inicio + t)} --> {marca(inicio + t + dt)}\n" + "\n".join(bl) + "\n")
                    t += dt
            inicio += d
    if sin_audio:
        print("AVISO: frases sin audio:", sin_audio)
    ruta_srt = FINAL[:-4] + ".srt"
    open(ruta_srt, "w", encoding="utf-8").write("\n".join(srt))
    # Los capítulos van en una lista de tiempos aparte (sirve tal cual para la descripción de YouTube). No se
    # incrustan: este ffmpeg escribe mal la pista de capítulos del MP4 cuando uno dura más de 45 s.
    open(FINAL[:-4] + "-capitulos.txt", "w", encoding="utf-8").write("\n".join(meta) + "\n")
    unido = os.path.join(SALIDA, "unido.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(SALIDA, "lista.txt"), "-c", "copy", unido], check=True)
    # volumen parejo de la voz, capítulos y subtítulos incrustados (se pueden apagar en el reproductor)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", unido, "-i", ruta_srt,
                    "-map", "0:v", "-map", "0:a", "-map", "1:0", "-map_chapters", "-1",
                    "-metadata", "title=" + TITULO, "-metadata", "artist=Natalia Edith Mejia Bautista",
                    "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k",
                    "-c:s", "mov_text", "-metadata:s:s:0", "language=spa", "-metadata:s:a:0", "language=spa",
                    "-movflags", "+faststart", FINAL], check=True)
    os.remove(unido)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "8", "-i", FINAL, "-frames:v", "1", FINAL[:-4] + "-portada.png"], check=True)
    print(f"Video: {FINAL}\nDuración: {duracion(FINAL) / 60:.1f} min · {os.path.getsize(FINAL) / 1e6:.0f} MB · {n} subtítulos")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--unir" not in sys.argv:
        with ThreadPoolExecutor(max_workers=6) as pool:
            resultados = list(pool.map(renderizar, args or CAPITULOS))
        if not all(resultados):
            sys.exit("Algún capítulo falló; no se une.")
    unir()
