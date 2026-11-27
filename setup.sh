#!/bin/bash
# Deja el kit donde las skills lo buscan (~/Claude-bases/kit-cortes)
# e instala Remotion en las skills que lo usan.
cd "$(dirname "$0")"
mkdir -p ~/Claude-bases
ln -sfn "$PWD/kit-cortes" ~/Claude-bases/kit-cortes
# Los scripts buscan otras skills en ~/.claude/skills/<nombre>
mkdir -p ~/.claude/skills
for d in .claude/skills/*/; do ln -sfn "$PWD/$d" ~/.claude/skills/"$(basename "$d")"; done
# Python que esperan las skills (en Mac era demucs-venv)
V=~/.local/share/demucs-venv
[ -x $V/bin/python ] || { python3 -m venv $V && $V/bin/pip install -q pillow opencv-python-headless fonttools matplotlib mediapipe numpy scipy soundfile shazamio groq faster-whisper; }
if [ "$1" = "--npm" ]; then
  for p in $(find .claude/skills -name package.json -not -path "*/node_modules/*" -exec dirname {} \;); do
    (cd "$p" && npm install --silent) || echo "fallo npm en $p"
  done
fi
