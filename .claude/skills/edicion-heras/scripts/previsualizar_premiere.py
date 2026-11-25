#!/usr/bin/env python3
"""Renderiza la vista previa (barra verde) de varias secuencias, una por una, para que el usuario las revise sin trabas.

uso: python3 previsualizar_premiere.py "<secuencia 1>" [...]    |    python3 previsualizar_premiere.py --todas
renderAll bloquea el puente mientras dura (la llamada corta a los 45 s): se espera a que la carpeta de
previsualizaciones deje de crecer y a que Premiere vuelva a contestar antes de pasar a la siguiente.
Antes, cada secuencia tiene que tener previewCodec ProRes Proxy 540x960 (premiere_lote.py lo deja asi).
"""
import json, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from premiere_lote import Conector, texto  # noqa: E402

PREVIEWS = Path.home() / "Documents/Adobe/Premiere Pro/26.0"


def tam_previews():
    r = subprocess.run(["du", "-sk", str(PREVIEWS)], capture_output=True, text=True).stdout.split()
    return int(r[0]) if r else 0


def responde(c):
    r = c.js("return 'ok';", timeout=60)
    return "ok" in json.dumps(r)


def main(nombres):
    c = Conector()
    r = c.js("var o=[]; for(var i=0;i<app.project.sequences.numSequences;i++){var s=app.project.sequences[i];"
             " o.push({n:String(s.name), id:String(s.sequenceID)});} return JSON.stringify(o);")
    lista = r if isinstance(r, list) else json.loads(r if isinstance(r, str) else r.get("result", "[]"))
    ids = {s["n"]: s["id"] for s in lista}
    if nombres == ["--todas"]:
        nombres = sorted(n for n in ids if n[:2].isdigit())
    for n in nombres:
        t0 = time.time(); antes = tam_previews()
        r = c.js(f"var s=null; for(var i=0;i<app.project.sequences.numSequences;i++){{if(app.project.sequences[i].sequenceID=={json.dumps(ids[n])}) s=app.project.sequences[i];}}"
                 " app.project.openSequence(s.sequenceID); app.enableQE(); qe.project.getActiveSequence().renderAll(); return 'render';", timeout=900)
        quieto, ultimo = 0, tam_previews()
        while quieto < 3:
            time.sleep(8)
            ahora = tam_previews()
            quieto = quieto + 1 if ahora == ultimo else 0
            ultimo = ahora
        while not responde(c):
            time.sleep(10)
        print(f"{n}: previsualizacion +{(ultimo - antes) / 1024:.0f} MB en {time.time() - t0:.0f} s", flush=True)
    c.js("app.project.save(); return 'guardado';")
    c.p.kill()


if __name__ == "__main__":
    main(sys.argv[1:])
