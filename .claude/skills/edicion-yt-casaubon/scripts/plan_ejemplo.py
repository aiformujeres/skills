#!/usr/bin/env python3
"""Plan de un video de edicion-yt-casaubon (YouTube 16:9). Escribe proyecto/src/datos.json y palabras.txt.
EJEMPLO: es el de la muestra del 19/10/26 (Manu, "la resistencia"). preparar.sh lo copia a <T>/plan.py: reescribir
el DISEÑO (SUBS, OSCURAS, TARJETAS, TITULO, DESTELLOS, ZOOM, EFECTOS, MUSICA) para cada guion; el motor de abajo queda.
Necesita tmp/cortes.json (cortar.py), tmp/caras.json (caras.py) y, si hay TITULO, scripts/persona.py antes.
uso: ~/.local/share/demucs-venv/bin/python plan.py
Tiempos en segundos de SALIDA. Las palabras del subtítulo salen de Whisper (+0,3 s: viene adelantado) buscando el texto
en palabras.txt; "palabra@t" fuerza el segundo de una palabra que Whisper no tiene.
"""
from __future__ import annotations

import json, re, subprocess, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude/skills/analizar-edicion/base"))
import comun as B  # noqa: E402
from PIL import ImageFont  # noqa: E402

T = Path(__file__).resolve().parent
FPS, ANCHO, ALTO = 30, 1920, 1080
ZONA = {"x0": 96, "x1": 1824, "y0": 54, "y1": 1026, "esquinaX": 1440, "esquinaY": 756}
ADELANTO = 0.3          # Whisper large viene ~0,3 s antes que la voz real
# subtítulo (spec subtitulo): fina Inter 300 y negrita Inter 800; lugares izq / der en columna, abajo al centro
PX = {"fina": 92, "negrita": 136, "serif": 140}
LUGAR = {"izq": {"x": 110, "y": 230, "max": 640}, "der": {"x1": 1810, "y": 230, "max": 640},
         "abajo": {"cx": 900, "y1": 975, "max": 1060}}

# ---------------------------------------------------------------- diseño (ESTADO.md)
# subtítulo: (lugar, línea fina, línea negrita[, t1]). Bloques en orden; el inicio sale de la 1.ª palabra.
SUBS = [
    ("izq", "pero realmente", "estás muy trabado"),
    ("der", "es decir, hace meses,", "inclusive años"),
    ("abajo", "que decís que querés", "arrancar"),
    ("izq", "pero no lo", "estás haciendo"),
    ("der", "es porque seguramente", "estás cayendo", 10.1),
    ("abajo", "también le pasa a la gente", "que ya arrancó"),
    ("der", "en el pasado,", "que inclusive tiene"),
    ("abajo", "una marca personal", "consolidada"),
    ("izq", "pero que le cuesta", "retomar la acción"),
    ("abajo", "con su marca", "y no logra salir"),
    ("abajo", "de ese", "bloqueo creativo", 24.1),
    ("izq", "te voy a explicar", "el paso a paso"),
    ("der", "que yo aplico", "para mí mismo"),
    ("abajo", "cuando me encuentro en un", "bloqueo creativo"),
    ("der", "para que después", "de este video"),
    ("abajo", "literalmente", "después de este video"),
    ("izq", "puedas volver a", "crear contenido"),
    ("abajo", "o arrancar a crear contenido", "en su defecto", 44.9),
    ("abajo", "pero que si no", "le prestas atención"),
    ("abajo", "no vas a arrancar", "con tu marca"),
    ("der", "personal", "nunca", 60.95),
    ("abajo", "estás esperando a comprar", "una mentoría"),
    ("der", "consultoría", "o formación"),
    ("abajo", "de equis personas", "que tienen"),
    ("abajo", "la", "fórmula perfecta"),
    ("abajo", "para poder romperla", "con tu marca personal", 82.55),
    ("abajo", "para crear", "contenido", 86.6),
    ("abajo", "el@86.72 primer", "concepto"),
    ("abajo", "que quiero que", "tengas en cuenta", 88.8),
]
# cámara oscura: (t0, t1, [líneas MAYÚS]) palabra por palabra
OSCURAS = [(0.0, 1.7, ["si querés crear", "contenido"]), (83.85, 85.45, ["no te falta", "absolutamente nada"])]
# tarjetas: (t0, t1, fondo, [(peso, texto, segundo aproximado de la 1.ª palabra)])
TARJETAS = [
    (61.0, 62.7, "oscura", [("fina", "y se llama", 61.0), ("negrita", "RESISTENCIA", 61.81)]),
    (71.6, 72.72, "oscura", [("fina", "porque te falta", 71.6), ("negrita", "TIEMPO", 72.4)]),
    (72.72, 73.62, "crema", [("fina", "te falta", 72.72), ("negrita", "CLARIDAD", 73.28)]),
    (73.62, 75.05, "oscura", [("fina", "te falta", 73.62), ("negrita", "LA ESTRATEGIA", 74.1), ("serif", "perfecta", 74.58)]),
    (89.05, None, "crema", [("fina", "crear por", 89.17), ("serif", "placer", 89.95), ("fina", "y crear por", 90.33),
                            ("negrita", "DINERO", 91.35)]),
]
# título: en un renglón ("junto") y arriba, para que la cabeza tape solo el pie de las letras (juez 19/10/26: con
# "LA" arriba y RESISTENCIA a la altura de la cara se leía "RESIST NCIA"). plan.py avisa si tapa una letra entera.
TITULO = {"t0": 10.15, "t1": 12.5, "lineas": [{"texto": "LA", "color": "#A9D4F5"}, {"texto": "RESISTENCIA", "junto": True}],
          "px": 180, "pos": {"x": 110, "y": 48}, "que_se_ve": "el nombre del concepto que dice"}
DESTELLOS = [10.15, 89.05]
ZOOM = [  # (t0, t1, z, modo[, entra])
    (1.75, 8.3, 1.2, "curva", 2.3), (12.4, 18.5, 1.15, "curva", 0.4), (18.6, 24.12, 1.09, "empuje"),
    (24.12, 32.93, 1.2, "curva", 0.5), (32.93, 37.67, 1.12, "punch"), (37.67, 44.94, 1.2, "curva", 0.5),
    (44.94, 56.69, 1.2, "empuje"), (56.69, 62.7, 1.15, "curva", 0.5), (62.7, 71.7, 1.18, "curva", 0.5),
    (75.0, 86.62, 1.18, "empuje"), (86.62, 89.05, 1.1, "punch"),
]
EFECTOS = [(10.15 - 0.2, "whoosh_aire", -24), (89.05 - 0.2, "brillo_whoosh", -24)]
MUSICA = {"tema": "mixkit-miss-you-592", "desde": None, "entra": 0, "lu": 14.5}

# ---------------------------------------------------------------- medida de letras (Inter variable: opsz, wght)
FUENTES = T / "proyecto/public/fuentes"


def ancho(texto, peso, px):
    if peso == "serif":
        f = ImageFont.truetype(str(FUENTES / "InstrumentSerif-Italic.ttf"), px)
        return f.getlength(texto)
    f = ImageFont.truetype(str(FUENTES / "Inter.ttf"), px)
    f.set_variation_by_axes([32, 300 if peso == "fina" else 800])
    esp = -0.02 if peso == "fina" else -0.045
    return f.getlength(texto) + esp * px * (len(texto) - 1)


def letras_tapadas(tit, pers, lim=0.5):
    """Letras del título 3D que la persona tapa más de la mitad (juez 19/10/26: 'RESIST NCIA' no se lee).
    Proyecta cada letra como en Estilo.tsx (rotateY -20°, perspectiva 1400 al centro; sin el rotateX de 6°)."""
    import math
    import numpy as np
    from PIL import Image
    px, x0, y0 = tit["px"], tit["pos"]["x"], tit["pos"]["y"]
    f = ImageFont.truetype(str(FUENTES / "Inter.ttf"), px)
    f.set_variation_by_axes([32, 900])
    filas = []
    for l in tit["lineas"]:
        if l.get("junto") and filas:
            filas[-1] += " " + l["texto"]
        else:
            filas.append(l["texto"])
    cajas = []   # (letra, palabra, u0, u1, v0, v1) en coordenadas del div rotado
    for i, fila in enumerate(filas):
        u = 0.0
        for pal in fila.split(" "):
            for ch in pal:
                w = f.getlength(ch) - 0.045 * px
                cajas.append((ch, pal, u, u + w, (0.86 * i + 0.067) * px, (0.86 * i + 0.794) * px))
                u += w
            u += 0.18 * px + f.getlength(" ")
    W = max(c[3] for c in cajas)
    H = 0.86 * px * len(filas)
    th, P = math.radians(20), 1400

    def pantalla(u, v):
        xr, zr = u * math.cos(th), u * math.sin(th)
        k = P / (P - zr)
        return x0 + W / 2 + (xr - W / 2) * k, y0 + H / 2 + (v - H / 2) * k

    cx0, cy0 = pers["caja"][0], pers["caja"][1]
    out, cuadros = [], range(max(round(tit["t0"] * FPS), pers["desde"]), min(round(tit["t1"] * FPS), pers["hasta"]), 6)
    alfas = {n: np.array(Image.open(T / f"proyecto/public/media/persona/{n:05d}.webp").getchannel("A")) > 128
             for n in cuadros}
    xs = [pantalla(c[3], v)[0] for c in cajas for v in (c[4], c[5])] + [pantalla(c[2], c[4])[0] for c in cajas]
    ys = [pantalla(u, c[4])[1] for c in cajas for u in (c[2], c[3])]
    if min(xs) < 40 or max(xs) > ANCHO - 40 or min(ys) < 20:
        out.append(f"título: sale del cuadro (x {min(xs):.0f}-{max(xs):.0f}, arriba {min(ys):.0f}): achicar px o mover")
    for ch, pal, u0, u1, v0, v1 in cajas:
        peor = 0.0
        for n, a in alfas.items():
            tap = tot = 0
            for su in np.linspace(u0, u1, 6):
                for sv in np.linspace(v0, v1, 6):
                    X, Y = pantalla(su, sv)
                    ix, iy = int(X - cx0), int(Y - cy0)
                    tot += 1
                    tap += 0 <= iy < a.shape[0] and 0 <= ix < a.shape[1] and bool(a[iy, ix])
            peor = max(peor, tap / tot)
        if peor > lim and ch.isalpha():
            out.append(f"título: la persona tapa el {peor:.0%} de la '{ch}' de {pal}: mover o achicar el título "
                       "(que tape el pie de las letras o el borde de una palabra, no una letra entera)")
    return out


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def main():
    plan = json.load(open(T / "plan.json"))
    c = json.load(open(T / "tmp/cortes.json"))
    ws = json.load(open(T / plan["palabras"]))["words"]
    dur, n = c["dur"], min(round(c["dur"] * FPS), int(c["dur_video"] * FPS))
    errores, avisos = [], []
    pal = []
    for p in c["piezas"]:
        for w in ws:
            if p["desde"] <= (w["start"] + w["end"]) / 2 < p["hasta"]:
                t = p["sal"] + max(w["start"], p["desde"]) - p["desde"]
                t1 = p["sal"] + min(w["end"], p["hasta"]) - p["desde"]
                pal.append({"w": w["word"].strip(), "t": round(t, 3), "t1": round(max(t1, t + 0.05), 3)})
    (T / "palabras.txt").write_text("".join(f"{k:4d}  {w['t']:7.2f}  {w['w']}\n" for k, w in enumerate(pal)))
    N = [norm(w["w"]) for w in pal]

    def buscar(tokens, desde_i):
        """índices de pal para tokens (los forzados con @ quedan None), desde la palabra desde_i"""
        claves = [(norm(x.split("@")[0]), "@" in x) for x in tokens]
        buscadas = [k for k, forz in claves if not forz]
        for i in range(desde_i, len(N) - len(buscadas) + 1):
            if N[i:i + len(buscadas)] == buscadas:
                it = iter(range(i, i + len(buscadas)))
                return [None if forz else next(it) for _, forz in claves], i + len(buscadas)
        return None, desde_i

    def tiempo(palabra, cerca):
        cand = [w for w in pal if norm(w["w"]) == norm(palabra) and abs(w["t"] - cerca) < 1.2]
        return round(min(cand, key=lambda w: abs(w["t"] - cerca))["t"] + ADELANTO, 3) if cand else cerca

    # cara (caras.py en px de 640) -> 1920
    car = json.load(open(T / "tmp/caras.json"))
    k = ANCHO / car["ancho"]
    caras = {int(f): [v * k for v in b] for f, b in car["cajas"].items()}
    med = lambda v: sorted(v)[len(v) // 2]  # noqa: E731
    cx = med([b[0] + b[2] / 2 for b in caras.values()])
    cy = med([b[1] + b[3] / 2 for b in caras.values()])

    def z_en(t):
        for z in ZOOM:
            if z[0] <= t < z[1]:
                return z[2]
        return 1.0

    def pisa_cara(x, y, w, h, t0, t1):
        for f in range(round(t0 * FPS), round(t1 * FPS)):
            b = caras.get(f)
            if not b:
                continue
            b = [b[0] + 0.1 * b[2], b[1], 0.8 * b[2], b[3]]
            z = z_en(f / FPS)
            bx = [cx + (b[0] - cx) * z, cy + (b[1] - cy) * z, b[2] * z, b[3] * z]
            if bx[0] < x + w and bx[0] + bx[2] > x and bx[1] < y + h and bx[1] + bx[3] > y:
                return f
        return None

    # ---------------- subtítulos
    subs, cur = [], 0
    for s in SUBS:
        lugar, l1, l2 = s[0], s[1], s[2]
        tk1, tk2 = l1.replace(",", "").split(), l2.replace(",", "").split()
        idx, cur2 = buscar(tk1 + tk2, cur)
        if idx is None:
            errores.append(f"subtítulo '{l1} / {l2}': no está en palabras.txt (desde la palabra {cur})")
            continue
        cur = cur2
        txt1, txt2 = l1.split(), l2.split()
        def palabras_de(txts, ids):
            out = []
            for tx, i in zip(txts, ids):
                if i is None:
                    w, t = tx.split("@")
                    out.append({"w": w, "t": float(t)})
                else:
                    out.append({"w": tx, "t": round(pal[i]["t"] + ADELANTO, 3)})
            return out
        p1 = palabras_de(txt1, idx[:len(txt1)])
        p2 = palabras_de(txt2, idx[len(txt1):])
        lineas = []
        for peso, ps, texto in (("fina", p1, re.sub(r"@[\d.]+", "", l1)), ("negrita", p2, l2)):
            # en las columnas (izq/der) una frase que no entra grande se parte en 2 renglones (como "Lo / más")
            mx, px0 = LUGAR[lugar]["max"], PX[peso]
            partes = [ps]
            if lugar != "abajo" and len(ps) > 1 and ancho(texto, peso, px0) > 1.1 * mx:
                def anch(g):
                    return ancho(" ".join(w["w"] for w in g), peso, px0)
                c_ = min(range(1, len(ps)), key=lambda i: max(anch(ps[:i]), anch(ps[i:])))
                partes = [ps[:c_], ps[c_:]]
            for g in partes:
                tx = " ".join(w["w"] for w in g)
                px = px0
                a = ancho(tx, peso, px)
                if a > mx:
                    px = int(px * mx / a)
                    a = ancho(tx, peso, px)
                if px < 0.8 * px0:   # juez 19/10/26: bloques a 65 px se ven chicos; Manu usa 2-4 palabras por bloque
                    errores.append(f"subtítulo '{tx}': {px} px, menos del 80 % de {px0} (largo para '{lugar}'): "
                                   "partir el bloque en dos (2-4 palabras por línea)")
                lineas.append({"peso": peso, "px": px, "palabras": g, "_a": a})
        w = round(max(l["_a"] for l in lineas)) + 10
        h = round(sum(l["px"] * (0.98 if l["peso"] == "negrita" else 1.08) for l in lineas))
        L = LUGAR[lugar]
        if lugar == "izq":
            x, y, alin = L["x"], L["y"], "left"
        elif lugar == "der":
            x, y, alin = L["x1"] - w, L["y"], "right"
        else:
            x, y, alin = round(L["cx"] - w / 2), L["y1"] - h, "center"
        for l in lineas:
            del l["_a"]
        ult = idx[-1] if idx[-1] is not None else idx[-2]
        t1 = s[3] if len(s) > 3 else round(pal[ult]["t1"] + ADELANTO + 0.35, 3)
        subs.append({"t0": round(lineas[0]["palabras"][0]["t"], 3), "t1": t1, "x": x, "y": y, "ancho": w,
                     "alin": alin, "lineas": lineas, "_txt": f"{l1.split('@')[0]}... / {l2}"})
    for a_, b_ in zip(subs, subs[1:]):
        a_["t1"] = round(min(a_["t1"], b_["t0"] - 0.03), 3)
    for s in subs:
        if s["t1"] - s["t0"] < 0.5:
            avisos.append(f"subtítulo '{s['_txt']}' dura {s['t1'] - s['t0']:.2f} s")
        f = pisa_cara(s["x"], s["y"], s["ancho"], round(sum(l["px"] for l in s["lineas"])), s["t0"], s["t1"])
        if f is not None:
            avisos.append(f"subtítulo '{s['_txt']}' ({s['t0']:.2f}) pisa la cara en el cuadro {f}")
        if s["x"] < ZONA["x0"] or s["x"] + s["ancho"] > ZONA["x1"]:
            errores.append(f"subtítulo '{s['_txt']}' sale del título seguro")
        alto = sum(l["px"] for l in s["lineas"])
        if s["x"] + s["ancho"] > ZONA["esquinaX"] and s["y"] + alto > ZONA["esquinaY"]:
            avisos.append(f"subtítulo '{s['_txt']}' toca la esquina inferior derecha")
        del s["_txt"]

    # ---------------- recursos
    rec = []
    for t0, t1, lineas in OSCURAS:
        ls = []
        for l in lineas:
            ws_ = l.split()
            cerca = t0 + 0.2
            pl = []
            for w in ws_:
                tt = max(tiempo(w, cerca), t0)
                pl.append({"w": w.upper(), "t": tt})
                cerca = tt + 0.15
            a = ancho(l.upper(), "negrita", 120)
            ls.append({"peso": "negrita", "px": 120 if a < 1500 else int(120 * 1500 / a), "palabras": pl})
        rec.append({"tipo": "oscura", "t0": t0, "t1": t1, "lineas": ls, "que_se_ve": "la frase que dice, sola"})
    for t0, t1, fondo, lineas in TARJETAS:
        ls = []
        for peso, texto, t in lineas:
            px = {"fina": 84, "negrita": 170, "serif": 140}[peso]
            a = ancho(texto.upper() if peso == "negrita" else texto, peso, px)
            if a > 1500:
                px = int(px * 1500 / a)
            ls.append({"peso": peso, "texto": texto, "t": max(t0, tiempo(texto.split()[0], t)), "px": px})
        rec.append({"tipo": "tarjeta", "t0": t0, "t1": t1 if t1 else round(dur, 3), "fondo": fondo, "lineas": ls,
                    "que_se_ve": "las palabras que dice, con la clave en negrita"})
    pers = json.load(open(T / "proyecto/public/media/persona/persona.json"))
    rec.append({"tipo": "titulo3d", **TITULO, "persona": pers})
    for tc in DESTELLOS:
        rec.append({"tipo": "destello", "t0": round(tc - 0.25, 3), "t1": round(tc + 0.25, 3),
                    "que_se_ve": "el cambio de plano"})
    avisos += letras_tapadas(TITULO, pers)
    pf = round(TITULO["t0"] * FPS), round(TITULO["t1"] * FPS)
    if pf[0] < pers["desde"] or pf[1] - 1 > pers["hasta"]:
        errores.append(f"título {TITULO['t0']}-{TITULO['t1']}: el recorte va de {pers['desde']} a {pers['hasta']}")

    zoom = []
    for z in ZOOM:
        d = {"t0": z[0], "t1": z[1], "z": z[2], "modo": z[3]}
        if len(z) > 4:
            d["entra"] = z[4]
        if not 1.0 <= z[2] <= 1.25:
            errores.append(f"zoom {z[0]}: {z[2]} fuera de 1,0-1,25")
        zoom.append(d)

    avisos += B.revisar_efectos(EFECTOS)
    sys.path.insert(0, str(Path.home() / "Claude-bases/musica-sin-copyright"))
    import musica as M
    motivo = M.chequear(MUSICA["tema"], str(T))
    if motivo:
        errores.append(f"música {MUSICA['tema']}: {motivo}")

    datos = {"n": n, "fps": FPS, "subs": subs, "recursos": rec, "zoom": zoom, "cara": {"x": round(cx), "y": round(cy)},
             "efectos": [list(e) for e in EFECTOS], "musica": MUSICA}
    json.dump(datos, open(T / "proyecto/src/datos.json", "w"), ensure_ascii=False, indent=1)
    print(f"datos.json: {dur:.2f} s ({n} cuadros), {len(subs)} subtítulos, {len(rec)} recursos, {len(zoom)} zoom; "
          f"cara en ({cx:.0f}, {cy:.0f})")
    for a_ in avisos:
        print("AVISO", a_)
    if errores:
        sys.exit("ERRORES:\n  " + "\n  ".join(errores))


if __name__ == "__main__":
    main()
