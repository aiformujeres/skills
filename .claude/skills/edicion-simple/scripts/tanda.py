#!/usr/bin/env python3
"""Tanda de edición simple: mismo estilo, cada clip distinto (hook, color de palabras clave y música).
Revisa la variedad antes de renderizar, reparte colores y climas de música que falten, renderiza de a uno (esperando
al regulador) y al final arma la hoja para juzgar.

uso: python3 tanda.py <tanda.json> [--solo-revisar]
tanda.json:
{"spec": "<spec.json de clipear-podcast>",            (opcional si todos los clips traen "archivo")
 "salida": "<carpeta>",
 "marca": "Programa|Podcast" (opc.), "clips": [{"clip": 3, "hook": "CONTEXTO|PALABRA", "color": "#EF0000" (opc.),
            "musica": "<tema>|auto" (opc., auto), "mood": "calmo" (opc.), "archivo": "<video suelto>" (opc.),
            "miniatura": "<imagen del episodio>" (opc.)}, ...]}
Hook como Tengo un Plan: arriba el contexto (chico, blanco), abajo 1 o 2 palabras fuertes (grande, en color).
"""
import json
import subprocess
import sys
from pathlib import Path

SK = Path(__file__).resolve().parent.parent
EST = json.load(open(SK / "estilo.json"))
PY = str(Path.home() / ".local/share/demucs-venv/bin/python")
REG = Path.home() / "Claude-bases/kit-cortes/regulador.py"
MOODS = ["calmo", "confiado", "inspirador", "energico"]


def revisar(t):
    """Devuelve la lista de problemas (vacía = se puede renderizar) y completa color y mood que falten."""
    prob, cs = [], t["clips"]
    hooks = [c["hook"].replace("|", " ").strip().lower() for c in cs]
    if len(set(hooks)) < len(hooks):
        prob.append("hay hooks repetidos")
    arranques = [" ".join(h.split()[:2]) for h in hooks]
    for a in {a for a in arranques if arranques.count(a) > 1}:
        prob.append(f"{arranques.count(a)} hooks arrancan igual («{a}…»): cambiar el arranque")
    for c in cs:
        if len(c["hook"].replace("|", " ").split()) > 10:
            prob.append(f"clip {c['clip']}: hook de más de 10 palabras (se lee en 3 s: acortar)")
        if "|" not in c["hook"]:
            prob.append(f"clip {c['clip']}: el hook va en 2 partes, «CONTEXTO|PALABRA»")
        elif len(c["hook"].split("|")[1].split()) > 2:
            prob.append(f"clip {c['clip']}: abajo van 1 o 2 palabras fuertes (va gigante): «{c['hook'].split('|')[1]}»")
    sin_mini = [c["clip"] for c in cs if not c.get("miniatura")]
    if sin_mini:
        print(f"aviso: sin miniatura del episodio en {sin_mini}: la placa final lleva una provisoria armada con un "
              "cuadro del clip. Pedir la miniatura real (o el link del episodio) y avisarlo en la entrega.")
    libres = [p for p in EST["paleta"] if p not in {c.get("color") for c in cs}]
    for i, c in enumerate(cs):
        if not c.get("color"):
            c["color"] = libres.pop(0) if libres else EST["paleta"][i % len(EST["paleta"])]
        c.setdefault("musica", "auto")
        c.setdefault("mood", MOODS[i % len(MOODS)])
    for i in range(1, len(cs)):
        if cs[i]["color"] == cs[i - 1]["color"]:
            prob.append(f"clips {cs[i - 1]['clip']} y {cs[i]['clip']} seguidos con el mismo color")
    temas = [c["musica"] for c in cs if c["musica"] != "auto"]
    if len(set(temas)) < len(temas):
        prob.append("hay música repetida en la tanda")
    return prob


def main():
    t = json.load(open(sys.argv[1]))
    prob = revisar(t)
    for c in t["clips"]:
        print(f"clip {c['clip']:>2}: {c['color']}  {c['mood']:<10} {c['musica']:<10} «{c['hook']}»")
    if prob:
        raise SystemExit("NO SE RENDERIZA:\n  " + "\n  ".join(prob))
    if "--solo-revisar" in sys.argv:
        return
    salida = Path(t["salida"]).expanduser()

    def comando(c):
        cmd = [PY, str(SK / "scripts/simple.py"), "--clip", str(c["clip"]), "--hook", c["hook"], "--color", c["color"], "--musica", c["musica"], "--mood", c["mood"],
               "--salida", str(salida)]
        cmd += ["--archivo", c["archivo"]] if c.get("archivo") else ["--spec", t["spec"]]
        if t.get("marca"):
            cmd += ["--marca", t["marca"]]
        for op in ("hook-dur", "desde", "nombre", "miniatura"):
            if c.get(op):
                cmd += [f"--{op}", str(c[op])]
        return cmd

    # 1) cortes de todos primero (rápido, solo audio): los que no se arreglan solos no se renderizan
    malos, sanos = [], []
    for c in t["clips"]:
        r = subprocess.run(comando(c) + ["--solo-cortes-previo"], capture_output=True, text=True)
        print(f"clip {c['clip']:>2} cortes: {(r.stdout + r.stderr).strip().splitlines()[-1][:300]}", flush=True)
        (sanos if "se puede renderizar" in r.stdout + r.stderr else malos).append(c)
    # 2) render de a uno, esperando lugar en la Mac
    for c in sanos:
        subprocess.run(["python3", str(REG), "esperar"])
        if subprocess.run(comando(c)).returncode:
            malos.append(c)
    malos = [c["clip"] for c in malos]
    subprocess.run(["python3", str(SK / "scripts/hoja.py"), str(salida)])
    print("tanda lista" + (f"; con problemas (no entregar): {malos}" if malos else ""))
    sys.exit(1 if malos else 0)


if __name__ == "__main__":
    main()
