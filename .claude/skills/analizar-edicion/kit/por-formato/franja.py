#!/usr/bin/env python3
"""Formato franja (video horizontal dentro de un lienzo 9:16 negro): dónde está la franja, cortes adentro de la franja
y cuánto zoom tiene cada plano (alto de la cara / alto de la franja).

Uso:  python franja.py <video.mp4> <salida.json>
"""
import json, subprocess, sys
import cv2, numpy as np

v, out = sys.argv[1], sys.argv[2]
o = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
    "stream=width,height,r_frame_rate", "-of", "json", v]))["streams"][0]
W, H = o["width"], o["height"]; n, d = map(int, o["r_frame_rate"].split("/")); fps = n / d
p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", v, "-pix_fmt", "gray", "-f", "rawvideo", "-"],
                     stdout=subprocess.PIPE)
frames = []
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    frames.append(np.frombuffer(b, np.uint8).reshape(H, W))
F = np.stack(frames)
# franja: filas cuyo borde izquierdo y derecho (donde nunca hay texto) tienen imagen la mayor parte del tiempo
borde = np.concatenate([F[:, :, : W // 60], F[:, :, -W // 60:]], axis=2).mean(axis=2)  # t x filas
viva = (borde > 6).mean(axis=0)  # fracción del tiempo con imagen, por fila
filas = np.where(viva > 0.5)[0]
# tramo continuo más largo
tr, cur = [], [filas[0]]
for y in filas[1:]:
    if y - cur[-1] > 2: tr.append(cur); cur = []
    cur.append(y)
tr.append(cur)
b = max(tr, key=len); y0, y1 = int(b[0]), int(b[-1])
esc = 1920 / H
# cortes dentro de la franja
# salto de corte: mediana de la diferencia por bloques (las manos mueven pocos bloques; un corte mueve casi todos)
bh, bw = 24, 32
S = np.stack([cv2.resize(f[y0:y1 + 1], (bw, bh), interpolation=cv2.INTER_AREA) for f in F]).astype(np.float32)
Sg = np.stack([cv2.GaussianBlur(cv2.resize(f[y0:y1 + 1], (bw * 4, bh * 4), interpolation=cv2.INTER_AREA), (0, 0), 1.0) for f in F]).astype(np.float32)
bd = np.abs(np.diff(Sg, axis=0)).reshape(len(F) - 1, bh, 4, bw, 4).mean(axis=(2, 4)).reshape(len(F) - 1, -1)
dif = np.r_[0, np.median(bd, axis=1)]
med = np.array([np.median(dif[max(0, i - 15):i + 16]) for i in range(len(dif))])
cand = np.where((dif > 2.5 * med + 1.0) & (dif > 2.0))[0]
cortes = []
for c in cand:
    if not cortes or c - cortes[-1] > 5: cortes.append(int(c))
# cara por plano
casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
bordes = [0] + cortes + [len(F)]
planos = []
for a, z in zip(bordes[:-1], bordes[1:]):
    hs, xs, ys = [], [], []
    for i in range(a + 2, max(a + 3, z - 1), 3):
        fr = F[min(i, z - 1), y0:y1 + 1]
        fs = casc.detectMultiScale(fr, 1.1, 6, minSize=(int(0.08 * (y1 - y0)),) * 2)
        if len(fs):
            x, y, w, h = max(fs, key=lambda r: r[2] * r[3])
            hs.append(h / (y1 - y0)); xs.append((x + w / 2) / W); ys.append((y + h / 2) / (y1 - y0))
    planos.append({"t0": round(a / fps, 2), "t1": round(z / fps, 2), "dur": round((z - a) / fps, 2),
                   "cara_h": round(float(np.median(hs)), 3) if hs else None,
                   "cara_x": round(float(np.median(xs)), 3) if xs else None,
                   "cara_y": round(float(np.median(ys)), 3) if ys else None})
r = {"video": v.split("/")[-1], "w": W, "h": H, "fps": fps, "franja_y0_1080": round(y0 * esc), "franja_y1_1080": round(y1 * esc),
     "franja_alto_1080": round((y1 - y0 + 1) * esc), "proporcion": round(W / (y1 - y0 + 1), 3),
     "cortes_s": [round(c / fps, 2) for c in cortes], "planos": planos}
json.dump(r, open(out, "w"), indent=1)
hs = [p["cara_h"] for p in planos if p["cara_h"]]
print(f'{r["video"][:22]} franja y {r["franja_y0_1080"]}-{r["franja_y1_1080"]} ({r["proporcion"]}:1) cortes {len(cortes)} '
      f'plano mediana {np.median([p["dur"] for p in planos]):.2f}s  cara_h min {min(hs):.2f} max {max(hs):.2f}')
