#!/usr/bin/env python3
"""Trae el corte hecho con edicion-mateo (pasos 1-3: nuevo.py, transcribir_groq.py, tomas.py + cortar.py) al proyecto:
  <mateo>/trabajo/tmp/piezas.json         -> <proyecto>/tmp/piezas.json  ([inicio en la salida, desde, hasta] en s del crudo)
  <mateo>/trabajo/tmp/palabras_linea.json -> <proyecto>/tmp/palabras.json ([{w, t, f}] en tiempo de salida; sin "i")
  <mateo>/trabajo/tmp/voz.wav             -> <proyecto>/tmp/voz.wav     (voz cortada, 48 kHz)
Si plan.json no tiene crudo, le pone el CRUDO de config.py de mateo (los tiempos de piezas.json son de ese archivo).
uso: python3 corte.py <proyecto> <carpeta del proyecto mateo>/trabajo
"""
import json, shutil, sys
from pathlib import Path

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
if len(pos) < 2:
    sys.exit(__doc__)
P, M = Path(pos[0]).expanduser().resolve(), Path(pos[1]).expanduser().resolve()
T = P / "tmp"
T.mkdir(parents=True, exist_ok=True)
for f in ("piezas.json", "palabras_linea.json", "voz.wav"):
    if not (M / "tmp" / f).exists():
        sys.exit(f"falta {M / 'tmp' / f}: correr cortar.py de edicion-mateo antes")
shutil.copy2(M / "tmp/piezas.json", T / "piezas.json")
shutil.copy2(M / "tmp/voz.wav", T / "voz.wav")
pal = json.loads((M / "tmp/palabras_linea.json").read_text())
pal = [{"w": w["w"], "t": w["t"], "f": w["f"]} for w in pal]
(T / "palabras.json").write_text(json.dumps(pal, ensure_ascii=False))
# si se rehizo el corte, lo que dependía del corte viejo queda viejo
for f in ("caras.json", "camara.mp4"):
    (T / f).unlink(missing_ok=True)

fp = P / "plan.json"
if fp.exists():
    pl = json.loads(fp.read_text())
    if not pl.get("crudo"):
        sys.path.insert(0, str(M))
        from comun import CRUDO  # noqa: E402
        pl["crudo"] = str(CRUDO)
        fp.write_text(json.dumps(pl, ensure_ascii=False, indent=1) + "\n")
        print(f"plan.json: crudo = {CRUDO}")
piezas = json.loads((T / "piezas.json").read_text())
dur = piezas[-1][0] + piezas[-1][2] - piezas[-1][1]
print(f"corte: {len(piezas)} piezas, {dur:.2f} s, {len(pal)} palabras -> {T}")
print("texto:", " ".join(w["w"] for w in pal))
