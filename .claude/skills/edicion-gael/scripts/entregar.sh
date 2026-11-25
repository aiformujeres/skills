#!/bin/zsh
# uso: entregar.sh <mudo.mp4> <salida.mp4>
# Une el mudo (video entero) con <proyecto>/renders/mezcla.wav (la crea con mezcla.py SIEMPRE, para tomar los json de
# sonidos que haya; con NO_MEZCLAR=1 usa la que está) y deja: video copiado sin recodificar, audio AAC 320k, del mismo
# largo que el video (se completa con silencio o se corta). Además <salida>_celular.mp4 (H.264 CRF 23, <= 15 MB; si pasa,
# sube el CRF de a 2 hasta 35).
# Proyecto: la variable PROYECTO o, si no está, la carpeta actual. Rutas relativas se toman desde el proyecto.
# Variables: PROYECTO=<dir>, NO_MEZCLAR=1 (no vuelve a mezclar), MEZCLA_WAV=<ruta> (otro wav de audio),
#   EXTRA_MEZCLA="--mus-entra 7.12 --lu-mx 12" (opciones de mezcla.py).
# Imprime y guarda en <proyecto>/trabajo/entregar.log: LUFS integrados, pico real, largos y tamaños.
AQ="${0:A:h}"                                    # carpeta de este script (ahí está mezcla.py)
R="${PROYECTO:-$PWD}"; R="${R:a}"                # carpeta del proyecto
[[ $# -eq 2 ]] || { echo "uso: [PROYECTO=<dir>] entregar.sh <mudo.mp4> <salida.mp4>"; exit 1 }
MUDO="$1"; SAL="$2"
[[ "$MUDO" = /* ]] || MUDO="$R/$MUDO"; [[ "$SAL" = /* ]] || SAL="$R/$SAL"
MEZ="${MEZCLA_WAV:-$R/renders/mezcla.wav}"; [[ "$MEZ" = /* ]] || MEZ="$R/$MEZ"
mkdir -p "$R/trabajo"
LOG="$R/trabajo/entregar.log"
exec > >(tee "$LOG") 2>&1
echo "proyecto $R"
[[ -f "$MUDO" ]] || { echo "no existe el mudo: $MUDO"; exit 1 }
if [[ -z "$NO_MEZCLAR" || ! -f "$MEZ" ]]; then
  TM=$(mktemp)
  python3 "$AQ/mezcla.py" "$MEZ" --proyecto "$R" ${=EXTRA_MEZCLA} > "$TM" 2>&1 || { tail -20 "$TM"; exit 1 }
  grep -E "^(FINAL|voz |  total|COMPROBACI|AVISO)" "$TM"; rm -f "$TM"
fi
CEL="${SAL%.mp4}_celular.mp4"
DUR=$(ffprobe -v error -select_streams v:0 -show_entries stream=duration -of default=nw=1:nk=1 "$MUDO")
DMEZ=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$MEZ")
echo "mudo $DUR s | mezcla $DMEZ s"
awk -v a="$DUR" -v b="$DMEZ" 'BEGIN{d=a-b; if(d<0)d=-d; if(d>0.034) print "AVISO: el audio y el video difieren en " d " s (mas de 1 cuadro); el audio se corta o se completa con silencio"}'
mkdir -p "${SAL:h}"

ffmpeg -y -v error -i "$MUDO" -i "$MEZ" -map 0:v:0 -map 1:a:0 -c:v copy -af apad -c:a aac -b:a 320k -t "$DUR" \
  -movflags +faststart "$SAL" || exit 1

# copia para celular: video re-codificado (el audio AAC se copia, no se vuelve a comprimir)
for CRF in 23 25 27 29 31 33 35; do
  ffmpeg -y -v error -i "$SAL" -map 0:v:0 -map 0:a:0 -c:v libx264 -preset slow -crf $CRF -pix_fmt yuv420p \
    -profile:v high -c:a copy -movflags +faststart "$CEL" || exit 1
  BYTES=$(stat -f %z "$CEL"); [[ $BYTES -le 15000000 ]] && break
done
echo "celular: CRF $CRF, $(( BYTES / 1000 )) kB"
[[ $BYTES -le 15000000 ]] || echo "AVISO: la copia para celular pesa mas de 15 MB incluso con CRF 35"

medir() {   # LUFS integrados y pico real (dBTP) del audio, con decimales
  ffmpeg -nostdin -v error -i "$1" -vn -af "ebur128=peak=true:metadata=1,ametadata=mode=print:file=-" -f null - \
    | awk -F= '/r128.I=/{i=$2} /r128.true_peak=/{p=$2} END{printf "%.2f LUFS integrados | pico real %.2f dBTP\n", i, 20*log(p)/log(10)}'
}
for F in "$SAL" "$CEL"; do
  echo "== ${F:t}: $(medir "$F")"
  ffprobe -v error -show_entries stream=codec_name,duration,nb_frames -show_entries format=duration,size -of compact "$F" | tr '\n' ' '; echo
done
echo "video del mudo: $(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,nb_frames,duration -of compact "$MUDO") | copiado: $(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,nb_frames,duration -of compact "$SAL")"
