#!/usr/bin/env python3
"""Para escribir el plan: la transcripcion con tiempos del crudo.
uso: python palabras.py <T> texto [t0 t1]      lineas de ~12 palabras con el segundo de cada una
     python palabras.py <T> buscar "frase"     donde aparece la frase (segundo de inicio y fin)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from comun import norm, palabras

T = Path(sys.argv[1]); modo = sys.argv[2]
plan = json.load(open(T / "plan.json")) if (T / "plan.json").exists() else {}
ws = palabras(T, plan)
if modo == "texto":
    t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0; t1 = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
    sel = [w for w in ws if t0 <= w["start"] <= t1]
    for i in range(0, len(sel), 12):
        print("  ".join(f"{w['word']}@{w['start']:.2f}" for w in sel[i:i + 12]))
elif modo == "buscar":
    q = [norm(x) for x in " ".join(sys.argv[3:]).split() if norm(x)]
    n = [norm(w["word"]) for w in ws]
    hay = 0
    for i in range(len(ws) - len(q) + 1):
        if n[i:i + len(q)] == q:
            hay += 1
            print(f"{ws[i]['start']:.2f} a {ws[i + len(q) - 1]['end']:.2f}: " +
                  " ".join(w["word"] for w in ws[max(0, i - 4):i + len(q) + 6]))
    if not hay:
        print("no aparece (probar con menos palabras)")
else:
    sys.exit(__doc__)
