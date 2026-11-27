#!/bin/bash
# Deja el kit donde las skills lo buscan (~/Claude-bases/kit-cortes)
# e instala Remotion en las skills que lo usan.
cd "$(dirname "$0")"
mkdir -p ~/Claude-bases
ln -sfn "$PWD/kit-cortes" ~/Claude-bases/kit-cortes
# Linux: ffmpeg que traduce las opciones de Mac (videotoolbox)
mkdir -p ~/.local/bin && ln -sfn "$PWD/linux/ffmpeg" ~/.local/bin/ffmpeg
# Los scripts buscan otras skills en ~/.claude/skills/<nombre>
mkdir -p ~/.claude/skills
for d in .claude/skills/*/; do ln -sfn "$PWD/$d" ~/.claude/skills/"$(basename "$d")"; done
# Linux: librerías que pide MediaPipe
[ "$(uname)" = "Linux" ] && ! ldconfig -p | grep -q libEGL.so.1 && (apt-get install -y -q libegl1 libgles2 >/dev/null 2>&1 || (apt-get update -q >/dev/null && apt-get install -y -q libegl1 libgles2 >/dev/null))
# Python que esperan las skills (en Mac era demucs-venv)
V=~/.local/share/demucs-venv
[ -x $V/bin/python ] || { python3 -m venv $V && $V/bin/pip install -q pillow opencv-python-headless fonttools matplotlib mediapipe numpy scipy soundfile shazamio groq faster-whisper; }
if [ "$1" = "--npm" ]; then
  for p in $(find .claude/skills -name package.json -not -path "*/node_modules/*" -exec dirname {} \;); do
    (cd "$p" && npm install --silent) || echo "fallo npm en $p"
  done
fi
