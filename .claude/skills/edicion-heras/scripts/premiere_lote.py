#!/usr/bin/env python3
"""Arma en Premiere la secuencia editable de un video sin pasar por la "premium" (tanda de 10 videos, 29/09/26).

Antes, desde la carpeta de trabajo del video (ver SKILL.md, paso B con EDITABLE=1):
  premiere/proyecto.xml + capas.json   (capas_premiere.py con EDITABLE=1)
  premiere_editable/                   (stems_premiere.py, editable_premiere.py, efectos_premiere.py, tandas_jsx.py)

uso: python3 premiere_lote.py <carpeta_trabajo> "<secuencia>" "<prefijo>" [paso_desde]
pasos: importar, pistas, audio, tandas, ajustes. Deja premiere_editable/lote.log y lote_estado.json (retoma solo).
Habla con el conector por stdio con un solo proceso (ppro.py abre uno por llamada).
"""
from __future__ import annotations

import glob, json, os, select, subprocess, sys, time
from pathlib import Path

PASOS = ["importar", "pistas", "audio", "tandas", "ajustes"]
PUENTE = Path("/tmp/premiere-mcp-bridge")


class Conector:
    def __init__(self):
        env = dict(os.environ)
        cfg = json.load(open(os.path.expanduser("~/.claude.json")))["mcpServers"]["premiere-pro"]
        env.update(cfg.get("env", {}))
        self.p = subprocess.Popen(["premiere-pro-mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, env=env, text=True, bufsize=1)
        self.n = 0
        self._rpc("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                                 "clientInfo": {"name": "premiere_lote", "version": "1"}})
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        self.p.stdin.flush()

    def _rpc(self, metodo, params, timeout=150):
        self.n += 1
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.n, "method": metodo, "params": params}) + "\n")
        self.p.stdin.flush()
        t = time.time()
        while time.time() - t < timeout:
            r, _, _ = select.select([self.p.stdout], [], [], 0.5)
            if r:
                linea = self.p.stdout.readline()
                if linea.strip().startswith("{"):
                    o = json.loads(linea)
                    if o.get("id") == self.n:
                        return o
        return {"error": "timeout local"}

    def tool(self, nombre, args, timeout=150):
        o = self._rpc("tools/call", {"name": nombre, "arguments": args}, timeout)
        res = o.get("result", o)
        if isinstance(res, dict) and "content" in res:
            txt = "".join(c.get("text", "") for c in res["content"])
            try:
                return json.loads(txt)
            except Exception:
                return {"texto": txt}
        return res

    def invoke(self, nombre, args, timeout=150):
        return self.tool("invoke_tool", {"name": nombre, "arguments": args}, timeout)

    def js(self, cuerpo, timeout=150):
        """cuerpo: codigo que termina en return; devuelve el texto que devolvio."""
        r = self.invoke("execute_extendscript", {"script": "(function(){" + cuerpo + "})()"}, timeout)
        return r

    def evalfile(self, ruta, timeout=150):
        return self.js(f"$.evalFile({json.dumps(str(ruta))}); return __res;", timeout)


def texto(r):
    if isinstance(r, str):          # por stdio execute_extendscript devuelve el texto suelto (JSON de un string)
        return r
    if isinstance(r, dict):
        for k in ("result", "data", "texto", "output", "value"):
            if k in r and not isinstance(r[k], (dict, list)):
                return str(r[k])
        if isinstance(r.get("result"), dict):
            return json.dumps(r["result"], ensure_ascii=False)
    return json.dumps(r, ensure_ascii=False)   # sin cortar: lo que devuelve JSON.stringify llega ya parseado


def fallo(r):
    s = json.dumps(r, ensure_ascii=False)
    return ('"success": false' in s or "timed out" in s or "bridge_unavailable" in s or "timeout local" in s
            or "SECUENCIA ACTIVA EQUIVOCADA" in s or "ERR " in s
            # 29/09: con la Mac apretada importMGT a veces no deja el clip ("no quedo"); repetir la tanda lo arregla
            or "no quedo" in s or "sin item" in s)


def esperar_puente(log, max_s=600):
    """Despues de un corte: esperar a que el latido del puente vuelva a moverse."""
    t0 = time.time()
    while time.time() - t0 < max_s:
        try:
            hb = json.loads((PUENTE / "bridge-heartbeat.json").read_text())
            if time.time() * 1000 - hb.get("t", 0) < 8000:
                return True
        except Exception:
            pass
        time.sleep(5)
    log(f"el puente no volvio en {max_s} s")
    return False


def main(carpeta, secuencia, prefijo, desde=None):
    T = Path(carpeta).expanduser()
    E = T / ("premiere_editable" + os.environ.get("VERSION", ""))
    estado_f = E / "lote_estado.json"
    estado = json.loads(estado_f.read_text()) if estado_f.exists() else {"hechos": []}
    if desde:
        estado["hechos"] = [h for h in estado["hechos"] if not (h in PASOS and PASOS.index(h) >= PASOS.index(desde))
                            and not (desde in ("tandas",) and h.endswith(".jsx"))]
    logf = open(E / "lote.log", "a")

    def log(m):
        linea = time.strftime("%H:%M:%S ") + m
        print(linea, flush=True); logf.write(linea + "\n"); logf.flush()

    def hecho(clave):
        estado["hechos"].append(clave); estado_f.write_text(json.dumps(estado, indent=1))

    c = Conector()
    v = c.tool("verify_premiere_connection", {"launchIfNeeded": False})
    if v.get("status") != "connected":
        log("sin conexion: " + json.dumps(v, ensure_ascii=False)[:400]); sys.exit(2)
    log(f"conectado a {v.get('project', {}).get('name')} | {secuencia}")

    plan = json.loads((E / "plan.json").read_text())
    efx = json.loads((E / "efectos.json").read_text()) if (E / "efectos.json").exists() else []
    need_v = plan["pistas"] + 1
    need_a = max([3] + [e["pista"] + 1 for e in efx])
    guarda = f"var S=null; for(var i=0;i<app.project.sequences.numSequences;i++){{if(app.project.sequences[i].name=={json.dumps(secuencia)}) S=app.project.sequences[i];}}"

    def activar():
        r = c.js(guarda + " if(!S) return 'NO EXISTE'; app.project.openSequence(S.sequenceID); app.project.activeSequence=S;"
                 " return 'activa '+app.project.activeSequence.name+' | V'+S.videoTracks.numTracks+' A'+S.audioTracks.numTracks+' | '+S.sequenceID;")
        return texto(r)

    # ---------------- importar el XML (V1 hablante + los .mov que siguen siendo video)
    if "importar" not in estado["hechos"]:
        ya = activar()
        if "NO EXISTE" in ya:
            r = c.invoke("import_fcp_xml", {"filePath": str(T / ("premiere" + os.environ.get("VERSION", "")) / "proyecto.xml")}, timeout=300)
            log("import_fcp_xml: " + json.dumps(r, ensure_ascii=False)[:300])
            if fallo(r): esperar_puente(log)
            ya = activar()
        log(ya)
        if "NO EXISTE" in ya: log("no aparecio la secuencia"); sys.exit(3)
        hecho("importar")
    info = activar()
    for _ in range(5):
        if "activa " in info: break
        esperar_puente(log); time.sleep(3); info = activar()
    log(info)
    seq_id = info.split("| ")[-1].strip()

    # ---------------- pistas: se agregan todas antes de poner audio (add_track de audio las pone arriba de A1)
    if "pistas" not in estado["hechos"]:
        for tipo, necesita, campo in (("video", need_v, "videoTracks"), ("audio", need_a, "audioTracks")):
            for _ in range(40):
                n = int(texto(c.js(guarda + f" return String(S.{campo}.numTracks);")).strip('"') or 0)
                if n >= necesita: break
                r = c.invoke("add_track", {"sequenceId": seq_id, "trackType": tipo, "position": "above"})
                if fallo(r):
                    # 29/09: un corte del puente de 1 s dejaba "Sequence not found" y el armado se frenaba entero
                    log("add_track: " + json.dumps(r)[:200])
                    esperar_puente(log); time.sleep(3)
                    seq_id = activar().split("| ")[-1].strip()
            n = int(texto(c.js(guarda + f" return String(S.{campo}.numTracks);")).strip('"') or 0)
            log(f"pistas de {tipo}: {n}/{necesita}")
            if n < necesita: log("faltan pistas"); sys.exit(6)
        hecho("pistas")

    # ---------------- voz A1, musica A A2, musica B A3 (silenciada)
    if "audio" not in estado["hechos"]:
        stems = [str(E / f) for f in ("pista_voz.wav", "pista_musica_A.wav", "pista_musica_B.wav")]
        nombre_bin = prefijo + "Audio"
        r = c.js(guarda + f"""
 var r=app.project.rootItem, b=null; for(var i=0;i<r.children.numItems;i++){{if(r.children[i].name=={json.dumps(nombre_bin)}) b=r.children[i];}}
 if(!b) b=r.createBin({json.dumps(nombre_bin)});
 if(b.children.numItems<3) app.project.importFiles({json.dumps(stems)}, true, b, false);
 var L=['pista_voz.wav','pista_musica_A.wav','pista_musica_B.wav'], ok=0, t=new Time(); t.seconds=0;
 for(var k=0;k<3;k++){{ for(var j=0;j<b.children.numItems;j++){{ if(b.children[j].name==L[k]){{ S.audioTracks[k].overwriteClip(b.children[j], t.ticks); ok++; }} }} }}
 S.audioTracks[2].setMute(1); app.project.save();
 return 'audio '+ok+'/3, A3 silenciada='+S.audioTracks[2].isMuted();""", timeout=200)
        log(texto(r))
        if fallo(r) or "3/3" not in json.dumps(r): log("revisar audio"); sys.exit(4)
        hecho("audio")

    # ---------------- tandas: PNG, clips, subtitulos, efectos
    if "tandas" not in estado["hechos"]:
        jsx = sorted(glob.glob(str(E / "tandas" / "[1234]_*.jsx")))
        desde_guardado = 0
        for f in jsx:
            nombre = Path(f).name
            if nombre in estado["hechos"]: continue
            activar()
            t0 = time.time()
            r = c.evalfile(f, timeout=200)
            msg = texto(r)
            if fallo(r):
                log(f"{nombre}: CORTE {msg[:200]}")
                esperar_puente(log)
                time.sleep(10)
                activar()
                r = c.evalfile(f, timeout=200)   # colocar pisa en el mismo lugar: repetir no duplica en la linea
                msg = texto(r)
                if fallo(r):
                    log(f"{nombre}: FALLO OTRA VEZ {msg[:300]}"); sys.exit(5)
            log(f"{nombre} ({time.time() - t0:.0f}s): {msg[:220]}")
            hecho(nombre)
            desde_guardado += 1
            if desde_guardado >= 3:
                c.js("app.project.save(); return 'guardado';", timeout=200); desde_guardado = 0
        c.js("app.project.save(); return 'guardado';", timeout=200)
        hecho("tandas")

    # ---------------- vista previa liviana (ProRes Proxy 540x960)
    if "ajustes" not in estado["hechos"]:
        r = c.js(guarda + " var st=S.getSettings(); st.previewCodec='apco'; st.previewFrameWidth=540; st.previewFrameHeight=960;"
                 " S.setSettings(st); app.project.save(); var n=0; for(var i=0;i<S.videoTracks.numTracks;i++) n+=S.videoTracks[i].clips.numItems;"
                 " var a=0; for(var i=0;i<S.audioTracks.numTracks;i++) a+=S.audioTracks[i].clips.numItems;"
                 " return 'clips video '+n+' | audio '+a+' | A3 silenciada='+S.audioTracks[2].isMuted();")
        log(texto(r))
        hecho("ajustes")
    log("listo " + secuencia)
    c.p.kill()


if __name__ == "__main__":
    main(*sys.argv[1:5])
