# uso: medir_piel.py <video|carpeta_png> <carpeta_trabajo> [paso] [t1] [vf]
# Cuadro entero (y 15-85 %): Y medio, contraste (desv Y), p5, p95, saturación HSV. Piel SOLO dentro de la cara de Vision
# (centro de la caja): Y, R/B, G/R, tono, saturación.
import sys, subprocess, json, os, glob, numpy as np
from PIL import Image
src, wd = sys.argv[1], sys.argv[2]; paso = float(sys.argv[3]) if len(sys.argv) > 3 else 2
t1 = sys.argv[4] if len(sys.argv) > 4 else None; vf = sys.argv[5] if len(sys.argv) > 5 else ""
cu = os.path.join(wd, "c"); os.makedirs(cu, exist_ok=True)
for f in glob.glob(cu + "/*.jpg"): os.remove(f)
if os.path.isdir(src):
    for i, p in enumerate(sorted(glob.glob(src + "/" + os.environ.get("PAT", "m_*.png")))):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-vf", "scale=360:640,format=yuv420p" + ("," + vf if vf else ""), "-q:v", "2", f"{cu}/{i:04d}.jpg"], check=True)
else:
    subprocess.run(["ffmpeg", "-v", "error", "-i", src] + (["-t", t1] if t1 else []) + ["-vf", f"fps=1/{paso},scale=360:640" + ("," + vf if vf else ""), "-q:v", "2", f"{cu}/%04d.jpg"], check=True)
out = subprocess.run([os.path.expanduser("~/.claude/skills/analizar-edicion/kit/recorte_lote"), cu, wd + "/mk", "rapido"], capture_output=True, text=True).stdout
caras = {}
for l in out.splitlines():
    try: d = json.loads(l); caras[d["img"]] = d["cara"]
    except Exception: pass
F, P = [], []
for p in sorted(glob.glob(cu + "/*.jpg")):
    a = np.asarray(Image.open(p).convert("RGB"), np.float32) / 255; H, W = a.shape[:2]
    c = a[int(H * .15):int(H * .85)]; Y = c @ [.2126, .7152, .0722]
    mx, mn = c.max(-1), c.min(-1); S = (mx - mn) / np.maximum(mx, 1e-6)
    F.append([Y.mean(), Y.std(), np.percentile(Y, 5), np.percentile(Y, 95), S.mean()])
    b = caras.get(os.path.basename(p)[:-4]) or caras.get(os.path.basename(p))
    if b and b[2] * W > 25:
        x, y, w, h = b; r = a[int((y + h * .3) * H):int((y + h * .8) * H), int((x + w * .25) * W):int((x + w * .75) * W)].reshape(-1, 3)
        Yr = r @ [.2126, .7152, .0722]; r = r[(Yr > .12) & (Yr < .92) & (r[:, 0] > r[:, 2])]
        if len(r) > 50:
            R, G, B = r.mean(0); mxr, mnr = r.max(1), r.min(1)
            P.append([(r @ [.2126, .7152, .0722]).mean(), R / B, G / R, np.degrees(np.arctan2(np.sqrt(3) * (G - B), 2 * R - G - B)) % 360, ((mxr - mnr) / mxr).mean()])
F, P = np.array(F).mean(0), np.array(P).mean(0) if P else [np.nan] * 5
print(f"Y={F[0]:.3f} contraste={F[1]:.3f} p5={F[2]:.3f} p95={F[3]:.3f} sat={F[4]:.3f} | piel Y={P[0]:.3f} R/B={P[1]:.2f} G/R={P[2]:.3f} tono={P[3]:.1f} sat={P[4]:.3f}")
