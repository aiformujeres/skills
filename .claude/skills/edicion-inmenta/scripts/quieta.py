"""Control: cara repetida en la salida compuesta (antes de la cámara). Caja de cara fija (mediana de caras_nat.json
llevada a la salida); diferencia con el cuadro anterior relativa a la mediana de sus vecinos: quieta si < 35 %.
Sin cruzar cortes. El 06: el crudo directo daba ~20 % de cuadros quietos (1 de cada 5 repetido); la v7/v8, 0-2 %.
source "$T/config.sh" && python quieta.py [carpeta en remotion/public, por defecto cuadros] ..."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
from comun import T, N, S, OX, OY, PUBLIC, mapa

CORTES = set(mapa()["cortes"])
CN = json.load(open(T / "trabajo/caras_nat.json"))
x, y, w, h = np.median(np.array(list(CN.values())), 0)
x, y, w, h = int(OX + S * x), int(OY + S * y), int(S * w), int(S * h)

def difs(d):
    prev = None; out = []
    for i in range(N):
        g = cv2.imread(str(PUBLIC / d / f"{i + 1:04d}.jpg"), 0)
        c = cv2.resize(g[y:y + h, x:x + w], (96, 96), interpolation=cv2.INTER_AREA).astype(np.float32)
        out.append(np.abs(c - prev).mean() if prev is not None and i not in CORTES else np.nan); prev = c
    return np.array(out)

def rel(v):
    out = []
    for i in range(len(v)):
        if np.isnan(v[i]): continue
        vec = [v[j] for j in range(max(0, i - 3), min(len(v), i + 4)) if j != i and not np.isnan(v[j])]
        out.append(v[i] / max(np.median(vec), 1e-3))
    return np.array(out)

for d in sys.argv[1:] or ["cuadros"]:
    r = rel(difs(d)); print(d, "cara quieta:", int((r < 0.35).sum()), "cuadros", round((r < 0.35).mean() * 100, 1), "%")
