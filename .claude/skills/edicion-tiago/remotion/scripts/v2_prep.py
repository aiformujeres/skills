#!/usr/bin/env python3
"""v2: cuadros de Persona con el color aprobado (base 24 cps/color) listos para Remotion, para el tramo [F0, F1] de la
base 24 (cuadros de Remotion). Look natural (03/10, Leandro: "la piel y la iluminación no se ve natural"):

Hace, en public/v2/:
- cuadro/NNNN.jpg: el cuadro entero = base24/cuadros + base.cube + look_tiago.cube (ffmpeg lut3d, como dice
  base24/color/aplicar.md) + un levante de luma chico y parejo (LEVANTE: piel Y 0,495 -> 0,517, mismo tono y
  saturación: escala R, G y B juntos) + la curva de MEDIOS (vuelta 11, 04/10: crítica v10 arreglo 5, "levantar los
  medios de Persona"): Y + 0,15·Y·(1-Y), apagada debajo de Y 0,05 (los negros no se tocan), también escalando R, G y B
  juntos y con tope para que ningún canal pase de 1 (los blancos quedan, la frente no se quema). Mediana de piel
  0,562 -> 0,585, p90 de piel 0,716 -> 0,746 (Tiago 0,621 y 0,740). Sin teñir la pared, sin luz de borde pintada.
- persona/NNNN.webp: el mismo cuadro graduado con alfa de base24/mascaras (borde suave, sin halo). Va encima del cuadro
  con la MISMA transformación (alineado al píxel), solo sobre lo que va detrás de Persona. Mide 1080x1780: las 160 filas
  de abajo repiten la última (compatibilidad con los planos de antes; en el plano nuevo quedan fuera de cuadro).
- fondo_<F0>_<F1>.jpg: el cuarto sin Persona (mediana + relleno del hueco), con el mismo color. El plano nuevo NO lo usa
  (el cuarto es el cuadro real); queda para lo que todavía lo pida.
NNNN = cuadro de Remotion + 1 (como base24). Imprime brillo, contraste y piel (tono, sat, Y) antes y después.
Antes (hasta el 03/10): curva NEGRO 0,045 / GAMMA 0,74 / GAN 1,34, pared a violeta y luz de borde magenta/violeta
(copia en scripts/v2_prep.py.antes-natural).
Pasos sueltos (una vez para todos los tramos, ya hechos el 03/10):
- iconos: public/iconos/*.png pasados a duotono blanco-lavanda en public/v2/iconos (los usa la técnica v2; la v3
  usa glifos SVG de src/v2/comunes/Vidrio.tsx).
- luces: public/v2/luces_lejos.png, luces_cerca.png y grano.png. APAGADOS desde el 03/10 (no se ve natural): Luces y
  Grano de comunes no los dibujan.
- anton3d: src/v2/comunes/anton.typeface.json (Anton para TextGeometry de three: A-Z, 0-9 y signos).
uso: ~/.local/share/demucs-venv/bin/python scripts/v2_prep.py F0 F1      (tramo: ~1 min cada 120 cuadros)
     ~/.local/share/demucs-venv/bin/python scripts/v2_prep.py iconos|luces|anton3d
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

P = Path(__file__).resolve().parent.parent
B = P / "public" / "base24"
O = P / "public" / "v2"
PASO = sys.argv[1] if len(sys.argv) == 2 else "tramo"
F0, F1 = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) == 3 else (354, 474)
PAD = 160
W, H = 1080, 1620
LUTS = [B / "color" / "base.cube", B / "color" / "look_tiago.cube"]
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)  # Rec709, sobre RGB
LEVANTE = 0.10  # Y + k·Y·(1-Y), apagado en los negros (Y < 0,03): la cara sube ~4 %, los negros quedan
MEDIOS = 0.15  # vuelta 11: segunda pasada Y + k·Y·(1-Y), apagada debajo de Y 0,05; la piel sube ~4 % más


def levante(rgb):
    """rgb float 0..1. Sube medios y altas escalando R, G y B juntos: no cambia tono ni saturación (HSV)."""
    Y = rgb @ LUMA
    s = np.clip((Y - 0.03) / 0.17, 0, 1)
    s = s * s * (3 - 2 * s)
    Y2 = Y + LEVANTE * Y * (1 - Y) * s
    return np.clip(rgb * ((Y2 + 1e-5) / (Y + 1e-5))[..., None], 0, 1)


def medios(rgb):
    """vuelta 11: sube medios y altas sin tocar los negros (debajo de Y 0,05 nada; pleno desde 0,15). Escala R, G y B
    juntos (mismo tono y saturación) y achica el factor donde un canal pasaría de 1 (sin recorte ni cambio de tono)."""
    Y = rgb @ LUMA
    s = np.clip((Y - 0.05) / 0.10, 0, 1)
    s = s * s * (3 - 2 * s)
    Y2 = Y + MEDIOS * Y * (1 - Y) * s
    k = np.minimum((Y2 + 1e-5) / (Y + 1e-5), 1 / np.maximum(rgb.max(-1), 1e-5))
    return rgb * np.maximum(k, 1)[..., None]


def guardar(ruta, im, params):
    """escribe a un temporal y lo renombra: un render que lee a la vez nunca ve un archivo a medio escribir."""
    tmp = ruta.with_name(".tmp_" + ruta.name)
    cv2.imwrite(str(tmp), im, params)
    tmp.replace(ruta)


def graduados(r0, r1):
    """cuadros r0..r1 (de Remotion) de base24/cuadros con base.cube y look_tiago.cube, como RGB uint8, uno por uno."""
    luts = ",".join(f"lut3d=file='{l}'" for l in LUTS)
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-start_number", str(r0 + 1), "-i", str(B / "cuadros" / "%04d.jpg"),
           "-frames:v", str(r1 - r0 + 1), "-vf", f"format=rgb48le,{luts},format=rgb24", "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]
    pr = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H * 3
    for f in range(r0, r1 + 1):
        buf = pr.stdout.read(n)
        if len(buf) < n:
            raise SystemExit(f"ffmpeg cortó en el cuadro {f}")
        yield f, np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    pr.wait()


def alfa(m):
    """máscara 0..1 -> alfa: borde suave de ~2 px, apenas adentro de la silueta (que no arrastre pared sobre lo de atrás)."""
    a = np.clip((m - 0.35) / 0.5, 0, 1)
    a = a * a * (3 - 2 * a)
    return cv2.GaussianBlur(a, (0, 0), 0.8)


def lum_stats(bgr):
    L = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return L.mean() / 255, L.std()


def piel(rgb, cara):
    """tono HSV, saturación y Y (Rec709) de la piel en la caja de la cara (como hacer_luts.py: piel_px)."""
    x, y, w, h = cara
    a = rgb[int(y + 0.2 * h):int(y + 0.95 * h), int(x + 0.15 * w):int(x + 0.85 * w)].reshape(-1, 3).astype(np.float32) / 255
    Y = a @ LUMA
    mx, mn = a.max(1), a.min(1)
    d = np.maximum(mx - mn, 1e-6)
    r, g, b = a[:, 0], a[:, 1], a[:, 2]
    hh = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    hh = ((hh + 180) % 360) - 180
    s = (mx - mn) / np.maximum(mx, 1e-6)
    k = (hh >= -10) & (hh <= 55) & (s > 0.12) & (s < 0.75) & (Y > np.percentile(Y, 25)) & (Y < 0.97)
    M = a[k].mean(0)
    mx, mn = M.max(), M.min()
    t = ((M[1] - M[2]) / (mx - mn)) % 6 * 60 if mx == M[0] else ((M[2] - M[0]) / (mx - mn) + 2) * 60
    return t, (mx - mn) / mx, float(M @ LUMA)


def main():
    caras = json.load(open(B / "caras.json"))["cuadros"]
    for d in ("cuadro", "persona"):
        (O / d).mkdir(parents=True, exist_ok=True)
    r0, r1 = max(0, F0 - 60), min(1204, F1 + 60)
    pila = []
    antes, despues, pa, pd = [], [], [], []
    for f, rgb in graduados(r0, r1):
        n = f"{f + 1:04d}"
        if (f - r0) % 3 and not F0 <= f <= F1:
            continue
        y = medios(levante(rgb.astype(np.float32) / 255))
        out = cv2.cvtColor((y * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR)
        m = cv2.imread(str(B / "mascaras" / f"{n}.png"), 0).astype(np.float32) / 255
        if (f - r0) % 3 == 0:
            libre = cv2.dilate((m > 0.03).astype(np.uint8), np.ones((31, 31), np.uint8)) == 0
            pila.append(np.where(libre[..., None], out.astype(np.float32), np.nan))
        if not F0 <= f <= F1:
            continue
        guardar(O / "cuadro" / f"{n}.jpg", out, [cv2.IMWRITE_JPEG_QUALITY, 95])
        rgba = np.dstack([out, (alfa(m) * 255 + 0.5).astype(np.uint8)])
        rgba = cv2.copyMakeBorder(rgba, 0, PAD, 0, 0, cv2.BORDER_REPLICATE)
        guardar(O / "persona" / f"{n}.webp", rgba, [cv2.IMWRITE_WEBP_QUALITY, 96])
        if (f - F0) % 20 == 0:
            crudo = cv2.imread(str(B / "cuadros" / f"{n}.jpg"))
            antes.append(lum_stats(crudo))
            despues.append(lum_stats(out))
            c = caras[f]["cara_px"]
            pa.append(piel(crudo[..., ::-1], c))
            pd.append(piel(out[..., ::-1], c))
    # cuarto sin Persona: mediana de los cuadros donde se ve la pared + relleno del hueco (lo pide solo lo viejo)
    pila = np.stack(pila)
    plato = np.nanmedian(pila, axis=0)
    hueco = np.isnan(plato[..., 0])
    plato = np.nan_to_num(plato).astype(np.uint8)
    plato = cv2.inpaint(plato, hueco.astype(np.uint8) * 255, 25, cv2.INPAINT_TELEA)
    suave = cv2.GaussianBlur(plato, (0, 0), 9)
    hm = cv2.GaussianBlur(hueco.astype(np.float32), (0, 0), 12)[..., None]
    plato = (plato * (1 - hm) + suave * hm).astype(np.uint8)
    guardar(O / f"fondo_{F0}_{F1}.jpg", plato, [cv2.IMWRITE_JPEG_QUALITY, 95])
    a, d, pa, pd = np.array(antes), np.array(despues), np.median(pa, 0), np.median(pd, 0)
    print(f"cuadros {F0}-{F1} (crudo -> graduado): brillo {a[:, 0].mean():.3f} -> {d[:, 0].mean():.3f}, contraste "
          f"{a[:, 1].mean():.1f} -> {d[:, 1].mean():.1f}, piel tono {pa[0]:.1f} -> {pd[0]:.1f}°, sat {pa[1]:.3f} -> "
          f"{pd[1]:.3f}, Y {pa[2]:.3f} -> {pd[2]:.3f}; fondo: hueco {hueco.mean() * 100:.1f} %")


def iconos():
    """íconos 3D de public/iconos a glifo blanco-lavanda (duotono, alfa intacto)."""
    (O / "iconos").mkdir(parents=True, exist_ok=True)
    for nombre in ("campana", "trofeo", "estrategia", "crecimiento", "cohete", "mundo"):
        ic = cv2.imread(str(P / "public" / "iconos" / f"{nombre}.png"), cv2.IMREAD_UNCHANGED)
        L = cv2.cvtColor(ic[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        L = np.clip((L - 0.15) / 0.8, 0, 1) ** 0.8
        oscuro = np.array([150, 90, 120], np.float32)  # BGR lavanda oscuro
        claro = np.array([255, 250, 252], np.float32)
        rgb = oscuro * (1 - L[..., None]) + claro * L[..., None]
        out = np.dstack([rgb.astype(np.uint8), ic[..., 3]])
        cv2.imwrite(str(O / "iconos" / f"{nombre}.png"), out)
    print("iconos listos")


def disco(h, w, cx, cy, r, borde=2.5):
    """disco de bokeh: plano, borde suave y un aro apenas más brillante (como un lente abierto)."""
    yy, xx = np.ogrid[0:h, 0:w]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2).astype(np.float32)
    lleno = np.clip((r - d) / borde + 0.5, 0, 1)
    aro = np.exp(-((d - r * 0.9) ** 2) / (2 * (r * 0.07) ** 2)) * lleno
    return lleno * 0.62 + aro * 0.3


def luces():
    """Bokeh del set (violeta y magenta) en coordenadas del cuarto (1080x1620): estante de arriba con lucecitas, tiras
    de LED en los bordes de los estantes, lámparas grandes desenfocadas abajo a los costados. Persona tapa el centro."""
    h, w = 1620, 1080
    rng = np.random.default_rng(6)
    MAG = np.array([216, 79, 255], np.float32) / 255  # BGR #FF4FD8
    VIO = np.array([255, 92, 139], np.float32) / 255  # BGR #8B5CFF
    LAV = np.array([255, 168, 201], np.float32) / 255  # BGR #C9A8FF
    lejos = np.zeros((h, w, 3), np.float32)
    # tiras de LED: borde de abajo del estante del medio (magenta) y borde de arriba (violeta), suaves
    for y, col, k in ((800, MAG, 0.55), (262, VIO, 0.4)):
        t = np.zeros((h, w), np.float32)
        t[y - 5:y + 5] = 1
        t = cv2.GaussianBlur(t, (0, 0), 16) * 6
        caida = np.clip(1 - np.abs(np.arange(w) - w / 2) / (w * 0.75), 0.35, 1)[None, :]  # un poco más en el centro
        lejos += t[..., None] * caida[..., None] * col * k
    # lucecitas sobre el estante de arriba y sobre el del medio
    for fila_y, n, rmin, rmax in ((175, 13, 12, 24), (735, 11, 14, 28)):
        xs = np.sort(rng.uniform(20, w - 20, n))
        for i, x in enumerate(xs):
            col = (MAG, VIO, LAV)[i % 3] if rng.random() > 0.2 else MAG
            lejos += disco(h, w, x, fila_y + rng.uniform(-22, 22), rng.uniform(rmin, rmax))[..., None] * col * rng.uniform(0.45, 0.9)
    lejos = cv2.GaussianBlur(lejos, (0, 0), 3.5)
    # lámparas grandes abajo a los costados, más desenfocadas y en grupos (no en fila)
    lamp = np.zeros_like(lejos)
    for cx, cy, r, col, k in ((95, 1040, 66, MAG, 0.5), (175, 1110, 40, LAV, 0.3), (230, 1290, 50, VIO, 0.42),
                              (40, 1440, 82, VIO, 0.3), (1010, 990, 70, VIO, 0.5), (935, 1060, 38, MAG, 0.35),
                              (880, 1240, 54, MAG, 0.45), (1050, 1420, 88, MAG, 0.3), (140, 560, 36, LAV, 0.28),
                              (960, 530, 40, MAG, 0.32)):
        lamp += disco(h, w, cx + rng.uniform(-10, 10), cy, r, 5)[..., None] * col * k
    lejos += cv2.GaussianBlur(lamp, (0, 0), 6)
    cerca = np.zeros((h, w, 3), np.float32)
    for cx, cy, r, col, k in ((-20, 300, 150, MAG, 0.32), (1110, 140, 170, VIO, 0.3), (1100, 1560, 190, MAG, 0.28), (-40, 1600, 170, VIO, 0.3)):
        cerca += disco(h, w, cx, cy, r, 10)[..., None] * col * k
    cerca = cv2.GaussianBlur(cerca, (0, 0), 16)
    for nombre, im in (("luces_lejos", lejos), ("luces_cerca", cerca)):
        cv2.imwrite(str(O / f"{nombre}.png"), (np.clip(im, 0, 1) * 255).astype(np.uint8))
    g = rng.normal(128, 30, (512, 512)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.6)
    cv2.imwrite(str(O / "grano.png"), np.clip(g, 0, 255).astype(np.uint8))
    print("luces_lejos.png, luces_cerca.png, grano.png")


def anton3d():
    """Anton en formato typeface.json de three (FontLoader): 'q' va punto final y después control."""
    from fontTools.pens.basePen import BasePen
    from fontTools.ttLib import TTFont
    f = TTFont(str(P / "public" / "fuentes" / "Anton-Regular.ttf"))
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]

    class Pen(BasePen):
        def __init__(self):
            super().__init__(gs)
            self.o = []

        def _moveTo(self, p):
            self.o += ["m", p[0], p[1]]

        def _lineTo(self, p):
            self.o += ["l", p[0], p[1]]

        def _qCurveToOne(self, c, p):
            self.o += ["q", p[0], p[1], c[0], c[1]]

        def _curveToOne(self, c1, c2, p):
            self.o += ["b", p[0], p[1], c1[0], c1[1], c2[0], c2[1]]

    glifos = {}
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZÁÉÍÓÚÑ0123456789+-%$.,:!?#/& ":
        g = cmap.get(ord(ch))
        if g is None:
            continue
        pen = Pen()
        gs[g].draw(pen)
        xs = [v for i, v in enumerate(pen.o) if isinstance(v, (int, float))][0::2] or [0]
        glifos[ch] = {"ha": hmtx[g][0], "x_min": min(xs), "x_max": max(xs),
                      "o": " ".join(str(round(v)) if not isinstance(v, str) else v for v in pen.o)}
    glifos["\u2009"] = {"ha": 70, "x_min": 0, "x_max": 0, "o": ""}  # espacio fino: "+\u200950" separa el + del 5
    hh = f["hhea"]
    out = {"glyphs": glifos, "familyName": "Anton", "resolution": f["head"].unitsPerEm, "ascender": hh.ascent,
           "descender": hh.descent, "underlineThickness": f["post"].underlineThickness,
           "underlinePosition": f["post"].underlinePosition, "boundingBox": {"yMin": f["head"].yMin, "yMax": f["head"].yMax,
           "xMin": f["head"].xMin, "xMax": f["head"].xMax}, "original_font_information": {"format": 0, "fontFamily": "Anton"}}
    dest = P / "src" / "v2" / "comunes" / "anton.typeface.json"
    json.dump(out, open(dest, "w"), ensure_ascii=False, separators=(",", ":"))
    print(f"{dest.name}: {len(glifos)} glifos, {dest.stat().st_size // 1024} KB")


if __name__ == "__main__":
    {"tramo": main, "iconos": iconos, "luces": luces, "anton3d": anton3d}[PASO]()
