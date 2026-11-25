#!/usr/bin/env python3
"""Saca de Premiere los mismos cuadros que heras.py --cuadros dejo en salida/ y arma una hoja lado a lado
(arriba el motor de Python, abajo Premiere) para verificar la secuencia editable.

uso: ~/.local/share/demucs-venv/bin/python comparar_premiere.py <carpeta_trabajo> "<secuencia>" [t1,t2,...]
Deja premiere_editable/cuadros_premiere/ y premiere_editable/comparacion.jpg.
"""
import glob, json, os, re, sys, time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from premiere_lote import Conector, texto  # noqa: E402


def main(carpeta, secuencia, tiempos=None):
    T = Path(carpeta).expanduser()
    E = T / ("premiere_editable" + os.environ.get("VERSION", "")); dest = E / "cuadros_premiere"; dest.mkdir(exist_ok=True)
    if tiempos:
        ts = [float(t) for t in tiempos.split(",")]
    else:
        ts = sorted(float(re.search(r"cuadro_([\d.]+)\.jpg", f).group(1)) for f in glob.glob(str(T / "salida" / "cuadro_*.jpg")))
    c = Conector()
    sid = texto(c.js(f"for(var i=0;i<app.project.sequences.numSequences;i++){{var s=app.project.sequences[i]; if(s.name=={json.dumps(secuencia)}) return s.sequenceID;}} return 'NO';"))
    if sid == "NO": sys.exit("no existe la secuencia")
    pares = []
    for t in ts:
        out = dest / f"premiere_{t:06.2f}.jpg"
        if not out.exists():
            # medio cuadro adentro: el motor dibuja el cuadro int(t*30)
            r = c.invoke("export_frame", {"sequenceId": sid, "time": int(t * 30) / 30 + 1 / 60, "outputPath": str(out), "format": "jpg"})
            for _ in range(40):
                if out.exists() and out.stat().st_size > 0: break
                time.sleep(0.5)
            if not out.exists(): print("sin cuadro", t, json.dumps(r)[:200]); continue
        py = T / "salida" / f"cuadro_{t:06.2f}.jpg"
        pares.append((t, py if py.exists() else None, out))
    c.p.kill()
    w, h = 270, 480
    hoja = Image.new("RGB", (w * min(len(pares), 8), (h * 2 + 30) * ((len(pares) + 7) // 8)), (20, 20, 20))
    d = ImageDraw.Draw(hoja)
    for i, (t, py, pr) in enumerate(pares):
        x, y = (i % 8) * w, (i // 8) * (h * 2 + 30)
        d.text((x + 6, y + 6), f"{t:.2f} s  arriba Python / abajo Premiere", fill=(255, 220, 0))
        if py: hoja.paste(Image.open(py).convert("RGB").resize((w, h)), (x, y + 30))
        hoja.paste(Image.open(pr).convert("RGB").resize((w, h)), (x, y + 30 + h))
    hoja.save(E / "comparacion.jpg", quality=85)
    print(E / "comparacion.jpg", len(pares), "cuadros")


if __name__ == "__main__":
    main(*sys.argv[1:4])
