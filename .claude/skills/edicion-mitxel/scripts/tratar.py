# Tratamiento de las imagenes de archivo, estilo De4F (Mitxel Gonzalez).
# Funciones: recorte 4:3 1080x810, tono calido/sepia parejo, viñeta circular, grano, halo,
# fondo crema de catalogo, negativo, teñido, destellos y espiral aurea.
import glob, math, os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 810
CREMA = np.array([233, 226, 208], np.float32) / 255  # #E9E2D0
OSCURO = np.array([14, 12, 10], np.float32) / 255
RNG = np.random.default_rng(7)


def abrir(ruta):
    p = glob.glob(os.path.join(ruta, "original.*"))[0]
    im = Image.open(p)
    im.draft("RGB", (2400, 2400))
    return np.asarray(im.convert("RGB"), np.float32) / 255


def recortar(img, foco=(0.5, 0.5), zoom=1.0, w=W, h=H):
    ih, iw = img.shape[:2]
    esc = max(w / iw, h / ih) * zoom
    cw, ch = w / esc, h / esc
    x0 = min(max(foco[0] * iw - cw / 2, 0), iw - cw)
    y0 = min(max(foco[1] * ih - ch / 2, 0), ih - ch)
    M = np.array([[esc, 0, -x0 * esc], [0, esc, -y0 * esc]], np.float32)
    return cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_AREA if esc < 1 else cv2.INTER_CUBIC,
                          borderMode=cv2.BORDER_REFLECT)


def luma(c):
    return c[..., 0] * 0.299 + c[..., 1] * 0.587 + c[..., 2] * 0.114


def tono(img, sat=0.55, calido=1.0, brillo=0.5, contraste=1.08):
    """Tono parejo de archivo: color apagado, calido/sepia, negros levantados."""
    y = luma(img)[..., None]
    c = y + (img - y) * sat
    sep = np.concatenate([y * 1.07, y * 0.96, y * 0.80], -1)  # sepia
    c = c * (1 - 0.45 * calido) + sep * 0.45 * calido
    c = c * np.array([1 + 0.05 * calido, 1.0, 1 - 0.08 * calido], np.float32)
    # llevar el brillo del centro a 'brillo'
    m = float(luma(c[H // 4:3 * H // 4, W // 4:3 * W // 4]).mean()) if c.shape[:2] == (H, W) else float(luma(c).mean())
    m = min(max(m, 0.03), 0.97)
    g = math.log(brillo) / math.log(m)
    g = min(max(g, 0.45), 2.2)
    c = np.clip(c, 0, 1) ** g
    c = (c - 0.5) * contraste + 0.5
    c = 0.035 + 0.94 * np.clip(c, 0, 1)  # negros levantados, blancos de papel
    return np.clip(c, 0, 1)


def halo(c, fuerza=0.22):
    y = luma(c)
    alto = np.clip((y - 0.68) / 0.32, 0, 1)[..., None] * c
    b = cv2.GaussianBlur(alto, (0, 0), 18)
    b = b * np.array([1.0, 0.75, 0.5], np.float32)
    return 1 - (1 - c) * (1 - b * fuerza * 2)


def aberracion(c, px=2):
    o = c.copy()
    o[..., 0] = np.roll(c[..., 0], px, 1)
    o[..., 2] = np.roll(c[..., 2], -px, 1)
    return o


def grano(c, s=0.035):
    n = RNG.normal(0, s, (c.shape[0], c.shape[1])).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 0.7)[..., None]
    return np.clip(c + n * (0.6 + 0.4 * (1 - np.abs(c - 0.5) * 2)), 0, 1)


def mascara_circulo(r_in=0.78, r_out=1.10, minimo=0.0, cx=0.5, cy=0.5):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - cx * W) / (H / 2), (yy - cy * H) / (H / 2))
    t = np.clip((r - r_in) / (r_out - r_in), 0, 1)
    t = t * t * (3 - 2 * t)
    return (1 - t * (1 - minimo))[..., None]


def vineta(c, modo):
    if modo == "circulo":  # v2: círculo de borde neto sobre crema (De4F 22 s), no el óvalo difuminado
        m = mascara_circulo(0.84, 0.855, 0.0)
        return c * m + CREMA * (1 - m)
    elif modo == "lleno":  # v2: viñeta suave, la imagen llena el 4:3
        m = mascara_circulo(0.75, 2.1, 0.45)
    else:  # crema/negro: apenas
        m = mascara_circulo(0.9, 2.2, 0.72)
    return c * m + OSCURO * (1 - m)


def terminar(c, modo, gr=0.035):
    c = halo(c)
    c = aberracion(c, 2 if modo != "crema" else 1)
    c = vineta(c, modo)
    return grano(c, gr)


def tratar(ruta, modo="circulo", foco=(0.5, 0.5), zoom=1.0, brillo=None, sat=0.9, calido=0.3):  # v2: menos sepia, más color
    img = recortar(abrir(ruta), foco, zoom)
    b = brillo or {"circulo": 0.58, "lleno": 0.56}.get(modo, 0.5)
    c = tono(img, sat=sat, calido=calido, brillo=b)
    return terminar(c, modo)


# ---------- objetos de catalogo sobre crema ----------
def recortar_objeto(img):
    """Separa el objeto de un fondo liso (fotos de museo) con grabCut."""
    ih, iw = img.shape[:2]
    esc = 900 / max(ih, iw)
    peq = cv2.resize(img, (int(iw * esc), int(ih * esc)), interpolation=cv2.INTER_AREA)
    u8 = (peq * 255).astype(np.uint8)[..., ::-1].copy()
    hh, ww = u8.shape[:2]
    borde = np.concatenate([peq[:6].reshape(-1, 3), peq[-6:].reshape(-1, 3), peq[:, :6].reshape(-1, 3), peq[:, -6:].reshape(-1, 3)])
    bgcol = np.median(borde, 0)
    dist = np.linalg.norm(cv2.GaussianBlur(peq, (0, 0), 1.5) - bgcol, axis=2)
    # el fondo de museo suele ser un degradé: comparar tambien con el color local del borde
    mask = np.full((hh, ww), cv2.GC_PR_BGD, np.uint8)
    mask[dist > 0.10] = cv2.GC_PR_FGD
    mask[dist > 0.22] = cv2.GC_FGD
    b = max(3, int(min(hh, ww) * 0.02))
    mask[:b] = mask[-b:] = cv2.GC_BGD
    mask[:, :b] = mask[:, -b:] = cv2.GC_BGD
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    try:
        cv2.grabCut(u8, mask, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
    except cv2.error:
        pass
    a = np.where((mask == 1) | (mask == 3), 1.0, 0.0).astype(np.float32)
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    # quedarse con las piezas grandes
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0).astype(np.uint8))
    if n > 1:
        grandes = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 0.08 * st[1:, cv2.CC_STAT_AREA].max()]
        a = np.isin(lab, grandes).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), 1.2)
    a = cv2.resize(a, (iw, ih), interpolation=cv2.INTER_LINEAR)
    return a


def fondo_ajustado(img):
    """Ajusta un degradé cuadratico al fondo liso de la foto de museo (desde los bordes)."""
    ih, iw = img.shape[:2]
    esc = 400 / max(ih, iw)
    p = cv2.resize(img, (max(8, int(iw * esc)), max(8, int(ih * esc))), interpolation=cv2.INTER_AREA)
    h, w = p.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    bm = np.zeros((h, w), bool)
    k = max(2, int(min(h, w) * 0.06))
    bm[:k] = bm[-k:] = True
    bm[:, :k] = bm[:, -k:] = True
    X = np.stack([np.ones_like(xx), xx / w, yy / h, (xx / w) ** 2, (yy / h) ** 2, xx * yy / (w * h)], -1)
    sel = bm.copy()
    for _ in range(3):
        A = X[sel]; coef = np.linalg.lstsq(A, p[sel], rcond=None)[0]
        fit = X.reshape(-1, 6) @ coef
        res = np.abs(fit.reshape(h, w, 3) - p).max(2)
        sel = bm & (res < 0.05)
        if sel.sum() < 50:
            break
    Xf = X.reshape(-1, 6) @ coef
    return cv2.resize(Xf.reshape(h, w, 3).astype(np.float32), (iw, ih), interpolation=cv2.INTER_LINEAR)


def catalogo(ruta, fondo="crema", alto=0.62, lineas=True, sat=0.7, brillo=0.5, foco=None, zoom=None):
    img = abrir(ruta)
    bg = fondo_ajustado(img)
    norm = np.clip(img / np.maximum(bg, 0.05), 0, 1.1)
    a = np.clip((0.90 - norm.min(2)) / 0.14, 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), 1.0)
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.5).astype(np.uint8))
    if n > 1:
        big = st[1:, cv2.CC_STAT_AREA].max()
        keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 0.05 * big]
        ys, xs = np.where(np.isin(lab, keep))
    else:
        ys, xs = np.where(a > 0.5)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    pad = int(0.04 * max(y1 - y0, x1 - x0))
    y0, x0 = max(0, y0 - pad), max(0, x0 - pad)
    y1, x1 = min(img.shape[0] - 1, y1 + pad), min(img.shape[1] - 1, x1 + pad)
    obj, al = norm[y0:y1 + 1, x0:x1 + 1], a[y0:y1 + 1, x0:x1 + 1]
    oh, ow = obj.shape[:2]
    esc = min(H * alto / oh, W * 0.66 / ow)
    nw, nh = max(1, int(ow * esc)), max(1, int(oh * esc))
    obj = cv2.resize(obj, (nw, nh), interpolation=cv2.INTER_AREA if esc < 1 else cv2.INTER_CUBIC)
    al = cv2.resize(al, (nw, nh))[..., None]
    y = luma(obj)[..., None]
    ot = (y + (obj - y) * sat) * np.array([1.04, 1.0, 0.90], np.float32)
    if fondo == "crema":
        obj = np.clip(obj, 0, 1) * (1 - al) + ot * al
    else:
        obj = ot
    m = float(luma(obj)[al[..., 0] > 0.6].mean()) if (al > 0.6).any() else 0.5
    g = min(max(math.log(brillo) / math.log(max(min(m, 0.95), 0.05)), 0.6), 1.6)
    ox, oy = (W - nw) // 2, (H - nh) // 2 - 10
    if fondo == "crema":
        base = np.ones((H, W, 3), np.float32) * CREMA
        # el objeto normalizado ya trae fondo blanco y sombra: se multiplica por el crema
        reg = base[oy:oy + nh, ox:ox + nw]
        o2 = np.clip(obj, 0, 1) ** np.where(al > 0.3, g, 1.0)
        base[oy:oy + nh, ox:ox + nw] = reg * np.clip(o2, 0, 1)
        # bordes del recuadro: fundir con el crema por si el fondo no quedo perfecto
        fm = np.ones((nh, nw, 1), np.float32)
        r = max(4, int(0.05 * min(nh, nw)))
        rampa = np.linspace(0, 1, r, dtype=np.float32)
        fm[:r] *= rampa[:, None, None]; fm[-r:] *= rampa[::-1][:, None, None]
        fm[:, :r] *= rampa[None, :, None]; fm[:, -r:] *= rampa[None, ::-1, None]
        fm = np.maximum(fm, al)
        base[oy:oy + nh, ox:ox + nw] = reg * (1 - fm) + base[oy:oy + nh, ox:ox + nw] * fm
    else:
        base = np.ones((H, W, 3), np.float32) * OSCURO
        reg = base[oy:oy + nh, ox:ox + nw]
        o2 = np.clip(obj, 0, 1) ** g
        base[oy:oy + nh, ox:ox + nw] = reg * (1 - al) + o2 * al
    if lineas:
        base = lineas_tecnicas(base, (ox, oy, nw, nh), fondo)
    m = mascara_circulo(0.9, 2.2, 0.78)
    base = base * m + (base * 0.8) * (1 - m)
    return grano(aberracion(base, 1), 0.028)


def lineas_tecnicas(c, caja, fondo):
    """Lineas finas de lamina tecnica a los costados del objeto, como en De4F."""
    ox, oy, nw, nh = caja
    im = Image.fromarray((c * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    col = (120, 108, 88, 150) if fondo == "crema" else (190, 180, 160, 120)
    r = np.random.default_rng(ox * 7 + nh)
    for k in range(5):
        yy = oy + int(nh * (0.12 + 0.19 * k))
        largo = int(r.integers(70, 150))
        d.line([(ox - 30 - largo, yy), (ox - 30, yy)], fill=col, width=1)
        d.line([(ox + nw + 30, yy + 6), (ox + nw + 30 + int(r.integers(70, 150)), yy + 6)], fill=col, width=1)
        for j in range(int(r.integers(2, 5))):  # marquitas tipo texto
            x = ox - 30 - largo + j * 14
            d.line([(x, yy - 8), (x + 9, yy - 8)], fill=col, width=1)
    d.line([(W // 2 - 90, 40), (W // 2 + 90, 40)], fill=col, width=1)
    return np.asarray(im, np.float32) / 255


# ---------- recursos ----------
def negativo(c):
    return 1 - c


def tenido(c, color):
    y = luma(c)[..., None]
    col = np.array(color, np.float32) / 255
    return np.clip(col * (1 - y ** 1.4) + np.array([0.98, 0.95, 0.88], np.float32) * y ** 1.4, 0, 1)


def plano(color):  # parpadeo de 1 cuadro, crema o negro (De4F)
    return grano(np.ones((H, W, 3), np.float32) * (CREMA if color == "crema" else OSCURO), 0.02)


def blanco():
    m = mascara_circulo(0.0, 1.9, 0.0)
    c = np.ones((H, W, 3), np.float32) * m + np.array([0.86, 0.82, 0.74], np.float32) * (1 - m)
    return grano(c, 0.015)


def estela():
    c = np.ones((H, W, 3), np.float32) * OSCURO
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    linea = np.exp(-((yy - H * 0.5) / 3.0) ** 2) * np.clip((xx - W * 0.18) / (W * 0.5), 0, 1) ** 1.5
    linea *= (xx < W * 0.74)
    glow = cv2.GaussianBlur(linea, (0, 0), 14) * 3
    cab = np.exp(-(((xx - W * 0.73) / 26) ** 2 + ((yy - H * 0.5) / 12) ** 2))
    l = np.clip(linea + glow * 0.6 + cab * 1.5, 0, 1)[..., None]
    c = c * (1 - l) + np.array([0.92, 0.95, 1.0], np.float32) * l
    return grano(c, 0.02)


def espiral(c, ancho=3, alfa_cuadros=0.35):
    """Espiral aurea fija, linea fina blanca, con los cuadrados guia mas tenues."""
    S = 2
    capa = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    phi = (1 + 5 ** 0.5) / 2
    h = H * 1.04 * S
    w = h * phi
    x, y = (W * S - w) / 2 + 60 * S, (H * S - h) / 2
    for k in range(10):
        dd = k % 4
        if dd in (0, 2):
            s = h
        else:
            s = w
        if dd == 0:
            sq = (x, y, x + s, y + s); cen = (x + s, y + s); a0, a1 = 180, 270; x, w = x + s, w - s
        elif dd == 1:
            sq = (x, y, x + s, y + s); cen = (x, y + s); a0, a1 = 270, 360; y, h = y + s, h - s
        elif dd == 2:
            sq = (x + w - s, y, x + w, y + s); cen = (x + w - s, y); a0, a1 = 0, 90; w = w - s
        else:
            sq = (x, y + h - s, x + s, y + h); cen = (x + s, y + h - s); a0, a1 = 90, 180; h = h - s
        d.rectangle(sq, outline=(255, 255, 255, int(255 * alfa_cuadros)), width=max(1, S))
        d.arc((cen[0] - s, cen[1] - s, cen[0] + s, cen[1] + s), a0, a1, fill=(255, 255, 255, 240), width=ancho * S)
    capa = capa.resize((W, H), Image.LANCZOS)
    a = np.asarray(capa, np.float32) / 255
    return c * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]


def guardar(c, ruta):
    Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)).save(ruta, optimize=False, compress_level=3)
