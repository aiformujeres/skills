#!/bin/zsh
# Turnero para lo pesado (transcribir local, medir, Demucs, renders) cuando hay varios chats a la vez.
# uso: zsh turno.sh <comando> [args...]
#   espera un lugar libre (TURNOS, por defecto 3, para toda la Mac) y recien ahi corre el comando.
#   El lugar se libera al terminar, aunque falle; si el proceso murio, el lugar viejo se limpia solo.
# Carril rapido: TURNO_RAPIDO=1 zsh turno.sh <comando>  para lo corto (menos de 1 minuto: transcribir un reel, un
#   cuadro suelto, un ffprobe). Tiene 2 lugares propios y no espera detras de los renders. No usarlo para lo largo.
# Ejemplo: nohup zsh $K/turno.sh zsh $K/medir_todo.sh "$R" es 1 > "$R/_analisis/medir_todo.log" 2>&1 & disown
# 06/10/26: bajado de 3 a 2 lugares; con 3 renders de Tiago la Mac quedaba al 100 % (Leandro quiere 80-90 %).
# Hecho el 03/10/26 para la tanda de 11 estilos en paralelo (36 GB: 11 renders juntos traban la Mac).
# 03/10 11:50: carril rapido, porque una transcripcion de 30 s espero 15 min detras de trabajos de 13 min.
D="${TURNOS_DIR:-$HOME/.cache/turnos-pesados}"; N="${TURNOS:-2}"
# lo corto conocido va solo al carril rapido, sin que el chat tenga que acordarse
[[ "$*" == *palabras.py* || "$*" == *vistazo.py* || "$*" == *ffprobe* ]] && TURNO_RAPIDO=1
if [[ -n $TURNO_RAPIDO ]]; then D="$D/rapido"; N="${TURNOS_RAPIDOS:-2}"; fi
(( $# )) || { echo "uso: zsh turno.sh <comando> [args...]"; exit 2; }
# ya adentro de un lugar de esta misma fila (un chat envolvio en turno.sh un script que se envuelve solo, como
# hacer.sh de Tiago): corre directo. Si no, un render ocupaba 2 lugares y 3 asi se trababan entre si (06/10/26).
[[ -n $TURNO_LUGAR && ${TURNO_LUGAR:h} == $D && -d $TURNO_LUGAR ]] && exec "$@"
mkdir -p "$D"
mio=""; avisado=0
while [[ -z $mio ]]; do
  for i in {1..$N}; do
    if mkdir "$D/$i" 2>/dev/null; then
      echo $$ > "$D/$i/pid"; mio="$D/$i"; break
    fi
    p=$(cat "$D/$i/pid" 2>/dev/null)
    [[ -n $p ]] && ! kill -0 $p 2>/dev/null && rm -rf "$D/$i"
  done
  if [[ -z $mio ]]; then
    (( avisado )) || { echo "turno: esperando lugar ($N ocupados) $(date +%H:%M)"; avisado=1; }
    sleep 5
  fi
done
trap 'rm -rf "$mio"' EXIT INT TERM HUP
echo "turno: arranca en el lugar ${mio:t}${TURNO_RAPIDO:+ (rapido)} $(date +%H:%M)"
TURNO_LUGAR="$mio" "$@"
rc=$?
exit $rc
