#!/usr/bin/env python3
"""Música del video académico: tema nuevo (no usado), ducking con la voz y nivel fijo bajo la voz.
Cachetada la pone 8,7 LU bajo la voz y sin música en el primer segundo y pico (hook seco); Leandro manda
(preferencias.json: 12-16 LU, a 7-10 le pareció fuerte), así que va a 16 LU (con 12-15,5 el peor 10 % queda bajo 10 LU, LISTA_COMUN) y entra a 1,3 s.
Como Cachetada (4 de 9), la música se corta bajo las dos pantallas negras y vuelve con la frase siguiente (HUECOS)."""
import sys
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, str(Path.home() / "Claude-bases/musica-sin-copyright"))
import musica as M

AQUI = Path(__file__).resolve().parent
TEMA, DESDE, ENTRA, LU = "mixkit-hip-hop-01-737", 2.0, 1.3, 16.0
HUECOS = [(77.25, 79.82)]  # la pantalla negra de plan.py (sacate esa presión... punto); v4: resistencia ya no va en negro
if len(sys.argv) > 3: TEMA, DESDE, LU = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
voz = M.leer(AQUI / "voz.wav")
n = len(voz)
mus = M._estereo(M.leer(M.ruta(TEMA), desde=DESDE))
x = np.zeros((n, 2), np.float32)
i0 = int(ENTRA * M.SR)
x[i0:] = mus[: n - i0]
fi = int(0.25 * M.SR); x[i0:i0 + fi] *= np.linspace(0, 1, fi)[:, None]       # entra en 0,25 s
fo = int(1.2 * M.SR); x[-fo:] *= np.linspace(1, 0, fo)[:, None]               # sale en 1,2 s
x *= M.ducking(voz, n)[:, None]
x *= M.nivelar(voz, x, LU)
fc = int(0.08 * M.SR)
for a, b in HUECOS:  # fuera en 0,08 s, vuelve en 0,08 s
    ia, ib = int(a * M.SR), int(b * M.SR)
    x[ia:ib] *= 0
    x[ia - fc:ia] *= np.linspace(1, 0, fc)[:, None]
    x[ib:ib + fc] *= np.linspace(0, 1, fc)[:, None]
sf.write(AQUI / "musica_bus.wav", x, M.SR)
print(M.texto_medida(M.medir(voz, x)))
