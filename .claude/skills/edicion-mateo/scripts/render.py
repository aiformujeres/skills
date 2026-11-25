#!/usr/bin/env python3
"""Render estilo Mateo (plan en plan.py). La persona entera al 100 % (crudo vertical nativo, sin reencuadre); lo de
arriba (clip, chica, racimo) va detrás de ella con su recorte de Vision (tmp/mascaras); las fotos de abajo van encima,
quietas, sin borde ni sombra; subtítulo blanco con contorno, una línea, debajo del mentón.
Un cambio, un cuadro: cada imagen entra en el cuadro en que arranca un bloque de subtítulo, y el bloque que arranca
justo después de un corte se corre al cuadro del corte.
Frena antes de renderizar si a un cuadro con algo ARRIBA le falta la máscara (correr mascaras.py).
~/.local/share/demucs-venv/bin/python render.py               -> tmp/video.mp4 (sin audio)
~/.local/share/demucs-venv/bin/python render.py maqueta [s...] -> ../control/maqueta/ (cuadros sueltos, sin render)
~/.local/share/demucs-venv/bin/python render.py linea         -> imprime la línea de tiempo (y avisa máscaras faltantes)"""
import json, random, subprocess, sys

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
from pathlib import Path

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps

import linea as L
import plan as P
from imagenes import nombre
from comun import AQUI, W, H, FPS, FPS_STR

N = L.N
PAL = L.PALABRAS
CORTES = L.CORTES
ARRIBA = {"clip", "chica", "r0", "r1", "r2"}
# plan.py (opcionales): RESALTAR {palabra: texto} cambia cómo se ve una palabra de la ÚLTIMA frase (el CTA; Manu:
# {"resistencia": "«RESISTENCIA»"}); CORTAR_ANTES {palabras}: en la última frase, un bloque nuevo arranca en cada una
RESALTAR = {k.lower(): v for k, v in getattr(P, "RESALTAR", {}).items()}
CORTAR_ANTES = {k.lower() for k in getattr(P, "CORTAR_ANTES", ())}


def fr(t):
    return int(round(t * FPS))


def limpio(s):
    return s.lower().strip(",.¿?¡!«»")


# ---------- frases -> palabras ----------
FRASES, i = [], 0
for jn, (frase, forma, cartas) in enumerate(P.JUEGOS):
    n = len(frase.split())
    got = [limpio(PAL[k]["w"]) for k in range(i, i + n)]
    assert got == [limpio(x) for x in frase.split()], (jn, frase, [PAL[k]["w"] for k in range(i, i + n)])
    FRASES.append((i, i + n))
    i += n
assert i == len(PAL), (i, len(PAL))

# palabra con la que arranca cada pieza después de un corte: ahí tiene que arrancar un bloque
PALABRA_CORTE = {}
for c in CORTES[1:]:
    k = next(k for k, w in enumerate(PAL) if fr(w["t"]) >= c - 1)
    PALABRA_CORTE[k] = c


def disparos(jn):
    i0, i1 = FRASES[jn]
    out, busca = {}, i0
    for palabra, lugar, img in P.JUEGOS[jn][2]:
        k = next(x for x in range(busca, i1) if limpio(PAL[x]["w"]) == palabra.lower())
        out.setdefault(k, []).append((lugar, img))
        busca = k + 1 if k > i0 or lugar != "clip" else k + 1
    return out


# ---------- bloques de subtítulo ----------
def texto(k, jn):
    w = PAL[k]["w"]
    if jn == len(P.JUEGOS) - 1 and limpio(w) in RESALTAR:
        return RESALTAR[limpio(w)]
    return w


DEBILES = {"de", "la", "el", "los", "las", "que", "a", "y", "en", "con", "tu", "un", "una", "por", "para", "del", "al", "lo",
           "te", "se", "no", "es", "si", "mi", "este", "esa", "ese", "como", "le"}


def partir_tramo(ks):
    """Partición de menor costo de las palabras ks en bloques (programación dinámica)."""
    n = len(ks)
    mejor = [0.0] + [1e9] * n
    desde = [0] * (n + 1)
    for q in range(1, n + 1):
        for p in range(max(0, q - 4), q):
            g = ks[p:q]
            letras = len(" ".join(limpio(PAL[k]["w"]) for k in g))
            if letras > 26 and len(g) > 1:
                continue
            c = 1.0 + {1: 1.2, 2: 0.3, 3: 0.0, 4: 0.2}[len(g)] - (1.2 if n == 1 else 0)
            ult = PAL[g[-1]]["w"]
            if q < n:
                if ult[-1] in ",.":
                    c -= 1.5
                elif limpio(ult) in DEBILES:
                    c += 2.0
            if p > 0 and limpio(PAL[g[0]]["w"]) in DEBILES:
                c -= 0.3
            # tiempo de lectura: un bloque de menos de 8 cuadros es un destello; menos de 12, corto
            sig = ks[q] if q < n else ks[-1] + 1
            dura = (fr(PAL[sig]["t"]) if sig < len(PAL) else N) - fr(PAL[g[0]]["t"])
            c += 3.0 if dura < 8 else 0.8 if dura < 12 else 0
            if mejor[p] + c < mejor[q]:
                mejor[q], desde[q] = mejor[p] + c, p
    out, q = [], n
    while q > 0:
        out.append(ks[desde[q]:q]); q = desde[q]
    return out[::-1]


def armar_bloques():
    bloques = []
    for jn, (i0, i1) in enumerate(FRASES):
        forzar = set(disparos(jn)) | {k for k in PALABRA_CORTE if i0 <= k < i1} | {i0}
        if jn == len(P.JUEGOS) - 1:
            forzar |= {k for k in range(i0, i1) if limpio(PAL[k]["w"]) in CORTAR_ANTES}
        # tramos entre palabras forzadas; cada tramo se parte en bloques de 1-4 palabras (hasta 24 letras) eligiendo
        # los cortes más naturales: después de coma o punto sí, después de "de", "la", "que"... no
        cortes_f = sorted(forzar) + [i1]
        limpio_g = []
        for t0, t1 in zip(cortes_f, cortes_f[1:]):
            limpio_g += partir_tramo(list(range(t0, t1)))
        for g in limpio_g:
            wf = fr(PAL[g[0]]["t"])
            # se engancha al corte de su pieza, salvo que ese corte ya sea el del bloque anterior
            cerca = [c for c in CORTES if wf - 8 <= c <= wf + 2 and (not bloques or c > bloques[-1]["a"] + 6)]
            a = max(cerca) if cerca else wf - 2
            if bloques:
                a = max(a, bloques[-1]["a"] + 2)
            bloques.append({"a": a, "i0": g[0], "i1": g[-1] + 1, "jn": jn,
                            "texto": " ".join(texto(k, jn) for k in g).rstrip(",.")})
    bloques[0]["a"] = 0
    # lo que igual queda de menos de 8 cuadros (una palabra sola antes de un corte) se une al bloque siguiente de su
    # frase; la imagen de ese corte entra igual en el corte (armar)
    k = 0
    while k + 1 < len(bloques):
        b, s = bloques[k], bloques[k + 1]
        if s["a"] - b["a"] < 8 and s["jn"] == b["jn"]:
            b["i1"], b["texto"] = s["i1"], b["texto"] + " " + s["texto"]
            del bloques[k + 1]
        else:
            k += 1
    for k, b in enumerate(bloques):
        b["b"] = bloques[k + 1]["a"] if k + 1 < len(bloques) else N
    return bloques


SUBS = armar_bloques()


def bloque_de(k):
    return next(b for b in SUBS if b["i0"] <= k < b["i1"])


# ---------- movimiento de las manos (para elegir el lado de las fotos de abajo) ----------
MOV = np.load(AQUI / "tmp/mov.npy").astype(np.float32)     # (cuadros de cámara, 96, 54), celdas de 20 px


def movimiento(caja, n0, n1):
    x0, y0, x1, y1 = [v // 20 for v in caja]
    ks = sorted({L.cuadro_camara(n) for n in range(n0, n1, 3)})
    return float(MOV[ks, y0:y1, x0:x1].sum()) / max(1, len(ks))


def caja_de(lugar, espejo, rnd):
    x0, y0, x1, y1 = P.LUGARES[lugar if not lugar.startswith("rafaga") else "rafaga"]
    if espejo:
        x0, x1 = W - x1, W - x0
    s = 1 + rnd.uniform(-0.06, 0.06) if lugar != "clip" else 1 + rnd.uniform(-0.02, 0.02)
    w, h = int((x1 - x0) * s), int((y1 - y0) * s)
    dx, dy = (rnd.randint(-20, 20), rnd.randint(-10, 10)) if lugar != "clip" else (rnd.randint(-15, 15), rnd.randint(-6, 6))
    x0 = min(max(30, x0 + dx + ((x1 - x0) - w) // 2), W - 30 - w)
    y0 = min(max(100, y0 + dy), 1720 - h)
    return (x0, y0, x0 + w, y0 + h)


# ---------- juegos ----------
def armar():
    juegos, entradas = [], []
    for jn, (i0, i1) in enumerate(FRASES):
        juegos.append({"a": bloque_de(i0)["a"], "jn": jn, "frase": P.JUEGOS[jn][0], "forma": P.JUEGOS[jn][1]})
    for k, j in enumerate(juegos):
        j["b"] = juegos[k + 1]["a"] if k + 1 < len(juegos) else N
    for jn, j in enumerate(juegos):
        rnd = random.Random(jn * 7 + 3)
        cartas = [(k, lugar, img) for k, v in disparos(jn).items() for lugar, img in v]
        # lado: alterna, salvo que el otro lado tenga claramente menos movimiento de manos
        abajo = [l for _, l, _ in cartas if l not in ARRIBA and not l.startswith("rafaga")]
        espejo = jn % 2 == 1
        if abajo:
            m = [sum(movimiento(caja_de(l, e, random.Random(0)), j["a"], j["b"]) for l in abajo) for e in (False, True)]
            if m[not espejo] < 0.75 * m[espejo]:
                espejo = not espejo
        j["espejo"] = espejo
        for k, lugar, img in cartas:
            a = j["a"] if k == FRASES[jn][0] else PALABRA_CORTE.get(k, bloque_de(k)["a"])
            caja = caja_de(lugar, espejo, rnd)
            if lugar == "rafaga":
                for r, im in enumerate(img):
                    dx = 80 * r * (-1 if espejo else 1)
                    entradas.append({"a": a + 3 * r, "b": j["b"], "lugar": f"rafaga{r}", "img": im,
                                     "caja": (caja[0] + dx, caja[1] + 10 * r, caja[2] + dx, caja[3] + 10 * r)})
                continue
            entradas.append({"a": a, "b": j["b"], "lugar": lugar, "img": img, "caja": caja})
    return juegos, entradas


JUEGOS, ENTRADAS = armar()

# ---------- dibujo ----------
SF = "/System/Library/Fonts/SFNS.ttf"


def fuente(cap, peso="Semibold"):
    f = ImageFont.truetype(SF, 100)
    f.set_variation_by_name(peso)
    b = f.getbbox("H")
    f = ImageFont.truetype(SF, round(100 * cap / (b[3] - b[1])))
    f.set_variation_by_name(peso)
    return f


F_SUB = fuente(P.SUB["cap"])
CACHE_FOTO, CACHE_CLIP, CACHE_SUB = {}, {}, {}


def recorte(im, w, h, fy=0.42):
    """im (PIL) recortada al formato w:h (centrada en x, un poco arriba en y) y llevada a w x h."""
    a, b = im.size
    r = w / h
    if a / b > r:
        nw = int(b * r); im = im.crop(((a - nw) // 2, 0, (a - nw) // 2 + nw, b))
    else:
        nh = int(a / r); y0 = int((b - nh) * fy); im = im.crop((0, y0, a, y0 + nh))
    return im.resize((w, h), Image.LANCZOS)


def foto(spec, w, h):
    clave = (spec, w, h)
    if clave not in CACHE_FOTO:
        p = AQUI / nombre(spec)
        if p.exists():
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
            CACHE_FOTO[clave] = np.asarray(recorte(im, w, h))
        else:
            CACHE_FOTO[clave] = np.full((h, w, 3), 120, np.uint8)
    return CACHE_FOTO[clave]


def clip(spec, w, h, i):
    clave = (spec, w, h)
    if clave not in CACHE_CLIP:
        CACHE_CLIP.clear()
        cap, cuadros = cv2.VideoCapture(str(AQUI / nombre(spec))), []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            cuadros.append(np.asarray(recorte(Image.fromarray(f[..., ::-1]), w, h, 0.5)))
        CACHE_CLIP[clave] = cuadros or [np.full((h, w, 3), 90, np.uint8)]
    c = CACHE_CLIP[clave]
    return c[min(i, len(c) - 1)]


def subtitulo(txt):
    if txt not in CACHE_SUB:
        f, cap = F_SUB, P.SUB["cap"]
        d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        while d.textlength(txt, font=f) > P.SUB["ancho"]:
            cap -= 1; f = fuente(cap)
        c = Image.new("RGBA", (W, 140), (0, 0, 0, 0))
        ImageDraw.Draw(c).text((P.SUB["x"], 100), txt, font=f, fill=(250, 250, 250, 255), stroke_width=3,
                               stroke_fill=(0, 0, 0, 255), anchor="ms")
        a = np.asarray(c).astype(np.float32)
        CACHE_SUB[txt] = (a[..., :3], a[..., 3:4] / 255)
    return CACHE_SUB[txt]


_MASC = {}


def mascara(k):
    """Recorte de la persona en el cuadro k de la cámara, suavizado con los vecinos (sin parpadeo en el borde)."""
    def una(q):
        if q not in _MASC:
            p = AQUI / f"tmp/mascaras/{q:05d}.png"
            m = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE) if p.exists() else None
            _MASC[q] = None if m is None else m.astype(np.float32) / 255
            if len(_MASC) > 12:
                _MASC.pop(next(iter(_MASC)))
        return _MASC[q]
    if una(k) is None:
        # antes devolvía ceros y la foto de arriba tapaba la cara (v4 de Manu, 1:07): ahora frena
        raise SystemExit(f"falta la máscara tmp/mascaras/{k:05d}.png (cuadro de cámara {k}): corré mascaras.py")
    ms = [m for m in (una(k - 1), una(k), una(k), una(k + 1)) if m is not None]
    return cv2.GaussianBlur(sum(ms) / len(ms), (0, 0), 1.2)


def visibles(n):
    ultimo = {}
    for e in sorted((e for e in ENTRADAS if e["a"] <= n < e["b"]), key=lambda e: e["a"]):
        ultimo[e["lugar"]] = e                         # mismo lugar: la nueva reemplaza (como Mateo)
    return sorted(ultimo.values(), key=lambda e: e["a"])


def componer(base, n, k):
    out = base.copy()
    vis = visibles(n)
    arriba = [e for e in vis if e["lugar"] in ARRIBA]
    if arriba:
        y0 = min(e["caja"][1] for e in arriba); y1 = max(e["caja"][3] for e in arriba)
        for e in arriba:
            x0, ya, x1, yb = e["caja"]
            im = clip(e["img"], x1 - x0, yb - ya, n - e["a"]) if e["img"].startswith("c:") else foto(e["img"], x1 - x0, yb - ya)
            out[ya:yb, x0:x1] = im
        m = mascara(k)[y0:y1, :, None]
        out[y0:y1] = (out[y0:y1] * (1 - m) + base[y0:y1] * m).astype(np.uint8)
    for e in vis:
        if e["lugar"] in ARRIBA:
            continue
        x0, y0, x1, y1 = e["caja"]
        out[y0:y1, x0:x1] = foto(e["img"], x1 - x0, y1 - y0)
    sub = next((b["texto"] for b in SUBS if b["a"] <= n < b["b"]), None)
    if sub:
        rgb, al = subtitulo(sub)
        y = P.SUB["base"] - 100
        out[y:y + 140] = (out[y:y + 140] * (1 - al) + rgb * al).astype(np.uint8)
    return out


def leer_crudo(ultimo):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(L.CRUDO), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         stdout=subprocess.PIPE)
    k, tam = 0, W * H * 3
    while k <= ultimo:
        b = p.stdout.read(tam)
        if len(b) < tam:
            break
        yield k, np.frombuffer(b, np.uint8).reshape(H, W, 3)
        k += 1
    p.terminate()


def faltan_mascaras():
    """Cuadros de cámara con algo ARRIBA y sin máscara."""
    ks = {L.cuadro_camara(n) for n in range(N) if any(e["lugar"] in ARRIBA for e in visibles(n))}
    return sorted(k for k in ks if not (AQUI / f"tmp/mascaras/{k:05d}.png").exists())


def main():
    falta = faltan_mascaras()
    if falta:
        raise SystemExit(f"faltan {len(falta)} máscaras de cuadros con algo arriba (la foto taparía la cara): "
                         f"corré mascaras.py antes del render. Primeros: {falta[:10]}")
    salida = AQUI / "tmp/video.mp4"
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", FPS_STR, "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt",
                            "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                            str(salida)], stdin=subprocess.PIPE)
    necesarios = {}
    for n in range(N):
        necesarios.setdefault(L.cuadro_camara(n), []).append(n)
    orden = [L.cuadro_camara(n) for n in range(N)]
    assert all(a <= b for a, b in zip(orden, orden[1:])), "el mapa vuelve atrás"
    escritos = 0
    for k, f in leer_crudo(max(necesarios)):
        for n in necesarios.get(k, []):
            enc.stdin.write(componer(f, n, k).tobytes())
            escritos += 1
            if escritos % 300 == 0:
                print(f"{escritos}/{N}", flush=True)
    enc.stdin.close(); enc.wait()
    print(f"{escritos} de {N} cuadros -> {salida}")


def linea():
    for j in JUEGOS:
        print(f"{j['a'] / FPS:6.2f}-{j['b'] / FPS:6.2f} {j['forma']:15s} {'E' if j['espejo'] else ' '} «{j['frase']}»")
        for e in ENTRADAS:
            if j["a"] <= e["a"] < j["b"]:
                print(f"              {e['a'] / FPS:6.2f}  {e['lugar']:8s} {e['img']:12s} {e['caja']}")
        for b in SUBS:
            if j["a"] <= b["a"] < j["b"]:
                print(f"                     {b['a'] / FPS:6.2f}  | {b['texto']}")
    cambios = {e["a"] for e in ENTRADAS} | {j["a"] for j in JUEGOS}
    subs = {b["a"] for b in SUBS}
    tapados = [c for c in CORTES[1:] if c in cambios]
    print("cortes con cambio de imagen o de frase:", len(tapados), "de", len(CORTES) - 1,
          " sin:", [round(c / FPS, 2) for c in CORTES[1:] if c not in cambios])
    print("imágenes que entran con un bloque de subtítulo:", sum(1 for e in ENTRADAS if e["a"] in subs), "de", len(ENTRADAS))
    print("bloques:", len(SUBS), " palabras por bloque (mediana):", sorted(b["i1"] - b["i0"] for b in SUBS)[len(SUBS) // 2])
    print("juegos:", len(JUEGOS), " imágenes:", len(ENTRADAS), f" una cada {N / FPS / max(1, len(ENTRADAS)):.2f} s")
    falta = faltan_mascaras()
    print("máscaras de cuadros con algo arriba:", "todas" if not falta else f"FALTAN {len(falta)} (correr mascaras.py)")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "maqueta":
        d = AQUI.parent / "control/maqueta"; d.mkdir(parents=True, exist_ok=True)
        for s in [float(x) for x in sys.argv[2:]] or [(j["b"] - 4) / FPS for j in JUEGOS]:
            n = int(round(s * FPS)); k = L.cuadro_camara(n)
            base = np.asarray(Image.open(AQUI / f"tmp/cuadros/{k:05d}.jpg").convert("RGB"))
            Image.fromarray(componer(base, n, k)).save(d / f"m_{s:05.2f}.jpg", quality=88)
        print("ok", d)
    elif len(sys.argv) > 1 and sys.argv[1] == "linea":
        linea()
    else:
        main()
