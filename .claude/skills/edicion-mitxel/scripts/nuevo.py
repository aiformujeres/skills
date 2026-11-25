#!/usr/bin/env python3
"""Arma la carpeta de un proyecto estilo Mitxel:
  <proyecto>/plan.json   lo propio del video (para completar; o copia de --plan)
  <proyecto>/tmp/        piezas.json, palabras.json, voz.wav (corte.py), pts/repetidos/caras (crudo.py), camara.mp4...
  <proyecto>/broll/      originales/ (bajar.py), R1..Rn/ y rafagas.json (rafagas.py)
  <proyecto>/musica/     musica.wav (componer.py)
  <proyecto>/control/    hojas y stills
  <proyecto>/salida/     entrega por defecto (si plan.entrega está vacío)
  <proyecto>/remotion/   copia de la skill, con node_modules enlazado (no se instala nada)
uso: python3 nuevo.py <proyecto> [--plan <plan.json>] [--crudo <video>] [--nombre "<AAAA-MM-DD ... v1>"]
                      [--entrega <carpeta>] [--originales <carpeta broll/originales de otro proyecto>] [--pisar]
     --pisar: reemplaza plan.json si ya existe (remotion/src se recopia siempre, menos datos.json)
"""
import json, os, shutil, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
NODE = [Path.home() / ".claude/skills/edicion-heras/remotion/node_modules",
        Path.home() / "Documents/Personal/2026-10-31 Leandro estilo Mitxel Gonzalez/trabajo/remotion/node_modules"]
PLANTILLA = {
    "nombre": "AAAA-MM-DD <Cliente> <tema> estilo Mitxel v1",
    "version": "v1",
    "entrega": "",
    "crudo": "",
    "partir_caras": [],
    "pico": "R2",
    "pico_baja_db": -2,
    "quiebre": [],
    "final": None,
    "rafagas": {},
    "claves": [],
    "comparar": {},
    "ajustes": {"clave_max": 11, "parpadeos": True},
    "_completar": "rafagas: proponer_rafagas.py --escribir; claves: ~1 cada 1,3 s (sustantivos y verbos de concepto); "
                  "quiebre: [~55 % del video, entrada de la ráfaga 'bloques']; final: inicio de la última frase.",
}
DATOS_VACIO = {"fps": 30, "n": 30, "caja": {"y": 555, "w": 1080, "h": 810}, "sub": {}, "subs": [], "rafagas": [],
               "doble": {"opac": [], "modo": "screen"}}


def arg(nombre, defecto=None):
    return sys.argv[sys.argv.index(nombre) + 1] if nombre in sys.argv else defecto


def main():
    con_valor = ("--plan", "--crudo", "--nombre", "--entrega", "--originales")
    pos = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[i - 1] not in con_valor]
    if not pos:
        sys.exit(__doc__)
    P = Path(pos[0]).expanduser().resolve()
    for d in ("tmp", "broll", "musica", "control", "salida", "remotion/src", "remotion/public"):
        (P / d).mkdir(parents=True, exist_ok=True)

    # remotion: copia de la skill (sin pisar datos.json) + node_modules enlazado
    R, RS = P / "remotion", SKILL / "remotion"
    for f in ("package.json", "remotion.config.ts", "tsconfig.json"):
        shutil.copy2(RS / f, R / f)
    for f in (RS / "src").iterdir():
        if f.name != "datos.json":
            shutil.copy2(f, R / "src" / f.name)
    if not (R / "src/datos.json").exists():
        (R / "src/datos.json").write_text(json.dumps(DATOS_VACIO))
    shutil.copytree(RS / "public/fuentes", R / "public/fuentes", dirs_exist_ok=True)
    nm = R / "node_modules"
    if not nm.exists():
        fuente = next((n for n in NODE if n.exists()), None)
        if not fuente:
            sys.exit("no encontré node_modules de Remotion 4.0.530 (edicion-heras/remotion/node_modules)")
        if nm.is_symlink():
            nm.unlink()
        nm.symlink_to(fuente.resolve())

    # imágenes de otro proyecto (para no volver a bajarlas)
    if arg("--originales"):
        o = Path(arg("--originales")).expanduser().resolve()
        dst = P / "broll/originales"
        if not dst.exists():
            dst.symlink_to(o)
        tsv = o.parent / "fuentes.tsv"
        if tsv.exists() and not (P / "broll/fuentes.tsv").exists():
            shutil.copy2(tsv, P / "broll/fuentes.tsv")

    # plan.json
    fp = P / "plan.json"
    if fp.exists() and "--pisar" not in sys.argv:
        print(f"plan.json ya está (no se toca; --pisar para reemplazarlo)")
    else:
        pl = json.loads(Path(arg("--plan")).expanduser().read_text()) if arg("--plan") else dict(PLANTILLA)
        if arg("--crudo"):
            pl["crudo"] = str(Path(arg("--crudo")).expanduser().resolve())
        if arg("--nombre"):
            pl["nombre"] = arg("--nombre")
            v = pl["nombre"].rsplit(" ", 1)[-1]
            if v.startswith("v") and v[1:].isdigit():
                pl["version"] = v
        if arg("--entrega"):
            pl["entrega"] = str(Path(arg("--entrega")).expanduser().resolve())
        fp.write_text(json.dumps(pl, ensure_ascii=False, indent=1) + "\n")
        print(f"plan.json escrito ({'de ' + arg('--plan') if arg('--plan') else 'plantilla para completar'})")
    print(f"proyecto listo: {P}\n  remotion/node_modules -> {os.readlink(nm) if nm.is_symlink() else nm}")


main()
