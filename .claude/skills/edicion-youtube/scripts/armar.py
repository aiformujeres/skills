#!/usr/bin/env python3
"""Paso 6: plan.json (tiempos del crudo) -> proyecto/src/datos.json (cuadros de salida) + subtitulos y capitulos.

Lee: plan.json, tmp/cortes.json (cortar.py), tmp/caras.json (caras.py), palabras/crudo.json, proyecto/src/tema.json.
Deja: proyecto/src/datos.json, salida/subtitulos.srt, salida/capitulos.txt (si el plan trae "capitulos").
- Escenas "completa" / "pizarra" con "desde"/"hasta" en segundos del crudo o "palabra~segundo" (la mas cercana);
  "extra_s" alarga la pizarra. El inicio y el fin se pegan a un salto si hay uno a menos de tema.pegar_a_salto_s
  (el salto queda tapado por la transicion).
- En los graficos, "t" / "t_algo" (segundos o "palabra~seg") pasan a "f" / "f_algo" (cuadros); un objeto con
  "frase" + "t" pasa a "palabras" [[palabra, cuadro]] alineado con la transcripcion.
- Laterales de una escena completa: viajan a la fila de arriba si la pizarra siguiente tiene encabezado "laterales".
- Camara: seguimiento de cara por plano; la escala del marco se elige por plano para que el aire sobre el pelo quede
  en tema.aire_arriba_marco (alternos: aire_arriba_alterno), entre aire_min_marco y aire_max_marco; la cara bajo
  cara_max_en_marco solo si el aire lo permite. Pizarras con "seguida": true comparten una sola ida y vuelta.
- Avisos de criterio y de textos que no entran ni al minimo (medidos con las fuentes reales).
uso: python armar.py <T>"""
import json, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from comun import alinear, palabras as cargar_palabras, tiempo

T = Path(sys.argv[1])
plan = json.load(open(T / "plan.json")); cortes = json.load(open(T / "tmp/cortes.json"))
tema = json.load(open(T / "proyecto/src/tema.json"))
ws = cargar_palabras(T, plan)
FPS = cortes["fps"]; W, H = 1920, 1080
TR = round(tema["transicion_s"] * FPS)
piezas = cortes["piezas"]
N = round(cortes["dur"] * FPS)
avisos = []
AV = lambda s: avisos.append(s)


def sal(tc):
    """segundo del crudo -> segundo de salida (si cae en algo cortado, el arranque de la pieza siguiente)"""
    for q in piezas:
        if tc < q["desde"]:
            return q["sal"]
        if tc < q["hasta"]:
            return q["sal"] + tc - q["desde"]
    q = piezas[-1]
    return q["sal"] + q["hasta"] - q["desde"] + q.get("aire", 0)


fr = lambda tc: int(round(sal(tc) * FPS))
seg_txt = lambda f: f"{f / FPS:.2f} s"

# ------------------------------------------------------------------ planos (entre saltos)
saltos = sorted({round(s * FPS) for s in cortes["saltos"] if 0 < round(s * FPS) < N})
bordes = [0] + saltos + [N]
planos = [(bordes[i], bordes[i + 1]) for i in range(len(bordes) - 1) if bordes[i + 1] > bordes[i]]

# ------------------------------------------------------------------ cara: interpolar, mediana y suavizado por plano
cj = json.load(open(T / "tmp/caras.json"))
esc = W / cj["ancho"]
mu = {int(k): [(v[0] + v[2] / 2) * esc, (v[1] + v[3] / 2) * esc, v[3] * esc] for k, v in cj["cajas"].items() if int(k) < N}
if not mu:
    AV("no hay caras detectadas: la camara queda centrada")
    mu = {0: [W / 2, H / 2, 300.0]}
idx = np.array(sorted(mu)); val = np.array([mu[i] for i in idx])
cara = np.stack([np.interp(np.arange(N), idx, val[:, j]) for j in range(3)], 1)


def mediana(v, r):
    return np.array([np.median(v[max(0, i - r):i + r + 1]) for i in range(len(v))])


def gauss(v, s):
    if len(v) < 3:
        return v
    r = int(3 * s); k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum()
    p = np.pad(v, r, mode="reflect" if len(v) > r else "edge")
    return np.convolve(p, k, mode="valid")


suave = np.zeros_like(cara)
SIG = tema["seguimiento_suavizado_s"] * FPS
for a, b in planos:
    for j in range(3):
        suave[a:b, j] = gauss(mediana(cara[a:b, j], 4), SIG)
ojos_y = suave[:, 1] - 0.12 * suave[:, 2]

# ------------------------------------------------------------------ escenas pizarra -> ventanas en cuadros
PEGA = tema.get("pegar_a_salto_s", 0.35) * FPS


def pegar(f):
    """el salto queda 4 cuadros adentro de la transicion (como en la muestra aprobada)"""
    s = min(saltos, key=lambda s: abs(s - (f + 4)), default=None)
    return s - 4 if s is not None and abs(s - (f + 4)) <= PEGA else f


esc_pz = {}
for i, e in enumerate(plan["escenas"]):
    if e["modo"] != "pizarra":
        continue
    if e.get("seguida") and (i - 1) in esc_pz:      # encadenada: arranca donde termina la anterior, sin mover la camara
        a = esc_pz[i - 1][1]
    else:
        a = pegar(fr(tiempo(ws, e["desde"])))
    if "hasta" in e:
        b = fr(tiempo(ws, e["hasta"], "end")) + round(e.get("extra_s", 0) * FPS)
        b = min(pegar(b), N - 1)
    else:
        b = N + TR                                   # sigue hasta el final
    esc_pz[i] = (max(0, a), b)

p = np.zeros(N)
ease = lambda x: 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2
ventanas = []                                       # pizarras encadenadas: una sola ida y vuelta de la camara
for a, b in sorted(esc_pz.values()):
    if ventanas and a - ventanas[-1][1] <= 1:
        ventanas[-1] = (ventanas[-1][0], max(ventanas[-1][1], b))
    else:
        ventanas.append((a, b))
for a, b in ventanas:
    for f in range(max(0, a), min(N, b + TR)):
        if f < a + TR:
            p[f] = max(p[f], ease((f - a) / TR))
        elif f < b:
            p[f] = 1.0
        else:
            p[f] = max(p[f], 1 - ease((f - b) / TR))

# ------------------------------------------------------------------ camara
M = tema["marco"]; OJ = tema["ojos_en_marco"]
PELO, CMAX = tema.get("pelo_sobre_cara", 0.32), tema.get("cara_max_en_marco", 0.5)
# Aire sobre la cabeza (fraccion del alto del marco, con el pelo estimado en PELO x alto de cara sobre la caja de
# Vision). Manda el aire: objetivo AIRE en los planos normales y AIRE_ALT en los alternos (el punch-in del marco sale
# de esa diferencia), nunca menos de AIRE_MIN en ningun cuadro. La cara se mantiene bajo CMAX solo si se puede sin
# pasar de AIRE_MAX (camara muy cerca: la cara queda mas grande, no se hunde la persona con un tercio de aire).
AIRE, AIRE_ALT = tema.get("aire_arriba_marco", 0.12), tema.get("aire_arriba_alterno", 0.085)
AIRE_MIN, AIRE_MAX = tema.get("aire_min_marco", 0.06), tema.get("aire_max_marco", 0.15)
ESC_MAX = tema.get("marco_escala_max", 1.25)          # cuanto se puede agrandar la fuente dentro del marco
zoom_fs = np.ones(N); ms = np.full(N, M["h"] / H)
cand = np.arange(M["h"] / ESC_MAX, 3.0 * H, 4.0)
cerca = grande = 0; aire_planos = []
for k, (a, b) in enumerate(planos):
    alterno = k % 2 == 1
    deriva = np.linspace(0, 1, b - a)
    if k == 0:
        z0, z1 = plan["escenas"][0].get("zoom", [1.0, 1.04])
        zoom_fs[a:b] = z0 + (z1 - z0) * deriva
    else:
        zoom_fs[a:b] = (tema["punch_in"] if alterno else 1.0) + tema["deriva_zoom"] * deriva
    # alto de recorte (px de la fuente) para cada candidato: aire por cuadro y tamano de cara
    fh, oj = suave[a:b, 2], ojos_y[a:b]
    cabeza = suave[a:b, 1] - fh / 2 - PELO * fh
    hc_ = cand[:, None]
    tops = np.where(hc_ <= H, np.clip(oj[None, :] - OJ * hc_, 0, np.maximum(H - hc_, 0)), H - hc_)
    aire = (cabeza[None, :] - tops) / hc_
    a_min, a_med, cara_m = aire.min(1), np.median(aire, 1), fh.max() / cand
    ok = a_min >= AIRE_MIN
    if not ok.any():
        ok = a_min >= a_min.max() - 1e-9
    pref = ok & (cara_m <= CMAX) & (a_med <= AIRE_MAX)
    base = pref if pref.any() else ok
    i = int(np.argmin(np.where(base, np.abs(a_med - (AIRE_ALT if alterno else AIRE)), np.inf)))
    ms[a:b] = M["h"] / cand[i]
    if (p[a:b] > 0).any():
        aire_planos.append(a_med[i])
        cerca += cand[i] > H
        grande += cara_m[i] > CMAX

cam = []
for f in range(N):
    fx, fy = suave[f, 0], suave[f, 1]
    z = zoom_fs[f]
    cfs = (fx - (fx - W / 2) / z, fy - (fy - H / 2) / z)
    h_c = M["h"] / ms[f]; w_c = h_c * M["w"] / M["h"]
    cmx = min(max(fx, w_c / 2), W - w_c / 2) if w_c <= W else W / 2
    cmy = min(max(ojos_y[f] + (0.5 - OJ) * h_c, h_c / 2), H - h_c / 2) if h_c <= H else H - h_c / 2
    cam.append([round(cfs[0], 1), round(cfs[1], 1), round(z, 4), round(cmx, 1), round(cmy, 1), round(ms[f], 4), round(p[f], 4)])

# color de relleno arriba del marco (cuando la cara esta muy cerca): mediana de las filas de arriba del crudo
relleno = "#1e1e1e"
try:
    from PIL import Image
    js = sorted((T / "tmp/cuadros_cara").glob("*.jpg"))
    if js:
        filas = [np.asarray(Image.open(js[i]).convert("RGB"))[:12].reshape(-1, 3) for i in np.linspace(0, len(js) - 1, min(40, len(js))).astype(int)]
        r, g, b_ = np.median(np.concatenate(filas), 0).astype(int)
        relleno = f"#{r:02x}{g:02x}{b_:02x}"
except Exception as ex:
    AV(f"relleno del marco por defecto ({ex})")


# ------------------------------------------------------------------ tiempos de los graficos -> cuadros
def conv(o):
    if isinstance(o, dict):
        if "frase" in o and "t" in o:
            r = {k: conv(v) for k, v in o.items() if k not in ("frase", "t")}
            r["palabras"] = [[w, fr(t)] for w, t in alinear(ws, o["frase"], tiempo(ws, o["t"]))]
            return r
        r = {}
        for k, v in o.items():
            if (k == "t" or k.startswith("t_")) and isinstance(v, (int, float, str)):
                r["f" + k[1:]] = fr(tiempo(ws, v))
            else:
                r[k] = conv(v)
        return r
    if isinstance(o, list):
        if len(o) == 2 and isinstance(o[0], str) and isinstance(o[1], (int, float)):
            return [o[0], fr(o[1])]
        return [conv(x) for x in o]
    return o


pizarras, orden = [], []
for i, (a, b) in esc_pz.items():
    e = plan["escenas"][i]
    d = conv({k: v for k, v in e.items() if k not in ("modo", "desde", "hasta", "extra_s", "_")})
    d.update({"ini": a, "fin": b})
    pizarras.append(d); orden.append(i)

grupos = []
for i, e in enumerate(plan["escenas"]):
    if e["modo"] != "completa" or not e.get("laterales"):
        continue
    sig = next((j for j in orden if j > i), None)
    items = conv(e["laterales"])
    if sig is not None:
        fin = esc_pz[sig][0]; viaja = plan["escenas"][sig].get("encabezado") == "laterales"
    else:
        fin = fr(tiempo(ws, e["hasta"], "end")) if "hasta" in e else N - round(tema["fundido_final_s"] * FPS); viaja = False
    if "hasta" in e and not viaja:
        fin = min(fin, fr(tiempo(ws, e["hasta"], "end")))
    for it in items:
        if it["f"] > fin - 0.5 * FPS:
            AV(f"lateral '{it['texto']}' entra a menos de 0,5 s de irse ({seg_txt(it['f'])})")
    grupos.append({"items": items, "fin": fin, "viaja": viaja})

# ------------------------------------------------------------------ avisos de criterio


def efes(o):
    """todos los cuadros de entrada de un grafico"""
    if isinstance(o, dict):
        return [v for k, v in o.items() if (k == "f" or k.startswith("f_")) and isinstance(v, int)] + \
            [x for k, v in o.items() if not (k == "f" or k.startswith("f_")) for x in efes(v)]
    if isinstance(o, list):
        if len(o) == 2 and isinstance(o[0], str) and isinstance(o[1], int):
            return [o[1]]
        return [x for v in o for x in efes(v)]
    return []


fin_ant = None
for d in sorted(pizarras, key=lambda d: d["ini"]):
    a, b = d["ini"], min(d["fin"], N)
    nom = f"pizarra {seg_txt(a)}"
    if b - a < 4 * FPS:
        AV(f"{nom}: dura {(b - a) / FPS:.1f} s (minimo 4 s)")
    seguida = fin_ant is not None and a - (fin_ant - TR) <= 1
    if fin_ant is not None and not seguida and a - fin_ant < 2 * FPS:
        AV(f"{nom}: la pantalla completa anterior dura {(a - fin_ant) / FPS:.1f} s (minimo 2 s; si no, encadenar con \"seguida\": true)")
    fin_ant = b + TR
    fs = [x for x in efes({k: v for k, v in d.items() if k not in ("ini", "fin")}) if x > a]
    if not d.get("titulo") and d.get("encabezado") != "laterales" and (not fs or min(fs) > a + TR + FPS):
        AV(f"{nom}: sin titulo y el primer elemento entra {((min(fs) if fs else b) - a - TR) / FPS:.1f} s despues de la transicion (pizarra vacia)")
    if d.get("titulo") and fs and min(fs) > a + TR + 2.5 * FPS:
        AV(f"{nom}: solo kicker y titulo durante {(min(fs) - a - TR) / FPS:.1f} s antes del primer elemento (maximo ~2,5 s): abrir mas tarde")
    for x in fs:
        if d["fin"] < N and d["fin"] - 0.5 * FPS < x:
            AV(f"{nom}: un elemento entra a {(d['fin'] - x) / FPS:.2f} s de la salida ({seg_txt(x)})")
    rm = d.get("remate", {}).get("palabras")
    if rm and d["fin"] < N and rm[-1][1] + 1.5 * FPS > d["fin"] - 8:
        AV(f"{nom}: el remate no queda quieto 1,5 s (ultima palabra {seg_txt(rm[-1][1])}, sale {seg_txt(d['fin'] - 8)}): alargar con extra_s")
    if not d.get("grafico"):
        AV(f"{nom}: sin grafico")
    elif d["grafico"].get("tipo") not in ("flujo", "barras", "numero", "fichas", "lista", "comparacion", "cita"):
        AV(f"{nom}: grafico desconocido '{d['grafico'].get('tipo')}'")

# ------------------------------------------------------------------ textos que no entran ni al tamaño minimo
try:
    from PIL import ImageFont
    TA, PZ = tema["tamanos"], tema["pizarra"]
    FU = T / "proyecto/public"
    _f = {}

    # Calibrado contra el canvas/DOM del Chrome de Remotion (17 textos, 22 a 120 px): error < 0,5 %, PIL un poco por arriba.
    # Se mide a 20x (PIL redondea el avance de cada letra a px enteros: en frases largas sumaba +1,7 %) y con el eje
    # opsz de Inter = tamaño (el navegador usa font-optical-sizing auto; Inter va de 14 a 32). Oswald solo tiene wght.
    K = 20

    def ancho(txt, fam, peso, tam, mayus=False, esp=0.0):
        k = (fam, peso, tam)
        if k not in _f:
            f = ImageFont.truetype(str(FU / tema["fuentes"][fam]["archivo"]), tam * K)
            try:
                ejes = {(e.get("name") or b"").decode(): e for e in f.get_variation_axes()}
                f.set_variation_by_axes([min(max(tam, e["minimum"]), e["maximum"]) if n == "Optical size" else peso
                                         for n, e in ejes.items()])
            except Exception:
                pass
            _f[k] = f
        t = txt.upper() if mayus else txt
        return _f[k].getlength(t) / K + esp * len(t)

    def lineas(pals, wmax, tam):
        n, w = 1, 0
        for x in pals:
            pw = ancho(x, "titulo", 600, tam, True)
            if w and w + tam * 0.28 + pw > wmax:
                n, w = n + 1, pw
            else:
                w += (tam * 0.28 if w else 0) + pw
        return n

    def no_entra(nom, txt, disp, fam, peso, tam, mayus=False, esp=0.0):
        w = ancho(txt, fam, peso, tam, mayus, esp)
        if w > disp + 2:                     # 2 px de tolerancia: no se ve y cubre el error de medicion
            AV(f"{nom}: '{txt}' no entra ni a {tam} px ({w:.0f} de {disp:.0f} px): acortarlo o partirlo")

    AW = PZ["der"] - PZ["izq"]
    for d in pizarras:
        nom = f"pizarra {seg_txt(d['ini'])}"
        arriba = PZ["kicker_y"] + TA["etiqueta"] * 1.3
        for l in d.get("titulo", []):
            no_entra(nom + " titulo", l, AW, "titulo", 600, TA["titulo_min"], True, 0.5)
        if d.get("titulo"):
            tt = min([TA["titulo"]] + [max(TA["titulo_min"], int(TA["titulo"] * AW / max(1, ancho(l, "titulo", 600, TA["titulo"], True, 0.5))))
                                       for l in d["titulo"]])
            arriba = PZ["titulo_y"] + len(d["titulo"]) * tt * 1.04
        elif d.get("encabezado") == "laterales":
            arriba = PZ["titulo_y"] + tema["laterales"]["fila_alto"]
        abajo = PZ["abajo"]
        rm = d.get("remate", {}).get("palabras")
        if rm:
            pals = [w for w, _ in rm]
            if lineas(pals, AW, TA["remate_min"]) > 2:
                AV(f"{nom}: el remate no entra en 2 lineas ni a {TA['remate_min']} px: acortarlo")
            tr = next((t for t in range(TA["remate"], TA["remate_min"], -2) if lineas(pals, AW, t) <= 2), TA["remate_min"])
            abajo = PZ["abajo"] - lineas(pals, AW, tr) * tr * 1.12 - PZ["separacion"] * 0.8
        Ah = abajo - arriba - PZ["separacion"]
        g = d.get("grafico") or {}; tp = g.get("tipo")
        if tp == "flujo":
            ps = g.get("pasos", []); n = max(1, len(ps))
            col = g.get("disposicion", "columna" if n >= 4 else "fila") == "columna"
            if col:
                RH = min(150, (Ah - (n - 1) * 30) / n); D = min(84, RH * 0.66)
                disp = AW - 28 - D - 30 - 28 - (90 if any("icono" in x for x in ps) else 0)
                if RH < 70:
                    AV(f"{nom}: {n} pasos en columna quedan apretados (fila de {RH:.0f} px): menos pasos o sin remate")
            else:
                disp = (AW - (n - 1) * 72) / n - 36      # Flujo.tsx baja el margen lateral de 28 a 18 si hace falta
                if n > 3:
                    AV(f"{nom}: flujo en fila con {n} pasos (usar columna)")
            for x in ps:
                no_entra(nom, x["titulo"], disp, "titulo", 600, TA["principal_min"], True, 0.4)
                if x.get("sub"):                     # en fila el sub puede ir en 2 lineas
                    no_entra(nom, x["sub"], disp if col else 2 * (disp - 20) - 40, "texto", 500, TA["secundario_min"])
        elif tp == "lista":
            its = g.get("items", []); n = max(1, len(its)); hay2 = any(x.get("sub") for x in its)
            RH = min(156 if hay2 else 124, (Ah - (n - 1) * 22) / n); D = min(70, RH * 0.6)
            disp = AW - 28 - D - 30 - 28
            if RH < (110 if hay2 else 80):
                AV(f"{nom}: {n} items quedan apretados (fila de {RH:.0f} px): menos items, sin sub o sin remate")
            for x in its:
                no_entra(nom, x["texto"], disp, "texto", 700, TA["principal_min"])
                if x.get("sub"):
                    no_entra(nom, x["sub"], disp, "texto", 500, TA["secundario_min"])
        elif tp == "fichas":
            its = g.get("items", []); n = max(1, len(its)); cols = 2 if n == 4 else n
            disp = (AW - (cols - 1) * 30) / cols - 64
            for x in its:
                no_entra(nom, x["texto"], disp, "titulo", 600, TA["dato_min"])
        elif tp == "comparacion":
            disp = (AW - 100) / 2 - 68 - (80 if g.get("a", {}).get("icono") or g.get("b", {}).get("icono") else 0)
            for k in ("a", "b"):
                no_entra(nom, g.get(k, {}).get("titulo", ""), disp, "titulo", 600, TA["principal_min"], True, 0.4)
        elif tp == "numero":
            v = g.get("valor", 0); dec = g.get("decimales", 0)
            txt = f"{g.get('prefijo', '')}{v:,.{dec}f}{g.get('sufijo', '')}"
            no_entra(nom, txt, AW, "titulo", 600, TA["numero_min"])
        elif tp == "cita":
            pals = [w for w, _ in g.get("palabras", [])]
            n = lineas(pals, AW - 10, TA["cita_min"])
            if n > 4 or n * TA["cita_min"] * 1.12 > Ah - 96 - (70 if g.get("autor") else 0):
                AV(f"{nom}: la cita no entra ni a {TA['cita_min']} px: acortarla")
        elif tp == "barras":
            nP = max(1, g.get("periodos", 1)); CW = AW / nP; BW = min(CW * 0.62, 176)
            for j in range(nP):
                et = (g.get("etiquetas") or [None] * nP)[j] if g.get("etiquetas") else f"{g.get('etiqueta_periodo', '')} {j + 1}".strip()
                no_entra(nom + " etiqueta", et, CW - 12, "texto", 700, 22, True, 2)
            bf = {s["periodo"]: s["f"] for s in g.get("pasos", []) if s.get("tipo") == "base"}
            for s in g.get("pasos", []):
                if s.get("tipo") == "llave":
                    k = s["periodo"]; ocupado = lambda j: j in bf and bf[j] <= s["f"]
                    if (k == nP or ocupado(k + 1)) and (k == 1 or ocupado(k - 1)):
                        AV(f"{nom}: la pildora de la llave del periodo {k} tapa una barra vecina (usarla cuando el periodo de al lado sigue vacio)")
                if s.get("tipo") == "total":
                    no_entra(nom + " total", f"{g.get('prefijo', '')}{s.get('valor', 0):,}{g.get('sufijo', '')}", CW - 10, "titulo", 600, TA["secundario"] + 4)
                if s.get("tipo") == "base":
                    no_entra(nom + " barra", s.get("etiqueta") or f"{g.get('prefijo', '')}{s.get('valor', 0) + s.get('arrastre', 0):,}{g.get('sufijo', '')}",
                             BW - 16, "titulo", 600, TA["secundario_min"])
    L = tema["laterales"]
    for gr in grupos:
        if gr["viaja"]:
            tot = sum(max(ancho(it["texto"], "titulo", 600, round(TA["dato"] * 0.75)), ancho(it.get("sub", ""), "texto", 500, TA["secundario"]))
                      * L["fila_escala"] + 2 * L["fila_hueco"] for it in gr["items"])
            if tot > AW + 2 * L["fila_hueco"]:
                AV(f"laterales {seg_txt(gr['items'][0]['f'])}: la fila de arriba mide {tot:.0f} px (entra {AW}): menos datos o textos mas cortos")
except ImportError:
    AV("sin PIL: no se midieron los textos")

datos = {"fps": FPS, "n": N, "video": "media/cortado.mp4", "camara": cam, "pizarras": pizarras, "laterales": grupos,
         "saltos": saltos, "fundido_final": N - round(tema["fundido_final_s"] * FPS), "relleno_marco": relleno}
json.dump(datos, open(T / "proyecto/src/datos.json", "w"), ensure_ascii=False, separators=(",", ":"))
(T / "salida").mkdir(exist_ok=True)


def hms(x):
    x = int(x); return f"{x // 3600}:{x // 60 % 60:02d}:{x % 60:02d}" if x >= 3600 else f"{x // 60}:{x % 60:02d}"


# ------------------------------------------------------------------ capitulos para la descripcion de YouTube
if plan.get("capitulos"):
    caps = sorted([(sal(tiempo(ws, c["t"])), c["titulo"]) for c in plan["capitulos"]])
    if caps[0][0] > 0:
        caps[0] = (0.0, caps[0][1])
    if len(caps) < 3:
        AV(f"capitulos: hay {len(caps)}; YouTube pide al menos 3")
    for (t0, a), (t1, _) in zip(caps, caps[1:] + [(N / FPS, "")]):
        if t1 - t0 < 10:
            AV(f"capitulo '{a}' dura {t1 - t0:.0f} s; YouTube pide al menos 10 s")
    (T / "salida/capitulos.txt").write_text("\n".join(f"{hms(t)} {a}" for t, a in caps) + "\n", encoding="utf-8")

# ------------------------------------------------------------------ subtitulos .srt
wsal = []
for w in ws:
    s = w["start"]; m = (s + w["end"]) / 2       # por el medio: whisper suele adelantar el inicio de la primera palabra
    q = next((q for q in piezas if q["desde"] - 0.05 <= m < q["hasta"] - 0.05), None)
    if q is None:
        continue
    txt = w["word"]
    if wsal and (re.match(r"^[.,]\d", txt) or txt in ("%", "%.", "%,")):
        wsal[-1]["w"] += txt; wsal[-1]["e"] = sal(min(w["end"], q["hasta"] - 0.01)); continue
    wsal.append({"w": txt, "s": sal(max(s, q["desde"])), "e": sal(min(w["end"], q["hasta"] - 0.01))})
for w in wsal:
    w["w"] = re.sub(r"(\d)[.,](\d{3})", r"\1" + tema["miles"] + r"\2", w["w"].replace("$", ""))
cues, cur = [], []
for i, w in enumerate(wsal):
    cur.append(w)
    txt = " ".join(x["w"] for x in cur)
    if w["w"][-1] in ".?!" or (w["w"][-1] in ",;:" and len(txt) > 38) or i == len(wsal) - 1:
        cues.append(cur); cur = []
    elif len(txt) > 70 or cur[-1]["e"] - cur[0]["s"] > 4.2:
        k = max([j for j, x in enumerate(cur[:-1]) if x["w"][-1] in ",;:" and j >= 2], default=None)
        if k is None:
            cues.append(cur); cur = []
        else:
            cues.append(cur[:k + 1]); cur = cur[k + 1:]


def dos_lineas(t):
    if len(t) <= 42:
        return t
    pal_ = t.split()
    return min((max(len(" ".join(pal_[:k])), len(" ".join(pal_[k:]))), " ".join(pal_[:k]) + "\n" + " ".join(pal_[k:]))
               for k in range(1, len(pal_)))[1]


def ts(x):
    ms_ = int(round(x * 1000)); return f"{ms_ // 3600000:02d}:{ms_ // 60000 % 60:02d}:{ms_ // 1000 % 60:02d},{ms_ % 1000:03d}"


srt = []
for i, c in enumerate(cues):
    ini = c[0]["s"]; fin = c[-1]["e"] + 0.25
    if i + 1 < len(cues):
        fin = min(fin, cues[i + 1][0]["s"] - 0.02)
    srt.append(f"{i + 1}\n{ts(ini)} --> {ts(min(max(fin, ini + 0.8), N / FPS))}\n{dos_lineas(' '.join(x['w'] for x in c))}\n")
(T / "salida/subtitulos.srt").write_text("\n".join(srt), encoding="utf-8")

print(f"datos.json: {N} cuadros ({N / FPS:.1f} s), {len(planos)} planos, {len(pizarras)} pizarras, {len(grupos)} grupos de laterales; "
      f"srt: {len(cues)} subtitulos" + ("; capitulos.txt" if plan.get("capitulos") else ""))
print("pizarras (s de salida):", [(round(d["ini"] / FPS, 2), round(min(d["fin"], N) / FPS, 2)) for d in pizarras])
print(f"marco: escala {ms.min():.3f} a {ms.max():.3f}"
      + (f"; aire arriba (estimado) {min(aire_planos) * 100:.0f} a {max(aire_planos) * 100:.0f} %" if aire_planos else "")
      + (f"; {cerca} planos con relleno arriba ({relleno})" if cerca else "")
      + (f"; {grande} planos con la cara de mas de {CMAX:.0%} del marco (camara cerca)" if grande else ""))
for a in avisos:
    print("AVISO:", a)
