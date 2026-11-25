#!/usr/bin/env python3
"""Cuadros sueltos de una composicion (remotion still) juntados en UNA hoja, para revisar antes de renderizar.
uso: python hoja_stills.py <T> <salida.jpg> [--comp Video|Catalogo] [--ancho 480] [--cols 4] [cuadro ...]
     sin cuadros y con --comp Catalogo: todos los graficos del catalogo.   (requiere <T>/tmp/bundle: bundle.sh)"""
import argparse, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser()
ap.add_argument("T"); ap.add_argument("salida"); ap.add_argument("cuadros", nargs="*", type=int)
ap.add_argument("--comp", default="Video"); ap.add_argument("--ancho", type=int, default=480); ap.add_argument("--cols", type=int, default=4)
a = ap.parse_intermixed_args()
T = Path(a.T)
if not (T / "tmp/bundle").exists():
    sys.exit("falta el bundle: zsh bundle.sh <T>")
cuadros = a.cuadros
if not cuadros and a.comp == "Catalogo":
    cuadros = list(range(len(json.load(open(T / "proyecto/src/pizarra/catalogo.json"))["pizarras"])))
d = T / "tmp/stills"; d.mkdir(exist_ok=True)
escala = "1" if a.ancho > 960 else ("0.5" if a.ancho <= 960 else "1")
fuente = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", max(14, a.ancho // 26))
alto = round(a.ancho * 9 / 16); ims = []
for f in cuadros:
    p = d / f"{a.comp}_{f}.jpg"
    r = subprocess.run(["npx", "remotion", "still", str(T / "tmp/bundle"), a.comp, str(p), f"--frame={f}", "--image-format=jpeg",
                        f"--scale={escala}"], cwd=T / "proyecto", capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"fallo el cuadro {f}:\n{r.stderr[-1500:]}")
    im = Image.open(p).convert("RGB").resize((a.ancho, alto), Image.LANCZOS)
    dr = ImageDraw.Draw(im); et = f"{f}" if a.comp == "Catalogo" else f"{f} {f / 30:.1f}s"
    dr.rectangle([0, 0, fuente.getlength(et) + 10, fuente.size + 6], fill="yellow"); dr.text((5, 2), et, fill="black", font=fuente)
    ims.append(im)
cols = min(a.cols, len(ims)); filas = (len(ims) + cols - 1) // cols
hoja = Image.new("RGB", (cols * (a.ancho + 2), filas * (alto + 2)), "black")
for k, im in enumerate(ims):
    hoja.paste(im, ((k % cols) * (a.ancho + 2), (k // cols) * (alto + 2)))
hoja.save(a.salida, quality=88)
print(a.salida, f"({len(ims)} cuadros)")
