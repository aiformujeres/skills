#!/bin/bash
# Paso 3 de edicion-podcast-multicam (base común): arma <T>/podcast-multicam/ y hace la cámara y las palabras.
# uso: bash preparar.sh <T>     (<T> con `multicam.py cortar` ya corrido; o carpeta de edicion-heras con heras.py --solo-audio)
# Si encuadre.json viene de multicam.py cortar (tiene "tramos"): solo arma Remotion; la cámara la hace multicam.py camara
# después de plan.py (no se corre base.py: sigue a una persona y decodifica el 4K desde el cuadro 0).
# Cámara: edicion-casaubon/scripts/base.py con el encuadre de estilo.json (HDR a SDR, boca y voz del mismo mapa).
# Nunca pisa lo que ya hay (si se retocó Estilo.tsx o plan.py para este video, se conserva).
set -e
T="$(cd "$1" && pwd)"; SK="$HOME/.claude/skills/edicion-podcast-multicam"; C="$T/podcast-multicam"; PY=~/.local/share/demucs-venv/bin/python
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
read CA CY < <("$PY" -c 'import json,sys; e=json.load(open(sys.argv[1]))["encuadre"]; print(e.get("cara_alto", 0.25), e.get("cara_y", 0.30))' "$SK/estilo.json")
if grep -q '"tramos"' "$C/encuadre.json" 2>/dev/null; then
  echo "multicam: Remotion armado. Siguiente: plan.py --hoja, plan.py, multicam.py camara, render.sh (SKILL.md paso a paso)"; exit 0
elif [ "$2" = "--solo-audio" ]; then
  CARPETA=podcast-multicam "$PY" "$HOME/.claude/skills/edicion-casaubon/scripts/base.py" "$T" --solo-audio
else
  CARA_ALTO=$CA CARA_Y=$CY CARPETA=podcast-multicam "$PY" "$HOME/.claude/skills/edicion-casaubon/scripts/base.py" "$T"
fi
cd "$C" && "$PY" plan.py
echo "listo: $C (siguiente: escribir plan.py para este guion y render.sh)"
