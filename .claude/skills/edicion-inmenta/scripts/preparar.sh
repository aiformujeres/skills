#!/bin/bash
# Paso 2 de edicion-inmenta: arma <V>/inmenta/ (= T) sobre el corte de edicion-heras y deja T/config.sh.
# uso: bash preparar.sh <V>    (<V> = carpeta del video de edicion-heras, con salida/cortes.txt, tmp/voz.wav y crudo/crudo.mov)
# Nunca pisa lo que ya hay (plan, composición o máscaras retocadas para este video se conservan).
set -e
V="$(cd "$1" && pwd)"; SK="$HOME/.claude/skills/edicion-inmenta"; T="$V/inmenta"; PY=~/.local/share/demucs-venv/bin/python
[ -f "$V/salida/cortes.txt" ] || { echo "Falta $V/salida/cortes.txt: correr antes heras.py --solo-audio (edicion-heras)"; exit 1; }
mkdir -p "$T/ia" "$T/trabajo" "$T/control" "$T/remotion/src" "$T/remotion/public" "$T/salida/para ver en el celular"
for f in package.json remotion.config.ts tsconfig.json; do [ -e "$T/remotion/$f" ] || cp "$SK/remotion/$f" "$T/remotion/"; done
for f in "$SK/remotion/src/"*.ts*; do [ -e "$T/remotion/src/$(basename "$f")" ] || cp "$f" "$T/remotion/src/"; done
[ -d "$T/remotion/public/fuentes" ] || cp -R "$SK/remotion/public/fuentes" "$T/remotion/public/"
[ -e "$T/remotion/node_modules" ] || ln -s "$HOME/.claude/skills/edicion-heras/remotion/node_modules" "$T/remotion/node_modules"
[ -f "$T/plan.py" ] || cp "$SK/scripts/plan_ejemplo_06.py" "$T/plan.py"
cp "$V/tmp/voz.wav" "$T/trabajo/voz.wav"   # siempre: si el corte cambió, la voz también
[ -f "$V/tmp/musica_bus.wav" ] && cp "$V/tmp/musica_bus.wav" "$T/trabajo/musica_bus.wav"
$PY "$SK/scripts/mapa.py" "$V" "$T"
echo "listo: $T  (siguiente: source \"$T/config.sh\" y el paso 3 de la skill)"
