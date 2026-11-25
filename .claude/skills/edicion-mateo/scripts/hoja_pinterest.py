#!/usr/bin/env python3
"""Hoja de miniaturas numeradas por grupo (para elegir fotos de Pinterest).
python3 hoja_pinterest.py salida.jpg <carpeta|--g titulo archivo...> ...
Cada carpeta (o --g titulo seguido de archivos) es una fila con su título; debajo de cada miniatura: número y lado corto
en px (rojo si < 700)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

EXT = {".jpg", ".jpeg", ".png", ".webp"}
TW, TH, COLS = 230, 280, 8
F = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 20)
FT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 22)

if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
out, args = sys.argv[1], sys.argv[2:]
grupos, i = [], 0
while i < len(args):
    if args[i] == "--g":
        t = args[i + 1]; fs = []; i += 2
        while i < len(args) and args[i] != "--g" and not Path(args[i]).is_dir():
            fs.append(Path(args[i])); i += 1
        grupos.append((t, fs))
    else:
        d = Path(args[i]); i += 1
        grupos.append((d.name, sorted(p for p in d.iterdir() if p.suffix.lower() in EXT and not p.name.startswith("."))))
filas = sum((len(fs) + COLS - 1) // COLS or 1 for _, fs in grupos)
hoja = Image.new("RGB", (COLS * (TW + 10) + 10, filas * (TH + 34) + len(grupos) * 34), "white")
d = ImageDraw.Draw(hoja)
y = 0
for t, fs in grupos:
    d.text((10, y + 4), t, fill="black", font=FT); y += 34
    for k, p in enumerate(fs):
        if k and k % COLS == 0:
            y += TH + 34
        try:
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        except Exception:
            continue
        lado = min(im.size)
        im.thumbnail((TW, TH))
        x = 10 + (k % COLS) * (TW + 10)
        hoja.paste(im, (x + (TW - im.width) // 2, y + (TH - im.height) // 2))
        d.text((x, y + TH + 4), f"{k + 1}  {lado}px", fill="red" if lado < 700 else "black", font=F)
    y += TH + 34
hoja.save(out, quality=85)
print(out)
