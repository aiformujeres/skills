#!/bin/bash
# Paso 3 de edicion-charla-infografias (base común): arma <T>/charla-infografias/ y hace la cámara y las palabras.
# uso: bash preparar.sh <T>     (<T> = carpeta de trabajo de edicion-heras con heras.py --solo-audio ya corrido)
# Cámara: scripts/camara.py (plano general x1,78 y cerrado x2,7 que siguen al orador; crudo HDR: antes comun.py sdr).
# Nunca pisa lo que ya hay (si se retocó Estilo.tsx o plan.py para este video, se conserva).
set -e
T="$(cd "$1" && pwd)"; SK="$HOME/.claude/skills/edicion-charla-infografias"; C="$T/charla-infografias"; PY=~/.local/share/demucs-venv/bin/python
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
# cámara: camara.py (dos planos que siguen al orador; base.py de Casaubon no sirve: encuadre fijo, 19/10/26)
if [ "$2" = "--solo-audio" ]; then
  cp "$T/tmp/voz.wav" "$C/voz.wav"; [ -f "$T/tmp/musica_bus.wav" ] && cp "$T/tmp/musica_bus.wav" "$C/musica_bus.wav"
else
  python3 "$HOME/Claude-bases/kit-cortes/regulador.py" esperar >/dev/null
  CARPETA=charla-infografias "$PY" "$SK/scripts/camara.py" "$T"
fi
cd "$C" && "$PY" plan.py
echo "listo: $C (siguiente: escribir plan.py para este guion y render.sh)"
