#!/usr/bin/env python3
"""Cuenta clip por clip una secuencia armada con premiere_lote.py contra lo que tenia que quedar: piezas por pista
(plan.json), subtitulos (que este cada uno en su segundo), efectos (efectos.json), V1 = piezas de cortes.txt.
Un subtitulo o pieza que falta suele ser un .mogrt que piso a otro (importMGT ocupa 4,9 s hasta que se recorta).

uso: python3 contar_premiere.py <carpeta_trabajo> "<secuencia>" [<carpeta> "<secuencia>" ...]
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from premiere_lote import Conector, texto  # noqa: E402


def contar(c, T, sec):
    E = T / ("premiere_editable" + os.environ.get("VERSION", ""))
    plan = json.loads((E / "plan.json").read_text())
    subs = json.loads((E / "subtitulos.json").read_text())
    efx = json.loads((E / "efectos.json").read_text()) if (E / "efectos.json").exists() else []
    r = texto(c.js(
        f"var S=null; for(var i=0;i<app.project.sequences.numSequences;i++){{if(app.project.sequences[i].name=={json.dumps(sec)}) S=app.project.sequences[i];}}"
        " if(!S) return 'NO'; var o={v:[],a:[]}; for(var i=0;i<S.videoTracks.numTracks;i++){var t=S.videoTracks[i], l=[];"
        " for(var j=0;j<t.clips.numItems;j++) l.push(Math.round(t.clips[j].start.seconds*100)/100); o.v.push(l);}"
        " for(var i=0;i<S.audioTracks.numTracks;i++) o.a.push(S.audioTracks[i].clips.numItems);"
        " o.mute=S.audioTracks.numTracks>2?S.audioTracks[2].isMuted():false; return JSON.stringify(o);", timeout=120))
    if r == "NO":
        return f"{sec}: NO EXISTE"
    o = json.loads(r)
    problemas = []
    esperado = {}
    for it in plan["items"]:
        esperado.setdefault(it["pista"], []).append(it["ini"])
    for s in subs:
        esperado.setdefault(s["pista"], []).append(s["ini"])
    for p, inis in esperado.items():
        real = o["v"][p] if p < len(o["v"]) else []
        faltan = [t for t in inis if not any(abs(t - x) < 0.05 for x in real)]
        if faltan:
            problemas.append(f"V{p + 1} faltan {len(faltan)} (en {', '.join(f'{t:.2f}' for t in faltan[:6])})")
    n_efx = sum(o["a"][3:])
    if n_efx != len(efx):
        problemas.append(f"efectos {n_efx}/{len(efx)}")
    if o["a"][:3] != [1, 1, 1]:
        problemas.append(f"voz/musica A/B {o['a'][:3]}")
    if not o["mute"]:
        problemas.append("A3 (musica B) sin silenciar")
    total = sum(len(v) for v in esperado.values())
    return f"{sec}: {'OK' if not problemas else 'REVISAR'} ({total} piezas y subtitulos, {len(efx)} efectos)" + \
        ("" if not problemas else " | " + " | ".join(problemas))


def main(args):
    c = Conector()
    for T, sec in zip(args[0::2], args[1::2]):
        print(contar(c, Path(T).expanduser(), sec), flush=True)
    c.p.kill()


if __name__ == "__main__":
    main(sys.argv[1:])
