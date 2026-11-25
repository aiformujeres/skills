#!/usr/bin/env python3
"""Paso 5: efectos medidos con la MISMA regla en lo nuestro y en John (detector del kit sobre música+efectos):
- efectos por minuto y por tipo, nivel contra la voz por tipo
- qué parte de los cortes lleva un sonido dentro de ±2 cuadros
- variedad: huella de cada efecto (espectro de 250 ms menos la cama de antes) y cuántos pares seguidos suenan iguales
Además, lo nuestro "de verdad" (efectos.json): cuántos pares suenan iguales con la huella del archivo limpio.
Escribe _trabajo/sfx_comparado.json y sfx_comparado.txt."""
import json
from collections import Counter
import numpy as np
from kit_audio import *

FPS = 24


def huella_seg(acc, fs, t):
    y = acc.mean(1)
    a, b = int(t * fs), int((t + 0.25) * fs)
    c = int((t - 0.3) * fs)
    if c < 0 or b > len(y):
        return None
    def esp(z):
        S = np.abs(np.fft.rfft(z * np.hanning(len(z)))) ** 2
        f = np.fft.rfftfreq(len(z), 1 / fs)
        bordes = np.geomspace(60, 14000, 25)
        return np.array([S[(f >= lo) & (f < hi)].mean() for lo, hi in zip(bordes[:-1], bordes[1:])]) + 1e-12
    ev, cama = esp(y[a:b]), esp(y[c:c + (b - a)])
    d = 10 * np.log10(np.maximum(ev - cama, ev * 1e-3))
    return d - d.mean()


def iguales(hs, umbral=0.95):
    """pares seguidos (en el orden del video) con huella casi igual."""
    n = sum(1 for a, b in zip(hs, hs[1:]) if a is not None and b is not None and np.corrcoef(a, b)[0, 1] > umbral)
    return n, max(1, len(hs) - 1)


def resumen(nom, ev, dur, cortes, acc, fs):
    c = Counter(e["tipo"] for e in ev)
    r = {"nom": nom, "dur": round(dur, 1), "por_min": round(len(ev) / dur * 60), "tipos_por_min":
         {k: round(v / dur * 60, 1) for k, v in c.most_common()},
         "vs_voz_mediana": {k: round(float(np.median([e["vs_voz_db"] for e in ev if e["tipo"] == k])), 1) for k in c}}
    ts = np.array([e["t"] for e in ev])
    con = [bool(len(ts) and np.min(np.abs(ts - x)) <= 2 / FPS) for x in cortes]
    r["cortes"] = len(cortes)
    r["cortes_con_sonido_%"] = round(100 * np.mean(con)) if cortes else None
    fuertes = [e for e in ev if e["sobre_cama_db"] >= 10 and e["tipo"] != "click/tick"]
    hs = [huella_seg(acc, fs, e["t"]) for e in fuertes]
    n, tot = iguales(hs)
    r["fuertes"] = len(fuertes)
    r["fuertes_seguidos_iguales"] = f"{n} de {tot}"
    cl = [huella_seg(acc, fs, e["t"]) for e in ev if e["tipo"] == "click/tick"]
    n2, tot2 = iguales(cl)
    r["clicks_seguidos_iguales"] = f"{n2} de {tot2}"
    return r


res = []
v, m, e, fs = nuestro()
acc = m + e
k = detectar_sfx(v, acc, fs)
cortes = [c["t"] for c in json.load(open(T / "cortes_mp4.json"))[0]]
res.append(resumen("nuestro v2", k["eventos"], len(v) / fs, cortes, acc, fs))
json.dump(k["eventos"], open(T / "sfx_kit_nuestro.json", "w"), indent=0)
v, m, e, fs = heras()
k = detectar_sfx(v, m + e, fs)
res.append(resumen("Heras aprobado", k["eventos"], len(v) / fs, [], m + e, fs))
for i in IDS:
    v, acc, fs = john(i)
    med = json.load(open(JOHN / "_analisis/medidas" / i / "medidas.json"))
    res.append(resumen("John " + CORTO[i], med["sonido"]["eventos_sfx"], med["dur"],
                       [c["t"] for c in med["imagen"]["cortes"]], acc, fs))

# lo nuestro de verdad: huella del archivo limpio
ef = json.load(open(T / "efectos.json"))
H = [np.array(x["huella"]) for x in ef]
pares, cerca = [], []
for a in range(len(ef)):
    for b in range(a + 1, len(ef)):
        s1 = np.corrcoef(H[a][:32], H[b][:32])[0, 1]
        s2 = np.corrcoef(H[a][32:], H[b][32:])[0, 1]
        if s1 > 0.97 and s2 > 0.9:
            pares.append((ef[a]["t"], ef[b]["t"], ef[a]["archivo"], ef[b]["archivo"]))
            if ef[b]["t"] - ef[a]["t"] < 8:
                cerca.append((ef[a]["t"], ef[b]["t"], ef[a]["archivo"], ef[b]["archivo"]))
grupos = Counter()
for x in ef:
    grupos[x["archivo"]] += 1
verdad = {"efectos": len(ef), "pares_que_suenan_iguales": len(pares), "de_esos_a_menos_de_8_s": cerca,
          "por_archivo": grupos.most_common()}
json.dump({"comparado": res, "nuestro_archivos": verdad}, open(T / "sfx_comparado.json", "w"), indent=1, ensure_ascii=False)
for r in res:
    print(r)
print(verdad)
