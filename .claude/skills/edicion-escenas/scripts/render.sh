#!/bin/bash
# Paso final de edicion-escenas (base común): render + mezcla + entrega + tarjeta de control.
# uso: bash render.sh <T>/escenas "<nombre del video>" [--solo-mezcla]
#   --solo-mezcla: no vuelve a renderizar la imagen (cambió solo la música o los efectos).
# Deja salida/<nombre>.mp4 (bt709 rango tv, -14 LUFS, AAC 256k), la copia del celular, CONTROL.md y cortes/.
# Sale con error si algo de la tarjeta queda en rojo: no se muestra. Remotion con --concurrency 2 (CONC=4 si está sola la Mac).
set -e -o pipefail
C="$(cd "$1" && pwd)"; NOMBRE="${2:-video}"; SK="$HOME/.claude/skills/edicion-escenas/scripts"; PY=~/.local/share/demucs-venv/bin/python
REG="$HOME/Claude-bases/kit-cortes/regulador.py"
if [ "$3" != "--solo-mezcla" ] || [ ! -f "$C/video.mp4" ]; then
  # el render espera lugar en el turnero (analizar-edicion/kit/turno.sh); SIN_TURNO=1 lo saltea
  if [ -z "$SIN_TURNO" ] && { [ -z "$TURNO_LUGAR" ] || [ ! -d "$TURNO_LUGAR" ]; }; then
    exec zsh "$HOME/.claude/skills/analizar-edicion/kit/turno.sh" bash "$SK/render.sh" "$@"
  fi
  python3 "$REG" estado | grep -q apagado && python3 "$REG" arrancar
  python3 "$REG" esperar
  cd "$C/remotion"
  rm -rf "$C/bundle"
  # bundle una sola vez y borrarlo al terminar: cada bundle copia public/ a $TMPDIR (memoria remotion-llena-el-disco)
  trap 'rm -rf "$C/bundle"' EXIT
  npx remotion bundle src/index.ts --out-dir "$C/bundle" > "$C/bundle.log" 2>&1
  npx remotion render "$C/bundle" Estilo "$C/video.mp4" --codec=h264 --hardware-acceleration=if-possible \
    --video-bitrate=40M --color-space=bt709 --concurrency=${CONC:-2} --muted --log=error
fi
cd "$C"
"$PY" - "$C" "$NOMBRE" <<'PYEOF' | tee "$C/CONTROL.md"
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / ".claude/skills/analizar-edicion/base"))
import comun as B
C, nombre = Path(sys.argv[1]), sys.argv[2]
d = json.load(open(C / "remotion/src/datos.json"))
B.mezclar(C / "voz.wav", C / "mezcla.wav", C / "musica_bus.wav" if (C / "musica_bus.wav").exists() else None, d["efectos"])
sal = B.exportar(C / "video.mp4", C / "mezcla.wav", C / "salida" / f"{nombre}.mp4", ya_nivelado=True)
sys.exit(0 if B.controlar(sal, d["fps"], carpeta=C) else 1)
PYEOF
find "${TMPDIR:-/tmp}" -maxdepth 1 -name 'remotion-*' -mmin +60 -exec rm -rf {} + 2>/dev/null || true
echo "== listo: $C/salida/$NOMBRE.mp4"
echo "   celular: $C/salida/para ver en el celular/$NOMBRE (celular).mp4"
