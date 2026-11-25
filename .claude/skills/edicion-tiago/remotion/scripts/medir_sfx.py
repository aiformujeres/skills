#!/usr/bin/env python3
"""Mide una vez cada efecto de public/sfx y la voz, con la cuenta de kit/chequeo/chequeo.py (mono de ffmpeg, 48 kHz):
- sfx: pico_s (máximo de la envolvente de 10 ms: donde pega), nivel_db (la mayor ventana de 0,1 s, normalizado a pico
  0 dBFS) y pico_db (pico del archivo tal cual, para Studio).
- voz: nivel_db = mediana de las ventanas de 0,4 s con voz (más fuertes que el percentil 90 - 15 dB).
Deja src/sonido_medidas.json (lo usan exportar.ts, sonido.tsx y la mezcla). Correrlo al sumar un sfx o cambiar la voz.
uso: ~/.local/share/demucs-venv/bin/python scripts/medir_sfx.py"""
import json, math, subprocess
from pathlib import Path
import numpy as np

P = Path(__file__).resolve().parent.parent
SR = 48000


def mono(p):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)


def rms_db(x):
    return 20 * math.log10(float(np.sqrt(np.mean(x ** 2))) + 1e-9)


def ventanas(x, w=0.4, hop=0.1):
    k, h = int(w * SR), int(hop * SR)
    return np.array([rms_db(x[i:i + k]) for i in range(0, max(1, len(x) - k), h)])


out = {"nota": "medir_sfx.py (cuenta de chequeo.py)", "sfx": {}}
v = ventanas(mono(P / "public/base24/voz.wav"))
out["voz_db"] = round(float(np.median(v[v > np.percentile(v, 90) - 15])), 2)
for f in sorted((P / "public/sfx").glob("*.mp3")):
    s = mono(f)
    pk = np.abs(s).max() + 1e-9
    n = s / pk
    env = np.sqrt(np.convolve(n ** 2, np.ones(480) / 480, "same"))
    out["sfx"][f.stem] = dict(pico_s=round(float(np.argmax(env)) / SR, 4), nivel_db=round(float(ventanas(n, 0.1, 0.02).max()), 2),
                              pico_db=round(20 * math.log10(pk), 2), dura_s=round(len(s) / SR, 3))
json.dump(out, open(P / "src/sonido_medidas.json", "w"), indent=1, ensure_ascii=False)
print(f"voz {out['voz_db']} dBFS; " + ", ".join(f"{k} pico {d['pico_s']} s nivel {d['nivel_db']}" for k, d in out["sfx"].items()))
