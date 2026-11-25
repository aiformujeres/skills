"""Hoja de cortes: una fila por corte con los cuadros -4, -2, -1, 0, +1, +2, +4 alrededor (la línea verde marca el cuadro
del corte), para ver de un vistazo si el paso entre escenas es continuo o salta.
uso: python3 cortes.py <video.mp4> <salida.jpg> [108,212,...] [--proyecto <dir>]  (sin la lista, todos los cortes de
<proyecto>/remotion/src/escenas3d/indice.ts; proyecto: --proyecto, la variable PROYECTO o la carpeta actual)
Cómo leerlo: en cada fila, los 7 cuadros tienen que verse como un solo movimiento; un cuadro de otra escena o un salto
brusco entre -1 y 0 es un corte mal resuelto. Con muchos cortes, pasar la lista en dos tandas (hojas más legibles)."""
import argparse, os, re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw


def cortes_de_indice(proy):
    """cuadros de los cortes (desde de cada escena desde la 2) de <proy>/remotion/src/escenas3d/indice.ts."""
    ind = Path(proy) / "remotion/src/escenas3d/indice.ts"
    if not ind.is_file(): sys.exit(f"no existe {ind}: pasá --proyecto o la lista de cortes")
    return [int(d) for d in re.findall(r"\{n:\s*\d+,\s*desde:\s*(\d+),\s*hasta:\s*\d+", ind.read_text())][1:]


ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
ap.add_argument("video"); ap.add_argument("salida")
ap.add_argument("cortes", nargs="?", default=None, help="cuadros de los cortes separados por coma")
ap.add_argument("--proyecto", default=None)
a_ = ap.parse_args()
src, out = a_.video, a_.salida
cuts = [int(x) for x in a_.cortes.split(",")] if a_.cortes else cortes_de_indice(a_.proyecto or os.environ.get("PROYECTO") or os.getcwd())
offs = [-4,-2,-1,0,1,2,4]
w,h = 120, 213
raw = subprocess.run(["ffmpeg","-v","error","-i",src,"-vf",f"scale={w}:{h}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
A = np.frombuffer(raw,np.uint8).reshape(-1,h,w,3)
rows=[np.concatenate([A[min(max(c+o,0),len(A)-1)] for o in offs],axis=1) for c in cuts]
im = Image.fromarray(np.concatenate(rows,axis=0)); d = ImageDraw.Draw(im)
for i,c in enumerate(cuts):
    d.text((2,i*h+2), f"{c}", fill=(0,255,0)); d.line([(3*w,i*h),(3*w,(i+1)*h)], fill=(0,255,0))
im.save(out, quality=80); print(out, im.size, len(cuts), "cortes")
