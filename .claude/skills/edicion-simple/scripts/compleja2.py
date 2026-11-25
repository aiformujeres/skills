#!/usr/bin/env python3
"""Nivel COMPLEJA v2 de Tengo un Plan, "cine" (19/10/26). La v1 (compleja.py) sacó 1 de 10 de Leandro ("es un asco"):
cuarto blanco plano, stock ajeno, trazo rojo y cursiva que no son del creador. Esta versión copia lo que hace
reconocible a Tengo un Plan, cuadro a cuadro contra DenwXVMNM4C, DehhpEAgrh0 y DeZpFwXRryH:
  - color de cine low-key en todo (cine.py): fondo al 10-20 %, la cara iluminada, cálido, viñeta y grano
  - podcast con planos medio, cerrado y primerísimo (hasta 2,2x) que cambian al arrancar cada frase, empuje lento y
    cámara en mano
  - b-roll REAL de la persona (carpeta de b-roll del cliente), con el mismo color, empuje 100 a 112 %
  - persona recortada (Vision, local) sobre un fondo del tema dibujado: calendario, años, pared de reels; luz de borde
  - palabra clave derecha y blanca sobre el cuarto desenfocado, entra de costado enfocándose, subrayado amarillo;
    variante pixelada
  - marco de Super 8 real (PNG del KINGSTON) con b-roll adentro y cartel amarillo con el nombre
  - tarjeta de dato que cuenta (p. ej. "200 visitas") inclinada en 3D
  - duotono naranja en una frase fuerte, b-roll en blanco y negro en una frase negativa
  - quemados de película reales (FILM BURNS) en modo pantalla entre b-rolls
  - plano de los oyentes cuando habla de "ustedes"
  - final: funde 0,3 s a la marca sobre el último plano (no negro)
Reusa de compleja.py y simple.py el corte, la cámara, el subtítulo, la música, la mezcla y el control.

uso:
  PY=~/.local/share/demucs-venv/bin/python; S=~/.claude/skills/edicion-simple/scripts
  $PY $S/compleja2.py --spec <spec.json> --clip N --plan eventos.json --broll "<carpeta b-roll del cliente>" \
      --musica <tema|auto> [--mood confiado] [--marca "Nombre|Podcast"] --salida <carpeta> [--prueba 13.5:17.5]
  --prueba a:b renderiza solo ese tramo, sin audio ni control, a <salida>/_trabajo/NN/prueba.mp4 (para mirar rápido)

eventos.json (s del clip cortado, sobre subtitulos.txt; "archivo" relativo a --broll o absoluto):
  {"eventos": [
    {"tipo": "broll",   "t0": 1.2, "t1": 2.5, "archivo": "4 Podcasts/x.MOV", "desde": 3.0, "cx": 0.5, "bn": false,
                        "texto": "200 VISITAS"},                     # palabra clave mediana encima (opcional)
    {"tipo": "tv",      "t0": 7.8, "t1": 9.6, "archivo": "...", "desde": 5, "rotulo": "2022 · 2023"},  # recuadro de archivo
    {"tipo": "fondo",   "t0": 23.9, "t1": 25.8, "tema": "color", "color": [178, 22, 12], "texto": "VENTAJA\nINJUSTA"},
    {"tipo": "super8",  "t0": 13.6, "t1": 15.9, "archivo": "...", "desde": 8, "marco": "2 (9).png", "rotulo": "MANU CASAUBON"},
    {"tipo": "fondo",   "t0": 2.6, "t1": 4.4, "tema": "calendario", "mes": "NOVIEMBRE", "dia": 7},
    {"tipo": "fondo",   "t0": 19.3, "t1": 21.3, "tema": "anios", "anios": ["2022", "2023"]},
    {"tipo": "fondo",   "t0": 31.4, "t1": 33.8, "tema": "reels", "reels": [["archivo", 2.0], ...]},
    {"tipo": "palabra", "t0": 5.7, "t1": 6.6, "texto": "NO", "estilo": "subrayado|pixel", "alinear": "centro|izq"},
    {"tipo": "dato",    "t0": 39.0, "t1": 40.6, "numero": 200, "etiqueta": "visitas"},
    {"tipo": "duotono", "t0": 44.3, "t1": 45.3},
    {"tipo": "reaccion","t0": 40.6, "t1": 41.5, "desde": 1989.0, "cx": 0.675},     # otro ángulo de la misma fuente
    {"tipo": "quemado", "t0": 13.4, "archivo": "film burns(14).mp4", "dur": 0.35, "lado": "izq"}  # encima, un costado
  ]}
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cine  # noqa: E402
import compleja as C  # noqa: E402
import simple as S  # noqa: E402
from simple import B, CAM, EST, FR, H, MA, MU, SB, SK, W, arg, capa_marca, capa_sub, letra, pegar  # noqa: E402

CO = EST["compleja"]
KG = Path("/Volumes/KINGSTON/Recursos edicion")
SUPER8 = KG / "RECTÁNGULOS SUPER 8MM"
BURNS = KG / "FILM BURNS"
AMARILLO = (245, 184, 0)
# v5 (20/10/26, "se acerca demasiado a la cara, no está bien centrado"): el encuadre sale de la cara, no del plano de
# simple con zoom encima. En las referencias manda el plano medio (cabeza entera con aire, pecho y manos); el cerrado
# va de vez en cuando y el primerísimo casi nunca.
Q_MEDIO = 0.185                            # alto de la cara (Vision) / alto del cuadro en el plano medio
NIVELES = [1.0, 1.45, 1.8]                 # medio, cerrado (cara 27 %), primerísimo (cara 33 %)
ORDEN = [0, 1, 0, 0, 1, 0, 2, 0, 1, 0, 0, 1]
TOPE_CARA = 0.26                           # arriba de la cara va al 26 % del alto: entra el pelo con aire
ZOOM_MIN_S = 1.2
EMPUJE_POD = 0.12                          # 100 -> 112 % dentro de cada plano (v4: el juez lo vio quieto otra vez)
EMPUJE_BROLL = 0.16
# v5: medido con el kit, la música iba 2,5-3,5 LU más fuerte que en las referencias (bajo la voz 7,6-9,0 contra 11,1)
# y más brillante (platillos y clicks: agudos 0,42-0,48 del stem de batería contra 0,03-0,20)
Z_FONDO = 1.3                              # v5: la persona sobre color un poco más cerca: la mesa queda fuera de cuadro
MUSICA_LU = 14.5                           # objetivo de MU.medir. Con 17 el kit dio 15-17 LU y 23-26 dB hablando
                                           # (referencias 11,1 y 21,1): con música oscura y con pulso, 14,5 queda cerca
CLICKS_MAX = 170                           # golpes agudos por minuto del tema, antes de oscurecer (infected-vibes 132)
PULSO_MIN = 0.4                            # autocorrelación del ataque: con menos, el tema no tiene batería que se note
BPM = (115, 150)
SONIDOS = [(Path.home() / ".claude/skills/edicion-tiago/remotion/public/sfx/clic_burbuja.mp3", 0.12),   # click 4,9 kHz
           (Path.home() / ".claude/skills/edicion-tiago/remotion/public/sfx/pop_duro.mp3", 0.12)]       # pop corto
GRANO = 0.02


def ease(u):
    return 1 - (1 - min(max(u, 0.0), 1.0)) ** 3


def back(u, s=1.6):
    u = min(max(u, 0.0), 1.0) - 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


# ---------------------------------------------------------------- lectores
class Lector:
    """Un video leído en orden, cubriendo w x h (recorte en cx, cy), con el color de cine si lut."""

    def __init__(self, archivo, desde, n, w, h, fps_s, cx=0.5, cy=0.5, bn=False, lut=True, loop=True):
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-ow)*{cx}:(ih-oh)*{cy},"
              f"fps={fps_s}")
        if lut:
            vf += "," + cine.vf(neutro=False)     # el balance a neutro es para la pared amarilla del podcast
        if bn:
            vf += ",hue=s=0,eq=contrast=1.15"
        self.w, self.h = w, h
        self.p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", *(["-stream_loop", "-1"] if loop else []),
                                   "-ss", f"{desde:.3f}", "-i", str(archivo), "-frames:v", str(n + 2), "-vf", vf,
                                   "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
        self.ult = np.zeros((h, w, 3), np.uint8)

    def cuadro(self):
        buf = self.p.stdout.read(self.w * self.h * 3)
        if len(buf) == self.w * self.h * 3:
            self.ult = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
        return self.ult

    def cerrar(self):
        self.p.stdout.close(); self.p.kill()


def empujar(img, u, e):
    """Recorte que se achica de todo el cuadro a 1/(1+e) (empuje hacia adentro), a W x H."""
    h, w = img.shape[:2]
    k = 1 / (1 + e * u)
    cw, ch = w * k, h * k
    x0, y0 = (w - cw) / 2, (h - ch) / 2
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def clicks_min(archivo, desde, dur):
    """Golpes agudos (> 2,5 kHz) por minuto del tramo del tema que se va a usar."""
    from scipy.signal import butter, sosfilt
    x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{desde:.2f}", "-t", f"{dur:.2f}",
                                      "-i", str(archivo), "-ac", "1", "-ar", "22050", "-f", "f32le", "-"],
                                     capture_output=True).stdout, np.float32)
    if len(x) < 22050:
        return 999.0
    e = np.sqrt(np.convolve(sosfilt(butter(4, 2500, "hp", fs=22050, output="sos"), x) ** 2,
                            np.ones(220) / 220, "same"))[::220]
    base = np.convolve(e, np.ones(50) / 50, "same") + 1e-6
    pk = (e > 2.5 * base) & (e > np.r_[0, e[:-1]]) & (e >= np.r_[e[1:], 0])
    return float(pk.sum() / (len(x) / 22050) * 60)


def pulso(archivo, desde, dur):
    """(bpm, fuerza 0..1) del tramo: autocorrelación de los ataques entre 80 y 170 BPM."""
    sr, h = 11025, 256
    x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{desde:.2f}", "-t", f"{dur:.2f}",
                                      "-i", str(archivo), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                                     capture_output=True).stdout, np.float32)
    if len(x) < sr:
        return 0.0, 0.0
    e = np.sqrt(np.convolve(x ** 2, np.ones(512) / 512, "same")[::h]); o = np.maximum(np.diff(e), 0); o = o - o.mean()
    ac = np.correlate(o, o, "full")[len(o) - 1:]; lags = np.arange(len(ac)) * h / sr
    m = (lags > 60 / 170) & (lags < 60 / 80); i = int(np.argmax(ac[m]))
    return float(60 / lags[m][i]), float(ac[m][i] / (ac[0] + 1e-9))


def oscurecer(trabajo):
    """Música más oscura, como la del canal: agudos -6 dB desde 3,5 kHz (en la pista y en la cola)."""
    for nombre in ("musica.wav", "musica_eq.wav"):
        p = trabajo / nombre
        if p.exists():
            tmp = p.with_name("_osc_" + nombre)
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(p), "-af", "treble=g=-6:f=3500",
                            "-c:a", "pcm_f32le", str(tmp)], check=True)
            tmp.replace(p)


# ---------------------------------------------------------------- cámara
def camara(lineas, nvoz, fps, eventos):
    """Por cuadro: acercamiento (nivel x empuje) y corrimiento de cámara en mano (px). El nivel cambia al arrancar una
    frase (mínimo ZOOM_MIN_S), sin repetir; los duotonos fuerzan el primerísimo."""
    nivel = np.full(nvoz, NIVELES[0], np.float32); u = np.zeros(nvoz, np.float32)
    marcas, ult, k = [0], 0.0, 0
    for a, _, _ in lineas:
        if a - ult >= ZOOM_MIN_S:
            marcas.append(int(round(a * fps))); ult = a
    marcas = sorted(set(m for m in marcas if m < nvoz)) + [nvoz]
    golpes = []
    for i in range(len(marcas) - 1):
        a, b = marcas[i], marcas[i + 1]
        lv = NIVELES[ORDEN[k % len(ORDEN)]]; k += 1
        nivel[a:b] = lv
        u[a:b] = np.linspace(0, 1, b - a)
        if lv >= NIVELES[-1] and i:
            golpes.append(a / fps)
    for ev in eventos:
        if ev["tipo"] == "duotono":
            a, b = round(ev["t0"] * fps), min(round(ev["t1"] * fps), nvoz)
            nivel[a:b] = ev.get("z", NIVELES[-1]); u[a:b] = np.linspace(0, 1, b - a)
            golpes.append(ev["t0"])
    t = np.arange(nvoz) / fps
    dx = 3.0 * np.sin(2 * np.pi * t / 2.3) + 1.5 * np.sin(2 * np.pi * t / 0.9 + 1)
    dy = 2.0 * np.sin(2 * np.pi * t / 3.1 + 0.5) + 1.0 * np.sin(2 * np.pi * t / 1.3)
    return nivel * (1 + EMPUJE_POD * u), nivel, dx, dy, golpes


CARA = {}                                  # cuadro -> (cx, cy, alto) de la cara que sigue la cámara, px de la fuente


def seguir_cara(cam, det, nvoz, fps, SW, SH):
    """Por cuadro, la cara que mira la cámara de simple (la más cercana al centro de su recorte), casi quieta dentro
    de cada plano (suavizada 1,2 s), como una cámara en trípode."""
    from scipy.ndimage import gaussian_filter1d, median_filter
    ts = np.array([e["t"] for e in det]) if det else np.array([])
    segs, a = [], 0
    for f in range(1, nvoz + 1):
        if f == nvoz or f not in cam or a not in cam or round(cam[f][4]) != round(cam[a][4]) \
                or abs(cam[f][0] - cam[f - 1][0]) > 0.5:
            segs.append((a, f)); a = f
    for a, b in segs:
        fs = [f for f in range(a, b) if f in cam]
        val = np.full((len(fs), 3), np.nan)
        for k, f in enumerate(fs):
            t, x0, y0, cw, ch, _ = cam[f]
            if not len(ts):
                break
            i = int(np.argmin(np.abs(ts - t)))
            if abs(ts[i] - t) > 0.3 or not det[i]["caras"]:
                continue
            c = min(det[i]["caras"], key=lambda c: abs((c["b"][0] + c["b"][2] / 2) * SW - (x0 + cw / 2)) +
                    abs((c["b"][1] + c["b"][3] / 2) * SH - (y0 + CAM["cara_y"] * ch)))
            x, y, w, h = c["b"]
            if abs((x + w / 2) * SW - (x0 + cw / 2)) > cw / 2:
                continue                      # la cara más cercana está fuera del plano: no es la que mira
            val[k] = ((x + w / 2) * SW, (y + h / 2) * SH, h * SH)
        ok = ~np.isnan(val[:, 0])
        if ok.sum() < 2:
            continue
        idx = np.arange(len(fs))
        for j in range(3):
            v = np.interp(idx, idx[ok], val[ok, j])
            v = gaussian_filter1d(median_filter(v, 9, mode="nearest"), 1.2 * fps, mode="nearest")
            val[:, j] = v
        val[:, 2] = np.median(val[:, 2])      # el tamaño no respira: el empuje lo da camara()
        for k, f in enumerate(fs):
            CARA[f] = tuple(float(x) for x in val[k])


def encuadre(cam, f, z, SW, SH):
    """Recorte 9:16 (x0, y0, ancho, alto) en px de la fuente para el nivel z: la cara a Q_MEDIO * z del alto,
    centrada de costado y con el arriba de la cara en TOPE_CARA. Sin cara, el plano de simple con zoom."""
    if f not in CARA:
        _, x0, y0, aw, ah, _ = cam[f]
        return C.recorte_zoom(x0, y0, aw, ah, z)
    cx, cy, h = CARA[f]
    ah = min(h / (Q_MEDIO * z), SH, SW * 16 / 9); aw = ah * 9 / 16
    q = h / ah
    return cx - aw / 2, cy - (TOPE_CARA + q / 2) * ah, aw, ah


def sub_y(cam, f, z, SW, SH):
    """Subtítulo en y 960 (sobre el pecho); si el mentón baja de ahí, debajo del mentón (como simple)."""
    if f not in CARA:
        return cam[f][5]
    cx, cy, h = CARA[f]
    _, y0, _, ah = encuadre(cam, f, z, SW, SH)
    y0 = float(np.clip(y0, 0, SH - ah))
    menton = (cy + CAM["menton"] * h - y0) / ah * H
    return int(min(SB["y_max"], max(SB["y"], menton + SB["bajo_menton"])))


def plano(src, cam, f, z, dx=0.0, dy=0.0):
    """El plano de la persona al nivel z (1 = medio), desde la cara (ver encuadre)."""
    x0, y0, aw, ah = encuadre(cam, f, z, src.shape[1], src.shape[0])
    x0 = float(np.clip(x0 + dx * aw / W, 0, src.shape[1] - aw)); y0 = float(np.clip(y0 + dy * ah / H, 0, src.shape[0] - ah))
    M = np.float32([[W / aw, 0, -x0 * W / aw], [0, H / ah, -y0 * H / ah]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA if ah > H else cv2.INTER_LANCZOS4,
                          borderMode=cv2.BORDER_REPLICATE)


# ---------------------------------------------------------------- capas
def capa_palabra(texto, maxw):
    """Palabra clave derecha (Montserrat Black), blanca, una o más líneas; RGBA recortada y dónde va el subrayado."""
    lineas = texto.split("\n")
    px = 200                                 # v3: mediana (la gigante no es del canal)
    while px > 80 and max(letra("Montserrat-VF.ttf", px, 900).getlength(l) for l in lineas) > maxw:
        px -= 6
    f = letra("Montserrat-VF.ttf", px, 900)
    asc = -f.getbbox("H", anchor="ls")[1]
    paso = int(asc * 1.22); ancho = int(max(f.getlength(l) for l in lineas)) + 40
    alto = paso * (len(lineas) - 1) + asc + 70
    im = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lineas):
        d.text((20, 20 + asc + i * paso), l, font=f, fill=(255, 255, 255, 255), anchor="ls")
    ult = lineas[-1]
    sub = (20, 20 + asc + (len(lineas) - 1) * paso + max(14, px // 9), f.getlength(ult), max(8, px // 26))
    return S._sombra(im, 16, 0.75, dy=4), sub


def capa_dato(numero, etiqueta, u):
    """Tarjeta oscura con ojo amarillo, la etiqueta y el número que cuenta (u 0..1)."""
    w, h = 720, 430
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=44, fill=(20, 18, 16, 238), outline=(255, 255, 255, 46), width=3)
    ox, oy = 62, 78
    d.ellipse([ox, oy - 26, ox + 78, oy + 26], outline=AMARILLO + (255,), width=7)
    d.ellipse([ox + 25, oy - 14, ox + 53, oy + 14], fill=AMARILLO + (255,))
    d.text((ox + 104, oy), etiqueta.capitalize(), font=letra("Montserrat-VF.ttf", 48, 600), fill=(205, 200, 192, 255),
           anchor="lm")
    n = int(round(numero * ease(u)))
    d.text((56, 350), f"{n:,}".replace(",", "."), font=letra("Montserrat-VF.ttf", 230, 900), fill=(255, 255, 255, 255),
           anchor="ls")
    d.text((w - 60, 350), etiqueta, font=letra("Montserrat-VF.ttf", 54, 500), fill=(160, 156, 150, 255), anchor="rs")
    return np.array(im)


def inclinar(rgba, s, escala):
    """Perspectiva de tarjeta girada (lado derecho más chico por s) y escala; devuelve RGBA en lienzo W x H centrado."""
    h, w = rgba.shape[:2]
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    cx, cy = W / 2, 860
    ww, hh = w * escala, h * escala
    x0, y0 = cx - ww / 2, cy - hh / 2
    dst = np.float32([[x0, y0], [x0 + ww, y0 + hh * s / 2], [x0 + ww, y0 + hh * (1 - s / 2)], [x0, y0 + hh]])
    M = cv2.getPerspectiveTransform(src, dst)
    return cv2.warpPerspective(rgba, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))


def rotulo(texto):
    f = letra("Montserrat-VF.ttf", 46, 800)
    w = int(f.getlength(texto)) + 56
    im = Image.new("RGBA", (w, 80), AMARILLO + (255,))
    ImageDraw.Draw(im).text((28, 40), texto, font=f, fill=(12, 10, 8, 255), anchor="lm")
    return np.array(im)


_HAAR = [cv2.CascadeClassifier(cv2.data.haarcascades + f) for f in
         ("haarcascade_frontalface_default.xml", "haarcascade_profileface.xml")]


def caras_haar(img):
    """Caras (x, y, w, h) en un cuadro RGB del lienzo, con los clasificadores de OpenCV (locales, rápidos)."""
    g = cv2.equalizeHist(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY))
    out = []
    for cl in _HAAR:
        for g2, espejo in ((g, False), (g[:, ::-1], True)):
            for (x, y, w, h) in cl.detectMultiScale(g2, 1.1, 6, minSize=(90, 90)):
                out.append((g.shape[1] - x - w if espejo else x, y, w, h))
    return out


def poner_rgba(lien, rgba, x, y, alfa=1.0):
    h, w = rgba.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    r = rgba[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    a = r[:, :, 3:4] / 255 * alfa
    z = lien[y0:y1, x0:x1].astype(np.float32)
    lien[y0:y1, x0:x1] = (z * (1 - a) + r[:, :, :3] * a).astype(np.uint8)


def capa_clave(texto):
    """Palabra clave en negrita mediana (Montserrat 800, 120 px) para ir sobre el b-roll, como el canal."""
    lineas = texto.split("\n")
    px = 104                                       # v4: minúscula mediana ("los mercados", "por extraer")
    while px > 60 and max(letra("Montserrat-VF.ttf", px, 800).getlength(l) for l in lineas) > W * 0.82:
        px -= 4
    f = letra("Montserrat-VF.ttf", px, 800)
    asc = -f.getbbox("H", anchor="ls")[1]; paso = int(asc * 1.25)
    ancho = int(max(f.getlength(l) for l in lineas)) + 60; alto = paso * (len(lineas) - 1) + asc + 60
    im = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lineas):
        d.text((ancho / 2, 30 + asc + i * paso), l, font=f, fill=(255, 255, 255, 255), anchor="ms")
    return S._sombra(S._sombra(im, 14, 0.85, dy=4), 3, 0.6, dy=1)


_TV = {}


def tv(img, rng, fuerza=1.0):
    """Aire de archivo o TV vieja: líneas de barrido, viñeta, corrimiento de color, grano grueso y parpadeo."""
    h, w = img.shape[:2]
    if (w, h) not in _TV:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
        vig = 1 - 0.55 * np.clip((r - 0.3) / 0.7, 0, 1) ** 1.3
        lin = 1 - 0.16 * (np.arange(h) % 4 < 2).astype(np.float32)
        _TV[(w, h)] = (vig * lin[:, None])[:, :, None].astype(np.float32)
    x = img.astype(np.float32)
    x[:, :, 0] = np.roll(x[:, :, 0], 3, axis=1); x[:, :, 2] = np.roll(x[:, :, 2], -3, axis=1)
    lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    x = lum[:, :, None] + (x - lum[:, :, None]) * 0.75                        # algo lavado
    x = x * (1 + (_TV[(w, h)] - 1) * fuerza) * (0.95 + 0.08 * rng.random())
    g = cv2.resize(rng.standard_normal((h // 2, w // 2)).astype(np.float32), (w, h))[:, :, None] * 9 * fuerza
    return np.clip(x * np.array([1.04, 1.0, 0.9], np.float32) + g, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- fondos del tema
def fondo_tema(ev, dir_b, trabajo):
    """Fondo dibujado (1.1 W x 1.1 H) para la persona recortada; ya con el color oscuro y cálido."""
    FW, FH = int(W * 1.1), int(H * 1.1)
    tema = ev["tema"]
    if tema == "calendario":
        im = Image.new("RGB", (FW, FH), (214, 200, 174)); d = ImageDraw.Draw(im)
        d.text((FW / 2, 250), ev.get("mes", "NOVIEMBRE"), font=letra("Poppins-Black.ttf", 170), fill=(46, 34, 26),
               anchor="mm")
        cw, ch, x0, y0 = (FW - 80) / 7, 230, 40, 420
        fd = letra("Poppins-Bold.ttf", 46)
        for i, l in enumerate("LMMJVSD"):
            d.text((x0 + cw * i + cw / 2, y0 - 40), l, font=fd, fill=(90, 70, 56), anchor="mm")
        fn = letra("Poppins-Bold.ttf", 70)
        for k in range(35):
            cx_, cy_ = x0 + cw * (k % 7), y0 + ch * (k // 7)
            d.rectangle([cx_, cy_, cx_ + cw, cy_ + ch], outline=(150, 130, 110), width=3)
            if k < 30:
                d.text((cx_ + 20, cy_ + 16), str(k + 1), font=fn, fill=(56, 44, 36), anchor="la")
        im = im.filter(ImageFilter.GaussianBlur(1.5))
        luz = 0.62
    elif tema == "anios":
        im = Image.new("RGB", (FW, FH), (22, 15, 11)); d = ImageDraw.Draw(im)
        a1, a2 = ev.get("anios", ["2022", "2023"])
        d.text((FW / 2, 210), a1, font=letra("Poppins-Black.ttf", 230), fill=(238, 222, 196), anchor="mm")
        d.text((FW / 2, 430), a2, font=letra("Poppins-Black.ttf", 230), fill=(0, 0, 0), anchor="mm",
               stroke_width=6, stroke_fill=(238, 200, 150))
        luz = 0.95
    elif tema == "color":                                    # v3: recorte sobre color plano (rojo del canal)
        c = tuple(ev.get("color", [178, 22, 12]))
        im = Image.new("RGB", (FW, FH), c)
        if ev.get("texto"):
            cap = capa_clave(ev["texto"])
            im.paste(cap, (int((FW - cap.width) / 2), int(ev.get("texto_y", 250) - cap.height / 2)), cap)   # v5: arriba del pelo
        luz = 1.0
    elif tema == "reels":
        im = Image.new("RGB", (FW, FH), (12, 10, 9)); d = ImageDraw.Draw(im)
        tw, th, gap = 262, 466, 16
        fuentes = ev["reels"]
        k = 0
        cols = int(FW // (tw + gap)) + 1
        x_ini = (FW - cols * (tw + gap) + gap) // 2
        fi = letra("Montserrat-VF.ttf", 30, 700)
        for fila in range(-1, int(FH // (th + gap)) + 3):
            for c in range(cols):
                a, t = fuentes[k % len(fuentes)]; k += 1
                p = trabajo / "reels" / f"{k:03d}.jpg"
                p.parent.mkdir(exist_ok=True)
                if not p.exists():
                    arch = Path(a) if Path(a).is_absolute() else dir_b / a
                    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(t), "-i", str(arch), "-frames:v", "1",
                                    "-vf", f"scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th}",
                                    "-y", str(p)])
                if not p.exists():
                    continue
                x, y = x_ini + c * (tw + gap), fila * (th + gap) + (c % 2) * th // 2
                tile = Image.open(p).convert("RGB")
                m = Image.new("L", (tw, th), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, tw, th], 22, fill=255)
                im.paste(tile, (x, y), m)
                d.text((x + 18, y + th - 30), f"♥ {(k * 37) % 900 + 12}", font=fi, fill=(255, 255, 255), anchor="lm")
        luz = 0.8
    else:
        raise SystemExit(f"tema de fondo desconocido: {tema}")
    a = np.array(im).astype(np.float32) / 255
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
    r = np.sqrt(((xx - FW / 2) / (FW / 2)) ** 2 + ((yy - FH * 0.4) / (FH / 2)) ** 2)
    vig = np.clip(1.15 - 0.75 * r, 0.12, 1)[:, :, None]
    a = a ** 1.15 * vig * luz * np.array([1.04, 0.97, 0.86], np.float32)
    return (np.clip(a, 0, 1) * 255).astype(np.uint8)


def borde(m):
    """Luz de borde (contraluz cálido) en el contorno interno de la máscara, 0..1."""
    e = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    return cv2.GaussianBlur(np.clip(m - e, 0, 1), (0, 0), 2.0)


def persona_entera(m, y_ref=0.72):
    """Solo la persona (la mancha más grande, sin el micrófono suelto) y, debajo del pecho, su silueta sigue recta
    hasta abajo: la mesa dejaba un borde recto en diagonal (20/10/26)."""
    n, lab, st, _ = cv2.connectedComponentsWithStats((m > 0.5).astype(np.uint8), 8)
    if n > 2:
        keep = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
        m = m * cv2.dilate(keep, np.ones((15, 15), np.uint8)).astype(np.float32)
    a = int(0.55 * m.shape[0])            # debajo del mentón, sin huecos: el pie del micrófono dejaba un borde recto
    m[a:] = np.maximum(m[a:], cv2.morphologyEx(m[a:], cv2.MORPH_CLOSE, np.ones((1, 151), np.uint8)))
    y = int(y_ref * m.shape[0]); fila = m[y].copy(); paso = 40
    for k in range(y, m.shape[0]):
        a = min(1.0, (k - y) / paso)
        m[k] = m[k] * (1 - a) + fila * a
    return m


# ---------------------------------------------------------------- render
def render(spec, clip, salida):
    fuente, fps, fps_s, SW, SH, subs, total, W_, trabajo, lineas = C.preparar(spec, clip, salida)
    eventos = json.load(open(Path(arg("--plan")).expanduser()))["eventos"]
    dir_b = Path(arg("--broll", ".")).expanduser()

    def ruta(a):
        return Path(a) if Path(a).is_absolute() else dir_b / a
    for ev in eventos:
        if ev.get("archivo") and ev["tipo"] != "quemado" and not ruta(ev["archivo"]).exists():
            raise SystemExit(f"falta el b-roll {ruta(ev['archivo'])} (¿KINGSTON conectado?)")
        if ev["t0"] >= total:
            raise SystemExit(f"evento {ev} empieza después del final ({total:.2f} s): rehacer el plan")
    prueba = [float(x) for x in arg("--prueba").split(":")] if arg("--prueba") else None
    marca = arg("--marca", MA["defecto"])
    if "|" not in marca:
        marca += "|Podcast"
    nombre = arg("--nombre") or f"{clip['n']:02d} - {re.sub(r'[/:?*<>|]', '', clip['titulo'])[:70]}"
    out = salida / f"{nombre}.mp4"
    print(f"clip {clip['n']:02d}: {len(subs)} tramos, {total:.1f} s, {len(eventos)} eventos", flush=True)
    C.LOOK = cine.vf()                                       # el podcast se decodifica con el color de cine

    nvoz = round(total * fps); ncola = round(CO["cola_s"] * fps); nfr = nvoz + ncola
    zf, nivel, dxs, dys, golpes = camara(lineas, nvoz, fps, eventos)

    # --- audio (no en prueba)
    musica, medida = None, None
    if not prueba:
        if "--sin-musica" not in sys.argv:
            tema = arg("--musica") or sys.exit("Falta --musica <tema|auto> (o --sin-musica)")
            if tema == "auto":                    # v5: los de pocos golpes agudos primero (la música del canal es oscura)
                # v5: las referencias tienen batería marcada a 122-143 BPM, oscura. Primero el mood pedido con pulso,
                # después energico; a igualdad, el de menos golpes agudos (el filtro oscurecer() hace el resto).
                # Solo por clicks salía sci-fi-score: 89 BPM y casi sin ritmo (20/10/26).
                temas = []
                for mood in (arg("--mood", EST["musica"]["mood_defecto"]), "energico"):
                    try:
                        temas += [t for t in S.elegir_tema(mood, nfr / fps, out)[:10] if t not in temas]
                    except SystemExit:
                        pass
                med = {}
                for t in temas:
                    d = MU.tramo_parejo(t, nfr / fps)[0]
                    med[t] = (clicks_min(MU.ruta(t), d, nfr / fps),) + pulso(MU.ruta(t), d, nfr / fps)
                print("temas (clicks/min, bpm, pulso): " + ", ".join(f"{t} {c:.0f} {b:.0f} {f:.2f}"
                                                                     for t, (c, b, f) in med.items()), flush=True)
                buenos = [t for t, (c, b, f) in med.items() if f >= PULSO_MIN and c <= CLICKS_MAX
                          and (BPM[0] <= b <= BPM[1] or BPM[0] <= 2 * b <= BPM[1])]
                temas = buenos[:4] or temas[:4]          # buenos ya va en orden de mood; dentro del mood, por tramo
            else:
                temas = [tema]
            for tema in temas:
                motivo = MU.chequear(tema, out)
                if motivo:
                    raise SystemExit(f"música: {motivo}")
                desde = float(arg("--desde")) if arg("--desde") else MU.tramo_parejo(tema, nfr / fps)[0]
                musica = (MU.ruta(tema), desde)
                _, medida = FR.audio(subs, total, fuente, musica, trabajo)
                if medida["dif"] is not None:
                    break
        else:
            FR.audio(subs, total, fuente, None, trabajo)
        # v5 (20/10/26, "fijate si la música y los sonidos están tal cual el original"): en las 3 referencias hay
        # 1 whoosh por video; en 1 de cada 4 cortes suena un click (~4 kHz) o un pop (~2 kHz) muy cortos, 12-16 dB
        # bajo la voz, y pocos golpes graves en el énfasis. Antes iba un whoosh tan fuerte como la voz en cada b-roll.
        oscurecer(trabajo)
        sonidos, k = [], 0
        for ev in eventos:
            if ev["tipo"] in ("broll", "super8", "fondo", "reaccion", "tv", "palabra", "dato"):
                if k % 2 == 0:                    # uno sí y uno no: ~12/min como en las referencias (con todos, 27)
                    sonidos.append(SONIDOS[(k // 2) % 2] + (ev["t0"],))
                k += 1
        sonidos += [(C.SFX_TIAGO / "impacto_zoom.mp3", 0.16, t) for t in golpes]   # primerísimo y duotono
        cierre, lu = C.CO["sfx"]["cierre"], C.CO["musica_lu"]
        C.CO["sfx"]["cierre"], C.CO["musica_lu"] = 0.0, MUSICA_LU                       # sin whoosh final
        wav, medida = C.mezcla(trabajo, subs, total, nfr / fps, musica, medida, [], fps)
        C.CO["sfx"]["cierre"], C.CO["musica_lu"] = cierre, lu
        x, sr = sf.read(wav)
        pico = np.abs(sf.read(trabajo / "voz_comp.wav")[0]).max()
        for archivo, nv_, t in sonidos:
            s_ = S.leer_mono(archivo); s_ = s_ / (np.abs(s_).max() + 1e-9)
            i = int(t * sr) - int(np.argmax(np.abs(s_)))
            j0, j1 = max(0, i), min(len(x), i + len(s_))
            if j1 > j0:
                x[j0:j1] += s_[j0 - i:j1 - i] * pico * nv_
        sf.write(wav, x, sr, subtype="FLOAT")
        niv = trabajo / "mezcla_-14.wav"
        B.nivelar(wav, niv)
        if "--remezclar" in sys.argv:            # v5: solo el audio nuevo sobre el video ya renderizado
            tmp = out.with_name("_remezcla_" + out.name)
            B.ff("-i", out, "-i", niv, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                 "-ar", "48000", "-shortest", "-movflags", "+faststart", tmp)
            tmp.replace(out)
            datos = json.load(open(trabajo / "datos.json")); datos["musica"] = musica and Path(musica[0]).stem
            json.dump(datos, open(trabajo / "datos.json", "w"), ensure_ascii=False, indent=1)
            return entregar(out, salida, subs, W_, trabajo, fuente, nfr, medida, datos["cambios_min"], clip, musica,
                            nombre)

    # --- qué hay en cada cuadro
    tipo = np.array(["podcast"] * nvoz, dtype=object); ev_de = [None] * nvoz
    quemas = []
    for ev in eventos:
        if ev["tipo"] == "quemado":
            quemas.append(ev); continue
        a, b = round(ev["t0"] * fps), min(round(ev["t1"] * fps), nvoz)
        tipo[a:b] = ev["tipo"]
        for f in range(a, b):
            ev_de[f] = ev
    det = FR.detectar(subs, fuente, trabajo)
    cam, registro = S.camino(subs, det, fps, SW, SH)
    (trabajo / "camara.txt").write_text("\n".join(registro) + "\n")
    seguir_cara(cam, det, nvoz, fps, SW, SH)
    firma = [(tipo[f], id(ev_de[f]), float(nivel[f]) if tipo[f] in ("podcast", "duotono") else 0, round(cam[f][4]))
             for f in range(nvoz)]
    cambios = sum(1 for f in range(1, nvoz) if firma[f] != firma[f - 1]) + len(quemas)
    cambios_min = cambios / (total / 60)
    json.dump({"marca": marca, "musica": musica and Path(musica[0]).stem, "dur": total, "eventos": eventos,
               "cambios_min": round(cambios_min, 1), "golpes": golpes}, open(trabajo / "datos.json", "w"),
              ensure_ascii=False, indent=1)
    print(f"{cambios_min:.0f} cambios/min", flush=True)

    rango = range(nvoz) if not prueba else range(max(0, round(prueba[0] * fps)), min(nvoz, round(prueba[1] * fps)))
    solo = set(rango) if prueba else None

    # --- persona recortada: máscaras con Vision sobre el plano medio (mismo encuadre que el render)
    fondo_f = [f for f in rango if tipo[f] == "fondo"]
    mascaras = trabajo / "mascaras4"
    if fondo_f:
        dcu = trabajo / "cuadros_fondo4"; dcu.mkdir(exist_ok=True); mascaras.mkdir(exist_ok=True)
        falta = [f for f in fondo_f if not (mascaras / f"{f:05d}.png").exists()]
        if falta:
            for f, src in C.cuadros(subs, fuente, fps, fps_s, SW, SH, nvoz, solo=set(falta)):
                if f in falta:
                    Image.fromarray(plano(src, cam, f, Z_FONDO, dxs[f], dys[f])).resize((540, 960)).save(
                        dcu / f"{f:05d}.jpg", quality=92)
            subprocess.run([str(C.RECORTE), str(dcu), str(mascaras), "preciso"], capture_output=True)

    # --- piezas fijas
    gpod = cine.Cine(W, H, cx=0.5, cy=CAM["cara_y"] + 0.05, grano=0, ventana=0.78, ganancia=1.9, viñeta=0.2,
                      pared=0.35)   # v4: el original no es negro alrededor (cuadro 0,29-0,40; esquinas 0,2-0,4)
    gbro = cine.Cine(W, H, cx=0.5, cy=0.45, ventana=0.55, ganancia=1.45, pared=0.3, azul=0.0, desat=0.2, grano=0)
    rng = np.random.default_rng(3)
    granos = [(rng.standard_normal((H, W, 1)) * GRANO * 255).astype(np.int16) for _ in range(8)]
    capa_m = FR.recortar(np.array(capa_marca(marca, MA["alfa"], MA["y"])))
    capa_mc = FR.recortar(np.array(capa_marca(marca, 1.0, CO["cola_marca_y"])))
    tele = C.lineas_tele(H, W, CO["broll"]["lineas_paso"], 0.09)
    cache_sub, cache_bsub, cache = {}, {}, {}

    def sub_de(t, y):
        if (t, y) not in cache_sub:
            cache_sub[(t, y)] = FR.recortar(np.array(capa_sub(t, y)))
        return cache_sub[(t, y)]

    def bsub_de(t, y):
        if (t, y) not in cache_bsub:
            c = CO["broll"]
            fnt = letra("Montserrat-VF.ttf", c["sub_px"], c["sub_peso"])
            if fnt.getlength(t) > W - 2 * SB["margen_x"]:
                fnt = letra("Montserrat-VF.ttf", int(c["sub_px"] * (W - 2 * SB["margen_x"]) / fnt.getlength(t)), c["sub_peso"])
            capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(capa).text((W / 2, y), t, font=fnt, fill=(255, 255, 255, 255), anchor="mm")
            cache_bsub[(t, y)] = FR.recortar(np.array(S._sombra(S._sombra(capa, 10, 0.9, dy=3), 3, 0.7, dy=1)))
        return cache_bsub[(t, y)]

    def linea_en(t):
        for a, b, txt in lineas:
            if a <= t < b:
                return a, txt
        return None, None

    def bokeh(src, f, oscuro=0.78):
        p = plano(src, cam, f, 1.0, dxs[f], dys[f])
        p = cv2.resize(cv2.GaussianBlur(cv2.resize(p, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 9), (W, H))
        return (gpod(p, grano=False).astype(np.float32) * oscuro).astype(np.uint8)

    destino = trabajo / "prueba.mp4" if prueba else out
    enc_args = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                "-r", fps_s, "-i", "-"]
    if not prueba:
        enc_args += ["-i", str(niv), "-map", "0:v", "-map", "1:a"]
    enc_args += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", *B.ETIQ, "-bsf:v", B.VUI]
    if not prueba:
        enc_args += ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest"]
    enc = subprocess.Popen(enc_args + ["-movflags", "+faststart", str(destino)], stdin=subprocess.PIPE)
    lectores, quem_lec = {}, {}
    hechos, limpio = 0, None
    for f, src in C.cuadros(subs, fuente, fps, fps_s, SW, SH, nvoz, solo=solo):
        if prueba and f not in solo:
            continue
        t = f / fps; ev = ev_de[f]; tp = tipo[f]
        k_ev = (f - round(ev["t0"] * fps)) if ev else 0
        n_ev = (min(round(ev["t1"] * fps), nvoz) - round(ev["t0"] * fps)) if ev else 0
        u_ev = k_ev / max(1, n_ev - 1)
        if ev is not None and id(ev) not in lectores:
            for kk in list(lectores):
                lec = lectores.pop(kk)
                if lec:
                    lec.cerrar()
            e = 1 + EMPUJE_BROLL
            if tp == "broll":
                lectores[id(ev)] = Lector(ruta(ev["archivo"]), ev.get("desde", 0.0) + k_ev / fps, n_ev - k_ev,
                                          int(W * e) // 2 * 2, int(H * e) // 2 * 2, fps_s, ev.get("cx", 0.5),
                                          ev.get("cy", 0.5), ev.get("bn", False))
            elif tp == "reaccion":
                lectores[id(ev)] = Lector(fuente, ev["desde"] + k_ev / fps, n_ev - k_ev, int(W * 1.06) // 2 * 2,
                                          int(H * 1.06) // 2 * 2, fps_s, ev.get("cx", 0.5), 0.5, loop=False)
            elif tp == "super8":
                marco = np.array(Image.open(SUPER8 / ev.get("marco", "2 (9).png")).convert("RGBA").resize((W, H)))
                ys, xs = np.where(marco[:, :, 3] < 128)
                bx0, bx1, by0, by1 = xs.min() - 6, xs.max() + 7, ys.min() - 6, ys.max() + 7
                bw, bh = (bx1 - bx0) // 2 * 2, (by1 - by0) // 2 * 2
                cache[("s8", id(ev))] = (marco, bx0, by0, bw, bh,
                                         cine.Cine(bw, bh, cx=0.5, cy=0.45, ventana=0.6, ganancia=1.4, pared=0.3,
                                                   azul=0.0, desat=0.15, grano=0))
                lectores[id(ev)] = Lector(ruta(ev["archivo"]), ev.get("desde", 0.0) + k_ev / fps, n_ev - k_ev,
                                          int(bw * 1.06) // 2 * 2, int(bh * 1.06) // 2 * 2, fps_s, ev.get("cx", 0.5),
                                          ev.get("cy", 0.5), ev.get("bn", False))
            elif tp == "tv":
                bw, bh = int(W * 0.84) // 2 * 2, int(H * 0.40) // 2 * 2
                bx0, by0 = (W - bw) // 2, int(ev.get("y", 840) - bh / 2)
                mk = Image.new("L", (bw, bh), 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, bw - 1, bh - 1], 38, fill=255)
                cache[("tv", id(ev))] = (bx0, by0, bw, bh, np.array(mk, np.float32)[:, :, None] / 255,
                                         cine.Cine(bw, bh, cx=0.5, cy=0.45, ventana=0.6, ganancia=1.4, pared=0.3,
                                                   azul=0.0, desat=0.15, grano=0))
                lectores[id(ev)] = Lector(ruta(ev["archivo"]), ev.get("desde", 0.0) + k_ev / fps, n_ev - k_ev,
                                          int(bw * 1.08) // 2 * 2, int(bh * 1.08) // 2 * 2, fps_s, ev.get("cx", 0.5),
                                          ev.get("cy", 0.5), ev.get("bn", False))
            elif tp == "fondo":
                cache[("fondo", id(ev))] = fondo_tema(ev, dir_b, trabajo)
            lectores.setdefault(id(ev), None)

        if tp == "broll":
            lien = empujar(lectores[id(ev)].cuadro(), u_ev, EMPUJE_BROLL)
            lien = gbro(lien, grano=False)
            lien = (lien.astype(np.float32) * tele).astype(np.uint8)
            if not ev.get("limpio"):                          # v4: el b-roll del canal tiene aire de archivo
                lien = tv(lien, rng, ev.get("archivo_fuerza", 0.45))
            if ev.get("texto"):                               # v3: palabra clave mediana sobre el b-roll
                if ("clave", id(ev)) not in cache:
                    cache[("clave", id(ev))] = np.array(capa_clave(ev["texto"]))
                ck = cache[("clave", id(ev))]
                if ("texto_y", id(ev)) not in cache:          # v6 (20/10/26, "se le pone sobre la cara"): si el
                    ty = ev.get("texto_y", 690)               # texto pisa una cara, va a la otra mitad del cuadro
                    for (fx, fy, fw, fh) in caras_haar(lien):
                        if abs((fy + fh / 2) - ty) < (fh + ck.shape[0]) / 2 + 30:
                            ty = 1250 if fy + fh / 2 < H / 2 else 420
                            print(f"  texto «{ev['texto']}» pisaba una cara: va a y {ty}")
                            break
                    cache[("texto_y", id(ev))] = ty
                ev["texto_y"] = cache[("texto_y", id(ev))]
                uk = back(k_ev / (0.22 * fps), 1.3)
                if uk > 0:
                    e2 = max(0.05, 0.7 + 0.3 * uk)
                    ck2 = cv2.resize(ck, (max(2, int(ck.shape[1] * e2)), max(2, int(ck.shape[0] * e2))))
                    poner_rgba(lien, ck2, (W - ck2.shape[1]) // 2, int(ev.get("texto_y", 690) - ck2.shape[0] / 2),
                               alfa=min(1.0, (k_ev + 1) / 3))
                if ev.get("subrayado"):                       # v4: subrayado amarillo que crece, como O1 56,7
                    us = ease(min(1.0, max(0.0, (k_ev - 0.15 * fps) / (0.3 * fps))))
                    if us > 0:
                        ww = int((ck.shape[1] - 70) * us); yy = int(ev.get("texto_y", 690) + ck.shape[0] / 2 - 18)
                        x0 = (W - (ck.shape[1] - 70)) // 2
                        cv2.rectangle(lien, (x0, yy), (x0 + ww, yy + 12), (255, 214, 0), -1)
        elif tp == "tv":
            bx0, by0, bw, bh, mk, gtv = cache[("tv", id(ev))]
            c = lectores[id(ev)].cuadro()
            oy_, ox_ = (c.shape[0] - bh) // 2, (c.shape[1] - bw) // 2
            k8 = 1 + 0.06 * u_ev
            M = np.float32([[k8, 0, -ox_ * k8 - bw * (k8 - 1) / 2], [0, k8, -oy_ * k8 - bh * (k8 - 1) / 2]])
            c = cv2.warpAffine(c, M, (bw, bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            c = tv(gtv(c, grano=False), rng)
            lien = (bokeh(src, f, 0.32)).astype(np.float32)
            ue = 1.0 if ev.get("seco") else ease(k_ev / (0.2 * fps)); sc = 0.9 + 0.1 * ue   # seco: entero desde el cuadro 0 (portada)
            sw_, sh_ = int(bw * sc) // 2 * 2, int(bh * sc) // 2 * 2
            cs = cv2.resize(c, (sw_, sh_)).astype(np.float32); ms = cv2.resize(mk, (sw_, sh_))[:, :, None]
            x0_, y0_ = (W - sw_) // 2, by0 + (bh - sh_) // 2
            sombra = np.zeros((H, W), np.float32); sombra[y0_ + 20:y0_ + 20 + sh_, x0_:x0_ + sw_] = ms[:, :, 0]
            sombra = cv2.GaussianBlur(sombra, (0, 0), 28)[:, :, None] * 0.8
            lien = lien * (1 - sombra)
            z = lien[y0_:y0_ + sh_, x0_:x0_ + sw_]
            a_ = ms * min(1.0, ue * 1.5)
            lien[y0_:y0_ + sh_, x0_:x0_ + sw_] = cs * a_ + z * (1 - a_)
            lien = lien.clip(0, 255).astype(np.uint8)
            if ev.get("rotulo"):
                if ("rot", id(ev)) not in cache:
                    cache[("rot", id(ev))] = rotulo(ev["rotulo"])
                r = cache[("rot", id(ev))]
                ur = 1.0 if ev.get("seco") else ease((k_ev - 0.2 * fps) / (0.25 * fps))
                if ur > 0:
                    poner_rgba(lien, r, int(bx0 + 30 - (1 - ur) * (r.shape[1] + 60)), by0 - 40)
        elif tp == "reaccion":
            lien = gbro(empujar(lectores[id(ev)].cuadro(), u_ev, 0.06), grano=False)
        elif tp == "super8":
            marco, bx0, by0, bw, bh, gs8 = cache[("s8", id(ev))]
            c = lectores[id(ev)].cuadro()
            c = cv2.resize(c[(c.shape[0] - bh) // 2:(c.shape[0] - bh) // 2 + bh,
                             (c.shape[1] - bw) // 2:(c.shape[1] - bw) // 2 + bw], (bw, bh))
            c = tv(gs8(c, grano=False), rng, 0.8)                                                     # v3: archivo
            lien = np.zeros((H, W, 3), np.uint8)
            jx, jy = int(rng.integers(-2, 3)), int(rng.integers(-2, 3))                                # vaivén
            y0, x0 = max(0, by0 + jy), max(0, bx0 + jx)
            lien[y0:y0 + bh, x0:x0 + bw] = c[:H - y0, :W - x0][:bh, :bw]
            poner_rgba(lien, marco, 0, 0)
            if ev.get("rotulo"):
                if ("rot", id(ev)) not in cache:
                    cache[("rot", id(ev))] = rotulo(ev["rotulo"])
                r = cache[("rot", id(ev))]
                ue = ease((k_ev - 0.25 * fps) / (0.25 * fps))
                if ue > 0:
                    poner_rgba(lien, r, int(bx0 + 30 - (1 - ue) * (r.shape[1] + 60)), by0 + 40)
        elif tp == "fondo":
            bg = cache[("fondo", id(ev))]
            fondo = empujar(bg, u_ev, 0.06)
            per = gpod(plano(src, cam, f, Z_FONDO, dxs[f], dys[f]), grano=False)
            mp = mascaras / f"{f:05d}.png"
            if mp.exists():
                m = cv2.resize(cv2.imread(str(mp), cv2.IMREAD_GRAYSCALE), (W, H)).astype(np.float32) / 255
                m = cv2.GaussianBlur(persona_entera(m), (0, 0), 1.6)
                # v5: la persona a cuadro completo, mismo encuadre que el podcast; solo cambia el fondo (al 80 % se
                # veían los bordes rectos del plano, 20/10/26)
                ps = per.astype(np.float32)
                rim = borde(m)[:, :, None]
                ps = 255 - (255 - ps) * (1 - rim * 0.75 * np.array([1.0, 0.82, 0.6], np.float32))
                ms = m[:, :, None]
                lien = (ps * ms + fondo.astype(np.float32) * (1 - ms)).clip(0, 255).astype(np.uint8)
            else:
                lien = per
            if ev["tema"] == "calendario":
                ud = ease((k_ev - 0.3 * fps) / (0.4 * fps))
                if ud > 0:
                    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    cw = (int(W * 1.1) - 80) / 7
                    d0 = ev.get("dia", 7) - 1
                    cxd, cyd = 40 + cw * (d0 % 7) + cw / 2 - W * 0.05, 420 + 230 * (d0 // 7) + 115 - H * 0.05
                    ImageDraw.Draw(capa).arc([cxd - 95, cyd - 100, cxd + 95, cyd + 100], -90, -90 + 360 * ud,
                                             fill=(200, 30, 20, 235), width=14)
                    pegar(lien, FR.recortar(np.array(capa)))
        elif tp == "palabra":
            if ev.get("estilo") == "pixel":
                p = gpod(plano(src, cam, f, 1.35, dxs[f], dys[f]), grano=False)
                bloque = 54 if u_ev < 0.5 else 40
                p = cv2.resize(cv2.resize(p, (W // bloque, H // bloque), interpolation=cv2.INTER_AREA), (W, H),
                               interpolation=cv2.INTER_NEAREST)
                lien = (p.astype(np.float32) * 0.6).astype(np.uint8)
            else:
                lien = bokeh(src, f)
            if ("pal", id(ev)) not in cache:
                cache[("pal", id(ev))] = capa_palabra(ev["texto"], W * (0.58 if "\n" not in ev["texto"] else 0.8))
            im, (sx, sy, sw, sh) = cache[("pal", id(ev))]
            ue = ease(k_ev / 5)
            izq = ev.get("alinear") == "izq"
            x = int((110 if izq else (W - im.width) / 2) - (1 - ue) * 140)
            y = int(ev.get("y", 840) - im.height / 2)
            pal = im if k_ev >= 4 else im.filter(ImageFilter.GaussianBlur(12 * (1 - k_ev / 4)))
            poner_rgba(lien, np.array(pal), x, y, alfa=min(1.0, (k_ev + 1) / 3))
            us = ease((k_ev - 4) / (0.3 * fps))
            if us > 0 and ev.get("subrayado"):                # v3: el subrayado amarillo no es del canal
                capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(capa).rounded_rectangle([x + sx, y + sy, x + sx + sw * us, y + sy + sh], radius=sh // 2,
                                                       fill=AMARILLO + (255,))
                pegar(lien, FR.recortar(np.array(capa)))
        elif tp == "dato":
            base = gpod(plano(src, cam, f, zf[f], dxs[f], dys[f]), grano=False)
            lien = (cv2.GaussianBlur(base, (0, 0), 7).astype(np.float32) * 0.45).astype(np.uint8)
            uc = (k_ev - 2) / (0.55 * fps)
            card = capa_dato(ev["numero"], ev.get("etiqueta", "visitas"), uc)
            ue = k_ev / (0.35 * fps)
            esc = 0.78 + 0.22 * back(ue)
            s = 0.2 - 0.1 * ease(k_ev / (0.6 * fps)) - 0.03 * u_ev
            capa = inclinar(card, s, esc)
            sombra = cv2.GaussianBlur(capa[:, :, 3], (0, 0), 24).astype(np.float32) / 255 * 0.7
            sombra = np.roll(sombra, 26, axis=0)[:, :, None]
            lien = (lien.astype(np.float32) * (1 - sombra)).astype(np.uint8)
            poner_rgba(lien, capa, 0, 0, alfa=min(1.0, (k_ev + 1) / 3))
        else:
            lien = gpod(plano(src, cam, f, zf[f], dxs[f], dys[f]), grano=False)
            if tp == "duotono":
                lum = (lien.astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32) / 255)[:, :, None]
                lum = np.clip((lum - 0.04) / 0.7, 0, 1) ** 0.85
                som, luz = np.array([138, 42, 0], np.float32), np.array([255, 194, 122], np.float32)
                lien = (som * (1 - lum) + luz * lum).astype(np.uint8)

        if tp in ("broll", "tv", "super8", "fondo") and k_ev < 4 and not ev.get("seco"):   # v4: entra desenfocado
            lien = cv2.GaussianBlur(lien, (0, 0), (4 - k_ev) * 5)

        # subtítulo
        a, txt = linea_en(t)
        clave = tp in ("broll", "fondo") and ev and ev.get("texto")   # v4: con palabra clave no va el subtítulo
        if txt and tp not in ("palabra",) and not clave:
            al = min(1.0, (t - a) * fps / 2 + 0.5)
            if tp == "broll":
                pegar(lien, bsub_de(txt, CO["broll"]["sub_y"]), alfa=al)
            elif tp in ("fondo", "dato"):
                pegar(lien, bsub_de(txt, 1290), alfa=al)
            elif tp == "super8":
                pegar(lien, sub_de(txt, min(SB["y_max"], cache[("s8", id(ev))][2] + cache[("s8", id(ev))][4] + 70)),
                      alfa=al)
            elif tp == "reaccion":
                pegar(lien, sub_de(txt, SB["y_max"] - 40), alfa=al)
            elif tp == "tv":
                bx0, by0, bw, bh = cache[("tv", id(ev))][:4]
                pegar(lien, sub_de(txt, min(SB["y_max"], by0 + bh + 80)), alfa=al)
            else:
                pegar(lien, sub_de(txt, sub_y(cam, f, float(nivel[f]), SW, SH)), alfa=al)

        # quemados de película (pantalla) encima de todo
        for q in quemas:
            q0 = round(q["t0"] * fps); qn = round(q.get("dur", 0.6) * fps)
            if q0 <= f < q0 + qn:
                if id(q) not in quem_lec:
                    quem_lec[id(q)] = Lector(BURNS / q["archivo"], q.get("desde", 0.0) + (f - q0) / fps, qn - (f - q0),
                                             W, H, fps_s, lut=False, loop=False)
                bq = quem_lec[id(q)].cuadro().astype(np.float32) / 255 * q.get("alfa", 0.75)
                if q.get("lado"):                             # v3: tapa solo un costado, como el original
                    if ("lado", q["lado"]) not in cache:
                        g = np.clip(1.25 - np.linspace(0, 1, W) / 0.55, 0, 1).astype(np.float32) ** 1.5
                        cache[("lado", q["lado"])] = (g if q["lado"] == "izq" else g[::-1])[None, :, None]
                    bq = bq * cache[("lado", q["lado"])]
                lien = ((1 - (1 - lien.astype(np.float32) / 255) * (1 - bq)) * 255).astype(np.uint8)
            elif id(q) in quem_lec and f >= q0 + qn:
                quem_lec.pop(id(q)).cerrar()

        if tp != "super8":                                   # el marco ya llena el cuadro: la marca se superponía
            pegar(lien, capa_m)
        lien = np.clip(lien.astype(np.int16) + granos[f % len(granos)], 0, 255).astype(np.uint8)
        if f >= nvoz - 1:
            limpio = lien.copy()
        enc.stdin.write(np.ascontiguousarray(lien).tobytes()); hechos += 1
        if f % 150 == 0:
            print(f"  cuadro {f}/{nvoz}", flush=True)
    for kk in list(lectores):
        if lectores[kk]:
            lectores[kk].cerrar()
    if prueba:
        enc.stdin.close(); enc.wait()
        print(f"prueba: {destino} ({hechos} cuadros)")
        return destino
    # cola: funde 0,3 s del último plano a ese plano desenfocado y oscuro con la marca entera
    fondo = limpio.astype(np.float32) * 0.7                         # v4: el juez lo vio borroso: nítido y algo oscuro
    nf = max(1, round(0.3 * fps))
    for k in range(ncola):
        u = min(1.0, (k + 1) / nf)
        c = (limpio.astype(np.float32) * (1 - u) + fondo * u).astype(np.uint8)
        pegar(c, capa_mc, alfa=min(1.0, max(0.0, (k + 1 - nf / 2) / 6)))
        c = np.clip(c.astype(np.int16) + granos[k % len(granos)], 0, 255).astype(np.uint8)
        enc.stdin.write(np.ascontiguousarray(c).tobytes()); hechos += 1
    enc.stdin.close(); enc.wait()
    print(f"listo {out.name}: {hechos} cuadros ({nfr} esperados), {cambios_min:.0f} cambios/min", flush=True)
    return entregar(out, salida, subs, W_, trabajo, fuente, nfr, medida, cambios_min, clip, musica, nombre)


def entregar(out, salida, subs, W_, trabajo, fuente, nfr, medida, cambios_min, clip, musica, nombre):
    _, malos = FR.controlar_cortes(subs, W_, out, trabajo, fuente)
    cel = salida / "para ver en el celular" / f"{out.stem} (celular).mp4"
    cel.parent.mkdir(exist_ok=True)
    B.ff("-i", out, "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "3M", "-maxrate",
         "3.6M", "-bufsize", "6M", "-pix_fmt", "yuv420p", *B.ETIQ, "-bsf:v", B.VUI, "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart", cel)
    ok = C.controlar(out, cel, nfr, medida, malos, cambios_min, trabajo)
    if malos:
        raise SystemExit(f"clip {clip['n']:02d}: CORTES CON ❌, NO ENTREGAR: {'; '.join(malos)}")
    if not ok:
        raise SystemExit(f"clip {clip['n']:02d}: el control tiene rojos ({trabajo / 'CONTROL.md'}): no se muestra")
    if musica:
        MU.registrar(Path(musica[0]).stem, nombre, "edicion-simple compleja2", out, musica[1])
    return out


def main():
    if "--plan" not in sys.argv:
        raise SystemExit(__doc__)
    salida = Path(arg("--salida", ".")).expanduser().resolve(); salida.mkdir(parents=True, exist_ok=True)
    if arg("--archivo"):
        archivo = Path(arg("--archivo")).expanduser().resolve()
        spec = S.spec_de_archivo(archivo, salida / "_trabajo" / f"{int(arg('--clip', 1)):02d}" / "entrada")
        clip = spec["clips"][0]
        if not arg("--nombre"):
            limpio = re.sub(r"^\d+\s*-\s*", "", archivo.stem)
            sys.argv += ["--nombre", f"{clip['n']:02d} - {limpio[:70]}"]
    else:
        spec = S.K.cargar_spec(arg("--spec") or sys.exit("Falta --spec <spec.json> --clip N o --archivo <video>"))
        clip = next(c for c in spec["clips"] if c["n"] == int(arg("--clip")))
    render(spec, clip, salida)


if __name__ == "__main__":
    main()
