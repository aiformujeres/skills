#!/usr/bin/env python3
"""Arma los .jsx que colocan la secuencia editable en Premiere, en tandas chicas, para correrlos con
execute_extendscript:  {"script": "(function(){$.evalFile('<ruta>.jsx'); return __res;})()"}

uso: python tandas_jsx.py <carpeta_editable> "<nombre de la secuencia>" <carpeta_tandas>

Lee plan.json (editable_premiere.py), subtitulos.json y efectos.json (efectos_premiere.py) y deja:
  0_preparar.jsx        saca de la secuencia los .mov que se reemplazan y el pista_efectos.wav de A4
  1_png_NN.jsx          importa los PNG al bin "Editable - imagenes" (de a 10)
  2_clips_NN.jsx        tarjetas, iconos y textos (de a 5: Premiere se traba con mas si la Mac esta justa)
  3_subs_NN.jsx         subtitulos nativos (de a 8)
  4_efectos_NN.jsx      importa y coloca los efectos (de a 24)
Cada archivo es solo ASCII (acentos como \\u) y deja el resultado en la global __res.
Antes de correr 2_ hay que tener las pistas de video creadas (plan.json -> "pistas" + 1 para subtitulos) y antes
de 4_ las de audio (hasta la mayor "pista" de efectos.json).
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from editable_premiere import colocar_jsx  # noqa: E402


def ascii_js(s):
    return "".join(c if ord(c) < 128 else "\\u%04x" % ord(c) for c in s)


def envolver(cuerpo, secuencia):
    guarda = (f"if(app.project.activeSequence.name!={json.dumps(secuencia)}) "
              "return 'SECUENCIA ACTIVA EQUIVOCADA: '+app.project.activeSequence.name;\n")
    return ascii_js("__res=(function(){\n" + guarda + cuerpo + "\n})()")


# con varios videos en el mismo proyecto cada uno usa sus bins (PREFIJO="V03 " -> "V03 Editable - imagenes")
BIN_IMG = os.environ.get("PREFIJO", "") + "Editable - imagenes"
BIN_EFX = os.environ.get("PREFIJO", "") + "Editable - efectos"


def main(carpeta, secuencia, salida):
    carpeta, salida = Path(carpeta), Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    plan = json.loads((carpeta / "plan.json").read_text())
    claves = ["tipo", "ruta", "pista", "ini", "fin", "x", "y", "entra", "sale", "pop", "nombre", "kb"]

    fuera = json.dumps(plan["reemplazados"])
    (salida / "0_preparar.jsx").write_text(envolver(
        f"var s=app.project.activeSequence, m={{}}, L={fuera}, n=0; for(var i=0;i<L.length;i++) m[L[i]]=1;\n"
        "for(var v=0;v<s.videoTracks.numTracks;v++){var t=s.videoTracks[v]; for(var i=t.clips.numItems-1;i>=0;i--){"
        "if(m[String(t.clips[i].name)]===1){t.clips[i].remove(false,false); n++;}}}\n"
        "var a=s.audioTracks[3], e=0; for(var i=a.clips.numItems-1;i>=0;i--){if(String(a.clips[i].name)=='pista_efectos.wav'){a.clips[i].remove(false,false); e++;}}\n"
        "return 'sacados '+n+' graficos y '+e+' pista de efectos';", secuencia))

    pngs = sorted({it["ruta"] for it in plan["items"] if it["tipo"] == "png"})
    for k, i in enumerate(range(0, len(pngs), 10)):
        (salida / f"1_png_{k:02d}.jsx").write_text(envolver(
            "var r=app.project.rootItem, b=null; for(var i=0;i<r.children.numItems;i++){if(r.children[i].name=='" + BIN_IMG + "') b=r.children[i];}"
            " if(!b) b=r.createBin('" + BIN_IMG + "');\n"
            f"var ok=app.project.importFiles({json.dumps(pngs[i:i + 10])}, true, b, false); app.project.save();\n"
            "return 'import '+ok+' en bin '+b.children.numItems;", secuencia))

    def tandas(items, prefijo, tam):
        items = [{k: it.get(k) for k in claves} for it in items]
        for k, i in enumerate(range(0, len(items), tam)):
            js = colocar_jsx(items[i:i + tam])          # "(function(){...})()"
            cuerpo = js[len("(function(){"):-len("})()")]
            (salida / f"{prefijo}_{k:02d}.jsx").write_text(envolver(cuerpo, secuencia))

    tandas(plan["items"], "2_clips", 5)
    if (carpeta / "subtitulos.json").exists():
        tandas(json.loads((carpeta / "subtitulos.json").read_text()), "3_subs", 8)

    if (carpeta / "efectos.json").exists():
        ef = json.loads((carpeta / "efectos.json").read_text())
        for k, i in enumerate(range(0, len(ef), 24)):
            lote = ef[i:i + 24]
            (salida / f"4_efectos_{k:02d}.jsx").write_text(envolver(
                "var r=app.project.rootItem, b=null; for(var i=0;i<r.children.numItems;i++){if(r.children[i].name=='" + BIN_EFX + "') b=r.children[i];}"
                " if(!b) b=r.createBin('" + BIN_EFX + "');\n"
                f"var ok=app.project.importFiles({json.dumps([x['ruta'] for x in lote])}, true, b, false);\n"
                f"var L={json.dumps([{'n': x['nombre'], 'p': x['pista'], 't': x['ini']} for x in lote])}, s=app.project.activeSequence, mal=[];\n"
                "for(var k=0;k<L.length;k++){var it=null; for(var j=0;j<b.children.numItems;j++){if(b.children[j].name==L[k].n) it=b.children[j];}"
                " if(!it){mal.push(L[k].n); continue;} var t=new Time(); t.seconds=L[k].t; s.audioTracks[L[k].p].overwriteClip(it, t.ticks);}\n"
                "return 'import '+ok+' colocados '+(L.length-mal.length)+'/'+L.length+(mal.length?' | faltan '+mal.join(', '):'');",
                secuencia))
    print("\n".join(sorted(p.name for p in salida.glob("*.jsx"))))


if __name__ == "__main__":
    main(*sys.argv[1:4])
