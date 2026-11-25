#!/bin/zsh
# Render completo o de un tramo: bundle, render mudo (h264 del chip 40 Mb/s, 10/10/26: 12M quedaba por debajo de crf16), audio a -14 LUFS, hoja de control y limpieza.
# uso: zsh render.sh <T> <nombre> [desde hasta]     (desde/hasta en segundos de SALIDA; sin rango = video entero)
# deja: <T>/salida/<nombre>.mp4 y <T>/salida/<nombre>-hoja.jpg (12 cuadros a 480 px)
set -e
T="${1:A}"; NOM="$2"; D="$3"; H="$4"
[ -n "$NOM" ] || { echo "uso: zsh render.sh <T> <nombre> [desde hasta]"; exit 1; }
SK="${0:A:h}"; PY="$HOME/.local/share/demucs-venv/bin/python"; KIT="$HOME/.claude/skills/analizar-edicion/kit"
# el render espera lugar en el turnero (10/10/26); SIN_TURNO=1 lo saltea
if [[ -z $SIN_TURNO && ( -z $TURNO_LUGAR || ! -d $TURNO_LUGAR ) ]]; then
  exec zsh "$KIT/turno.sh" zsh "$SK/render.sh" "$@"
fi
TMPD="${TMPDIR:-/tmp}"; antes=$(print -l "$TMPD"/remotion-*(N) | sort)
limpiar() {
  rm -rf "$T/tmp/bundle"
  for d in $(comm -13 <(echo "$antes") <(print -l "$TMPD"/remotion-*(N) | sort)); do rm -rf "$d"; done
}
trap limpiar EXIT
zsh "$SK/bundle.sh" "$T"
FR=()
if [ -n "$H" ]; then FR=(--frames="$(printf '%.0f' $((D * 30)))-$(printf '%.0f' $((H * 30 - 1)))"); fi
cd "$T/proyecto"
npx remotion render "$T/tmp/bundle" Video "$T/tmp/${NOM}_mudo.mp4" --codec=h264 --hardware-acceleration=if-possible --video-bitrate=40M --log=error $FR > "$T/tmp/render_${NOM}.log" 2>&1 \
  || { tail -30 "$T/tmp/render_${NOM}.log"; exit 1; }
if [ -n "$H" ]; then "$PY" "$SK/audio.py" "$T" "$T/tmp/${NOM}_mudo.mp4" "$T/salida/$NOM.mp4" "$D" "$H"
else "$PY" "$SK/audio.py" "$T" "$T/tmp/${NOM}_mudo.mp4" "$T/salida/$NOM.mp4"; fi
rm -f "$T/tmp/${NOM}_mudo.mp4"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$T/salida/$NOM.mp4")
CADA=$("$PY" -c "print(round(max(0.5, $DUR / 12), 3))")
"$PY" "$KIT/vistazo.py" "$T/salida/$NOM.mp4" "$T/salida/$NOM-hoja.jpg" "$CADA" 480 4 > /dev/null
echo "listo: $T/salida/$NOM.mp4 ($DUR s) y $T/salida/$NOM-hoja.jpg"
