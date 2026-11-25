#!/usr/bin/env python3
"""Detector de saltos (fluidez) cuadro a cuadro. Hecho el 03/10/26 para la v2 de Tiago Lemos.

Por cada par de cuadros seguidos (a 270x480; las distancias se pasan a escala de 1080 de ancho):
- corte: diferencia media de luma > 30 (mismo umbral que quietud_y_grano.py) o > 45 % de pixeles sin explicar.
- camara: flujo optico (Farneback, como camara_mov.py/fluidez.py) del cuadro actual al anterior, y una
  transformacion de semejanza con RANSAC -> zoom %/cuadro y paneo px/cuadro. Vueltas de sentido como fluidez.py.
- objetos: flujo que sobra despues de sacar la camara (graficos o Persona que se mueven solos): p99 px/cuadro y area.
- rapido sin desenfoque: pixeles con > 40 px/cuadro propios; razon gradiente a lo largo / a lo ancho del movimiento
  (con desenfoque de movimiento < 0,6; sin desenfoque ~1).
- aparece/desaparece de golpe: % de pixeles que el flujo no explica (error > 40 de luma tras deformar el anterior).
- zona: de esos pixeles, % violeta o blanco (graficos) contra el resto (Persona).
Uso: python saltos.py <nombre> <video.mp4> [<nombre> <video> ...]  -> <nombre>_cuadros.csv y resumen en pantalla."""
import csv, json, subprocess, sys
from pathlib import Path
import cv2, numpy as np

W, H, E = 270, 480, 1080 / 270
AQUI = Path(__file__).resolve().parent


def cuadros(v):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(v), "-vf", f"scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def fps_de(v):
    o = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=r_frame_rate", "-of", "json", str(v)]))["streams"][0]
    a, b = map(int, o["r_frame_rate"].split("/"))
    return a / b


gy, gx = np.mgrid[0:H:6, 0:W:6]
ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)


def medir(nombre, v):
    fps = fps_de(v)
    filas, prev, prevc = [], None, None
    for i, c in enumerate(cuadros(v)):
        g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY)
        if prev is None:
            prev, prevc = g, c
            continue
        d = float(np.abs(g.astype(np.int16) - prev).mean())
        b = cv2.calcOpticalFlowFarneback(g, prev, None, 0.5, 3, 15, 3, 5, 1.2, 0)   # actual -> anterior
        f = -b                                                                       # movimiento hacia adelante
        # camara: semejanza con RANSAC sobre una grilla con textura
        lap = np.abs(cv2.Laplacian(g, cv2.CV_32F))
        sel = lap[gy, gx] > 4
        p0 = np.stack([gx[sel], gy[sel]], -1).astype(np.float32)
        p1 = p0 + f[gy[sel], gx[sel]]
        zoom = pan_x = pan_y = 0.0; inl = 0.0
        M = None
        if len(p0) > 50:
            M, ok = cv2.estimateAffinePartial2D(p0 - [W / 2, H / 2], p1 - [W / 2, H / 2], method=cv2.RANSAC,
                                                ransacReprojThreshold=1.0)
            if M is not None:
                s = float(np.hypot(M[0, 0], M[1, 0]))
                zoom, pan_x, pan_y, inl = (s - 1) * 100, float(M[0, 2]) * E, float(M[1, 2]) * E, float(ok.mean())
        if M is not None:
            cx, cy = xs - W / 2, ys - H / 2
            camx = M[0, 0] * cx + M[0, 1] * cy + M[0, 2] - cx
            camy = M[1, 0] * cx + M[1, 1] * cy + M[1, 2] - cy
            res = np.hypot(f[..., 0] - camx, f[..., 1] - camy) * E
        else:
            res = np.hypot(f[..., 0], f[..., 1]) * E
        mov = res > 8
        area_mov = float(mov.mean() * 100)
        obj_p99 = float(np.percentile(res[mov], 99)) if mov.sum() > 30 else 0.0
        rapido = res > 40
        area_rap = float(rapido.mean() * 100)
        razon = np.nan
        if rapido.sum() > 60:
            sx = cv2.Sobel(g, cv2.CV_32F, 1, 0); sy = cv2.Sobel(g, cv2.CV_32F, 0, 1)
            u = f[..., 0] / (np.hypot(f[..., 0], f[..., 1]) + 1e-6); w_ = f[..., 1] / (np.hypot(f[..., 0], f[..., 1]) + 1e-6)
            m = cv2.dilate(rapido.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
            al = np.abs(sx * u + sy * w_)[m].mean(); an = np.abs(-sx * w_ + sy * u)[m].mean()
            razon = float(al / (an + 1e-6))
        # lo que el flujo no explica (aparece o desaparece)
        war = cv2.remap(prev, xs + b[..., 0], ys + b[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        err = np.abs(g.astype(np.int16) - war) > 40
        err = cv2.morphologyEx(err.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
        area_pop = float(err.mean() * 100)
        corte = d > 30 or area_pop > 45
        # zona: violeta o blanco = grafico
        hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
        graf = ((hsv[..., 0] >= 120) & (hsv[..., 0] <= 165) & (hsv[..., 1] > 70) & (hsv[..., 2] > 60)) | \
               ((hsv[..., 1] < 35) & (hsv[..., 2] > 215))
        zona_m = err | rapido
        pg = float(graf[zona_m].mean() * 100) if zona_m.sum() > 30 else np.nan
        yy = float(ys[zona_m].mean() / H) if zona_m.sum() > 30 else np.nan
        filas.append(dict(i=i, t=round(i / fps, 3), dif=round(d, 2), corte=int(corte), zoom=round(zoom, 3),
                          pan_x=round(pan_x, 2), pan_y=round(pan_y, 2), inl=round(inl, 2), area_mov=round(area_mov, 2),
                          obj_p99=round(obj_p99, 1), area_rap=round(area_rap, 2),
                          razon_desenf=round(razon, 2) if razon == razon else "", area_pop=round(area_pop, 2),
                          pct_graf=round(pg, 0) if pg == pg else "", y_zona=round(yy, 2) if yy == yy else ""))
        prev, prevc = g, c
    with open(AQUI / f"{nombre}_cuadros.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0].keys())); wr.writeheader(); wr.writerows(filas)
    print(nombre, fps, len(filas), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    for k in range(0, len(a), 2):
        medir(a[k], a[k + 1])
