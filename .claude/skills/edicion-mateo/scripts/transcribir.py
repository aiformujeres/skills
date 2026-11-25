#!/usr/bin/env python3
"""Transcripción palabra por palabra de VOZ (config.py) con Whisper large-v3 en MLX (local, sin gasto).
~/.local/share/whisper-venv/bin/python transcribir.py [--pisar]
  -> palabras/voz_large.json {text, segments, words: [{word, start, end}], motor} en tiempo de VOZ
  -> palabras/indices.txt  "i  voz_ini  voz_fin  cám_ini  palabra" (para elegir TOMAS en tomas.py; cám = voz - DESFASE)"""
import json, sys

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
from comun import AQUI, VOZ, DESFASE

d = AQUI / "palabras"; d.mkdir(exist_ok=True)
out = d / "voz_large.json"
if out.exists() and "--pisar" not in sys.argv:
    print("ya está", out, "(--pisar para rehacerla)")
else:
    # 10/10/26: sigue LOCAL a propósito (oido.py usa la duración de cada palabra y cortar.py los tiempos; Groq pega
    # las palabras), pero por el módulo común: candado de la Mac (2 Whisper a la vez) y caché por huella del audio.
    # Mismos parámetros que antes (sin temperatura: la de mlx por defecto).
    from pathlib import Path
    sys.path.insert(0, str(Path.home() / "Claude-bases" / "kit-cortes"))
    import transcripcion_comun as TC
    r = TC.transcribir(VOZ, modelo="whisper-large-v3", idioma="es", motor="local", temperatura_local=None)
    words = [{"word": w["word"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in r["words"]]
    segs = [{"start": round(s["start"], 3), "end": round(s["end"], 3), "text": s["text"]} for s in r["segments"]]
    json.dump({"text": r["text"], "segments": segs, "words": words, "motor": "mlx large-v3"},
              open(out, "w"), ensure_ascii=False, indent=0)
W = json.load(open(out))["words"]
with open(d / "indices.txt", "w") as f:
    for i, w in enumerate(W):
        f.write(f"{i:5d} {w['start']:8.2f} {w['end']:8.2f} {w['start'] - DESFASE:8.2f}  {w['word']}\n")
print(len(W), "palabras ->", out, "y", d / "indices.txt")
