#!/usr/bin/env python3
"""B-roll gratis de Mixkit (licencia libre, sin cuenta ni key) para el nivel compleja.

uso:
  python3 broll.py buscar <carpeta> "public speaking" "business meeting" ...   # lista id, título y portada por tema
  python3 broll.py bajar <carpeta> <id> [<id> ...]                             # baja el 720p a <carpeta>/<id>.mp4
  python3 broll.py hoja <carpeta> <salida.jpg>                                 # portadas de lo listado, con id

<carpeta> lleva `lista.tsv` (lo buscado) y `usadas.txt` (ids ya puestos en un clip: ninguno se repite en la tanda,
piezas/VARIEDAD_TANDA.md). `bajar` se niega a bajar un id que ya está en usadas.txt de la carpeta o en el
`usadas.txt` global de la skill (otros clips, otras tandas).
"""
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0)"}
GLOBAL = Path(__file__).resolve().parent.parent / "broll_usadas.txt"


def leer(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf8", "ignore")


def buscar(carpeta, temas, paginas=2):
    carpeta.mkdir(parents=True, exist_ok=True)
    lista = carpeta / "lista.tsv"
    vistos = {l.split("\t")[0] for l in lista.read_text().splitlines()} if lista.exists() else set()
    filas = []
    for tema in temas:
        slug = re.sub(r"[^a-z0-9]+", "-", tema.lower()).strip("-")
        for p in range(1, paginas + 1):
            url = f"https://mixkit.co/free-stock-video/{slug}/" + (f"?page={p}" if p > 1 else "")
            try:
                h = leer(url)
            except Exception as e:
                print(f"{tema} p{p}: {e}")
                break
            hall = 0
            for m in re.finditer(r'item-grid--video-player-item-id-value="(\d+)"', h):
                i = m.group(1)
                seg = h[m.start():m.start() + 3000]
                t = re.search(r'alt="([^"]*)"', seg) or re.search(r'title="([^"]*)"', seg)
                titulo = t.group(1).strip() if t else ""
                hall += 1
                if i in vistos:
                    continue
                vistos.add(i); filas.append((i, tema, titulo))
            if hall < 20:
                break
    with open(lista, "a") as f:
        for i, tema, titulo in filas:
            f.write(f"{i}\t{tema}\t{titulo}\n")
            print(f"{i}\t{tema}\t{titulo}")
    print(f"{len(filas)} nuevos en {lista}")


def usadas(carpeta):
    s = set()
    for u in (carpeta / "usadas.txt", GLOBAL):
        if u.exists():
            s |= {l.split()[0] for l in u.read_text().splitlines() if l.strip()}
    return s


def bajar(carpeta, ids):
    ya = usadas(carpeta)
    for i in ids:
        if i in ya:
            print(f"{i}: ya usado en otro clip, elegir otro"); continue
        out = carpeta / f"{i}.mp4"
        if not out.exists():
            for q in ("720", "1080", "360"):
                r = subprocess.run(["curl", "-sfL", "-A", UA["User-Agent"], "-o", str(out),
                                    f"https://assets.mixkit.co/videos/{i}/{i}-{q}.mp4"])
                if r.returncode == 0 and out.stat().st_size > 50e3:
                    break
        print(f"{i}: {out.stat().st_size / 1e6:.1f} MB" if out.exists() else f"{i}: no bajó")


def hoja(carpeta, salida, ancho=200, cols=8):
    from PIL import Image, ImageDraw
    filas = [l.split("\t") for l in (carpeta / "lista.tsv").read_text().splitlines()]
    tmp = carpeta / "_portadas"; tmp.mkdir(exist_ok=True)
    ims = []
    for i, tema, titulo in filas:
        p = tmp / f"{i}.jpg"
        if not p.exists():
            subprocess.run(["curl", "-sfL", "-o", str(p), f"https://assets.mixkit.co/videos/{i}/{i}-thumb-360-0.jpg"])
        try:
            im = Image.open(p).convert("RGB")
        except Exception:
            continue
        im = im.resize((ancho, round(im.height * ancho / im.width)))
        d = ImageDraw.Draw(im); d.rectangle([0, 0, ancho, 14], fill=(255, 230, 0)); d.text((2, 1), f"{i} {titulo[:28]}", fill=(0, 0, 0))
        ims.append(im)
    alto = max(im.height for im in ims)
    lienzo = Image.new("RGB", (cols * ancho, -(-len(ims) // cols) * alto))
    for k, im in enumerate(ims):
        lienzo.paste(im, ((k % cols) * ancho, (k // cols) * alto))
    lienzo.save(salida, quality=85)
    print(salida)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    c = Path(sys.argv[2]).expanduser()
    {"buscar": lambda: buscar(c, sys.argv[3:]), "bajar": lambda: bajar(c, sys.argv[3:]),
     "hoja": lambda: hoja(c, sys.argv[3])}[sys.argv[1]]()
