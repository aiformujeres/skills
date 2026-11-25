"""Par lado a lado: dos imágenes a la misma altura (780 px) con una etiqueta arriba de cada una (por ejemplo nuestro cuadro
y el de Gael). uso: python3 par.py <nuestro.jpg> <gael.jpg> <salida.jpg> <etiqueta 1> <etiqueta 2>"""
import sys
from PIL import Image, ImageDraw, ImageFont
nuestro, gael, out, et1, et2 = sys.argv[1:6]
a = Image.open(nuestro).convert("RGB"); b = Image.open(gael).convert("RGB")
H = 780
a = a.resize((round(a.size[0] * H / a.size[1]), H)); b = b.resize((round(b.size[0] * H / b.size[1]), H))
f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 18)
im = Image.new("RGB", (a.size[0] + b.size[0] + 12, H + 30), (30, 30, 30))
im.paste(a, (0, 30)); im.paste(b, (a.size[0] + 12, 30))
d = ImageDraw.Draw(im); d.text((6, 5), et1, fill="yellow", font=f); d.text((a.size[0] + 18, 5), et2, fill="yellow", font=f)
im.save(out, quality=88); print(out, im.size)
