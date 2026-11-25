#!/usr/bin/env python3
"""Busca clips de VIDEO gratis en Mixkit (licencia "Mixkit Stock Video Free License": uso comercial y publicidad, sin
atribución, sin clave) y arma una hoja de miniaturas. Prioridad de escenas desde el 19/10/26: video antes que foto quieta
(Leandro descartó fotos quietas con zoom lento). Solo deja los de licencia videoFree (descarta "Restricted").

uso: python3 -I buscar_mixkit.py <carpeta_nueva_vacia> "tema 1" ["tema 2" ...] [--n 8]
     tema = palabra de la URL de Mixkit (party, argument, school, audience, laughing, ...)
Deja <carpeta>/resultados.json (id, tema, título, página, mp4 720, licencia) y <carpeta>/hoja.jpg (miniaturas con número).
Bajar el elegido: curl -L <mp4_720> a su propia carpeta nueva en <T>/escenas/<nombre>/ y anotarlo en LICENCIAS.md.
"""
import json, re, sys, time, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

args = sys.argv[1:]
n = int(args[args.index("--n") + 1]) if "--n" in args else 8
if "--n" in args:
    i = args.index("--n"); del args[i:i + 2]
dest = Path(args[0]); dest.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (edicion-escenas)"}


def get(url, t=20):
    time.sleep(1.2)   # sin pausa Mixkit corta con 429 (19/10/26)
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t).read()


res = []
for tema in args[1:]:
    try:
        s = get(f"https://mixkit.co/free-stock-video/{tema}/").decode("utf8", "ignore")
    except Exception as e:
        print("fallo", tema, e, file=sys.stderr); continue
    slugs = list(dict.fromkeys(re.findall(r'/free-stock-video/([a-z0-9-]+-(\d+))/', s)))
    k = 0
    for slug, vid in slugs:
        if k >= n:
            break
        try:
            p = get(f"https://mixkit.co/free-stock-video/{slug}/").decode("utf8", "ignore")
        except Exception as e:
            print("fallo", slug, e, file=sys.stderr); continue
        lic = re.search(r'data-license="(\w+)"', p)
        lic = lic.group(1) if lic else "?"
        if lic != "videoFree":
            continue
        mp4 = f"https://assets.mixkit.co/videos/{vid}/{vid}-720.mp4"
        res.append({"n": len(res), "tema": tema, "id": vid, "titulo": slug.rsplit("-", 1)[0].replace("-", " "),
                    "pagina": f"https://mixkit.co/free-stock-video/{slug}/", "mp4_720": mp4,
                    "miniatura": f"https://assets.mixkit.co/videos/{vid}/{vid}-thumb-720-0.jpg",
                    "licencia": "Mixkit Stock Video Free License (https://mixkit.co/license/#videoFree)"})
        k += 1
json.dump(res, open(dest / "resultados.json", "w"), ensure_ascii=False, indent=1)
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 16)
ims = []
for r in res:
    p = dest / f"mini_{r['n']:03d}.img"
    try:
        p.write_bytes(get(r["miniatura"], 15)); im = Image.open(p).convert("RGB"); im.thumbnail((240, 240))
    except Exception:
        im = Image.new("RGB", (240, 135), "gray")
    c = Image.new("RGB", (240, 140), "black"); c.paste(im, ((240 - im.width) // 2, (140 - im.height) // 2))
    ImageDraw.Draw(c).rectangle([0, 0, 34, 18], fill="yellow"); ImageDraw.Draw(c).text((2, 1), str(r["n"]), fill="black", font=font)
    ims.append(c)
cols = 6
if ims:
    hoja = Image.new("RGB", (cols * 242, ((len(ims) + cols - 1) // cols) * 142), "black")
    for i, im in enumerate(ims):
        hoja.paste(im, ((i % cols) * 242, (i // cols) * 142))
    hoja.save(dest / "hoja.jpg", quality=85)
for r in res:
    print(r["n"], r["tema"], r["id"], r["titulo"][:70])
