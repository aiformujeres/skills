#!/usr/bin/env python3
"""Hoja para elegir b-roll: 2 cuadros (a 1/3 y 2/3) de cada clip de una carpeta, con el nombre encima, 6 por fila.
uso: ~/.local/share/demucs-venv/bin/python hoja_broll.py <carpeta de clips> <salida.jpg>"""
import subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

src, sal = Path(sys.argv[1]), Path(sys.argv[2])
W, H, COLS = 480, 270, 6
fn = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 26)
tiles = []
with tempfile.TemporaryDirectory() as tmp:
    for f in sorted(src.glob("*.mp4")):
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                           "csv=p=0", str(f)]))
        for k in (1, 2):
            j = Path(tmp) / f"{f.stem}_{k}.jpg"
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{d * k / 3:.2f}", "-i", str(f),
                            "-frames:v", "1", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
                            str(j)], check=True)
            t = Image.open(j).convert("RGB"); dr = ImageDraw.Draw(t); n = f"{f.stem} {k}"
            dr.rectangle([0, 0, len(n) * 15 + 10, 34], fill="black"); dr.text((5, 3), n, font=fn, fill="yellow")
            tiles.append(t)
im = Image.new("RGB", (W * COLS, H * ((len(tiles) + COLS - 1) // COLS)))
for i, t in enumerate(tiles):
    im.paste(t, ((i % COLS) * W, (i // COLS) * H))
im.save(sal, quality=80)
print(f"{sal} ({len(tiles) // 2} clips)")
