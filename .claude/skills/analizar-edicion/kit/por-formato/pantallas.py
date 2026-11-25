#!/usr/bin/env python3
"""Clasifica cada cuadro (a 4 por segundo) en tipo de pantalla, para comparar el reparto de un render contra los reels.

  plano   fondo de un color liso que ocupa la mayor parte del cuadro (pantalla de color, blanca, lista)
          -> 'blanca' si ese color es claro (luminancia > 0,82), si no 'color'
  imagen  el resto (cámara, b-roll a pantalla completa, pantalla partida)

Uso:  python pantallas.py <video> <salida.json>
Deja por cuadro el tipo, el color de fondo (hex) y la fracción del cuadro que ocupa, más el resumen: % del tiempo por
tipo, cambios de tipo por minuto y duración de cada tramo."""
import json, subprocess, sys
from pathlib import Path

import numpy as np

W, H, FPS = 108, 192, 4


def cuadros(v: Path):
    p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(v), "-vf", f"fps={FPS},scale={W}:{H}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, H, W, 3)


def clasificar(f: np.ndarray):
    q = (f // 16).reshape(-1, 3).astype(np.int32)
    k = q[:, 0] * 256 + q[:, 1] * 16 + q[:, 2]
    vals, cnt = np.unique(k, return_counts=True)
    moda = vals[cnt.argmax()]
    base = np.array([moda // 256, (moda // 16) % 16, moda % 16]) * 16 + 8
    d = np.abs(f.reshape(-1, 3).astype(np.int32) - base).max(1)
    frac = float((d < 22).mean())
    col = f.reshape(-1, 3)[d < 22].mean(0) if frac > 0 else base
    lum = float((0.2126 * col[0] + 0.7152 * col[1] + 0.0722 * col[2]) / 255)
    tipo = "imagen"
    if frac > 0.45:
        tipo = "blanca" if lum > 0.82 else "color"
    return tipo, "#%02x%02x%02x" % tuple(int(x) for x in col), round(frac, 3)


def main():
    v, out = Path(sys.argv[1]), Path(sys.argv[2])
    F = cuadros(v)
    fil = [clasificar(f) for f in F]
    tipos = [t for t, _, _ in fil]
    # suavizado: un cuadro suelto distinto de sus dos vecinos iguales se toma como el de los vecinos
    for i in range(1, len(tipos) - 1):
        if tipos[i - 1] == tipos[i + 1] != tipos[i]:
            tipos[i] = tipos[i - 1]
    tramos = []
    for i, t in enumerate(tipos):
        if not tramos or tramos[-1][0] != t:
            tramos.append([t, i / FPS, (i + 1) / FPS])
        else:
            tramos[-1][2] = (i + 1) / FPS
    dur = len(tipos) / FPS
    pct = {t: round(100 * tipos.count(t) / len(tipos), 1) for t in ("imagen", "color", "blanca")}
    dur_por_tipo = {t: [round(b - a, 2) for x, a, b in tramos if x == t] for t in ("imagen", "color", "blanca")}
    res = {"video": v.name, "dur": dur, "pct": pct, "cambios_por_min": round(60 * (len(tramos) - 1) / dur, 1),
           "mediana_tramo_s": {t: (float(np.median(d)) if d else None) for t, d in dur_por_tipo.items()},
           "max_imagen_s": max(dur_por_tipo["imagen"] or [0]),
           "colores": sorted({c for (t, c, _), tt in zip(fil, tipos) if tt != "imagen"}),
           "tramos": [[t, round(a, 2), round(b, 2)] for t, a, b in tramos],
           "cuadros": [[round(i / FPS, 2), t, c, fr] for i, ((_, c, fr), t) in enumerate(zip(fil, tipos))]}
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"{v.name}: {dur:.1f} s · imagen {pct['imagen']} % · color {pct['color']} % · blanca {pct['blanca']} % · "
          f"{res['cambios_por_min']} cambios/min · tramo mediano {res['mediana_tramo_s']} · imagen máx {res['max_imagen_s']} s")


if __name__ == "__main__":
    main()
