#!/usr/bin/env python3
"""Pelo y silueta de la cabeza de Persona fuera de la cara, por cuadro, para chequear() de zona.ts (texto sobre el pelo y
a 40 px de la silueta). La misma cuenta que _pelo() de chequeo.py: máscara de base24/mascaras a 1/4 (270x405, INTER_AREA,
> 127), sin nada debajo del mentón (boca.json menton_px) y sin la cara (caras.json cara_px, de su borde de arriba al
mentón). Guarda src/siluetas.json: {"escala": 4, "cuadros": [[fila, x0, x1, fila, x0, x1, ...], ...]} = tramos de
máscara por fila, en px del crudo /4 ([x0, x1) en columnas). Solo hace falta correrlo si cambia la base.
uso: ~/.local/share/demucs-venv/bin/python scripts/siluetas.py
"""
import json
from pathlib import Path

import cv2
import numpy as np

P = Path(__file__).resolve().parent.parent
B = P / "public" / "base24"
CW, CH, K = 1080, 1620, 4


def main():
    boca = json.load(open(B / "boca.json"))["cuadros"]
    caras = json.load(open(B / "caras.json"))["cuadros"]
    out = []
    for f in range(len(boca)):
        m = cv2.imread(str(B / "mascaras" / f"{f + 1:04d}.png"), cv2.IMREAD_GRAYSCALE)
        if m is None:
            raise SystemExit(f"siluetas: falta mascaras/{f + 1:04d}.png")
        m = cv2.resize(m, (CW // K, CH // K), interpolation=cv2.INTER_AREA) > 127
        cx, cy, cw, chh = caras[f]["cara_px"]
        yb = boca[f]["menton_px"][1] + boca[f]["menton_px"][3]
        m[int(yb / K):] = False
        m[int(cy / K):int(yb / K), int(cx / K):int((cx + cw) / K)] = False
        runs = []
        for r in np.nonzero(m.any(1))[0]:
            row = np.concatenate([[0], m[r].astype(np.int8), [0]])
            d = np.diff(row)
            for a, b in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]):
                runs += [int(r), int(a), int(b)]
        out.append(runs)
    (P / "src" / "siluetas.json").write_text(json.dumps({"escala": K, "cuadros": out}, separators=(",", ":")))
    print(f"src/siluetas.json: {len(out)} cuadros, {sum(len(r) for r in out) // 3} tramos")


if __name__ == "__main__":
    main()
