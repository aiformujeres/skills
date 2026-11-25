"""Picos de actividad por escena: cada pico (máximo local de la diferencia entre cuadros, mayor que 3 y que el doble de su
mediana de 1 s) se clasifica como C = corte (a 3 cuadros o menos de un corte), B = destello de brillo o m = movimiento.
uso: python3 picos.py <video.mp4> [--proyecto <dir> | --cortes 0,48,108,...,1506]  (cortes en cuadros a 30 cps; sin
--cortes los lee de <proyecto>/remotion/src/escenas3d/indice.ts; proyecto: --proyecto, la variable PROYECTO o la carpeta actual)
Cómo leerlo: "1,23:14m" = pico a los 1,23 s de fuerza 14, de movimiento. Total/duración = picos/s (Gael 0,40; el 06 aprobado,
1,20 = 60 picos en 50,2 s). Las escenas con muchos m o B por segundo son las que se sienten aceleradas."""
import argparse, os, re, subprocess, sys
from pathlib import Path
import numpy as np


def cortes_de_indice(proy):
    """([0, desde de cada escena desde la 2, TOTAL], números de escena) de <proy>/remotion/src/escenas3d/indice.ts."""
    ind = Path(proy) / "remotion/src/escenas3d/indice.ts"
    if not ind.is_file(): sys.exit(f"no existe {ind}: pasá --proyecto o --cortes")
    txt = ind.read_text()
    defs = [(int(a), int(b)) for a, b in re.findall(r"\{n:\s*(\d+),\s*desde:\s*(\d+),\s*hasta:\s*\d+", txt)]
    total = int(re.search(r"export const TOTAL\s*=\s*(\d+)", txt).group(1))
    return [d for _, d in defs] + [total], [n for n, _ in defs]


ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
ap.add_argument("video")
ap.add_argument("--proyecto", default=None)
ap.add_argument("--cortes", default=None, help="cuadros de los cortes separados por coma; se agregan 0 y el final si faltan")
a_ = ap.parse_args()
f=a_.video; w,h=108,192
raw=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",f"scale={w}:{h}","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
V=np.frombuffer(raw,np.uint8).reshape(-1,h,w).astype(np.float32)
if a_.cortes:
    cuts=sorted(set([0]+[int(x) for x in a_.cortes.split(",") if x.strip()]+[len(V)])); nums=list(range(1,len(cuts)))
else:
    cuts,nums=cortes_de_indice(a_.proyecto or os.environ.get("PROYECTO") or os.getcwd())
br=V.mean(axis=(1,2))
d=np.array([np.abs(V[i]-V[i-1]).mean() for i in range(1,len(V))])
med=np.array([np.median(d[max(0,i-15):i+15]) for i in range(len(d))])
P=[i+1 for i in range(1,len(d)-1) if d[i]>d[i-1] and d[i]>=d[i+1] and d[i]>max(2*med[i],3)]
for c0,c1,n in zip(cuts,cuts[1:],nums):
    ps=[p for p in P if c0<=p<c1]
    desc=[]
    for p in ps:
        k="CORTE" if min(abs(p-c) for c in cuts)<=3 else ("BRILLO" if abs(br[p]-br[p-1])>2.5 else "mov")
        desc.append(f"{p/30:.2f}:{d[p-1]:.0f}{k[0]}")
    print(f"E{n:<2} {(c1-c0)/30:4.1f}s picos {len(ps):2d} ({len(ps)/((c1-c0)/30):.1f}/s): "+" ".join(desc))
print("total", len(P), f"({len(P)/(len(V)/30):.2f} picos/s en {len(V)/30:.1f} s)", "C=corte B=destello de brillo m=movimiento")
