#!/usr/bin/env python3
"""Mapa de movimiento del crudo: diferencia entre cuadros en celdas de 20 px (54x96 para 1080x1920), por cuadro.
Deja tmp/mov.npy (cuadros x H/20 x W/20, float16): render.py elige el lado de las fotos de abajo sin tapar las manos.
~/.local/share/demucs-venv/bin/python movimiento.py   (una vez por crudo; no depende de los cortes)"""
import subprocess, sys
import numpy as np

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
from comun import AQUI, CRUDO, W, H

cw, ch = W // 20, H // 20
p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(CRUDO), "-vf", f"scale={cw}:{ch}",
                      "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
prev, out = None, []
while True:
    b = p.stdout.read(cw * ch)
    if len(b) < cw * ch: break
    f = np.frombuffer(b, np.uint8).reshape(ch, cw).astype(np.int16)
    out.append(np.zeros((ch, cw), np.float16) if prev is None else np.abs(f - prev).astype(np.float16))
    prev = f
np.save(AQUI / "tmp/mov.npy", np.stack(out)); print(len(out), "cuadros")
