"""Desfase voz contra boca, por correlación de cambios: python desfase2.py boca.txt audio [ventana_s]"""
import subprocess, sys
import numpy as np
from scipy.ndimage import median_filter, uniform_filter1d

FPS, SR = 30, 16000
boca = median_filter(np.array([float(l.split()[1]) for l in open(sys.argv[1])]), 3)
raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", sys.argv[2], "-map", "0:a:0", "-ac", "1", "-ar", str(SR),
                      "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32).astype(np.float64)
# envolvente cada 1 ms (rms de 30 ms), en raíz cúbica (sonoridad)
hop = SR // 1000
rms = np.sqrt(uniform_filter1d(a ** 2, int(0.03 * SR))[::hop]) ** (2 / 3)
ven = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
lags = np.arange(-300, 301, 5)
n = len(boca)
db = np.diff(boca)
def z(x): return (x - x.mean()) / (x.std() + 1e-12)
dur = n / FPS
t0 = 0.0
while t0 < dur - 3:
    i0, i1 = int(t0 * FPS), min(n - 1, int((t0 + ven) * FPS))
    cs = []
    for L in lags:
        idx = ((np.arange(i0, i1 + 1) / FPS) * 1000 + L).astype(int)
        if idx.min() < 0 or idx.max() >= len(rms): cs.append(np.nan); continue
        de = np.diff(rms[idx])
        cs.append(np.corrcoef(z(db[i0:i1]), z(de))[0, 1])
    cs = np.array(cs); j = np.nanargmax(cs)
    print(f"{t0:5.1f}-{min(dur, t0 + ven):5.1f} s   mejor L = {lags[j]:+4d} ms   (r {cs[j]:.2f}, r en L=0: {cs[len(lags)//2]:.2f})")
    t0 += ven
