#!/bin/bash
# Paso 3 de edicion-llamada: arma <T>/llamada/ (Remotion con node_modules de edicion-heras) y las dos ventanas.
# uso: bash preparar.sh <T>     (<T> = carpeta de trabajo con heras.py --solo-audio ya corrido y VENTANAS en spec.py)
# Ventanas: scripts/ventanas.py (no base.py de Casaubon: acá no hay una cámara a pantalla completa sino dos recortes fijos
# de la fuente; ver `ventanas.py <T> medir` para sacar los recortes).
# Nunca pisa lo que ya hay (si se retocó Estilo.tsx o plan.py para este video, se conserva).
set -e
T="$(cd "$1" && pwd)"; SK="$HOME/.claude/skills/edicion-llamada"; C="$T/llamada"; PY=~/.local/share/demucs-venv/bin/python
[ -f "$T/salida/cortes.txt" ] || { echo "Falta $T/salida/cortes.txt: correr antes heras.py --solo-audio (paso 2)"; exit 1; }
grep -q '^VENTANAS' "$T/spec.py" || { echo "Falta VENTANAS en spec.py: correr $SK/scripts/ventanas.py \"$T\" medir"; exit 1; }
mkdir -p "$C/remotion/src" "$C/remotion/public/media" "$C/salida/para ver en el celular"
for f in "$SK/remotion/"*.json "$SK/remotion/remotion.config.ts"; do
  [ -e "$C/remotion/$(basename "$f")" ] || cp "$f" "$C/remotion/"
done
for f in "$SK/remotion/src/"*.ts*; do [ -e "$C/remotion/src/$(basename "$f")" ] || cp "$f" "$C/remotion/src/"; done
[ -d "$C/remotion/public/fuentes" ] || cp -R "$SK/remotion/public/fuentes" "$C/remotion/public/"
[ -e "$C/remotion/node_modules" ] || ln -s "$HOME/.claude/skills/edicion-heras/remotion/node_modules" "$C/remotion/node_modules"
[ -f "$C/plan.py" ] || cp "$SK/scripts/plan_ejemplo.py" "$C/plan.py"
python3 "$HOME/Claude-bases/kit-cortes/regulador.py" esperar >/dev/null 2>&1 || true
"$PY" "$SK/scripts/ventanas.py" "$T"
echo "listo: $C (siguiente: reescribir plan.py para este guion, bajar musica_bus.wav a 15,5 LU si hace falta, render.sh)"
