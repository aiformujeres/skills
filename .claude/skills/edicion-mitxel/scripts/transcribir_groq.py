#!/usr/bin/env python3
"""Puente de transcripción con Groq (regla de Leandro: nada de Whisper local) para el corte de edicion-mateo.
Hace lo mismo que edicion-mateo/scripts/transcribir.py pero con motor="groq" de ~/Claude-bases/kit-cortes/
transcripcion_comun.py (caché por huella: el mismo audio no se paga dos veces). Deja el mismo formato que mateo:
  <mateo>/trabajo/palabras/voz_large.json {text, segments, words: [{word, start, end}], motor} en tiempo de VOZ
  <mateo>/trabajo/palabras/indices.txt    "i  voz_ini  voz_fin  cám_ini  palabra" (para elegir TOMAS en tomas.py)
uso: python3 transcribir_groq.py <carpeta del proyecto mateo>/trabajo [--pisar]
OJO: Groq a veces pega o corre un poco las palabras (por eso mateo lo dejó local); revisar indices.txt al elegir tomas.
"""
import json, sys
from pathlib import Path

pos = [a for a in sys.argv[1:] if not a.startswith("--")]
if not pos:
    sys.exit(__doc__)
T = Path(pos[0]).expanduser().resolve()
if not (T / "comun.py").exists():
    sys.exit(f"{T} no es la carpeta trabajo/ de un proyecto de edicion-mateo (falta comun.py; correr su nuevo.py)")
sys.path.insert(0, str(T))
from comun import VOZ, DESFASE  # noqa: E402

d = T / "palabras"
d.mkdir(exist_ok=True)
out = d / "voz_large.json"
if out.exists() and "--pisar" not in sys.argv:
    print("ya está", out, "(--pisar para rehacerla)")
else:
    sys.path.insert(0, str(Path.home() / "Claude-bases" / "kit-cortes"))
    import transcripcion_comun as TC
    r = TC.transcribir(VOZ, modelo="whisper-large-v3", idioma="es", motor="groq")
    words = [{"word": w["word"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in r["words"]]
    segs = [{"start": round(s["start"], 3), "end": round(s["end"], 3), "text": s["text"]} for s in r["segments"]]
    json.dump({"text": r["text"], "segments": segs, "words": words, "motor": "groq " + str(r.get("modelo", "large-v3"))},
              open(out, "w"), ensure_ascii=False, indent=0)
W = json.load(open(out))["words"]
with open(d / "indices.txt", "w") as f:
    for i, w in enumerate(W):
        f.write(f"{i:5d} {w['start']:8.2f} {w['end']:8.2f} {w['start'] - DESFASE:8.2f}  {w['word']}\n")
print(len(W), "palabras ->", out, "y", d / "indices.txt")
