#!/bin/zsh
# Bundle de Remotion en <T>/tmp/bundle. Cada enlace de proyecto/public/media se reemplaza en el bundle por una copia
# real (clon APFS, no ocupa disco): el bundle copia el enlace y no lo sirve.
# uso: zsh bundle.sh <T>
T="${1:A}"
[ -d "$T/proyecto" ] || { echo "uso: zsh bundle.sh <T>"; exit 1; }
for f in "$T/proyecto/public/media/"*(N@); do
  [ -e "$f" ] || { echo "ERROR: ${f:t} apunta a algo que no existe (correr cortar.py o borrar el enlace)"; exit 1; }
done
cd "$T/proyecto" && rm -rf "$T/tmp/bundle" && npx remotion bundle src/index.ts --out-dir "$T/tmp/bundle" > "$T/tmp/bundle.log" 2>&1 || { tail -20 "$T/tmp/bundle.log"; exit 1; }
for f in "$T/proyecto/public/media/"*(N@); do
  n="$T/tmp/bundle/public/media/${f:t}"
  rm -f "$n" && cp -c "${f:A}" "$n"
done
echo "bundle ok"
