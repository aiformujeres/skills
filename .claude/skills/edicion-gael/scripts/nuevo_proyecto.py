#!/usr/bin/env python3
"""Arma y prepara un video nuevo en el estilo Gael (solo biblioteca estándar + ffmpeg).

Uso:
    python3 nuevo_proyecto.py crear <proyecto> --voz <voz.wav> [--musica <musica.wav>] [--node <node_modules>]
    python3 nuevo_proyecto.py palabras <proyecto> [--json <whisper.json>]
    python3 nuevo_proyecto.py silencios <proyecto> [--min 0.08] [--db -30]
    python3 nuevo_proyecto.py cortes <proyecto> --cortes 0,48,108,...,TOTAL --dirs izq,arriba,...

crear     copia remotion/ de la skill sin las escenas del 06 (quedan en la skill como ejemplo), clona node_modules
          (cp -c, gratis en APFS), copia la voz y la música a trabajo/ y deja una sola escena provisoria que dura
          toda la voz, así `npx tsc` ya da limpio.
palabras  pasa el json de palabras.py del kit (trabajo/palabras/voz.json) a remotion/src/palabras.json ([{w, t, fin}]).
silencios lista los silencios de la voz (RMS cada 10 ms) en cuadros a 30 cps, con la palabra que cierra y la que abre:
          ahí van los cortes de escena (en el medio del silencio).
cortes    escribe remotion/src/escenas3d/indice.ts con esos cortes (cuadros; el último = TOTAL) y direcciones
          (izq, der, arriba, abajo, adentro, afuera; una menos que escenas), y un e<n>.tsx provisorio por cada
          escena que todavía no tenga archivo.
"""
from __future__ import annotations

import argparse, array, json, math, os, shutil, subprocess, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
FPS = 30
NODE = Path(os.environ.get("GAEL_NODE", Path.home() / "Claude-bases/2026-10-03 analisis edicion Gael Troncoso/prueba/remotion/node_modules"))
DIRS = {"izq", "der", "arriba", "abajo", "adentro", "afuera"}


def duracion(wav: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def provisorio(n: int) -> str:
    return (
        'import React from "react";\n'
        'import {PropsEscena, Provisorio} from "../kit3d";\n\n'
        f"// provisoria: la reemplaza el agente de su tanda (ver referencia/brief_escena.md)\n"
        f'export const E{n}: React.FC<PropsEscena> = (p) => <Provisorio {{...p}} nombre="E{n}" />;\n'
    )


def indice(cortes: list[int], dirs: list[str]) -> str:
    n = len(cortes) - 1
    imps = "".join(f'import {{E{i}}} from "./e{i}";\n' for i in range(1, n + 1))
    defs = "".join(f"  {{n: {i}, desde: {cortes[i - 1]}, hasta: {cortes[i]}, comp: E{i}}},\n" for i in range(1, n + 1))
    return (
        "// Escenas del video entero. Cortes en cuadros enteros (30 cps), puestos en los silencios medidos de la voz.\n"
        "// `sale` de una escena = `entra` de la siguiente (hacia dónde se mueve el contenido en el paso).\n"
        "// NO editar desde una escena: si un corte tiene que moverse, se decide en el chat principal.\n"
        'import React from "react";\n'
        'import {FPS} from "../sis";\n'
        'import {Dir, PropsEscena} from "../kit3d";\n'
        f"{imps}\n"
        "type Def = {n: number; desde: number; hasta: number; comp: React.FC<PropsEscena>};\n"
        "// cuadros: desde (incluido) hasta (excluido)\n"
        f"const DEFS: Def[] = [\n{defs}];\n"
        "// dirección de cada corte: CORTES[i] = salida de E(i+1) y entrada de E(i+2)\n"
        f"const CORTES: Dir[] = [{', '.join(json.dumps(d) for d in dirs)}];\n\n"
        "export type Escena = Def & PropsEscena;\n"
        "export const ESCENAS: Escena[] = DEFS.map((d, i) => ({\n"
        "  ...d,\n"
        "  ini: d.desde / FPS,\n"
        "  fin: d.hasta / FPS,\n"
        '  entra: i === 0 ? "nada" : CORTES[i - 1],\n'
        '  sale: i === DEFS.length - 1 ? "nada" : CORTES[i],\n'
        "}));\n"
        f"export const TOTAL = {cortes[-1]};\n"
        "// tramos (segundos de la voz) donde la viñeta global baja (k = cuánto baja; 0,7 = queda al 30 %), por ejemplo\n"
        "// sobre la pantalla naranja del cambio de mundo: [{desde: 29.5, hasta: 31.3, k: 0.7, rampa: [0.13, 0.2]}]\n"
        "export const VINETA_BAJA: {desde: number; hasta: number; k: number; rampa?: [number, number]}[] = [];\n"
    )


def escribir_escenas(T: Path, cortes: list[int], dirs: list[str]) -> None:
    d = T / "remotion/src/escenas3d"
    d.mkdir(parents=True, exist_ok=True)
    for i in range(1, len(cortes)):
        f = d / f"e{i}.tsx"
        if not f.exists():
            f.write_text(provisorio(i))
    (d / "indice.ts").write_text(indice(cortes, dirs))


def crear(a) -> None:
    T = Path(a.proyecto).expanduser().resolve()
    voz = Path(a.voz).expanduser().resolve()
    if (T / "remotion").exists():
        sys.exit(f"ya existe {T / 'remotion'}: no piso nada")
    for s in ("trabajo/sonidos", "renders/escenas", "entrega", "control", "tandas"):
        (T / s).mkdir(parents=True, exist_ok=True)
    subprocess.run(["rsync", "-a", "--exclude", "node_modules", "--exclude", "src/escenas3d/", f"{SKILL / 'remotion'}/", f"{T / 'remotion'}/"], check=True)
    node = Path(a.node).expanduser() if a.node else NODE
    if node.is_dir():
        subprocess.run(["cp", "-cR", str(node), str(T / "remotion/node_modules")], check=True)
    else:
        print(f"AVISO: no encontré node_modules en {node}; correr `npm ci` en {T / 'remotion'}")
    subprocess.run(["cp", "-c", str(voz), str(T / "trabajo/voz.wav")], check=True)
    if a.musica:
        subprocess.run(["cp", "-c", str(Path(a.musica).expanduser()), str(T / "trabajo/musica.wav")], check=True)
    total = round(duracion(voz) * FPS)
    (T / "remotion/src/palabras.json").write_text("[]\n")
    escribir_escenas(T, [0, total], [])
    print(f"listo: {T}\n  voz {total} cuadros ({total / FPS:.2f} s), 1 escena provisoria")
    print("  siguiente: palabras (palabras.py --local del kit + `nuevo_proyecto.py palabras`), silencios, cortes")


def palabras(a) -> None:
    T = Path(a.proyecto).expanduser().resolve()
    js = Path(a.json) if a.json else T / "trabajo/palabras/voz.json"
    d = json.loads(js.read_text())
    ws = d["words"] if isinstance(d, dict) else d
    out = []
    for w in ws:
        txt = (w.get("word") or w.get("w") or "").strip()
        if not txt:
            continue
        t = float(w.get("start", w.get("t", 0)))
        out.append({"w": txt, "t": round(t, 2), "fin": round(float(w.get("end", w.get("fin", t + 0.3))), 2)})
    dst = T / "remotion/src/palabras.json"
    dst.write_text("[\n" + ",\n".join(json.dumps(o, ensure_ascii=False) for o in out) + "\n]\n")
    print(f"{len(out)} palabras -> {dst}\n  revisar a mano números, nombres y palabras cortas (whisper las ubica mal)")


def silencios(a) -> None:
    T = Path(a.proyecto).expanduser().resolve()
    sr, hop = 16000, 160  # 10 ms
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(T / "trabajo/voz.wav"), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = array.array("h", raw)
    rms = [math.sqrt(sum(v * v for v in x[i:i + hop]) / hop) + 1e-9 for i in range(0, len(x) - hop, hop)]
    ref = sorted(rms)[int(0.95 * len(rms))]
    thr = ref * 10 ** (a.db / 20)
    pal = []
    pj = T / "remotion/src/palabras.json"
    if pj.exists():
        pal = json.loads(pj.read_text())
    tramos, ini = [], None
    for i, r in enumerate(rms + [0]):
        if r < thr and ini is None:
            ini = i
        elif r >= thr and ini is not None:
            if (i - ini) * 0.01 >= a.min and ini > 0 and i < len(rms):
                tramos.append((ini * 0.01, i * 0.01))
            ini = None
    print(f"voz {len(rms) * 0.01:.2f} s ({round(len(rms) * 0.01 * FPS)} cuadros); umbral {a.db} dB bajo el p95; {len(tramos)} silencios >= {a.min} s")
    print("   desde-hasta (s)   dura  cuadro medio | cierra ... abre")
    for s0, s1 in tramos:
        antes = [p["w"] for p in pal if p["t"] < s0][-3:]
        despues = [p["w"] for p in pal if p["t"] >= s0][:2]
        print(f"  {s0:6.2f}-{s1:6.2f}   {s1 - s0:4.2f}   {round((s0 + s1) / 2 * FPS):5d}       | {' '.join(antes)} ... {' '.join(despues)}")


def cortes(a) -> None:
    T = Path(a.proyecto).expanduser().resolve()
    cs = [int(v) for v in a.cortes.split(",")]
    ds = [v.strip() for v in a.dirs.split(",")] if a.dirs else []
    if cs[0] != 0 or any(b <= q for q, b in zip(cs, cs[1:])):
        sys.exit("los cortes tienen que empezar en 0 y crecer")
    if len(ds) != len(cs) - 2:
        sys.exit(f"hacen falta {len(cs) - 2} direcciones (una por paso), vinieron {len(ds)}")
    if set(ds) - DIRS:
        sys.exit(f"direcciones válidas: {sorted(DIRS)}")
    escribir_escenas(T, cs, ds)
    for i in range(1, len(cs)):
        print(f"  E{i}: {cs[i - 1]}-{cs[i]} ({cs[i - 1] / FPS:.3f}-{cs[i] / FPS:.3f} s)" + (f" -> {ds[i - 1]}" if i <= len(ds) else ""))
    print(f"indice.ts escrito; TOTAL = {cs[-1]}. Escenas sin archivo quedaron provisorias.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("crear"); c.add_argument("proyecto"); c.add_argument("--voz", required=True); c.add_argument("--musica"); c.add_argument("--node")
    p = sub.add_parser("palabras"); p.add_argument("proyecto"); p.add_argument("--json")
    s = sub.add_parser("silencios"); s.add_argument("proyecto"); s.add_argument("--min", type=float, default=0.08); s.add_argument("--db", type=float, default=-30.0)
    k = sub.add_parser("cortes"); k.add_argument("proyecto"); k.add_argument("--cortes", required=True); k.add_argument("--dirs", default="")
    a = ap.parse_args()
    {"crear": crear, "palabras": palabras, "silencios": silencios, "cortes": cortes}[a.cmd](a)


if __name__ == "__main__":
    main()
