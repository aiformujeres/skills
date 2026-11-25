#!/usr/bin/env python3
"""Tira de cuadros consecutivos para mirar una transicion fotograma por fotograma.

Uso:  python tira.py <video> <t_inicio> <t_fin> <salida.jpg> [cada_n_cuadros=1] [ancho=240] [recorte]
  recorte opcional: x,y,w,h en fracciones (p.ej. 0,0,1,0.5 = mitad de arriba)
Cada cuadro lleva el tiempo exacto y el numero de cuadro.
"""
import json, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

v, t0, t1, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
paso = int(sys.argv[5]) if len(sys.argv) > 5 else 1
ancho = int(sys.argv[6]) if len(sys.argv) > 6 else 240
rec = [float(x) for x in sys.argv[7].split(",")] if len(sys.argv) > 7 else None
o = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                        "stream=r_frame_rate,width,height", "-of", "json", v]))["streams"][0]
n, d = map(int, o["r_frame_rate"].split("/")); fps = n / d
vf = []
if rec:
    vf.append(f"crop=iw*{rec[2]}:ih*{rec[3]}:iw*{rec[0]}:ih*{rec[1]}")
vf.append(f"select='not(mod(n\\,{paso}))'")
vf.append(f"scale={ancho}:-2")
with tempfile.TemporaryDirectory() as td:
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t0}", "-i", v, "-t", f"{t1 - t0}",
                    "-vf", ",".join(vf), "-fps_mode", "passthrough", f"{td}/%04d.png"], check=True)
    fr = sorted(Path(td).glob("*.png"))
    if not fr:
        sys.exit("sin cuadros")
    w, h = Image.open(fr[0]).size
    cols = min(len(fr), max(1, 2400 // (w + 2)))
    filas = (len(fr) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * (w + 2), filas * (h + 2)), "black")
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 15)
    for i, f in enumerate(fr):
        im = Image.open(f).convert("RGB")
        t = t0 + i * paso / fps
        dr = ImageDraw.Draw(im)
        dr.rectangle([0, 0, 92, 18], fill="yellow")
        dr.text((2, 1), f"{t:6.3f} f{round(t * fps)}", fill="black", font=font)
        hoja.paste(im, ((i % cols) * (w + 2), (i // cols) * (h + 2)))
    hoja.save(out, quality=85)
    print(f"{len(fr)} cuadros, {fps:.2f} fps -> {out}")
