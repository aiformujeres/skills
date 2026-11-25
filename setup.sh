#!/bin/bash
# Deja el kit donde las skills lo buscan (~/Claude-bases/kit-cortes)
# e instala Remotion en las skills que lo usan.
cd "$(dirname "$0")"
mkdir -p ~/Claude-bases
ln -sfn "$PWD/kit-cortes" ~/Claude-bases/kit-cortes
if [ "$1" = "--npm" ]; then
  for p in $(find .claude/skills -name package.json -not -path "*/node_modules/*" -exec dirname {} \;); do
    (cd "$p" && npm install --silent) || echo "fallo npm en $p"
  done
fi
