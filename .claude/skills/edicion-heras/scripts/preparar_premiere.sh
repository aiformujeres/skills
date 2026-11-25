#!/bin/bash
# Fabrica todo lo que premiere_lote.py coloca, para un video con su spec.py aprobado (tanda de 10 videos, 29/09/26).
# uso: bash preparar_premiere.sh <carpeta_trabajo> "<prefijo>" "<secuencia>"
#   prefijo: "V03 " (con espacio) -> nombres de PNG, efectos y bins unicos dentro del proyecto de Premiere
# Deja premiere/ (XML con V1 hablante + los .mov que siguen siendo video) y premiere_editable/ (stems, piezas,
# subtitulos, efectos y las tandas .jsx). Pasos que ya estan hechos se saltean (borrar premiere/ y premiere_editable/ si cambio el spec).
set -euo pipefail
T="$1"; P="$2"; SEC="$3"
# VERSION=_v3 escribe en premiere_v3/ y premiere_editable_v3/: nunca reusar rutas que Premiere ya leyo (29/09/26)
V="${VERSION:-}"; PR="premiere$V"; PE="premiere_editable$V"
PY=~/.local/share/demucs-venv/bin/python
cd "$T"
mkdir -p "$PR" "$PE"
# la voz depende de los cortes del spec: se rehace siempre (unos segundos) para no usar una de un spec viejo
MUSICA=A $PY heras.py --solo-audio
[ -f "$PR/capas.json" ] || EDITABLE=1 SECUENCIA="$SEC" MUSICA=A $PY capas_premiere.py "$T/$PR"
BASE=$((1 + $($PY -c "import json;print(json.load(open('$PR/capas.json'))['pistas_mov'])")))
[ -f "$PE/pista_voz.wav" ] || $PY stems_premiere.py "$T/$PE"
FOTO=$($PY -c "import json;v=json.load(open('$PR/capas.json')).get('pista_fotos');print(-1 if v is None else v)")
[ -f "$PE/plan.json" ] || PREFIJO="$P" BASE_PISTA=$BASE FOTO_PISTA=$FOTO $PY editable_premiere.py "$T/$PE"
[ -f "$PE/efectos.json" ] || PREFIJO="$P" $PY efectos_premiere.py "$T/$PE"
rm -rf "$PE/tandas"
PREFIJO="$P" $PY tandas_jsx.py "$T/$PE" "$SEC" "$T/$PE/tandas" | tr '\n' ' '
echo; echo "listo $SEC (piezas desde V$((BASE + 1)))"
