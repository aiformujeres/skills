"""Control: temblor de las manos de la IA: diferencia entre un cuadro y el anterior llevado a este con flujo óptico (así el
movimiento real no cuenta), en la zona de las manos de la IA, en % del brillo del lugar. Sin cruzar cortes ni tramos.
Con 'crudo' mide lo mismo en las manos del crudo (nat). Toma las carpetas de persona_real.py (las mismas variables).
El 06 (mediana por tramo): v7 3,7 y 2,8; v8 aprobada 2,7 y 1,9.
source "$T/config.sh" && python temblor_manos.py <carpeta en remotion/public, ej. cuadros> <desde> <hasta> | crudo <desde> <hasta>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
import persona_real as P

DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
carpeta, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])

def imagen(n):
    if carpeta == "crudo":
        o = np.zeros((P.H, P.W, 3), np.uint8)
        o[P.OY:P.OY + P.RH, P.OX:P.OX + P.RW] = cv2.resize(P.leer(P.NAT / f"{n + 1:04d}.jpg"), (P.RW, P.RH), interpolation=cv2.INTER_AREA)
        return o
    return P.leer(P.AQ / "remotion/public" / carpeta / f"{n + 1:04d}.jpg")

def zona(n):
    if carpeta == "crudo":
        nat = P.leer(P.NAT / f"{n + 1:04d}.jpg")
        m = (P.piel_ycc(nat) & (P.leer(P.MAS / f"{n + 1:04d}.png", True) > 100)).astype(np.uint8)
        m = P.manchas(m, 400, P.CN.get(f"{n + 1:04d}", [0, 0, 1, 1])).astype(np.uint8)
        o = np.zeros((P.H, P.W), np.uint8); o[P.OY:P.OY + P.RH, P.OX:P.OX + P.RW] = cv2.resize(m, (P.RW, P.RH), interpolation=cv2.INTER_NEAREST)
        o[P.MIC_OUT > 0.3] = 0
    else:
        o = (P.manos_ia(n, P.leer(P.IA / f"{n + 1:04d}.jpg")) > 0.5).astype(np.uint8)
    return cv2.erode(o, np.ones((7, 7), np.uint8)) > 0

vals, pesos, por = [], [], []
prev = None
for n in range(a, b + 1):
    im = imagen(n); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    if prev is not None and n not in P.CORTES and P.tramo_de(n) == P.tramo_de(n - 1):
        z = zona(n)
        if z.sum() > 2000:
            f = DIS.calc(g, prev[1], None)
            gx, gy = np.meshgrid(np.arange(P.W, dtype=np.float32), np.arange(P.H, dtype=np.float32))
            w = cv2.remap(prev[0], gx + f[..., 0], gy + f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            d = np.abs(im.astype(np.float32) - w.astype(np.float32)).mean(2)[z].mean()
            br = im.astype(np.float32).mean(2)[z].mean()
            vals.append(100 * d / max(br, 1)); pesos.append(z.sum()); por.append((n, round(vals[-1], 2)))
    prev = (im, g)
print(carpeta, f"{a}-{b}", "temblor manos % (media, mediana):", round(float(np.average(vals, weights=pesos)), 2), round(float(np.median(vals)), 2), "cuadros", len(vals),
      "peores", sorted(por, key=lambda x: -x[1])[:5])
