#!/usr/bin/env python3
"""Espectrograma de un tramo para "ver" los sonidos: voz arriba, musica+efectos abajo, palabras y SFX marcados.

Uso:  python espectro.py <carpeta_medidas_del_video> <t0> <t1> <salida.png>
  <carpeta_medidas_del_video> = _analisis/medidas/<stem>  (tiene stems/ y medidas.json)
Lectura rapida:
  whoosh  = mancha de ruido ancha (todas las frecuencias) de 0,1-0,8 s, a veces con barrido
  riser   = energia que sube de a poco (y a menudo de tono) hasta un golpe
  golpe/boom = linea vertical fuerte con mucha energia abajo (<200 Hz)
  click/tick/tecla = linea vertical finita arriba (>3 kHz), muy corta
  pop/ding/campana = rayas horizontales (tono) que se apagan
  musica  = patron repetido (golpes de bombo abajo cada ~0,5 s, notas horizontales)
"""
import json, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import soundfile as sf

d, t0, t1, out = Path(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
st = d / "stems"
def carga(n):
    a, sr = sf.read(st / f"{n}.wav")
    a = a.mean(1) if a.ndim == 2 else a
    return a[int(t0 * sr): int(t1 * sr)], sr
voz, sr = carga("vocals")
acc = sum(carga(n)[0] for n in ("drums", "bass", "other"))
fig, ax = plt.subplots(3, 1, figsize=(max(8, (t1 - t0) * 2.2), 7.5), sharex=True,
                       gridspec_kw={"height_ratios": [1, 2.2, 0.8]})
kw = dict(NFFT=1024, Fs=sr, noverlap=768, cmap="magma", vmin=-120, vmax=-20)
ax[0].specgram(voz + 1e-9, **kw); ax[0].set_ylim(0, 8000); ax[0].set_ylabel("VOZ Hz")
ax[1].specgram(acc + 1e-9, **kw); ax[1].set_ylim(0, 16000); ax[1].set_ylabel("MUSICA+SFX Hz")
t = np.arange(len(acc)) / sr
hop = sr // 100
def env(x):
    n = len(x) // hop
    return 20 * np.log10(np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-6)
ax[2].plot(np.arange(len(voz) // hop) / 100, env(voz), label="voz dB", lw=0.8)
ax[2].plot(np.arange(len(acc) // hop) / 100, env(acc), label="musica+sfx dB", lw=0.8)
ax[2].set_ylim(-70, 0); ax[2].legend(loc="upper right", fontsize=7)
for a in ax:
    a.set_xlim(0, t1 - t0)
pal = d.parent.parent / "palabras" / f"{d.name}.json"
if pal.exists():
    for w in json.loads(pal.read_text())["words"]:
        if t0 <= w["start"] <= t1:
            ax[0].text(w["start"] - t0, 7200, w["word"].strip(), color="white", fontsize=7, rotation=90, va="top")
med = json.loads((d / "medidas.json").read_text())
for e in med.get("sonido", {}).get("eventos_sfx", []):
    if t0 <= e["t"] <= t1:
        ax[1].axvline(e["t"] - t0, color="cyan", lw=0.6, alpha=0.7)
        ax[1].text(e["t"] - t0, 15000, e["tipo"].split(" ")[0], color="cyan", fontsize=6, rotation=90, va="top")
for c in med["imagen"]["cortes"]:
    if t0 <= c["t"] <= t1:
        for a in ax:
            a.axvline(c["t"] - t0, color="lime", lw=0.8, ls="--")
ticks = np.arange(0, t1 - t0 + 1e-6, 0.5 if t1 - t0 <= 12 else 1)
ax[2].set_xticks(ticks); ax[2].set_xticklabels([f"{x + t0:.1f}" for x in ticks], fontsize=7)
ax[2].set_xlabel("segundos del video (verde = corte de imagen, celeste = SFX detectado)")
plt.tight_layout(); plt.savefig(out, dpi=90)
print(out)
