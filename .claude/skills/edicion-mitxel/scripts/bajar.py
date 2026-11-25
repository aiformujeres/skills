# Baja imagenes libres (Wikimedia Commons, Met Open Access, NASA) por API, sin cuenta ni costo.
# Uso: python -I bajar.py <proyecto> [lista.tsv]
#   sin lista: arma <proyecto>/broll/busquedas.tsv con las "busquedas" de cada ráfaga de plan.json (queda guardada).
# lista.tsv: slug <tab> fuente(wm|met|nasa) <tab> busqueda <tab> cantidad
#   el slug empieza con el id de la ráfaga en minúscula (r1icaro, r2lascaux...): rafagas.py busca los rellenos así.
# Wikimedia limita (429): hace pausas solas; el Art Institute de Chicago no anda (Cloudflare).
import json, os, sys, time, urllib.parse, urllib.request, re

UA = "broll-bajador/1.0"
_P = os.path.abspath(os.path.expanduser(sys.argv[1]))
B = os.path.join(_P, "broll")
if len(sys.argv) < 3:
    _pl = json.load(open(os.path.join(_P, "plan.json")))
    _filas = [b for r in _pl["rafagas"].values() for b in r.get("busquedas", [])]
    if not _filas:
        sys.exit("plan.json no tiene busquedas: completar rafagas.<id>.busquedas = [[slug, wm|met|nasa, búsqueda, n]]")
    os.makedirs(B, exist_ok=True)
    with open(os.path.join(B, "busquedas.tsv"), "w") as _f:
        for _b in _filas:
            _f.write("\t".join(str(x) for x in _b) + "\n")
    sys.argv.append(os.path.join(B, "busquedas.tsv"))
ORIG = os.path.join(B, "originales")
TSV = os.path.join(B, "fuentes.tsv")
os.makedirs(ORIG, exist_ok=True)
if not os.path.exists(TSV):
    open(TSV, "w").write("id\tfuente\ttitulo\tlicencia\tautor\turl_pagina\turl_imagen\n")
hechos = {l.split("\t")[0] for l in open(TSV)}


def get(url, binario=False, intentos=3):
    for i in range(intentos):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40)
            d = r.read()
            return d if binario else json.loads(d)
        except Exception as e:
            err = e
            time.sleep((12 if "429" in str(e) else 1.5) * (i + 1))
    print("  falla", url[:100], err)
    return None


def limpio(s):
    return re.sub(r"<[^>]+>", "", str(s or "")).replace("\t", " ").replace("\n", " ").strip()[:150]


LIC_OK = ("public domain", "pd", "cc0", "cc by", "cc-by", "no restrictions", "attribution")


def wm(q, n):
    u = ("https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6&format=json"
         "&prop=imageinfo&iiprop=url|extmetadata|mime&iiextmetadatafilter=LicenseShortName|Artist|ObjectName"
         "&iiurlwidth=1280&gsrlimit=%d&gsrsearch=%s" % (n * 3, urllib.parse.quote(q + " filetype:bitmap")))
    d = get(u)
    if not d or "query" not in d:
        return []
    pages = sorted(d["query"]["pages"].values(), key=lambda p: p.get("index", 99))
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("mime") not in ("image/jpeg", "image/png", "image/tiff"):
            continue
        md = ii.get("extmetadata", {})
        lic = limpio(md.get("LicenseShortName", {}).get("value"))
        if not any(k in lic.lower() for k in LIC_OK):
            continue
        out.append(dict(fuente="Wikimedia Commons", titulo=limpio(p["title"]), licencia=lic,
                        autor=limpio(md.get("Artist", {}).get("value")), pagina=ii.get("descriptionurl", ""),
                        img=ii.get("thumburl") or ii.get("url")))
        if len(out) >= n:
            break
    return out


def met(q, n):
    d = get("https://collectionapi.metmuseum.org/public/collection/v1.1/search?hasImages=true&limit=40&q="
            + urllib.parse.quote(q))
    out = []
    for oid in (d or {}).get("objectIDs", [])[:40]:
        o = get("https://collectionapi.metmuseum.org/public/collection/v1/objects/%d" % oid)
        if not o or not o.get("isPublicDomain") or not o.get("primaryImageSmall"):
            continue
        out.append(dict(fuente="Met Museum Open Access", titulo=limpio(o.get("title")), licencia="CC0 (dominio publico)",
                        autor=limpio(o.get("artistDisplayName") or o.get("culture")), pagina=o.get("objectURL", ""),
                        img=o["primaryImageSmall"]))
        if len(out) >= n:
            break
    return out


def nasa(q, n):
    d = get("https://images-api.nasa.gov/search?media_type=image&q=" + urllib.parse.quote(q))
    out = []
    for it in (d or {}).get("collection", {}).get("items", [])[: n * 2]:
        dd = it["data"][0]
        assets = get(it["href"]) or []
        img = next((a for a in assets if a.endswith("~medium.jpg")), None) or \
            next((a for a in assets if a.endswith("~orig.jpg")), None)
        if not img:
            continue
        out.append(dict(fuente="NASA Image Library", titulo=limpio(dd.get("title")), licencia="Dominio publico (NASA)",
                        autor="NASA", pagina="https://images.nasa.gov/details/" + dd["nasa_id"], img=img))
        if len(out) >= n:
            break
    return out


for linea in open(sys.argv[2]):
    if not linea.strip() or linea.startswith("#"):
        continue
    slug, fu, q, n = linea.rstrip("\n").split("\t")
    if any(h.startswith(slug + "_") for h in hechos):
        continue
    res = {"wm": wm, "met": met, "nasa": nasa}[fu](q, int(n))
    print(slug, fu, q, "->", len(res))
    for k, r in enumerate(res):
        iid = "%s_%d" % (slug, k + 1)
        if "wikimedia" in r["img"]:
            time.sleep(2.5)
        dat = get(r["img"].replace(" ", "%20"), binario=True, intentos=4)
        if not dat or len(dat) < 5000:
            continue
        ext = ".png" if dat[:4] == b"\x89PNG" else ".jpg"
        os.makedirs(os.path.join(ORIG, iid), exist_ok=True)
        open(os.path.join(ORIG, iid, "original" + ext), "wb").write(dat)
        with open(TSV, "a") as f:
            f.write("\t".join([iid, r["fuente"], r["titulo"], r["licencia"], r["autor"], r["pagina"], r["img"]]) + "\n")
        hechos.add(iid)
