"""Biblioteca del plan de edicion-inmenta (la usa el plan.py de cada video): palabras con sus tiempos, bloques de texto,
planos de cámara automáticos, efectos y escritura de remotion/src/datos.ts y trabajo/efectos.json.
Las medidas de inmenta para el resumen: cortes/min 10,8-32,1 y plano más largo 3,5-9,1 s."""
import json, os, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comun import T, N, FPS, S, OX, OY, TRAMOS, mapa

DUR = round(N / FPS, 3)

# ---------------------------------------------------------------- palabras (palabras.py --local sobre trabajo/voz.wav)
def _cargar():
    d = json.load(open(T / "trabajo/palabras/voz.json"))
    W = d.get("words") or [x for s in d["segments"] for x in s.get("words", [])]
    return [dict(txt=w["word"].strip().strip(",.¿?¡!").lower(), t=round(w["start"], 3)) for w in W if w["start"] < DUR]
PAL = _cargar()

def t(palabra, desde=0.0):
    """Inicio de la primera vez que se dice `palabra` desde el segundo `desde`."""
    try:
        return next(p["t"] for p in PAL if p["txt"] == palabra.lower() and p["t"] >= desde)
    except StopIteration:
        sys.exit(f'"{palabra}" no aparece desde {desde} s en trabajo/palabras/voz.txt')

def w(txt, tt):
    """Palabra en pantalla: aparece por corte en tt (si tt es antes del bloque, aparece con el bloque)."""
    return dict(txt=txt, t=tt)

# ---------------------------------------------------------------- bloques
def titulo(ini, fin, serif, clave, cap, techo=440):
    """Complemento en serif fina (lista de w) arriba y la clave grande (w) en grotesca abajo. cap = alto de mayúscula
    de la clave (64-100 en el 06: más chico cuanto más larga); techo = y de arriba del bloque (420-440)."""
    return dict(tipo="titulo", ini=ini, fin=fin, serif=serif, clave=clave, cap=cap, techo=techo)

def recortado(ini, fin, serif, clave, cap=80, base=540, size=80):
    return dict(tipo="recortado", ini=ini, fin=fin, serif=serif, clave=clave, cap=cap, base=base, size=size)

def mano(ini, fin, palabras, cap=74):
    """palabras: [dict(txt, cuadro, desde=[x, y] punto de la mano en el cuadro, x, top = lugar final)]."""
    return dict(tipo="mano", ini=ini, fin=fin, palabras=palabras, cap=cap)

def libre(ini, fin, *elementos, detras=False):
    return dict(tipo="libre", ini=ini, fin=fin, detras=detras, elementos=list(elementos))

def grot(x, top, cap, *partes, anchor="middle", ls=0):
    """Grotesca (Archivo Black): top = arriba de la mayúscula, cap = alto de mayúscula. partes: w(...) o texto fijo."""
    return dict(letra="grot", x=x, y=top, tam=cap, anchor=anchor, ls=ls, partes=_partes(partes))

def serif(x, base, size, *partes, anchor="middle"):
    """Instrument Serif itálica: base = línea de base, size = tamaño de letra."""
    return dict(letra="serif", x=x, y=base, tam=size, anchor=anchor, partes=_partes(partes))

def manus(x, base, size, *partes, anchor="middle"):
    """Manuscrita (Sacramento), para una o dos palabras gigantes."""
    return dict(letra="manus", x=x, y=base, tam=size, anchor=anchor, partes=_partes(partes))

def _partes(p):
    return [x if isinstance(x, dict) else w(x, 0.0) for x in p]

def puntos_mano(dedo, cuadro, archivo="trabajo/manos_ia.json"):
    """Punto de un dedo (indice, pulgar, medio, muneca) de la mano de la IA en un cuadro (manos.swift sobre cuadros/)."""
    M = json.load(open(T / archivo))
    x, y, _ = M[f"{cuadro:04d}"][0][dedo]
    return [round(x), round(y)]

# ---------------------------------------------------------------- cámara
def planos(golpes=(), hook=1.8, abierto=None, a_mano=None, quitar=()):
    """Un plano por corte del crudo (mapa_cuadros.json) más los golpes (acercamiento en 3 cuadros), alternando abierto y
    cerrado. Ancla = centro de la cara y 20 px arriba de la frente (mediana del plano en caras_nat.json, llevada a la
    salida): así se armaron a mano los del 06 (dan igual con 4 px o menos). El primero se acerca 6 % en `hook` s desde el
    mentón. Planos de más de 4 s derivan más lento (1,5 %/s). abierto: {"B": 1.07} escala del abierto por tramo de la IA
    (en el tramo B del 06 la IA es oscura abajo). a_mano: {cuadro: [x, y]} para corregir un ancla; quitar: cortes que no
    llevan plano (cortes/min fuera de inmenta)."""
    CN = json.load(open(T / "trabajo/caras_nat.json"))
    cortes = [c for c in mapa()["cortes"] if c < N - 15 and c not in quitar]
    fs = sorted(set(cortes) | set(golpes))
    out, cerrado = [], True
    for i, f in enumerate(fs):
        f1 = fs[i + 1] if i + 1 < len(fs) else N
        cs = [CN[k] for k in (f"{n + 1:04d}" for n in range(f, f1)) if k in CN] or list(CN.values())
        cx = st.median(OX + S * (c[0] + c[2] / 2) for c in cs)
        top = st.median(OY + S * c[1] for c in cs); alto = st.median(S * c[3] for c in cs)
        cerrado = f in golpes or (not cerrado and i > 0)
        p = dict(f=f, cerrado=cerrado, ojos=[round(cx), round(top + 20)])
        if i == 0: p.update(ojos=[540, round(top + 0.9 * alto)], acercar=[0.06, hook])
        if f in golpes: p["golpe"] = True
        if (f1 - f) / FPS > 4: p["deriva"] = 0.015
        tr = next(L for L, (a, b) in TRAMOS.items() if a <= f < b)
        if not cerrado and abierto and tr in abierto and i > 0: p["abierto"] = abierto[tr]
        if a_mano and f in a_mano: p["ojos"] = list(a_mano[f])
        out.append(p)
    return dict(planos=out, deriva=0.035, salto=1.3)

# ---------------------------------------------------------------- salida
def escribir(bloques, camara, gris=None, efectos=()):
    """Escribe remotion/src/datos.ts y trabajo/efectos.json y muestra el resumen contra inmenta.
    gris: (cuadro_ini, cuadro_fin) del blanco y negro o None. efectos: [(cuadro, sonido de edicion-heras/sfx, dB bajo
    el pico de la voz)]."""
    datos = dict(FPS=FPS, DUR=DUR, N=N, CAMARA=camara, GRIS=dict(ini=gris[0], fin=gris[1]) if gris else None, BLOQUES=bloques)
    src = "// generado por plan.py\n" + "".join(f"export const {k} = {json.dumps(v, ensure_ascii=False)};\n" for k, v in datos.items())
    (T / "remotion/src/datos.ts").write_text(src)
    json.dump([list(e) for e in efectos], open(T / "trabajo/efectos.json", "w"))
    P = camara["planos"]
    largos = [((P[i + 1]["f"] if i + 1 < len(P) else N) - p["f"]) / FPS for i, p in enumerate(P)]
    cpm = (len(P) - 1) / (DUR / 60)
    huecos, fin = [], 0.0
    for b in sorted(bloques, key=lambda b: b["ini"]):
        if b["ini"] - fin > 1.7: huecos.append((round(fin, 2), round(b["ini"], 2)))
        fin = max(fin, b["fin"])
    print(f"{N} cuadros ({DUR} s), {len(bloques)} bloques, {len(P)} planos")
    print(f"cortes/min {cpm:.1f} (inmenta 10,8-32,1)  plano más largo {max(largos):.1f} s (3,5-9,1)  "
          + ("OK" if 10.8 <= cpm <= 32.1 and 3.5 <= max(largos) <= 9.1 else "FUERA: mover cortes con quitar= o golpes="))
    if huecos: print("más de 1,7 s sin texto:", huecos)
    for p in P: print("  plano", p)
