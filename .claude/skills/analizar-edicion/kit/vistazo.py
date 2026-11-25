#!/usr/bin/env python3
"""Hoja rapida de un video: un cuadro cada N segundos con el tiempo arriba.
Uso: python vistazo.py <video> <salida.jpg> [cada_s=2] [ancho=216] [cols=10] [t0=0] [t1=fin]"""
import sys, subprocess, tempfile, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
v, out = sys.argv[1], sys.argv[2]
cada = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
ancho = int(sys.argv[4]) if len(sys.argv) > 4 else 216
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 10
t0 = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
dur = float(json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", v]))["format"]["duration"])
t1 = float(sys.argv[7]) if len(sys.argv) > 7 else dur
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 16)
ims = []
with tempfile.TemporaryDirectory() as td:
    t = t0; i = 0
    while t < t1 - 0.02:
        p = f"{td}/{i:04d}.jpg"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-vf", f"scale={ancho}:-2", p], check=True)
        if Path(p).exists():
            im = Image.open(p).convert("RGB"); d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 58, 19], fill="yellow"); d.text((3, 1), f"{t:5.1f}", fill="black", font=font)
            ims.append(im)
        t += cada; i += 1
w, h = ims[0].size
filas = (len(ims) + cols - 1) // cols
hoja = Image.new("RGB", (cols * (w + 2), filas * (h + 2)), "black")
for k, im in enumerate(ims):
    hoja.paste(im, ((k % cols) * (w + 2), (k // cols) * (h + 2)))
hoja.save(out, quality=85)
print(out, len(ims), "cuadros")
