#!/usr/bin/env python3
"""Máscaras de Persona para la base 24 cps (correcciones 03/10, sección 3).

Entrada: _vision_sin_suavizar/NNNN.png (recorte_lote ... preciso, Vision de Apple, ya a 1080x1620), caras_vision.jsonl
y _vision_sin_suavizar/primer_plano/NNNN.png (primer_plano.swift: persona + objetos al frente, todos los cuadros).
0. Micrófono: la máscara de persona deja el micrófono y su brazo como agujero en el pecho (al teñir el fondo se teñían;
   sobre otro fondo quedaba un hueco). Cámara y micrófono están quietos todo el crudo: se arma UNA máscara fija del
   micrófono (percentil 75 de "primer plano - persona" en 61 cuadros, solo la mancha grande de la mitad de abajo) y cada
   cuadro usa max(persona, micrófono). Entre el borde del micrófono y la remera quedaba una rayita sin máscara (se
   teñía): cerca del micrófono (zona de 25 px) se hace un cierre morfológico de 31 px, con los bordes derecho y de abajo
   contados como Persona (la remera llega al borde). El micrófono está todo delante de la remera: el cierre solo rellena
   remera. Queda en microfono.png por si un estilo lo quiere sacar.
0b. Manos movidas: la máscara de persona pierde a veces la mano con desenfoque de movimiento (p. ej. cuadros 930-931:
   agujero negro con forma de mano sobre la remera). El primer plano sí la agarra. Se suma lo que el primer plano tiene
   y la persona no, después de una apertura de 9 px (así no entra la rayita de 1-3 px en que el primer plano es más
   ancho que la persona en hombros y pelo) y solo las manchas pegadas a Persona.
1. Suavizado en el tiempo, ventana 5 (pesos 1-2-3-2-1), SOLO con cuadros de la misma pieza (en cada corte se reinicia:
   en el borde de la pieza la ventana se recorta y se renormaliza; nunca entra un cuadro de otra pieza).
   Es bilateral en el tiempo: el peso de un vecino cae si su valor difiere mucho del cuadro actual
   (exp(-d²/2·0,4²)): promedia el titileo del borde pero no deja estela cuando una mano se mueve de verdad.
2. Erosión 2 px (gris, elipse 5x5): saca el halo de fondo que Vision deja alrededor.
3. Difuminado del borde: gaussiano sigma 1,2 px (transición 10-90 % de ~3 px). Sin umbral binario.
Salida: mascaras/NNNN.png (gris 8 bits, 1080x1620, blanco = Persona) y caras.json (cara por cuadro; los huecos sin
detección se completan interpolando dentro de la misma pieza y quedan marcados).
Uso: python mascaras.py   (python del kit; pasarlo por turno.sh)"""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, cv2

BASE = Path(__file__).resolve().parent.parent
CRU = BASE / "_vision_sin_suavizar"
OUT = BASE / "mascaras"
OUT.mkdir(exist_ok=True)
TI = json.load(open(BASE / "tiempos.json"))
W, H, N = TI["ancho"], TI["alto"], TI["cuadros_total"]
PIEZA = [c["pieza"] for c in TI["cuadros"]]
PESOS = {-2: 1, -1: 2, 0: 3, 1: 2, 2: 1}
SIGMA_T, ERO_PX, SIGMA_BORDE = 0.4, 2, 1.2
KER = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ERO_PX + 1, 2 * ERO_PX + 1))


def leer_vision(j):  # j: 0..N-1
    m = cv2.imread(str(CRU / f"{j + 1:04d}.png"), cv2.IMREAD_GRAYSCALE)
    assert m is not None and m.shape == (H, W), f"falta o mal tamaño: {j + 1:04d}.png"
    return m


def microfono():
    D = []
    for f in sorted((CRU / "primer_plano").glob("*.png")):
        if (int(f.stem) - 1) % 20:
            continue
        g = cv2.imread(str(f), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
        D.append(np.clip(g - leer_vision(int(f.stem) - 1).astype(np.float32) / 255, 0, 1))
    x = np.percentile(np.stack(D), 75, axis=0)
    n, lab, st, cen = cv2.connectedComponentsWithStats((x > 0.5).astype(np.uint8))
    zona = np.isin(lab, [k for k in range(1, n) if st[k, 4] > 2000 and cen[k, 1] > H * 0.55]).astype(np.uint8)
    zona = cv2.dilate(zona, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    print(f"micrófono: {len(D)} cuadros de primer plano, {int(zona.sum())} px")
    return (np.clip(x / 0.85, 0, 1) * zona * 255 + 0.5).astype(np.uint8)


MIC = microfono()
cv2.imwrite(str(BASE / "microfono.png"), MIC)
ZONA_MIC = cv2.dilate((MIC > 0).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51))) > 0
CIERRE = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
PAD = 40


APER = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
VECINO = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))


def leer(j):
    v = leer_vision(j)
    g = cv2.imread(str(CRU / "primer_plano" / f"{j + 1:04d}.png"), cv2.IMREAD_GRAYSCALE)
    m = np.maximum(v, MIC)
    if g is not None:
        d = cv2.morphologyEx(cv2.subtract(g, m), cv2.MORPH_OPEN, APER)
        n, lab = cv2.connectedComponents((d > 64).astype(np.uint8))
        if n > 1:
            pegado = cv2.dilate((m > 128).astype(np.uint8), VECINO) > 0
            ok = np.unique(lab[pegado & (lab > 0)])
            m = np.maximum(m, np.where(np.isin(lab, ok), d, 0).astype(np.uint8))
    c = cv2.copyMakeBorder(m, 0, PAD, 0, PAD, cv2.BORDER_CONSTANT, value=255)
    c = cv2.morphologyEx(c, cv2.MORPH_CLOSE, CIERRE)[:H, :W]
    return np.where(ZONA_MIC, c, m)


def procesar(j, cache):
    c = cache[j].astype(np.float32) / 255
    num, den = np.zeros_like(c), np.zeros_like(c)
    for d, w in PESOS.items():
        k = j + d
        if k < 0 or k >= N or PIEZA[k] != PIEZA[j]:
            continue                                           # reinicio en el corte
        v = cache[k].astype(np.float32) / 255
        wk = w * np.exp(-((v - c) ** 2) / (2 * SIGMA_T ** 2)) if d else np.float32(w)
        num += wk * v
        den += wk
    m = num / den
    m = cv2.erode(m, KER)
    m = cv2.GaussianBlur(m, (0, 0), SIGMA_BORDE)
    cv2.imwrite(str(OUT / f"{j + 1:04d}.png"), np.clip(m * 255 + 0.5, 0, 255).astype(np.uint8),
                [cv2.IMWRITE_PNG_COMPRESSION, 3])
    return float(m.mean())


area = [0.0] * N
with ThreadPoolExecutor(6) as pool:
    for p in TI["piezas"]:                                     # de a una pieza: la ventana nunca sale de la pieza
        js = range(p["cuadro_inicio"] - 1, p["cuadro_fin"])
        cache = dict(zip(js, pool.map(leer, js)))
        for j, v in zip(js, pool.map(lambda j: procesar(j, cache), js)):
            area[j] = v

# ---------- caras ----------
raw = {}
for ln in open(CRU / "caras_vision.jsonl"):
    ln = ln.strip()
    if ln.startswith("{"):
        d = json.loads(ln)
        raw[int(d["img"])] = d["cara"]
caras, falt = [], 0
for j in range(N):
    c = raw.get(j + 1) or []
    caras.append(list(c) if len(c) == 4 else None)
interp = [False] * N
for p in TI["piezas"]:
    js = list(range(p["cuadro_inicio"] - 1, p["cuadro_fin"]))
    ok = [j for j in js if caras[j] is not None]
    for j in js:
        if caras[j] is None and ok:
            falt += 1
            interp[j] = True
            caras[j] = [float(np.interp(j, ok, [caras[k][i] for k in ok])) for i in range(4)]
salida = []
for j in range(N):
    c = caras[j]
    e = {"cuadro": j + 1, "pieza": PIEZA[j]}
    if c is None:
        e.update({"cara": None})
    else:
        x, y, w, h = c
        e.update({"cara": [round(v, 5) for v in c],
                  "cara_px": [round(x * W, 1), round(y * H, 1), round(w * W, 1), round(h * H, 1)],
                  "centro_px": [round((x + w / 2) * W, 1), round((y + h / 2) * H, 1)],
                  "interpolada": interp[j]})
    e["area_mascara"] = round(area[j], 4)
    salida.append(e)
json.dump({"ancho": W, "alto": H,
           "nota": "cara = [x, y, ancho, alto] en fracciones del cuadro 1080x1620, y desde ARRIBA (Vision, la cara más "
                   "grande). cara_px igual en píxeles. Sin suavizar: para encuadrar, suavizar dentro de cada pieza. "
                   "interpolada = no hubo detección y se completó dentro de la pieza. area_mascara = fracción del cuadro "
                   "que ocupa Persona (control).",
           "cuadros": salida}, open(BASE / "caras.json", "w"), ensure_ascii=False, indent=1)
sin = sum(1 for e in salida if e["cara"] is None)
print(f"{N} máscaras -> {OUT}; caras: {N - falt - sin} detectadas, {falt} interpoladas, {sin} sin cara; "
      f"área de Persona {min(area):.3f}-{max(area):.3f}")
