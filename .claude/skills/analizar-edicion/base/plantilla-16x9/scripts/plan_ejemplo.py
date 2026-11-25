#!/usr/bin/env python3
"""Plan de un video de edicion-__NOMBRE__ (16:9): recursos, punch-in, efectos, música y palabras clave. Se reescribe
entero para cada guion (preparar.sh lo copia a <T>/plan.py) y escribe <T>/proyecto/src/datos.json y <T>/palabras.txt.
Necesita antes cortar.py (tmp/cortes.json) y caras.py (tmp/caras.json) de edicion-youtube.

uso: ~/.local/share/demucs-venv/bin/python <T>/plan.py
Tiempos en segundos de SALIDA (los de palabras.txt). Para cada recurso escribir en `que_se_ve` qué de la frase se ve
(LISTA_COMUN b6): si no hay respuesta, cambiarlo. Todo texto en pantalla lo dice la voz (b12).
"""
from __future__ import annotations

import json, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude/skills/analizar-edicion/base"))
import comun as B  # noqa: E402

T = Path(__file__).resolve().parent
FPS = 30
ANCHO, ALTO = 1920, 1080
ZONA = {"x0": 96, "x1": 1824, "y0": 54, "y1": 1026, "esquinaX": 1440, "esquinaY": 756}   # = remotion/src/zona.ts
SUB = {"y": 900, "alto": 76, "margen_boca": 40}   # subtítulo: arriba en y 900 salvo que la boca baje más

# palabras clave del subtítulo (en otro color): las que el creador resalta
CLAVE: list[str] = []

# recursos del creador: {"tipo", "t0", "t1", "que_se_ve", ...lo que use su componente en Estilo.tsx}
RECURSOS: list[dict] = [
    # {"tipo": "tarjeta", "t0": 1.2, "t1": 4.0, "texto": "...", "sub": "...", "lugar": "izq", "que_se_ve": "..."},
]

# punch-in o zoom suave por tramo: {"t0", "t1", "z" (1,03 a 1,25), "modo": "punch" | "suave"}. t0 y t1 en un corte.
ZOOM: list[dict] = [
    # {"t0": 6.3, "t1": 11.8, "z": 1.08, "modo": "punch"},
]

# efectos del banco de Tiago (proyecto/public/sfx): (segundo, nombre[, dB de pico]); sin dB, el nivel de la base
EFECTOS: list[tuple] = [
    # (0.0, "whoosh"),
]

# música: None o {"tema": id de musica.py elegir, "desde": segundo del tema o None (el tramo más parejo), "entra": s}
MUSICA: dict | None = None


def mediana(v):
    v = sorted(v)
    return v[len(v) // 2] if v else None


def main():
    plan = json.load(open(T / "plan.json"))
    c = json.load(open(T / "tmp/cortes.json"))
    ws = json.load(open(T / plan.get("palabras", "palabras/crudo.json")))["words"]
    dur, n = c["dur"], min(round(c["dur"] * FPS), int(c["dur_video"] * FPS))
    errores, avisos = [], []

    # palabras en segundos de salida (una palabra va en la pieza donde cae su medio: whisper adelanta el arranque)
    pal = []
    for p in c["piezas"]:
        for w in ws:
            if p["desde"] <= (w["start"] + w["end"]) / 2 < p["hasta"]:
                t = p["sal"] + max(w["start"], p["desde"]) - p["desde"]
                t1 = p["sal"] + min(w["end"], p["hasta"]) - p["desde"]
                pal.append({"w": w["word"].strip(), "t": round(t, 3), "t1": round(max(t1, t + 0.05), 3)})
    (T / "palabras.txt").write_text("".join(f"{k:4d}  {w['t']:7.2f}  {w['w']}\n" for k, w in enumerate(pal)))

    # cara por cuadro (caras.py: px de 640 de ancho) -> px de 1920x1080
    car = json.load(open(T / "tmp/caras.json"))
    a, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                             "stream=width,height", "-of", "csv=p=0", str(T / "tmp/cortado.mp4")]
                                            ).decode().strip().split(","))
    if abs(a / h - 16 / 9) > 0.01:
        avisos.append(f"el crudo es {a}x{h}, no 16:9: la cámara lo recorta y la cara medida queda corrida")
    k = ANCHO / car["ancho"]
    caras = {int(f): [v * k for v in b] for f, b in car["cajas"].items()}
    if len(caras) < 0.5 * n / car["cada"]:
        avisos.append(f"cara en {len(caras)} de {n // car['cada']} cuadros medidos: revisar el subtítulo a ojo")
    cx = mediana([b[0] + b[2] / 2 for b in caras.values()]) or ANCHO / 2
    cy = mediana([b[1] + b[3] / 2 for b in caras.values()]) or ALTO * 0.4

    for z in ZOOM:
        if z["modo"] not in ("punch", "suave"):
            errores.append(f"zoom {z['t0']}: modo {z['modo']} (punch o suave)")
        if not 1.03 <= z["z"] <= 1.25:
            errores.append(f"zoom {z['t0']}: z {z['z']} fuera de 1,03 a 1,25")
        for borde in (z["t0"], z["t1"]):
            if 0.05 < borde < dur - 0.05 and not any(abs(borde - s) <= 0.07 for s in c["saltos"]):
                avisos.append(f"zoom {z['t0']}-{z['t1']}: {borde} no cae en un corte (el salto se va a notar)")

    def z_en(f):
        t = f / FPS
        return max([q["z"] for q in ZOOM if q["t0"] <= t < q["t1"]] or [1.0])

    # subtítulo debajo de la boca (boca ~ 80 % del alto de la caja de la cara), con el zoom que haya en ese cuadro
    bocas = sorted(cy + (b[1] + 0.8 * b[3] - cy) * z_en(f) for f, b in caras.items())
    boca = bocas[int(0.98 * (len(bocas) - 1))] if bocas else 0
    sub_top = max(SUB["y"], round(boca + SUB["margen_boca"]))
    if sub_top > ZONA["y1"] - SUB["alto"]:
        errores.append(f"el subtítulo taparía la boca (boca en y {boca:.0f} con el zoom): bajar el zoom o el encuadre")

    for r in RECURSOS:
        if not (0 <= r["t0"] < r["t1"] <= dur + 0.01):
            errores.append(f"{r['tipo']} {r['t0']}-{r['t1']}: fuera del video ({dur:.2f} s)")
        if r["t1"] - r["t0"] < 0.4:
            errores.append(f"{r['tipo']} {r['t0']}: dura menos de 0,4 s")
        if not r.get("que_se_ve"):
            errores.append(f"{r['tipo']} {r['t0']}: falta que_se_ve (qué de la frase se ve)")
        if r["tipo"] == "tarjeta":   # caja aproximada de Tarjeta en Estilo.tsx (Poppins: ~0,6 em por letra)
            tx, sb = str(r.get("texto", "")), str(r.get("sub", ""))
            lineas = 1 + int(0.6 * 56 * len(tx)) // 692
            ancho = min(760, 68 + max(0.6 * 56 * len(tx) / lineas, 0.55 * 34 * len(sb)))
            caja_h = 44 + 63 * lineas + (50 if sb else 0)
            x0 = ZONA["x1"] - ancho if r.get("lugar") == "der" else ZONA["x0"]
            y0 = ZONA["y0"] + 24
            if lineas > 2:
                avisos.append(f"tarjeta {r['t0']}: texto largo ({len(str(r['texto']))} letras, más de 2 líneas)")
            for f in range(round(r["t0"] * FPS), round(r["t1"] * FPS)):
                b = caras.get(f)
                if b:
                    # la caja de Vision trae aire a los costados: se mira el 80 % del medio
                    b = [b[0] + 0.1 * b[2], b[1], 0.8 * b[2], b[3]]
                    z = z_en(f); bx = [cx + (b[0] - cx) * z, cy + (b[1] - cy) * z, b[2] * z, b[3] * z]
                    if bx[0] < x0 + ancho and bx[0] + bx[2] > x0 and bx[1] < y0 + caja_h and bx[1] + bx[3] > y0:
                        avisos.append(f"tarjeta {r['t0']}: pisa la cara (cuadro {f}): usar el otro lugar")
                        break

    avisos += B.revisar_efectos(EFECTOS)
    if MUSICA:
        sys.path.insert(0, str(Path.home() / "Claude-bases/musica-sin-copyright"))
        import musica as M
        motivo = M.chequear(MUSICA["tema"], str(T))
        if motivo:
            errores.append(f"música {MUSICA['tema']}: {motivo}")

    datos = {"n": n, "fps": FPS, "palabras": pal, "clave": CLAVE, "recursos": RECURSOS, "zoom": ZOOM,
             "cara": {"x": round(cx), "y": round(cy)}, "sub_top": sub_top, "efectos": [list(e) for e in EFECTOS],
             "musica": MUSICA}
    json.dump(datos, open(T / "proyecto/src/datos.json", "w"), ensure_ascii=False, indent=1)
    print(f"datos.json: {dur:.2f} s ({n} cuadros), {len(pal)} palabras, {len(RECURSOS)} recursos, {len(ZOOM)} zoom, "
          f"{len(EFECTOS)} efectos, música {MUSICA['tema'] if MUSICA else 'no'}; cara en ({cx:.0f}, {cy:.0f}), "
          f"boca hasta y {boca:.0f}, subtítulo en y {sub_top}")
    for a_ in avisos:
        print("AVISO", a_)
    if errores:
        sys.exit("ERRORES:\n  " + "\n  ".join(errores))


if __name__ == "__main__":
    main()
