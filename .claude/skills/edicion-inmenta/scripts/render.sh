#!/bin/bash
# Paso 10 de edicion-inmenta: render + mezcla + copia para el celular.
# uso: bash render.sh <T> "<nombre del video>" [--solo-mezcla]
#   --solo-mezcla: no vuelve a renderizar la imagen (cambiaron solo los efectos o la música).
#   MUESTRA=<seg> adelante: solo los primeros <seg> segundos, con voz, música y efectos, en "salida/<nombre> - muestra.mp4"
#   (03/10/26). No toca trabajo/video.mp4 ni el video entero.
# Al final del entero corre el control de cortes (edicion-heras/scripts/cortes.py) -> control/cortes/.
# Deja trabajo/video.mp4 (imagen), salida/<nombre>.mp4 (1080x1920, -14 LUFS) y salida/para ver en el celular/<nombre>.mp4.
set -e
T="$(cd "$1" && pwd)"; NOMBRE="${2:-video}"; SK="$HOME/.claude/skills/edicion-inmenta/scripts"; PY=~/.local/share/demucs-venv/bin/python
source "$T/config.sh"
VIDEO="$T/trabajo/video.mp4"; FRAMES=()
if [ -n "$MUESTRA" ]; then VIDEO="$T/trabajo/muestra.mp4"; FRAMES=(--frames=0-$(( ${MUESTRA%.*} * 30 - 1 ))); NOMBRE="$NOMBRE - muestra"; fi
if [ -n "$MUESTRA" ] || [ "$3" != "--solo-mezcla" ] || [ ! -f "$T/trabajo/video.mp4" ]; then
  # el render espera lugar en el turnero (analizar-edicion/kit/turno.sh, 10/10/26); SIN_TURNO=1 lo saltea
  if [ -z "$SIN_TURNO" ] && { [ -z "$TURNO_LUGAR" ] || [ ! -d "$TURNO_LUGAR" ]; }; then
    exec zsh "$HOME/.claude/skills/analizar-edicion/kit/turno.sh" bash "$SK/render.sh" "$@"
  fi
  cd "$T/remotion"
  rm -rf "$T/trabajo/bundle"
  # bundle una sola vez y borrarlo al terminar: cada bundle copia public/ a $TMPDIR (memoria remotion-llena-el-disco)
  trap 'rm -rf "$T/trabajo/bundle"' EXIT
  npx remotion bundle src/index.ts --out-dir "$T/trabajo/bundle" > "$T/trabajo/bundle.log" 2>&1
  # chip de video a 40M (10/10/26): VMAF 98,38 contra 98,32 de --crf=16, con 2,4x menos CPU (cambios-renders.md)
  npx remotion render "$T/trabajo/bundle" Inmenta "$VIDEO" "${FRAMES[@]}" --codec=h264 --hardware-acceleration=if-possible --video-bitrate=40M --muted --concurrency=4 --log=error
fi
$PY "$SK/mezcla.py" "$NOMBRE"
# copia liviana: bitrate según la duración para quedar en ~28 MB (SendUserFile corta en 30), tope 2 Mbps
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$T/salida/$NOMBRE.mp4" | cut -d. -f1)
VB=$(( 220000 / (D > 0 ? D : 1) - 128 )); [ $VB -gt 2000 ] && VB=2000
mkdir -p "$T/salida/para ver en el celular"
ffmpeg -nostdin -v error -y -i "$T/salida/$NOMBRE.mp4" -vf scale=720:1280 -c:v libx264 -b:v ${VB}k -c:a aac -b:a 128k \
  -movflags +faststart "$T/salida/para ver en el celular/$NOMBRE.mp4"
find "$TMPDIR" -maxdepth 1 -name 'remotion-*' -mmin +60 -exec rm -rf {} + 2>/dev/null || true
echo "listo: $T/salida/$NOMBRE.mp4"
# control de cortes obligatorio (08/10/26): solo en el entero; con algún ❌ sale con código 1 (no se entrega)
if [ -z "$MUESTRA" ]; then
  if ! $PY "$HOME/.claude/skills/edicion-heras/scripts/cortes.py" "$T/salida/$NOMBRE.mp4" --motor "$(dirname "$T")" \
       --salida "$T/control/cortes" > "$T/control/cortes.log" 2>&1; then
    echo "CORTES: hay ❌ en $T/control/cortes/informe.md -> NO se entrega (sección Cortes de la skill)"; exit 1
  fi
  echo "cortes: 0 ❌ ($T/control/cortes/informe.md; mirar 🟡 y hojas de pares)"
fi
