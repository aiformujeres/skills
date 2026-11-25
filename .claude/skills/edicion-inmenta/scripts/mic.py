"""Paso 4: máscara del micrófono y su brazo (fijos, en trípode). Instancias de Vision (todo lo que está en primer plano)
menos la silueta de la persona en 6 cuadros repartidos; la mediana deja lo que está siempre (el micrófono) y saca lo
que aparece a veces (un brazo, una mano). El mínimo no sirve: en algunos cuadros la silueta se come el micrófono (en el
06, 2 de 6). Contra la máscara hecha a mano en el 06: coincide 92 %, cubre 99 %. Deja ia/mic_fijo.png (1080 x NH) e ia/mic_fijo_visto.jpg (en rojo sobre el cuadro) para
mirarlo. Sin micrófono a la vista no hace falta: persona_real.py y tramos.py lo toman vacío.
source "$T/config.sh" && python mic.py [cuadros, ej. 100,300,500]"""
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
from comun import T, N, PUBLIC

AQUI = os.path.dirname(os.path.abspath(__file__))
cuadros = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [int(N * f) for f in (0.1, 0.25, 0.4, 0.55, 0.7, 0.9)]
R = []
for n in cuadros:
    im = PUBLIC / f"nat/{n + 1:04d}.jpg"
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["swift", os.path.join(AQUI, "instancias.swift"), str(im), d], check=True, capture_output=True)
        todas = cv2.imread(os.path.join(d, "todas.png"), 0).astype(np.float32)
    sil = cv2.imread(str(T / f"trabajo/mascaras/{n + 1:04d}.png"), 0).astype(np.float32)
    R.append(np.clip(todas - sil, 0, 255))
m = cv2.morphologyEx(np.median(R, 0).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
k, et, st, _ = cv2.connectedComponentsWithStats((m > 128).astype(np.uint8))
for i in range(1, k):
    if st[i, cv2.CC_STAT_AREA] < 3000: m[et == i] = 0
cv2.imwrite(str(T / "ia/mic_fijo.png"), m)
v = cv2.imread(str(PUBLIC / f"nat/{cuadros[len(cuadros) // 2] + 1:04d}.jpg")).astype(np.float32)
a = (m.astype(np.float32) / 255)[..., None] * 0.6
cv2.imwrite(str(T / "ia/mic_fijo_visto.jpg"), (v * (1 - a) + np.array([0, 0, 255], np.float32) * a).astype(np.uint8))
print(f"micrófono: {(m > 128).sum()} px en ia/mic_fijo.png (mirar ia/mic_fijo_visto.jpg: solo el micrófono y su brazo)")
