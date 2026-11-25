"""Control: la boca del render contra la del crudo (Vision, labios internos / alto de cara, con boca.swift del kit de
analizar-edicion). La cara es la del crudo, así que tiene que dar r 0,95 o más (el 06 v7/v8: 0,959); menos es que algún
cuadro quedó corrido o que la IA tapó la boca. Saltea los cuadros sin cara.
source "$T/config.sh" && python boca.py [video, por defecto trabajo/video.mp4]"""
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from comun import T, N, PUBLIC

BOCA = os.path.expanduser("~/.claude/skills/analizar-edicion/kit/control-pruebas/boca.swift")
video = sys.argv[1] if len(sys.argv) > 1 else str(T / "trabajo/video.mp4")

def medir(carpeta):
    o = subprocess.run(["swift", BOCA, carpeta], capture_output=True, text=True, check=True).stdout.split("\n")
    v = {int(a): float(b) for a, b in (l.split()[:2] for l in o if l.strip())}
    return np.array([v.get(i, -1) for i in range(N)])

with tempfile.TemporaryDirectory() as d:
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", video, "-frames:v", str(N), "-q:v", "3", f"{d}/%04d.jpg"], check=True)
    fin = medir(d)
crudo = medir(str(PUBLIC / "nat"))
ok = (fin >= 0) & (crudo >= 0)
r = np.corrcoef(fin[ok], crudo[ok])[0, 1]
print(f"boca render contra crudo: r {r:.3f} en {ok.sum()} de {N} cuadros", "OK" if r >= 0.95 else "BAJA: buscar el cuadro corrido")
