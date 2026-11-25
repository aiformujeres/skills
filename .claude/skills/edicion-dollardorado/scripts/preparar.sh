#!/bin/bash
# Paso 3 de edicion-dollardorado (base común): arma <T>/dollardorado/ y hace la cámara y las palabras.
# uso: bash preparar.sh <T>     (<T> = carpeta de trabajo de edicion-heras con heras.py --solo-audio ya corrido)
# Cámara: edicion-casaubon/scripts/base.py con el encuadre de estilo.json (HDR a SDR, boca y voz del mismo mapa).
# Nunca pisa lo que ya hay (si se retocó Estilo.tsx o plan.py para este video, se conserva).
set -e
T="$(cd "$1" && pwd)"; SK="$HOME/.claude/skills/edicion-dollardorado"; C="$T/dollardorado"; PY=~/.local/share/demucs-venv/bin/python
[ -f "$T/salida/cortes.txt" ] || { echo "Falta $T/salida/cortes.txt: correr antes heras.py --solo-audio (paso 2)"; exit 1; }
mkdir -p "$C/remotion/src" "$C/remotion/public/media" "$C/salida/para ver en el celular"
for f in "$SK/remotion/"*.json "$SK/remotion/remotion.config.ts"; do
  [ -e "$C/remotion/$(basename "$f")" ] || cp "$f" "$C/remotion/"
done
for f in "$SK/remotion/src/"*.ts*; do [ -e "$C/remotion/src/$(basename "$f")" ] || cp "$f" "$C/remotion/src/"; done
[ -d "$C/remotion/public/fuentes" ] || cp -R "$SK/remotion/public/fuentes" "$C/remotion/public/"
[ -d "$C/remotion/public/sfx" ] || ln -s "$HOME/.claude/skills/edicion-tiago/remotion/public/sfx" "$C/remotion/public/sfx"
[ -e "$C/remotion/node_modules" ] || ln -s "$HOME/.claude/skills/edicion-heras/remotion/node_modules" "$C/remotion/node_modules"
[ -f "$C/plan.py" ] || cp "$SK/scripts/plan_ejemplo.py" "$C/plan.py"
# encuadre del creador (estilo.json); sin valores, el de Casaubon (cara 0,25 del alto, centro en y 0,30)
read CA CY < <("$PY" -c 'import json,sys; e=json.load(open(sys.argv[1]))["encuadre"]; print(e["cara_alto"], e["cara_y"])' "$SK/estilo.json")
if [ "$2" = "--solo-audio" ]; then
  CARPETA=dollardorado "$PY" "$HOME/.claude/skills/edicion-casaubon/scripts/base.py" "$T" --solo-audio
else
  CARA_ALTO=$CA CARA_Y=$CY CARPETA=dollardorado "$PY" "$HOME/.claude/skills/edicion-casaubon/scripts/base.py" "$T"
fi
# fondo desenfocado del propio crudo para la franja (Dollar Dorado: no queda negro alrededor de la cara)
M="$C/remotion/public/media"
if [ -f "$M/camara.mp4" ] && [ ! -f "$M/fondo.mp4" ]; then
  ffmpeg -nostdin -v error -y -i "$M/camara.mp4" -vf "crop=1080:790:0:383,gblur=sigma=28,eq=brightness=-0.12:saturation=0.85,format=yuv420p" \
    -c:v h264_videotoolbox -b:v 6M -r 30 -an "$M/fondo.mp4"
fi
cd "$C" && "$PY" plan.py
echo "listo: $C (siguiente: escribir plan.py para este guion y render.sh)"
