#!/bin/zsh
# Copia los anuncios reales de la agencia (Cliente 2, editados) a public/trabajo en 540x960, 24 cps, sin audio.
S="/Volumes/KINGSTON/Entrevista/Persona/Ads donde Cliente 2/Editados"; O="/Users/lean/Claude-bases/2026-10-03 analisis edicion Tiago Lemos anuncios/prueba/public/trabajo"
for n in 01 02 04 06 10; do
  f=($S/$n\ -*.mp4); ffmpeg -nostdin -y -v error -i "$f[1]" -vf "scale=540:960:force_original_aspect_ratio=increase,crop=540:960,fps=24" -an -c:v libx264 -crf 22 -preset medium -pix_fmt yuv420p -movflags +faststart "$O/$n.mp4" && echo "ok $n"
done
