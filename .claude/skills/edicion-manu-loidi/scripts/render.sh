#!/bin/bash
# Paso final de edicion-manu-loidi: caras + base multicámara (si cambió el plan) + datos + chequeo en seco + render
# Remotion "Loidi" + mezcla + copia liviana + cortes.py sobre la salida.
# uso: bash render.sh <carpeta del video> "<nombre del video>" [--solo-mezcla]
#   --solo-mezcla: no vuelve a renderizar la imagen (cambió solo la música o los efectos).
# Deja salida/<nombre>.mp4 (-14 LUFS, AAC 256k) y salida/<nombre> (liviano).mp4. No se lo manda a nadie.
set -e -o pipefail
C="$(cd "$1" && pwd)"; NOMBRE="${2:-video}"; SK="$HOME/.claude/skills/edicion-manu-loidi/scripts"; PY=~/.local/share/demucs-venv/bin/python
REG="$HOME/Claude-bases/kit-cortes/regulador.py"; MUDO="$C/trabajo/mudo.mp4"; SAL="$C/salida/$NOMBRE.mp4"
cd "$C"
python3 "$REG" estado | grep -q apagado && python3 "$REG" arrancar
"$PY" "$SK/datos.py" > trabajo/datos.log; head -1 trabajo/datos.log
for f in ia/*.png; do [ -e "$f" ] && { [ -e "remotion/public/$(basename "$f")" ] || cp "$f" remotion/public/; }; done
"$PY" "$SK/revisar.py"                                # sale 1 con algún ❌: no se renderiza
if [ "$3" != "--solo-mezcla" ] || [ ! -f "$MUDO" ]; then
  # el render espera lugar en el turnero (analizar-edicion/kit/turno.sh); SIN_TURNO=1 lo saltea
  if [ -z "$SIN_TURNO" ] && { [ -z "$TURNO_LUGAR" ] || [ ! -d "$TURNO_LUGAR" ]; }; then
    exec zsh "$HOME/.claude/skills/analizar-edicion/kit/turno.sh" bash "$SK/render.sh" "$@"
  fi
  python3 "$REG" esperar
  # caras y base: solo si cambió el plan o el corte (base.py lee los celulares cuadro a cuadro: ~2-4 min)
  if [ ! -f trabajo/base/base.mp4 ] || [ plan.py -nt trabajo/base/base.mp4 ] || [ trabajo/heras/tmp/piezas.json -nt trabajo/base/base.mp4 ]; then
    "$PY" "$SK/caras.py"
    "$PY" "$SK/base.py" > trabajo/base.log; tail -1 trabajo/base.log; grep AVISO trabajo/base.log || true
  fi
  cd remotion
  npx remotion render src/index.ts Loidi "$MUDO" --concurrency=2 --log=error > ../trabajo/render.log 2>&1 || { tail -20 ../trabajo/render.log; exit 1; }
  cd "$C"
fi
"$PY" "$SK/mezcla.py" "$C" "$MUDO" "$SAL" | tail -1
python3 "$REG" esperar > /dev/null
ffmpeg -nostdin -v error -y -i "$SAL" -vf scale=720:-2 -c:v libx264 -crf 27 -preset medium -c:a aac -b:a 128k \
  -movflags +faststart "$C/salida/$NOMBRE (liviano).mp4"
set +e; "$PY" "$HOME/.claude/skills/edicion-heras/scripts/cortes.py" "$SAL" --motor trabajo/heras > trabajo/cortes.log 2>&1; R=$?; set -e
grep "cortes:" trabajo/cortes.log || tail -3 trabajo/cortes.log
find "${TMPDIR:-/tmp}" -maxdepth 1 -name 'remotion-*' -mmin +60 -exec rm -rf {} + 2>/dev/null || true
echo "== listo: $SAL"
echo "   liviano: $C/salida/$NOMBRE (liviano).mp4"
echo "   siguiente: tarjeta de control (medir_todo.sh + numeros.py --comparar) y juez (hojas_juez.py + juez.md)"
[ $R -eq 0 ] || { echo "cortes.py con ❌ (trabajo/cortes.log): no mostrar"; exit 1; }
