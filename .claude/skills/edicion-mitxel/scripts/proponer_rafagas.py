#!/usr/bin/env python3
"""Propone dónde van las ráfagas de archivo, el quiebre y el final, desde tmp/palabras.json, como en De4F:
  - la primera entra a los ~4-6,5 s; después una cada ~16,5 s (entre ráfagas, al menos 5 s de charla);
  - cada una dura 4,5-7 s (ideal 5,5); ninguna en los últimos ~12 s antes de la última palabra (~12,5 s del video);
  - ENTRA en el arranque de una palabra con peso precedida por un artículo ("una recaída", "un cambio", "el accionar",
    "las herramientas": la primera imagen ilustra esa palabra); si no hay, una palabra larga; si no, cualquier palabra;
  - SALE en un borde de palabra cerca de los 5,5 s; gana el fin de frase con pausa larga (vuelve a la cámara con la
    palabra que sigue a la pausa, como R3 de la v4 en 'mal, | no te digo').
  - quiebre: borde de frase más cercano al 46 % del video, entre la 2.a y la 3.a ráfaga; termina en la entrada de la 3.a.
  - final: fin de la palabra anterior a la última oración (ahí el pad sube y corta).
  Sonidos por orden: estatica, pico, bloques, riser (la música está hecha para 4; con otra cantidad, revisar).
Con la v4 da 5,91 / 20,02 / 38,38 / 51,09 (las de la v4). Es una propuesta: leer el texto y corregir en plan.json.
uso: python3 proponer_rafagas.py <proyecto> [--escribir]   (o una ruta a palabras.json en vez del proyecto)
     --escribir: pone rafagas (entra, sale, sonido), quiebre y final en plan.json; respeta mundo/busquedas/imagenes
                 que ya estén en ráfagas con el mismo id.
"""
import json, re, sys
from pathlib import Path

ART = {"un", "una", "el", "la", "los", "las", "unos", "unas"}
VACIAS = {"que", "como", "cómo", "para", "pero", "porque", "cuando", "donde", "este", "esta", "esto", "estos", "estas",
          "ese", "esa", "eso", "estoy", "estás", "está", "estamos", "están", "tengo", "tiene", "tenemos", "también",
          "entonces", "siempre", "nunca", "mucho", "mucha", "muchos", "muchas", "todos", "todas", "todo", "toda",
          "ahora", "después", "antes", "sobre", "desde", "hasta", "entre", "contra", "sin", "con", "aunque", "mismo"}
PRIMERA = (4.0, 6.5)
CADA = 16.5
DUR = (4.5, 7.0, 5.5)            # mínimo, máximo, ideal
COLA = 12.0                      # sin ráfagas en los últimos segundos (contados desde la última palabra)
SEPARA = 5.0                     # charla mínima entre ráfagas
SONIDOS = ["estatica", "pico", "bloques", "riser"]


def limpia(w):
    return re.sub(r"[.,;:!?¿¡\"“”…]", "", w).lower()


def main():
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not pos:
        sys.exit(__doc__)
    ruta = Path(pos[0]).expanduser().resolve()
    P = ruta if ruta.is_dir() else None
    fpal = P / "tmp/palabras.json" if P else ruta
    pal = json.loads(fpal.read_text())
    n = len(pal)
    D = max(w["f"] for w in pal)
    # bordes de frase: después de la palabra i hay puntuación o pausa
    fin_frase = [bool(re.search(r"[.,;:!?…]$", w["w"])) or (i + 1 < n and pal[i + 1]["t"] - w["f"] >= 0.25) or i == n - 1
                 for i, w in enumerate(pal)]

    def nivel(i):
        """3: palabra con peso después de artículo · 2: palabra larga · 1: cualquier palabra"""
        w = limpia(pal[i]["w"])
        peso = len(w) >= 5 and w not in VACIAS
        if peso and i > 0 and limpia(pal[i - 1]["w"]) in ART:
            return 3
        if len(w) >= 6 and w not in VACIAS:
            return 2
        return 1

    raf, prev = [], None
    while True:
        if prev is None:
            lo, hi, ideal = PRIMERA[0], PRIMERA[1], 5.0
        else:
            lo, ideal = prev[1] + SEPARA, prev[0] + CADA
            hi = ideal + 3.0
        hi = min(hi, D - COLA - DUR[0])
        if lo > hi:
            break
        ideal = min(max(ideal, lo), hi)
        cand = [i for i, w in enumerate(pal) if lo <= w["t"] <= hi]
        if not cand:
            break
        mejor = max(nivel(i) for i in cand)
        i0 = min((i for i in cand if nivel(i) == mejor), key=lambda i: abs(pal[i]["t"] - ideal))
        t0 = pal[i0]["t"]
        # salida: borde de palabra en [t0+4,5, t0+7] y antes de la cola
        tope = min(t0 + DUR[1], D - COLA)
        bordes = []                                  # (t, premio): el fin de frase con pausa larga gana
        for j in range(i0, n):
            if fin_frase[j] and j + 1 < n:           # fin de frase: se vuelve con la palabra que sigue
                pausa = max(0.0, pal[j + 1]["t"] - pal[j]["f"])
                premio = min(1.5, 1.5 * pausa) + (0.3 if re.search(r"[.,;:!?…]$", pal[j]["w"]) else 0)
                bordes.append((pal[j + 1]["t"], premio))
            bordes.append((pal[j]["f"], 0.0))
            if j + 1 < n:
                bordes.append((pal[j + 1]["t"], 0.0))
        bordes = [b for b in bordes if t0 + DUR[0] <= b[0] <= tope]
        if not bordes:
            break
        t1 = min(bordes, key=lambda b: abs(b[0] - (t0 + DUR[2])) - b[1])[0]
        raf.append((round(t0, 2), round(t1, 2), pal[i0]["w"]))
        prev = (t0, t1)

    out = {}
    for k, (a, b, w) in enumerate(raf):
        out[f"R{k + 1}"] = {"entra": a, "sale": b, "sonido": SONIDOS[k] if k < 4 else "estatica"}
        print(f"R{k + 1}: {a:6.2f} - {b:6.2f} ({b - a:4.2f} s)  entra con '{limpia(w)}'  sonido {out[f'R{k + 1}']['sonido']}")
    quiebre = final = None
    if len(raf) >= 3:
        lo, hi = raf[1][1] + 2, raf[2][0] - 3
        bq = [pal[i]["f"] for i in range(n) if fin_frase[i] and lo <= pal[i]["f"] <= hi]
        if bq:
            quiebre = [round(min(bq, key=lambda t: abs(t - 0.46 * D)), 2), raf[2][0]]
            print(f"quiebre: {quiebre[0]:.2f} - {quiebre[1]:.2f} (se van los graves; hasta la entrada de R3)")
    orac = [i for i in range(n - 1) if re.search(r"[.!?…]$", pal[i]["w"])]
    if orac:
        final = round(pal[orac[-1]]["f"], 1)
        print(f"final: {final:.1f} (antes de la última oración: '{' '.join(w['w'] for w in pal[orac[-1] + 1:])}')")
    if len(raf) != 4:
        print(f"AVISO: salieron {len(raf)} ráfagas; la música (componer.py) necesita una de cada sonido: {SONIDOS}")
    if "--escribir" in sys.argv:
        if not P:
            sys.exit("--escribir necesita la carpeta del proyecto")
        fp = P / "plan.json"
        pl = json.loads(fp.read_text())
        viejo = pl.get("rafagas", {})
        for rid, r in out.items():
            for k in ("mundo", "busquedas", "imagenes"):
                r[k] = viejo.get(rid, {}).get(k, "" if k == "mundo" else [])
        pl["rafagas"] = out
        if quiebre:
            pl["quiebre"] = quiebre
        if final:
            pl["final"] = final
        fp.write_text(json.dumps(pl, ensure_ascii=False, indent=1) + "\n")
        print(f"escrito en {fp}")


main()
