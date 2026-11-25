"""Paso 6: los videos de FLUX (24 cps) a 30 cps inventando los cuadros intermedios con flujo óptico (repetir el más
cercano hace ir a saltitos las manos de la IA). Saltea lo que tramos.py puso antes (el primero 1,5 s, los demás 1 s),
agranda a 1080x1920 (lanczos + enfoque suave). Deja remotion/public/ia30/NNNN.jpg.
SIN_FANTASMAS=1 (v8): deja ia30b; donde los dos cuadros llevados no coinciden (gesto rápido, el flujo falla) toma el más
cercano en el tiempo en vez de mezclarlos (la mezcla dibuja dos manos). persona_real.py saca las manos de ia30b.
source "$T/config.sh" && python interpolar.py ia/tramo_A_ia.mp4 ia/tramo_B_ia.mp4 ...   (uno por tramo, en orden)"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv2, numpy as np
from PIL import Image, ImageFilter
from comun import T, W, H, TRAMOS, PUBLIC

SIN_FANTASMAS = os.environ.get("SIN_FANTASMAS") == "1"
OUT = PUBLIC / ("ia30b" if SIN_FANTASMAS else "ia30"); OUT.mkdir(parents=True, exist_ok=True)
DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)

def cuadros(v):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                        "-of", "csv=p=0", str(v)], capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(o[0]), int(o[1]); n, d = map(int, o[2].split("/"))
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(v), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3), n / d

def intermedio(f0, f1, a):
    """Cuadro en la fracción a (0-1) entre f0 y f1: cada uno se lleva a ese instante con su flujo y se mezclan."""
    g0, g1 = cv2.cvtColor(f0, cv2.COLOR_RGB2GRAY), cv2.cvtColor(f1, cv2.COLOR_RGB2GRAY)
    f01 = DIS.calc(g0, g1, None); f10 = DIS.calc(g1, g0, None)
    h, w = g0.shape
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    w0 = cv2.remap(f0, gx - a * f01[..., 0], gy - a * f01[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    w1 = cv2.remap(f1, gx - (1 - a) * f10[..., 0], gy - (1 - a) * f10[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    b = np.full((h, w), a, np.float32)
    if SIN_FANTASMAS:
        d = cv2.GaussianBlur(np.abs(w0.astype(np.float32) - w1.astype(np.float32)).mean(2), (0, 0), 2)
        s = np.clip((d - 10) / 20, 0, 1)
        b = b + (round(a) - b) * s
    b = b[..., None]
    return np.clip((1 - b) * w0.astype(np.float32) + b * w1.astype(np.float32) + 0.5, 0, 255).astype(np.uint8)

def volcar(v, saltar_s, desde, hasta):
    fr, fps = cuadros(v)
    for i in range(desde, hasta + 1):
        s = (saltar_s + (i - desde) / 30) * fps
        k = min(len(fr) - 1, int(np.floor(s))); a = s - k
        if a < 0.02 or k + 1 >= len(fr):
            im = fr[k]
        elif a > 0.98:
            im = fr[k + 1]
        else:
            im = intermedio(fr[k], fr[k + 1], a)
        Image.fromarray(im).resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2)) \
            .save(OUT / f"{i + 1:04d}.jpg", quality=92)
    print(Path(v).name, "->", hasta - desde + 1, "cuadros a 30 cps desde", len(fr), "a", fps, "cps")

from pathlib import Path
videos = sys.argv[1:]
assert len(videos) == len(TRAMOS), f"van {len(TRAMOS)} videos (uno por tramo: {', '.join(TRAMOS)}), en orden"
for i, (v, (a, b)) in enumerate(zip(videos, TRAMOS.values())):
    volcar(v if os.path.isabs(v) else T / v, 1.5 if i == 0 else 1.0, a, b - 1)
