#!/bin/zsh
# Baja de Pinterest (gallery-dl) cada búsqueda de trabajo/pinterest/busquedas.tsv a pinterest/<frase>/<letra>/ y pasa
# .heic/.webp a jpg. busquedas.tsv: frase \t letra \t búsqueda en inglés ("... aesthetic"). Lo ya bajado no se repite.
# Después: hoja_pinterest.py para elegir (lado corto >= 700 px) y poner "p:pinterest/<frase>/<letra>/<archivo>" en plan.py.
# uso (desde trabajo/): zsh pinterest.sh [busquedas.tsv] [cuantas=8]
[[ "$1" == "-h" || "$1" == "--help" ]] && { sed -n 2,5p "$0"; exit 0; }
mkdir -p "${0:A:h}/pinterest"
if [[ -n "$1" && -f "$1" ]]; then LISTA="${1:A}"; else LISTA="${0:A:h}/pinterest/${1:-busquedas.tsv}"; fi
[[ -f "$LISTA" ]] || { echo "no está $LISTA"; exit 1; }
cd "${0:A:h}/pinterest"
N=${2:-8}
while IFS=$'\t' read -r frase letra q; do
  d="$frase/$letra"
  [[ -d "$d" && -n "$(ls "$d" 2>/dev/null)" ]] && continue
  mkdir -p "$d"
  url="https://www.pinterest.com/search/pins/?q=$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$q")"
  for intento in 1 2 3; do
    gallery-dl -q -o videos=false --range 1-$N -D "$d" "$url"; [[ -n "$(ls "$d" 2>/dev/null)" ]] && break  # un pin de video que falla no frena la búsqueda
    echo "falló $d ($intento), espero"; sleep 30
  done
  for f in "$d"/*.(heic|HEIC|webp|WEBP)(N); do sips -s format jpeg "$f" --out "${f:r}.jpg" >/dev/null && rm "$f"; done
  print "$d  $(ls "$d" | wc -l | tr -d ' ')  $q"
  sleep 2
done < "$LISTA"
