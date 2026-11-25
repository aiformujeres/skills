#!/usr/bin/env python3
"""Busca clics: saltos bruscos (segunda diferencia) relativos a la envolvente, en las uniones y en todo el audio.
Uso: python clics.py <audio> <t_union> [<t_union> ...]"""
import sys, subprocess, numpy as np
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32); sr = 48000
d = np.zeros_like(x); d[1:-1] = np.abs(np.diff(x, 2))
w = int(0.002 * sr); e = np.convolve(d, np.ones(w) / w, "same")
w2 = int(0.02 * sr); env = np.convolve(np.abs(x), np.ones(w2) / w2, "same") + 1e-4
r = e / env
print(f"mediana {np.median(r):.3f}  p99.9 {np.percentile(r, 99.9):.3f}")
for t in map(float, sys.argv[2:]):
    i = int(t * sr); s = slice(max(0, i - int(0.03 * sr)), i + int(0.03 * sr))
    print(f"union {t:.3f}: max {r[s].max():.3f}")
idx = np.argsort(r)[::-1]; vis = []
for k in idx:
    if all(abs(k - v) > sr * 0.1 for v in vis): vis.append(k)
    if len(vis) >= 6: break
print("picos:", [(round(v / sr, 3), round(float(r[v]), 2)) for v in vis])
