#!/usr/bin/env python3
"""Hoja de contraste: nuestro video contra 10 reels de Gabriel Álvarez en los mismos 6 momentos relativos
(historia 10 %, 45 %, 85 %; destello +0,15 s; moral 30 % y 85 %). Una fila por video, la nuestra arriba.
python3 contraste.py [video.mp4] [--ancho 180]   (video por defecto: comun.SALIDA, si no está tmp/video.mp4)
Lee tmp/linea.json (render.py linea) y ~/Claude-bases/2026-10-17 analisis edicion Gabriel Alvarez/_analisis/
tramo_historia.tsv (fin de la historia de cada reel; se usan los que tienen moral, pct < 100).
-> control/<VERSION>/contraste.jpg. Mirarla y escribir control/<VERSION>_puntaje.md (1 a 10 y qué falta para 10)."""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
import comun as CM

BASE = Path.home() / "Claude-bases/2026-10-17 analisis edicion Gabriel Alvarez"
ANCHO = int(sys.argv[sys.argv.index("--ancho") + 1]) if "--ancho" in sys.argv else 180
args = [a for k, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[k - 1] != "--ancho"]
ALTO = ANCHO * 16 // 9
MOMENTOS = ["hist 10%", "hist 45%", "hist 85%", "destello", "moral 30%", "moral 85%"]


def tiempos(fin, dur):
    h, m = fin, dur - fin
    return [h * 0.10, h * 0.45, h * 0.85, fin + 0.15, fin + m * 0.30, fin + m * 0.85]


def cuadro(v, t):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(t, 0):.2f}", "-i", str(v), "-frames:v", "1",
                        "-vf", f"scale={ANCHO}:{ALTO}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    if len(r.stdout) < ANCHO * ALTO * 3:
        return Image.new("RGB", (ANCHO, ALTO), (60, 0, 0))
    return Image.frombytes("RGB", (ANCHO, ALTO), r.stdout[:ANCHO * ALTO * 3])


v = Path(args[0]).resolve() if args else (CM.SALIDA if CM.SALIDA.exists() else CM.VIDEO_RENDER)
L = json.load(open(CM.TMP / "linea.json"))
filas = [(f"NUESTRO {CM.C.VERSION}", v, tiempos(L["DESTELLO"], L["DUR"]))]
for linea in (BASE / "_analisis/tramo_historia.tsv").read_text().splitlines():
    c = linea.split("\t")
    fin, dur, pct = (float(c[k].split()[1]) for k in (1, 2, 3))
    mp4 = BASE / "videos" / f"{c[0]}.mp4"
    if pct < 100 and mp4.exists() and len(filas) < 11:
        filas.append((c[0], mp4, tiempos(fin, dur)))
f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 15)
IZQ, ARR = 150, 24
hoja = Image.new("RGB", (IZQ + ANCHO * 6, ARR + ALTO * len(filas)), (25, 25, 25))
d = ImageDraw.Draw(hoja)
for j, m in enumerate(MOMENTOS):
    d.text((IZQ + j * ANCHO + 6, 4), m, fill="white", font=f)
for i, (nombre, mp4, ts) in enumerate(filas):
    y = ARR + i * ALTO
    for j, t in enumerate(ts):
        hoja.paste(cuadro(mp4, t), (IZQ + j * ANCHO, y))
        d.text((IZQ + j * ANCHO + 4, y + 4), f"{t:.1f}s", fill="yellow", font=f)
    for k, trozo in enumerate([nombre[x:x + 16] for x in range(0, len(nombre), 16)][:4]):
        d.text((4, y + 8 + k * 18), trozo, fill="yellow" if i == 0 else "white", font=f)
CM.CONTROL.mkdir(parents=True, exist_ok=True)
out = CM.CONTROL / "contraste.jpg"
hoja.save(out, quality=82)
print(f"-> {out}  ({len(filas) - 1} reels de Gabriel)")
