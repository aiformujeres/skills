#!/usr/bin/env python3
"""Escena en capas, paso 1 (prueba del 06 de Persona 30/09/26, B2 aprobada 02/10/26).

Cuadros del crudo (ya girado, SRC del spec) que usa cada cuadro de salida, para recortar a la persona y armar la escena.
Deja capas/fuente/NNNN.png (NNNN = cuadro de salida, desde 0000) y capas/linea.json (pieza, modos, subtitulos y
gigantes de cada momento, mas los graficos que dibuja el motor y no Remotion).

uso: cd "$T" && python capas_fuente.py [segundos]     (sin segundos: el video entero)
Ojo: preparar() vuelve a escribir salida/cortes.txt, eventos.txt y ritmo.txt. En la carpeta del 06 hace falta
FLUIDO=1 (sin eso arma el corte viejo de 49,7 s y pisa el de la v4); por eso queda por defecto.
"""
import json, os, subprocess, sys
from pathlib import Path

os.environ.setdefault("MUSICA", "A"); os.environ.setdefault("FLUIDO", "1")
RAIZ = Path(__file__).resolve().parent
TR = Path(os.environ.get("CAPAS_DIR", RAIZ / "capas"))
sys.path.insert(0, str(RAIZ))
import heras as Hh  # noqa: E402
from remotion_datos import cubierto, gigante_cubierto  # noqa: E402
from PIL import Image  # noqa: E402

ctx = Hh.preparar()
SEG = float(sys.argv[1]) if len(sys.argv) > 1 else ctx["total"]
lin = ctx["lin"]
n = int(round(SEG * Hh.FPS))
nec = [int(round(lin.crudo(i / Hh.FPS) * Hh.FPS)) for i in range(n)]
pieza = [lin.pieza(i / Hh.FPS) for i in range(n)]
(TR / "fuente").mkdir(parents=True, exist_ok=True)
dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(ctx["crudo"]), "-vf", Hh.GIRO,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
tam = Hh.SRC_W * Hh.SRC_H * 3
idx, actual, sal = -1, None, TR / "fuente"
for i in range(n):
    while idx < nec[i]:
        buf = dec.stdout.read(tam)
        if len(buf) < tam: break
        idx += 1
        if idx == nec[i]:
            actual = Image.frombuffer("RGB", (Hh.SRC_W, Hh.SRC_H), buf, "raw", "RGB", 0, 1).copy()
    actual.save(sal / f"{i:04d}.png", compress_level=1)
dec.kill()
# lo que dibuja el motor y no Remotion (lista, duelo, flash, fotos, clips de IA): capas.py lo dibuja con las mismas
# funciones del motor (Hh.DIBUJAR) encima de la escena. Las gigantes con frase chica todavia no.
motor = [ev for ev in ctx["eventos"] if not cubierto(ev) and (ev.get("ini") or 0) < SEG]
sin_hacer = [{"tipo": "gigante con frase chica", "ini": g.get("ini"), "txt": g.get("grande")}
             for g in ctx["gigantes"] if not gigante_cubierto(g) and (g.get("ini") or 0) < SEG]


def a_json(o):
    return o.item() if hasattr(o, "item") else str(o)


json.dump({"n": n, "crudo": nec, "pieza": pieza, "modos": ctx["modos"], "subs": ctx["subs"], "motor": motor,
           "sin_hacer": sin_hacer, "ocultar_sub": ctx.get("ocultar_sub", []),
           "gigantes": [{k: v for k, v in g.items() if k in ("ini", "fin", "t_grande", "grande")} for g in ctx["gigantes"]]},
          open(TR / "linea.json", "w"), ensure_ascii=False, indent=0, default=a_json)
print("listo", n, "cuadros")
if motor:
    print("graficos del motor (los dibuja capas.py):", [(m["tipo"], round(m["ini"], 2)) for m in motor])
if sin_hacer:
    print("OJO, capas.py NO dibuja:", [(m["tipo"], m["txt"]) for m in sin_hacer])
