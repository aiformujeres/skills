#!/usr/bin/env python3
"""Plan de un video de edicion-charla-infografias: qué recurso va en qué frase y qué efecto en qué momento. Se reescribe entero
para cada guion (lo copia preparar.sh a <T>/charla-infografias/plan.py) y escribe remotion/src/datos.json.

uso: cd <T>/charla-infografias && ~/.local/share/demucs-venv/bin/python plan.py
Para cada recurso escribir en `que_se_ve` qué de la frase se ve (LISTA_COMUN b6): si no hay respuesta, cambiarlo.
Todo texto en pantalla lo dice la voz (b12). Palabras numeradas en palabras.txt.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude/skills/analizar-edicion/base"))
import comun as B  # noqa: E402

AQUI = Path(__file__).resolve().parent
FPS = 30

# palabras clave del subtítulo (en otro color): las que el creador resalta
CLAVE: list[str] = []

# recursos del creador: {"tipo", "t0", "t1", "que_se_ve", ...lo que use su componente en Estilo.tsx}
RECURSOS: list[dict] = [
    # {"tipo": "titulo", "t0": 0.0, "t1": 2.1, "texto": "...", "que_se_ve": "..."},
]

# efectos del banco de Tiago (remotion/public/sfx): (segundo, nombre[, dB de pico]); sin dB, el nivel de la base
EFECTOS: list[tuple] = [
    # (0.0, "impacto_grave"),
]


def main():
    W = json.load(open(AQUI / "palabras.json"))
    enc = json.load(open(AQUI / "encuadre.json"))
    dur = enc["dur"]
    errores = []
    for r in RECURSOS:
        if not (0 <= r["t0"] < r["t1"] <= dur + 0.01):
            errores.append(f"{r['tipo']} {r['t0']}-{r['t1']}: fuera del video ({dur:.2f} s)")
        if r["t1"] - r["t0"] < 0.4:
            errores.append(f"{r['tipo']} {r['t0']}: dura menos de 0,4 s")
        if not r.get("que_se_ve"):
            errores.append(f"{r['tipo']} {r['t0']}: falta que_se_ve (qué de la frase se ve)")
    avisos = B.revisar_efectos(EFECTOS)
    palabras = [{"w": w["w"], "t": w["t"], "t1": w.get("t1", (W[k + 1]["t"] if k + 1 < len(W) else w["t"] + 0.4))}
                for k, w in enumerate(W)]
    datos = {"n": round(dur * FPS), "fps": FPS, "barbilla": enc["cara"]["barbilla"], "palabras": palabras,
             "clave": CLAVE, "recursos": RECURSOS, "efectos": [list(e) for e in EFECTOS]}
    json.dump(datos, open(AQUI / "remotion/src/datos.json", "w"), ensure_ascii=False, indent=1)
    print(f"datos.json: {dur:.2f} s, {len(palabras)} palabras, {len(RECURSOS)} recursos, {len(EFECTOS)} efectos")
    for a in avisos:
        print("AVISO", a)
    if errores:
        sys.exit("ERRORES:\n  " + "\n  ".join(errores))


if __name__ == "__main__":
    main()
