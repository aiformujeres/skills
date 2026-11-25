#!/usr/bin/env python3
"""Transcripción palabra por palabra de VOZ (config.py) por Groq (whisper-large-v3, la nube: no carga la Mac), con la
caché y el candado de ~/Claude-bases/kit-cortes/transcripcion_comun.py. --local = Whisper MLX (solo si Groq falla).
python3 transcribir.py [--pisar] [--local]
  -> palabras/voz_large.json {text, segments, words: [{word, start, end}], motor} en tiempo de VOZ
  -> palabras/indices.txt  "i  voz_ini  voz_fin  cám_ini  palabra" (para elegir TOMAS en tomas.py; cám = voz - DESFASE)
Los bordes los afina cortar.py por energía: los tiempos de Whisper/Groq pueden venir corridos 0,3-0,6 s."""
import json, sys
from pathlib import Path

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
from comun import AQUI, VOZ, DESFASE

d = AQUI / "palabras"; d.mkdir(exist_ok=True)
out = d / "voz_large.json"
if out.exists() and "--pisar" not in sys.argv:
    print("ya está", out, "(--pisar para rehacerla)")
else:
    sys.path.insert(0, str(Path.home() / "Claude-bases" / "kit-cortes"))
    import transcripcion_comun as TC
    motor = "local" if "--local" in sys.argv else "groq"
    r = TC.transcribir(VOZ, modelo="whisper-large-v3", idioma="es", motor=motor)
    words = [{"word": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in r["words"]]
    segs = [{"start": round(s["start"], 3), "end": round(s["end"], 3), "text": s["text"]} for s in r.get("segments", [])]
    json.dump({"text": r["text"], "segments": segs, "words": words, "motor": r.get("motor", motor)},
              open(out, "w"), ensure_ascii=False, indent=0)
W = json.load(open(out))["words"]
with open(d / "indices.txt", "w") as f:
    for i, w in enumerate(W):
        f.write(f"{i:5d} {w['start']:8.2f} {w['end']:8.2f} {w['start'] - DESFASE:8.2f}  {w['word']}\n")
print(len(W), "palabras ->", out, "y", d / "indices.txt")
