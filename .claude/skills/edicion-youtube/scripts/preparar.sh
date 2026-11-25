#!/bin/bash
# Paso 1 de edicion-youtube: arma la carpeta de trabajo de un video nuevo. Nunca pisa lo que ya existe.
# uso: bash preparar.sh <T> [crudo] [estilo=pizarra]
#   <T>/crudo/crudo.<ext>   enlace al crudo (si se pasa)
#   <T>/palabras  tmp  salida
#   <T>/proyecto/           Remotion (src, fuentes, node_modules ENLAZADOS de edicion-heras)
#   <T>/proyecto/src/tema.json   copia de estilos/<estilo>/tema.json (colores, fuentes, textos de ESTE video)
#   <T>/plan.json           copia de estilos/<estilo>/plan_ejemplo.json (reescribirlo para este video)
set -e
T="$1"; CRUDO="$2"; ESTILO="${3:-pizarra}"
SK="$HOME/.claude/skills/edicion-youtube"; NM="$HOME/.claude/skills/edicion-heras/remotion/node_modules"
[ -n "$T" ] || { echo "uso: bash preparar.sh <T> [crudo] [estilo=pizarra]"; exit 1; }
[ -d "$SK/estilos/$ESTILO" ] || { echo "No existe el estilo $ESTILO (hay: $(ls "$SK/estilos" | tr '\n' ' '))"; exit 1; }
[ -d "$NM/remotion" ] || { echo "Faltan los node_modules de edicion-heras ($NM)"; exit 1; }
mkdir -p "$T/crudo" "$T/palabras" "$T/tmp" "$T/salida" "$T/proyecto/src" "$T/proyecto/public/media"
P="$T/proyecto"
for f in package.json remotion.config.ts tsconfig.json; do [ -e "$P/$f" ] || cp "$SK/remotion/$f" "$P/"; done
cp -Rn "$SK/remotion/src/" "$P/src/" 2>/dev/null || true          # -n: lo retocado para este video se conserva
[ -d "$P/public/fuentes" ] || cp -R "$SK/remotion/public/fuentes" "$P/public/"
[ -e "$P/node_modules" ] || ln -s "$NM" "$P/node_modules"
[ -e "$P/src/tema.json" ] || cp "$SK/estilos/$ESTILO/tema.json" "$P/src/tema.json"
# proyecto/public/media/cortado.mp4 lo enlaza cortar.py (un enlace roto rompe el bundle)
NOMBRE="crudo.mp4"
if [ -n "$CRUDO" ]; then
  [ -f "$CRUDO" ] || { echo "No encuentro el crudo: $CRUDO"; exit 1; }
  EXT="${CRUDO##*.}"; NOMBRE="crudo.$(echo "$EXT" | tr 'A-Z' 'a-z')"
  [ -e "$T/crudo/$NOMBRE" ] || ln -s "$(cd "$(dirname "$CRUDO")" && pwd)/$(basename "$CRUDO")" "$T/crudo/$NOMBRE"
fi
if [ ! -e "$T/plan.json" ]; then
  sed "s#\"crudo/crudo.mp4\"#\"crudo/$NOMBRE\"#" "$SK/estilos/$ESTILO/plan_ejemplo.json" > "$T/plan.json"
fi
echo "listo: $T (estilo $ESTILO). Siguiente: transcribir.py $T"
