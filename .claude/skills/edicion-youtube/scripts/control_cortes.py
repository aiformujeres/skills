#!/usr/bin/env python3
"""Control de cortes obligatorio (regla de Leandro, 08/10/26: "los cortes tienen que ser perfectos; si queda mal, no
lo pongas"). Audita cada union que dejo cortar.py con el kit-cortes (chequear_cortes.py en modo a, con la voz cortada,
el texto, la fuente y las piezas) y sale con codigo 1 si hay algun ❌: con eso el video NO se renderiza ni se entrega.

Audita: el arranque de cada pieza, el borde de cada "aire_despues" (corrida aparte: el tono de sala no es residuo) y
los saltos que ya trae el crudo dentro de las piezas (son cortes del creador, pero quedan en el video igual).
uso: python control_cortes.py <T> [--video salida/final.mp4] [--rapido]
     por defecto audita tmp/cortado.mp4 + tmp/voz.wav (antes del render). Deja todo en <T>/control/cortes/."""
import json, subprocess, sys
from pathlib import Path

KIT = Path.home() / "Claude-bases/kit-cortes/auditar_piezas.py"
T = Path(sys.argv[1]).resolve(); arg = sys.argv[2:]
plan = json.load(open(T / "plan.json")); c = json.load(open(T / "tmp/cortes.json"))
video = T / (arg[arg.index("--video") + 1] if "--video" in arg else "tmp/cortado.mp4")
crudo = (T / plan["crudo"]).resolve()
ws = json.load(open(T / plan.get("palabras", "palabras/crudo.json")))["words"]
D = T / "control/cortes"; D.mkdir(parents=True, exist_ok=True)

piezas, texto, aparte = [], [], []
for p in c["piezas"]:
    a, b, s = p["desde"], p["hasta"], p["sal"]
    piezas.append([round(s, 4), round(a, 4), round(b, 4), str(crudo)])
    if p.get("aire"):
        aparte.append(round(s + b - a, 4))
    for w in ws:
        if a <= w["start"] < b:
            texto.append({"w": w["word"], "t": round(s + w["start"] - a, 3), "f": round(s + min(w["end"], b) - a, 3)})
inicios = [q[0] for q in piezas]
extra = [t for t in c.get("saltos", []) if all(abs(t - i) > 0.02 for i in inicios + aparte)]
(D / "piezas.json").write_text(json.dumps(piezas))
(D / "texto.json").write_text(json.dumps(texto, ensure_ascii=False))
(D / "saltos_crudo.json").write_text(json.dumps(extra))
(D / "aparte.json").write_text(json.dumps(aparte))
if not KIT.exists():
    sys.exit("ERROR: falta ~/Claude-bases/kit-cortes: control de cortes SIN HACER (no entregar sin auditar)")
cmd = ["python3", str(KIT), str(video), "--salida", str(D / "informe"), "--piezas", str(D / "piezas.json"),
       "--texto", str(D / "texto.json"), "--voz", str(T / "tmp/voz.wav")]
if extra: cmd += ["--cortes-extra", str(D / "saltos_crudo.json")]
if aparte: cmd += ["--aparte", str(D / "aparte.json")]
if "--rapido" in arg: cmd += ["--rapido"]
rc = subprocess.run(cmd).returncode
if rc == 1:
    print("CORTES CON ❌: no renderizar ni entregar. Mover el borde al silencio real (\"piezas\" a mano en plan.json), "
          "usar otra toma o sacar esa parte; correr cortar.py y este control de nuevo.")
elif rc:
    print(f"AVISO: el control no termino (codigo {rc}); ver {D / 'informe' / 'chequear.log'}")
else:
    print(f"cortes sin ❌. Mirar igual las hojas de pares y los 🟡: {D / 'informe'}")
sys.exit(rc)
