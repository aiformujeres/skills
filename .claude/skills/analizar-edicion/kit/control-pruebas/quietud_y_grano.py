#!/usr/bin/env python3
"""Movimiento cuadro a cuadro, contraste, color y grano: v2 y v3 contra los videos de John. Salida: comparacion/imagen_v3.txt"""
import subprocess, json, sys
import numpy as np
from pathlib import Path
AQUI = Path(__file__).resolve().parent
J = Path("/Users/lean/Downloads/Johnbucog - analisis edicion 2026-09-29/videos")
VIDS = {"NUESTRO v2": AQUI.parent / "salida/06 - estilo John v2 (20 s).mp4", "NUESTRO v3": AQUI.parent / "salida/06 - estilo John v3 (20 s).mp4"}
for s in ["20260625_DaAsVY8BnLS", "20241230_DELsB0tStDu", "20260103_DTCrCmijpWY", "20260407_DW1xMPZjpkt", "20260601_DZDq_ZVxWpH", "20260117_DTm1aFPEXmo"]:
    VIDS[s[9:13]] = J / f"{s}.mp4"

def frames(v, w, h, fps=None, full=False):
    vf = [f"scale={w}:{h}"]
    if fps: vf.insert(0, f"fps={fps}")
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(v), "-vf", ",".join(vf), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)

def dims(v):
    o = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", str(v)]))["streams"][0]
    a, b = map(int, o["r_frame_rate"].split("/"))
    return o["width"], o["height"], a / b

def lum(f): return f[..., 0] * 0.299 + f[..., 1] * 0.587 + f[..., 2] * 0.114

res = []
for nom, v in VIDS.items():
    W, H, fps = dims(v)
    w = 270; h = int(round(H * w / W / 2) * 2)
    prev = None; dif = []; stdl = []; p2 = []; p98 = []; sat = []; meanl = []
    for i, f in enumerate(frames(v, w, h)):
        f = f.astype(np.float32)
        L = lum(f)
        if prev is not None:
            dif.append(np.abs(L - prev).mean())
        prev = L
        if i % 3 == 0:
            stdl.append(L.std()); p2.append(np.percentile(L, 2)); p98.append(np.percentile(L, 98)); meanl.append(L.mean())
            mx = f.max(-1); mn = f.min(-1)
            sat.append(np.where(mx > 20, (mx - mn) / np.maximum(mx, 1), 0).mean())
    dif = np.array(dif)
    cortes = dif > 30
    d = dif[~cortes]
    # grano: residuo de alta frecuencia en los bloques mas planos, a resolucion completa, 1 cuadro por segundo
    gr = []
    for f in frames(v, W, H, fps=1):
        L = lum(f.astype(np.float32))
        k = np.ones((3, 3)) / 9
        from numpy.lib.stride_tricks import sliding_window_view
        m = sliding_window_view(np.pad(L, 1, mode="edge"), (3, 3)).mean((-1, -2))
        r = L - m
        B = 32; hh = (L.shape[0] // B) * B; ww = (L.shape[1] // B) * B
        blk = L[:hh, :ww].reshape(hh // B, B, ww // B, B).std((1, 3))
        rb = r[:hh, :ww].reshape(hh // B, B, ww // B, B).std((1, 3))
        mids = (L[:hh, :ww].reshape(hh // B, B, ww // B, B).mean((1, 3)))
        ok = (mids > 40) & (mids < 220)
        if ok.sum() < 10: continue
        sel = blk[ok] <= np.percentile(blk[ok], 10)
        gr.append(np.median(rb[ok][sel]))
    fila = dict(video=nom, dur=len(dif) / fps, mov_mediana=np.median(d), mov_p25=np.percentile(d, 25),
                quieto_1=100 * (d < 1.0).mean(), quieto_2=100 * (d < 2.0).mean(), contraste=np.median(stdl),
                negro_p2=np.median(p2), blanco_p98=np.median(p98), brillo=np.median(meanl), sat=np.median(sat),
                grano=np.median(gr) if gr else float("nan"), res=f"{W}x{H}")
    res.append(fila)
    print(fila, flush=True)
cols = ["video", "res", "mov_mediana", "mov_p25", "quieto_1", "quieto_2", "contraste", "negro_p2", "blanco_p98", "brillo", "sat", "grano"]
txt = ["Movimiento = diferencia media de luma entre cuadros seguidos (0-255, a 270 px de ancho, sin cortes). quieto_1 / quieto_2 = % de cuadros con diferencia < 1 / < 2.",
       "Contraste = desvio de luma del cuadro (mediana). negro_p2 / blanco_p98 = percentiles de luma. sat = saturacion media. grano = residuo de alta frecuencia en el 10 % de bloques mas planos (resolucion completa; ojo, lo de John pasa por la compresion de Instagram).", "",
       " | ".join(cols)]
for r in res:
    txt.append(" | ".join(r[c] if isinstance(r[c], str) else f"{r[c]:.2f}" for c in cols))
(AQUI / "imagen_v3.txt").write_text("\n".join(txt) + "\n")
print("\n".join(txt))
