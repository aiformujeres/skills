#!/usr/bin/env python3
"""Mide las fuentes de public/fuentes (.ttf/.otf) y rehace dos archivos de src/:
- anchos.json: avance de cada letra en em (sin kerning), por "<familia> <peso>[ italic]". Lo usa medirTexto() de
  zona.ts para medir igual en node y en el render (chequear, cajas de plan.json).
  Además "_alto": {clave: [x-height, cap-height]} en em (alto de la "x" y la "H") y "_tinta": {clave: {letra: em}} =
  tinta de cada letra y número (A-Z a-z 0-9) sobre la línea de base (yMax del glifo; i/j sin el punto = x-height).
  chequear() de zona.ts mide la letra visible (>= 40 px) como _tinta() de chequeo.py (misma cuenta): la letra más
  alta del texto sin acentos (mayúscula, número o ascendente; sin descendentes). Todo minúsculas sin ascendentes
  ("a", "ese") = x-height.
- fuentes.json: [{familia, peso, italica, archivo}]. fuentes.ts carga todas con loadFont().
Fuente nueva: copiar el .ttf a public/fuentes, correr esto y usar su familia (la que imprime) en LETRA de estilo.ts.
uso: ~/.local/share/demucs-venv/bin/python scripts/anchos.py   (necesita fontTools; si no, otro python que lo tenga)
"""
import json
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

P = Path(__file__).resolve().parent.parent
FUENTES = P / "public" / "fuentes"
# ASCII imprimible + Latin-1 (acentos, ñ, ¿¡) + comillas y rayas tipográficas
LETRAS = [chr(c) for c in range(32, 127)] + [chr(c) for c in range(0xA1, 0x100)] + list("…—–“”’")
# letras y números para la tinta (los acentos no cuentan: se mide la letra base)
TINTA = [chr(c) for c in range(ord("A"), ord("Z") + 1)] + [chr(c) for c in range(ord("a"), ord("z") + 1)] + list("0123456789")


def nombre(t):
    n = t["name"]
    familia = n.getDebugName(16) or n.getDebugName(1)
    peso = t["OS/2"].usWeightClass
    italica = bool(t["OS/2"].fsSelection & 1) or bool(t["head"].macStyle & 2)
    return familia, peso, italica


def main():
    anchos = {"_": "Avance de cada letra en em (fontTools, sin kerning), de public/fuentes. Lo usa medirTexto() de zona.ts "
                   "para estimar sin canvas. Lo rehace scripts/anchos.py."}
    lista, altos, tintas = [], {}, {}
    for f in sorted(list(FUENTES.glob("*.ttf")) + list(FUENTES.glob("*.otf"))):
        t = TTFont(f)
        familia, peso, italica = nombre(t)
        clave = f"{familia} {peso}{' italic' if italica else ''}"
        if clave in anchos:
            raise SystemExit(f"anchos: {f.name} repite {clave!r} (ya está en otra fuente)")
        cmap, hmtx, em = t.getBestCmap(), t["hmtx"], t["head"].unitsPerEm
        anchos[clave] = {c: round(hmtx[cmap[ord(c)]][0] / em, 3) for c in LETRAS if ord(c) in cmap}
        gs = t.getGlyphSet()

        def alto(c):
            b = BoundsPen(gs)
            gs[cmap[ord(c)]].draw(b)
            return round(b.bounds[3] / em, 4)
        altos[clave] = [alto("x"), alto("H")]
        # igual que _tinta() de chequeo.py
        tintas[clave] = {c: (alto("x") if c in "ij" else alto(c)) for c in TINTA if ord(c) in cmap}
        lista.append({"familia": familia, "peso": peso, "italica": italica, "archivo": f.name})
        print(f"{f.name:34} -> {{familia: \"{familia}\", peso: {peso}{', italica: true' if italica else ''}}}"
              f"  ({len(anchos[clave])} letras)")
    anchos["_alto"] = altos
    anchos["_tinta"] = tintas
    (P / "src" / "anchos.json").write_text(json.dumps(anchos, ensure_ascii=False))
    (P / "src" / "fuentes.json").write_text(json.dumps(lista, ensure_ascii=False, indent=1) + "\n")
    print(f"src/anchos.json y src/fuentes.json: {len(lista)} fuentes")


if __name__ == "__main__":
    main()
