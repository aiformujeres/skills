#!/usr/bin/env python3
"""Aprende de las correcciones de Leandro (idea del metodo chengfeng-videocut, investigacion del 29/09/26).

Compara cada secuencia de Premiere, tal como la dejo el, contra lo que armo el motor (plan.json, subtitulos.json y
efectos.json de la carpeta premiere_editable* mas nueva) y anota cada diferencia en
~/.claude/skills/edicion-heras/aprendizaje/correcciones.jsonl. Tambien se anotan las correcciones que pide en el
chat. `resumen` agrupa por tipo y propone una regla cuando la misma correccion aparece 3 veces o mas; la regla entra
a la skill solo con su OK.

uso: python3 aprender.py premiere <carpeta_video> "<secuencia>" [<carpeta> "<secuencia>" ...]
     python3 aprender.py chat "<tipo>" "<que corrigio>" [cliente] [video]
     python3 aprender.py resumen
Solo lee Premiere (no cambia nada). Correr antes de exportar, cuando el ya reviso la tanda.
"""
import datetime, json, math, os, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

APR = Path.home() / ".claude/skills/edicion-heras/aprendizaje"
LOG = APR / "correcciones.jsonl"
PROP = APR / "reglas_propuestas.md"
MINIMO = 3          # repeticiones para proponer regla
TOL_T = 0.05        # s
TOL_PX = 12         # px

# ExtendScript: vuelca la secuencia (clips de video y audio, posicion, texto de los .mogrt y nivel del audio)
JS = r"""
var S=null; for(var i=0;i<app.project.sequences.numSequences;i++){if(app.project.sequences[i].name==%s) S=app.project.sequences[i];}
if(!S) return 'NO';
var W=S.frameSizeHorizontal, H=S.frameSizeVertical;
// por matchName: Premiere esta en espanol y los displayName cambian ("Movimiento", "Nivel")
function comp(c, mn){ for(var k=0;k<c.components.numItems;k++) if(c.components[k].matchName==mn) return c.components[k]; return null; }
function vec(co){ if(!co) return null; for(var p=0;p<co.properties.numItems;p++){ try{ var v=co.properties[p].getValue();
  if(v && v.length==2 && typeof v[0]=='number') return [v[0],v[1]]; }catch(e){} } return null; }
function num(co, k){ try{ var v=co.properties[k].getValue(); return (typeof v=='number')?v:null; }catch(e){ return null; } }
var o={v:[],a:[],W:W,H:H};
for(var i=0;i<S.videoTracks.numTracks;i++){ var t=S.videoTracks[i], l=[];
  for(var j=0;j<t.clips.numItems;j++){ var c=t.clips[j], mo=comp(c,'AE.ADBE Motion'), tx=comp(c,'AE.ADBE Text');
    var mp=vec(mo), tp=vec(tx), pos=null;
    if(tp && mp) pos=[tp[0]*W+(mp[0]-0.5)*W, tp[1]*H+(mp[1]-0.5)*H]; else if(mp) pos=[mp[0]*W, mp[1]*H];
    l.push({n:c.name, s:c.start.seconds, e:c.end.seconds, i:c.inPoint.seconds, off:(c.disabled===true),
            pos:pos, esc:num(mo,1), texto:(tx!=null)}); }
  o.v.push(l); }
for(var i=0;i<S.audioTracks.numTracks;i++){ var t=S.audioTracks[i], l=[];
  for(var j=0;j<t.clips.numItems;j++){ var c=t.clips[j]; l.push({n:c.name, s:c.start.seconds, e:c.end.seconds, lv:num(comp(c,'Internal Volume Stereo'),1)}); }
  o.a.push({mute:t.isMuted(), c:l}); }
return JSON.stringify(o);
"""


def carpeta_plan(T):
    cands = sorted(T.glob("premiere_editable*"), key=lambda p: p.stat().st_mtime)
    return cands[-1] if cands else None


def db(v):
    try:
        return round(20 * math.log10(float(v)) + 15, 1) if v and float(v) > 0 else None
    except Exception:
        return None


def sub_en(subs, t):
    for s in subs:
        if s["ini"] - 0.01 <= t < s["fin"]:
            return s.get("txt") or " ".join(s.get("nombre", "").split()[2:])
    return ""


def comparar(sec, T, o):
    """Diferencias entre la secuencia real (o) y lo que armo el motor."""
    E = carpeta_plan(T)
    plan = json.loads((E / "plan.json").read_text())
    subs = json.loads((E / "subtitulos.json").read_text())
    efx = json.loads((E / "efectos.json").read_text()) if (E / "efectos.json").exists() else []
    dif = []

    def anotar(tipo, t, detalle):
        dif.append({"tipo": tipo, "t": round(t, 2), "detalle": detalle, "contexto": sub_en(subs, t)})

    # graficos y textos: cada item del plan tiene que estar en su pista y su segundo
    esperado = [(it["pista"], it) for it in plan["items"]] + [(s["pista"], dict(s, tipo_sub=True)) for s in subs]
    usados = set()
    for p, it in esperado:
        real = o["v"][p] if p < len(o["v"]) else []
        cand = [(abs(c["s"] - it["ini"]), k, c) for k, c in enumerate(real) if (p, k) not in usados]
        cand = [x for x in cand if x[0] < 0.6]
        nombre = it.get("nombre", "")
        clase = "subtitulo" if it.get("tipo_sub") else it.get("capa", "grafico")
        if not cand:
            anotar(f"{clase}_borrado", it["ini"], f"saco '{nombre}' (V{p + 1})")
            continue
        _, k, c = min(cand, key=lambda x: x[0])
        usados.add((p, k))
        if abs(c["s"] - it["ini"]) > TOL_T:
            anotar(f"{clase}_movido_en_tiempo", it["ini"], f"'{nombre}' entra {c['s'] - it['ini']:+.2f} s")
        if abs(c["e"] - it["fin"]) > TOL_T:
            anotar(f"{clase}_duracion", it["ini"], f"'{nombre}' termina {c['e'] - it['fin']:+.2f} s")
        if c["off"]:
            anotar(f"{clase}_apagado", it["ini"], f"apago '{nombre}'")
        if c["pos"] and it.get("x") is not None and it.get("y") is not None and not it.get("tipo_sub"):
            dx, dy = c["pos"][0] - it["x"], c["pos"][1] - it["y"]
            if abs(dx) > TOL_PX or abs(dy) > TOL_PX:
                anotar(f"{clase}_movido_en_pantalla", it["ini"], f"'{nombre}' {dx:+.0f} px en x, {dy:+.0f} px en y")
        if c.get("esc") is not None and abs(c["esc"] - 100) > 1:
            anotar(f"{clase}_tamano", it["ini"], f"'{nombre}' al {c['esc']:.0f} %")
    for p, real in enumerate(o["v"]):
        if p == 0:
            continue
        for k, c in enumerate(real):
            if (p, k) not in usados and not c["n"].lower().startswith(("hablante", "grafico_")):
                anotar("agregado", c["s"], f"agrego '{c['n']}' en V{p + 1} ({c['s']:.2f}-{c['e']:.2f})")

    # camara (V1): huecos o recortes en la capa del hablante
    v1 = sorted(o["v"][0], key=lambda c: c["s"]) if o["v"] else []
    for a, b in zip(v1, v1[1:]):
        if b["s"] - a["e"] > TOL_T:
            anotar("corte_hueco", a["e"], f"hueco de {b['s'] - a['e']:.2f} s en la camara")
        salto = (b["i"] - a["i"]) - (b["s"] - a["s"])
        if abs(salto) > TOL_T:
            anotar("corte_cambiado", b["s"], f"en la union la camara salta {salto:+.2f} s del material")
        if a["off"]:
            anotar("corte_apagado", a["s"], f"apago la camara {a['s']:.2f}-{a['e']:.2f}")

    # audio: voz, musica A y B en A1-A3; efectos desde A4
    nombres = ["voz", "musica A", "musica B"]
    for k, nom in enumerate(nombres):
        if k < len(o["a"]):
            for c in o["a"][k]["c"]:
                d = db(c["lv"])
                if d is not None and abs(d) > 0.5:
                    anotar(f"volumen_{nom.replace(' ', '_')}", c["s"], f"{nom} a {d:+.1f} dB")
    if len(o["a"]) > 1 and len(o["a"]) > 2 and o["a"][1]["mute"] and not o["a"][2]["mute"]:
        anotar("musica_B_elegida", 0, "apago la musica A y prendio la B")
    reales = [c for t in o["a"][3:] for c in t["c"]]
    for ef in efx:
        t0 = ef.get("ini", ef.get("t", 0))
        if not any(abs(c["s"] - t0) < 0.08 for c in reales):
            anotar("efecto_borrado", t0, f"saco el efecto '{ef.get('archivo', ef.get('nombre', ''))}'")
    for c in reales:
        d = db(c["lv"])
        if d is not None and abs(d) > 0.5:
            anotar("volumen_efecto", c["s"], f"efecto '{c['n']}' a {d:+.1f} dB")
    return dif


def guardar(regs):
    APR.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a") as f:
        for r in regs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def cliente_de(T):
    for p in [T] + list(T.parents):
        if " - " in p.name and "edicion" in p.name.lower():
            return p.name.split(" - ")[0]
    return T.parent.name


def premiere(args):
    from premiere_lote import Conector, texto
    c = Conector()
    hoy = datetime.date.today().isoformat()
    for T, sec in zip(args[0::2], args[1::2]):
        T = Path(T).expanduser()
        r = texto(c.js(JS % json.dumps(sec), timeout=180))
        if r == "NO":
            print(f"{sec}: no existe en el proyecto abierto"); continue
        o = json.loads(r)
        dif = comparar(sec, T, o)
        regs = [dict(d, fecha=hoy, origen="premiere", cliente=cliente_de(T), video=sec) for d in dif]
        if not os.environ.get("SECO"):
            guardar(regs)
        print(f"{sec}: {len(dif)} diferencias")
        for d in dif[:25]:
            print(f"   {d['t']:6.2f}  {d['tipo']:28} {d['detalle']}  | {d['contexto']}")
    c.p.kill()
    resumen([])


def chat(args):
    tipo, detalle = args[0], args[1]
    cliente = args[2] if len(args) > 2 else ""
    video = args[3] if len(args) > 3 else ""
    guardar([{"fecha": datetime.date.today().isoformat(), "origen": "chat", "tipo": tipo, "detalle": detalle,
              "cliente": cliente, "video": video, "t": None, "contexto": ""}])
    print("anotado:", tipo)


def resumen(_):
    if not LOG.exists():
        print("sin correcciones anotadas"); return
    regs = [json.loads(x) for x in LOG.read_text().splitlines() if x.strip()]
    por = defaultdict(list)
    for r in regs:
        por[r["tipo"]].append(r)
    lineas = ["# Reglas propuestas (se repiten 3 veces o mas; entran a la skill solo con el OK de Leandro)", ""]
    print(f"\n{len(regs)} correcciones anotadas, {len(por)} tipos")
    for tipo, rs in sorted(por.items(), key=lambda x: -len(x[1])):
        videos = sorted({r.get("video", "") for r in rs if r.get("video")})
        marca = "PROPONER REGLA" if len(rs) >= MINIMO and not any(r.get("ya_es_regla") for r in rs) else ""
        print(f"   {len(rs):3}  {tipo:30} {len(videos)} videos  {marca}")
        if marca:
            lineas.append(f"## {tipo} ({len(rs)} veces, {len(videos)} videos)")
            for r in rs[:8]:
                lineas.append(f"- {r.get('video', '')} {r.get('t') if r.get('t') is not None else ''}: {r['detalle']}"
                              + (f" (\"{r['contexto']}\")" if r.get("contexto") else ""))
            lineas.append("")
    APR.mkdir(parents=True, exist_ok=True)
    PROP.write_text("\n".join(lineas) + "\n")
    print(f"propuestas en {PROP}")


if __name__ == "__main__":
    {"premiere": premiere, "chat": chat, "resumen": resumen}[sys.argv[1]](sys.argv[2:])
