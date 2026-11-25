#!/usr/bin/env python3
"""Feedback de Leandro (Premiere Heras, 29/09): "el efecto whoosh suena más fuerte que la persona, no se entiende lo que
dice". Para cada efecto del video entero v2: su nivel (RMS 120 ms en su pico) contra la voz en la misma ventana."""
import json
from pathlib import Path
import numpy as np, soundfile as sf

V4 = Path(__file__).resolve().parents[2]
SR = 48000
pre, _ = sf.read(V4 / "mezcla_v4_pre.wav", dtype="float32")
mus, _ = sf.read(V4 / "solo_musica_v4.wav", dtype="float32")
voz, _ = sf.read(Path.home() / "Downloads/Prueba tiempos de corte - anuncio 06 2026-09-29/tmp/voz.wav", dtype="float32")
n = len(pre); d = int(0.05 * SR)
voz = np.pad(voz, ((0, max(0, n - len(voz))), (0, 0)))[:n]
voz = np.concatenate([np.zeros((d, 2), np.float32), voz[:-d]])
efx = pre - voz - mus
sfx = json.load(open(V4 / "sonido_v4.json"))
w = int(0.12 * SR)
def db(x): return 10 * np.log10(np.mean(x ** 2) + 1e-12)
filas = []
for e in sfx:
    i = int(e["t"] * SR)
    seg = efx[i:i + int(0.6 * SR)]
    if len(seg) < w: continue
    # ventana de 120 ms más fuerte del efecto
    best, bi = -999, i
    for j in range(0, len(seg) - w, w // 4):
        v = db(seg[j:j + w])
        if v > best: best, bi = v, i + j
    vv = db(voz[bi:bi + w])
    filas.append((e["t"], e["archivo"], e.get("cat"), round(best, 1), round(vv, 1), round(best - vv, 1)))
habla = [f for f in filas if f[4] > -40]
sobre = [f for f in habla if f[5] > -3]
print(f"efectos: {len(filas)} | suenan mientras habla: {len(habla)} | a menos de 3 dB de la voz o por encima: {len(sobre)}")
for f in sorted(sobre, key=lambda f: -f[5]):
    print(f"  {f[0]:6.2f} {f[1]:<16} {f[2]:<7} efecto {f[3]:6.1f} dB | voz {f[4]:6.1f} dB | efecto - voz {f[5]:+.1f}")
import collections
print("\nreparto por categoría:", collections.Counter(f[2] for f in filas))
print("por archivo:", collections.Counter(f[1] for f in filas).most_common(8))
print(f"efectos por segundo: {len(filas)/50.2:.2f}")
