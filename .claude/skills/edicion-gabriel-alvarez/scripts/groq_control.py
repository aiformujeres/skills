#!/usr/bin/env python3
"""Control de palabras y pausas con Groq (nube, no Whisper local) sobre el mp4 final.
python3 groq_control.py [video.mp4]   (por defecto comun.SALIDA)
Compara las palabras de Groq con tmp/palabras_g.json (lo que debería decir) y lista las pausas >= 350 ms
(Gabriel: 0). Salidas: control/<VERSION>/groq.json y control/<VERSION>/groq_comparacion.txt."""
import difflib, json, re, sys, unicodedata
from pathlib import Path

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
sys.path.insert(0, str(Path.home() / "Claude-bases/kit-cortes"))
import transcripcion_comun as T
import comun as CM

V = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else CM.SALIDA
if not V.exists():
    sys.exit(f"no está {V}")
CM.CONTROL.mkdir(parents=True, exist_ok=True)
d = T.transcribir(str(V), motor="groq")
json.dump(d, open(CM.CONTROL / "groq.json", "w"), ensure_ascii=False, indent=1)


def n(w):
    return re.sub(r"[^a-zñ0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())


ref = [x for x in (n(p["w"]) for p in json.load(open(CM.PALABRAS))) if x]
ws = d["words"]
g = [x for x in (n(w.get("word", w.get("w", ""))) for w in ws) if x]
sm = difflib.SequenceMatcher(None, ref, g, autojunk=False)
out = [f"{V.name} · motor {d.get('motor', '?')}",
       f"corte {len(ref)} palabras · Groq {len(g)} · coinciden {sum(b.size for b in sm.get_matching_blocks())}"]
for op, a1, a2, b1, b2 in sm.get_opcodes():
    if op != "equal":
        out.append(f"{op}: corte[{a1}] '{' '.join(ref[a1:a2])}' -> groq '{' '.join(g[b1:b2])}'")
pausas = [(round(ws[k]["end"], 2), round(ws[k + 1]["start"] - ws[k]["end"], 2))
          for k in range(len(ws) - 1) if ws[k + 1]["start"] - ws[k]["end"] >= 0.35]
out.append(f"pausas >= 350 ms: {len(pausas)} {pausas}  (Gabriel: 0)")
(CM.CONTROL / "groq_comparacion.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
print("->", CM.CONTROL / "groq_comparacion.txt")
