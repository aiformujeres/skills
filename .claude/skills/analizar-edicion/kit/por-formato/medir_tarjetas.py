#!/usr/bin/env python3
"""Mide cada tarjeta a resolucion completa.
Uso: python medir_tarjetas.py <video> <tarjetas.json> <salida.json> <limpio1,limpio2>
tarjetas.json: [{"id":1,"a":4,"b":128,"modo":"entrada|limpio","zona":"...","aprox":[x0,y0,x1,y1]}]
  a = primer cuadro con la tarjeta, b = primer cuadro sin ella.
  modo entrada: la mascara sale de |F[a]-F[a-1]| (la tarjeta entra sola sobre lo que habia).
  modo limpio:  la mascara sale de |F[a]-fondo limpio| (la tarjeta entra en un cambio de juego, con la pantalla limpia).
Salida por tarjeta: bbox exacto (bordes por escalon de color), animacion de entrada (dif F[a] vs F[a+1..3]),
movimiento interno (dif F[a+2] vs F[b-2] en la parte que no tapa otra tarjeta), borde/sombra (anillo de 6 px)."""
import sys, json, subprocess
import numpy as np

v, tj, out = sys.argv[1], sys.argv[2], sys.argv[3]
limpios = [int(a) for a in sys.argv[4].split(",")]
T = json.load(open(tj))
W, H = 1080, 1920
need = {}
def pide(f, c):
    need.setdefault(f, []).append(c)
M = 120
for c in T:
    x0, y0, x1, y1 = c["aprox"]
    c["R"] = [max(0, x0 - M), max(0, y0 - M), min(W, x1 + M), min(H, y1 + M)]
    for f in (c["a"] - 1, c["a"], c["a"] + 1, c["a"] + 2, c["a"] + 3, c["b"] - 2, c["b"] - 1, c["b"]):
        if 0 <= f:
            pide(f, c["id"])
crops = {}
full = {}
p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", v, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                     stdout=subprocess.PIPE, bufsize=10 ** 8)
n = W * H * 3; i = 0
byid = {c["id"]: c for c in T}
while True:
    b = p.stdout.read(n)
    if len(b) < n:
        break
    if i in need or i in limpios:
        F = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        if i in limpios:
            full[i] = F.copy()
        for cid in need.get(i, []):
            x0, y0, x1, y1 = byid[cid]["R"]
            crops[(cid, i)] = F[y0:y1, x0:x1].copy()
    i += 1
p.wait()
nfr = i
print("cuadros", nfr)

LUT = (255 * (np.arange(256) / 255.0) ** (1 / 2.2)).astype(np.uint8)
def mx(a, b):
    return np.abs(LUT[a].astype(np.int16) - LUT[b].astype(np.int16)).max(2)

def extension(mask, thr=0.45):
    """bbox de la region rectangular dominante por perfiles de filas y columnas (iterativo)."""
    h, w = mask.shape
    ys, xs = np.where(mask)
    if len(xs) < 50:
        return None
    y0, y1, x0, x1 = 0, h, 0, w
    for _ in range(4):
        sub = mask[y0:y1, x0:x1]
        cf = sub.mean(0); rf = sub.mean(1)
        cols = np.where(cf > thr)[0]; rows = np.where(rf > thr)[0]
        if len(cols) < 5 or len(rows) < 5:
            break
        # tramo continuo mas largo
        def tramo(idx):
            best = (idx[0], idx[0]); s = idx[0]; pr = idx[0]
            for k in idx[1:]:
                if k > pr + 3:
                    if pr - s > best[1] - best[0]:
                        best = (s, pr)
                    s = k
                pr = k
            if pr - s > best[1] - best[0]:
                best = (s, pr)
            return best
        c0, c1 = tramo(cols); r0, r1 = tramo(rows)
        nx0, nx1, ny0, ny1 = x0 + c0, x0 + c1 + 1, y0 + r0, y0 + r1 + 1
        if (nx0, nx1, ny0, ny1) == (x0, x1, y0, y1):
            break
        x0, x1, y0, y1 = nx0, nx1, ny0, ny1
    return [x0, y0, x1, y1]

def afinar(img, bb, rad=8):
    """mueve cada borde a la columna/fila con el escalon de color mas fuerte y parejo a lo largo del lado."""
    g = img.astype(np.float32).mean(2)
    h, w = g.shape
    x0, y0, x1, y1 = bb
    yy0, yy1 = y0 + (y1 - y0) // 10, y1 - (y1 - y0) // 10
    xx0, xx1 = x0 + (x1 - x0) // 10, x1 - (x1 - x0) // 10
    def mejor_col(xc):
        best, bx = -1, xc
        for x in range(max(1, xc - rad), min(w - 1, xc + rad + 1)):
            s = np.median(np.abs(g[yy0:yy1, x] - g[yy0:yy1, x - 1]))
            if s > best:
                best, bx = s, x
        return bx, best
    def mejor_fila(yc):
        best, by = -1, yc
        for y in range(max(1, yc - rad), min(h - 1, yc + rad + 1)):
            s = np.median(np.abs(g[y, xx0:xx1] - g[y - 1, xx0:xx1]))
            if s > best:
                best, by = s, y
        return by, best
    nx0, s0 = mejor_col(x0); nx1, s1 = mejor_col(x1)
    ny0, s2 = mejor_fila(y0); ny1, s3 = mejor_fila(y1)
    return [nx0, ny0, nx1, ny1], [round(float(s), 1) for s in (s0, s1, s2, s3)]

res = []
for c in T:
    cid, a, bb_ = c["id"], c["a"], c["b"]
    X0, Y0, X1, Y1 = c["R"]
    Fa = crops.get((cid, a)); Fp = crops.get((cid, a - 1))
    if Fa is None:
        continue
    Dc = np.minimum(*[mx(Fa, full[l][Y0:Y1, X0:X1]) for l in limpios])
    if Fp is not None:
        mask = (mx(Fa, Fp) > 16) & (Dc > 22)
    else:
        mask = Dc > 22
    # fuera la zona del subtitulo
    sy0, sy1, sx0 = 500 - Y0, 700 - Y0, 570 - X0
    if not c.get("con_subtitulo"):
        mask[max(0, sy0):max(0, sy1), max(0, sx0):] = False
    from scipy import ndimage as ndi
    m2 = ndi.binary_closing(mask, iterations=4)
    lab, k = ndi.label(m2)
    if k:
        sizes = ndi.sum(m2, lab, range(1, k + 1))
        j = int(np.argmax(sizes)) + 1
        sl = ndi.find_objects(lab)[j - 1]
        keep = lab == j
        bb0 = [sl[1].start, sl[0].start, sl[1].stop, sl[0].stop]
        sub = mask & ndi.binary_dilation(keep, iterations=6)
        bbx = extension(sub[bb0[1]:bb0[3], bb0[0]:bb0[2]], 0.35)
        bb = [bb0[0] + bbx[0], bb0[1] + bbx[1], bb0[0] + bbx[2], bb0[1] + bbx[3]] if bbx else bb0
    else:
        bb = None
    if bb is None:
        res.append({"id": cid, "error": "sin mascara"}); continue
    bbf, fuerza = afinar(LUT[Fa], bb)
    x0, y0, x1, y1 = bbf
    # anillo exterior e interior de 6 px: ver si hay borde de color o sombra
    g = Fa.astype(np.float32)
    def anillo(dentro):
        k = 6
        if dentro:
            parts = [g[y0:y0 + k, x0:x1], g[y1 - k:y1, x0:x1], g[y0:y1, x0:x0 + k], g[y0:y1, x1 - k:x1]]
        else:
            parts = [g[max(0, y0 - k):y0, x0:x1], g[y1:y1 + k, x0:x1], g[y0:y1, max(0, x0 - k):x0], g[y0:y1, x1:x1 + k]]
        return [round(float(p.mean()), 1) for p in parts if p.size]
    # animacion: dif media dentro de la tarjeta entre a y a+1..a+3
    anim = []
    for k in (1, 2, 3):
        Fk = crops.get((cid, a + k))
        if Fk is not None and a + k < bb_:
            anim.append(round(float(mx(Fa[y0:y1, x0:x1], Fk[y0:y1, x0:x1]).mean()), 2))
    # movimiento interno: a+2 contra b-2
    mov = None
    Fb = crops.get((cid, bb_ - 2)); F2 = crops.get((cid, a + 2))
    if Fb is not None and F2 is not None and bb_ - 2 > a + 2:
        dd = mx(F2[y0:y1, x0:x1], Fb[y0:y1, x0:x1])
        mov = {"media": round(float(dd.mean()), 2), "pct_px_cambia": round(100 * float((dd > 20).mean()), 1)}
    # salida: dif entre b-1 y b dentro de la tarjeta (corte seco = un solo cuadro grande)
    sal = None
    Fb1 = crops.get((cid, bb_ - 1)); Fb0 = crops.get((cid, bb_))
    Fb2 = crops.get((cid, bb_ - 2))
    if Fb1 is not None and Fb0 is not None:
        sal = {"b-1_a_b": round(float(mx(Fb1[y0:y1, x0:x1], Fb0[y0:y1, x0:x1]).mean()), 2)}
        if Fb2 is not None:
            sal["b-2_a_b-1"] = round(float(mx(Fb2[y0:y1, x0:x1], Fb1[y0:y1, x0:x1]).mean()), 2)
    X = [X0 + x0, Y0 + y0, X0 + x1, Y0 + y1]
    w, h = X[2] - X[0], X[3] - X[1]
    res.append({"id": cid, "zona": c["zona"], "a": a, "b": bb_, "bbox": X, "w": w, "h": h,
                "w_pct": round(100 * w / W, 1), "h_pct": round(100 * h / H, 1), "area_pct": round(100 * w * h / (W * H), 1),
                "fuerza_bordes": fuerza, "anillo_fuera": anillo(False), "anillo_dentro": anillo(True),
                "anim_a_vs_a+k": anim, "mov_interno": mov, "salida": sal})
json.dump(res, open(out, "w"), indent=0)
for r in res:
    print(json.dumps(r))
