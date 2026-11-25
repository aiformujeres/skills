#!/usr/bin/env python3
"""Cortes que ya trae el crudo: un cuadro que cambia mucho mas que sus vecinos (pico aislado de diferencia).
Lee con ffmpeg a 160x90 en gris (sirve para videos largos). Modulo (detectar) y CLI.
uso: python saltos.py <video> <t0> <t1> [min_dif=4] [veces=2.0]   -> segundos del crudo con salto (cuadro nuevo)"""
import json, math, subprocess, sys
from fractions import Fraction
import numpy as np


def detectar(video, t0, t1, min_dif=4.0, veces=2.0):
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                               "stream=r_frame_rate", "-of", "json", video]))
    fps = Fraction(info["streams"][0]["r_frame_rate"])
    k0 = math.ceil(t0 * fps - 1e-6)
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{float(k0 / fps):.4f}", "-i", video,
                          "-t", f"{t1 - float(k0 / fps):.4f}", "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE)
    n = 160 * 90; prev = None; d = []; k = k0
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        g = np.frombuffer(b, np.uint8).astype(np.float32)
        if prev is not None:
            d.append((float(k / fps), float(np.abs(g - prev).mean())))
        prev = g; k += 1
    p.wait()
    return [(t, x) for i, (t, x) in enumerate(d[1:-1], 1)
            if x > min_dif and x > veces * max(d[i - 1][1], d[i + 1][1])]


if __name__ == "__main__":
    v, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    mn = float(sys.argv[4]) if len(sys.argv) > 4 else 4.0
    ve = float(sys.argv[5]) if len(sys.argv) > 5 else 2.0
    for t, x in detectar(v, t0, t1, mn, ve):
        print(f"{t:8.3f}  dif {x:5.1f}")
