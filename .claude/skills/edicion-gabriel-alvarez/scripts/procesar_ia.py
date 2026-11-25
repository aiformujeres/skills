#!/usr/bin/env python3
"""Pasa las imágenes elegidas a la franja de arriba (1080 x LINEA): recorte (fx, fy, zoom), B/N, curva y grano fino.
El oscurecido de abajo (DEGRADE) lo pone render.py: acá NO se hornea; solo se muestra en la hoja.
python3 procesar_ia.py
Lee plan.IMAGENES (id, n, semilla, recorte) e imagenes_ia/crudas/<nn>_s<semilla>.png.
-> imagenes_ia/listas/<id>.png + control/<VERSION>/imagenes_hoja.jpg (las elegidas con su frase: ¿literal? ¿mismo
   personaje?) + imagenes_ia/hoja_semillas.jpg (todas las crudas, para elegir semilla)."""
import csv, sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import comun as CM
import plan

DIR = AQUI / "imagenes_ia"
LINEA = getattr(plan, "LINEA", 830)
W, H = 1080, LINEA
GAMMA, S, TECHO = 1.3, 1.2, 0.97   # curva de la v4 (negro profundo, blanco que no quema)
rng = np.random.default_rng(7)
DEG_Y0, DEG_MAX = getattr(plan, "DEG_Y0", LINEA - 400), getattr(plan, "DEG_MAX", 0.50)
_t = np.clip((np.arange(LINEA, dtype=np.float32) - DEG_Y0) / (LINEA - DEG_Y0), 0, 1); _t = _t * _t * (3 - 2 * _t)
_cx = 1 - 0.25 * (np.abs(np.arange(W, dtype=np.float32) - W / 2) / (W / 2)) ** 2
DEGRADE = (1 - DEG_MAX * _t[:, None] * _cx[None, :])[..., None].astype(np.float32)


def procesar(src, fx=0.5, fy=0.5, zoom=1.0):
    im = Image.open(src).convert("L")
    bw, bh = im.size
    if bw / bh > W / H:
        ch = bh / zoom; cw = ch * W / H
    else:
        cw = bw / zoom; ch = cw * H / W
    cx = cw / 2 + (bw - cw) * fx; cy = ch / 2 + (bh - ch) * fy
    r = im.crop(tuple(int(round(v)) for v in (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))).resize((W, H), Image.LANCZOS)
    a = np.asarray(r, np.float32) / 255
    lo, hi = np.percentile(a, [2, 99.5])
    a = np.clip((a - lo) / max(hi - lo, 1e-3), 0, 1) ** GAMMA
    a = np.clip(0.5 + (a - 0.5) * S, 0, 1) * TECHO
    n = rng.normal(0, 0.035, a.shape).astype(np.float32)
    n = np.asarray(Image.fromarray(((n + 0.5) * 255).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255 - 0.5
    a = np.clip(a + n * (0.6 + 0.4 * (1 - np.abs(a - 0.5) * 2)), 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8)).convert("RGB")


def hoja(tiles, textos, destino, cols=3, tw=540):
    th = int(tw * H / W); pie = 70
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 22)
    rows = (len(tiles) + cols - 1) // cols
    h = Image.new("RGB", (tw * cols, (th + pie) * rows), (40, 40, 40))
    d = ImageDraw.Draw(h)
    for k, (t, txt) in enumerate(zip(tiles, textos)):
        x, y = (k % cols) * tw, (k // cols) * (th + pie)
        h.paste(t.resize((tw, th)), (x, y))
        lineas, cur = [], ""
        for w in txt.split():
            if d.textlength(cur + " " + w, font=font) > tw - 12:
                lineas.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lineas.append(cur)
        for j, l in enumerate(lineas[:2]):
            d.text((x + 6, y + th + 6 + j * 28), l, fill="white", font=font)
    destino.parent.mkdir(parents=True, exist_ok=True)
    h.save(destino, quality=82)
    print("->", destino)


if __name__ == "__main__":
    (DIR / "listas").mkdir(parents=True, exist_ok=True)
    frase = {}
    if (DIR / "frases.tsv").exists():
        with open(DIR / "frases.tsv", newline="") as f:
            frase = {int(r["n"]): r["frase"] for r in csv.DictReader(f, delimiter="\t")}
    crudas = sorted((DIR / "crudas").glob("*_s*.png"))
    if crudas:
        hoja([Image.open(c).convert("RGB").resize((W, H)) for c in crudas],
             [f"{c.stem}  {frase.get(int(c.stem[:2]), '')}" for c in crudas], DIR / "hoja_semillas.jpg", cols=4, tw=400)
    tiles, textos = [], []
    for k, it in enumerate(plan.IMAGENES):
        if "n" not in it:
            continue
        src = DIR / f"crudas/{it['n']:02d}_s{it.get('semilla', 11)}.png"
        if not src.exists():
            print("falta", src.name); continue
        im = procesar(src, **it.get("recorte", {}))
        im.save(DIR / f"listas/{it['id']}.png")
        a = np.asarray(im.convert("L"), np.float32) / 255
        print(f"{it['id']} p5 {np.percentile(a, 5):.2f} p50 {np.median(a):.2f} p95 {np.percentile(a, 95):.2f}")
        tiles.append(Image.fromarray((np.asarray(im, np.float32) * DEGRADE).clip(0, 255).astype(np.uint8)))
        textos.append(f"{k + 1}. {frase.get(it['n'], '')}")
    if tiles:
        hoja(tiles, textos, CM.CONTROL / "imagenes_hoja.jpg")
