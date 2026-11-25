#!/usr/bin/env python3
"""Tarjeta de control: el render contra los números de los 4 reels de Manuel, ANTES de mostrarlo.
Junta en un script los chequeos que en Barsol y John se hicieron después de que Leandro marcara el problema:
escala del texto, zona segura, texto a destiempo, textos que duran muy poco o entran pegados, reparto de pantallas,
ritmo, recurso repetido, efectos repetidos, nivel de música, contraste y texto sobre la cara.

python control.py <video.mp4> [<mezcla.wav>]  ->  CONTROL.md (y lo imprime)"""
import json, re, subprocess, sys
from pathlib import Path

import cv2
import numpy as np
from PIL import ImageFont

AQUI = Path(__file__).resolve().parent
D = json.load(open(AQUI.parent / "remotion/src/datos.json"))
W = json.load(open(AQUI / "palabras_john_v3.json"))
FPS, DUR = D["fps"], D["n"] / D["fps"]
TTF = {"light": AQUI.parent / "remotion/public/fuentes/SequelSans-LightHead.ttf",
       "semi": AQUI.parent / "remotion/public/fuentes/SequelSans-SemiBoldHead.ttf"}
ZONA = (65, 270, 1015, 1248)
# rangos de los 4 reels (ANALISIS - como edita Casaubon (comunicadores).md)
REF = {"camara": (27, 50), "color": (18, 32), "palabra": (4, 10), "lista": (0, 11), "broll": (7, 27), "split": (4, 5),
       "cambios_min": (14.8, 18.6), "cam_max_s": (6, 11.5), "chica_px": (55, 80), "grande_px": (100, 106),
       "desfase_s": (0.03, 0.22), "musica_lu": (7.7, 14.8), "destellos_min": (6, 12.5)}
filas = []


def fila(nombre, valor, rango, ok, nota=""):
    filas.append((nombre, valor, rango, "✅" if ok else "❌", nota))


def en(x, r, tol=0.0):
    return r[0] - tol <= x <= r[1] + tol


# ---------------------------------------------------------------- reparto y ritmo
rep = {}
for p in D["pantallas"]:
    rep[p["tipo"]] = rep.get(p["tipo"], 0) + p["t1"] - p["t0"]
for k in ("camara", "color", "palabra", "lista", "broll", "split"):
    v = 100 * rep.get(k, 0) / DUR
    fila(f"% {k}", f"{v:.0f} %", f"{REF[k][0]}-{REF[k][1]} %", en(v, REF[k], 4))
cm = 60 * (len(D["pantallas"]) - 1) / DUR
fila("cambios de pantalla/min", f"{cm:.1f}", "14,8-18,6", en(cm, REF["cambios_min"], 1.5), "anuncio de 50 s: un poco más denso es aceptable")
cmax = max(p["t1"] - p["t0"] for p in D["pantallas"] if p["tipo"] == "camara")
fila("cámara más larga sin cambio", f"{cmax:.1f} s", "6-11,5 s", en(cmax, REF["cam_max_s"], 0.3))
dm = 60 * len(D["destellos"]) / DUR
fila("destellos/min", f"{dm:.1f}", "6-12,5", en(dm, REF["destellos_min"]))
seguidas = [(a["tipo"]) for a, b in zip(D["pantallas"], D["pantallas"][1:]) if a["tipo"] == b["tipo"] and a["tipo"] != "palabra"]
fila("misma pantalla dos veces seguidas", str(len(seguidas)), "0", not seguidas)

# ---------------------------------------------------------------- texto: tamaño, zona segura, tiempos
def caja(l, y, align="center", x=540):
    f = ImageFont.truetype(str(TTF[l["peso"]]), l["px"])
    w = f.getlength(l["txt"]) + l["track"] * l["px"] * (len(l["txt"]) - 1)
    x0 = x - w / 2 if align == "center" else x
    return (x0, y - 0.714 * l["px"], x0 + w, y + 0.2 * l["px"])


def bases(ls, zona):  # misma cuenta que Manu.tsx
    ys = [0.0]
    for i in range(1, len(ls)):
        a, b = ls[i - 1], ls[i]
        extra = 8 if b["peso"] == "semi" else 4 if a["peso"] == "semi" else 14
        ys.append(ys[-1] + 0.72 * b["px"] + extra)
    alto = ys[-1] + 0.72 * ls[0]["px"]
    ult = ls[-1]
    if zona == "cam":
        ancla = 1186 if ult["peso"] == "semi" else 1200
    elif zona == "titulo":
        ancla = 500
    elif zona == "arriba":
        return [y + 440 for y in ys]
    elif zona == "franja":
        ancla = 692 + alto / 2
    else:
        ancla = 960 + alto / 2
    return [y + ancla - ys[-1] for y in ys]


CONECT = {"y", "de", "en", "que", "a", "e", "con", "el", "la", "los", "una", "un", "tu", "tus", "si", "es", "como", "lo"}


def palabra_de(l):
    """Tiempo de la primera palabra de la línea (la ocurrencia más cercana) y si es un conector."""
    norm = lambda x: re.sub(r"[^\wáéíóúñ%]", "", x.lower())
    prim = norm(l["txt"].split()[0])
    c = [w["t"] for w in W if norm(w["w"]) == prim]
    if not c:
        return None, False
    return min(c, key=lambda t: abs(t - l["t"])), prim in CONECT


fuera, antes, tarde, cortos, pegados, chicas, grandes = [], [], [], [], [], [], []
cta = None
for p in D["pantallas"]:
    for b in p.get("bloques", []):
        ls = b["lineas"] + ([{"txt": b["cta"]["txt"], "peso": "semi", "px": b["cta"]["px"], "track": -0.05, "t": b["cta"]["t"]}]
                           if isinstance(b.get("cta"), dict) else [])
        if b.get("cta") == "sigue" and cta:
            ls = b["lineas"] + [cta]
        if isinstance(b.get("cta"), dict):
            cta = ls[-1]
        ys = bases(ls, b["zona"])
        for l, y in zip(ls, ys):
            x0, y0, x1, y1 = caja(l, y)
            if x0 < ZONA[0] or x1 > ZONA[2] or y0 < ZONA[1] or y1 > ZONA[3]:
                fuera.append(f'{l["txt"]} ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f})')
        for l in b["lineas"]:
            (chicas if l["peso"] == "light" else grandes).append(l["px"])
            tw, conector = palabra_de(l)
            if tw is not None:
                d = l["t"] - tw
                if d < -0.01:
                    antes.append(f'{l["txt"]} {d:+.2f} s')
                if d > 0.45 and not conector:
                    tarde.append(f'{l["txt"]} {d:+.2f} s')
            vis = b["t1"] - l["t"]
            if vis < 0.4:
                cortos.append(f'{l["txt"]} {vis:.2f} s')
        ts = sorted(l["t"] for l in b["lineas"])
        pegados += [f'{b["lineas"][0]["txt"]}… {bb - aa:.2f} s' for aa, bb in zip(ts, ts[1:]) if bb - aa < 0.15]
    for it in p.get("items", []):
        ys = bases(it["lineas"], "titulo")
        for l, y in zip(it["lineas"], ys):
            x0, y0, x1, y1 = caja(l, y + 10, "left", 345)
            if x1 > ZONA[2] or y0 < ZONA[1]:
                fuera.append(l["txt"])
fila("texto fuera de la zona segura", str(len(fuera)), "0", not fuera, "; ".join(fuera[:4]))
fila("texto antes de que lo diga", str(len(antes)), "0", not antes, "; ".join(antes[:4]))
fila("texto más de 0,45 s tarde", str(len(tarde)), "0", not tarde, "; ".join(tarde[:4]))
fila("línea visible menos de 0,4 s", str(len(cortos)), "0", not cortos, "; ".join(cortos[:4]))
fila("líneas que entran a menos de 0,15 s", str(len(pegados)), "0-2", len(pegados) <= 2, "; ".join(pegados[:3]))
fila("letra chica (mediana)", f"{np.median(chicas):.0f} px", "55-80", en(np.median(chicas), REF["chica_px"]))
fila("letra grande (mediana)", f"{np.median(grandes):.0f} px", "100-106", en(np.median(grandes), REF["grande_px"], 4))
fila("letra mínima", f"{min(chicas + grandes)} px", ">= 40", min(chicas + grandes) >= 40)

# ---------------------------------------------------------------- efectos de sonido
sf_ = [e["f"] for e in sorted(D["sfx"], key=lambda e: e["t"])]
rep_sfx = max(sf_.count(x) for x in set(sf_))
seg = sum(1 for a, b in zip(sf_, sf_[1:]) if a == b)
fila("efectos (total / más repetido / iguales seguidos)", f"{len(sf_)} / {rep_sfx} / {seg}", "pocos / <=3 / 0",
     len(sf_) <= 12 and rep_sfx <= 3 and seg == 0, "Manuel casi no usa efectos")

# ---------------------------------------------------------------- video: cara y contraste
if len(sys.argv) > 1:
    v = sys.argv[1]
    cap = cv2.VideoCapture(v)
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    tapa, bajos, n_chk = [], [], 0
    for p in D["pantallas"]:
        for b in p.get("bloques", []):
            ult = max(l["t"] for l in b["lineas"])
            dest = [d["t"] for d in D["destellos"]]
            tm = min(b["t1"] - 0.2, ult + 0.3)  # con todo el texto adentro y lejos del destello del corte
            if any(abs(tm - d) < 0.12 for d in dest):
                tm -= 0.15
            fr = int(tm * FPS)
            cap.set(cv2.CAP_PROP_POS_FRAMES, fr)
            ok, img = cap.read()
            if not ok:
                continue
            n_chk += 1
            ls = b["lineas"]
            ys = bases(ls if not b.get("cta") else ls + [{"peso": "semi", "px": 118}], b["zona"])[:len(ls)]
            if p["tipo"] in ("camara", "split"):
                g = cv2.cvtColor(cv2.resize(img, (270, 480)), cv2.COLOR_BGR2GRAY)
                r = casc.detectMultiScale(g, 1.1, 5, minSize=(30, 30))
                if len(r):
                    x, y, w, h = max(r, key=lambda q: q[2] * q[3])
                    cara0, barbilla = y * 4 + 0.35 * h * 4, (y + h) * 4  # de los ojos al mentón
                    top = min(y_ - 0.714 * l["px"] for l, y_ in zip(ls, ys))
                    fondo = max(y_ + 0.2 * l["px"] for l, y_ in zip(ls, ys))
                    if top < barbilla - 10 and fondo > cara0:
                        tapa.append(f'{ls[0]["txt"]} (texto {top:.0f}-{fondo:.0f}, cara {cara0:.0f}-{barbilla})')
            for l, y in zip(ls, ys):
                x0, y0, x1, y1 = [int(c) for c in caja(l, y)]
                reg = img[max(0, y0):y1, max(0, x0):x1].reshape(-1, 3).astype(float)
                if len(reg) < 50:
                    continue
                lum = reg @ np.array([0.0722, 0.7152, 0.2126])
                txt_l, fondo_l = np.percentile(lum, 97), np.percentile(lum, 20)
                if fondo_l > np.percentile(lum, 50) * 0.9:  # texto oscuro sobre claro
                    txt_l, fondo_l = np.percentile(lum, 3), np.percentile(lum, 80)
                a_, b_ = sorted([txt_l / 255, fondo_l / 255])
                cr = (b_ + 0.05) / (a_ + 0.05)
                if cr < 3:
                    bajos.append(f'{l["txt"]} {cr:.1f}')
    fila("texto sobre la cara (boca/mentón)", str(len(tapa)), "0", not tapa, "; ".join(tapa[:3]))
    fila("contraste del texto (< 3:1)", f"{len(bajos)} de {n_chk} bloques", "0", not bajos, "; ".join(bajos[:4]))
if len(sys.argv) > 2:
    def lufs_(p, extra=""):
        r = subprocess.run(["ffmpeg", "-nostdin", "-i", p] + (["-ss", extra] if extra else []) + ["-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True)
        return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])
    lf = lufs_(sys.argv[2])
    fila("volumen final", f"{lf:.1f} LUFS", "-14", abs(lf + 14) < 0.6)

out = ["# Tarjeta de control", "", f"Render contra los 4 reels de Manuel. {sum(f[3] == '✅' for f in filas)} de {len(filas)} en rango.", "",
       "| Chequeo | Nuestro | Manuel / regla | | Nota |", "|---|---|---|---|---|"]
out += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in filas]
(AQUI.parent / "CONTROL.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
