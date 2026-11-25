#!/usr/bin/env python3
"""Hojas que mira el juez: nuestra version al lado de los originales del creador.

Uso: $P hojas_juez.py <video_nuestro> <salida_dir> <ref1> [ref2 ...] [--tramo t0,t1]
Deja en <salida_dir>:
  1_nuestro.jpg      un cuadro por segundo de nuestra version (12 columnas)
  2_originales.jpg   una fila por original, 12 cuadros repartidos (mismo tamaño que la 1)
  3_movimiento.jpg   los 3 momentos de mas cambio de la nuestra, cuadro por medio durante ~1 s,
                     y abajo 1 momento de un original: para juzgar fluidez, entradas y animaciones
  4_detalle.jpg      4 cuadros grandes nuestros y 2 de originales: piel, luz, letra, terminacion
  numeros.json       duracion, cortes por minuto, plano mas largo, volumen (LUFS) y brillo medio
Todas las hojas miden menos de 2000 px por lado (limite de imagen de los agentes).
"""
import json, subprocess, sys, tempfile, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 14)
MAXL = 1990


def dur(v):
    return float(json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", v]))["format"]["duration"])


def cuadro(v, t, ancho, td, n):
    """Todo cuadro sale en 9:16 (letterbox negro): un original 16:9 se ve como en el reproductor de Instagram,
    con negro arriba y abajo, y no entero como si fuera vertical (25/10/26, Dollar Dorado: el juez castigaba el negro)."""
    alto = round(ancho * 16 / 9); alto += alto % 2
    p = f"{td}/{n}.jpg"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{max(t, 0):.3f}", "-i", v, "-frames:v", "1",
                    "-vf", f"scale={ancho}:{alto}:force_original_aspect_ratio=decrease,pad={ancho}:{alto}:(ow-iw)/2:(oh-ih)/2:black", p], check=False)
    return Image.open(p).convert("RGB") if Path(p).exists() else None


def rotular(im, txt, color="yellow"):
    d = ImageDraw.Draw(im)
    w = int(d.textlength(txt, font=FONT)) + 6
    d.rectangle([0, 0, w, 17], fill=color)
    d.text((3, 1), txt, fill="black", font=FONT)
    return im


def grilla(ims, cols, fondo="black"):
    ims = [i for i in ims if i is not None]
    if not ims:
        return None
    w, h = ims[0].size
    filas = (len(ims) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * (w + 2), filas * (h + 2)), fondo)
    for k, im in enumerate(ims):
        hoja.paste(im.resize((w, h)), ((k % cols) * (w + 2), (k // cols) * (h + 2)))
    return achicar(hoja)


def achicar(im):
    f = min(1.0, MAXL / max(im.size))
    return im if f == 1.0 else im.resize((int(im.width * f), int(im.height * f)))


def cambios(v, t0, t1):
    """Puntaje de cambio entre cuadros (scdet) para hallar cortes y momentos de mucho movimiento."""
    out = subprocess.run(["ffmpeg", "-nostdin", "-v", "info", "-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", v,
                          "-vf", "scale=270:-2,scdet=threshold=0:sc_pass=0", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    pts = []
    for m in re.finditer(r"lavfi\.scd\.score:\s*([\d.]+),\s*lavfi\.scd\.time:\s*([\d.]+)", out):
        pts.append((float(m.group(2)) + t0, float(m.group(1))))
    return pts


CACHE = Path.home() / ".cache/hojas_juez.json"


def guardado(v, t0, t1):
    """Numeros y cambios de un original ya medido (se repiten entre casos del mismo creador)."""
    st = Path(v).stat()
    k = f"{v}|{st.st_size}|{st.st_mtime:.0f}|{t0:.2f}|{t1:.2f}"
    c = json.load(open(CACHE)) if CACHE.exists() else {}
    if k not in c:
        n, pts = numeros(v, t0, t1)
        c[k] = [n, pts]
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        json.dump(c, open(CACHE, "w"))
    return c[k][0], [tuple(p) for p in c[k][1]]


def numeros(v, t0, t1):
    pts = cambios(v, t0, t1)
    cortes = [t for t, s in pts if s >= 12]
    bordes = [t0] + cortes + [t1]
    plano_max = max(b - a for a, b in zip(bordes, bordes[1:])) if len(bordes) > 1 else t1 - t0
    lufs = None
    e = subprocess.run(["ffmpeg", "-nostdin", "-ss", f"{t0}", "-t", f"{t1 - t0}", "-i", v, "-af", "ebur128",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s*(-?[\d.]+) LUFS", e)
    if m:
        lufs = float(m[-1])
    mov = sum(s for _, s in pts) / max(len(pts), 1)
    # "algo nuevo": picos de cambio de 2 o mas separados 0,3 s (entradas de graficos, textos, cortes)
    picos, ult = 0, -9.0
    for t, s in pts:
        if s >= 2 and t - ult > 0.3:
            picos += 1; ult = t
    return {"duracion_s": round(t1 - t0, 2), "cortes_camara_min": round(len(cortes) / ((t1 - t0) / 60), 1),
            "cambios_min": round(picos / ((t1 - t0) / 60), 1),
            "plano_mas_largo_s": round(plano_max, 2), "lufs": lufs, "movimiento_medio": round(mov, 2)}, pts


def main():
    a = sys.argv[1:]
    tramo = None
    if "--tramo" in a:
        i = a.index("--tramo"); tramo = [float(x) for x in a[i + 1].split(",")]; del a[i:i + 2]
    v, out, refs = a[0], Path(a[1]), a[2:]
    out.mkdir(parents=True, exist_ok=True)
    D = dur(v)
    t0, t1 = (tramo if tramo else (0.0, D))
    t1 = min(t1, D)
    nums, pts = numeros(v, t0, t1)
    ref_nums = {}
    with tempfile.TemporaryDirectory() as td:
        # 1. nuestra version, un cuadro por segundo (si dura mas de 72 s, se espacia para que entren 72)
        paso = max(1.0, (t1 - t0) / 72)
        ts = [t0 + 0.3 + k * paso for k in range(int((t1 - t0) / paso))]
        ims = [rotular(cuadro(v, t, 150, td, f"n{k}"), f"{t:.0f}s") for k, t in enumerate(ts)]
        grilla(ims, 12).save(out / "1_nuestro.jpg", quality=85)
        # 2. originales: 12 cuadros repartidos por original
        filas = []
        for j, r in enumerate(refs):
            dr = dur(r)
            for k in range(12):
                t = dr * (k + 0.5) / 12
                filas.append(rotular(cuadro(r, t, 150, td, f"r{j}_{k}"), f"O{j + 1} {t:.0f}s", "cyan"))
            ref_nums[f"O{j + 1}"] = guardado(r, 0.0, dr)[0]
        if filas:
            grilla(filas, 12).save(out / "2_originales.jpg", quality=85)
        # 3. movimiento: 3 momentos de mas cambio de la nuestra (separados 3 s) y 1 de un original
        orden = sorted(pts, key=lambda p: -p[1])
        elegidos = []
        for t, s in orden:
            if all(abs(t - e) > 3 for e in elegidos) and t0 + 0.5 < t < t1 - 0.6:
                elegidos.append(t)
            if len(elegidos) == 3:
                break
        tiras = []
        fps_paso = 1 / 12  # cuadro por medio a 24 fps
        for k, t in enumerate(sorted(elegidos)):
            for q in range(12):
                tq = t - 0.4 + q * fps_paso
                tiras.append(rotular(cuadro(v, tq, 140, td, f"m{k}_{q}"), f"{tq:.2f}"))
        if refs:
            r = refs[0]; pr = guardado(r, 0.0, dur(r))[1]
            tr = max(pr, key=lambda p: p[1])[0] if pr else dur(r) / 2
            for q in range(12):
                tq = tr - 0.4 + q * fps_paso
                tiras.append(rotular(cuadro(r, tq, 140, td, f"mo_{q}"), f"O1 {tq:.2f}", "cyan"))
        if tiras:
            grilla(tiras, 12).save(out / "3_movimiento.jpg", quality=85)
        # 4. detalle: 4 nuestros grandes y 2 de originales
        det = [rotular(cuadro(v, t0 + (t1 - t0) * f, 480, td, f"d{k}"), f"{t0 + (t1 - t0) * f:.1f}s")
               for k, f in enumerate([0.08, 0.35, 0.62, 0.9])]
        for j, r in enumerate(refs[:2]):
            dr = dur(r)
            det.append(rotular(cuadro(r, dr * 0.4, 480, td, f"dr{j}"), f"O{j + 1}", "cyan"))
        grilla(det, 6).save(out / "4_detalle.jpg", quality=88)
    json.dump({"nuestro": nums, "originales": ref_nums}, open(out / "numeros.json", "w"), indent=1, ensure_ascii=False)
    print(out, "listo")


if __name__ == "__main__":
    main()
