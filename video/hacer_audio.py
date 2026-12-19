"""Narración del video con la voz del sistema (macOS, `say`).

    .venv/bin/python hacer_audio.py            genera lo que falte
    .venv/bin/python hacer_audio.py --todo     vuelve a generar todo

Lee las frases de tiempos/C*.json (las escribe cada escena al renderizarse; basta un
borrador con `manim -ql -s`), genera un .wav por frase en audio/ y guarda sus duraciones en
audio/duraciones.json. También escribe guion.md, con todo el texto, por si se quiere grabar
la narración con otra voz: basta sustituir los .wav y volver a correr este script.
"""
import glob
import json
import os
import re
import subprocess
import sys
import wave

from comun import AUDIO, TIEMPOS, huella

VOZ, RITMO = "Paulina", "176"
# Cómo se dice lo que la voz leería mal. El texto de los subtítulos no cambia.
PRONUNCIACION = [
    (r"Xitle II", "Shitle dos"), (r"Xitle", "Shitle"), (r"OpenRocket", "Open Róket"), (r"RocketPy", "Róket Pai"),
    (r"SciPy", "Sái Pai"), (r"Spaceport America", "Spéisport América"), (r"RK45", "erre ka cuarenta y cinco"),
    (r"LSODA", "ele soda"), (r"Dormand-Prince", "Dórmand Prins"), (r"Runge-Kutta-Fehlberg", "Runge Kuta Félberg"),
    (r"Runge-Kutta", "Runge Kuta"), (r"\bEuler\b", "Óiler"), (r"\bHeun\b", "Join"), (r"Barrowman", "Bárrouman"),
    (r"\bMach\b", "Mac"), (r"boattail", "bout teil"), (r"\bdrogue\b", "drog"), (r"backend", "bákend"),
    (r"tkinter", "te ka ínter"), (r"\bTk\b", "te ka"), (r"\bJSON\b", "yéison"), (r"\bCSV\b", "ce ese uve"),
    (r"README", "rid mi"), (r"pytest", "pai test"), (r"Python", "Páiton"), (r"GitHub", "Guít jab"), (r"\bMIT\b", "eme i te"),
    (r"fun_derivs", "fun derivs"), (r"Ursula", "Úrsula"), (r"\bdocs\b", "docs"), (r"Propulsión UNAM", "Propulsión Unam"),
    (r"Fehlberg", "Félberg"), (r"solve_ivp", "solv i ve pe"), (r"NumPy", "Nam Pai"), (r"DataFrame", "déita freim"),
    (r"StringVar", "string var"), (r"\bspawn\b", "spon"), (r"\btry\b", "trai"), (r"\bNone\b", "non"), (r"PyInstaller", "Pai instóler"),
    (r"matplotlib", "mat plot lib"), (r"OpenStreetMap", "Open Strit Map"), (r"\bgid\b", "ge i de"), (r"\bApp\b", "ap"),
    (r"DOPRI5", "dopri cinco"), (r"d'Alembert", "dalambér"), (r"Knacke", "Knake"), (r"\bPIE\b", "pie"),
]


def pronunciar(texto):
    for patron, dicho in PRONUNCIACION:
        texto = re.sub(patron, dicho, texto)
    return texto


def main():
    os.makedirs(AUDIO, exist_ok=True)
    ruta_dur = os.path.join(AUDIO, "duraciones.json")
    duraciones = {}
    if os.path.exists(ruta_dur) and "--todo" not in sys.argv:
        duraciones = json.load(open(ruta_dur, encoding="utf-8"))
    total, nuevas = 0.0, 0
    guiones = {"C": [], "K": []}
    for archivo in sorted(glob.glob(os.path.join(TIEMPOS, "[CK][0-9][0-9].json"))):
        capitulo = os.path.basename(archivo)[:-5]
        guion = guiones[capitulo[0]]
        guion.append(f"\n## {capitulo}\n")
        for texto, _, _ in json.load(open(archivo, encoding="utf-8")):
            clave = huella(texto)
            wav = os.path.join(AUDIO, clave + ".wav")
            if clave not in duraciones or not os.path.exists(wav):
                aiff = os.path.join(AUDIO, clave + ".aiff")
                subprocess.run(["say", "-v", VOZ, "-r", RITMO, "-o", aiff, pronunciar(texto)], check=True)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", aiff, "-ar", "44100", "-ac", "1", wav], check=True)
                os.remove(aiff)
                nuevas += 1
            with wave.open(wav) as w:
                duraciones[clave] = round(w.getnframes() / w.getframerate(), 3)
            total += duraciones[clave]
            guion.append(texto + "\n")
    json.dump(duraciones, open(ruta_dur, "w", encoding="utf-8"), indent=0)
    for serie, nombre, titulo in (("C", "guion.md", "Guion del video"), ("K", "guion-codigo.md", "Guion del video del código")):
        if guiones[serie]:
            with open(os.path.join(os.path.dirname(AUDIO), nombre), "w", encoding="utf-8") as f:
                f.write(f"# {titulo}\n\nTexto de la narración, capítulo por capítulo, tal como aparece en los subtítulos.\n"
                        + "\n".join(guiones[serie]))
    print(f"{nuevas} frases nuevas; narración total: {total / 60:.1f} min")


if __name__ == "__main__":
    main()
