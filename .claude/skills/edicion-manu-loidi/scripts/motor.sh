#!/bin/bash
# Paso 2 de edicion-manu-loidi: corte y voz con el motor de Heras (--solo-audio) + controles + palabras al tiempo del
# video + voz suave de la v6b. uso: bash motor.sh <carpeta del video>   (BLOQUES ya escritos en trabajo/heras/spec.py)
# Sale 1 si cortes.py da algún ❌: ajustar ini/fin del bloque (envolvente.py crudo t1 t2... muestra el nivel) y repetir.
set -e -o pipefail
C="$(cd "$1" && pwd)"; SK="$HOME/.claude/skills/edicion-manu-loidi/scripts"; PY=~/.local/share/demucs-venv/bin/python
cd "$C/trabajo/heras"; rm -rf __pycache__
MUSICA=A "$PY" heras.py --solo-audio > tmp/heras_audio.log 2>&1 || { tail -20 tmp/heras_audio.log; exit 1; }
"$PY" tartamudeos.py "$PWD" > tmp/tart.log 2>&1 || true; grep -A8 "== heras" tmp/tart.log || tail -5 tmp/tart.log
"$PY" uniones.py "$PWD" > tmp/uni.log 2>&1 || true; grep -A8 "== heras" tmp/uni.log || tail -5 tmp/uni.log
set +e; "$PY" cortes.py > tmp/cortes.log 2>&1; R=$?; set -e
grep -E "Modo a|❌|🟡|cortes:" tmp/cortes.log | head -20
cd "$C"
"$PY" "$SK/linea.py" > trabajo/linea.txt          # trabajo/palabras_video.json (tiempos del video cortado)
"$PY" "$SK/limpiar_voz.py"                        # trabajo/voz_limpia.wav
echo "texto con tiempos del video: trabajo/linea.txt (para escribir TOMAS, TIPEO, GRANDE y ENF en plan.py)"
[ $R -eq 0 ] || { echo "cortes.py con ❌: arreglar antes de seguir (trabajo/heras/tmp/cortes.log)"; exit 1; }
