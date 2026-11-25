# Desplazamiento global cuadro a cuadro por correlación de fase (px de pantalla de celular). Deja fase_<v>.npy
import cv2, numpy as np, glob
from lib import *
for v in "JN":
    fs = sorted(glob.glob(str(DIRS[v] / "*.jpg")))
    ws = 360 if v == "J" else 270
    k = (1440 / ws) * 0.75 if v == "J" else 1080 / ws
    prev = None; out = [np.nan]
    win = None
    for f in fs:
        g = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
        g = cv2.resize(g, (ws, int(round(g.shape[0] * ws / g.shape[1]))), interpolation=cv2.INTER_AREA).astype(np.float32)
        if win is None: win = cv2.createHanningWindow((g.shape[1], g.shape[0]), cv2.CV_32F)
        if prev is not None:
            (dx, dy), resp = cv2.phaseCorrelate(prev, g, win)
            out.append(np.hypot(dx, dy) * k if resp > 0.2 else np.nan)
        prev = g
    np.save(f"fase_{v}.npy", np.array(out))
    print(v, len(out))
