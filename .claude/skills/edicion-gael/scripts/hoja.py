"""Hoja de contacto: junta en una imagen los cuadros (.jpg/.jpeg/.png) de una carpeta, en orden de nombre, con la zona
segura del 9:16 marcada en azul. uso: python3 hoja.py <carpeta> <salida.jpg> <ancho de cada cuadro> <columnas> [etiq1,etiq2,...]"""
import sys, glob
from PIL import Image, ImageDraw, ImageFont
d, out, ancho, cols = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
etq = sys.argv[5].split(",") if len(sys.argv) > 5 else None
fs = sorted(glob.glob(d + "/*.jpeg") + glob.glob(d + "/*.jpg") + glob.glob(d + "/*.png"))
ims = [Image.open(f).convert("RGB") for f in fs]
h = int(ims[0].size[1] * ancho / ims[0].size[0])
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 16)
filas = (len(ims) + cols - 1) // cols
H = Image.new("RGB", (cols * (ancho + 2), filas * (h + 2)), "black")
for k, im in enumerate(ims):
    im = im.resize((ancho, h)); dr = ImageDraw.Draw(im)
    # zona segura
    sx = ancho / 1080
    dr.rectangle([65 * sx, 270 * sx, 1015 * sx, 1248 * sx], outline=(0, 160, 255))
    if etq: dr.rectangle([0, 0, 52, 19], fill="yellow"); dr.text((3, 1), etq[k], fill="black", font=font)
    H.paste(im, ((k % cols) * (ancho + 2), (k // cols) * (h + 2)))
H.save(out, quality=85); print(out, len(ims))
