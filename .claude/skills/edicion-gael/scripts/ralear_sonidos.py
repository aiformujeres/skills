#!/usr/bin/env python3
"""Ralea los sonidos: lee <proyecto>/trabajo/sonidos/e<N>.json y escribe <proyecto>/trabajo/sonidos_ralo/ (veredicto del 06:
"todo super acelerado más que fluido"; con GAP 0,28 el 06 quedó en 146 sonidos, 2,9 por segundo).
Quedan todos los viajes y golpes. Los chicos se eligen por prioridad (encaje, clic, interruptor, chispa, deslizador,
curva, corte, tecleo) y entra uno solo si no hay otro chico ni golpe a menos de GAP s.
uso: python3 ralear_sonidos.py [GAP (0.28)] [--proyecto <dir>]  (proyecto: --proyecto, la variable PROYECTO o la carpeta actual)
Después: mezcla.py --sonidos trabajo/sonidos_ralo (o SONIDOS_DIR=trabajo/sonidos_ralo)."""
import argparse, json, os, re, sys
from pathlib import Path
ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
ap.add_argument("gap", nargs="?", type=float, default=0.28, help="s mínimos entre un sonido chico y otro chico o golpe")
ap.add_argument("--proyecto", default=None, help="carpeta del proyecto (si no, la variable PROYECTO o la carpeta actual)")
args = ap.parse_args()
R = Path(args.proyecto or os.environ.get("PROYECTO") or os.getcwd()).expanduser().resolve()
GAP = args.gap
PRI = ["encaje", "clic", "interruptor", "chispa", "deslizador", "curva", "corte", "tecleo"]
ENT = R / "trabajo" / "sonidos"
INDICE = R / "remotion/src/escenas3d/indice.ts"
if not ENT.is_dir(): sys.exit(f"no existe la carpeta de sonidos: {ENT}")
m = re.search(r"export const TOTAL\s*=\s*(\d+)", INDICE.read_text()) if INDICE.is_file() else None
if not m: sys.exit(f"no se pudo leer TOTAL de {INDICE}")
DUR = int(m.group(1)) / 30                                   # s del video (30 cps)
OUT = R / "trabajo" / "sonidos_ralo"; OUT.mkdir(exist_ok=True)
tot0 = tot1 = 0
for f in sorted(ENT.glob("e*.json")):
    a = json.loads(f.read_text()); tot0 += len(a)
    fijos = [x for x in a if x["tipo"] in ("viaje", "golpe")]
    ancla = lambda x: x["t"] + (0.8 * x["dur"] if x["tipo"] == "curva" else 0)
    elegidos = [x for x in fijos if x["tipo"] == "golpe"]
    chicos = sorted([x for x in a if x["tipo"] not in ("viaje", "golpe")], key=lambda x: (PRI.index(x["tipo"]) if x["tipo"] in PRI else 9, x["t"]))
    for x in chicos:
        if all(abs(ancla(x) - ancla(y)) >= GAP for y in elegidos):
            elegidos.append(x)
    res = sorted([x for x in fijos if x["tipo"] == "viaje"] + elegidos, key=lambda x: x["t"])
    tot1 += len(res)
    (OUT / f.name).write_text(json.dumps(res, ensure_ascii=False, indent=1))
print(f"GAP {GAP}: {tot0} -> {tot1} sonidos ({tot0 / DUR:.1f}/s -> {tot1 / DUR:.1f}/s en {DUR:.1f} s) | {OUT}")
