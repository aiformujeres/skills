#!/usr/bin/env python3
"""Prepara el crudo para camara.py (una vez por crudo y por corte):
  1. HDR: si el crudo es HLG/PQ, lo pasa a SDR bt709 con VideoToolbox (comun.sdr de analizar-edicion/base) en
     tmp/crudo_sdr.mov; camara.py lo usa solo. Si es SDR no toca nada.
  2. tmp/pts_crudo.txt: el pts de cada cuadro (camara.py busca los cuadros por tiempo real, no por índice).
  3. tmp/repetidos.json: índices de cuadros repetidos (misma medida que kit/crudo.py: diferencia media en gris a 160 px
     de ancho contra el anterior < 0,15); camara.py los reemplaza por la mezcla del anterior y el siguiente.
  4. tmp/caras.json: cara por pieza de tmp/piezas.json (Haar frontal, 3 cuadros por segundo a 540x960, mediana), en px
     del vertical 1080x1920: [{"desde" (s del crudo), cx, cy, h, n, de}]. plan.partir_caras parte una pieza en dos
     encuadres en ese segundo del crudo (si la persona se corre adentro de una toma). Es caras.py de Matt D'Avella.
uso: ~/.local/share/demucs-venv/bin/python crudo.py <proyecto> [--rehacer]   (sin --rehacer, salta lo que ya está)
"""
import json, subprocess, sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import plan as PL  # noqa: E402

KIT = Path.home() / ".claude/skills/analizar-edicion/kit"
BASE = Path.home() / ".claude/skills/analizar-edicion/base"

P = PL.proyecto()
PLN = PL.cargar(P)
TMP = P / "tmp"
TMP.mkdir(exist_ok=True)
REHACER = "--rehacer" in sys.argv
if not PLN["_crudo"] or not PLN["_crudo"].exists():
    sys.exit(f"plan.json: no está el crudo {PLN.get('crudo')}")

# 1) HDR -> SDR
sys.path.insert(0, str(BASE))
import comun  # noqa: E402
d = comun.info(PLN["_crudo"])
print(f"crudo: {d.get('color_transfer')} {d.get('pix_fmt')} rot {d.get('rotation')}")
if d["hdr"]:
    comun.sdr(PLN["_crudo"], TMP / "crudo_sdr.mov")
    print("  AVISAR a Leandro: el crudo vino en HDR (pasado a SDR en tmp/crudo_sdr.mov)")
V = PL.crudo_video(PLN)

# 2) pts por cuadro
f_pts = TMP / "pts_crudo.txt"
if REHACER or not f_pts.exists():
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time",
                        "-of", "csv=p=0", str(V)], capture_output=True, text=True, check=True).stdout
    pts = [l.strip().strip(",") for l in r.splitlines() if l.strip().strip(",") not in ("", "N/A")]
    f_pts.write_text("\n".join(pts) + "\n")
    print(f"pts_crudo.txt: {len(pts)} cuadros")

# 3) cuadros repetidos
f_rep = TMP / "repetidos.json"
if REHACER or not f_rep.exists():
    import importlib.util
    _sp = importlib.util.spec_from_file_location("kit_crudo", KIT / "crudo.py")   # kit/crudo.py: probe(), cuadros(), UMBRAL
    KC = importlib.util.module_from_spec(_sp)
    _sp.loader.exec_module(KC)
    W0, H0, _, _ = KC.probe(V)
    w1 = 160
    h1 = int(round(H0 * w1 / W0 / 2)) * 2
    dif, prev = [], None
    for g in KC.cuadros(V, f"scale={w1}:{h1}", w1, h1):
        x = g.astype(np.float32)
        dif.append(999.0 if prev is None else float(np.abs(x - prev).mean()))
        prev = x
    rep = [i for i, v in enumerate(dif) if v < KC.UMBRAL]
    f_rep.write_text(json.dumps(rep))
    print(f"repetidos.json: {len(rep)} de {len(dif)} ({100 * len(rep) / max(1, len(dif)):.1f} %)")

# 4) caras por pieza
f_car = TMP / "caras.json"
if REHACER or not f_car.exists():
    import cv2
    if not (TMP / "piezas.json").exists():
        sys.exit("falta tmp/piezas.json: correr corte.py antes")
    W, H = 540, 960
    cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    piezas = json.loads((TMP / "piezas.json").read_text())
    tramos = []
    for lp, a, b in piezas:
        cs = [a] + [c for c in PLN["partir_caras"] if a < c < b] + [b]
        tramos += [(lp + (c0 - a), c0, c1) for c0, c1 in zip(cs, cs[1:])]
    out = []
    for lp, a, b in tramos:
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{a:.3f}", "-i", str(V), "-t", f"{b - a:.3f}",
                            "-vf", f"fps=3,scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
        fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W)
        cs = []
        for g in fr:
            dd = cas.detectMultiScale(g, 1.1, 5, minSize=(50, 50))
            if len(dd):
                x, y, w, h = max(dd, key=lambda q: q[2] * q[3])
                cs.append((x + w / 2, y + h / 2, h))
        if cs:
            m = np.median(np.array(cs), axis=0) * 2
            out.append({"desde": a, "cx": round(float(m[0]), 1), "cy": round(float(m[1]), 1), "h": round(float(m[2]), 1),
                        "n": len(cs), "de": len(fr)})
        else:
            out.append({"desde": a, "cx": None, "cy": None, "h": None, "n": 0, "de": len(fr)})
        print(f"  {lp:6.2f} {a:7.2f}-{b:7.2f} cara {out[-1]['h']} ({out[-1]['n']}/{out[-1]['de']})")
    f_car.write_text(json.dumps(out))
    sin = sum(1 for c in out if not c["h"])
    print(f"caras.json: {len(out)} tramos" + (f", {sin} SIN CARA (usan el encuadre anterior)" if sin else ""))
print("listo: tmp/pts_crudo.txt, tmp/repetidos.json, tmp/caras.json")
