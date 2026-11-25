#!/usr/bin/env python3
"""Paso 2 del corte (después de cortar.py de edicion-mateo): cierra las pausas largas y acelera la voz (VEL de config.py).
Gabriel: 4,15 palabras/s y 0 pausas >= 350 ms.
~/.local/share/demucs-venv/bin/python pausas.py [--min-pausa 0.25] [--union 0.085]
Lee tmp/piezas.json ([inicio en la línea, desde, hasta] en tiempo de cámara), tmp/palabras_linea.json y la VOZ (con
DESFASE). Cada pausa de voz (bajo -45 dB) de más de MIN_PAUSA se achica a ~UNION s cortando SOLO adentro del tramo
limpio (bajo -58 dB) con 45 ms limpios de cada lado (no corta respiraciones ni colas); menos de 100 ms no vale un corte.
Después la voz va con atempo VEL (mismo tono); el video lo acelera render.py (tiempo de línea = T * VEL).
Salidas (comun.py): tmp/piezas_g.json ([inicio en la línea SIN acelerar, desde, hasta]), tmp/piezas_final.json
([inicio en el video final, desde, hasta]: para chequear_cortes.py), tmp/palabras_g.json (tiempos FINALES, ya
acelerados; índice = posición en la lista: lo usan plan.py y frases.tsv), tmp/voz_g.wav (48 kHz) y
tmp/palabras_g.txt ("índice  t  pieza  palabra", para escribir el plan)."""
import json, subprocess, sys
import numpy as np

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
from scipy.ndimage import median_filter
from comun import AQUI, VOZ, DESFASE, VEL, PIEZAS, PIEZAS_FINAL, PALABRAS, VOZ_CORTADA, TMP


def arg(n, d):
    return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d


MIN_PAUSA, UNION = arg("--min-pausa", 0.25), arg("--union", 0.085)
VOZ_DB, LIMPIO_DB, MARGEN, MARGEN_ATAQUE = -45, -58, 0.045, 0.045
SR = 48000

piezas = json.load(open(TMP / "piezas.json"))
pal = json.load(open(TMP / "palabras_linea.json"))
aud = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(VOZ), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le",
                      "-"], capture_output=True, check=True).stdout
x = np.frombuffer(aud, np.float32)
HOP = SR // 200
env = np.sqrt(np.convolve(x.astype(np.float64) ** 2, np.ones(HOP * 2) / (HOP * 2), "same")[::HOP] + 1e-12)
db = 20 * np.log10(env)
L = piezas[-1][0] + piezas[-1][2] - piezas[-1][1]


def db_en(t):
    """dB de la voz en el tiempo de línea t (sin acelerar)"""
    p = next(p for p in reversed(piezas) if p[0] <= t + 1e-9)
    k = int(round((p[1] + t - p[0] + DESFASE) * 200))
    return db[min(max(k, 0), len(db) - 1)]


grilla = np.arange(0, L, 0.005)
d = np.array([db_en(t) for t in grilla])
dl = median_filter(d, 7)                 # para "limpio" se ignoran chasquidos de <= 15 ms (se van con el tramo quitado)
voz = d >= VOZ_DB
quitar, j = [], 0
while j < len(d):
    if voz[j]:
        j += 1; continue
    k = j
    while k < len(d) and not voz[k]:
        k += 1
    largo = (k - j) / 200
    if largo > MIN_PAUSA and j > 0 and k < len(d):
        mejor, m = (0, 0), j
        while m < k:
            if dl[m] < LIMPIO_DB:
                n = m
                while n < k and dl[n] < LIMPIO_DB:
                    n += 1
                if n - m > mejor[1] - mejor[0]:
                    mejor = (m, n)
                m = n
            else:
                m += 1
        c0, c1 = mejor[0] / 200 + MARGEN, mejor[1] / 200 - MARGEN_ATAQUE
        q = min(largo - UNION, c1 - c0)
        if q >= 0.10:
            mid = (c0 + c1) / 2
            r0 = max(c0, min(mid - q / 2, c1 - q)); quitar.append((r0, r0 + q))
            print(f"pausa {j/200:6.2f}-{k/200:6.2f} ({largo*1000:.0f} ms) -> quito {q*1000:.0f} ms, queda {(largo-q)*1000:.0f} ms")
        else:
            print(f"pausa {j/200:6.2f}-{k/200:6.2f} ({largo*1000:.0f} ms) sin tramo limpio: queda (si pasa 350 ms, mirar)")
    j = k

nuevas = []
for (l, a, b) in piezas:
    trozos = [(l, l + b - a)]
    for (r0, r1) in quitar:
        trozos = [t for (p, q) in trozos for t in ([(p, q)] if q <= r0 or p >= r1 else [(p, r0), (r1, q)])]
    nuevas += [(p, a + p - l, a + q - l) for (p, q) in trozos if q - p > 0.01]
P2, L2 = [], 0.0
for (p, a, b) in nuevas:
    P2.append([round(L2, 4), round(a, 4), round(b, 4)]); L2 += b - a


def a_nueva(t):
    return t - sum(min(r1, max(t, r0)) - r0 for (r0, r1) in quitar if t > r0)


pal2 = [{"i": w["i"], "w": w["w"], "t": round(a_nueva(w["t"]) / VEL, 3), "f": round(a_nueva(w["f"]) / VEL, 3)} for w in pal]
json.dump(P2, open(PIEZAS, "w"))
json.dump([[round(l / VEL, 4), a, b] for (l, a, b) in P2], open(PIEZAS_FINAL, "w"))
json.dump(pal2, open(PALABRAS, "w"), ensure_ascii=False)
primera = {}                             # pieza -> su primera palabra (ahí cae el corte: buen lugar para cambiar imagen)
for k, p in enumerate(P2):
    n = next((n for n, w in enumerate(pal2) if w["t"] >= p[0] / VEL - 0.1), None)
    if n is not None:
        primera.setdefault(n, k)
with open(TMP / "palabras_g.txt", "w") as f:
    f.write("# índice  t (s, final)  pieza  palabra   ('<- corte' = primera palabra de una pieza)\n")
    for n, w in enumerate(pal2):
        k = max(i for i, p in enumerate(P2) if p[0] / VEL <= w["t"] + 0.1)
        f.write(f"{n:4d} {w['t']:7.2f}  pieza {k:3d}  {w['w']}{'  <- corte' if n in primera else ''}\n")
partes = []
for (_, a, b) in P2:
    s = x[int(round((a + DESFASE) * SR)):int(round((b + DESFASE) * SR))].copy()
    fd = min(int(0.008 * SR), len(s) // 2)
    s[:fd] *= np.linspace(0, 1, fd); s[len(s) - fd:] *= np.linspace(1, 0, fd)
    partes.append(s)
v = np.concatenate(partes).astype(np.float32)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                "-af", f"atempo={VEL}", "-c:a", "pcm_s16le", str(VOZ_CORTADA)], input=v.tobytes(), check=True)
dur = L2 / VEL
print(f"{len(P2)} piezas, línea {L2:.2f} s -> {dur:.2f} s a {VEL}x; {len(pal2)} palabras, {len(pal2) / dur:.2f} pal/s "
      f"(Gabriel 4,15; 3,4-4,7)")
print("->", PIEZAS.name, PIEZAS_FINAL.name, PALABRAS.name, VOZ_CORTADA.name, "palabras_g.txt")
