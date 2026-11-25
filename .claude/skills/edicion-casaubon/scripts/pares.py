#!/usr/bin/env python3
"""Paso 6 de edicion-casaubon: la hoja de pares, un cuadro de Manuel al lado de uno nuestro por tipo de pantalla, ANTES
de renderizar el video entero (en Barsol y John la distancia de escala se vio recién en el video).

uso: ~/.local/share/demucs-venv/bin/python pares.py <T>/casaubon [t1,t2,...]
Sin tiempos elige solo: el primer cuadro con todo el texto adentro de cada tipo de pantalla, el pico de un destello y el
CTA fijo. Deja pares/<n>.jpg y "Pares - Manuel vs nuestro.jpg" con la zona segura marcada en rojo."""
import json, shutil, subprocess, sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

C = Path(sys.argv[1]).expanduser().resolve()
REF = Path(__file__).resolve().parent.parent / "referencia/capturas"
D = json.load(open(C / "remotion/src/datos.json"))
FPS = D["fps"]

elegidos = []   # (nombre, captura de Manuel, segundo)
if len(sys.argv) > 2:
    elegidos = [(f"t {x}", None, float(x)) for x in sys.argv[2].split(",")]
else:
    vistos = {}
    for p in D["pantallas"]:
        tipo = p["tipo"]
        bl = p.get("bloques") or [{"t0": it["t0"], "t1": it["t1"], "lineas": it["lineas"]} for it in p.get("items", [])]
        if not bl:
            continue
        cta = next((b for b in bl if isinstance(b.get("cta"), dict)), None)
        if cta and "cta" not in vistos:
            # un cuadro con la palabra ya fija (entra en 21 cuadros) y una línea chica adentro, no en el hueco entre dos
            t_cta = cta["cta"]["t"] + 0.8
            for b in (b for b in bl if b.get("cta") and b["t1"] > t_cta):
                tm = max(t_cta, max(l["t"] for l in b["lineas"]) + 0.3)
                if tm < b["t1"] - 0.05:
                    vistos["cta"] = ("CTA fijo", "cta.jpg", tm)
                    break
        if tipo in vistos and tipo not in ("color", "palabra"):
            continue
        n = sum(1 for k in vistos if k.startswith(tipo))
        if n >= 2:
            continue
        b = max(bl, key=lambda b: len(b["lineas"]))
        tm = min(b["t1"] - 0.1, max(l["t"] for l in b["lineas"]) + 0.35)
        ref = {"split": "split.jpg", "camara": "camara.jpg", "color": ["color.jpg", "color_2.jpg"][n],
               "palabra": ["palabra.jpg", "palabra_2.jpg"][n], "lista": "lista.jpg", "broll": "broll.jpg"}[tipo]
        vistos[tipo if n == 0 else f"{tipo}_{n}"] = (tipo.replace("camara", "cámara").replace("split", "hook partido"), ref, tm)
    if D["destellos"]:
        d = D["destellos"][len(D["destellos"]) // 2]
        # el cuadro del pico (perfil de 4: índice 1; de 6: índice 2), que es el que se compara con el de Manuel
        pico = round(d["t"] * FPS) - d["cuadros"] // 2 + (1 if d["cuadros"] == 4 else 2)
        vistos["destello"] = ("destello", "destello.jpg", pico / FPS)
    orden = ["split", "destello", "camara", "color", "color_1", "palabra", "palabra_1", "lista", "broll", "cta"]
    elegidos = [vistos[k] for k in orden if k in vistos]

# stills: un solo bundle y borrarlo al terminar (memoria remotion-llena-el-disco)
bun = C / "bundle_pares"
shutil.rmtree(bun, ignore_errors=True)
(C / "pares").mkdir(exist_ok=True)
try:
    subprocess.run(["npx", "remotion", "bundle", "src/index.ts", "--out-dir", str(bun)], cwd=C / "remotion", check=True,
                   capture_output=True)
    for nom, ref, tm in elegidos:
        fr = int(round(tm * FPS))
        subprocess.run(["npx", "remotion", "still", str(bun), "Casaubon", str(C / f"pares/{fr}.jpg"), f"--frame={fr}",
                        "--image-format=jpeg", "--log=error"], cwd=C / "remotion", check=True)
finally:
    shutil.rmtree(bun, ignore_errors=True)

W_, H_ = 300, 533
f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 18)
cols = 5
filas = (len(elegidos) + cols - 1) // cols
im = Image.new("RGB", (cols * (2 * W_ + 20), filas * (H_ + 34)), (25, 25, 25))
d = ImageDraw.Draw(im)
for k, (nom, ref, tm) in enumerate(elegidos):
    x, y = (k % cols) * (2 * W_ + 20), (k // cols) * (H_ + 34)
    srcs = [REF / ref if ref else None, C / f"pares/{int(round(tm * FPS))}.jpg"]
    for j, src in enumerate(srcs):
        if src is None or not src.exists():
            continue
        t_ = Image.open(src).convert("RGB").resize((W_, H_))
        dd = ImageDraw.Draw(t_)
        dd.rectangle([65 * W_ / 1080, 270 * H_ / 1920, 1015 * W_ / 1080, 1248 * H_ / 1920], outline=(255, 60, 60))
        im.paste(t_, (x + j * W_, y + 30))
    d.text((x + 4, y + 6), f"{nom} ({tm:.1f} s): Manuel | nuestro", fill="white", font=f)
im.save(C / "Pares - Manuel vs nuestro.jpg", quality=88)
print(f"{len(elegidos)} pares -> {C / 'Pares - Manuel vs nuestro.jpg'}")
