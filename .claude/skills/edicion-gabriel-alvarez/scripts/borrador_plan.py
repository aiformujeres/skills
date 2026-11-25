#!/usr/bin/env python3
"""Borrador de plan.py desde el corte (tmp/palabras_g.json de pausas.py). No pisa plan.py: escribe
tmp/plan_borrador.py (DESTELLO_PALABRA, IMAGENES, BLOQUES) e imagenes_ia/frases_borrador.tsv (frase de cada imagen,
escena vacía para escribirla LITERAL con {EL}). Revisar a mano y pasar a plan.py / frases.tsv.
python3 borrador_plan.py [--historia 0.70] [--cada 2.3]
- Destello: inicio de frase más cerca del 70 % (dentro de 63-75 %).
- Imágenes: en inicios de frase o coma, una cada ~2,3 s (mín. 1,6, máx. 2,8), solo antes del destello.
- Bloques: 3-7 palabras, cortando en la puntuación; clave = la palabra más larga que no sea de relleno."""
import json, sys

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
import comun as CM


def arg(n, d):
    return float(sys.argv[sys.argv.index(n) + 1]) if n in sys.argv else d


HIST, CADA = arg("--historia", 0.70), arg("--cada", 2.3)
pal = json.load(open(CM.PALABRAS))
DUR = pal[-1]["f"] + 0.2
FIN = ".?!…"
RELLENO = {"que", "porque", "cuando", "entonces", "también", "nosotros", "ustedes", "ellos", "estoy", "estaba",
           "estamos", "tienen", "tenemos", "esto", "esta", "este", "todos", "todas", "cómo", "como", "sobre", "hacia"}
corte = lambda k: k == 0 or pal[k - 1]["w"].rstrip()[-1:] in FIN
coma = lambda k: k > 0 and pal[k - 1]["w"].rstrip()[-1:] in ",;:"

# destello
cand = [k for k in range(len(pal)) if corte(k) and 0.63 <= pal[k]["t"] / DUR <= 0.75] or \
       [k for k in range(len(pal)) if corte(k)]
dest = min(cand, key=lambda k: abs(pal[k]["t"] / DUR - HIST))

# imágenes
imgs, ult = [0], 0.0
for k in range(1, dest):
    t = pal[k]["t"]
    if (corte(k) or coma(k)) and t - ult >= 1.6 and (t - ult >= CADA or corte(k)) and pal[dest]["t"] - t >= 1.2:
        imgs.append(k); ult = t
    elif t - ult > 2.8 and pal[dest]["t"] - t >= 1.2:
        imgs.append(k); ult = t

# bloques
bloques, i = [], 0
while i < len(pal):
    j = i
    while j + 1 < len(pal) and j - i < 6 and not (j - i >= 2 and pal[j]["w"].rstrip()[-1:] in FIN + ",;:") \
            and j + 1 != dest:
        j += 1
    sel = [k for k in range(i, j + 1) if pal[k]["w"].strip(".,;:?!¿¡…").lower() not in RELLENO] or list(range(i, j + 1))
    bloques.append((i, j, max(sel, key=lambda k: len(pal[k]["w"].strip(".,;:?!¿¡…")))))
    i = j + 1

texto = lambda a, b: " ".join(p["w"] for p in pal[a:b])
lineas = [f'"""Borrador de plan.py (borrador_plan.py): revisar y pasar a plan.py. Duración {DUR:.1f} s, destello en '
          f'{pal[dest]["t"]:.2f} s ({pal[dest]["t"] / DUR * 100:.0f} %), {len(imgs)} imágenes '
          f'(una cada {pal[dest]["t"] / len(imgs):.2f} s)."""', "",
          f"DESTELLO_PALABRA = {dest}   # {texto(dest, dest + 6)}", "", "IMAGENES = ["]
for n, k in enumerate(imgs, 1):
    lineas.append(f'    {{"id": "ia{n:02d}", "palabra": {k}, "n": {n}, "semilla": 11}},   # {pal[k]["t"]:.2f} {texto(k, k + 6)}')
lineas += ["]", "", "BLOQUES = ["]
for a, b, c in bloques:
    lineas.append(f"    ({a}, {b}, {c}),   # {texto(a, b + 1)}  [{pal[c]['w']}]" + ("   <- moral" if a == dest else ""))
lineas.append("]")
(CM.TMP / "plan_borrador.py").write_text("\n".join(lineas) + "\n")
fin = imgs[1:] + [dest]
with open(CM.AQUI / "imagenes_ia/frases_borrador.tsv", "w") as f:
    f.write("n\tpalabra\tfrase\tescena\n")
    for n, (k, k2) in enumerate(zip(imgs, fin), 1):
        f.write(f"{n}\t{k}\t{texto(k, k2)}\t{{EL}} ...\n")
print(f"destello palabra {dest} ({pal[dest]['t'] / DUR * 100:.0f} %) · {len(imgs)} imágenes · {len(bloques)} bloques")
print("->", CM.TMP / "plan_borrador.py", "y", CM.AQUI / "imagenes_ia/frases_borrador.tsv")
