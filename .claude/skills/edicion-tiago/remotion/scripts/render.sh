#!/bin/bash
# Render de la entrega: imagen (Remotion, bt709 rango tv) + mezcla (voz, música, efectos a -14 LUFS / -1 dBTP).
# uso: bash scripts/render.sh <salida.mp4> [desde_s] [hasta_s] [composición]
#   desde/hasta en segundos (por defecto el video entero); composición por defecto Demo (o COMPOSICION=...).
# Corre dentro del turnero (analizar-edicion/kit/turno.sh): se vuelve a lanzar solo adentro.
# Deja <salida.mp4> (1080x1920, h264 8M del chip, bt709 rango tv, aac 256k), <salida>.plan.json (LEEME) y
# "<carpeta de la salida>/para ver en el celular/<nombre> (celular).mp4" (720x1280, ~28 MB como mucho).
set -euo pipefail
K="$HOME/.claude/skills/analizar-edicion/kit"
PY="$HOME/.local/share/demucs-venv/bin/python"
P="$(cd "$(dirname "$0")/.." && pwd)"
[ $# -ge 1 ] || { sed -n 3,5p "$0"; exit 2; }
if [ -z "${DENTRO_DEL_TURNO:-}" ]; then
  export DENTRO_DEL_TURNO=1
  exec zsh "$K/turno.sh" bash "$P/scripts/render.sh" "$@"
fi

mkdir -p "$(dirname "$1")"
SALIDA="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
NOMBRE="$(basename "$SALIDA" .mp4)"
DESDE="${2:-0}"
HASTA="${3:-}"
COMP="${4:-${COMPOSICION:-Demo}}"
REMOTION="$P/node_modules/.bin/remotion"
cd "$P"

# todo lo intermedio (bundle, sonido, mezcla, video mudo) en una carpeta que se borra al terminar, aunque falle:
# cada bundle copia public/ (memoria remotion-llena-el-disco)
T="$(mktemp -d "${TMPDIR:-/tmp}/plantilla-render.XXXXXX")"
trap 'rm -rf "$T"' EXIT
echo "== render $COMP -> $SALIDA ($(date +%H:%M))"

# 1. bundle (una vez)
"$REMOTION" bundle src/index.ts --out-dir "$T/bundle" > "$T/bundle.log" 2>&1 || { tail -30 "$T/bundle.log"; exit 1; }

# 2. sonido del estilo -> mezcla del video entero (loudnorm sobre todo; después se corta el tramo)
node scripts/exportar.mjs "$T/sonido.json" "$(dirname "$SALIDA")/$NOMBRE.plan.json"
"$PY" scripts/mezcla.py "$T/sonido.json" "$T/mezcla.wav" "$T/stems"

# cuadros a renderizar (a-b, b incluido) y el mismo tramo del audio
read -r A B SS TT TOTAL < <("$PY" - "$T/sonido.json" "$DESDE" "$HASTA" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1])); fps, n = d["fps"], d["cuadros"]
a = round(float(sys.argv[2]) * fps)
b = (round(float(sys.argv[3]) * fps) if sys.argv[3] else n) - 1
if not 0 <= a <= b < n:
    sys.exit(f"tramo fuera del video: cuadros {a}-{b} (hay {n}, {n / fps:.3f} s)")
print(a, b, f"{a / fps:.6f}", f"{(b - a + 1) / fps:.6f}", int(a == 0 and b == n - 1))
EOF
)
echo "cuadros $A-$B ($SS s, dura $TT s)"

# 3. imagen, muda, bt709 (remotion.config.ts pone h264, jpeg 95, chip y 8M)
"$REMOTION" render "$T/bundle" "$COMP" "$T/video.mp4" --frames="$A-$B" --concurrency=4 --muted \
  --color-space=bt709 --log=error

# 4. antes de reetiquetar: que Remotion ya haya entregado rango tv (Y 16-235; en rango pc el blanco #FFF da 255 y el
#    negro 0). Falla con Y < 6 o > 245, o etiqueta pc. signalstats sobre el cuadro achicado x1/4 (promedio por área):
#    el sobreimpulso del codificador en los bordes del texto da píxeles sueltos en 4 y 255 aunque el video sea tv
#    (03/10: crudo Y 4-255, achicado 20-237; el mismo pasado a pc, achicado 4-255).
RANGO=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_range -of csv=p=0 "$T/video.mp4")
ffmpeg -nostdin -v error -i "$T/video.mp4" -vf "scale=iw/4:ih/4:flags=area,signalstats,metadata=mode=print:file=$T/ss.txt" -f null -
YMIN=$(grep -o 'signalstats.YMIN=[0-9.]*' "$T/ss.txt" | cut -d= -f2 | sort -n | head -1)
YMAX=$(grep -o 'signalstats.YMAX=[0-9.]*' "$T/ss.txt" | cut -d= -f2 | sort -n | tail -1)
echo "Remotion: etiqueta $RANGO, signalstats (x1/4) Y $YMIN-$YMAX"
if [ "$RANGO" = pc ] || [ "${YMIN%.*}" -lt 6 ] || [ "${YMAX%.*}" -gt 245 ]; then
  echo "ERROR: el video de Remotion parece rango pc: reetiquetarlo como tv lavaría o quemaría el color. No se entrega."
  exit 1
fi

# 5. mux: imagen copiada con la etiqueta bt709 rango tv en el h264 (VUI) y en el contenedor + el tramo de la mezcla
ffmpeg -nostdin -v error -y -i "$T/video.mp4" -ss "$SS" -t "$TT" -i "$T/mezcla.wav" -map 0:v:0 -map 1:a:0 \
  -c:v copy -bsf:v h264_metadata=video_full_range_flag=0:colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 \
  -color_range tv -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$SALIDA"

# 5b. stems (voz, música, efectos) del mismo tramo junto al mp4: el chequeo los usa en vez de rehacerlos
ST="$(dirname "$SALIDA")/$NOMBRE.stems"
rm -rf "$ST"; mkdir -p "$ST"
for s in voz musica efectos; do
  ffmpeg -nostdin -v error -y -ss "$SS" -t "$TT" -i "$T/stems/$s.wav" -c:a pcm_s24le "$ST/$s.wav"
done
"$PY" -c 'import json,sys; d=json.load(open(sys.argv[1])); d["desde_s"]=float(sys.argv[2]); json.dump(d,open(sys.argv[3],"w"),indent=1,ensure_ascii=False)' \
  "$T/stems/sonido.json" "$SS" "$ST/sonido.json"

# 6. copia liviana para el celular (Casaubon): bitrate según la duración para quedar en ~28 MB, tope 2 Mbps
CEL="$(dirname "$SALIDA")/para ver en el celular"
mkdir -p "$CEL"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SALIDA" | cut -d. -f1)
VB=$(( 220000 / (DUR > 0 ? DUR : 1) - 128 )); [ $VB -gt 2000 ] && VB=2000
ffmpeg -nostdin -v error -y -i "$SALIDA" -vf scale=720:1280 -c:v libx264 -b:v ${VB}k -pix_fmt yuv420p \
  -color_range tv -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 128k \
  -movflags +faststart "$CEL/$NOMBRE (celular).mp4"

# 7. control: etiquetas, formato y sonoridad de lo entregado
echo "== ffprobe"
ffprobe -v error -select_streams v:0 -show_entries \
  stream=codec_name,width,height,r_frame_rate,pix_fmt,color_range,color_space,color_transfer,color_primaries,bit_rate \
  -of default=nw=1 "$SALIDA" | tee "$T/probe.txt"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$SALIDA"
for e in color_range=tv color_space=bt709 color_transfer=bt709 color_primaries=bt709; do
  grep -qx "$e" "$T/probe.txt" || { echo "ERROR: falta $e en la salida"; exit 1; }
done
echo "== ebur128"
ffmpeg -nostdin -i "$SALIDA" -map 0:a -af ebur128=peak=true -f null - 2> "$T/ebur.txt" || true
sed -n '/Summary:/,$p' "$T/ebur.txt" | grep -E "I:|LRA:|Peak:" | sed 's/^ */  /'
if [ "$TOTAL" = 1 ]; then
  "$PY" - "$T/ebur.txt" <<'EOF'
import re, sys
s = open(sys.argv[1]).read(); s = s[s.rfind("Summary:"):]
i = float(re.search(r"I:\s+(-?[\d.]+)", s).group(1)); tp = float(re.search(r"Peak:\s+(-?[\d.]+|-inf)", s).group(1))
print("sonoridad", "OK" if -15 <= i <= -13 and tp <= -1 else f"FUERA: {i} LUFS, {tp} dBTP (va -14 +-1 y pico <= -1)")
EOF
else
  echo "  (tramo suelto: la sonoridad se ajusta sobre el video entero; la de este tramo es solo de referencia)"
fi
grep -q '"hookConMusica": null' "$T/sonido.json" && echo "AVISO: HOOK_CON_MUSICA sin decidir: el hook salió SIN música (como la v4)."
find "${TMPDIR:-/tmp}" -maxdepth 1 -name 'remotion-*' -mmin +60 -exec rm -rf {} + 2>/dev/null || true
echo "== listo: $SALIDA"
echo "   celular: $CEL/$NOMBRE (celular).mp4"
echo "   stems: $ST"
