#!/opt/homebrew/bin/python3
"""Color automático del anuncio 06 de Persona para la tanda de 11 estilos (03/10/26).

uso:
  hacer_luts.py base
      -> base.cube: blancos, negros y piel de Persona. Solo depende del crudo.
  hacer_luts.py look <NN> "<carpeta videos del reel>" [fuerza_sombras]
      -> look_<NN>.cube (va DESPUÉS de base.cube), control_<NN>.jpg y las filas <NN> de control.tsv.
         Lleva negros, sombras y altas de Persona hacia los del reel (nivel y tinte medidos en zonas casi neutras,
         nunca el promedio del cuadro) y protege la piel con una máscara de tono dentro de la LUT.
  hacer_luts.py aplicar <entrada.jpg|carpeta> <salida.jpg|carpeta> [NN]
      -> aplica base.cube (+ look_<NN>.cube si se da NN) a jpg/png con la misma interpolación que ffmpeg.

Todo en sRGB/Rec709 codificado de 0 a 1, LUT de 33 puntos. Necesita ffmpeg, numpy y Pillow (python de Homebrew)
y recorte_lote del kit de analizar-edicion (Vision de Apple) para encontrar las caras.
Medidas: tono y saturación HSV de la piel (tono 18-22 = línea de piel del vectorscopio, 123° en Cb/Cr),
luma Rec709 (Y) y tinte en Cb/Cr (Cb>0 azul, Cr>0 rojo).
"""
import sys, json, subprocess, tempfile, io, glob
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
CRUDO = Path.home() / "Claude-bases/Prueba tiempos de corte - anuncio 06 2026-09-29/crudo/crudo.mov"
KIT = Path.home() / ".claude/skills/analizar-edicion/kit"
N = 33
LUMA = np.array([0.2126, 0.7152, 0.0722])
CUADROS_CRIS = 15          # cuadros repartidos del crudo
CUADROS_REEL = 72          # cuadros repartidos entre todos los videos del reel

# ---- crudo de Persona: cuadro vertical 1080x1620 (transpose=1), cámara fija ----
NEUTRO = ("panel gris de la pared, arriba a la izquierda (desenfocado, quieto en todo el crudo)", (10, 10, 180, 100))
VERIFICAR = {"cuerpo del micrófono": (440, 1240, 620, 1420), "remera negra": (720, 1150, 1000, 1350)}
NEGRO_BASE = 0.025                  # nivel de negro de la base
PIEL_TONO, PIEL_SAT = 23.0, 0.37    # piel de Persona tras la base: tono HSV y saturación (moderada)

# ---- look ----
TOPE_TINTE = {"negro": 0.012, "sombra": 0.022, "alta": 0.022}   # máximo corrimiento en Cb/Cr por zona
NIVELES = [1.5, 10, 30, 50]          # percentiles de luma (fuera de la cara) que se igualan al reel
FUERZA_NIVEL = [1.0, 0.8, 0.6, 0.4]  # cuánto del camino hacia el reel en cada uno (negro entero, medios poco)
TOPE_NIVEL = (-0.04, 0.03)           # corrimiento máximo de cada nivel (no lavar ni hundir de más)
FUERZA_TINTE = 1.0
PROTEGER_PIEL = 0.9                 # la piel se mueve solo un 10 % de lo que mueve el look
PIEL_ANCHO = (15.0, 35.0)           # grados de tono: protección total hasta 15, nada desde 35


# ======================================================================= utilidades
def suave(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def hsv(p):
    p = np.asarray(p, float)
    mx, mn = p.max(-1), p.min(-1)
    d = mx - mn
    dd = np.maximum(d, 1e-6)
    r, g, b = p[..., 0], p[..., 1], p[..., 2]
    h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0)
    return h, s, mx


def describir(c):
    c = np.asarray(c, float)
    h, s, _ = hsv(c)
    Y = float(c @ LUMA)
    cb, cr = (c[2] - Y) / 1.8556, (c[0] - Y) / 1.5748
    return dict(tono=float(h), sat=float(s), Y=Y, cb=float(cb), cr=float(cr),
                vecto=float(np.degrees(np.arctan2(cr, cb)) % 360))


def pchip(xs, ys):
    """Interpolación cúbica monótona (Fritsch-Carlson)."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    h = np.diff(xs)
    d = np.diff(ys) / h
    m = np.zeros_like(xs)
    m[0], m[-1] = d[0], d[-1]
    for k in range(1, len(xs) - 1):
        if d[k - 1] * d[k] > 0:
            w1, w2 = 2 * h[k] + h[k - 1], h[k] + 2 * h[k - 1]
            m[k] = (w1 + w2) / (w1 / d[k - 1] + w2 / d[k])

    def f(x):
        x = np.clip(np.asarray(x, float), xs[0], xs[-1])
        k = np.clip(np.searchsorted(xs, x) - 1, 0, len(h) - 1)
        t = (x - xs[k]) / h[k]
        t2, t3 = t * t, t * t * t
        return ((2 * t3 - 3 * t2 + 1) * ys[k] + (t3 - 2 * t2 + t) * h[k] * m[k]
                + (-2 * t3 + 3 * t2) * ys[k + 1] + (t3 - t2) * h[k] * m[k + 1])
    return f


def grilla():
    g = np.linspace(0, 1, N)
    return np.stack(np.meshgrid(g, g, g, indexing="ij"), -1)   # [r, g, b, 3]


def escribir_cube(lut, ruta, titulo):
    with open(ruta, "w") as f:
        f.write(f'TITLE "{titulo}"\nLUT_3D_SIZE {N}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
        for b in range(N):              # en .cube el rojo cambia más rápido
            for g in range(N):
                for r in range(N):
                    v = lut[r, g, b]
                    f.write(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")


def leer_cube(ruta):
    filas = [l.split() for l in open(ruta) if l.strip() and (l[0].isdigit() or l[0] in "-.")]
    n = round(len(filas) ** (1 / 3))
    a = np.array(filas, float).reshape(n, n, n, 3)          # [b, g, r]
    return a.transpose(2, 1, 0, 3).copy()                    # [r, g, b]


def aplicar_lut(img, lut):
    """Interpolación tetraédrica, igual que lut3d de ffmpeg por defecto."""
    n = lut.shape[0]
    forma = np.shape(img)
    p = np.clip(np.asarray(img, float).reshape(-1, 3), 0, 1) * (n - 1)
    i0 = np.minimum(np.floor(p).astype(int), n - 2)
    d = p - i0
    dr, dg, db = d[:, 0], d[:, 1], d[:, 2]
    casos = [((dr > dg) & (dg > db), (0, 1, 2)), ((dr > dg) & (dg <= db) & (dr > db), (0, 2, 1)),
             ((dr > dg) & (dg <= db) & (dr <= db), (2, 0, 1)), ((dr <= dg) & (db > dg), (2, 1, 0)),
             ((dr <= dg) & (db <= dg) & (db > dr), (1, 2, 0)), ((dr <= dg) & (db <= dg) & (db <= dr), (1, 0, 2))]
    out = np.empty_like(p)
    for m, (a, b, c) in casos:      # a, b, c: ejes de mayor a menor fracción
        if not m.any():
            continue
        q, f = i0[m], d[m]
        e1 = np.zeros_like(q); e1[:, a] = 1
        e2 = e1.copy(); e2[:, b] = 1
        v = lambda o: lut[q[:, 0] + o[:, 0], q[:, 1] + o[:, 1], q[:, 2] + o[:, 2]]
        fa, fb, fc = f[:, a:a + 1], f[:, b:b + 1], f[:, c:c + 1]
        out[m] = (1 - fa) * v(0 * e1) + (fa - fb) * v(e1) + (fb - fc) * v(e2) + fc * v(e2 * 0 + 1)
    return out.reshape(forma)


# ======================================================================= decodificar
MATRIZ = {"bt709": "bt709", "bt470bg": "bt601", "smpte170m": "bt601", "bt2020nc": "bt2020", "smpte240m": "smpte240m"}


def probar(video):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,color_range,color_space,color_transfer:format=duration",
                                   "-of", "json", str(video)], capture_output=True, text=True).stdout)
    return j["streams"][0], float(j["format"]["duration"])


def filtro_rgb(st):
    """yuv -> RGB de rango completo con la matriz correcta. Sin etiqueta: HD = bt709, rango tv."""
    m = MATRIZ.get(st.get("color_space")) or ("bt709" if min(st["width"], st["height"]) >= 720 else "bt601")
    r = "pc" if st.get("color_range") in ("pc", "jpeg") else "tv"
    if st.get("color_transfer") in ("arib-std-b67", "smpte2084"):
        print("  ojo: video HDR; las medidas no van a ser comparables")
    return f"scale=in_color_matrix={m}:in_range={r}:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=rgb24", m, r


def cuadros(video, n, previo=""):
    st, dur = probar(video)
    vf, m, r = filtro_rgb(st)
    if previo:
        vf = previo + "," + vf
    out = []
    for t in np.linspace(0, dur, n + 2)[1:-1]:
        p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
                            "-vf", vf, "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        if p.stdout:
            out.append(np.asarray(Image.open(io.BytesIO(p.stdout)).convert("RGB")).astype(np.float32) / 255)
    return out, f"{m}/{r}"


def cuadros_cris():
    return cuadros(CRUDO, CUADROS_CRIS, "transpose=1")


def cuadros_reel(carpeta):
    vids = sorted(v for e in ("*.mp4", "*.mov", "*.webm", "*.mkv") for v in Path(carpeta).glob(e))
    if not vids:
        sys.exit(f"no hay videos en {carpeta}")
    durs = [probar(v)[1] for v in vids]
    imgs, decs = [], []
    for v, d in zip(vids, durs):
        k = max(6, round(CUADROS_REEL * d / sum(durs)))
        a, dec = cuadros(v, k)
        imgs += a
        decs.append(dec)
    return imgs, ",".join(sorted(set(decs))), vids


def caras(imgs):
    """Caja de la cara más grande por cuadro (x, y, ancho, alto en fracciones, y desde arriba) o []."""
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "c").mkdir()
        for i, a in enumerate(imgs):
            Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save(d / "c" / f"{i:04d}.jpg", quality=92)
        p = subprocess.run([str(KIT / "recorte_lote"), str(d / "c"), str(d / "m"), "rapido"], capture_output=True, text=True)
    res = {}
    for l in p.stdout.splitlines():
        try:
            j = json.loads(l)
            res[int(j["img"])] = j["cara"]
        except (ValueError, KeyError):
            pass
    return [res.get(i, []) for i in range(len(imgs))]


# ======================================================================= medir
def caja(a, cara, fx=(0.15, 0.85), fy=(0.20, 0.95)):
    H, W, _ = a.shape
    x, y, w, h = cara
    return (int(max(0, (x + fx[0] * w) * W)), int(max(0, (y + fy[0] * h) * H)),
            int(min(W, (x + fx[1] * w) * W)), int(min(H, (y + fy[1] * h) * H)))


def piel_px(a, cara):
    x0, y0, x1, y1 = caja(a, cara)
    p = a[y0:y1, x0:x1].reshape(-1, 3)
    if len(p) < 100:
        return None
    Y = p @ LUMA
    h, s, _ = hsv(p)
    h = ((h + 180) % 360) - 180
    return p[(h >= -10) & (h <= 55) & (s > 0.12) & (s < 0.75) & (Y > np.percentile(Y, 25)) & (Y < 0.97)]


def medir_piel(imgs, cs):
    medias = []
    for a, c in zip(imgs, cs):
        if c:
            p = piel_px(a, c)
            if p is not None and len(p) >= 150 and p.mean(0) @ LUMA > 0.12:
                medias.append(p.mean(0))
    if not medias:
        return None
    M = np.median(np.array(medias), 0)
    return dict(rgb=M, n=len(medias), **describir(M))


def medir_tonos(imgs, cs):
    """Negros (1,5 % más oscuro), sombras (Y entre p10 y p30) y altas (p85-p97), fuera de cara y cuello.
    En sombras y altas solo la mitad menos saturada: mide el tinte de la luz/grade, no el color de las cosas."""
    zonas = {"negro": [], "sombra": [], "alta": []}
    niveles = []
    for a, c in zip(imgs, cs):
        H, W, _ = a.shape
        m = np.ones((H, W), bool)
        if c:
            x, y, w, h = c
            cx, cy = x + w / 2, y + h * 0.7
            m[int(max(0, (cy - h * 1.1) * H)):int(min(H, (cy + h * 1.1) * H)),
              int(max(0, (cx - w * 0.85) * W)):int(min(W, (cx + w * 0.85) * W))] = False
        p = a[m][::3]
        Y = p @ LUMA
        ch = np.hypot((p[:, 2] - Y) / 1.8556, (p[:, 0] - Y) / 1.5748)
        q = np.percentile(Y, [1.5, 10, 30, 85, 97])
        niveles.append(np.percentile(Y, NIVELES))
        sel = {"negro": Y <= q[0], "sombra": (Y >= q[1]) & (Y <= q[2]), "alta": (Y >= q[3]) & (Y <= q[4]) & (Y < 0.96)}
        for z, s in sel.items():
            if s.sum() < 30:
                continue
            x = p[s]
            if z != "negro":
                x = x[ch[s] <= np.median(ch[s])]
            zonas[z].append(x.mean(0))
    out = {z: describir(np.median(np.array(v), 0)) for z, v in zonas.items() if v}
    out["niveles"] = np.median(np.array(niveles), 0)
    return out


def medir_neutros(imgs):
    A = np.stack(imgs)
    out = {}
    for nombre, (x0, y0, x1, y1) in [("panel gris", NEUTRO[1])] + list(VERIFICAR.items()):
        out[nombre] = np.median(A[:, y0:y1, x0:x1].reshape(len(imgs), -1, 3).mean(1), 0)
    return out


# ======================================================================= base
def piel_objetivo(Y, tono, sat):
    k = 1 - sat + sat * tono / 60
    V = Y / (LUMA[0] + LUMA[1] * k + LUMA[2] * (1 - sat))
    return np.array([V, V * k, V * (1 - sat)])


def hacer_base(imgs, cs):
    A = np.stack(imgs)
    Y = A @ LUMA
    negro = A[Y <= np.percentile(Y, 0.5)].mean(0)
    x0, y0, x1, y1 = NEUTRO[1]
    panel = A[:, y0:y1, x0:x1].reshape(-1, 3).mean(0)
    piel = medir_piel(imgs, cs)["rgb"]
    Yn, Yp, Ys = negro @ LUMA, panel @ LUMA, piel @ LUMA
    p_out = NEGRO_BASE + (Yp - Yn) / (1 - Yn) * (1 - NEGRO_BASE)   # el panel queda neutro (niveles sin lavado)
    P = grilla()
    tono, sat, Yt = PIEL_TONO, PIEL_SAT, Ys
    for vuelta in range(4):     # la media de la piel transformada no es la transformada de la media: se corrige medido
        s_out = piel_objetivo(Yt, tono, sat)                          # la piel en la línea de piel, mismo brillo
        curvas = [pchip([0, negro[k], panel[k], piel[k], 1], [0, NEGRO_BASE, p_out, s_out[k], 1]) for k in range(3)]
        lut = np.clip(np.stack([curvas[k](P[..., k]) for k in range(3)], -1), 0, 1)
        m = medir_piel([aplicar_lut(a, lut) for a in imgs], cs)
        if abs(m["tono"] - PIEL_TONO) < 0.5 and abs(m["sat"] - PIEL_SAT) < 0.01:
            break
        tono += PIEL_TONO - m["tono"]
        sat += PIEL_SAT - m["sat"]
        Yt += Ys - m["Y"]
    anclas = dict(negro=(negro, [NEGRO_BASE] * 3), panel=(panel, [p_out] * 3), piel=(piel, s_out))
    return lut, anclas


def ganancias(lut):
    """Ganancia por canal sobre una rampa de grises (entrada 0,1-1): salida/entrada y desbalance contra G."""
    x = np.linspace(0.1, 1, 91)
    o = aplicar_lut(np.stack([x, x, x], -1)[None], lut)[0]
    return float((o / x[:, None]).max()), float(np.max(np.maximum(o[:, [0, 2]] / o[:, [1]], o[:, [1]] / o[:, [0, 2]])))


# ======================================================================= look
def hacer_look(reel, persona, piel_tono, fuerza_sombras=1.0, ajuste_negro=0.0):
    """Curva de luma por percentiles (negro, sombras) + tintes por zona en Cb/Cr + máscara de piel."""
    x = np.asarray(persona["niveles"], float)
    f = np.array(FUERZA_NIVEL) * np.r_[1.0, [fuerza_sombras] * (len(x) - 1)]
    d = np.clip(f * (np.asarray(reel["niveles"]) - x), *TOPE_NIVEL)
    d[0] = float(np.clip(x[0] + d[0] + ajuste_negro, 0.0, 0.06) - x[0])
    xs = np.r_[0.0, x, 0.45, 1.0]
    ds = np.r_[max(0.0, d[0]), d, 0.0, 0.0]
    delta = pchip(xs, ds)                 # corrimiento suave y sin sobrepasos (la curva no aclara lo que oscurece)
    tin = {}
    for z in ("negro", "sombra", "alta"):
        t = TOPE_TINTE[z]
        tin[z] = [float(np.clip(FUERZA_TINTE * (reel[z][k] - persona[z][k]), -t, t)) for k in ("cb", "cr")]
    nodos = [0, x[0], max(x[0] + 0.01, (x[1] + x[2]) / 2), 0.40, 0.60, 1.0]
    dcb = [tin["negro"][0], tin["negro"][0], tin["sombra"][0], 0, tin["alta"][0], tin["alta"][0]]
    dcr = [tin["negro"][1], tin["negro"][1], tin["sombra"][1], 0, tin["alta"][1], tin["alta"][1]]

    P = grilla()
    Y = P @ LUMA
    fY = np.maximum(Y + delta(Y), 0)
    P1 = np.where((fY <= Y)[..., None], P * (fY / np.maximum(Y, 1e-5))[..., None], P + (fY - Y)[..., None])
    cb, cr = np.interp(Y, nodos, dcb), np.interp(Y, nodos, dcr)
    k = suave(0.0, 0.03, fY)                       # el negro puro no se tiñe
    P2 = P1 + np.stack([1.5748 * cr, -0.1873 * cb - 0.4681 * cr, 1.8556 * cb], -1) * k[..., None]
    h, s, _ = hsv(P)
    dh = np.abs(((h - piel_tono + 180) % 360) - 180)
    piel = (1 - suave(*PIEL_ANCHO, dh)) * suave(0.07, 0.15, s) * (1 - suave(0.70, 0.85, s)) * suave(0.05, 0.14, Y)
    out = P2 + (P - P2) * (PROTEGER_PIEL * piel)[..., None]
    return np.clip(out, 0, 1), dict(niveles=list(zip(np.round(x, 3), np.round(x + d, 3))), tintes=tin)


# ======================================================================= control
def fuente(t):
    for f in ("/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(f, t)
        except OSError:
            pass
    return ImageFont.load_default()


def ventana_oscura(a, lado):
    H, W, _ = a.shape
    Y = a @ LUMA
    mejor = None
    for y in range(int(H * 0.05), H - lado - int(H * 0.05), lado // 4):
        for x in range(int(W * 0.03), W - lado - int(W * 0.03), lado // 4):
            v = Y[y:y + lado, x:x + lado].mean()
            if mejor is None or v < mejor[0]:
                mejor = (v, x, y)
    return mejor[1], mejor[2]


def fila_tsv(look, nombre, piel, tonos):
    def f(v, d=3):
        return "" if v is None else f"{v:.{d}f}"
    pz = piel or {}
    c = [look, nombre, f(pz.get("tono"), 1), f(pz.get("sat")), f(pz.get("Y")), f(pz.get("vecto"), 1)]
    for z in ("negro", "sombra", "alta"):
        t = tonos.get(z, {})
        c += [f(t.get("Y")), f(t.get("cb")), f(t.get("cr"))]
    c.append(" ".join(f"{v:.3f}" for v in tonos["niveles"]))
    return "\t".join(c)


CAB = ("look\tfuente\tpiel_tono\tpiel_sat\tpiel_Y\tpiel_vectorscopio\tnegro_Y\tnegro_Cb\tnegro_Cr\t"
       "sombra_Y\tsombra_Cb\tsombra_Cr\talta_Y\talta_Cb\talta_Cr\tluma_p1.5_p10_p30_p50")


def control(nn, cols, nombre_reel):
    """cols: lista de (titulo, imgs, caras, piel, tonos). Hoja de piel y negros + filas en control.tsv."""
    W = 330
    F, Fc = fuente(17), fuente(15)
    paneles = []
    for titulo, imgs, cs, piel, tonos in cols:
        # cuadro con la piel más cercana a la mediana del grupo
        cand = [(i, c) for i, c in enumerate(cs) if c]
        best = cand[0]
        if piel:
            def dist(ic):
                p = piel_px(imgs[ic[0]], ic[1])
                return 9 if p is None or len(p) < 150 else float(np.abs(p.mean(0) - piel["rgb"]).sum())
            best = min(cand, key=dist)
        a = imgs[best[0]]
        im = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8))
        H = 560
        cuadro = Image.new("RGB", (W, H), (16, 16, 16))
        t = im.copy()
        t.thumbnail((W, H))
        cuadro.paste(t, ((W - t.width) // 2, (H - t.height) // 2))
        x0, y0, x1, y1 = caja(a, best[1], (-0.05, 1.05), (-0.05, 1.05))
        cara = im.crop((x0, y0, x1, y1)).resize((W, int(W * (y1 - y0) / max(1, x1 - x0))))
        cara = cara.crop((0, 0, W, min(cara.height, 360)))
        lado = int(min(a.shape[:2]) * 0.22)
        ox, oy = ventana_oscura(a, lado)
        osc = im.crop((ox, oy, ox + lado, oy + lado)).resize((W // 2, W // 2))
        osc4 = Image.fromarray((np.clip(np.asarray(osc).astype(float) * 4, 0, 255)).astype(np.uint8))
        alto = 34 + H + 360 + W // 2 + 150
        p = Image.new("RGB", (W, alto), (24, 24, 24))
        d = ImageDraw.Draw(p)
        d.text((8, 8), titulo, font=F, fill=(255, 220, 0))
        p.paste(cuadro, (0, 34))
        p.paste(cara, (0, 34 + H))
        p.paste(osc, (0, 34 + H + 360))
        p.paste(osc4, (W // 2, 34 + H + 360))
        d.text((W // 2 + 4, 34 + H + 362), "x4", font=Fc, fill=(255, 220, 0))
        y = 34 + H + 360 + W // 2 + 8
        if piel:
            d.text((8, y), f"piel: tono {piel['tono']:.0f}°  sat {piel['sat']:.2f}  Y {piel['Y']:.2f}", font=Fc, fill=(230, 230, 230))
            d.text((8, y + 20), f"vectorscopio {piel['vecto']:.0f}° (línea de piel 123°)", font=Fc, fill=(170, 170, 170))
        for i, z in enumerate(("negro", "sombra", "alta")):
            tz = tonos[z]
            d.text((8, y + 46 + 22 * i), f"{z}: Y {tz['Y']:.3f}  Cb {tz['cb']:+.3f}  Cr {tz['cr']:+.3f}",
                   font=Fc, fill=(230, 230, 230))
        paneles.append(p)
    hoja = Image.new("RGB", (W * len(paneles) + 6 * (len(paneles) - 1), max(x.height for x in paneles)), (0, 0, 0))
    for i, p in enumerate(paneles):
        hoja.paste(p, (i * (W + 6), 0))
    hoja.save(AQUI / f"control_{nn}.jpg", quality=90)

    ruta = AQUI / "control.tsv"
    viejas = [l.rstrip("\n") for l in open(ruta)][1:] if ruta.exists() else []
    nuevas = [fila_tsv(nn, t, pz, tn) for t, _, _, pz, tn in cols]
    filas = [l for l in viejas if l.split("\t")[0] != nn] + nuevas
    open(ruta, "w").write(CAB + "\n" + "\n".join(filas) + "\n")


# ======================================================================= comandos
def imprimir(nombre, piel, tonos):
    s = f"  {nombre:16s}"
    if piel:
        s += f" piel tono {piel['tono']:5.1f} sat {piel['sat']:.2f} Y {piel['Y']:.3f} vec {piel['vecto']:5.1f} |"
    for z in ("negro", "sombra", "alta"):
        t = tonos[z]
        s += f" {z} Y {t['Y']:.3f} ({t['cb']:+.3f},{t['cr']:+.3f})"
    print(s + f" | luma p{NIVELES} {np.round(tonos['niveles'], 3).tolist()}")


def cmd_base():
    imgs, dec = cuadros_cris()
    cs = caras(imgs)
    lut, anclas = hacer_base(imgs, cs)
    escribir_cube(lut, AQUI / "base.cube", f"base Persona anuncio 06 (neutro: panel gris; negro {NEGRO_BASE}; piel tono {PIEL_TONO:.0f} sat {PIEL_SAT})")
    print(f"crudo decodificado {dec}; {len(imgs)} cuadros; caras en {sum(1 for c in cs if c)}")
    for k, (a, b) in anclas.items():
        print(f"  ancla {k:6s} {np.round(np.array(a) * 255, 1)} -> {np.round(np.array(b) * 255, 1)}")
    g = ganancias(lut)
    print(f"  ganancia máx por canal (salida/entrada, grises 0,1-1) {g[0]:.3f}")
    post = [aplicar_lut(a, lut) for a in imgs]
    for n_, v in medir_neutros(post).items():
        print(f"  neutro tras base: {n_:22s} {np.round(v * 255, 1)}  sat {describir(v)['sat']:.2f}")
    for n_, ii in (("crudo", imgs), ("base", post)):
        imprimir(n_, medir_piel(ii, cs), medir_tonos(ii, cs))


def cmd_look(nn, carpeta, fuerza_sombra=None):
    base = leer_cube(AQUI / "base.cube")
    crudo, _ = cuadros_cris()
    cs = caras(crudo)
    persona = [aplicar_lut(a, base) for a in crudo]
    reel, dec, vids = cuadros_reel(carpeta)
    cr_ = caras(reel)
    print(f"reel: {len(vids)} video(s), {len(reel)} cuadros ({dec}), caras en {sum(1 for c in cr_ if c)}")
    piel_r, tonos_r = medir_piel(reel, cr_), medir_tonos(reel, cr_)
    piel_c, tonos_c = medir_piel(persona, cs), medir_tonos(persona, cs)
    ajuste = 0.0
    for vuelta in range(4):      # ajusta el negro hasta que coincida medido (la protección y la curva lo frenan)
        look, info = hacer_look(tonos_r, tonos_c, piel_c["tono"], 1.0 if fuerza_sombra is None else fuerza_sombra, ajuste)
        final = [aplicar_lut(a, look) for a in persona]
        tonos_f = medir_tonos(final, cs)
        err = tonos_r["negro"]["Y"] - tonos_f["negro"]["Y"]
        if abs(err) < 0.003 or tonos_r["negro"]["Y"] > 0.06:
            break
        ajuste += err
    escribir_cube(look, AQUI / f"look_{nn}.cube", f"look {nn} sobre base Persona ({Path(carpeta).parent.name})")
    piel_f = medir_piel(final, cs)
    print(f"  look: niveles p{NIVELES} Persona->objetivo {info['niveles']}")
    print("  tintes Cb/Cr: " + "  ".join(f"{z} {v[0]:+.4f},{v[1]:+.4f}" for z, v in info["tintes"].items()))
    g = ganancias(look)
    print(f"  look sobre grises: ganancia máx por canal {g[0]:.3f}; desbalance máx entre canales {g[1]:.3f}")
    imprimir("crudo", medir_piel(crudo, cs), medir_tonos(crudo, cs))
    imprimir("base", piel_c, tonos_c)
    imprimir(f"base+look_{nn}", piel_f, tonos_f)
    imprimir("reel", piel_r, tonos_r)
    nombre = Path(carpeta).parent.name.replace("2026-10-03 analisis edicion ", "")
    control(nn, [("Persona crudo", crudo, cs, medir_piel(crudo, cs), medir_tonos(crudo, cs)),
                 ("Persona + base", persona, cs, piel_c, tonos_c),
                 (f"Persona + base + look_{nn}", final, cs, piel_f, tonos_f),
                 (f"reel {nombre}", reel, cr_, piel_r, tonos_r)], f"reel {nombre}")
    print(f"  hoja: {AQUI / f'control_{nn}.jpg'}")


def cmd_aplicar(ent, sal, nn=None):
    luts = [leer_cube(AQUI / "base.cube")] + ([leer_cube(AQUI / f"look_{nn}.cube")] if nn else [])
    ent, sal = Path(ent), Path(sal)
    pares = [(f, sal / f.name) for f in sorted(ent.glob("*")) if f.suffix.lower() in (".jpg", ".png")] if ent.is_dir() else [(ent, sal)]
    if ent.is_dir():
        sal.mkdir(parents=True, exist_ok=True)
    for a, b in pares:
        x = np.asarray(Image.open(a).convert("RGB")).astype(np.float32) / 255
        for l in luts:
            x = aplicar_lut(x, l)
        Image.fromarray((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)).save(b, quality=95, subsampling=0)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["base"]:
        cmd_base()
    elif a[:1] == ["look"] and len(a) >= 3:
        cmd_look(a[1], a[2], float(a[3]) if len(a) > 3 else None)
    elif a[:1] == ["aplicar"] and len(a) >= 3:
        cmd_aplicar(a[1], a[2], a[3] if len(a) > 3 else None)
    else:
        print(__doc__)
