#!/usr/bin/env python3
"""¿Por qué la v2 se siente sobrecargada y no fluida? Medidas de fluidez en John (primeros 21 s de cada video) y en la v2.

1. Cámara: flujo óptico entre cuadros -> zoom (divergencia) y paneo por cuadro. Cuántas veces por segundo se da vuelta
   el sentido del movimiento, y si el movimiento sigue en el mismo sentido a través del corte.
2. Color: salto de color medio (Lab) entre el último cuadro de un plano y el primero del siguiente.
3. Atención: en cuántos grupos separados está el texto a la vez (cajas a menos de 80 px = mismo grupo) y cuánto viaja el
   centro de atención (px por segundo) de un grupo al siguiente.
4. Cortes cargados: cuántas cosas nuevas caen en el mismo cuadro del corte (texto nuevo + destello + cambio de mundo).
Deja fluidez.txt."""
import json, statistics as st, subprocess
from pathlib import Path

import cv2
import numpy as np

JOHN = Path.home() / "Downloads/Johnbucog - analisis edicion 2026-09-29"
NOS = Path(__file__).resolve().parent
VIDEOS = [(p.stem, p, JOHN / "_analisis/medidas" / p.stem) for p in sorted((JOHN / "videos").glob("*.mp4"))]
VIDEOS += [("NUESTRO_v2", NOS / "videos/nuestro_v2.mp4", NOS / "_analisis/medidas/nuestro_v2"),
           ("NUESTRO_v3", NOS / "videos/nuestro_v3.mp4", NOS / "_analisis/medidas/nuestro_v3")]
DUR = 21.0
W, H = 216, 384


def cuadros(v, horizontal):
    w, h = (288, 216) if horizontal else (W, H)
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-t", str(DUR), "-i", str(v), "-vf", f"scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)


def lab_medio(im):
    return cv2.cvtColor(im, cv2.COLOR_BGR2LAB).reshape(-1, 3).mean(0)


out = []
for nombre, v, med in VIDEOS:
    m = json.load(open(med / "medidas.json"))
    fps = m["fps"]; horiz = m["w"] > m["h"]
    cortes = sorted(c["t"] for c in m["imagen"]["cortes"] if c.get("score", 0) >= 8 and c["t"] < DUR)
    cortes_f = {int(round(c * fps)) for c in cortes}
    prev_g, zoom, pan, labs = None, [], [], []
    for i, fr in enumerate(cuadros(v, horiz)):
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        labs.append(lab_medio(fr))
        if prev_g is not None:
            f = cv2.calcOpticalFlowFarneback(prev_g, g, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            hh, ww = g.shape
            ys, xs = np.mgrid[0:hh, 0:ww]
            rx, ry = xs - ww / 2, ys - hh / 2
            r2 = rx ** 2 + ry ** 2 + 1e-6
            zoom.append(float(np.median((f[..., 0] * rx + f[..., 1] * ry) / r2)) * 100)   # % por cuadro (+ acerca)
            pan.append(float(np.median(f[..., 0])))
        prev_g = g
    n = len(zoom)
    zoom, pan = np.array(zoom), np.array(pan)
    # vueltas de sentido dentro de un plano (ignorando movimientos muy chicos y los cuadros de corte)
    def vueltas(x, umbral):
        s = np.sign(np.where(np.abs(x) > umbral, x, 0)); k = 0; ult = 0
        for i, v_ in enumerate(s):
            if i in cortes_f or (i + 1) in cortes_f:
                ult = 0; continue
            if v_ != 0:
                if ult != 0 and v_ != ult:
                    k += 1
                ult = v_
        return k / (n / fps)
    vz, vp = vueltas(zoom, 0.05), vueltas(pan, 0.15)
    # continuidad a través del corte: mismo sentido de zoom 3 cuadros antes y 3 después
    cont, tot = 0, 0
    for c in cortes_f:
        if 4 <= c < n - 4:
            a, b = zoom[c - 4:c - 1].mean(), zoom[c + 1:c + 4].mean()
            if abs(a) > 0.03 and abs(b) > 0.03:
                tot += 1; cont += int(np.sign(a) == np.sign(b))
    # salto de color en el corte
    saltos = [float(np.linalg.norm(labs[c + 1] - labs[c - 2])) for c in cortes_f if 2 <= c < len(labs) - 1]
    # atención: grupos de texto
    tx = [t for t in json.load(open(med / "textos.json")) if t["t_in"] < DUR and t["alto_px"] > 40]
    esc = 1080 / m["w"]
    grupos_t, centros = [], []
    for k in range(int(DUR / 0.25)):
        s = k * 0.25
        cajas = [[c * esc for c in t["caja"]] for t in tx if t["t_in"] <= s < t["t_out"]]
        # agrupar cajas que se tocan o están a < 80 px
        grupos = []
        for b in cajas:
            for gr in grupos:
                if any(max(b[0] - o[2], o[0] - b[2], b[1] - o[3], o[1] - b[3]) < 80 for o in gr):
                    gr.append(b); break
            else:
                grupos.append([b])
        grupos_t.append(len(grupos))
        if grupos:
            cx = np.mean([(b[0] + b[2]) / 2 for gr in grupos for b in gr]); cy = np.mean([(b[1] + b[3]) / 2 for gr in grupos for b in gr])
            centros.append((s, cx, cy))
    viaje = [np.hypot(b[1] - a[1], b[2] - a[2]) / (b[0] - a[0]) for a, b in zip(centros, centros[1:]) if b[0] - a[0] <= 0.3]
    con_texto = [g for g in grupos_t if g > 0]
    out.append((nombre[:20], fps, len(cortes) / DUR * 60, vz, vp, 100 * cont / max(1, tot), tot,
                st.median(saltos) if saltos else 0, st.mean(con_texto) if con_texto else 0,
                100 * sum(1 for g in con_texto if g >= 3) / max(1, len(con_texto)), st.median(viaje) if viaje else 0,
                float(np.mean(np.abs(zoom))), float(np.mean(np.abs(pan)))))

cab = ["video", "cps", "cortes/min", "vueltas zoom/s", "vueltas paneo/s", "% cortes que siguen el sentido", "(n)",
       "salto de color en el corte", "grupos de texto a la vez", "% del tiempo con 3+ grupos", "viaje de la atención px/s",
       "zoom medio %/cuadro", "paneo medio px/cuadro"]
with open(NOS / "fluidez.txt", "w") as f:
    f.write(" | ".join(cab) + "\n")
    for r in out:
        f.write(" | ".join(f"{x:.2f}" if isinstance(x, float) else str(x) for x in r) + "\n")
print(open(NOS / "fluidez.txt").read())
