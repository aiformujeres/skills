#!/usr/bin/env python3
"""Control visual de la base: 12 cuadros alrededor de 2 cortes (3 antes y 3 después de cada uno) con la máscara
superpuesta (fondo teñido de rojo con la máscara invertida, Persona intacto). Elige los 2 cortes donde más cambia la
silueta (menor IoU entre el último cuadro de una pieza y el primero de la siguiente): ahí se vería un fantasma si el
suavizado mezclara piezas. Arma un mp4 corto a 24 cps y lo pasa por tira.py del kit.
Uso: python control.py  -> control/hoja_cortes.jpg (+ control/cortes.mp4)"""
import json, subprocess
from pathlib import Path
import numpy as np, cv2

BASE = Path(__file__).resolve().parent.parent
K = Path.home() / ".claude/skills/analizar-edicion/kit"
CTL = BASE / "control"
CTL.mkdir(exist_ok=True)
TI = json.load(open(BASE / "tiempos.json"))
pz = TI["piezas"]


def masc(n, d="mascaras"):
    return cv2.imread(str(BASE / d / f"{n:04d}.png"), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255


iou = []
for a, b in zip(pz[:-1], pz[1:]):
    m0, m1 = masc(a["cuadro_fin"]) > 0.5, masc(b["cuadro_inicio"]) > 0.5
    iou.append((float((m0 & m1).sum() / (m0 | m1).sum()), b["cuadro_inicio"], b["pieza"]))
iou.sort()
elegidos = sorted(iou[:2], key=lambda x: x[1])
print("cortes elegidos (IoU, primer cuadro de la pieza nueva, pieza):", elegidos)
cuadros = [n for _, c, _ in elegidos for n in range(c - 3, c + 3)]
font = cv2.FONT_HERSHEY_SIMPLEX
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1620",
                        "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                        str(CTL / "cortes.mp4")], stdin=subprocess.PIPE)
for n in cuadros:
    f = cv2.imread(str(BASE / "cuadros" / f"{n:04d}.jpg")).astype(np.float32)
    a = masc(n)[..., None]
    o = f * a + (f * 0.35 + np.array([0, 0, 200], np.float32) * 0.65) * (1 - a)
    o = np.clip(o, 0, 255).astype(np.uint8)
    c = TI["cuadros"][n - 1]
    cv2.putText(o, f"{n:04d} p{c['pieza']}", (30, 1580), font, 2.2, (255, 255, 255), 6, cv2.LINE_AA)
    enc.stdin.write(o.tobytes())
enc.stdin.close(); enc.wait()
subprocess.run([str(Path.home() / ".local/share/demucs-venv/bin/python"), str(K / "tira.py"), str(CTL / "cortes.mp4"), "0",
                str(len(cuadros) / 24), str(CTL / "hoja_cortes.jpg"), "1", "360"], check=True)
