#!/usr/bin/env python3
"""Detecta eventos de imagen cuadro por cuadro (aparece/desaparece una tarjeta, cambia el subtitulo, salto de camara).
Uso: python eventos.py <video> <salida.json> [escala=4]
Lee el video a 1080/escala x 1920/escala, compara cada cuadro con el anterior y guarda, por cuadro,
la fraccion cambiada y las componentes conexas grandes (bbox en px de 1080x1920)."""
import sys, json, subprocess
import numpy as np
from scipy import ndimage as ndi

v, out = sys.argv[1], sys.argv[2]
esc = int(sys.argv[3]) if len(sys.argv) > 3 else 4
W, H = 1080 // esc, 1920 // esc
p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", v, "-vf", f"scale={W}:{H}:flags=area",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
n = W * H * 3
prev = None
res = []
i = 0
mini = []  # miniatura gris 1/2 de la escala para referencia posterior
while True:
    b = p.stdout.read(n)
    if len(b) < n:
        break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.int16)
    mini.append(f.mean(2).astype(np.uint8))
    if prev is not None:
        d = np.abs(f - prev).max(2)
        m = d > 40
        frac = float(m.mean())
        comps = []
        if frac > 0.002:
            m2 = ndi.binary_closing(m, iterations=2)
            lab, k = ndi.label(m2)
            if k:
                objs = ndi.find_objects(lab)
                areas = ndi.sum(m2, lab, range(1, k + 1))
                for j, sl in enumerate(objs):
                    a = float(areas[j])
                    if a < 60:
                        continue
                    y0, y1 = sl[0].start, sl[0].stop
                    x0, x1 = sl[1].start, sl[1].stop
                    fill = a / ((y1 - y0) * (x1 - x0))
                    comps.append({"bbox": [x0 * esc, y0 * esc, x1 * esc, y1 * esc], "area_pct": round(100 * a / (W * H), 2),
                                  "fill": round(fill, 2)})
        comps.sort(key=lambda c: -c["area_pct"])
        res.append({"f": i, "frac": round(100 * frac, 2), "comps": comps[:8]})
    prev = f
    i += 1
p.wait()
json.dump({"esc": esc, "W": W, "H": H, "n": i, "cuadros": res}, open(out, "w"))
import os
if os.environ.get("GUARDAR_MINI"):  # pesa 150-500 MB por video: solo si se pide
    np.save(out.replace(".json", "_mini.npy"), np.stack(mini))
print(i, "cuadros")
