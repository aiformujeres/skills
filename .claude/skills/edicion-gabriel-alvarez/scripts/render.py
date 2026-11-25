#!/usr/bin/env python3
"""Render estilo Gabriel Álvarez (la v6 de "Recaída y acción", 17/10/26, hecha genérica). Solo video, sin audio.
python3 render.py                 -> tmp/video.mp4 (entero)
python3 render.py <desde> <hasta> -> tmp/video_prueba.mp4 (tramo en segundos del video final, p. ej. 40 46)
python3 render.py linea           -> sin render: línea de tiempo, % de historia, segundos de moral, una imagen cada X s
                                     (y tmp/linea.json con DESTELLO y DUR, que leen mezcla.py y contraste.py)
Antes de un render: python3 ~/Claude-bases/kit-cortes/regulador.py esperar.
Corre con python3 del sistema (numpy + PIL) o con ~/.local/share/demucs-venv/bin/python.

Lee config.py (comun.py), plan.py y el corte de pausas.py (tmp/piezas_g.json, tmp/palabras_g.json).
- Historia (antes del destello): arriba la imagen de plan.IMAGENES (1080 x LINEA, corte seco; con plan.TOMAS, cámara
  que se mueve = variante DX5), oscurecida abajo (DEGRADE); abajo la persona (ventana del crudo desde VENTANA_Y),
  escala alternada 1,00/1,04 por pieza.
- Destello de 12 cuadros en el corte: fuga naranja -> blanco -> cola rosa/roja que aclara (todo en screen).
- Moral: crudo entero (escala por pieza: plan.ZOOM_MORAL).
- Subtítulos de plan.BLOQUES: Poppins Bold palabra por palabra, clave 1,9x (940 px máx), entrada de 4 cuadros
  borrosa y gris -> nítida y blanca, halo blanco 16 px (0,40 clave, 0,25 resto), borde oscuro fino.
- Color del crudo (plan.COLOR): claro, casi neutro, viñeta casi nula. Máscaras fijas (plan.TAPAR) para objetos del fondo.
Cualquier constante de estilo de abajo se puede pisar en plan.py con el mismo nombre."""
import json, subprocess, sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
import comun as CM
import plan

AQUI = CM.AQUI
W, H = CM.W, CM.H
FPS = CM.FPS
VEL = CM.VEL


def P(nombre, defecto):
    return getattr(plan, nombre, defecto)


LINEA = P("LINEA", 830)                       # costura de la pantalla partida (Gabriel 800-850 de 1920)
VENTANA_Y = P("VENTANA_Y", 330)               # abajo: filas VENTANA_Y..VENTANA_Y+(H-LINEA) del crudo (pelo ~70 px bajo la línea)
ZOOM_HISTORIA = P("ZOOM_HISTORIA", (1.0, 1.04))
ZOOM_MORAL = P("ZOOM_MORAL", {})
CHICA, CLAVE = P("CHICA", 74), P("CLAVE", 140)   # clave 1,9x (se achica si pasa MAX_ANCHO)
MAX_ANCHO = P("MAX_ANCHO", 940)               # zona segura x 70-1010
BASE_HISTORIA = P("BASE_HISTORIA", LINEA - 30)   # base de la última línea en la historia (sobre la costura)
CENTRO_MORAL = P("CENTRO_MORAL", 1190)        # centro del bloque en la moral: sobre el pecho, sin tapar manos ni micrófono
FUNDIDO = P("FUNDIDO", 0.13)                  # 4 cuadros: borrosa y gris -> nítida y blanca
BRILLO_RADIO, BRILLO_CLAVE, BRILLO_RESTO = P("BRILLO_RADIO", 16), P("BRILLO_CLAVE", 0.40), P("BRILLO_RESTO", 0.25)
ENTRADA_RADIO = P("ENTRADA_RADIO", 5)
SOMBRA_RADIO = P("SOMBRA_RADIO", 4)
SOMBRA = P("SOMBRA", {"historia": 0.22, "moral": 0.12})
DEG_Y0, DEG_MAX = P("DEG_Y0", LINEA - 400), P("DEG_MAX", 0.50)
COLOR = {"bal": (0.96, 1.0, 1.05), "sat": 0.92, "negro": 0.015, "blanco": 0.97, "gamma": 0.86, "s": 0.18,
         "vineta": 0.18, "vineta_desde": 0.45, **P("COLOR", {})}
TAPAR = P("TAPAR", [])
TOMAS = P("TOMAS", {})
MOV = P("MOV", 1.5)
LUZ = P("LUZ", 0.07 if TOMAS else 0.0)
GRANO = P("GRANO", 0.035 if TOMAS else 0.0)
MAX_AGRANDAR = P("MAX_AGRANDAR", 1.8)
CARPETA_IMAGENES = P("CARPETA_IMAGENES", "imagenes_ia/listas")
IMAGENES, BLOQUES = plan.IMAGENES, plan.BLOQUES

piezas = json.load(open(CM.PIEZAS))
pal = json.load(open(CM.PALABRAS))
DUR = (piezas[-1][0] + piezas[-1][2] - piezas[-1][1]) / VEL
N = int(DUR * FPS)
INICIOS = [p[0] for p in piezas]              # línea sin acelerar
INI_FINAL = [p[0] / VEL for p in piezas]      # video final


def t_entrada(it):
    """cuándo entra algo que se ancla a una palabra: el corte de pieza justo antes (<= 0,35 s) o la palabra misma."""
    if "pieza" in it:
        return INI_FINAL[it["pieza"]]
    t = pal[it["palabra"]]["t"]
    c = [s for s in INI_FINAL if t - 0.35 <= s <= t + 0.05]
    return max(c) if c else max(0.0, t - 0.04)


DESTELLO = t_entrada({"palabra": plan.DESTELLO_PALABRA})
N_CORTE = int(np.ceil(DESTELLO * FPS))        # primer cuadro de la moral
T_IMG = [0.0 if k == 0 else t_entrada(it) for k, it in enumerate(IMAGENES)] + [DESTELLO]


def linea():
    hist = DESTELLO / DUR * 100
    lap = np.diff(T_IMG)
    print(f"duración {DUR:.2f} s · {len(pal) / DUR:.2f} pal/s · destello {DESTELLO:.2f} s = {hist:.1f} % de historia "
          f"(63-75) · moral {DUR - DESTELLO:.1f} s (10-22)")
    print(f"{len(IMAGENES)} imágenes, una cada {lap.mean():.2f} s (Gabriel ~2,3; mín {lap.min():.2f}, máx {lap.max():.2f})")
    for k, it in enumerate(IMAGENES):
        n = it.get("palabra")
        txt = " ".join(w["w"] for w in pal[n:n + 6]) if n is not None else ""
        print(f"  {T_IMG[k]:6.2f}-{T_IMG[k + 1]:6.2f}  {it['id']:8s} {txt}")
    malos = [b for b in BLOQUES if not (0 <= b[0] <= b[2] <= b[1] < len(pal))]
    seguidos = all(BLOQUES[k + 1][0] == BLOQUES[k][1] + 1 for k in range(len(BLOQUES) - 1))
    print(f"{len(BLOQUES)} bloques de subtítulos" + (f" · MAL: {malos}" if malos else "") +
          ("" if seguidos else " · OJO: no son seguidos (quedan palabras sin subtítulo)"))
    if not (63 <= hist <= 75) or not (10 <= DUR - DESTELLO <= 22):
        print("OJO: historia o moral fuera de lo que rinde en Gabriel")
    json.dump({"DESTELLO": DESTELLO, "DUR": DUR, "T_IMG": T_IMG}, open(CM.TMP / "linea.json", "w"))


# ---------- imágenes de arriba ----------
def ruta_imagen(it):
    if it.get("archivo"):
        r = Path(it["archivo"]).expanduser()
        return r if r.is_absolute() else AQUI / r
    for e in (".png", ".jpg", ".jpeg", ".webp"):
        r = AQUI / CARPETA_IMAGENES / f"{it['id']}{e}"
        if r.exists():
            return r
    sys.exit(f"falta la imagen {it['id']} en {CARPETA_IMAGENES} (o 'archivo' en el item de plan.IMAGENES)")


def lienzo(it, ancho_min=W):
    """la imagen recortada a la proporción W:LINEA (foco fx, fy), a su resolución (mínimo ancho_min)."""
    im = Image.open(ruta_imagen(it)).convert("RGB")
    fx, fy = it.get("foco", (0.5, 0.5))
    if im.width / im.height > W / LINEA:
        cw, ch = round(im.height * W / LINEA), im.height
    else:
        cw, ch = im.width, round(im.width * LINEA / W)
    x0, y0 = round((im.width - cw) * fx), round((im.height - ch) * fy)
    im = im.crop((x0, y0, x0 + cw, y0 + ch))
    if im.width < ancho_min:
        im = im.resize((ancho_min, round(ancho_min * LINEA / W)), Image.LANCZOS)
    return im


def suave(u):
    u = min(max(u, 0.0), 1.0)
    return 0.7 * (0.5 - 0.5 * np.cos(np.pi * u)) + 0.3 * u      # entra y sale lento sin quedarse quieta


def punto_corte(t0, t1):
    """inicio de pieza (si está a < 0,35 s de la mitad: así el corte de arriba cae con el de abajo) o palabra"""
    mid = (t0 + t1) / 2
    ok = [x for x in sorted(set(INI_FINAL + [w["t"] for w in pal])) if t0 + 0.9 <= x <= t1 - 0.9]
    if not ok:
        return None
    pz = [x for x in ok if x in INI_FINAL]
    c = min(pz, key=lambda x: abs(x - mid)) if pz else None
    return c if c is not None and abs(c - mid) < 0.35 else min(ok, key=lambda x: abs(x - mid))


ESTATICAS, TOMAS_T, LIENZOS = {}, [], {}
for k, it in enumerate(IMAGENES):
    if it["id"] not in TOMAS:
        ESTATICAS[k] = np.asarray(lienzo(it).resize((W, LINEA), Image.LANCZOS))
        TOMAS_T.append((T_IMG[k], T_IMG[k + 1], k, None, None))
        continue
    li = lienzo(it); LIENZOS[k] = li
    zcap = li.width * MAX_AGRANDAR / W
    ts, cortes = TOMAS[it["id"]], [T_IMG[k], T_IMG[k + 1]]
    if len(ts) > 1:
        c = punto_corte(*cortes)
        ts, cortes = (ts[:1], cortes) if c is None else (ts[:2], [cortes[0], c, cortes[1]])
    for j, (a, b) in enumerate(ts):
        a, b = list(a), [a[q] + MOV * (b[q] - a[q]) for q in range(3)]
        if min(a[2], b[2]) < 1:
            d = 1 - min(a[2], b[2]); a[2] += d; b[2] += d
        if max(a[2], b[2]) > zcap:
            f = max(1.0, zcap) / max(a[2], b[2]); a[2] = max(1.0, a[2] * f); b[2] = max(1.0, b[2] * f)
        TOMAS_T.append((cortes[j], cortes[j + 1], k, a, b))

_rng = np.random.default_rng(11)
_GR = [np.asarray(Image.fromarray(((_rng.normal(0, GRANO, (LINEA, W)) + 0.5) * 255).clip(0, 255).astype(np.uint8))
                  .filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255 - 0.5 for _ in range(6)] if GRANO else []
_ORDEN = _rng.integers(0, 6, 100000)
_yl, _xl = np.mgrid[0:LINEA // 8, 0:W // 8].astype(np.float32) * 8


def luz(t):
    lx = W / 2 + 0.28 * W * np.sin(2 * np.pi * t / 7.3)
    ly = LINEA * 0.4 + 0.18 * LINEA * np.sin(2 * np.pi * t / 5.1 + 1.0)
    g = np.exp(-((_xl - lx) ** 2 + (_yl - ly) ** 2) / (2 * (0.42 * W) ** 2))
    f = ((1 - LUZ) + 2 * LUZ * g * (0.75 + 0.25 * np.sin(2 * np.pi * t / 2.9))) * (1 + 0.03 * np.sin(2 * np.pi * t / 3.7))
    return np.asarray(Image.fromarray(f.astype(np.float32), "F").resize((W, LINEA), Image.BILINEAR))[..., None]


def arriba(t, n):
    """franja de arriba (float 0-1, LINEA x W x 3)"""
    t0, t1, k, a, b = max((tm for tm in TOMAS_T if tm[0] <= t + 1e-6), key=lambda tm: tm[0])
    if a is None:
        g = ESTATICAS[k].astype(np.float32) / 255
    else:
        e = suave((t - t0) / max(t1 - t0, 1e-3))
        cx, cy, z = (a[q] + (b[q] - a[q]) * e for q in range(3))
        li = LIENZOS[k]; cw, ch = li.size
        sc = z * W / cw
        hw, hh = W / sc / 2, LINEA / sc / 2
        px = min(max(cx * cw, hw), cw - hw); py = min(max(cy * ch, hh), ch - hh)
        g = np.asarray(li.transform((W, LINEA), Image.AFFINE, (1 / sc, 0, px - hw, 0, 1 / sc, py - hh),
                                    resample=Image.BILINEAR), np.float32) / 255
    if LUZ:
        g = g * luz(t)
    if GRANO:
        gr = _GR[_ORDEN[n // 2]][..., None]
        g = g + gr * (0.6 + 0.4 * (1 - np.abs(g - 0.5) * 2))
    return np.clip(g, 0, 1)


# degradé: oscurece abajo la imagen de arriba (Gabriel: sus imágenes caen a 60-70 % hacia la costura), más al centro
_yy = np.arange(LINEA, dtype=np.float32)
_s = np.clip((_yy - DEG_Y0) / (LINEA - DEG_Y0), 0, 1); _s = _s * _s * (3 - 2 * _s)
_cx = 1 - 0.25 * (np.abs(np.arange(W, dtype=np.float32) - W / 2) / (W / 2)) ** 2
DEGRADE = (1 - DEG_MAX * _s[:, None] * _cx[None, :])[..., None].astype(np.float32)

# ---------- subtítulos ----------
FB = str(AQUI / "fuentes/Poppins-Bold.ttf")
F = {}


def fuente(s):
    if s not in F:
        F[s] = ImageFont.truetype(FB, s)
    return F[s]


def limpio(w):
    return w.rstrip(".,;:")


def armar_bloque(b):
    i0, i1, ic = b
    clave = CLAVE
    while fuente(clave).getlength(limpio(pal[ic]["w"])) - clave * 0.02 > MAX_ANCHO:
        clave -= 2
    toks = [{"i": i, "w": limpio(pal[i]["w"]), "s": clave if i == ic else CHICA} for i in range(i0, i1 + 1)]
    for tk in toks:
        tk["ancho"] = fuente(tk["s"]).getlength(tk["w"]) - tk["s"] * 0.02
    lineas, cur, ancho = [], [], 0          # corte antes de la clave (si no es la primera), después hasta MAX_ANCHO
    for tk in toks:
        esp = CHICA * 0.24 if cur else 0
        if cur and (tk["i"] == ic or ancho + esp + tk["ancho"] > MAX_ANCHO):
            lineas.append(cur); cur, ancho, esp = [], 0, 0
        cur.append(tk); ancho += esp + tk["ancho"]
    lineas.append(cur)
    bases = [0.0]
    for ln in lineas[1:]:
        bases.append(bases[-1] + CHICA * 0.75 + 0.72 * max(t["s"] for t in ln))
    top_cap = 0.72 * max(t["s"] for t in lineas[0])
    pad = 40
    ch = int(top_cap + bases[-1] + CHICA * 0.3 + 2 * pad + 30)
    y_base0 = pad + top_cap
    out = []
    for ln, yb in zip(lineas, bases):
        x = (W - sum(t["ancho"] for t in ln) - CHICA * 0.24 * (len(ln) - 1)) / 2
        for tk in ln:
            m = Image.new("L", (W, ch), 0)
            ImageDraw.Draw(m).text((x, y_base0 + yb), tk["w"], font=fuente(tk["s"]), fill=255, anchor="ls")
            x += tk["ancho"] + CHICA * 0.24
            x0b, y0b, x1b, y1b = m.getbbox()
            bx = (max(0, x0b - 60), max(0, y0b - 60), min(W, x1b + 60), min(ch, y1b + 60))
            m = m.crop(bx)
            f = lambda r: np.asarray(m.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
            peso = BRILLO_CLAVE if tk["i"] == ic else BRILLO_RESTO
            out.append({"t": pal[tk["i"]]["t"], "bx": bx, "m": np.asarray(m, np.float32) / 255,
                        "g": f(BRILLO_RADIO) * peso, "bm": np.clip(f(ENTRADA_RADIO) * 1.3, 0, 1),
                        "sh": np.clip(f(SOMBRA_RADIO) * 2, 0, 1)})
    return {"ch": ch, "y_base0": y_base0, "alto": bases[-1], "cap0": top_cap, "palabras": out}


bloques = []
for k, b in enumerate(BLOQUES):
    t0 = pal[b[0]]["t"]
    t1 = pal[BLOQUES[k + 1][0]]["t"] if k + 1 < len(BLOQUES) else DUR + 1
    d = armar_bloque(b)
    moral = t0 >= DESTELLO - 0.05
    y0 = (CENTRO_MORAL - d["y_base0"] - (d["alto"] - d["cap0"]) / 2) if moral else (BASE_HISTORIA - d["y_base0"] - d["alto"])
    d.update({"t0": t0, "t1": t1, "y0": int(round(y0)), "sombra": SOMBRA["moral" if moral else "historia"]})
    bloques.append(d)


def subtitulo(fr, t):
    for b in bloques:
        if not (b["t0"] <= t < b["t1"]):
            continue
        y0, ch = b["y0"], b["ch"]
        ya, yb = max(0, y0), min(H, y0 + ch)
        reg = fr[ya:yb]
        txt = np.zeros(reg.shape[:2], np.float32); col = np.zeros_like(txt)
        glow = np.zeros_like(txt); sh = np.zeros_like(txt)
        for p in b["palabras"]:
            a = np.clip((t - p["t"] + 1 / FPS) / FUNDIDO, 0, 1)
            if a <= 0:
                continue
            c = 0.55 + 0.45 * a                                   # gris -> blanco
            x0, y0p, x1, y1 = p["bx"]
            ry0, ry1 = y0 + y0p - ya, y0 + y1 - ya
            cy0, cy1 = max(0, ry0), min(reg.shape[0], ry1)
            if cy1 <= cy0:
                continue
            s = (slice(cy0 - ry0, cy1 - ry0), slice(None))
            d = (slice(cy0, cy1), slice(x0, x1))
            m = p["m"][s] * a + p["bm"][s] * (1 - a)              # entra desenfocada y se enfoca
            txt[d] += m * a; col[d] += m * a * c
            glow[d] += p["g"][s] * a; sh[d] += p["sh"][s] * a
        reg *= (1 - b["sombra"] * np.clip(sh, 0, 1))[..., None]
        reg[:] = 1 - (1 - reg) * (1 - np.clip(glow, 0, 1))[..., None]   # halo blanco (screen)
        ta = np.clip(txt, 0, 1)[..., None]
        reg[:] = reg * (1 - ta) + col[..., None]
        return


# ---------- destello (Gabriel DeAz 36,7-37,1: 12 cuadros) ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
FUGA = np.clip(1 - np.hypot(xx - W * 0.15, yy - H * 0.55) / (H * 0.75), 0, 1)[..., None] ** 1.2
COLA = np.clip(1 - np.hypot(xx - W * 0.9, yy - H * 0.85) / (H * 0.95), 0, 1)[..., None] ** 0.8
NAR, AMA, BLANCO, ROSA_B, ROSA, ROJO = (1, .55, .2), (1, .82, .45), (1, .98, .94), (1, .82, .84), (1, .45, .55), (1, .3, .38)
PASOS = {-5: (NAR, .10, .45), -4: (NAR, .22, .65), -3: (AMA, .45, .55), -2: (BLANCO, .85, .1), -1: (BLANCO, .95, 0),
         0: (BLANCO, .92, 0), 1: (ROSA_B, .72, .2), 2: (ROSA, .55, .3), 3: (ROSA, .42, .3), 4: (ROJO, .30, .25),
         5: (ROJO, .18, .2), 6: (ROJO, .08, .12)}


def destello(fr, n):
    k = n - N_CORTE
    if k in PASOS:
        c, a, extra = PASOS[k]
        alfa = np.clip(a + extra * (FUGA if k < 0 else COLA), 0, 1)
        fr[:] = 1 - (1 - fr) * (1 - np.array(c, np.float32) * alfa)


# ---------- color del crudo (v6: NO oscurecer a la persona; cara ~85-90 de 255) ----------
_r = np.hypot((xx - W / 2) / (W * 0.62), (yy - H * 0.47) / (H * 0.62))
VINETA = (1 - COLOR["vineta"] * np.clip(_r - COLOR["vineta_desde"], 0, None) ** 1.4).clip(0.8, 1)[..., None].astype(np.float32)
BAL = np.array(COLOR["bal"], np.float32)


def color(f, y0=0):
    f *= BAL
    gris = f.mean(2, keepdims=True)
    f[:] = gris + (f - gris) * COLOR["sat"]
    f[:] = np.clip((f - COLOR["negro"]) / (COLOR["blanco"] - COLOR["negro"]), 0, 1) ** COLOR["gamma"]
    f[:] = f * f * (3 - 2 * f) * COLOR["s"] + f * (1 - COLOR["s"])
    f *= VINETA[y0:y0 + f.shape[0]]
    return f


# ---------- máscaras fijas (objetos del fondo; cámara quieta) ----------
# plan.TAPAR = [{"caja": (x0, y0, x1, y1), "izq": (xa, xb), "der": (xc, xd), "suave": 12}] en px del crudo (1080x1920):
# por fila, pared interpolada entre la media de las columnas izq y der del MISMO cuadro (sigue la exposición).
MASCARAS = []
for tp in TAPAR:
    x0, y0, x1, y1 = tp["caja"]; xa, xb = tp["izq"]; xc, xd = tp["der"]; sv = tp.get("suave", 12)
    X0, X1, Y0, Y1 = max(0, xa), min(W, xd), max(0, y0 - 3 * sv), min(H, y1 + 3 * sv)
    m = np.zeros((Y1 - Y0, X1 - X0), np.float32); m[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = 1
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sv)), np.float32)[..., None] / 255
    u = ((np.arange(X0, X1) - (xa + xb) / 2) / ((xc + xd) / 2 - (xa + xb) / 2)).clip(0, 1).astype(np.float32)[None, :, None]
    MASCARAS.append((X0, X1, Y0, Y1, xa, xb, xc, xd, m, u))


def tapar(cr):
    if not MASCARAS:
        return cr
    out = cr.copy()
    for X0, X1, Y0, Y1, xa, xb, xc, xd, m, u in MASCARAS:
        z = out[Y0:Y1, X0:X1].astype(np.float32)
        izq = cr[Y0:Y1, xa:xb].astype(np.float32).mean(1)[:, None]
        der = cr[Y0:Y1, xc:xd].astype(np.float32).mean(1)[:, None]
        out[Y0:Y1, X0:X1] = (z * (1 - m) + (izq * (1 - u) + der * u) * m + 0.5).astype(np.uint8)
    return out


# ---------- crudo por pieza ----------
def _decodificar():
    """argumentos de ffmpeg para leer el crudo en RGB 1080x1920 SDR (HDR del iPhone -> VideoToolbox)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,pix_fmt",
                        "-of", "default=nw=1", str(CM.CRUDO)], capture_output=True, text=True).stdout
    info = dict(x.split("=", 1) for x in r.splitlines() if "=" in x)
    vf, pre = [], []
    if CM.HDR:
        baja = "p010le" if "10" in info.get("pix_fmt", "") else "nv12"
        rot = {-90: "transpose=clock", 270: "transpose=clock", 90: "transpose=cclock", -270: "transpose=cclock",
               180: "hflip,vflip", -180: "hflip,vflip"}.get(int(CM.ROTACION), "")
        pre = ["-hwaccel", "videotoolbox", "-hwaccel_output_format", "videotoolbox_vld"]
        vf.append(f"scale_vt=color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,hwdownload,format={baja}")
        if rot:
            vf.append(rot)
    vf.append(f"scale={W}:{H}:flags=bicubic")
    return pre, ",".join(vf)


PRE, VF = _decodificar()


class Lector:
    def __init__(self):
        self.k, self.p, self.j, self.ult = None, None, -1, None

    def cuadro(self, k, j):
        if k != self.k:
            if self.p:
                self.p.kill()
            _, desde, hasta = piezas[k]
            self.p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", *PRE, "-ss", f"{desde:.3f}", "-t",
                                       f"{hasta - desde + 0.2:.3f}", "-i", str(CM.CRUDO), "-vf", VF, "-f", "rawvideo",
                                       "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
            self.k, self.j, self.ult = k, -1, None
        while self.j < j:
            b = self.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3:
                break
            self.ult = np.frombuffer(b, np.uint8).reshape(H, W, 3); self.j += 1
        return self.ult


def escala(im, s, cy):
    if s == 1:
        return im
    h, w = im.shape[:2]
    cw, chh = w / s, h / s
    y0 = min(max(cy - chh / 2, 0), h - chh)
    return np.asarray(Image.fromarray(im).resize((w, h), Image.BILINEAR, box=((w - cw) / 2, y0, (w + cw) / 2, y0 + chh)))


def cuadro(n, lec):
    t = n / FPS
    u = t * VEL                                   # tiempo de línea (sin acelerar)
    k = max(i for i, s in enumerate(INICIOS) if s <= u + 1e-6)
    cr = tapar(lec.cuadro(k, int(round((u - INICIOS[k]) * FPS))))
    if n < N_CORTE:
        f = np.empty((H, W, 3), np.float32)
        f[:LINEA] = arriba(t, n) * DEGRADE
        ven = cr[VENTANA_Y:VENTANA_Y + H - LINEA]
        f[LINEA:] = escala(ven, ZOOM_HISTORIA[k % len(ZOOM_HISTORIA)], ven.shape[0] * 0.4).astype(np.float32) / 255
        color(f[LINEA:], LINEA)
    else:
        f = escala(cr, ZOOM_MORAL.get(k, 1.0), H * 0.45).astype(np.float32) / 255
        color(f)
    subtitulo(f, t)
    destello(f, n)
    return f


def main():
    linea()
    if len(sys.argv) > 1 and sys.argv[1] == "linea":
        return
    a, b = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (0, DUR)
    n0, n1 = int(a * FPS), min(N, int(b * FPS))
    dst = CM.VIDEO_RENDER if len(sys.argv) <= 2 else CM.VIDEO_PRUEBA
    if len(sys.argv) > 2:                         # para mezcla.py --prueba
        json.dump({"desde": n0 / FPS, "hasta": n1 / FPS}, open(CM.TMP / "prueba.json", "w"))
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", CM.FPS_STR, "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-color_primaries", "bt709",
                            "-color_trc", "bt709", "-colorspace", "bt709", str(dst)], stdin=subprocess.PIPE)
    lec = Lector()
    for n in range(n0, n1):
        enc.stdin.write((np.clip(cuadro(n, lec), 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
        if n % 300 == 0:
            print(f"{n}/{n1}", flush=True)
    enc.stdin.close(); enc.wait()
    if lec.p:
        lec.p.kill()
    print("listo", dst, f"(cuadros {n0}-{n1}, destello en el cuadro {N_CORTE})")


if __name__ == "__main__":
    main()
