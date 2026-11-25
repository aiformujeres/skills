#!/usr/bin/env python3
"""Prueba de edicion estilo @herasmedia sobre un crudo a camara.

uso:  python heras.py [--hasta SEG] [--solo-audio] [--cuadros t1,t2,...]
Lee spec.py (bloques de contenido, textos corregidos, eventos graficos y mapa de sonido) y deja en salida/:
  heras-prueba.mp4        con musica y efectos
  heras-prueba-voz.mp4    solo voz (para comparar)
  cortes.txt, eventos.txt, ritmo.txt
"""
from __future__ import annotations

import argparse, difflib, json, math, os, re, subprocess, sys, unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))
import spec as S  # noqa: E402

# REMOTION=1 (29/09/26): el motor no dibuja titulos, pildoras, contadores, imagenes, flecha ni palabras gigantes;
# los hace graficos_remotion.py y los pone encima
REMOTION = bool(os.environ.get("REMOTION"))
if REMOTION:
    from remotion_datos import cubierto, gigante_cubierto  # noqa: E402

FPS = 30
W, H = 1080, 1920
SR = 48000
SRC_W, SRC_H = getattr(S, "SRC", (1080, 1620))   # tamano del crudo ya girado (spec.SRC)
GIRO = getattr(S, "GIRO", "transpose=1")          # filtro ffmpeg para dejarlo vertical ("null" si ya viene vertical)
FUENTES = Path.home() / "Claude-bases/Herasmedia - analisis edicion/recursos/fuentes"
if not (FUENTES / "Anton-Regular.ttf").exists():
    FUENTES = Path.home() / ".claude/skills/edicion-heras/fuentes"
SAL = RAIZ / "salida"
TMP = RAIZ / "tmp"


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


# Chip de video de la Mac (VideoToolbox) solo para INTERMEDIOS que despues se vuelven a codificar (10/10/26).
# Medido contra referencia sin perdida: -q:v 90 >= x264 crf14 en VMAF, SSIM y PSNR, con 60 veces menos CPU.
# Los FINALES siguen en x264 (con el chip pesarian el doble sin ganar tiempo de reloj).
# Detalle: ~/Trabajo/2 Recursos/Investigaciones/2026-10-10 auditoria cuellos de botella/cambios-renders.md
X264_FINAL = ["-c:v", "libx264", "-preset", "medium", "-crf", "18"]
CHIP_INTERMEDIO = ["-c:v", "h264_videotoolbox", "-q:v", "90"]   # lo que despues se vuelve a codificar


def turno():
    """Relanza este script dentro del turnero del kit (analizar-edicion/kit/turno.sh: 2 renders pesados a la vez en
    toda la Mac). Si ya esta adentro de un lugar o con SIN_TURNO=1, sigue directo (10/10/26)."""
    k = Path.home() / ".claude/skills/analizar-edicion/kit/turno.sh"
    lugar = os.environ.get("TURNO_LUGAR")
    if (lugar and Path(lugar).is_dir()) or os.environ.get("SIN_TURNO") or not k.exists():
        return
    sys.stdout.flush()
    os.execvp("zsh", ["zsh", str(k), sys.executable, *sys.argv])


# ============================================================ tipografia
@lru_cache(None)
def fuente(nombre: str, tam: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FUENTES / nombre), tam)


POP_SB = "Poppins-SemiBold.ttf"
SERIF = "InstrumentSerif-Regular.ttf"
SERIF_I = "InstrumentSerif-Italic.ttf"
POP_B = "Poppins-Bold.ttf"
ANTON = "Anton-Regular.ttf"


def ancho_texto(txt, f, track=0):
    return sum(f.getlength(c) for c in txt) + track * max(len(txt) - 1, 0)


def texto_img(txt: str, f, color=(255, 255, 255, 255), track=0.0, sombra=0.65, blur=9, glow=None, pad=40):
    """Texto con espaciado propio, sombra suave (y brillo opcional). Devuelve RGBA recortada."""
    return _texto_img(txt, f.path, f.size, color, track, sombra, blur, glow, pad)


@lru_cache(4096)
def _texto_img(txt, path, size, color, track, sombra, blur, glow, pad):
    f = fuente(Path(path).name, size)
    asc, desc = f.getmetrics()
    w = int(ancho_texto(txt, f, track)) + 2 * pad
    h = asc + desc + 2 * pad
    capa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    x = pad
    for c in txt:
        d.text((x, pad), c, font=f, fill=color)
        x += f.getlength(c) + track
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if sombra:
        a = capa.split()[3].filter(ImageFilter.GaussianBlur(blur))
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        sh.putalpha(a.point(lambda v: int(v * sombra)))
        out.alpha_composite(sh, (0, 3))
    if glow:
        a = capa.split()[3].filter(ImageFilter.GaussianBlur(glow[1]))
        g = Image.new("RGBA", (w, h), glow[0][:3] + (0,))
        g.putalpha(a.point(lambda v: int(v * glow[0][3] / 255)))
        out.alpha_composite(g)
    out.alpha_composite(capa)
    return out


def pegar(base: Image.Image, img: Image.Image, cx: float, cy: float, alpha=1.0, escala=1.0):
    if alpha <= 0.001 or escala <= 0.01:
        return
    if abs(escala - 1) > 0.005:
        img = img.resize((max(1, int(img.width * escala)), max(1, int(img.height * escala))), Image.BILINEAR)
    if alpha < 0.999:
        img = img.copy()
        img.putalpha(img.split()[3].point(lambda v: int(v * alpha)))
    base.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


# ============================================================ easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def e_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3


def e_inout(x):
    x = clamp(x); return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def e_back(x, s=1.7):
    x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


# ============================================================ palabras y cortes
def norm(w):
    w = unicodedata.normalize("NFKD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if not unicodedata.combining(c)))


def leer_audio(path, ch=1):
    r = run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-map", "0:a:0", "-ac", str(ch), "-ar", str(SR),
             "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch)


def energia(mono):
    n = SR // 100; m = len(mono) // n
    e = 20 * np.log10(np.sqrt((mono[: m * n].reshape(m, n) ** 2).mean(1)) + 1e-9)
    return np.maximum.reduce([np.roll(e, k) for k in (-2, -1, 0, 1, 2)])


def palabras_del_bloque(texto, groq, ini, fin, e):
    """Tiempos de inicio (crudo) de cada palabra corregida del bloque."""
    vis = texto.replace("/", " ").split()
    g = [w for w in groq if ini - 0.3 <= w["start"] <= fin + 0.1]
    a = [norm(w) for w in vis]; b = [norm(w["word"]) for w in g]
    t = [None] * len(a)
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(n):
            t[i + k] = g[j + k]["start"]
    idx = [i for i, v in enumerate(t) if v is not None]
    for i in range(len(t)):
        if t[i] is None:
            antes = [k for k in idx if k < i]; desp = [k for k in idx if k > i]
            if antes and desp:
                k0, k1 = antes[-1], desp[0]; t[i] = t[k0] + (t[k1] - t[k0]) * (i - k0) / (k1 - k0)
            elif antes: t[i] = t[antes[-1]] + 0.25 * (i - antes[-1])
            elif desp: t[i] = t[desp[0]] - 0.25 * (desp[0] - i)
            else: t[i] = ini
    # anclar al arranque real de la voz
    out = []
    for v in t:
        v = clamp(v, ini, fin)
        k = int(v * 100)
        if e[k] < S.UMBRAL_DB:
            j = k
            while j < min(len(e) - 1, k + 60) and e[j] < S.UMBRAL_DB: j += 1
            if j < k + 60: v = j / 100
        out.append(v)
    for i in range(1, len(out)):
        out[i] = max(out[i], out[i - 1] + 0.04)
    return vis, out


def piezas(e, ini, fin, arranques):
    i0, i1 = int(ini * 100), int(fin * 100)
    voz = e[i0:i1] > S.UMBRAL_DB
    for t in arranques:
        a, b = int((t - 0.02) * 100) - i0, int((t + 0.15) * 100) - i0
        voz[max(a, 0):max(min(b, len(voz)), 0)] = True
    segs, s = [], None
    for k, v in enumerate(list(voz) + [False]):
        if v and s is None: s = k
        elif not v and s is not None: segs.append([(i0 + s) / 100, (i0 + k) / 100]); s = None
    out = []
    for a, b in segs:
        if out and a - out[-1][1] < S.HUECO: out[-1][1] = b
        else: out.append([a, b])
    out = [[max(ini, a - S.PRE), min(fin, b + S.POST)] for a, b in out if b - a >= 0.06]
    res = []
    for a, b in out:
        if res and a <= res[-1][1]: res[-1][1] = max(res[-1][1], b)
        else: res.append([a, b])
    if getattr(S, "PAUSA_COMPRIMIR", False):
        res = comprimir_pausas(res, arranques)
    return res


def comprimir_pausas(pz, arranques):
    """Pausas adentro de una pieza (medidas como en el prompt de Kaisar: RMS de 10 ms, 11 dB bajo la mediana de la
    voz, 160 ms o mas) quedan en 50 ms: 30 despues de la cola y 20 antes de la palabra siguiente. Opcional
    (spec.PAUSA_COMPRIMIR). Nunca corta sobre el arranque de una palabra."""
    raw = ENERGIA_CRUDA
    voz_db = raw[raw > S.UMBRAL_DB]
    umbral = np.median(voz_db) + getattr(S, "PAUSA_REL_DB", -11.0) if len(voz_db) else -30.0
    minimo = getattr(S, "PAUSA_MIN", 0.16)
    tras, antes = getattr(S, "PAUSA_DEJA", (0.03, 0.02))
    out = []
    for a, b in pz:
        i0, i1 = int(a * 100), int(b * 100)
        quieto = raw[i0:i1] < umbral
        cortes, s = [], None
        for k, q in enumerate(list(quieto) + [False]):
            if q and s is None: s = k
            elif not q and s is not None:
                q0, q1 = (i0 + s) / 100, (i0 + k) / 100
                if q1 - q0 >= minimo and q0 > a + 0.05 and q1 < b - 0.05 and \
                        not any(q0 - 0.02 <= t <= q1 for t in arranques):
                    cortes.append((q0 + tras, q1 - antes))
                s = None
        x = a
        for c0, c1 in cortes:
            if c0 - x >= 0.06: out.append([x, c0]); x = c1
        out.append([x, b])
    if getattr(S, "PAUSA_UNIONES", False):
        # el aire de cada union (cola de una pieza + arranque de la siguiente) tambien queda en 50 ms
        for p in out:
            i0, i1 = int(p[0] * 100), int(p[1] * 100)
            fuerte = np.where(raw[i0:i1] >= umbral)[0]
            if not len(fuerte): continue
            primera = min((t for t in arranques if p[0] <= t <= p[1]), default=p[1])
            ini = min((i0 + fuerte[0]) / 100 - antes, primera - 0.02)
            fin = (i0 + fuerte[-1] + 1) / 100 + tras
            if fin - ini >= 0.06: p[0], p[1] = max(p[0], ini), min(p[1], fin)
    return out


class Linea:
    """Mapa crudo -> salida."""
    def __init__(self, pz):
        self.pz = pz
        self.o = []
        t = 0.0
        for a, b in pz:
            self.o.append(t); t += b - a
        self.dur = t

    def sal(self, tc):
        for (a, b), o in zip(self.pz, self.o):
            if tc < a: return o
            if tc <= b: return o + tc - a
        return self.dur

    def crudo(self, ts):
        for (a, b), o in zip(self.pz, self.o):
            if ts < o + (b - a): return a + max(0.0, ts - o)
        return self.pz[-1][1]

    def pieza(self, ts):
        for k, ((a, b), o) in enumerate(zip(self.pz, self.o)):
            if ts < o + (b - a): return k
        return len(self.pz) - 1


# ============================================================ graficos
def rrect(size, radio, fill, borde=None, ancho_borde=2):
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radio, fill=fill,
                        outline=borde, width=ancho_borde if borde else 0)
    return img


def con_sombra(img, blur=22, alpha=0.45, dy=10):
    pad = blur * 2
    out = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
    a = Image.new("L", out.size, 0); a.paste(img.split()[3], (pad, pad + dy))
    a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); sh.putalpha(a)
    out.alpha_composite(sh); out.alpha_composite(img, (pad, pad))
    return out


def check_icono(d, cx, cy, r, color=(46, 204, 113, 255)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
    d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)],
           fill=(255, 255, 255, 255), width=max(3, int(r * 0.22)), joint="curve")


def x_icono(d, cx, cy, r, color=(232, 0, 24, 255)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
    k = r * 0.38
    for p in [((cx - k, cy - k), (cx + k, cy + k)), ((cx - k, cy + k), (cx + k, cy - k))]:
        d.line(p, fill=(255, 255, 255, 255), width=max(3, int(r * 0.22)))


@lru_cache(256)
def pildora(txt, tam=46, fondo=(255, 255, 255, 30), borde=(255, 255, 255, 70), icono=None, padx=34, alto=96, color_txt=(255, 255, 255, 255)):
    f = fuente(POP_SB, tam)
    tw = ancho_texto(txt, f, -1)
    extra = alto - 18 if icono else 0
    w = int(tw + 2 * padx + extra); h = alto
    img = rrect((w, h), h // 2, fondo, borde, 2)
    d = ImageDraw.Draw(img)
    x = padx
    if icono == "check":
        check_icono(d, padx + (h - 30) / 2 - 6, h / 2, (h - 36) / 2); x += extra
    elif icono == "x":
        x_icono(d, padx + (h - 30) / 2 - 6, h / 2, (h - 36) / 2); x += extra
    t = texto_img(txt, f, color_txt, -1, sombra=0, pad=0)
    img.alpha_composite(t, (int(x), int((h - t.height) / 2) - 2))
    return con_sombra(img, 16, 0.35, 6)


@lru_cache(64)
def fila_check(n, txt, w=940, h=124, hecho=True, icono=None, letra=48, tam_icono=112, vidrio_=False):
    img = rrect((w, h), 30, (0, 0, 0, 0) if vidrio_ else (255, 255, 255, 26), None if vidrio_ else (255, 255, 255, 60), 2)
    d = ImageDraw.Draw(img)
    r = 36
    if icono:
        ic = png(icono, tam_icono)
        if ic.height > h + 10:
            ic = ic.resize((int(ic.width * (h + 10) / ic.height), h + 10), Image.LANCZOS)
        img.alpha_composite(ic, (int(20 + ic.width / 2 - ic.width / 2), int(h / 2 - ic.height / 2)))
    else:
        d.ellipse((26, h / 2 - r, 26 + 2 * r, h / 2 + r), fill=(255, 255, 255, 235))
        fn = texto_img(str(n), fuente(POP_B, 42), (15, 15, 20, 255), 0, sombra=0, pad=0)
        img.alpha_composite(fn, (int(26 + r - fn.width / 2), int(h / 2 - fn.height / 2 - 2)))
    t = texto_img(txt, fuente(POP_SB, letra), (255, 255, 255, 255), -1, sombra=0, pad=0)
    img.alpha_composite(t, ((tam_icono + 44) if icono else 128, int(h / 2 - t.height / 2 - 2)))
    if hecho:
        check_icono(d, w - 66, h / 2, min(34, h * 0.28))
    return img if vidrio_ else con_sombra(img, 16, 0.35, 6)


def fondo_puntos():
    img = Image.new("RGBA", (W, H), (11, 11, 15, 255))
    d = ImageDraw.Draw(img)
    for y in range(22, H, 45):
        for x in range(22, W, 45):
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(38, 38, 48, 255))
    # vineta suave
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse((-300, -200, W + 300, H + 200), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(220))
    oscuro = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    oscuro.putalpha(v.point(lambda a: int((255 - a) * 0.55)))
    img.alpha_composite(oscuro)
    return img


FONDO = None
PNG_DIR = RAIZ / "higgsfield" / "png"


@lru_cache(64)
def png(nombre, ancho):
    im = Image.open(PNG_DIR / f"{nombre}.png").convert("RGBA")
    return im.resize((ancho, int(im.height * ancho / im.width)), Image.LANCZOS)


# ============================================================ camara (hablante)
CARA = S.CARA   # ancla de la cara en el crudo girado (x, y de los ojos)


def ventana_cara(z):
    w = SRC_H * W / H / z; h = SRC_H / z   # ventana 9:16 con el alto del crudo
    s = H / h
    x0 = clamp(CARA[0] - w / 2, 0, SRC_W - w)
    y0 = clamp(S.OJOS_SRC - S.OJOS_OUT / s, 0, SRC_H - h)
    return x0, y0, w, h


PANEL = S.PIP_RECT
VENT_PANEL = S.PIP_VENT


def estado_camara(ts, modos):
    """Devuelve (rect destino, ventana fuente, radio, zoom) segun el modo en ts."""
    m_act, t0, z = "cara", 0.0, S.ZOOM_A
    prev = ("cara", S.ZOOM_A)
    corte = False
    for m in modos:
        if m["t"] <= ts:
            prev = (m_act, z)
            m_act, t0, z = m["modo"], m["t"], m.get("zoom", S.ZOOM_A)
            corte = m.get("corte", False)
    def geo(modo, zz):
        if modo == "cara":
            return (0, 0, W, H), ventana_cara(zz), 0
        return PANEL, VENT_PANEL, getattr(S, "PIP_RADIO", PANEL[2] / 2)
    r1, v1, rad1 = geo(m_act, z)
    if prev[0] != m_act and ts - t0 < S.TRANSICION and not corte:
        r0, v0, rad0 = geo(*prev)
        k = e_inout((ts - t0) / S.TRANSICION)
        lerp = lambda a, b: tuple(x + (y - x) * k for x, y in zip(a, b))
        r = lerp(r0, r1); rad = rad0 + (rad1 - rad0) * k
        # ventana: interpolar centro y ancho; el alto sigue al aspecto del rectangulo
        cx0, cy0 = v0[0] + v0[2] / 2, v0[1] + v0[3] / 2
        cx1, cy1 = v1[0] + v1[2] / 2, v1[1] + v1[3] / 2
        vw = v0[2] + (v1[2] - v0[2]) * k
        vh = vw * r[3] / r[2]
        if vh > SRC_H: vh = SRC_H; vw = vh * r[2] / r[3]
        cx = cx0 + (cx1 - cx0) * k; cy = cy0 + (cy1 - cy0) * k
        v = (clamp(cx - vw / 2, 0, SRC_W - vw), clamp(cy - vh / 2, 0, SRC_H - vh), vw, vh)
        return r, v, rad, m_act, k
    return r1, v1, rad1, m_act, 1.0


@lru_cache(64)
def mascara_redonda(w, h, rad):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), rad, fill=255)
    return m


_VINETA = None


def fondo_desenfocado(src):
    """Fondo premium: el mismo cuadro, desenfocado, oscurecido y con vineta."""
    global _VINETA
    x0, y0, w, h = ventana_cara(S.ZOOM_A)
    chico = src.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((90, 160), Image.BILINEAR)
    chico = chico.filter(ImageFilter.GaussianBlur(5))
    img = chico.resize((W, H), Image.BICUBIC).convert("RGBA")
    if _VINETA is None:
        v = Image.new("L", (W, H), 0)
        ImageDraw.Draw(v).ellipse((-260, -120, W + 260, H + 120), fill=255)
        v = v.filter(ImageFilter.GaussianBlur(260))
        _VINETA = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        _VINETA.putalpha(v.point(lambda a: int(150 + (255 - a) * 0.4)))
    img.alpha_composite(_VINETA)
    return img


MODO_CAPAS = False   # True al exportar capas sueltas para Premiere (no hay fondo que desenfocar)


def vidrio(lienzo, cx, cy, w, h, radio, alpha=1.0, tinte=(255, 255, 255, 22)):
    """Tarjeta de vidrio esmerilado: desenfoca lo que hay detras, aclara y pone borde fino."""
    if alpha <= 0.01: return
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    if MODO_CAPAS:
        sombra = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).rounded_rectangle((40, 50, w + 39, h + 49), radio, fill=(0, 0, 0, int(90 * alpha)))
        lienzo.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(24)), (x0 - 40, y0 - 40))
        tarjeta = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(tarjeta).rounded_rectangle((0, 0, w - 1, h - 1), radio, fill=(30, 32, 40, int(150 * alpha)),
                                                  outline=(255, 255, 255, int(60 * alpha)), width=2)
        lienzo.alpha_composite(tarjeta, (x0, y0))
        return
    x0c, y0c = max(0, x0), max(0, y0)
    reg = lienzo.crop((x0c, y0c, min(W, x0 + w), min(H, y0 + h)))
    if reg.width < 4 or reg.height < 4: return
    borr = reg.filter(ImageFilter.GaussianBlur(22))
    capa = Image.new("RGBA", reg.size, (0, 0, 0, 0))
    capa.alpha_composite(borr)
    capa.alpha_composite(Image.new("RGBA", reg.size, (tinte[0], tinte[1], tinte[2], int(tinte[3]))))
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radio, fill=int(255 * alpha))
    m = m.crop((x0c - x0, y0c - y0, x0c - x0 + reg.width, y0c - y0 + reg.height))
    capa.putalpha(m)
    sombra = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((40, 50, w + 39, h + 49), radio, fill=(0, 0, 0, int(110 * alpha)))
    lienzo.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(24)), (x0 - 40, y0 - 40))
    lienzo.alpha_composite(capa, (x0c, y0c))
    borde = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(borde).rounded_rectangle((0, 0, w - 1, h - 1), radio, outline=(255, 255, 255, int(60 * alpha)), width=2)
    lienzo.alpha_composite(borde, (x0, y0))


def dibujar_hablante(lienzo, src: Image.Image, ts, modos):
    r, v, rad, modo, k = estado_camara(ts, modos)
    x, y, w, h = [int(round(a)) for a in r]
    rec = src.crop((int(v[0]), int(v[1]), int(v[0] + v[2]), int(v[1] + v[3]))).resize((w, h), Image.BILINEAR)
    if rad > 0.5 or (x, y, w, h) != (0, 0, W, H):
        if modo != "cara" or k < 1:
            lienzo.alpha_composite(fondo_desenfocado(src) if getattr(S, "FONDO_VIDEO", False) else FONDO)
        rec = rec.convert("RGBA")
        if rad > 0.5:
            rec.putalpha(mascara_redonda(w, h, int(rad)))
            sombra = con_sombra(rec, 26, 0.5, 12)
            lienzo.alpha_composite(sombra, (x - 52, y - 52))
            if modo != "cara" and getattr(S, "PIP_BORDE_FINO", False):
                fino = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                ImageDraw.Draw(fino).rounded_rectangle((0, 0, w - 1, h - 1), int(rad), outline=(255, 255, 255, int(70 * k)), width=2)
                lienzo.alpha_composite(fino, (x, y))
            if modo != "cara" and getattr(S, "PIP_ANILLO", True):
                anillo = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0))
                ImageDraw.Draw(anillo).rounded_rectangle((2, 2, w + 13, h + 13), int(rad) + 6,
                                                          outline=(255, 255, 255, int(235 * k)), width=6)
                lienzo.alpha_composite(anillo, (x - 8, y - 8))
        else:
            lienzo.alpha_composite(rec, (x, y))
    else:
        lienzo.paste(rec, (0, 0))
    return modo, k


# ============================================================ subtitulos
def bloques_sub(vis, tiempos, fin_bloque):
    """Bloques de 1 a 3 palabras, maximo ~16 caracteres, cortando en puntuacion."""
    out, cur = [], []
    for i, (w, t) in enumerate(zip(vis, tiempos)):
        cur.append((w, t))
        txt = " ".join(p for p, _ in cur)
        corta = w[-1] in ",.?!:" or len(cur) == 3 or len(txt) >= 14
        sig = vis[i + 1] if i + 1 < len(vis) else None
        if sig and len(txt + " " + sig) > 17: corta = True
        if corta or sig is None:
            out.append({"txt": txt.strip(",."), "ini": cur[0][1], "ultima": cur[-1][1]}); cur = []
    for k in range(len(out)):
        out[k]["fin"] = out[k + 1]["ini"] if k + 1 < len(out) else fin_bloque
    return out


def dibujar_sub(lienzo, txt, modo, k):
    hacia_pip = k if modo != "cara" else 1 - k        # 0 = en cara, 1 = junto al circulo
    tam = S.SUB_TAM + (S.SUB_TAM_PIP - S.SUB_TAM) * hacia_pip
    f = fuente(POP_SB, int(tam))
    while ancho_texto(txt, f, -1.5) > (S.SUB_W_PIP if hacia_pip > 0.5 else 940) and f.size > 40:
        f = fuente(POP_SB, f.size - 2)
    img = texto_img(txt, f, (255, 255, 255, 255), -1.5, sombra=0.75, blur=10)
    x = W / 2 + (S.SUB_X_PIP - W / 2) * hacia_pip
    y = S.SUB_Y_CARA + (S.SUB_Y_PIP - S.SUB_Y_CARA) * hacia_pip
    pegar(lienzo, img, x, y)


def dibujar_gigante(lienzo, ev, ts, modo):
    """Frase chica que se arma por palabra + palabra gigante en Anton."""
    y = ev.get("y") or (S.GIG_Y_CARA if modo == "cara" else S.GIG_Y_PANEL)
    chica = [p for p in ev["chica"] if p[1] <= ts] if modo != "cara" else []
    if chica:
        txt = " ".join(p[0] for p in chica)
        img = texto_img(txt, fuente(POP_SB, 56), (255, 255, 255, 255), -1.5, sombra=0.75, blur=10)
        pegar(lienzo, img, W / 2, y - ev.get("sep", 150))
    if ts >= ev["t_grande"]:
        tam = ev.get("tam", 230 if modo != "cara" else S.GIG_TAM_CARA)
        f = fuente(ANTON, tam)
        while ancho_texto(ev["grande"], f, 2) > 960 and tam > 90:
            tam -= 10; f = fuente(ANTON, tam)
        img = texto_img(ev["grande"], f, ev.get("color", (255, 255, 255, 255)), 2, sombra=0.7, blur=18,
                        glow=ev.get("glow"))
        x = (ts - ev["t_grande"]) / 0.13
        pop = ev.get("pop", getattr(S, "POP_GIGANTE", 1.12))
        pegar(lienzo, img, W / 2, y + 20, escala=pop - (pop - 1) * e_out(x))


# ============================================================ eventos graficos
def alpha_de(ev, ts, ent=0.2, sal=0.18):
    a = e_out((ts - ev["ini"]) / ent)
    if "fin" in ev: a *= 1 - e_out((ts - (ev["fin"] - sal)) / sal)
    return a


def ev_pildoras(lienzo, ev, ts):
    """Pildoras que entran escalonadas con la palabra."""
    for p in ev["items"]:
        if ts < p["t"]: continue
        a = e_out((ts - p["t"]) / 0.22)
        if "fin" in ev: a *= 1 - e_out((ts - (ev["fin"] - 0.18)) / 0.18)
        if getattr(S, "VIDRIO", False) and not p.get("fondo"):
            img = pildora(p["txt"], p.get("tam", 46), (255, 255, 255, 0), None, p.get("icono"), 34, p.get("alto", 96))
            vidrio(lienzo, p["x"], p["y"] + 26 * (1 - a), img.width - 32, p.get("alto", 96), p.get("alto", 96) // 2, a)
        else:
            img = pildora(p["txt"], p.get("tam", 46), p.get("fondo", (255, 255, 255, 30)), p.get("borde", (255, 255, 255, 70)),
                          p.get("icono"), 34, p.get("alto", 96))
        pegar(lienzo, img, p["x"], p["y"] + 26 * (1 - a), a)


def ev_titulo(lienzo, ev, ts):
    a = alpha_de(ev, ts, 0.25)
    y = ev["y"]
    for txt, fn, tam, dy, col in ev["lineas"]:
        f = fuente(fn, tam)
        img = texto_img(txt, f, col, -1.5 if fn not in (ANTON, SERIF, SERIF_I) else (2 if fn == ANTON else 0), sombra=0.75, blur=12,
                        glow=((255, 255, 255, 90), 16) if fn == ANTON else None)
        e = (ts - ev["ini"]) / 0.3
        if 0 <= e < 1 and getattr(S, "ENTRADA_DESENFOQUE", False):
            img = img.filter(ImageFilter.GaussianBlur(10 * (1 - e_out(e))))
        pegar(lienzo, img, ev.get("x", W / 2), y + dy + 18 * (1 - a), a)


def ev_checklist(lienzo, ev, ts):
    a0 = alpha_de(ev, ts)
    if ev.get("uno_por_vez"):
        vis = [i for i, it in enumerate(ev["items"]) if ts >= it["t"]]
        if not vis: return
        i = vis[-1]; it = ev["items"][i]
        a = e_out((ts - it["t"]) / 0.2) * a0
        img = fila_check(i + 1, it["txt"], w=940, h=ev.get("alto", 170), hecho=ts >= it["t"] + 0.18,
                         icono=it.get("icono"), letra=ev.get("letra", 54), tam_icono=ev.get("tam_icono", 150),
                         vidrio_=getattr(S, "VIDRIO", False))
        if getattr(S, "VIDRIO", False):
            vidrio(lienzo, W / 2, ev["y"] + 40 * (1 - a), 940, ev.get("alto", 170), 34, a)
        pegar(lienzo, img, W / 2, ev["y"] + 40 * (1 - a), a)
        n = len(ev["items"]); d = ImageDraw.Draw(lienzo)
        for j in range(n):
            cx = W / 2 + (j - (n - 1) / 2) * 34; cy = ev["y"] + ev.get("alto", 170) / 2 + 40
            col = (255, 255, 255, int(235 * a0)) if j <= i else (255, 255, 255, int(70 * a0))
            d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=col)
        return
    if ev.get("titulo"):
        img = texto_img(ev["titulo"], fuente(POP_SB, 56), (255, 255, 255, 230), -1.5, sombra=0.7)
        pegar(lienzo, img, W / 2, ev["y"] - ev.get("sep_titulo", 105), a0)
    for i, it in enumerate(ev["items"]):
        if ts < it["t"]: continue
        a = e_out((ts - it["t"]) / 0.22) * (a0 if "fin" in ev else 1)
        hecho = ts >= it["t"] + 0.18
        img = fila_check(i + 1, it["txt"], hecho=hecho, icono=it.get("icono"))
        pegar(lienzo, img, W / 2, ev["y"] + i * ev.get("paso", 148) + 30 * (1 - a), a)


def ev_calendario(lienzo, ev, ts):
    a0 = alpha_de(ev, ts)
    n, cols, c, gap = ev["n"], ev.get("cols", 7), ev.get("celda", 122), ev.get("gap", 14)
    filas = math.ceil(n / cols)
    x0 = W / 2 - (cols * c + (cols - 1) * gap) / 2
    y0 = ev["y"]
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    llenos = int(clamp((ts - ev["t_llenar"]) / ev["cada"], 0, n)) if ts >= ev["t_llenar"] else 0
    for i in range(n):
        cx = x0 + (i % cols) * (c + gap); cy = y0 + (i // cols) * (c + gap)
        lleno = i < llenos
        d.rounded_rectangle((cx, cy, cx + c, cy + c), max(8, int(c * 0.2)), fill=(ev.get("color_lleno", (247, 227, 8, 255))) if lleno else (255, 255, 255, 26),
                            outline=(255, 255, 255, 70), width=2)
        t = texto_img(str(i + 1), fuente(POP_B, int(c * 0.33)), (20, 20, 20, 255) if lleno else (255, 255, 255, 170), 0, sombra=0, pad=0)
        capa.alpha_composite(t, (int(cx + c / 2 - t.width / 2), int(cy + c / 2 - t.height / 2 - 3)))
    if a0 < 1:
        capa.putalpha(capa.split()[3].point(lambda v: int(v * a0)))
    lienzo.alpha_composite(capa)
    if ev.get("sin_titulo"):
        return
    # numero grande arriba
    img = texto_img(f"{llenos if llenos else 0} DÍAS" if ts < ev["t_llenar"] + n * ev["cada"] else f"{n} DÍAS",
                    fuente(ANTON, 170), (255, 255, 255, 255), 2, sombra=0.7, blur=16, glow=((255, 255, 255, 80), 18))
    pegar(lienzo, img, W / 2, y0 - 130, a0)
    if ts >= ev["t_ok"]:
        a = e_out((ts - ev["t_ok"]) / 0.2) * a0
        img = pildora("Activos", 48, (46, 204, 113, 235), (255, 255, 255, 90), "check", 34, 100)
        pegar(lienzo, img, W / 2, y0 + filas * (c + gap) + 70, a, escala=0.9 + 0.1 * e_back((ts - ev["t_ok"]) / 0.25))


def ev_linea(lienzo, ev, ts):
    a0 = alpha_de(ev, ts)
    x0, y0, w, h = 110, ev["y"], 860, ev.get("alto", 400)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for i in range(5):
        yy = y0 + h - i * h / 4
        d.line((x0, yy, x0 + w, yy), fill=(255, 255, 255, 30), width=2)
    pts = [(0, 0.08), (0.25, 0.18), (0.5, 0.42), (0.75, 0.66), (1.0, 0.95)]
    k = e_inout((ts - ev["t_dibujar"]) / ev["dur"])
    L = []
    for i in range(len(pts) - 1):
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
        for s in np.linspace(0, 1, 25):
            L.append((xa + (xb - xa) * s, ya + (yb - ya) * s))
    L = L[: max(2, int(len(L) * k))]
    P = [(x0 + px * w, y0 + h - py * h) for px, py in L]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    col = ev.get("color", (83, 255, 29, 255))
    ImageDraw.Draw(glow).line(P, fill=col[:3] + (200,), width=18, joint="curve")
    capa.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(capa)
    d.line(P, fill=col, width=9, joint="curve")
    ex, ey = P[-1]
    d.ellipse((ex - 14, ey - 14, ex + 14, ey + 14), fill=(255, 255, 255, 255))
    for i, et in enumerate(ev.get("etiquetas_x", [])):
        t = texto_img(et, fuente(POP_SB, 30), (255, 255, 255, 150), 0, sombra=0, pad=0)
        capa.alpha_composite(t, (int(x0 + i * w / 3 - t.width / 2), int(y0 + h + 20)))
    if a0 < 1:
        capa.putalpha(capa.split()[3].point(lambda v: int(v * a0)))
    lienzo.alpha_composite(capa)
    img = texto_img(ev["titulo"], fuente(ANTON, ev.get("tam_titulo", 120)), (255, 255, 255, 255), 2, sombra=0.7, blur=14)
    pegar(lienzo, img, W / 2, y0 - ev.get("sep_titulo", 110), a0)
    if ts >= ev["t_etiqueta"]:
        a = e_out((ts - ev["t_etiqueta"]) / 0.2) * a0
        img = pildora(ev["etiqueta"], 42, ev.get("fondo_etiqueta", (83, 255, 29, 230)), None, "check", 30, 88, ev.get("color_etiqueta", (10, 10, 10, 255)))
        pegar(lienzo, img, x0 + img.width / 2 - 20, y0 + 30, a)


def ev_contador(lienzo, ev, ts):
    a0 = alpha_de(ev, ts)
    k = e_out((ts - ev["t_contar"]) / ev["dur"])
    v = ev["desde"] + (ev["hasta"] - ev["desde"]) * k
    txt = ev["fmt"].format(int(round(v))).replace(",", ".")
    img = texto_img(txt, fuente(ANTON, ev.get("tam", 240)), ev.get("color", (255, 255, 255, 255)), 3, sombra=0.7,
                    blur=18, glow=(ev.get("glow", (255, 255, 255, 110)), 22))
    cx = ev.get("x", W / 2)
    pegar(lienzo, img, cx, ev["y"], a0)
    ftxt = SERIF if getattr(S, "SERIF_ETIQUETAS", False) else POP_SB
    if ev.get("sub"):
        s = texto_img(ev["sub"], fuente(ftxt, ev.get("tam_txt", 58)), (255, 255, 255, 235), -1.5 if ftxt == POP_SB else 0, sombra=0.7)
        pegar(lienzo, s, cx, ev["y"] + ev.get("tam", 240) * 0.62, a0)
    if ev.get("sobre"):
        s = texto_img(ev["sobre"], fuente(ftxt, ev.get("tam_txt", 58)), (255, 255, 255, 235), -1.5 if ftxt == POP_SB else 0, sombra=0.7)
        pegar(lienzo, s, cx, ev["y"] - ev.get("tam", 240) * 0.62, a0)


def ev_duelo(lienzo, ev, ts):
    a0 = alpha_de(ev, ts)
    rev = e_out((ts - ev["t_revelar"]) / 0.25) if ts >= ev["t_revelar"] else 0.0
    for lado, it in (("izq", ev["a"]), ("der", ev["b"])):
        if ts < it["t"]: continue
        a = e_out((ts - it["t"]) / 0.22) * a0
        gana = lado == "der"
        w, h = ev.get("ancho", 470), ev.get("alto", 410)
        base = (255, 255, 255, 26)
        tinte = (83, 200, 60, 90) if gana else (232, 0, 24, 90)
        fill = tuple(int(base[i] + (tinte[i] - base[i]) * rev) for i in range(4))
        vid = getattr(S, "VIDRIO", False)
        img = rrect((w, h), 34, fill if not vid else (fill[0], fill[1], fill[2], int(fill[3] * 0.8)), None if vid else (255, 255, 255, 70), 2)
        d = ImageDraw.Draw(img)
        yy = 60
        for ln in it["txt"].split("\n"):
            t = texto_img(ln, fuente(POP_SB, ev.get("letra", 56)), (255, 255, 255, 255), -1.5, sombra=0, pad=0)
            img.alpha_composite(t, (int(w / 2 - t.width / 2), yy)); yy += int(ev.get("letra", 56) * 1.36)
        if rev > 0:
            (check_icono if gana else x_icono)(d, w / 2, h - ev.get("icono_dy", 70), ev.get("r_icono", 42) * rev)
        esc = 1 + (0.13 if gana else -0.09) * rev
        cx = W / 2 + (-258 if lado == "izq" else 258)
        if vid:
            vidrio(lienzo, cx, ev["y"] + 24 * (1 - a), int(w * esc), int(h * esc), 34, a)
        else:
            img = con_sombra(img, 18, 0.4, 8)
        pegar(lienzo, img, cx, ev["y"] + 24 * (1 - a), a, esc)


def ev_grilla(lienzo, ev, ts):
    a0 = alpha_de(ev, ts)
    cols, filas, c, gap = ev.get("cols", 6), ev.get("filas", 5), ev.get("celda", 100), ev.get("gap", 12)
    x0 = W / 2 - (cols * c + (cols - 1) * gap) / 2
    y0 = ev["y"]
    llenos = int(clamp((ts - ev["t_llenar"]) / ev["cada"], 0, cols * filas)) if ts >= ev["t_llenar"] else 0
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    for i in range(cols * filas):
        cx = x0 + (i % cols) * (c + gap); cy = y0 + (i // cols) * (c + gap)
        lleno = i < llenos
        d.rounded_rectangle((cx, cy, cx + c, cy + c), 22, fill=(255, 255, 255, 235) if lleno else (255, 255, 255, 22),
                            outline=(255, 255, 255, 60), width=2)
        if lleno:
            m = c / 2
            k = c / 118
            d.polygon([(cx + m - 16 * k, cy + m - 22 * k), (cx + m - 16 * k, cy + m + 22 * k), (cx + m + 22 * k, cy + m)], fill=(12, 12, 16, 255))
    if a0 < 1:
        capa.putalpha(capa.split()[3].point(lambda v: int(v * a0)))
    lienzo.alpha_composite(capa)
    img = texto_img(ev["titulo"], fuente(ANTON, ev.get("tam_titulo", 110)), (255, 255, 255, 255), 2, sombra=0.7, blur=14)
    pegar(lienzo, img, W / 2, y0 - ev.get("sep_titulo", 95), a0)


def ev_cta(lienzo, ev, ts):
    a0 = alpha_de(ev, ts)
    # boton
    w, h = 720, 128
    if ev.get("boton") is None:
        # rebota solo hacia abajo (29/09: hacia arriba rozaba el subtitulo, que ahora va en 1195)
        b = 16 * abs(math.sin((ts - ev["ini"]) * 2 * math.pi * 0.8))
        fl = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        ImageDraw.Draw(fl).line([(20, 45), (70, 95), (120, 45)], fill=(255, 255, 255, 255), width=16, joint="curve")
        pegar(lienzo, con_sombra(fl, 10, 0.6, 4), W / 2, ev["y"] + b, a0)
        return
    tap = ts - ev["t_tap"]
    esc = 1.0
    if 0 <= tap < 0.35:
        esc = 1 - 0.07 * math.sin(math.pi * tap / 0.35)
    img = rrect((w, h), 26, (255, 255, 255, 250))
    d = ImageDraw.Draw(img)
    t = texto_img(ev["boton"], fuente(POP_SB, 50), (18, 18, 22, 255), -1, sombra=0, pad=0)
    img.alpha_composite(t, (int(w / 2 - t.width / 2 - 20), int(h / 2 - t.height / 2 - 3)))
    d.line([(w - 90, h / 2 - 16), (w - 70, h / 2), (w - 90, h / 2 + 16)], fill=(18, 18, 22, 255), width=6, joint="curve")
    img = con_sombra(img, 22, 0.5, 10)
    pegar(lienzo, img, W / 2, ev["y"], a0, esc)
    if 0 <= tap < 0.5:
        r = 40 + 220 * e_out(tap / 0.5)
        anillo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(anillo).ellipse((W / 2 + 180 - r, ev["y"] - r, W / 2 + 180 + r, ev["y"] + r),
                                       outline=(255, 255, 255, int(200 * (1 - tap / 0.5))), width=6)
        lienzo.alpha_composite(anillo)
    # flecha que rebota
    b = 16 * math.sin((ts - ev["ini"]) * 2 * math.pi * 1.6)
    fl = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    ImageDraw.Draw(fl).line([(20, 40), (60, 80), (100, 40)], fill=(255, 255, 255, 255), width=14, joint="curve")
    pegar(lienzo, con_sombra(fl, 10, 0.5, 4), W / 2, ev["y"] + 150 + b, a0)


@lru_cache(4)
def doc_borroso(titulo):
    w, h = 620, 760
    img = rrect((w, h), 30, (250, 250, 248, 255))
    d = ImageDraw.Draw(img)
    cuerpo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(cuerpo)
    y = 170
    for i in range(1, 6):
        dc.ellipse((50, y, 100, y + 50), fill=(247, 227, 8, 255))
        t = texto_img(str(i), fuente(POP_B, 32), (20, 20, 20, 255), 0, sombra=0, pad=0)
        cuerpo.alpha_composite(t, (int(75 - t.width / 2), int(y + 25 - t.height / 2 - 2)))
        dc.rounded_rectangle((125, y + 4, 125 + 380 - i * 22, y + 22), 8, fill=(40, 40, 46, 255))
        dc.rounded_rectangle((125, y + 32, 125 + 300 - (i % 3) * 40, y + 46), 7, fill=(150, 150, 158, 255))
        y += 108
    img.alpha_composite(cuerpo.filter(ImageFilter.GaussianBlur(9)))
    t = texto_img(titulo, fuente(ANTON, 76), (18, 18, 22, 255), 1, sombra=0, pad=0)
    img.alpha_composite(t, (int(w / 2 - t.width / 2), 50))
    return con_sombra(img, 30, 0.55, 14)


def ev_regalo(lienzo, ev, ts):
    a = alpha_de(ev, ts, 0.25)
    pegar(lienzo, doc_borroso(ev["titulo"]), W / 2, ev["y"] + 40 * (1 - a), a, ev.get("escala", 1.0) * (0.92 + 0.08 * a))


def ev_flash(lienzo, ev, ts):
    k = (ts - ev["ini"]) * FPS
    if 0 <= k < 2:
        f = Image.new("RGBA", (W, H), (255, 255, 255, int(235 * (1 - k / 2))))
        lienzo.alpha_composite(f)


def ev_imagen(lienzo, ev, ts):
    t = ev.get("t", ev["ini"])
    if ts < t: return
    a = e_out((ts - t) / 0.22)
    if "fin" in ev: a *= 1 - e_out((ts - (ev["fin"] - 0.18)) / 0.18)
    esc = (0.9 + 0.1 * e_out((ts - t) / 0.3)) if getattr(S, "ENTRADA_DESENFOQUE", False) else 0.82 + 0.18 * e_back((ts - t) / 0.35)
    dy = 10 * math.sin(2 * math.pi * 0.45 * (ts - t)) if ev.get("flotar") else 0
    img = png(ev["archivo"], ev["ancho"])
    if ev.get("circulo_vidrio"):
        dia = int(ev["ancho"] * 1.32)
        vidrio(lienzo, ev["x"], ev["y"] + dy, int(dia * esc), int(dia * esc), int(dia * esc) // 2, a)
    if ev.get("sombra_fondo"):
        g = Image.new("RGBA", (int(img.width * 1.15), int(img.height * 1.3)), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse((0, 0, g.width - 1, g.height - 1), fill=(0, 0, 0, 190))
        pegar(lienzo, g.filter(ImageFilter.GaussianBlur(40)), ev["x"], ev["y"], a, esc)
    pegar(lienzo, img, ev["x"], ev["y"] + dy, a, esc)


# ============================================================ fotos (prueba social, 29/09/26)
@lru_cache(24)
def foto_tarjeta(archivo, w, h, fx=0.5, fy=0.5, radio=30):
    """Foto recortada a w x h con esquinas redondeadas, borde fino y sombra (RGBA con margen de 40 px)."""
    im = ImageOps.fit(Image.open(RAIZ / archivo).convert("RGB"), (w, h), Image.LANCZOS, centering=(fx, fy)).convert("RGBA")
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radio, fill=255)
    im.putalpha(m)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radio, outline=(255, 255, 255, 110), width=3)
    out = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    sombra = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((40, 52, w + 39, h + 51), radio, fill=(0, 0, 0, 150))
    out.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(22)))
    out.alpha_composite(im, (40, 40))
    return out


@lru_cache(8)
def foto_completa(archivo, fx=0.5, fy=0.5, ajuste="cubrir", cy=780):
    """Foto a pantalla completa (1080x1920) con un degradado oscuro abajo para que se lea el subtitulo.
    ajuste="contener": la foto entera (fotos grupales casi cuadradas o apaisadas) a lo ancho, redondeada, centrada en
    cy, sobre la misma foto desenfocada y oscurecida."""
    src = Image.open(RAIZ / archivo).convert("RGB")
    if ajuste == "contener":
        fondo = ImageOps.fit(src, (W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
        im = Image.blend(fondo, Image.new("RGB", (W, H), (0, 0, 0)), 0.45).convert("RGBA")
        fw = W - 60; fh = int(src.height * fw / src.width)
        if fh > 1250: fh = 1250; fw = int(src.width * fh / src.height)
        ft = src.resize((fw, fh), Image.LANCZOS).convert("RGBA")
        m = Image.new("L", (fw, fh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, fw - 1, fh - 1), 34, fill=255)
        ft.putalpha(m)
        im.alpha_composite(ft, ((W - fw) // 2, max(200, int(cy - fh / 2))))
    else:
        im = ImageOps.fit(src, (W, H), Image.LANCZOS, centering=(fx, fy)).convert("RGBA")
    g = Image.new("L", (1, H), 0)
    for y in range(H):
        g.putpixel((0, y), int(170 * clamp((y - 900) / 700)) if y > 900 else int(70 * clamp((260 - y) / 260)))
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); capa.putalpha(g.resize((W, H)))
    im.alpha_composite(capa)
    return im


def ev_foto(lienzo, ev, ts):
    """{"tipo": "foto", "archivo": "recursos/x.jpg", "ini", "fin", "modo": "tarjeta"|"completa",
        tarjeta: "x", "y" (centro), "ancho", "alto"; "foco": [fx, fy] (0-1, donde centrar el recorte);
        completa: "zoom": [1.0, 1.07] (acercamiento lento), "ajuste": "cubrir" | "contener" (foto entera sobre su fondo
        desenfocado, para fotos grupales), "cy": centro vertical de la foto con "contener" (780 por defecto)}"""
    fx, fy = ev.get("foco", (0.5, 0.5))
    fin = ev.get("fin", ts + 1)
    if ev.get("modo") == "completa":
        a = e_out((ts - ev["ini"]) / 0.08) * (1 - e_out((ts - (fin - 0.08)) / 0.08))
        z0, z1 = ev.get("zoom", (1.0, 1.07))
        k = z0 + (z1 - z0) * clamp((ts - ev["ini"]) / max(0.1, fin - ev["ini"]))
        base = foto_completa(ev["archivo"], fx, fy, ev.get("ajuste", "cubrir"), ev.get("cy", 780))
        if abs(k - 1) > 0.002:
            big = base.resize((int(W * k), int(H * k)), Image.BILINEAR)
            x0, y0 = (big.width - W) // 2, int((big.height - H) * fy)
            base = big.crop((x0, y0, x0 + W, y0 + H))
        pegar(lienzo, base, W / 2, H / 2, a)
        return
    a = e_out((ts - ev["ini"]) / 0.22) * (1 - e_out((ts - (fin - 0.18)) / 0.18))
    esc = 0.93 + 0.07 * e_out((ts - ev["ini"]) / 0.3)
    pegar(lienzo, foto_tarjeta(ev["archivo"], int(ev["ancho"]), int(ev["alto"]), fx, fy, ev.get("radio", 30)),
          ev["x"], ev["y"], a, esc)


_CLIPS = {}


def cuadros_clip(ev):
    clave = (ev["archivo"], ev["modo"])
    if clave not in _CLIPS:
        if ev["modo"] == "full":
            w, h = 540, 960
            vf = f"scale=960:960,crop={w}:{h}:(iw-{w})/2:0" if ev.get("cuadrado") else f"scale={w}:{h}"
        else:
            w, h = ev["rect"][2], ev["rect"][3]
            vf = f"scale={w}:{h}"
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(RAIZ / ev["archivo"]), "-vf", vf + ",fps=30",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
        arr = np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w, 3)
        _CLIPS[clave] = arr
    return _CLIPS[clave]


def ev_clip(lienzo, ev, ts):
    arr = cuadros_clip(ev)
    i = int(ev.get("desde", 0) * 30 + (ts - ev["ini"]) * 30 * ev.get("velocidad", 1.0))
    i = max(0, min(len(arr) - 1, i))
    fr = arr[i]
    a = e_out((ts - ev["ini"]) / ev.get("entrada", 0.08))
    if "fin" in ev: a *= 1 - e_out((ts - (ev["fin"] - 0.12)) / 0.12)
    if ev["modo"] == "full":
        img = Image.fromarray(fr).resize((W, H), Image.BILINEAR).convert("RGBA")
        if a < 0.999: img.putalpha(int(255 * a))
        lienzo.alpha_composite(img)
    else:
        x, y, w, h = ev["rect"]
        luma = fr.max(axis=2).astype(np.float32) / 255
        alfa = np.clip((luma - 0.05) * 2.6, 0, 1) * a
        rgba = np.dstack([fr, (alfa * 255).astype(np.uint8)])
        lienzo.alpha_composite(Image.fromarray(rgba, "RGBA"), (int(x), int(y)))


DIBUJAR = {"imagen": ev_imagen, "clip": ev_clip, "pildoras": ev_pildoras, "titulo": ev_titulo, "checklist": ev_checklist, "calendario": ev_calendario,
           "linea": ev_linea, "contador": ev_contador, "duelo": ev_duelo, "grilla": ev_grilla, "cta": ev_cta,
           "regalo": ev_regalo, "flash": ev_flash, "foto": ev_foto}


# ============================================================ sonido
def leer_mp3(path):
    return leer_audio(path, 2)


def lufs_de(x):
    tmp = TMP / "lufs.wav"
    import soundfile as sf
    sf.write(tmp, x, SR)
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", str(tmp), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


def tic(freq=9000, dur=0.018):
    t = np.arange(int(SR * dur)) / SR
    s = np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.004)
    return np.stack([s, s], 1).astype(np.float32)


def mezclar(voz, linea, mapa, total, stems=None):
    """Voz + musica por secciones (con silencios) + efectos."""
    out = np.zeros((int(total * SR) + SR, 2), np.float32)
    out[: len(voz)] += voz
    mus = np.zeros_like(out)
    for sec in mapa["musica"]:
        x = leer_mp3(RAIZ / sec["archivo"])
        a = int(sec["desde_pista"] * SR)
        n = int((sec["fin"] - sec["ini"]) * SR)
        seg = x[a: a + n].copy()
        if len(seg) < n:
            seg = np.concatenate([seg, np.zeros((n - len(seg), 2), np.float32)])
        # nivel: LUFS de la pista a -14 - debajo_db (MUSICA_EXTRA_DB la baja mas, 30/09/26)
        g = 10 ** ((-14 - sec["debajo_db"] - getattr(S, "MUSICA_EXTRA_DB", 0) - lufs_de(x[a: a + min(len(x) - a, 30 * SR)])) / 20)
        seg *= g
        # automatizacion de volumen dentro de la seccion
        env = np.ones(n, np.float32)
        for b in sec.get("bajar", []):
            i0 = int((b["ini"] - sec["ini"]) * SR); i1 = int((b["fin"] - sec["ini"]) * SR)
            env[max(i0, 0):max(i1, 0)] = 10 ** (-b["db"] / 20)
        k = int(0.25 * SR)
        c = np.concatenate([[0.0], np.cumsum(np.pad(env, (k // 2, k - k // 2), mode="edge"), dtype=np.float64)])
        env = ((c[k:] - c[:-k]) / k)[:n].astype(np.float32)
        fi = int(sec.get("fade_in", 0.02) * SR); fo = int(sec.get("fade_out", 0.03) * SR)
        env[:fi] *= np.linspace(0, 1, fi); env[n - fo:] *= np.linspace(1, 0, fo)
        seg *= env[:, None]
        i = int(sec["ini"] * SR)
        mus[i: i + n] += seg[: len(mus) - i]
        if stems is not None:
            stems.setdefault("musica", []).append((sec["ini"], seg.copy(), sec["archivo"]))
    if getattr(S, "MUSICA_EQ_MEDIOS_DB", 0):
        mus = eq_medios(mus, S.MUSICA_EQ_MEDIOS_DB)
    if getattr(S, "MUSICA_DUCKING_DB", 0):
        mus *= ducking(voz, len(mus), S.MUSICA_DUCKING_DB)[:, None]
    try:
        import soundfile as _sf
        _sf.write(TMP / "musica_bus.wav", mus[: int(total * SR)], SR)   # para medir la musica contra la voz
    except Exception:
        pass
    out += mus
    for s in mapa["efectos"]:
        if s["archivo"] == "tic":
            x = tic()
        else:
            x = leer_mp3(RAIZ / "audio_lib" / "sfx" / f"{s['archivo']}.mp3")
        if "recorte" in s:
            x = x[int(s["recorte"][0] * SR): int(s["recorte"][1] * SR)]
        pk = np.abs(x).max() + 1e-9
        x = x / pk * 10 ** (s.get("pico_db", -12) / 20)
        if s.get("fade_out"):
            fo = int(s["fade_out"] * SR); fo = min(fo, len(x)); x[-fo:] *= np.linspace(1, 0, fo)[:, None]
        i = int((s["t"] - s.get("adelanto", 0.0)) * SR)
        if i < 0: x = x[-i:]; i = 0
        m = min(len(x), len(out) - i)
        out[i: i + m] += x[:m]
        if stems is not None:
            stems.setdefault("efectos", []).append((i / SR, x[:m].copy(), s["archivo"]))
    return out[: int(total * SR)]


def ducking(voz, n, db, ataque=0.02, suelta=0.38):
    """Ganancia de la musica: baja `db` mientras el habla, con ataque rapido y suelta lenta (como un compresor con la
    voz de guia). Numeros del prompt de Kaisar (investigacion 29/09/26)."""
    m = voz.mean(1) if voz.ndim > 1 else voz
    h = SR // 100; k = len(m) // h
    e = 20 * np.log10(np.sqrt((m[: k * h].reshape(k, h) ** 2).mean(1)) + 1e-9)
    habla = e > (np.median(e[e > e.max() - 30]) - 15 if k else -40)
    obj = np.where(habla, 10 ** (-db / 20), 1.0)
    g = np.ones(k); a_ = math.exp(-0.01 / ataque); r_ = math.exp(-0.01 / suelta)
    for i in range(1, k):
        c = a_ if obj[i] < g[i - 1] else r_
        g[i] = c * g[i - 1] + (1 - c) * obj[i]
    g = np.repeat(g, h)
    return np.concatenate([g, np.full(max(0, n - len(g)), g[-1] if len(g) else 1.0)])[:n].astype(np.float32)


def eq_medios(x, db, f=2500):
    """Recorte de medios en la musica (donde esta la voz)."""
    import soundfile as sf
    a_, b_ = TMP / "mus_eq_in.wav", TMP / "mus_eq_out.wav"
    sf.write(a_, x, SR)
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(a_), "-af", f"equalizer=f={f}:t=q:w=1.2:g={db}", str(b_)])
    y, _ = sf.read(b_, dtype="float32")
    return y[: len(x)]


SIN_MUSICA_DEBAJO = set()   # bloques cuyo final cae donde no suena musica (lo completa preparar())


def cola_y_pausa(pz_bloque, bloque, e, sig_ini):
    """30/09/26. La ultima pieza del bloque sigue hasta que termina de verdad la cola de la palabra (antes quedaba
    cortada en el `fin` del bloque: "venden" se oia "ven") y, si la frase cierra una idea, deja aire despues:
    PAUSA_FIN_FRASE tras . ? ! y PAUSA_FIN_COMA tras , ; : (sin pisar la palabra siguiente del crudo)."""
    a, b = pz_bloque[-1]
    raw = ENERGIA_CRUDA
    k = int(b * 100); tope = k + 12; minimo = raw[k] if k < len(raw) else -99   # hasta 120 ms: mas es respiracion
    # la cola sigue mientras la energia BAJA; se frena en el primer valle o si vuelve a subir (otra toma que arranca:
    # en el 06, "campañas" terminaba en 26,20 y en 26,26 arrancaba la toma repetida "e implementar")
    while k < min(len(raw) - 1, tope) and raw[k] > S.UMBRAL_DB:
        minimo = min(minimo, raw[k])
        if raw[k + 1] > minimo + 6:
            break
        k += 1
    cola = k / 100 + 0.02
    texto = bloque["texto"]
    fin = texto.rstrip()[-1:] if texto.strip() else ""
    extra = getattr(S, "PAUSA_FIN_FRASE", 0) if fin in ".?!" else getattr(S, "PAUSA_FIN_COMA", 0) if fin in ",;:" else 0
    # criterio por lugar (30/09/26, medido contra 38 reels de Heras: ~7 pausas de 200-350 ms y ~3 de 350-600 ms por
    # minuto de habla): en el hook sin musica no se agrega aire (sin musica, la pausa es un hueco); la pausa larga va
    # solo antes de los remates que elige el spec
    if bloque["id"] in getattr(S, "PAUSA_ANTES_DEL_REMATE", []):
        extra = getattr(S, "PAUSA_REMATE", 0.40)
    if bloque["id"] in getattr(S, "SIN_PAUSA", []) or bloque["id"] in SIN_MUSICA_DEBAJO:
        extra = 0   # 30/09/26: sin musica debajo la pausa deja todo mudo ("10 negocios... [hueco]"); esto va ultimo
    j = k
    while j < min(len(raw) - 1, k + int(extra * 100)) and raw[j] <= S.UMBRAL_DB:
        j += 1                                   # silencio real del crudo, sin llegar a la palabra siguiente
    if j < len(raw) and raw[j] > S.UMBRAL_DB:
        j -= 3                                   # corto 30 ms antes de lo que vuelve a sonar
    nuevo = max(b, cola if extra == 0 else max(min(cola, k / 100 + 0.02), j / 100))
    # nunca pasar el arranque de lo que viene despues en el crudo (primer silencio y despues vuelve a sonar)
    q = int(b * 100)
    while q < min(len(raw) - 1, int(b * 100) + 30) and raw[q] > S.UMBRAL_DB:
        q += 1
    r = q
    while r < min(len(raw) - 1, q + 60) and raw[r] <= S.UMBRAL_DB:
        r += 1
    if r < len(raw) and raw[r] > S.UMBRAL_DB:
        nuevo = min(nuevo, r / 100 - 0.03)
    if sig_ini is not None and sig_ini > b:
        nuevo = min(nuevo, sig_ini - 0.02)
    pz_bloque[-1] = [a, max(b, nuevo)]
    return pz_bloque


def parejar_uniones(pz, metas):
    """01/10/26 (UNIONES_PAREJAS = True en el spec). En cada unión entre dos piezas que no son contiguas en el crudo mide
    el silencio REAL a cada lado (energía cruda bajo UMBRAL_DB: cola de la pieza que termina + arranque de la que
    empieza) y lo recorta a un tope según el lugar. Sin esto, el aire de PAUSA_FIN_FRASE se sumaba al silencio que ya
    traía el corte y Groq marca el arranque de la palabra adentro del silencio anterior: en el 07 de Persona quedaron 10
    uniones de 0,34-0,43 s y se sentía "menos fluido" que el 06 aprobado (uniones de ~0,12 s, una sola pausa larga).
      dentro de una frase, o fin de bloque sin . ? !  -> 0,16 s
      fin de bloque que cierra idea (. ? !) con música debajo -> PAUSA_FIN_FRASE + 0,06 (0,30)
      fin de bloque en PAUSA_ANTES_DEL_REMATE -> PAUSA_REMATE (0,40)
    Nunca toca la palabra: deja al menos 80 ms después del último sonido y 50 ms antes del primero."""
    raw = ENERGIA_CRUDA
    voz = lambda t: raw[min(len(raw) - 1, max(0, int(t * 100)))] > S.UMBRAL_DB
    out = [list(x) for x in pz]
    for i in range(len(out) - 1):
        (a0, b0), (a1, b1) = out[i], out[i + 1]
        if abs(a1 - b0) < 0.011:
            continue                                     # contiguas en el crudo: no hay corte
        bl, ultima = metas[i]
        fin = bl["texto"].rstrip()[-1:] if ultima and bl["texto"].strip() else ""
        tope = 0.16
        if ultima and fin in ".?!" and bl["id"] not in SIN_MUSICA_DEBAJO and bl["id"] not in getattr(S, "SIN_PAUSA", []):
            tope = getattr(S, "PAUSA_FIN_FRASE", 0.24) + 0.06
        if ultima and bl["id"] in getattr(S, "PAUSA_ANTES_DEL_REMATE", []) and bl["id"] not in SIN_MUSICA_DEBAJO:
            tope = getattr(S, "PAUSA_REMATE", 0.40)
        t = b0
        while t > a0 + 0.02 and not voz(t - 0.01):       # último sonido de la pieza que termina
            t -= 0.01
        s_fin = b0 - t
        u = a1
        while u < b1 - 0.02 and not voz(u):               # primer sonido de la que empieza
            u += 0.01
        s_ini = u - a1
        if s_fin + s_ini <= tope:
            continue
        ini_nuevo = max(0.05, min(s_ini, tope - 0.08))     # primero se saca el silencio de adelante
        fin_nuevo = max(0.08, tope - ini_nuevo)
        out[i][1] = round(min(b0, t + fin_nuevo), 3)
        out[i + 1][0] = round(max(a1, u - ini_nuevo), 3)
    return out


# ============================================================ principal
FIN_BLOQUE_CRUDO = {}


def preparar(hasta=None, _vuelta=0):
    """Cortes, palabras, plan y modos. Lo usan main() y capas_premiere.py."""
    global FONDO
    SAL.mkdir(exist_ok=True); TMP.mkdir(exist_ok=True)
    FONDO = fondo_puntos()

    crudo = RAIZ / S.CRUDO
    groq = json.load(open(RAIZ / S.PALABRAS))["words"]
    voz_c = leer_audio(crudo, 1)[:, 0]
    e = energia(voz_c)
    global ENERGIA_CRUDA   # sin el ensanche de +-20 ms: la usa comprimir_pausas()
    n = SR // 100; m = len(voz_c) // n
    ENERGIA_CRUDA = 20 * np.log10(np.sqrt((voz_c[: m * n].reshape(m, n) ** 2).mean(1)) + 1e-9)

    # --- cortes
    pz, pal, metas = [], [], []
    for ib, b in enumerate(S.BLOQUES):
        vis, ts = palabras_del_bloque(b["texto"], groq, b["ini"], b["fin"], e)
        p = piezas(e, b["ini"], b["fin"], ts)
        if getattr(S, "COLA_LIBRE", False) and p:
            sig = S.BLOQUES[ib + 1]["ini"] if ib + 1 < len(S.BLOQUES) else None
            p = cola_y_pausa(p, b, e, sig)
        if p:
            FIN_BLOQUE_CRUDO[b["id"]] = p[-1][1]
        # "saltar": [[a, b], ...] tramos del crudo adentro del bloque que se sacan (tropiezos: "es... escribe",
        # "dejame hacerlos, dejame hacerlos"; 29/09/26). Las palabras que caian adentro pasan a donde las repite.
        for a_, b_ in b.get("saltar", []):
            p = [q for x0, x1 in p for q in ([x0, min(x1, a_)], [max(x0, b_), x1]) if q[1] - q[0] >= 0.06]
            ts = [b_ if a_ <= t < b_ else t for t in ts]
        for i in range(1, len(ts)):
            ts[i] = max(ts[i], ts[i - 1] + 0.04)
        pz += p
        metas += [(b, k == len(p) - 1) for k in range(len(p))]
        pal.append((b, vis, ts))
    if getattr(S, "UNIONES_PAREJAS", False):
        pz = parejar_uniones(pz, metas)
    lin = Linea(pz)
    total = lin.dur if hasta is None else min(lin.dur, hasta)
    with open(SAL / "cortes.txt", "w") as f:
        for (a, b), o in zip(pz, lin.o):
            f.write(f"{o:7.2f}  crudo {a:7.2f}-{b:7.2f} ({b - a:4.2f})\n")
        f.write(f"total {lin.dur:.2f}\n")
    # sin redondear, para el control de cortes (cortes.py + kit-cortes, 08/10/26): [inicio en la salida, desde, hasta]
    json.dump([[round(o, 5), round(a, 5), round(b, 5)] for (a, b), o in zip(pz, lin.o)], open(TMP / "piezas.json", "w"))
    print(f"{len(pz)} piezas, {lin.dur:.1f} s", flush=True)

    # --- palabras en tiempo de salida
    W_OUT = []   # (texto, t_salida, bloque_id)
    subs = []
    for b, vis, ts in pal:
        tso = [lin.sal(t) for t in ts]
        fin = lin.sal(b["fin"])
        for v, t in zip(vis, tso):
            W_OUT.append((v, t, b["id"]))
        subs += bloques_sub(vis, tso, fin)
    # palabras en tiempo de salida con el texto corregido de los BLOQUES (las usa edicion-casaubon, 30/09/26)
    json.dump([{"w": v, "t": round(t, 3), "bloque": bid} for v, t, bid in W_OUT],
              open(TMP / "palabras_salida.json", "w"), ensure_ascii=False, indent=0)

    def at(palabra, bloque, n=0):
        """Tiempo de salida de la n-esima aparicion de la palabra en el bloque."""
        c = [t for v, t, bid in W_OUT if norm(v) == norm(palabra) and bid == bloque]
        if len(c) <= n: raise KeyError(f"{palabra} en {bloque}")
        return c[n]

    def fin_bloque(bid):
        b = next(b for b in S.BLOQUES if b["id"] == bid)
        return lin.sal(b["fin"])

    plan = S.plan(at, fin_bloque, lin.dur)
    modos = plan["modos"]; eventos = plan["eventos"]; gigantes = plan["gigantes"]
    ocultar_sub = plan.get("ocultar_sub", [])
    # zoom por pieza en modo cara (alternar para esconder los saltos)
    inicios = [lin.sal(b["ini"]) for b in S.BLOQUES] if getattr(S, "ZOOM_POR_FRASE", False) else None
    for k, o in enumerate(lin.o):
        if any(abs(m["t"] - o) < 0.05 for m in modos):
            continue
        if inicios is not None:
            if not any(abs(o - t) < 0.08 for t in inicios):
                continue   # 30/09/26: el zoom cambia al empezar una frase, no en cada pieza
            k = min(range(len(inicios)), key=lambda i: abs(inicios[i] - o))
        # en que modo esta
        act = sorted((m for m in modos if m["t"] <= o and not m.get("auto")), key=lambda m: m["t"])
        if act and act[-1]["modo"] == "cara" and act[-1].get("fijo") is not True:
            modos.append({"t": o, "modo": "cara", "zoom": S.ZOOM_A if k % 2 == 0 else S.ZOOM_B, "auto": True})
    modos.sort(key=lambda m: m["t"])
    # colapsar modos auto duplicados que se pisan con uno manual posterior dentro de 0.4 s
    limpio = []
    for m in modos:
        if m.get("auto") and any((not x.get("auto")) and abs(x["t"] - m["t"]) < 0.5 for x in modos):
            continue
        limpio.append(m)
    modos = limpio

    with open(SAL / "eventos.txt", "w") as f:
        for m in modos: f.write(f"MODO {m['t']:7.2f} {m['modo']} z={m.get('zoom', 1)}\n")
        for g in gigantes: f.write(f"GIGANTE {g['t_grande']:7.2f} {g['grande']}\n")
        for ev in eventos: f.write(f"{ev['tipo'].upper():10s} {ev['ini']:7.2f}-{ev.get('fin', 0):7.2f}\n")

    # --- ritmo: tramos sin nada nuevo (fuera del subtitulo)
    marcas = sorted({0.0, lin.dur} | {m["t"] for m in modos} | {g["t_grande"] for g in gigantes}
                    | {ev["ini"] for ev in eventos}
                    | {it["t"] for ev in eventos for it in ev.get("items", [])})
    huecos = sorted(((b - a, a) for a, b in zip(marcas, marcas[1:])), reverse=True)[:6]
    with open(SAL / "ritmo.txt", "w") as f:
        f.write("tramos mas largos sin algo nuevo: " + ", ".join(f"{d:.1f}s@{a:.1f}" for d, a in huecos) + "\n")
    print("ritmo:", ", ".join(f"{d:.1f}s@{a:.1f}" for d, a in huecos[:4]), flush=True)

    if getattr(S, "COLA_LIBRE", False) and _vuelta < 2:
        secs = plan["sonido"]["musica"]
        sin = {bid for bid, fc in FIN_BLOQUE_CRUDO.items()
               if not any(m["ini"] <= lin.sal(fc) and lin.sal(fc) + 0.3 <= m["fin"] for m in secs)}
        if not sin <= SIN_MUSICA_DEBAJO:
            SIN_MUSICA_DEBAJO.update(sin)
            print(f"sin musica debajo (sin pausa extra): {sorted(sin)}; rearmo", flush=True)
            return preparar(hasta, _vuelta + 1)
    return dict(crudo=crudo, pz=pz, lin=lin, subs=subs, plan=plan, modos=modos, eventos=eventos,
                gigantes=gigantes, ocultar_sub=ocultar_sub, total=total, at=at, fin_bloque=fin_bloque)


def huella_imagen(ctx, necesarios):
    """Huella de todo lo que decide la IMAGEN (no el audio): cuadros del crudo, piezas, modos, eventos, gigantes,
    subtitulos, SIN_MUSICA_DEBAJO, variables del spec, este script, el spec y los archivos de imagen/video de la
    carpeta. Dos musicas con la misma huella dan el mismo video (10/10/26: Herasmedia A y B, 2078 cuadros iguales
    con framemd5). Si algo no se puede leer igual dos veces (un objeto raro), la huella cambia y se renderiza entero."""
    import hashlib

    def norm(o):
        if isinstance(o, (set, frozenset)):
            return sorted(map(str, o))
        if isinstance(o, Path):
            return str(o)
        if hasattr(o, "tolist"):
            return o.tolist()
        return repr(o)

    simples = (int, float, str, bool, tuple, list, dict, type(None))
    spec = {k: v for k, v in vars(S).items() if k.isupper() and isinstance(v, simples)}
    crudo = Path(ctx["crudo"])
    datos = [necesarios, ctx["pz"], ctx["modos"], ctx["eventos"], ctx["gigantes"], ctx["subs"], ctx["ocultar_sub"],
             ctx["total"], sorted(SIN_MUSICA_DEBAJO), spec, REMOTION, W, H, FPS, GIRO, [SRC_W, SRC_H],
             str(crudo), crudo.stat().st_size, crudo.stat().st_mtime]
    try:
        h = hashlib.sha256(json.dumps(datos, sort_keys=True, default=norm).encode())
    except (TypeError, ValueError):
        return None   # datos que no se pueden comparar: se renderiza entero
    h.update(Path(__file__).read_bytes())
    h.update(Path(S.__file__).read_bytes())
    fuera = {"salida", "tmp", "audio_lib", "premiere", "premiere_editable", "capas", "verif", "comparar", "control",
             "node_modules", "palabras", "palabras_local", "__pycache__", "bundle"}
    sonido = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".huella", ".log"}
    for d, subdirs, archivos in os.walk(RAIZ):
        subdirs[:] = sorted(x for x in subdirs if x not in fuera and not x.startswith("."))
        for a in sorted(archivos):
            p = Path(d) / a
            if p.suffix.lower() not in sonido and not a.startswith("."):
                try:
                    st = p.stat()
                    h.update(f"{p.relative_to(RAIZ)}|{st.st_size}|{st.st_mtime}".encode())
                except OSError:
                    pass
    return h.hexdigest()


def main():
    global FONDO
    ap = argparse.ArgumentParser()
    ap.add_argument("--hasta", type=float, default=None)
    ap.add_argument("--cuadros", type=str, default=None)
    ap.add_argument("--solo-audio", action="store_true")
    args = ap.parse_args()
    if args.hasta is None and args.cuadros is None and not args.solo_audio:
        turno()   # el render entero espera lugar en el turnero (10/10/26)
    ctx = preparar(args.hasta)
    crudo, pz, lin, subs, plan = ctx['crudo'], ctx['pz'], ctx['lin'], ctx['subs'], ctx['plan']
    modos, eventos, gigantes, ocultar_sub, total = (ctx['modos'], ctx['eventos'], ctx['gigantes'],
                                                   ctx['ocultar_sub'], ctx['total'])
    # --- audio
    voz = leer_audio(crudo, 1)
    partes = []
    for a, b in pz:
        s = voz[int(a * SR): int(b * SR), 0].copy()
        f = int(0.006 * SR); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
        partes.append(s)
    v = np.concatenate(partes)
    import soundfile as sf
    sf.write(TMP / "voz_cruda.wav", v, SR)
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(TMP / "voz_cruda.wav"), "-af",
         "highpass=f=80,acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=4,"
         "loudnorm=I=-14:TP=-1.5:LRA=7", "-ar", str(SR), "-ac", "2", str(TMP / "voz.wav")])
    v2, _ = sf.read(TMP / "voz.wav", dtype="float32")
    mapa = plan["sonido"]
    mix = mezclar(v2, lin, mapa, lin.dur)
    mix *= 10 ** ((-14.0 - lufs_de(mix)) / 20)
    sf.write(TMP / "mezcla_pre.wav", mix, SR)
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(TMP / "mezcla_pre.wav"), "-af",
         "alimiter=limit=0.84:attack=3:release=60:level=disabled", "-ar", str(SR), str(TMP / f"mezcla-{os.environ.get('MUSICA', 'A')}.wav")])
    v2 = v2 * 10 ** ((-14.0 - lufs_de(v2)) / 20)
    v2 = np.clip(v2, -0.89, 0.89)
    sf.write(TMP / "solo_voz.wav", np.concatenate([v2, np.zeros((max(0, int(lin.dur * SR) - len(v2)), 2), np.float32)])[: int(lin.dur * SR)], SR)
    if args.solo_audio:
        return

    # --- video
    n_out = int(total * FPS)
    necesarios = [int(round(lin.crudo(i / FPS) * FPS)) for i in range(n_out)]
    nombre = "heras-base" if REMOTION else "heras-prueba"   # REMOTION=1: sin los graficos que hace Remotion
    sal_video = SAL / ((f"{nombre}-{os.environ.get('MUSICA', 'A')}.mp4") if args.hasta is None else f"{nombre}-parcial.mp4")
    cuadros_pedidos = None
    if args.cuadros:
        cuadros_pedidos = {int(float(t) * FPS) for t in args.cuadros.split(",")}
    enc = None
    mezcla_wav = TMP / f"mezcla-{os.environ.get('MUSICA', 'A')}.wav"
    # Otra musica con la MISMA imagen (10/10/26): si ya hay un render entero de otra musica con la misma huella de
    # imagen, no se vuelve a dibujar: se copia ese video (-c:v copy) y se le pone esta mezcla. Si la linea de tiempo
    # cambia (p. ej. SIN_MUSICA_DEBAJO distinto con COLA_LIBRE), la huella no coincide y se renderiza entero.
    # RENDER_TODO=1 lo fuerza siempre.
    huella = huella_imagen(ctx, necesarios) if (args.hasta is None and cuadros_pedidos is None) else None
    marca = sal_video.with_suffix(".huella")
    if huella:
        marca.unlink(missing_ok=True)
        otro = None if os.environ.get("RENDER_TODO") else next(
            (m.with_suffix(".mp4") for m in sorted(SAL.glob(f"{nombre}-*.huella"))
             if m != marca and m.read_text().strip() == huella and m.with_suffix(".mp4").exists()), None)
        if otro:
            print(f"misma imagen que {otro.name}: copio el video y cambio solo el audio (sin volver a dibujar)", flush=True)
            run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(otro), "-i", str(mezcla_wav), "-map", "0:v", "-map", "1:a",
                 "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(sal_video)])
            run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(sal_video), "-i", str(TMP / "solo_voz.wav"),
                 "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                 str(SAL / "heras-prueba-voz.mp4")])
            marca.write_text(huella)
            print("listo", sal_video)
            return
    if cuadros_pedidos is None:
        enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                "-r", str(FPS), "-i", "-", "-i", str(mezcla_wav), "-map", "0:v", "-map", "1:a",
                                *(CHIP_INTERMEDIO if REMOTION else X264_FINAL), "-pix_fmt", "yuv420p",
                                # con el chip, -shortest deja ~0,26 s de audio de mas (el codificador retiene cuadros)
                                *(["-t", f"{n_out / FPS:.6f}"] if REMOTION else []),
                                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(sal_video)],
                               stdin=subprocess.PIPE)
    dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(crudo), "-vf", GIRO,
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    tam = SRC_W * SRC_H * 3
    idx, actual = -1, None
    for i in range(n_out):
        objetivo = necesarios[i]
        while idx < objetivo:
            buf = dec.stdout.read(tam)
            if len(buf) < tam: break
            idx += 1
            if idx == objetivo:
                actual = Image.frombuffer("RGB", (SRC_W, SRC_H), buf, "raw", "RGB", 0, 1)
        if cuadros_pedidos is not None and i not in cuadros_pedidos:
            continue
        ts = i / FPS
        lienzo = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        modo, k = dibujar_hablante(lienzo, actual, ts, modos)
        for ev in eventos:
            if ev["ini"] <= ts < ev.get("fin", 1e9):
                if REMOTION and cubierto(ev):
                    continue   # lo dibuja Remotion (graficos_remotion.py)
                DIBUJAR[ev["tipo"]](lienzo, ev, ts)
        g_act = [g for g in gigantes if g["ini"] <= ts < g["fin"]]
        for g in g_act:
            if not (REMOTION and gigante_cubierto(g)):
                dibujar_gigante(lienzo, g, ts, modo)
        tapa = any((modo != "cara") or ts >= g["t_grande"] for g in g_act) or any(a <= ts < b for a, b in ocultar_sub)
        if not tapa:
            for s in subs:
                if s["ini"] <= ts < s["fin"]:
                    dibujar_sub(lienzo, s["txt"], modo, k); break
        rgb = lienzo.convert("RGB")
        if cuadros_pedidos is not None:
            rgb.save(SAL / f"cuadro_{ts:06.2f}.jpg", quality=88)
        else:
            enc.stdin.write(rgb.tobytes())
        if i % 150 == 0:
            print(f"  {ts:5.1f}/{total:.1f}s", flush=True)
    dec.kill()
    if enc:
        enc.stdin.close(); enc.wait()
        if enc.returncode != 0:
            sys.exit(f"ffmpeg fallo ({enc.returncode}) al codificar {sal_video}")
        if huella:
            marca.write_text(huella)
        if args.hasta is None:
            run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(sal_video), "-i", str(TMP / "solo_voz.wav"),
                 "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                 str(SAL / "heras-prueba-voz.mp4")])
        print("listo", sal_video)


if __name__ == "__main__":
    main()
