#!/bin/zsh
# Versión liviana del mp4 final para mandar por chat (la de ~16 Mbps se traba en el reproductor; medido en el de Manu):
# libx264 CRF 20, un cuadro clave por segundo (-g 30), tope 8 Mbps, audio copiado tal cual, +faststart.
# uso (desde trabajo/): zsh liviano.sh                 -> el comun.SALIDA de config.py -> "<nombre> liviano.mp4"
#                       zsh liviano.sh final.mp4 [salida.mp4]
[[ "$1" == "-h" || "$1" == "--help" ]] && { sed -n 2,5p "$0"; exit 0; }
if [[ -n "$1" ]]; then
  IN="${1:A}"
else
  IN=$(cd "${0:A:h}" && ~/.local/share/demucs-venv/bin/python -c 'import comun; print(comun.SALIDA)') || exit 1
fi
[[ -f "$IN" ]] || { echo "no está $IN"; exit 1; }
OUT=${2:-"${IN:r} liviano.mp4"}
ffmpeg -nostdin -v error -y -i "$IN" -c:v libx264 -crf 20 -preset medium -g 30 -maxrate 8M -bufsize 16M \
  -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart "$OUT" || exit 1
print "$OUT  $(du -h "$OUT" | cut -f1)"
