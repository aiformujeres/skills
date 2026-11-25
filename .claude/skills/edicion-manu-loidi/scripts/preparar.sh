#!/bin/bash
# Paso 1 de edicion-manu-loidi: arma la carpeta del video, corta el tramo de la charla como crudo, lo transcribe y
# sincroniza los clips del celular. Nunca pisa lo que ya hay (plan.py, spec.py, Remotion retocado se conservan).
# uso: bash preparar.sh <carpeta del video> <charla.mp4> <desde s> <hasta s> <clip celular> [clip...]
#   desde/hasta: el tramo de la charla de donde sale el video (con 5-10 s de margen). Los clips: todos los que
#   puedan cubrir ese tramo (los que no, sincro.py lo dice).
set -e
mkdir -p "$1"; C="$(cd "$1" && pwd)"; CH="$2"; DESDE="$3"; HASTA="$4"; shift 4
SK="$HOME/.claude/skills/edicion-manu-loidi"; H="$HOME/.claude/skills/edicion-heras"; PY=~/.local/share/demucs-venv/bin/python
T="$C/trabajo/heras"
mkdir -p "$C/material" "$C/ia" "$C/salida" "$C/trabajo/audio" "$T"/{crudo,palabras,salida,tmp,audio_lib/sfx} "$C/remotion/src" "$C/remotion/public"
# 1. material enlazado (no se copia)
lk() { [ -e "$C/material/$(basename "$1")" ] || ln -s "$(cd "$(dirname "$1")" && pwd)/$(basename "$1")" "$C/material/$(basename "$1")"; }
lk "$CH"; for f in "$@"; do lk "$f"; done
# 2. motor de Heras (--solo-audio): scripts, spec.py de ejemplo, efectos
for f in "$H"/scripts/*.py; do [ -e "$T/$(basename "$f")" ] || cp "$f" "$T/"; done
# spec.py = el de la v3 (crudo 1920x1080 sin giro, fluidez v4, uniones parejas, solo música) con BLOQUES vacío
[ -f "$T/spec.py" ] || python3 - "$SK/referencia/spec_v3.py" "$T/spec.py" <<'PYEOF'
import re, sys
s = open(sys.argv[1]).read()
s = re.sub(r'BLOQUES = \[.*?\n\]', 'BLOQUES = [\n    # {"id": "B01", "ini": 0.00, "fin": 0.00, "texto": "..."},   (segundos del crudo, en el orden del video)\n]', s, flags=re.S)
s = re.sub(r'# Manu Casaubon, clase.*?\n# Solo se usa.*?\n', '# Solo se usa para el corte y la voz (--solo-audio); la imagen la arma Remotion (edicion-manu-loidi).\n', s, flags=re.S)
open(sys.argv[2], 'w').write(s)
PYEOF
cp -n "$H"/sfx/*.mp3 "$T/audio_lib/sfx/" 2>/dev/null || true
# la música del spec (el motor la usa para saber dónde deja aire al cerrar una idea; la final la pone mezcla.py)
[ -e "$T/audio_lib/pixabay" ] || ln -s "$HOME/Downloads/Herasmedia - prueba/audio_lib/pixabay" "$T/audio_lib/pixabay"
# 3. Remotion de la skill (node_modules enlazado al de edicion-heras, 4.0.530)
for f in package.json tsconfig.json remotion.config.ts; do [ -e "$C/remotion/$f" ] || cp "$SK/remotion/$f" "$C/remotion/"; done
for f in "$SK"/remotion/src/*; do [ -e "$C/remotion/src/$(basename "$f")" ] || cp "$f" "$C/remotion/src/"; done
cp -n "$SK"/remotion/public/*.ttf "$C/remotion/public/" 2>/dev/null || true
[ -e "$C/remotion/node_modules" ] || ln -s "$H/remotion/node_modules" "$C/remotion/node_modules"
[ -f "$C/plan.py" ] || cp "$SK/scripts/plan_ejemplo.py" "$C/plan.py"
# 4. HDR: la charla y los clips tienen que ser SDR (si no, salen lavados)
for f in "$CH" "$@"; do
  tr=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$f")
  case "$tr" in arib-std-b67|smpte2084) echo "HDR ($tr): $f -> pasar a SDR con comun.py sdr y usar esa copia en CAMS";; esac
done
# 5. crudo = tramo de la charla (h264 12M + pcm 48k, como la v3) y su transcripción
if [ ! -f "$T/crudo/crudo.mov" ]; then
  ffmpeg -nostdin -v error -y -ss "$DESDE" -i "$CH" -t "$(python3 -c "print($HASTA-$DESDE)")" -c:v h264_videotoolbox -b:v 12M \
    -c:a pcm_s16le -ar 48000 "$T/crudo/crudo.mov"
fi
cd "$C"
# Groq; si llegó al tope de gasto, MOTOR=local (Whisper mlx, de a uno: el candado ya está en transcripcion_comun)
[ -f "$T/palabras/crudo.json" ] || "$PY" "$SK/scripts/transcribir.py" "$T/palabras" "$T/crudo/crudo.mov"
# 6. sincro de los celulares contra la charla (audio 8 kHz)
[ -f trabajo/audio/charla8k.wav ] || ffmpeg -nostdin -v error -y -i "$CH" -vn -ac 1 -ar 8000 trabajo/audio/charla8k.wav
NOMBRES=()
for f in "$@"; do
  n=$(basename "${f%.*}"); NOMBRES+=("$n")
  [ -f "trabajo/audio/$n.wav" ] || ffmpeg -nostdin -v error -y -i "$f" -vn -ac 1 -ar 8000 "trabajo/audio/$n.wav"
done
"$PY" "$SK/scripts/sincro.py" "$DESDE" "$HASTA" "${NOMBRES[@]}" | tee trabajo/sincro.txt
python3 -c "
import json; w = json.load(open('$T/palabras/crudo.json'))['words']
print(' '.join(f\"{x['word'].strip()}[{x['start']:.1f}]\" for x in w))" > trabajo/crudo_texto.txt
echo "listo: $C"
echo "  crudo: trabajo/heras/crudo/crudo.mov (charla $DESDE-$HASTA s); texto con tiempos: trabajo/crudo_texto.txt"
echo "  sincro: trabajo/sincro.txt (desfases para CAMS de plan.py)"
echo "  siguiente: BLOQUES en trabajo/heras/spec.py y correr motor.sh"
