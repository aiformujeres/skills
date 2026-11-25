#!/usr/bin/env python3
"""Look de cine low-key de Tengo un Plan (nivel compleja v2, 19/10/26), gratis y local.

La v1 dejó el cuarto blanco de Manu claro, plano y amarillo (Leandro: "1 de 10"). Los originales son oscuros: fondo al
10-20 % de brillo, la cara al 55-65 %, luz cálida, contraste alto, viñeta y grano. Esto lo arma en dos partes:
  - en ffmpeg, al decodificar (rápido): balance de blancos a neutro y una LUT cálida de cine mezclada al `mezcla`
  - en numpy, por cuadro: curva low-key, ventana en la cara (el resto 1,5 pasos más oscuro), fondo desaturado,
    viñeta y grano fino

uso de prueba:  $PY cine.py <cuadro.png> <salida.jpg> [lut.cube] [mezcla]
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np

LUT = Path("/Volumes/KINGSTON/Recursos edicion/LUTS/LUTS CINEMÁTICOS V2/SANCTUARY.cube")   # cálida, piel linda (19/10/26)


CACHE = Path(__file__).resolve().parent.parent / "_cache"


def lut_mezclada(lut=LUT, mezcla=0.6):
    """La LUT mezclada al `mezcla` con la identidad, horneada en un .cube (una sola lut3d: en 4K, split+blend en ffmpeg
    es lento). Ruta sin espacios ni acentos para el filtro."""
    CACHE.mkdir(exist_ok=True)
    out = CACHE / f"{Path(lut).stem.replace(' ', '_')}_{int(mezcla * 100)}.cube"
    if out.exists():
        return out
    filas, n, cab = [], None, []
    for l in open(lut, encoding="utf8", errors="ignore"):
        t = l.strip()
        if t.startswith("LUT_3D_SIZE"):
            n = int(t.split()[1])
        if not t or t[0] in "#ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            if t.startswith(("LUT_3D_SIZE", "DOMAIN")):
                cab.append(t)
            continue
        filas.append([float(v) for v in t.split()[:3]])
    v = np.array(filas, np.float64)
    i = np.arange(n ** 3)
    ident = np.stack([i % n, (i // n) % n, i // (n * n)], axis=1) / (n - 1)
    m = ident * (1 - mezcla) + v * mezcla
    out.write_text("\n".join(cab) + "\n" + "\n".join(f"{a:.6f} {b:.6f} {c:.6f}" for a, b, c in m) + "\n")
    return out


def vf(lut=LUT, mezcla=0.6, neutro=True):
    """Filtro ffmpeg: blancos a neutro (saca el amarillo de la pared) y la LUT mezclada al `mezcla`."""
    pre = "colorbalance=rm=-0.04:bm=0.07:rh=-0.03:bh=0.06" if neutro else ""
    if not lut or not Path(lut).exists():
        return pre or "null"
    return (pre + "," if pre else "") + f"lut3d=file={lut_mezclada(lut, mezcla)}:interp=tetrahedral"


class Cine:
    """Low-key por cuadro sobre un plano de W x H con la cara en (cx, cy) (fracciones del cuadro)."""

    def __init__(self, w, h, cx=0.5, cy=0.36, ventana=0.36, viñeta=0.45, desat=0.35, grano=0.022, gamma=1.0,
                 contraste=1.35, calido=(1.05, 1.0, 0.88), semilla=7, ganancia=1.75, pared=0.6, azul=0.7):
        self.pared, self.azul = pared, azul
        self.ganancia = ganancia
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        # ventana elíptica en la cara (ancha y alta: cara y torso), borde muy suave
        d = np.sqrt(((xx - cx * w) / (0.46 * w)) ** 2 + ((yy - cy * h) / (0.33 * h)) ** 2)
        m = np.clip(1.25 - d, 0, 1) ** 1.6
        self.m = m[:, :, None]
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
        vig = 1 - viñeta * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.4
        self.luz = ((ventana + (self.ganancia - ventana) * m) * vig)[:, :, None].astype(np.float32)
        self.desat = desat
        self.gamma, self.k = gamma, contraste
        self.calido = np.array(calido, np.float32)
        rng = np.random.default_rng(semilla)
        self.granos = [(rng.standard_normal((h, w, 1)) * grano).astype(np.float32) for _ in range(6)]
        self.n = 0

    def __call__(self, img, grano=True):
        x = img.astype(np.float32) / 255
        # la pared blanca de atrás (clara y sin color) se hunde; la piel (media y con color) queda
        mx, mn = x.max(axis=2, keepdims=True), x.min(axis=2, keepdims=True)
        sat = (mx - mn) / (mx + 1e-4)
        claro = np.clip((mx - 0.5) / 0.4, 0, 1) ** 1.5 * np.clip(1 - sat / 0.35, 0, 1)
        x = x * (1 - self.pared * claro)
        # las luces LED azules de la biblioteca (fuera de la cara) también se apagan
        az = np.clip((x[:, :, 2:3] - np.maximum(x[:, :, 0:1], x[:, :, 1:2])) / 0.12, 0, 1) * (1 - self.m)
        x = x * (1 - self.azul * az)
        x = x ** self.gamma
        x = x * self.luz
        lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        lum = lum[:, :, None]
        s = 1 - self.desat * (1 - self.m)                        # el fondo pierde color, la cara no
        x = lum + (x - lum) * s
        # contraste en S alrededor de 0,35 (low-key: el punto medio abajo)
        p = 0.35; x = np.clip(x, 0, 1)
        x = np.where(x < p, p * (x / p) ** self.k, 1 - (1 - p) * ((1 - x) / (1 - p)) ** self.k)
        x = x * (1 + (self.calido - 1) * np.clip(lum * 2, 0, 1))   # luces cálidas
        x = 0.018 + x * 0.98
        if grano:
            x = x + self.granos[self.n % len(self.granos)]; self.n += 1
        return (np.clip(x, 0, 1) * 255).astype(np.uint8)


if __name__ == "__main__":
    import cv2
    src, out = sys.argv[1], sys.argv[2]
    lut = sys.argv[3] if len(sys.argv) > 3 else LUT
    mez = float(sys.argv[4]) if len(sys.argv) > 4 else 0.6
    tmp = Path(out).with_suffix(".tmp.png")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-filter_complex", vf(lut, mez), "-y", str(tmp)],
                   check=True)
    im = cv2.cvtColor(cv2.imread(str(tmp)), cv2.COLOR_BGR2RGB)
    im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_AREA)
    g = Cine(1080, 1920)(im)
    cv2.imwrite(out, cv2.cvtColor(g, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
    tmp.unlink()
    lum = g.mean(axis=2) / 255
    print(f"{out}: cara {lum[470:700, 400:680].mean():.2f}  fondo arriba {lum[0:250].mean():.2f}  "
          f"costados {np.r_[lum[:, :120].ravel(), lum[:, -120:].ravel()].mean():.2f}")
