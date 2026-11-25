#!/usr/bin/env python3
"""Corte por palabras (estilo Mateo): las tomas elegidas en tomas.py (rangos de índices de palabras de
palabras/voz_large.json, Whisper large-v3 sobre VOZ), bordes afinados por energía y pausas internas de más de 0,30 s
recortadas (Mateo: ninguna pausa de 350 ms o más). Tiempo de VOZ = tiempo de la cámara + DESFASE (config.py).
~/.local/share/demucs-venv/bin/python cortar.py -> tmp/piezas.json ([inicio en la línea, desde, hasta] en tiempo de
CÁMARA), tmp/palabras_linea.json ([{i, w, t, f}]), tmp/voz.wav (voz cortada, 48 kHz), y lista el texto.
Después de cambiar cortes: correr mascaras.py antes del render (cuadros nuevos) y el control de cortes."""
import json, subprocess, sys
import numpy as np

from comun import AQUI, VOZ, DESFASE
from tomas import TOMAS, INICIO, FIN, MAX_PAUSA, SACAR, CORREGIR

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
W = json.load(open(AQUI / "palabras/voz_large.json"))["words"]

# tomas seguidas (j + 1 == i siguiente) son la misma toma: se juntan para que los bordes no se pisen
_t = []
for (i, j) in TOMAS:
    if _t and _t[-1][1] + 1 == i and _t[-1][1] not in FIN and i not in INICIO:   # con borde a mano, no se juntan
        _t[-1] = (_t[-1][0], j)
    else:
        _t.append((i, j))
TOMAS = _t
SR = 48000
aud = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(VOZ), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True).stdout
x = np.frombuffer(aud, np.float32)
HOP = SR // 200                                    # 5 ms
env = np.sqrt(np.convolve(x ** 2, np.ones(HOP * 4) / (HOP * 4), "same")[::HOP] + 1e-12)
db = 20 * np.log10(env)
piso = np.percentile(db, 10)
UMBRAL = piso + 14
print(f"piso {piso:.1f} dB, umbral {UMBRAL:.1f} dB")


def k(t): return int(round(t * 200))


def afinar(a, b, a_min=-1e9, b_max=1e9):
    """a, b en tiempo del audio aparte. Inicio: primera subida sobre el umbral cerca de a. Fin: última caída cerca de b.
    Nunca antes del fin de la palabra anterior ni después del inicio de la siguiente (las otras tomas se colaban)."""
    i0, i1 = k(max(a - 0.30, a_min)), k(a + 0.40)
    sobre = np.where(db[i0:i1] > UMBRAL)[0]
    a2 = (i0 + sobre[0]) / 200 - 0.05 if len(sobre) else a
    j0, j1 = k(b - 0.25), k(min(b + 0.35, b_max))
    sobre = np.where(db[j0:j1] > UMBRAL)[0]
    b2 = (j0 + sobre[-1]) / 200 + 0.07 if len(sobre) else b
    return max(a2, a_min), min(b2, b_max)


def partir(a, b, max_pausa=0.30, deja=0.06):
    """Saca los silencios internos de más de max_pausa (deja `deja` s de cada lado)."""
    i0, i1 = k(a), k(b)
    bajo = db[i0:i1] < UMBRAL
    trozos, ini, n = [], a, 0
    run_ini = None
    for j, s in enumerate(bajo):
        if s and run_ini is None:
            run_ini = j
        if (not s or j == len(bajo) - 1) and run_ini is not None:
            largo = (j - run_ini) / 200
            if largo > max_pausa and not (s and j == len(bajo) - 1):   # la cola del final (FIN a mano, "-tencia" suave) no es pausa
                t0, t1 = (i0 + run_ini) / 200 + deja, (i0 + j) / 200 - deja
                if t0 - ini > 0.05:
                    trozos.append((ini, t0))
                ini = t1
            run_ini = None
    trozos.append((ini, b))
    return [t for t in trozos if t[1] - t[0] >= 0.12]          # chasquidos sueltos de 60 ms fuera


piezas, linea, palabras = [], 0.0, []
for (i, j) in TOMAS:
    a, b = afinar(W[i]["start"], W[j]["end"], W[i - 1]["end"] if i else -1e9, W[j + 1]["start"] - 0.03 if j + 1 < len(W) else 1e9)
    if i in INICIO: a = INICIO[i] + DESFASE
    if j in FIN: b = FIN[j] + DESFASE
    trozos = partir(a, b, MAX_PAUSA.get(i, 0.30))
    for (s0, s1) in SACAR:
        s0, s1 = s0 + DESFASE, s1 + DESFASE
        trozos = [t for (p, q) in trozos for t in ([(p, q)] if q <= s0 or p >= s1 else [(p, s0), (s1, q)])]
        trozos = [(p, q) for (p, q) in trozos if q - p >= 0.12]
        # v4b: si partir() ya había sacado la pausa, el trozo siguiente arranca en s1 (no 60 ms después)
        trozos = [((s1 if s1 < p <= s1 + 0.06 else p), q) for (p, q) in trozos]
    # trozos sin ninguna palabra (respiración o ruido entre dos frases de la misma toma) afuera
    trozos = [(p, q) for (p, q) in trozos if any(W[n]["start"] < q - 0.05 and W[n]["end"] > p + 0.05 for n in range(i, j + 1))]
    base = []
    for (p, q) in trozos:
        base.append(linea)
        piezas.append([round(linea, 4), round(p - DESFASE, 4), round(q - DESFASE, 4)])
        linea += q - p
    # cada palabra de la toma va al trozo con el que más se solapa (Whisper adelanta el inicio de la primera palabra)
    for n in range(i, j + 1):
        if CORREGIR.get(n, "") is None:
            continue
        w = W[n]
        sol = [max(0, min(w["end"], q) - max(w["start"], p)) for (p, q) in trozos]
        m = int(np.argmax(sol)) if max(sol) > 0 else int(np.argmin([min(abs(w["start"] - q), abs(w["end"] - p)) for (p, q) in trozos]))
        p, q = trozos[m]
        t = base[m] + min(max(w["start"], p), q) - p
        f = base[m] + min(max(w["end"], p), q) - p
        if palabras and t < palabras[-1]["t"]:
            t = palabras[-1]["t"]
        palabras.append({"i": n, "w": CORREGIR.get(n, w["word"]), "t": round(t, 3), "f": round(max(f, t), 3)})
dur = linea
json.dump(piezas, open(AQUI / "tmp/piezas.json", "w"))
json.dump(palabras, open(AQUI / "tmp/palabras_linea.json", "w"), ensure_ascii=False)
# voz cortada con 8 ms de fundido en cada unión
partes = []
for (t0, a, b) in piezas:
    s = x[int((a + DESFASE) * SR):int((b + DESFASE) * SR)].copy()
    f = int(0.008 * SR)
    s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
    partes.append(s)
v = np.concatenate(partes)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le",
                str(AQUI / "tmp/voz.wav")], input=v.tobytes(), check=True)
print(f"{len(piezas)} piezas, {dur:.2f} s, {len(palabras)} palabras, {len(palabras)/dur:.2f} palabras/s")
print(" ".join(p["w"] for p in palabras))
