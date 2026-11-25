#!/bin/bash
# Paso final de edicion-yt-entrevista (base común 16:9): render 1920x1080, voz, música, mezcla, entrega y tarjeta de control.
# uso: bash render.sh <T> "<nombre del video>" [--solo-mezcla]
#   --solo-mezcla: no vuelve a renderizar la imagen (cambió solo la música o los efectos).
# Deja salida/<nombre>.mp4 (h264 bt709 rango tv, -14 LUFS, AAC 256k), la copia del celular (1280x720),
# salida/<nombre>-hoja.jpg (12 cuadros) y CONTROL.md. Sale con error si algo de la tarjeta queda en rojo: no se muestra.
# Concurrencia de Remotion: 4 como mucho (CONCURRENCIA=2 si la Mac está cargada).
set -e -o pipefail
T="$(cd "$1" && pwd)"; NOMBRE="${2:-video}"; SK="$HOME/.claude/skills/edicion-yt-entrevista/scripts"
Y="$HOME/.claude/skills/edicion-youtube/scripts"; PY=~/.local/share/demucs-venv/bin/python
KIT="$HOME/.claude/skills/analizar-edicion/kit"; REG="$HOME/Claude-bases/kit-cortes/regulador.py"
[ -f "$T/proyecto/src/datos.json" ] || { echo "Falta proyecto/src/datos.json: correr plan.py"; exit 1; }
if [ "$3" != "--solo-mezcla" ] || [ ! -f "$T/tmp/video.mp4" ]; then
  # el render espera lugar en el turnero (analizar-edicion/kit/turno.sh); SIN_TURNO=1 lo saltea
  if [ -z "$SIN_TURNO" ] && { [ -z "$TURNO_LUGAR" ] || [ ! -d "$TURNO_LUGAR" ]; }; then
    exec zsh "$KIT/turno.sh" bash "$SK/render.sh" "$@"
  fi
  python3 "$REG" estado | grep -q apagado && python3 "$REG" arrancar
  python3 "$REG" esperar
  # cada bundle copia public/ a $TMPDIR (~400 MB por render): se borran el bundle y los remotion-* que deja ESTE render
  TMPD="${TMPDIR:-/tmp}"; antes="$(ls -d "$TMPD"/remotion-* 2>/dev/null | sort || true)"
  limpiar() {
    rm -rf "$T/tmp/bundle"
    comm -13 <(echo "$antes") <(ls -d "$TMPD"/remotion-* 2>/dev/null | sort || true) | while read -r d; do
      [ -n "$d" ] && rm -rf "$d"; done
  }
  trap limpiar EXIT
  zsh "$Y/bundle.sh" "$T"     # el de edicion-youtube: copia de verdad (clon APFS) tmp/cortado.mp4 al bundle
  cd "$T/proyecto"
  npx remotion render "$T/tmp/bundle" Estilo "$T/tmp/video.mp4" --codec=h264 --hardware-acceleration=if-possible \
    --video-bitrate=40M --color-space=bt709 --concurrency="${CONCURRENCIA:-4}" --muted --log=error \
    > "$T/tmp/render.log" 2>&1 || { tail -30 "$T/tmp/render.log"; exit 1; }
fi
cd "$T"
RC=0
"$PY" - "$T" "$NOMBRE" <<'PYEOF' | tee "$T/CONTROL.md" || RC=$?
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, str(Path.home() / ".claude/skills/analizar-edicion/base"))
import comun as B
T, nombre = Path(sys.argv[1]), sys.argv[2]
d = json.load(open(T / "proyecto/src/datos.json"))
B.voz(T / "tmp/voz.wav", T / "voz.wav")          # voz cortada de cortar.py -> cadena de la base
bus = None
if d.get("musica"):                                # música de musica.py: tramo parejo, ducking y 14,5 LU bajo la voz
    sys.path.insert(0, str(Path.home() / "Claude-bases/musica-sin-copyright"))
    import musica as M
    m, SR = d["musica"], 48000
    v = M.leer(T / "voz.wav"); n = len(v); entra = int(round(m.get("entra", 0) * SR))
    largo = (n - entra) / SR
    desde = m.get("desde")
    if desde is None:
        desde, _ = M.tramo_parejo(m["tema"], largo)
    x = M.leer(M.ruta(m["tema"]), desde, largo)
    x = np.concatenate([np.zeros((entra, 2)), x, np.zeros((max(0, n - entra - len(x)), 2))])[:n]
    ent, sal = int(0.5 * SR), int(2.0 * SR)
    x[entra:entra + ent] *= np.linspace(0, 1, len(x[entra:entra + ent]))[:, None]
    x[-sal:] *= np.linspace(1, 0, len(x[-sal:]))[:, None]
    x *= M.ducking(v, n)[:, None]
    x *= M.nivelar(v, x, objetivo=14.5)   # formato entrevista: 14,5 LU bajo la voz (rango 14-18 de musica.py)
    bus = T / "musica_bus.wav"
    sf.write(bus, x.astype(np.float32), SR, subtype="FLOAT")
    print(f"música: {m['tema']} desde {desde:.1f} s, entra en {entra / SR:.1f} s")
B.mezclar(T / "voz.wav", T / "mezcla.wav", bus, d["efectos"])
sal = B.exportar(T / "tmp/video.mp4", T / "mezcla.wav", T / "salida" / f"{nombre}.mp4", ya_nivelado=True, formato="16x9")
sys.exit(0 if B.controlar(sal, d["fps"], voz_wav=T / "voz.wav", musica_wav=bus, formato="16x9", cortes_yt=T) else 1)
PYEOF
SAL="$T/salida/$NOMBRE.mp4"
# que dentro de las tarjetas solo se vea la cámara (placas, stock o galería de Zoom que se cuelan: juez 19/10)
"$PY" "$SK/revisar_tarjetas.py" "$T" "$SAL" | tee -a "$T/CONTROL.md" || RC=1
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$SAL")
"$PY" "$KIT/vistazo.py" "$SAL" "$T/salida/$NOMBRE-hoja.jpg" "$("$PY" -c "print(round(max(0.5, $DUR / 12), 3))")" 480 4 > /dev/null
echo "== listo: $SAL"
echo "   hoja: $T/salida/$NOMBRE-hoja.jpg"
echo "   celular: $T/salida/para ver en el celular/$NOMBRE (celular).mp4"
[ "$RC" = 0 ] || { echo "== CONTROL CON ROJO ($T/CONTROL.md): no se muestra"; exit 1; }
