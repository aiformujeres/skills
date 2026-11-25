#!/usr/bin/env python3
"""Recorte de la persona para el título detrás de la cabeza (titulo3d) de edicion-yt-casaubon.
uso: ~/.local/share/demucs-venv/bin/python persona.py <T> <t0> <t1>      (segundos de SALIDA, de tmp/cortado.mp4)
Saca los cuadros t0-t1 (con 0,3 s de aire a cada lado) de tmp/cortado.mp4, recorta a Manu con Vision
(analizar-edicion/kit/recorte_lote, "preciso", local y gratis) y deja en proyecto/public/media/persona/:
  <cuadro 5 cifras>.webp  (RGBA, recortado a la caja que cubre a la persona en todos los cuadros)
  persona.json            {"caja": [x0, y0, x1, y1] en 1920x1080, "desde": cuadro, "hasta": cuadro}
plan.py lo lee y lo pone en el recurso titulo3d; Estilo.tsx dibuja el <Img> encima del título y dentro del mismo
contenedor con zoom que la cámara (por eso el título no tiene que llevar zoom distinto).
Volver a correrlo si cambia el corte. Tarda ~10 s para 3 s de video.
"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
from PIL import Image

KIT = Path.home() / ".claude/skills/analizar-edicion/kit"
FPS = 30


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    T, t0, t1 = Path(sys.argv[1]).resolve(), float(sys.argv[2]), float(sys.argv[3])
    desde, hasta = max(0, round(t0 * FPS) - 9), round(t1 * FPS) + 9
    sal = T / "proyecto/public/media/persona"
    if sal.exists():
        shutil.rmtree(sal)
    sal.mkdir(parents=True)
    tmp = Path(tempfile.mkdtemp(prefix="persona-"))
    try:
        cu, ma = tmp / "cuadros", tmp / "mascaras"
        cu.mkdir(), ma.mkdir()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(T / "tmp/cortado.mp4"), "-vf",
                        f"select=between(n\\,{desde}\\,{hasta})", "-fps_mode", "passthrough", "-start_number", str(desde),
                        "-q:v", "2", str(cu / "%05d.jpg")], check=True)
        subprocess.run([str(KIT / "recorte_lote"), str(cu), str(ma), "preciso"], check=True,
                       stdout=subprocess.DEVNULL)
        nums = sorted(int(p.stem) for p in ma.glob("*.png"))
        if not nums:
            sys.exit("Vision no encontró a la persona")
        # caja común: lo que ocupa la persona en algún cuadro (con 12 px de aire), hasta el borde de abajo
        cajas = []
        for n in nums:
            m = np.array(Image.open(ma / f"{n:05d}.png").convert("L")) > 127
            ys, xs = np.nonzero(m)
            if len(xs):
                cajas.append((xs.min(), ys.min(), xs.max(), ys.max()))
        a = np.array(cajas)
        W, H = Image.open(cu / f"{nums[0]:05d}.jpg").size
        caja = [max(0, int(a[:, 0].min()) - 12), max(0, int(a[:, 1].min()) - 12),
                min(W, int(a[:, 2].max()) + 12), H]
        for n in nums:
            img = Image.open(cu / f"{n:05d}.jpg").convert("RGB")
            m = Image.open(ma / f"{n:05d}.png").convert("L").resize(img.size)
            img.putalpha(m)
            img.crop(caja).save(sal / f"{n:05d}.webp", quality=90, method=4)
        json.dump({"caja": caja, "desde": nums[0], "hasta": nums[-1]}, open(sal / "persona.json", "w"))
        print(f"persona: cuadros {nums[0]}-{nums[-1]}, caja {caja} -> {sal}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
