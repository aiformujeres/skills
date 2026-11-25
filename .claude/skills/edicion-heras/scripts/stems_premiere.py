#!/usr/bin/env python3
"""4 pistas de audio completas para Premiere (voz, musica A, musica B, efectos), alineadas con la secuencia
(la entrada con IA dura 1,2 s y va antes). uso: python stems_premiere.py <carpeta_media>"""
import os, sys
from pathlib import Path
import numpy as np, soundfile as sf
import heras as Hh

SR, INTRO = Hh.SR, getattr(Hh.S, "INTRO_S", 1.2)
dest = Path(sys.argv[1])
ctx = Hh.preparar()
lin = ctx["lin"]
voz, _ = sf.read(Hh.TMP / "voz.wav", dtype="float32")
if INTRO:
    intro, sr_i = sf.read(Hh.TMP / "intro_a.wav", dtype="float32")
    if intro.ndim == 1: intro = np.stack([intro, intro], 1)
else:
    intro = np.zeros((0, 2), np.float32)
n = int((INTRO + lin.dur) * SR) + SR // 2
def pista(): return np.zeros((n, 2), np.float32)
res = {}
for version in ("A", "B"):
    os.environ["MUSICA"] = version
    plan = Hh.S.plan(ctx["at"], ctx["fin_bloque"], lin.dur)
    st = {}
    mix = Hh.mezclar(voz, lin, plan["sonido"], lin.dur, stems=st)
    g = 10 ** ((-14.0 - Hh.lufs_de(mix)) / 20)
    m = pista()
    for t0, seg, _ in st["musica"]:
        i = int((INTRO + t0) * SR); k = min(len(seg), n - i); m[i:i + k] += seg[:k] * g
    res[version] = (g, st, m)
g, st, _ = res["A"]
v = pista(); v[:len(intro)] += intro[:n]; i = int(INTRO * SR); v[i:i + len(voz)] += voz[:n - i] * g
e = pista()
for t0, x, _ in st["efectos"]:
    i = int((INTRO + t0) * SR); k = min(len(x), n - i); e[i:i + k] += x[:k] * g
for nombre, arr in (("pista_voz.wav", v), ("pista_musica_A.wav", res["A"][2]), ("pista_musica_B.wav", res["B"][2]), ("pista_efectos.wav", e)):
    sf.write(dest / nombre, np.clip(arr, -1, 1), SR); print(nombre, round(len(arr) / SR, 2))
