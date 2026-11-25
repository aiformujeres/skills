#!/bin/zsh
# Mide todos los videos de un analisis (o de un control) con el kit de la skill.
# uso: zsh medir_todo.sh <raiz> [idioma=es] [a_la_vez=2]
#   lee   <raiz>/videos/*.mp4 (y .mov)
#   deja  <raiz>/_analisis/palabras/<stem>.json        (Groq, palabra por palabra)
#         <raiz>/_analisis/medidas/<stem>/              (medir.py: cortes, caras, stems, sfx, hojas, linea.txt)
#         + textos, pausas y volumen                     (medidas_nuevas.py: OCR, pausas en la voz, LUFS)
#         <raiz>/_analisis/medir_<stem>.log
# Saltea lo que ya esta medido. Con 36 GB van 2 o 3 a la vez; en una Mac de 8 GB, 1.
# Correrlo en segundo plano y mirar los .log; termina diciendo TERMINADO.
zmodload zsh/parameter
R="${1:?falta la raiz}"; IDI="${2:-es}"; N="${3:-2}"
K="${0:A:h}"; P=~/.local/share/demucs-venv/bin/python
A="$R/_analisis"; mkdir -p "$A/palabras" "$A/medidas"
vids=("$R"/videos/*.(mp4|mov|MP4|MOV)(N))
(( ${#vids} )) || { echo "no hay videos en $R/videos"; exit 1; }
echo "transcribiendo ${#vids} videos (idioma $IDI)"
IDIOMA=$IDI python3 "$K/palabras.py" --groq "$A/palabras" "${vids[@]}" || echo "AVISO: palabras.py fallo, paso a whisper local"
# 10/10/26: palabras.py ya reintenta el 429 y, si Groq se corta por gasto o cuota, cae solo a Whisper local con
# candado (transcripcion_comun). Este paso queda de respaldo por si fallo de verdad: un solo proceso, de a un video,
# con el candado de la Mac (2 Whisper locales a la vez como mucho). Sin el JSON, medidas_nuevas.py corta.
faltan=(); for f in "${vids[@]}"; do [[ -f "$A/palabras/${f:t:r}.json" ]] || faltan+=("$f"); done
if (( ${#faltan} )); then
  case $IDI in en) IL=English;; pt) IL=Portuguese;; fr) IL=French;; *) IL=Spanish;; esac
  IDIOMA_LOCAL=$IL python3 "$K/palabras.py" --local "$A/palabras" "${faltan[@]}" || echo "AVISO: whisper local tambien fallo, sigo con lo que haya"
fi

medir_uno() {
  local f="$1" s="${1:t:r}"
  { $P "$K/medir.py" "$f" "$A/medidas" && $P "$K/medidas_nuevas.py" "$f" "$A"; } > "$A/medir_$s.log" 2>&1 \
    && echo "listo $s  $(date +%H:%M)" || echo "ERROR en $s (ver $A/medir_$s.log)"
  rm -rf "$A/medidas/$s/_dm" "$A/medidas/$s/audio.wav"
}

for f in "${vids[@]}"; do
  s="${f:t:r}"
  if [[ -f "$A/medidas/$s/volumen.json" ]]; then echo "ya medido: $s"; continue; fi
  while (( ${#jobstates} >= N )); do sleep 2; done
  echo "midiendo $s  $(date +%H:%M)"
  medir_uno "$f" &
done
wait
echo "TERMINADO $(date +%H:%M)"
