#!/bin/bash
# Paso 7 de edicion-casaubon: render del video entero + mezcla + entrega + tarjeta de control.
# uso: bash render.sh <T>/casaubon "<nombre del video>" [--solo-mezcla]
#   --solo-mezcla: no vuelve a renderizar la imagen (cambió solo la música o los efectos): mezcla, entrega y control.
# Deja salida/<nombre>.mp4 (1080x1920, -14 LUFS), salida/para ver en el celular/<nombre> (celular).mp4, CONTROL.md y
# cortes/ (control de cortes de kit-cortes: frena con ❌).
set -e
C="$(cd "$1" && pwd)"; NOMBRE="${2:-video}"; SK="$HOME/.claude/skills/edicion-casaubon/scripts"; PY=~/.local/share/demucs-venv/bin/python
if [ "$3" != "--solo-mezcla" ] || [ ! -f "$C/video.mp4" ]; then
  # el render espera lugar en el turnero (analizar-edicion/kit/turno.sh, 10/10/26); SIN_TURNO=1 lo saltea
  if [ -z "$SIN_TURNO" ] && { [ -z "$TURNO_LUGAR" ] || [ ! -d "$TURNO_LUGAR" ]; }; then
    exec zsh "$HOME/.claude/skills/analizar-edicion/kit/turno.sh" bash "$SK/render.sh" "$@"
  fi
  cd "$C/remotion"
  rm -rf "$C/bundle"
  # bundle una sola vez y borrarlo al terminar: cada bundle copia public/ a $TMPDIR (memoria remotion-llena-el-disco)
  trap 'rm -rf "$C/bundle"' EXIT
  npx remotion bundle src/index.ts --out-dir "$C/bundle" > "$C/bundle.log" 2>&1
  # chip de video a 40M (10/10/26): VMAF 98,38 contra 98,32 de --crf=16, con 2,4x menos CPU (cambios-renders.md)
  npx remotion render "$C/bundle" Casaubon "$C/video.mp4" --codec=h264 --hardware-acceleration=if-possible --video-bitrate=40M --muted --log=error
fi
cd "$C"
$PY "$SK/mezcla.py" "$C"
ffmpeg -nostdin -v error -y -i video.mp4 -i mezcla.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest \
  -movflags +faststart "salida/$NOMBRE.mp4"
mkdir -p "salida/para ver en el celular"
# copia liviana: bitrate según la duración para quedar en ~28 MB (SendUserFile corta en 30), tope 2 Mbps
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "salida/$NOMBRE.mp4" | cut -d. -f1)
VB=$(( 220000 / (DUR > 0 ? DUR : 1) - 128 )); [ $VB -gt 2000 ] && VB=2000
ffmpeg -nostdin -v error -y -i "salida/$NOMBRE.mp4" -vf scale=720:1280 -c:v libx264 -b:v ${VB}k -c:a aac -b:a 128k \
  "salida/para ver en el celular/$NOMBRE (celular).mp4"
FALLA=0; $PY "$SK/control.py" "$C" "salida/$NOMBRE.mp4" || FALLA=$?
find "$TMPDIR" -maxdepth 1 -name 'remotion-*' -mmin +60 -exec rm -rf {} + 2>/dev/null || true
# música (08/10/26): si el control la dio bien, el tema queda registrado para que ningún otro video lo repita
MU="$HOME/Claude-bases/musica-sin-copyright/musica.py"
if [ "$FALLA" = 0 ]; then
  $PY "$MU" registrar --spec "$(dirname "$C")/spec.py" --video "$NOMBRE" --skill edicion-casaubon --ruta "$(dirname "$C")"
else
  # control.py: 2 = música fuera de regla, 4 = algún corte ❌ o el control de cortes no corrió (bits: 6 = los dos)
  [ $((FALLA & 2)) != 0 ] && echo "MÚSICA FUERA DE REGLA (tema repetido, sin licencia libre o nivel fuera de 14-18 LU): ver CONTROL.md."
  [ $((FALLA & 4)) != 0 ] && echo "CORTES CON ❌: NO ENTREGAR. Ver casaubon/cortes/informe.md: mover el borde al silencio real, usar otra toma o sacar esa parte (SKILL.md, \"Cortes\")."
  echo "No se registró el tema de música (se registra cuando el control pasa entero)."
  exit $FALLA
fi
