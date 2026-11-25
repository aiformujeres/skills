#!/usr/bin/env python3
"""Recorte de la persona (Vision, preciso) en cada cuadro de la cámara que usa el corte:
tmp/cuadros/<k>.jpg -> tmp/mascaras/<k>.png. Correrlo SIEMPRE después de cortar.py (si cambian los cortes hay cuadros
nuevos; sin su máscara, la foto de arriba taparía la cara y render.py frena).
~/.local/share/demucs-venv/bin/python mascaras.py              -> saca lo que falta (cuadros y máscaras)
~/.local/share/demucs-venv/bin/python mascaras.py --verificar  -> solo cuenta las máscaras que faltan (código 1 si falta alguna)"""
import subprocess, sys
import numpy as np
from PIL import Image

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
import linea as L
from comun import AQUI, CRUDO, W, H

d = AQUI / "tmp/cuadros"; d.mkdir(parents=True, exist_ok=True)
dm = AQUI / "tmp/mascaras"; dm.mkdir(parents=True, exist_ok=True)
necesarios = sorted({L.cuadro_camara(n) for n in range(L.N)})
if "--verificar" in sys.argv:
    faltan = [k for k in necesarios if not (dm / f"{k:05d}.png").exists()]
    print(len(necesarios), "cuadros,", len(faltan), "sin máscara", faltan[:20])
    sys.exit(1 if faltan else 0)
falta = set(k for k in necesarios if not (d / f"{k:05d}.jpg").exists())
print(len(necesarios), "cuadros,", len(falta), "por sacar")
if falta:
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(CRUDO), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    k, tam, ultimo = 0, W * H * 3, max(falta)
    while k <= ultimo:
        b = p.stdout.read(tam)
        if len(b) < tam:
            break
        if k in falta:
            Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3)).save(d / f"{k:05d}.jpg", quality=93)
        k += 1
    p.terminate()
# recorte_lote (binario arm64 de Vision; fuente recorte_lote.swift: swiftc -O recorte_lote.swift -o recorte_lote)
# hace todos los cuadros de la carpeta (los que ya tienen máscara también)
subprocess.run([str(AQUI / "recorte_lote"), str(d), str(dm), "preciso"],
               stdout=open(AQUI / "tmp/caras_todas.jsonl", "w"), check=True)
faltan = [k for k in necesarios if not (dm / f"{k:05d}.png").exists()]
print("ok" if not faltan else f"OJO: {len(faltan)} cuadros sin máscara {faltan[:20]}")


# Limpieza (16/10/26, Leandro v3): Vision a veces toma objetos sueltos del fondo como persona (la lámpara roja de la
# pared) y quedan ENCIMA de la foto de arriba. Se deja solo la persona: componentes conexos con umbral bajo (20/255,
# para agarrar también lo gris); se queda el más grande y los que tengan >= 10 % de su área; el resto a 0. El borde
# suave del pelo se conserva (la zona que se queda se dilata 6 px antes de multiplicar).
import cv2
_K = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))


def limpiar(ruta):
    m = cv2.imread(str(ruta), cv2.IMREAD_GRAYSCALE)
    n, lab, st, _ = cv2.connectedComponentsWithStats((m >= 20).astype(np.uint8), 8)
    if n <= 2:
        return 0
    areas = st[1:, cv2.CC_STAT_AREA]
    quedan = [i + 1 for i, a in enumerate(areas) if a >= 0.10 * areas.max()]
    keep = np.isin(lab, quedan).astype(np.uint8)
    keep = cv2.dilate(keep, _K)
    m2 = (m * keep).astype(np.uint8)
    cv2.imwrite(str(ruta), m2)
    return int((m > m2).sum())


sacados = [limpiar(dm / f"{k:05d}.png") for k in necesarios if (dm / f"{k:05d}.png").exists()]
print("limpieza (solo la persona):", sum(1 for s in sacados if s), "máscaras con algo de más sacado")
