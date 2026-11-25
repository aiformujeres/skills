"""Movimiento de cámara medido solo en el 60 % de arriba del cuadro (abajo nuestro video es negro y no aporta flujo).
python mov_arriba.py -> por video: zoom medio %/cuadro y paneo px/cuadro (a 1080 de ancho), sin los cuadros de corte."""
import subprocess, sys, glob
from pathlib import Path
import cv2, numpy as np
W, H = 216, 384
def cuadros(v):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-t", "25", "-i", str(v), "-vf", f"scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H: break
        yield np.frombuffer(b, np.uint8).reshape(H, W)
vids = sorted(glob.glob(str(Path(__file__).parent.parent / "videos/*.mp4"))) + [str(Path(__file__).parent / f"videos/{n}.mp4") for n in sys.argv[1:]]
ys, xs = np.mgrid[0:int(H * 0.6), 0:W]
rx, ry = xs - W / 2, ys - H * 0.3
r2 = rx ** 2 + ry ** 2 + 1e-6
for v in vids:
    prev, zs, ps = None, [], []
    for g in cuadros(v):
        g = g[: int(H * 0.6)]
        if prev is not None and np.abs(g.astype(int) - prev).mean() < 25:   # no es corte
            f = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            tex = cv2.Laplacian(g, cv2.CV_32F).__abs__() > 4                   # solo donde hay textura
            if tex.sum() > 500:
                zs.append(abs(float(np.median(((f[..., 0] * rx + f[..., 1] * ry) / r2)[tex]))) * 100)
                ps.append(abs(float(np.median(f[..., 0][tex]))) * 1080 / W)
        prev = g.astype(np.uint8) if prev is None else g
        prev = g
    print(f"{Path(v).stem[:22]:22s} zoom {np.mean(zs):.2f} %/cuadro   paneo {np.mean(ps):.2f} px/cuadro   ({len(zs)} cuadros)")
