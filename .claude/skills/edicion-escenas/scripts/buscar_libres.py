#!/usr/bin/env python3
"""Busca fotos libres para anuncios (dominio público o CC0) en Wikimedia Commons y Openverse (Flickr PD, etc.) y arma
una hoja de miniaturas para elegir. Nada pago, sin clave.

uso: python3 -I buscar_libres.py <carpeta_nueva_vacia> "consulta 1" ["consulta 2" ...] [--n 8] [--min-alto 1400] [--video]
--video: solo videos de Commons (prioridad desde el 19/10: Leandro descartó fotos quietas con zoom lento).
Deja <carpeta>/resultados.json (licencia, autor, URL de la página y del original, tamaño) y <carpeta>/hoja.jpg
(cada miniatura con su número). Solo baja miniaturas; el original se baja después con bajar_libre.py.
"""
import json, sys, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

args = [a for a in sys.argv[1:] if a != "--video"]
VIDEO = "--video" in sys.argv
n = int(args[args.index("--n") + 1]) if "--n" in args else 8
min_alto = int(args[args.index("--min-alto") + 1]) if "--min-alto" in args else 1400
for f in ("--n", "--min-alto"):
    if f in args:
        i = args.index(f); del args[i:i + 2]
dest = Path(args[0]); dest.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "edicion-escenas/1.0 (busqueda de fotos libres)"}
res = []


def openverse(q):
    url = "https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(
        {"q": q, "license": "cc0,pdm", "page_size": 20, "mature": "false"})
    d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20))
    for r in d.get("results", []):
        yield {"licencia": r["license"], "version": r.get("license_version"), "autor": r.get("creator"),
               "titulo": r.get("title"), "fuente": r.get("source"), "pagina": r.get("foreign_landing_url"),
               "original": r.get("url"), "w": r.get("width"), "h": r.get("height") or 0, "miniatura": r.get("thumbnail")}


def commons(q):
    # Wikimedia Commons directo (Openverse a veces tarda > 2 min): solo dominio público o CC0
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "query", "format": "json", "generator": "search", "gsrsearch": q + (" filetype:video" if VIDEO else " filetype:bitmap"),
         "gsrnamespace": 6, "gsrlimit": 40, "prop": "imageinfo", "iiprop": "url|size|extmetadata|mediatype",
         "iiurlwidth": 300})
    d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20))
    for pg in (d.get("query", {}).get("pages", {}) or {}).values():
        ii = pg["imageinfo"][0]; m = ii.get("extmetadata", {})
        lic = (m.get("LicenseShortName", {}).get("value") or "")
        if not any(k in lic.lower() for k in ("public domain", "cc0", "pd")):
            continue
        yield {"licencia": lic, "version": "", "autor": (m.get("Artist", {}).get("value") or "")[:120],
               "titulo": pg["title"], "fuente": "wikimedia commons", "pagina": ii.get("descriptionurl"),
               "original": ii.get("url"), "w": ii.get("width"), "h": ii.get("height") or 0, "miniatura": ii.get("thumburl"), "dur": ii.get("duration")}


for q in args[1:]:
    for fuente in ((commons,) if VIDEO else (commons, openverse)):
        k = 0
        try:
            for r in fuente(q):
                if r["h"] < min_alto:
                    continue
                res.append({"n": len(res), "q": q, **r})
                k += 1
                if k >= n:
                    break
        except Exception as e:
            print("fallo", fuente.__name__, q, e, file=sys.stderr)
json.dump(res, open(dest / "resultados.json", "w"), ensure_ascii=False, indent=1)
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 16)
ims = []
for r in res:
    p = dest / f"mini_{r['n']:03d}.img"
    try:
        p.write_bytes(urllib.request.urlopen(urllib.request.Request(r["miniatura"], headers=UA), timeout=15).read())
        im = Image.open(p).convert("RGB"); im.thumbnail((200, 200))
    except Exception:
        im = Image.new("RGB", (200, 150), "gray")
    c = Image.new("RGB", (200, 200), "black"); c.paste(im, ((200 - im.width) // 2, (200 - im.height) // 2))
    dr = ImageDraw.Draw(c); dr.rectangle([0, 0, 90, 18], fill="yellow")
    dr.text((2, 1), f"{r['n']} {r['h']}", fill="black", font=font)
    ims.append(c)
cols = 8
hoja = Image.new("RGB", (cols * 202, ((len(ims) + cols - 1) // cols) * 202), "black")
for i, im in enumerate(ims):
    hoja.paste(im, ((i % cols) * 202, (i // cols) * 202))
hoja.save(dest / "hoja.jpg", quality=85)
for r in res:
    print(r["n"], r["q"][:18], r["licencia"], f"{r['w']}x{r['h']}", r.get("dur") or "", r["fuente"], (r["titulo"] or "")[:50])
