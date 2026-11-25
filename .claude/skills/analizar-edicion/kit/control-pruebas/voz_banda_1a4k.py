#!/usr/bin/env python3
"""Paso 7: cuánto pisa la música la banda donde se entiende la voz (1-4 kHz) mientras él habla, y el carácter de la
música (dónde tiene la energía, cuántos ataques por segundo). Escribe _trabajo/banda_voz.json."""
import json
import numpy as np
from scipy.signal import butter, sosfilt
from kit_audio import *


def banda(x, fs, a, b):
    return sosfilt(butter(4, [a, b], "bandpass", fs=fs, output="sos"), x.mean(1))


def medir(nom, v, m, fs, desde=0.0):
    i0 = int(desde * fs)
    v, m = v[i0:], m[i0:]
    vb, mb = banda(v, fs, 1000, 4000), banda(m, fs, 1000, 4000)
    rv, rm = rms_db(vb, fs, 0.1), rms_db(mb, fs, 0.1)
    rvt = rms_db(v, fs, 0.1)
    habla = rvt > np.percentile(rvt, 95) - 15
    tot = rms_db(m, fs, 0.1)
    graves = rms_db(sosfilt(butter(4, 200, "lowpass", fs=fs, output="sos"), m.mean(1)), fs, 0.1)
    medios = rms_db(banda(m, fs, 300, 4000), fs, 0.1)
    # ataques por segundo de la música (flujo de energía en 10 ms, picos 6 dB sobre la mediana local)
    e = rms_db(m, fs, 0.01)
    d = np.maximum(np.diff(e), 0)
    from scipy.signal import find_peaks
    pk, _ = find_peaks(d, height=4, distance=8)
    act = (e > np.median(e) - 20)
    r = {"nom": nom, "voz_sobre_musica_1_4k_habla_db": round(float(np.median(rv[habla] - rm[habla])), 1),
         "graves_menos_total_db": round(float(np.median(graves - tot)), 1),
         "medios_menos_total_db": round(float(np.median(medios - tot)), 1),
         "ataques_por_s": round(len(pk) / (act.sum() / 100), 1)}
    return r


res = []
v, m, e, fs = nuestro()
res.append(medir("nuestro v2 (música sola)", v, m, fs, 1.5))
res.append(medir("nuestro v2 (música+efectos)", v, m + e, fs, 1.5))
v, m, e, fs = heras()
res.append(medir("Heras aprobado (música sola)", v, m, fs, 8.2))
for i in IDS:
    v, acc, fs = john(i)
    res.append(medir("John " + CORTO[i] + " (música+efectos)", v, acc, fs))
json.dump(res, open(T / "banda_voz.json", "w"), indent=1, ensure_ascii=False)
for r in res:
    print(r)
