#!/bin/bash
# Paso 1 de edicion-estudiar-con-manu (base común 16:9): arma la carpeta de trabajo <T> con la forma de edicion-youtube, así sus
# scripts (transcribir, cortar, control_cortes, clics, caras, bundle) andan sin copiarlos.
# uso: bash preparar.sh <T> <crudo>
#   <T>/crudo/        el crudo enlazado, o crudo_sdr.mov si vino en HDR (comun.py sdr, VideoToolbox)
#   <T>/plan.json     plan de cortes (cortar.py)             <T>/plan.py   recursos, zoom, efectos, música
#   <T>/proyecto/     Remotion 1920x1080 (node_modules enlazados de edicion-heras)
#   <T>/palabras  tmp  salida
# Nunca pisa lo que ya hay (si se retocó plan.json, plan.py o algo de proyecto/src para este video, se conserva).
set -e
[ -n "$2" ] || { echo "uso: bash preparar.sh <T> <crudo>"; exit 1; }
mkdir -p "$1"; T="$(cd "$1" && pwd)"; CRUDO="$2"
SK="$HOME/.claude/skills/edicion-estudiar-con-manu"; B="$HOME/.claude/skills/analizar-edicion/base/comun.py"
NM="$HOME/.claude/skills/edicion-heras/remotion/node_modules"; P="$T/proyecto"
[ -f "$CRUDO" ] || { echo "No encuentro el crudo: $CRUDO"; exit 1; }
[ -d "$NM/remotion" ] || { echo "Faltan los node_modules de edicion-heras ($NM)"; exit 1; }
mkdir -p "$T/crudo" "$T/palabras" "$T/tmp" "$T/salida/para ver en el celular" "$P/src" "$P/public/media"
for f in "$SK/remotion/"*.json "$SK/remotion/remotion.config.ts"; do [ -e "$P/$(basename "$f")" ] || cp "$f" "$P/"; done
for f in "$SK/remotion/src/"*.ts*; do [ -e "$P/src/$(basename "$f")" ] || cp "$f" "$P/src/"; done
[ -d "$P/public/fuentes" ] || cp -R "$SK/remotion/public/fuentes" "$P/public/"
[ -e "$P/public/sfx" ] || ln -s "$HOME/.claude/skills/edicion-tiago/remotion/public/sfx" "$P/public/sfx"
[ -e "$P/node_modules" ] || ln -s "$NM" "$P/node_modules"
[ -f "$T/plan.py" ] || cp "$SK/scripts/plan_ejemplo.py" "$T/plan.py"

# ¿el crudo es HDR? (17/10/26) Si sí, a SDR bt709 antes de cortar: sin convertir sale lavado y con la piel pálida
ABS="$(cd "$(dirname "$CRUDO")" && pwd)/$(basename "$CRUDO")"
python3 "$B" info "$ABS" > "$T/crudo/info.json"
if grep -q '"hdr": true' "$T/crudo/info.json"; then
  echo "AVISO: el crudo vino en HDR ($(grep color_transfer "$T/crudo/info.json" | tr -d ' ",')): avisarle a Leandro."
  NOMBRE="crudo_sdr.mov"; python3 "$B" sdr "$ABS" "$T/crudo/$NOMBRE"
else
  EXT="${ABS##*.}"; NOMBRE="crudo.$(echo "$EXT" | tr 'A-Z' 'a-z')"
  [ -e "$T/crudo/$NOMBRE" ] || ln -s "$ABS" "$T/crudo/$NOMBRE"
fi
grep -q '"width": "1920"' "$T/crudo/info.json" && grep -q '"height": "1080"' "$T/crudo/info.json" \
  || echo "AVISO: el crudo no es 1920x1080 ($(grep -E '"(width|height)"' "$T/crudo/info.json" | tr -d ' ",\n')): la cámara lo escala a cubrir 16:9; si no es 16:9 se recorta."
[ -e "$T/plan.json" ] || sed "s#\"crudo/crudo.mp4\"#\"crudo/$NOMBRE\"#" "$SK/scripts/plan_cortes_ejemplo.json" > "$T/plan.json"
echo "listo: $T (crudo/$NOMBRE). Siguiente: transcribir.py (Groq) y el plan de cortes (plan.json)."
