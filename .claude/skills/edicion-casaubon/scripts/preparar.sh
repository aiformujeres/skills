#!/bin/bash
# Paso 3 de edicion-casaubon: arma <T>/casaubon/ (proyecto de Remotion, carpeta de media, plan de ejemplo).
# uso: bash preparar.sh <T>        (<T> = carpeta de trabajo de edicion-heras con el corte ya hecho)
set -e
T="$1"; SK="$HOME/.claude/skills/edicion-casaubon"; C="$T/casaubon"
[ -f "$T/salida/cortes.txt" ] || { echo "Falta $T/salida/cortes.txt: correr antes heras.py --solo-audio (edicion-heras)"; exit 1; }
mkdir -p "$C/remotion/src" "$C/remotion/public/media/prueba" "$C/salida/para ver en el celular" "$C/pares"
# nunca pisar lo del video (si se retocó Casaubon.tsx para este video, se conserva)
for f in "$SK/remotion/package.json" "$SK/remotion/remotion.config.ts" "$SK/remotion/tsconfig.json"; do
  [ -e "$C/remotion/$(basename "$f")" ] || cp "$f" "$C/remotion/"
done
for f in "$SK/remotion/src/"*.ts*; do [ -e "$C/remotion/src/$(basename "$f")" ] || cp "$f" "$C/remotion/src/"; done
[ -d "$C/remotion/public/fuentes" ] || cp -R "$SK/remotion/public/fuentes" "$C/remotion/public/"
[ -e "$C/remotion/node_modules" ] || ln -s "$HOME/.claude/skills/edicion-heras/remotion/node_modules" "$C/remotion/node_modules"
[ -f "$C/plan.py" ] || cp "$SK/scripts/plan_ejemplo_06.py" "$C/plan.py"
echo "listo: $C (siguiente: base.py)"
