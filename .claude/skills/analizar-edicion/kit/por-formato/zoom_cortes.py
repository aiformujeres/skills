#!/usr/bin/env python3
"""Dentro de la franja: nivel de zoom en cada cuadro (escala del fondo contra un cuadro de referencia, por ORB)
y saltos de corte (jump cuts: la persona salta en un cuadro sin que se mueva el fondo).

Uso:  python zoom_cortes.py <video.mp4> <y0_1080> <y1_1080> <salida.json>
"""
import json, subprocess, sys
import cv2, numpy as np

v, y0, y1, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
o = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
    "stream=width,height,r_frame_rate", "-of", "json", v]))["streams"][0]
W, H = o["width"], o["height"]; n, d = map(int, o["r_frame_rate"].split("/")); fps = n / d
e = H / 1920; a, b = int(y0 * e), int(y1 * e)
w2 = 480; h2 = int((b - a) * w2 / W)
p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", v, "-vf", f"crop={W}:{b-a}:0:{a},scale={w2}:{h2}",
                      "-pix_fmt", "gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
F = []
while True:
    bb = p.stdout.read(w2 * h2)
    if len(bb) < w2 * h2: break
    F.append(np.frombuffer(bb, np.uint8).reshape(h2, w2))
orb = cv2.ORB_create(1500)
mask = np.full((h2, w2), 255, np.uint8); mask[:, int(w2 * .3):int(w2 * .7)] = 0  # fuera la persona (centro)
def feats(f): return orb.detectAndCompute(f, mask)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def escala(fa, fb):
    ka, da = fa; kb, db = fb
    if da is None or db is None or len(ka) < 20 or len(kb) < 20: return None, None, None
    m = bf.match(da, db)
    if len(m) < 20: return None, None, None
    pa = np.float32([ka[x.queryIdx].pt for x in m]); pb = np.float32([kb[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(pa, pb, ransacReprojThreshold=2.0)
    if M is None or inl.sum() < 15: return None, None, None
    s = float(np.hypot(M[0, 0], M[1, 0])); return s, float(M[0, 2]), float(M[1, 2])
ref = feats(F[0])
zoom, dx, dy = [], [], []
for f in F:
    s, tx, ty = escala(feats(f), ref)  # f -> ref: s<1 si f está más cerca (zoom in); guardamos 1/s
    zoom.append(round(1 / s, 3) if s else None); dx.append(tx); dy.append(ty)
# saltos: diferencia en la zona de la persona, pico de un solo cuadro
C = np.stack(F)[:, :, int(w2 * .2):int(w2 * .8)].astype(np.float32)
dif = np.r_[0, np.abs(np.diff(C, axis=0)).mean(axis=(1, 2))]
saltos = []
for i in range(2, len(dif) - 2):
    vec = max(dif[i - 2], dif[i - 1], dif[i + 1], dif[i + 2])
    if dif[i] > 2.2 * vec and dif[i] > 3.5:
        saltos.append(round(i / fps, 2))
# tramos de zoom: agrupar cuadros por nivel (redondeado a 0.02) y detectar rampas
z = np.array([x if x else np.nan for x in zoom])
cambios = []
for i in range(1, len(z)):
    if not np.isnan(z[i]) and not np.isnan(z[i - 1]) and abs(z[i] - z[i - 1]) > 0.03:
        cambios.append({"t": round(i / fps, 2), "de": round(float(z[i - 1]), 3), "a": round(float(z[i]), 3)})
# rampa: variación lenta sostenida (> 0.02 en 1 s sin salto)
rampas = []
i = 0
while i < len(z) - int(fps):
    seg = z[i:i + int(fps)]
    if not np.isnan(seg).any() and np.all(np.abs(np.diff(seg)) < 0.02) and abs(seg[-1] - seg[0]) > 0.02:
        j = i + int(fps)
        while j < len(z) - 1 and not np.isnan(z[j + 1]) and abs(z[j + 1] - z[j]) < 0.02 and np.sign(z[j + 1] - z[j]) == np.sign(seg[-1] - seg[0]):
            j += 1
        rampas.append({"t0": round(i / fps, 2), "t1": round(j / fps, 2), "de": round(float(z[i]), 3), "a": round(float(z[j]), 3)})
        i = j
    i += 1
r = {"video": v.split("/")[-1], "fps": fps, "zoom": zoom, "saltos_s": saltos, "cambios_zoom": cambios, "rampas": rampas}
json.dump(r, open(out, "w"))
zz = z[~np.isnan(z)]
print(f'{r["video"][:22]} zoom min {zz.min():.2f} max {zz.max():.2f} | saltos {len(saltos)} | cambios de zoom {len(cambios)} | rampas {len(rampas)} ({sum(x["t1"]-x["t0"] for x in rampas):.1f}s)')
