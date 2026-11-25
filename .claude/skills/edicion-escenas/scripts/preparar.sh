#!/bin/bash
# Paso 3 de edicion-escenas (base común): arma <T>/escenas/ y hace la cámara y las palabras.
# uso: bash preparar.sh <T>     (<T> = carpeta de trabajo de edicion-heras con heras.py --solo-audio ya corrido)
# Cámara: edicion-casaubon/scripts/base.py vía base_vision.py (cara con Vision: Haar frontal no ve a Manu de 3/4), encuadre de estilo.json.
# Nunca pisa lo que ya hay (si se retocó Estilo.tsx o plan.py para este video, se conserva).
set -e
T="$(cd "$1" && pwd)"; SK="$HOME/.claude/skills/edicion-escenas"; C="$T/escenas"; PY=~/.local/share/demucs-venv/bin/python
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
  CARPETA=escenas "$PY" "$HOME/.claude/skills/edicion-casaubon/scripts/base.py" "$T" --solo-audio
else
  # palabras con Whisper local (palabras_local.py): Groq al tope el 19/10/26; con --groq usa el base.py de siempre
  if [ "$2" = "--groq" ]; then
    CARA_ALTO=$CA CARA_Y=$CY CARPETA=escenas "$PY" "$SK/scripts/base_vision.py" "$T"
  else
    CARA_ALTO=$CA CARA_Y=$CY CARPETA=escenas "$PY" "$SK/scripts/base_vision.py" "$T" --sin-palabras
    "$PY" "$SK/scripts/palabras_local.py" "$T" escenas
  fi
fi
cd "$C" && { "$PY" plan.py || echo "(plan.py todavía es el de ejemplo o tiene errores: reescribirlo)"; }
echo "listo: $C (siguiente: escribir plan.py para este guion y render.sh)"
