#!/usr/bin/env python3
"""Hoja para controlar el stock (inserts, b-roll, fotos) antes de renderizar: 3 cuadros de cada clip al lado de la frase
que dice la voz en ese momento. Regla del 23/10/26 (Leandro, Cachetada v4: "ideas" era la cara de un hombre): cada clip
tiene que mostrar CLARO lo que dice la voz, entendible sin audio. Si mirando la hoja no se nombra la palabra al toque,
se cambia el clip. El "que_se_ve" del plan se escribe mirando esta hoja, nunca de memoria ni del título de Mixkit.

uso: $P hoja_stock.py <palabras.json> <carpeta_media> <salida.jpg> [--datos datos.json] [archivo:t0:t1 ...]
  palabras.json  lista de {"w": palabra, "t": segundo} (la de cada estilo; también sirve datos.json["palabras"])
  carpeta_media  donde están los clips (remotion/public/media o escenas/)
  --datos        busca solo en el JSON todo lo que tenga un archivo de imagen o video y su tramo (t0/t1, desde/hasta)
  archivo:t0:t1  o los clips a mano
"""
import json, subprocess, sys, tempfile, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

a = sys.argv[1:]
datos = None
if "--datos" in a:
    i = a.index("--datos"); datos = a[i + 1]; del a[i:i + 2]
pal_p, media, out, manual = a[0], Path(a[1]), a[2], a[3:]
pal = json.load(open(pal_p))
pal = pal["palabras"] if isinstance(pal, dict) else pal
EXT = (".mp4", ".mov", ".webm", ".jpg", ".jpeg", ".png", ".webp")


def buscar(x, res):
    if isinstance(x, dict):
        arch = next((v for v in x.values() if isinstance(v, str) and v.lower().endswith(EXT) and Path(v).name != "camara.mp4"), None)
        t0 = next((x[k] for k in ("t0", "desde", "inicio") if isinstance(x.get(k), (int, float))), None)
        t1 = next((x[k] for k in ("t1", "hasta", "fin") if isinstance(x.get(k), (int, float))), None)
        if arch and t0 is not None:
            res.append((arch, float(t0), float(t1 if t1 is not None else t0 + 1), x.get("que_se_ve", "")))
        for v in x.values(): buscar(v, res)
    elif isinstance(x, list):
        for v in x: buscar(v, res)


items = []
if datos:
    buscar(json.load(open(datos)), items)
for m in manual:
    arch, t0, t1 = m.rsplit(":", 2); items.append((arch, float(t0), float(t1), ""))
items.sort(key=lambda r: r[1])
W, H = 200, 356
f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 21)
tmp = Path(tempfile.mkdtemp())
filas = []
for n, (arch, t0, t1, que) in enumerate(items):
    src = media / Path(arch).name if not Path(arch).is_absolute() else Path(arch)
    dur = t1 - t0
    ims = []
    for k, x in enumerate([0.15, dur / 2, max(0.2, dur - 0.15)]):
        p = tmp / f"{n}_{k}.jpg"
        pre = ["-ss", f"{x:.2f}"] if src.suffix.lower() in EXT[:3] else []
        subprocess.run(["ffmpeg", "-v", "error", "-y", *pre, "-i", str(src), "-frames:v", "1", "-vf",
                        f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", str(p)])
        ims.append(Image.open(p) if p.exists() else Image.new("RGB", (W, H), "red"))
    frase = " ".join(w["w"] for w in pal if t0 - 1.8 <= w["t"] <= t1 + 0.3)
    filas.append((src.name, t0, frase, que, ims))
fw = W * 3 + 400
img = Image.new("RGB", (fw * 2, (H + 10) * max(1, (len(filas) + 1) // 2)), "white")
d = ImageDraw.Draw(img)
for i, (nom, t0, frase, que, ims) in enumerate(filas):
    x0, y0 = (i % 2) * fw, (i // 2) * (H + 10)
    for k, im in enumerate(ims): img.paste(im, (x0 + k * W, y0))
    txt = f"{nom} ({t0:.1f}s)\nDICE: " + "\n".join(textwrap.wrap(f'"{frase}"', 30))
    if que: txt += "\nPLAN: " + "\n".join(textwrap.wrap(que, 30))
    d.text((x0 + 3 * W + 10, y0 + 8), txt, fill="black", font=f)
img.save(out, quality=80)
print(f"{len(filas)} clips -> {out}\nMirarla: ¿cada clip muestra claro la palabra sin audio? ¿lo que se ve es lo que dice PLAN?")
