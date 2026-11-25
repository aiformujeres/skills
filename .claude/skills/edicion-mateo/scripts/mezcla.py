#!/usr/bin/env python3
"""Audio final estilo Mateo, con el método de ~/Claude-bases/musica-sin-copyright: voz cortada (tmp/voz.wav)
comprimida 3:1; música (config.MUSICA, desde config.MUSICA_DESDE) con EQ_VOZ, ducking mientras habla y nivelada a
15,5 LU bajo la voz (rango 14-18, peor 10 % >= 10). Total -14 LUFS, pico <= -1 dBTP. Pega el audio a tmp/video.mp4.
La voz es mono: se lee entera en los dos canales (musica.leer), sin el -3 dB de '-ac 2'.
La música se chequea y se registra en usadas.tsv con ruta = CARPETA del proyecto: las versiones v2, v3... del mismo
video pasan el chequeo; en otro video, no (un tema distinto por video).
~/.local/share/demucs-venv/bin/python mezcla.py [salida.mp4] [--pisar]
  -> salida/<FECHA> <CLIENTE> <TEMA> estilo Mateo <VERSION> <CAMBIO>.mp4 (comun.SALIDA; no pisa una entrega salvo --pisar)
  -> tmp/voz_mezcla.wav y tmp/musica_mezcla.wav (las dos pistas ya niveladas, para `musica.py medir` y Premiere)"""
import re, subprocess, sys
from pathlib import Path

import numpy as np

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
sys.path.insert(0, str(Path.home() / "Claude-bases/musica-sin-copyright"))
import musica as M
import comun as K

AQUI = K.AQUI
VOZ = AQUI / "tmp/voz.wav"
TEMA = K.MUSICA
VIDEO = AQUI / "tmp/video.mp4"
args = [x for x in sys.argv[1:] if not x.startswith("--")]
SALIDA = Path(args[0]).resolve() if args else K.SALIDA
if SALIDA.exists() and "--pisar" not in sys.argv:
    raise SystemExit(f"ya existe {SALIDA.name}: subí VERSION/CAMBIO en config.py o pasá --pisar")
DESDE, TOTAL, TECHO = K.MUSICA_DESDE, -14.0, -1.0
COMP = "highpass=f=70,acompressor=threshold=0.1:ratio=3:attack=5:release=120:makeup=1"
SR = M.SR


def wav(x, p):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_f32le", str(p)], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)


def ebur(p):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(p), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])


# licencia, sin voces, que no esté en OTRO video (ruta = carpeta del proyecto); se anota al final
motivo = M.chequear(TEMA, K.PROYECTO)
assert motivo is None, motivo
# voz comprimida (mono -> los dos canales enteros)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(VOZ), "-af", f"aresample={SR},{COMP}", "-ac", "1",
                "-c:a", "pcm_f32le", str(AQUI / "tmp/voz_comp.wav")], check=True)
v = M.leer(AQUI / "tmp/voz_comp.wav")
n = len(v)
D = n / SR
# música: tramo desde DESDE, EQ de la base, fundidos, ducking
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(DESDE), "-t", f"{D:.3f}", "-i", str(M.ruta(TEMA)),
                "-af", f"aresample={SR},{M.EQ_VOZ},afade=t=in:d=0.3,afade=t=out:st={D - 1.2:.2f}:d=1.2",
                "-ac", "2", "-c:a", "pcm_f32le", str(AQUI / "tmp/musica_eq.wav")], check=True)
m = M.leer(AQUI / "tmp/musica_eq.wav")
assert len(m) >= n - SR // 10, f"la música es más corta que el video ({len(m) / SR:.1f} s de {D:.1f})"
m = np.concatenate([m, np.zeros((max(0, n - len(m)), 2))])[:n]
m = m * M.ducking(v, n)[:, None]
# total -14: voz y música suben juntas (la relación LU no cambia); la música, a 15,5 LU bajo la voz
gm = M.nivelar(v, m)
m = m * gm
g = 10 ** ((TOTAL - M.lufs(v + m)) / 20)
v, m = v * g, m * g
r = M.medir(v, m)
print(f"voz x{g:.2f} · música {20 * np.log10(gm * g):+.1f} dB · {M.texto_medida(r)}")
wav(v, AQUI / "tmp/voz_mezcla.wav")
wav(m, AQUI / "tmp/musica_mezcla.wav")
wav(v + m, AQUI / "tmp/mezcla_lineal.wav")
# limitador con margen para el pico verdadero (y el AAC); se baja el techo hasta que el mp4 quede <= -1 dBTP
SALIDA.parent.mkdir(exist_ok=True)
for techo in (-2.0, -2.5, -3.0, -3.5):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(AQUI / "tmp/mezcla_lineal.wav"), "-af",
                    f"aresample=192000,alimiter=limit={10 ** (techo / 20):.4f}:attack=1:release=60:level=false,aresample={SR}",
                    "-c:a", "pcm_s16le", str(AQUI / "tmp/mezcla.wav")], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(VIDEO), "-i", str(AQUI / "tmp/mezcla.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", str(SALIDA)], check=True)
    i, tp = ebur(SALIDA)
    print(f"techo {techo} dBFS -> final {i:.1f} LUFS, pico {tp:.1f} dBTP")
    if tp <= TECHO:
        break
print("->", SALIDA)
M.registrar(TEMA, K.BASE + " estilo Mateo", "edicion-mateo", K.PROYECTO, DESDE)
print("liviano: zsh liviano.sh  (o: zsh liviano.sh \"" + str(SALIDA) + "\")")
