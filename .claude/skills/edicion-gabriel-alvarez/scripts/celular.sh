#!/bin/zsh
# Copia para mandar al celular (< 30 MB): 720x1280, libx264 CRF 23, un cuadro clave por segundo, tope 3,5 Mbps, AAC 160k.
# uso (desde trabajo/): zsh celular.sh                -> el comun.SALIDA de config.py -> "<nombre> celular.mp4"
#                       zsh celular.sh final.mp4 [salida.mp4]
[[ "$1" == "-h" || "$1" == "--help" ]] && { sed -n 2,4p "$0"; exit 0; }
if [[ -n "$1" ]]; then
  IN="${1:A}"
else
  IN=$(cd "${0:A:h}" && python3 -c 'import comun; print(comun.SALIDA)') || exit 1
fi
[[ -f "$IN" ]] || { echo "no está $IN"; exit 1; }
OUT=${2:-"${IN:r} celular.mp4"}
ffmpeg -nostdin -v error -y -i "$IN" -vf "scale=720:1280:flags=lanczos" -c:v libx264 -crf 23 -preset medium -g 30 \
  -maxrate 3500k -bufsize 7000k -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 160k -movflags +faststart "$OUT" || exit 1
MB=$(( $(stat -f%z "$OUT") / 1048576 ))
print "$OUT  ${MB} MB"
(( MB < 30 )) || print "OJO: pesa ${MB} MB (>= 30): bajar -maxrate"
