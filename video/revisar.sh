#!/bin/sh
# Borrador de un capítulo y hoja de contactos para revisarlo.
#   sh revisar.sh C03 [segundos entre cuadros]
# Deja el video en media/videos/<archivo>/480p15/ y la hoja en revision/<Capítulo>.png
cd "$(dirname "$0")"
cap="$1"; cada="${2:-7}"
arch=$(echo "$cap" | tr 'A-Z' 'a-z')
.venv/bin/manim -ql --disable_caching "$arch.py" "$cap" 2>&1 | grep -v "SyntaxWarning\|re.match\|^  m\|Manim Community" | tail -25
video="media/videos/$arch/480p15/$cap.mp4"
mkdir -p revision
rm -f revision/"$cap"_*.png
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$video")
ffmpeg -v error -y -i "$video" -vf "fps=1/$cada,scale=854:-1,tile=3x4:padding=6:color=0x333333" revision/"$cap"_%02d.png
echo "$cap: $dur s -> $(ls revision/"$cap"_*.png | tr '\n' ' ')"
