#!/usr/bin/env python3
"""Pasa los tiempos de un video Casaubon al corte nuevo, sin re-transcribir ni reescribir el plan a mano.

uso: python3 correr_tiempos.py <T> <cortes_viejo.txt>
     (<T>/salida/cortes.txt ya es el corte nuevo: correr después de `heras.py --solo-audio`)
Cada segundo viejo → pieza vieja → mismo instante del crudo → pieza nueva. Si ese instante del crudo ya no está en el
corte nuevo, va al borde más cercano (y se avisa).
Toca: casaubon/palabras.json (t, f, t1), casaubon/palabras_ajustes.json (t, cerca), los números con decimales del
plan.py desde `iniciar(` (pantallas, bloques, pistas de w(), SFX, largos; no toca px=, db= enteros ni negativos) y
casaubon/encuadre.json (cortes_toma, dur). Copia tmp/voz.wav y tmp/musica_bus.wav a casaubon/. Deja backups *.antes-corte.
"""
import json, re, shutil, sys
from pathlib import Path

T = Path(sys.argv[1]).expanduser().resolve()
C = T / "casaubon"


def piezas(txt):
    P = []
    for l in Path(txt).read_text().splitlines():
        m = re.match(r"\s*([\d.]+)\s+crudo\s+([\d.]+)-\s*([\d.]+)", l)
        if m:
            P.append(tuple(float(g) for g in m.groups()))
    tot = float(re.search(r"total\s+([\d.]+)", Path(txt).read_text()).group(1))
    return P, tot


VIE, _ = piezas(sys.argv[2])
NUE, TOT = piezas(T / "salida/cortes.txt")
fuera = []


def a_crudo(t):
    for i, (o, a, b) in enumerate(VIE):
        fin = VIE[i + 1][0] if i + 1 < len(VIE) else o + (b - a) + 99
        if o - 1e-6 <= t < fin:
            return a + (t - o)
    return VIE[0][1] + t


def mapear(t):
    c = a_crudo(t)
    for o, a, b in NUE:
        if a - 1e-6 <= c <= b + 1e-6:
            return round(o + (c - a), 3)
    # el instante salió del corte: al borde más cercano
    d, o, a, b = min((min(abs(c - a), abs(c - b)), o, a, b) for o, a, b in NUE)
    r = round(o if abs(c - a) <= abs(c - b) else o + (b - a), 3)
    fuera.append((t, r))
    return r


def guardar(p, txt):
    shutil.copy(p, str(p) + ".antes-corte")
    p.write_text(txt)


# palabras
for nom, campos in (("palabras.json", ("t", "f", "t1")), ("palabras_ajustes.json", ("t", "cerca"))):
    p = C / nom
    if p.exists():
        W = json.load(open(p))
        for w in W:
            for k in campos:
                if isinstance(w.get(k), (int, float)):
                    w[k] = mapear(w[k])
        guardar(p, json.dumps(W, ensure_ascii=False, indent=1))
if (C / "palabras.json").exists():
    W = json.load(open(C / "palabras.json"))
    (C / "palabras.txt").write_text("\n".join(f'{w["t"]:7.2f}  {w["w"]}' for w in W) + "\n")

# plan.py: decimales positivos desde iniciar(, fuera de comentarios
p = C / "plan.py"
if p.exists():
    L, dentro, n = p.read_text().splitlines(), False, 0
    for i, l in enumerate(L):
        if "iniciar(" in l:
            dentro = True
        if not dentro:
            continue
        cod, sep, com = l.partition("#") if not re.search(r"[\"'][^\"']*#", l) else (l, "", "")

        def rep(m):
            global n
            n += 1
            return f"{mapear(float(m.group(1))):.3f}".rstrip("0").rstrip(".")
        L[i] = re.sub(r"(?<![\w.\-#])(\d+\.\d+)(?![\w.])", rep, cod) + sep + com
    guardar(p, "\n".join(L) + "\n")
    print(f"plan.py: {n} segundos pasados al corte nuevo")

# encuadre y audio
p = C / "encuadre.json"
if p.exists():
    E = json.load(open(p))
    E["cortes_toma"] = [round(o, 3) for o, a, b in NUE[1:]]
    E["dur"] = TOT
    guardar(p, json.dumps(E, ensure_ascii=False, indent=1))
for f in ("voz.wav", "musica_bus.wav"):
    if (T / "tmp" / f).exists():
        shutil.copy(T / "tmp" / f, C / f)
print(f"corte viejo {len(VIE)} piezas → nuevo {len(NUE)} piezas, {TOT} s")
for t, r in fuera:
    print(f"AVISO: {t:.3f} quedó fuera del corte nuevo, va a {r:.3f}: mirar esa línea del plan")
