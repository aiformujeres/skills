#!/usr/bin/env python3
"""Hoja 24 vs 48 cps del mismo momento: fila de arriba = t24 (cada cuadro repetido 2 veces, lo que se ve cada 1/48 s),
fila de abajo = t48. Uso: python comparar.py <local_desde> <local_hasta> <salida.jpg>  (cuadros locales de la tecnica)"""
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
W = 2250 // (2 * (b - a + 1)); H = int(W * 16 / 9)
def fr(v):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)
t24, t48 = fr("t24.mp4"), fr("t48.mp4")
fila1 = [(t24[f - 14], f"24 f{f}") for f in range(a, b + 1) for _ in (0, 1)]
fila2 = [(t48[2 * f - 28 + k], f"48 f{f}{'.5' if k else ''}") for f in range(a, b + 1) for k in (0, 1)]
hoja = Image.new("RGB", (len(fila1) * (W + 2), 2 * (H + 2)), "black"); d = ImageDraw.Draw(hoja)
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 13)
for r, fila in enumerate((fila1, fila2)):
    for i, (im, t) in enumerate(fila):
        hoja.paste(Image.fromarray(im), (i * (W + 2), r * (H + 2)))
        d.rectangle([i * (W + 2), r * (H + 2), i * (W + 2) + 62, r * (H + 2) + 15], fill="yellow"); d.text((i * (W + 2) + 2, r * (H + 2)), t, fill="black", font=font)
hoja.save(out, quality=85); print(out, hoja.size)
