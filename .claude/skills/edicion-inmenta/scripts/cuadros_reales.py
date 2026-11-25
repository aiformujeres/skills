"""Paso 3: los cuadros del crudo en su tiempo real, sin repetidos. Deja remotion/public/nat/NNNN.jpg (1080 x NH,
NNNN = cuadro de salida + 1) y trabajo/nat_tiempos.json.

Por qué: el crudo del 06 decía 30 cps pero traía ~24 cuadros reales (repetía 1 de cada 5 y la fase se corría: captura
en vivo con su propio reloj). Con el mapa directo, la persona se quedaba quieta en 1 de cada 5 cuadros (tirones).
1. Se marcan los repetidos (diferencia media < 0,15 en gris 160x108 contra el anterior) y quedan los cuadros únicos.
2. Índice del cuadro único que se veía en cada cuadro del crudo, ajustado con una recta: j = a + b n. Así la sincronía
   media con la voz queda igual a la del crudo.
3. Cada cuadro de salida (crudo c del mapa) muestra la posición j(c): si cae sobre un cuadro único, ese; si no, el
   intermedio entre los dos con flujo óptico (DIS). Un crudo sin repetidos a 30 cps sale igual al mapa; uno de 24 o
   25 cps usa la posición sin redondear del mapa y también se interpola.
source "$T/config.sh" && python cuadros_reales.py"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
from PIL import Image
from comun import T, N, NH, GIRO, CRUDO, PUBLIC, mapa

OUT = PUBLIC / "nat"; OUT.mkdir(parents=True, exist_ok=True)
W, H = 1080, NH
DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
M = mapa()
m = M["mapa"][:N]
pos = M["pos"][:N] if abs(M.get("fps_crudo", 30) - 30) > 0.5 and "pos" in M else m
TOPE = max(m) + 3

# 1. repetidos
raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", CRUDO, "-frames:v", str(TOPE), "-vf", "scale=160:108",
                      "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
g = np.frombuffer(raw, np.uint8).reshape(-1, 108, 160).astype(np.float32)
dif = np.array([99.0] + [np.abs(g[i] - g[i - 1]).mean() for i in range(1, len(g))])
rep = dif < 0.15
U = np.where(~rep)[0]                       # cuadros únicos (primera vez que aparecen)
j_visto = np.cumsum(~rep) - 1               # cuadro único que se veía en cada cuadro del crudo

# 2. recta: posición continua del cuadro único para cada cuadro del crudo
n = np.arange(len(g))
b, a = np.polyfit(n, j_visto, 1)
res = j_visto - (a + b * n)
print(f"crudo 0..{len(g) - 1}: {rep.sum()} repetidos, {len(U)} únicos; j = {a:.3f} + {b:.5f} n "
      f"({b * M.get('fps_crudo', 30):.3f} cps reales), resto {res.min():.2f} a {res.max():.2f}")

def intermedio(f0, f1, t):
    """Cuadro en la fracción t (0-1) entre f0 y f1: cada uno se lleva a ese instante con su flujo y se mezclan."""
    g0, g1 = cv2.cvtColor(f0, cv2.COLOR_RGB2GRAY), cv2.cvtColor(f1, cv2.COLOR_RGB2GRAY)
    f01 = DIS.calc(g0, g1, None); f10 = DIS.calc(g1, g0, None)
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    w0 = cv2.remap(f0, gx - t * f01[..., 0], gy - t * f01[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    w1 = cv2.remap(f1, gx - (1 - t) * f10[..., 0], gy - (1 - t) * f10[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return np.clip((1 - t) * w0.astype(np.float32) + t * w1.astype(np.float32) + 0.5, 0, 255).astype(np.uint8)

# 3. qué cuadros únicos hacen falta
plan = []
for i, c in enumerate(pos):
    jf = a + b * c
    k = int(np.floor(jf)); t = jf - k
    k = min(max(k, 0), len(U) - 2)
    if t < 0.02: plan.append((i, c, jf, [int(U[k])], 0.0))
    elif t > 0.98: plan.append((i, c, jf, [int(U[k + 1])], 0.0))
    else: plan.append((i, c, jf, [int(U[k]), int(U[k + 1])], t))
hace_falta = {x for p in plan for x in p[3]}

fr = {}
vf = ",".join(x for x in (GIRO, f"scale={W}:{H}") if x)
p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", CRUDO, "-vf", vf, "-frames:v", str(max(hace_falta) + 1),
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
for k in range(max(hace_falta) + 1):
    buf = p.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    if k in hace_falta:
        fr[k] = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
p.stdout.close(); p.wait()

reales = 0
for i, c, jf, ks, t in plan:
    if len(ks) == 1:
        im = fr[ks[0]]; reales += 1
    else:
        im = intermedio(fr[ks[0]], fr[ks[1]], t)
    Image.fromarray(im).save(OUT / f"{i + 1:04d}.jpg", quality=92)
    if i % 100 == 0: print("cuadro", i, flush=True)
json.dump({"recta": [a, b], "repetidos_crudo": int(rep.sum()), "unicos": len(U),
           "cuadros": [{"salida": i, "crudo": c, "j": round(jf, 3), "de": ks, "t": round(t, 3)} for i, c, jf, ks, t in plan]},
          open(T / "trabajo/nat_tiempos.json", "w"), indent=0)
print(N, "cuadros en nat:", reales, "reales y", N - reales, "intermedios")
