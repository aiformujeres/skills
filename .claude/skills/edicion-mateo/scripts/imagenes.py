#!/usr/bin/env python3
"""Saca las imágenes y clips que pide plan.py (el b-roll del cliente se lee, nunca se toca):
p:ruta -> foto local (Pinterest) en trabajo/ruta, no se saca nada · f:n -> imagenes/f_n.jpg · v:n:x -> imagenes/v_n_x.jpg
(cuadro al x de la duración) · c:n:x -> clips/c_n.mp4 (8 s desde x, apaisado 960x540 a los fps del crudo).
n = fila de BROLL_RAIZ/_indice.csv (config.py; columnas Carpeta, Archivo, Duración (s)). Lo que ya existe no se vuelve a sacar.
~/.local/share/demucs-venv/bin/python imagenes.py"""
import csv, subprocess, sys

from comun import AQUI, BROLL_RAIZ, BROLL_INDICE, FPS_STR

_FILAS = []


def fila(n):
    if not _FILAS:
        assert BROLL_INDICE and BROLL_INDICE.exists(), f"el plan pide b-roll (n={n}) y no está el índice {BROLL_INDICE} (config.BROLL_RAIZ)"
        _FILAS.extend(csv.DictReader(open(BROLL_INDICE, encoding="utf-8-sig")))
    r = _FILAS[n - 1]
    return BROLL_RAIZ / r["Carpeta"] / r["Archivo"], float(r["Duración (s)"] or 0)


def specs():
    import plan as P
    for _, _, cartas in P.JUEGOS:
        for _, _, img in cartas:
            yield from (img if isinstance(img, list) else [img])


def nombre(spec):
    if spec.startswith("p:"):
        return spec[2:]
    t, *r = spec.split(":")
    if t == "v":
        return f"imagenes/v_{r[0]}_{r[1]}.jpg"
    return f"imagenes/f_{r[0]}.jpg" if t == "f" else f"clips/c_{r[0]}.mp4"


def sacar(spec):
    dest = AQUI / nombre(spec)
    if dest.exists():
        return
    assert not spec.startswith("p:"), f"falta la foto {dest}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    import plan as P
    t, *r = spec.split(":")
    n = int(r[0])
    src, dur = fila(n)
    giro = [f"transpose={P.GIRAR[n]}"] if n in P.GIRAR else []
    if t == "f":
        subprocess.run(["sips", "-s", "format", "jpeg", "-Z", "1600", str(src), "--out", str(dest)], check=True,
                       capture_output=True)
    elif t == "v":
        vf = ",".join(giro + ["scale='if(gt(iw,ih),min(1600,iw),-2)':'if(gt(iw,ih),-2,min(1600,ih))'"])
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{float(r[1]) * dur:.2f}", "-i", str(src),
                        "-frames:v", "1", "-vf", vf, "-q:v", "2", str(dest)], check=True)
    else:
        ini = min(float(r[1]) * dur, max(0, dur - 8.2))
        vf = ",".join(giro + ["scale=960:540:force_original_aspect_ratio=increase", "crop=960:540", f"fps={FPS_STR}"])
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{ini:.2f}", "-t", "8.2", "-i", str(src),
                        # intermedio (render.py lo vuelve a codificar): chip -q:v 90 >= x264 crf14 (10/10/26)
                        "-an", "-vf", vf, "-c:v", "h264_videotoolbox", "-q:v", "90", "-pix_fmt", "yuv420p", str(dest)],
                       check=True)
    print("ok", spec, "<-", src.name)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print(__doc__); sys.exit(0)
    import plan as P
    for s in dict.fromkeys(specs()):
        sacar(s)
