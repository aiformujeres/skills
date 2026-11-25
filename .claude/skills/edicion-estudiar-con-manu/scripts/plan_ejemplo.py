#!/usr/bin/env python3
"""Plan de un video de edicion-estudiar-con-manu (16:9). EJEMPLO = la muestra del 19/10/26 (v7: hook 7,5-21,24 s, pieza 1 partida en 10,70-11,30 para sacar la pausa antes de "Te voy a contar", +
cuerpo 84-160 s del crudo de Manu): reescribir RECURSOS, ZOOM, EFECTOS, CLAVE, MUSICA y HOOK_FIN.
La cadencia (FPS) no se toca: sale de tmp/cortes.json (plan.json "fps": "crudo").
Escribe proyecto/src/datos.json y palabras.txt; prepara el b-roll (1920x1080, cadencia del crudo, sin audio) en
proyecto/public/media/broll/. Tiempos en segundos de SALIDA (palabras.txt).

uso: ~/.local/share/demucs-venv/bin/python <T>/plan.py
Tipos de recurso (Estilo.tsx):
  broll   b-roll a pantalla completa. clip, desde (s del clip). Opcional: titulo {chica, chica_t[], grande, grande_t
          (número o lista: una entrada por palabra de `grande`), color, remate, remate_t, remate_color, hasta} o frase
          {lineas[], t[], hasta}. Si falta `hasta`, plan.py lo pone donde termina la voz de la última palabra del texto
          (sale apenas termina la frase). Hasta ahí se esconde el subtítulo; después el stock sigue con subtítulo.
Ritmo del hook (Leandro 19/10/26, "más dinámico"): cada texto en pantalla <= TOPE_PREGUNTA (1,5 s) desde su primera
palabra, y ningún plano del hook (0 a HOOK_FIN) dura más de TOPE_PLANO_HOOK (2 s). Una pregunta larga se parte en
pedazos, cada uno sobre otro plano de stock (o set con punch-in). plan.py avisa si algo pasa esos topes.
  palabra palabra gigante sobre el set, DEBAJO del mentón (plan.py calcula `top` con la cara y el zoom). texto, color
          (amarillo | celeste | lima; rojo no: sobre el set oscuro no se lee). Esconde el subtítulo.
  apilado texto gigante apilado de 2023 (2 a 4 líneas, la última en celeste). lineas[], t[]. Va debajo del mentón y
          se achica para entrar hasta el borde de la zona (juez 19/10/26: encima tapaba la boca). Esconde el subtítulo.
"""
from __future__ import annotations

import json, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude/skills/analizar-edicion/base"))
import comun as B  # noqa: E402

T = Path(__file__).resolve().parent
# la salida va a la cadencia del crudo (plan.json "fps": "crudo" -> cortar.py la deja en tmp/cortes.json). 24 -> 30
# repite 1 cuadro de cada 5 y la cara se ve a tirones (Leandro 19/10/26). Nada de 30 fijo.
_C = json.load(open(T / "tmp/cortes.json"))
FPS = _C["fps"]                                  # número (23.976... o 30) para Remotion y cuentas
FPS_TXT = _C.get("fps_txt", str(FPS))           # fracción exacta para ffmpeg (24000/1001)
ANCHO, ALTO = 1920, 1080
BROLL_CRUDO = T / "broll"                       # clips de Pexels tal como bajaron
BROLL_PUB = T / "proyecto/public/media/broll"   # convertidos a 1920x1080, cadencia del crudo, sin audio
HOOK_FIN = 18.42        # fin del montaje del hook (s de salida; v7 -0,60 por la pausa de 0:03; v5 19,02; v5 +0,25 por "comunicación" entero; v4 18,77)
TOPE_PREGUNTA = 1.5     # s máximos de un texto del hook en pantalla (de su primera palabra a `hasta`)
TOPE_PLANO_HOOK = 2.0   # s máximos de un plano quieto en el hook (stock, set o zoom)
SUB = {"y": 869, "alto": 70, "margen_boca": 40}  # subtítulo: centro en y 904 (84 % del alto), cuerpo 70 px

# resaltado del subtítulo (raro en Manu: ~0,4 por minuto), amarillo #F6D408
CLAVE: list[str] = ["posible"]

AM, CE, RO = "amarillo", "celeste", "rojo"
RECURSOS: list[dict] = [
    # ---------------------------------------------------------------- hook (0 a 19,02): montaje rápido
    # Leandro 19/10/26: "se queda demasiado tiempo la pregunta; más dinámico". Cada texto <= TOPE_PREGUNTA (1,5 s), entra
    # palabra por palabra con la voz y sale apenas termina la frase (plan.py pone `hasta` con la energía de la voz).
    # Bajo una pregunta larga, un plano de stock por pedazo (~1-1,5 s). Ningún plano del hook > TOPE_PLANO_HOOK (2 s).
    # v4 (19/10/26): arranca en la 2a toma de "¿Cómo podés...?" (crudo 7,60) y se sacó la 1a "¿Realmente existe la
    # pasión?" (crudo 86,58-88,45): fuera "LA PASIÓN?"; "¿REALMENTE EXISTE" pasa a la pregunta que queda.
    {"tipo": "broll", "t0": 0.00, "t1": 0.85, "clip": "pensando_2", "desde": 2.0,
     "titulo": {"chica": "¿CÓMO PODÉS HACER PARA", "chica_t": [0.05, 0.23, 0.47, 0.67]},
     "que_se_ve": "alguien pensando mientras pregunta cómo elegir"},
    {"tipo": "broll", "t0": 0.85, "t1": 2.00, "clip": "estudiantes_2", "desde": 1.0,
     "titulo": {"chica": "ELEGIR UNA CARRERA QUE REALMENTE", "chica_t": [0.85, 1.17, 1.29, 1.59, 1.73]},
     "que_se_ve": "estudiantes saliendo de la facultad = elegir carrera"},
    {"tipo": "broll", "t0": 2.00, "t1": 3.15, "clip": "pasion_1", "desde": 1.0,
     "titulo": {"grande": "¿TE APASIONE?", "grande_t": [2.02, 2.56], "color": CE},
     "que_se_ve": "artesano concentrado en su taller = pasión"},
    {"tipo": "broll", "t0": 4.44, "t1": 5.77, "clip": "cuaderno_2", "desde": 1.0,
     "que_se_ve": "alguien anotando: elegir una carrera"},
    {"tipo": "broll", "t0": 9.04, "t1": 10.60, "clip": "profe_canto_2", "desde": 1.0,
     "que_se_ve": "director de coro: a lo que me apasiona"},
    {"tipo": "broll", "t0": 10.60, "t1": 12.50, "clip": "cantante_1", "desde": 1.0,
     "titulo": {"chica": "QUE ES", "chica_t": [11.30, 11.48], "grande": "COMUNICAR", "grande_t": [11.58], "color": AM},
     "que_se_ve": "micrófono en escenario + COMUNICAR"},
    {"tipo": "broll", "t0": 14.54, "t1": 15.42, "clip": "pensando_2", "desde": 7.0,
     "titulo": {"chica": "¿REALMENTE EXISTE", "chica_t": [14.72, 15.02]},
     "que_se_ve": "alguien que se pregunta si existe esa profesión"},
    {"tipo": "apilado", "t0": 15.42, "t1": 16.88, "lineas": ["¿ESA", "PROFESIÓN"], "t": [15.42, 16.06],
     "que_se_ve": "la pregunta en texto gigante sobre él"},
    {"tipo": "broll", "t0": 16.88, "t1": 18.42, "clip": "cantante_2", "desde": 1.0,
     "titulo": {"grande": "QUE NOS APASIONA?", "grande_t": [16.88, 17.10, 17.26], "color": AM},
     "que_se_ve": "micrófono con luces = lo que nos apasiona"},
    # ---------------------------------------------------------------- cuerpo
    {"tipo": "palabra", "t0": 24.33, "t1": 25.45, "texto": "NO MONETIZA", "color": AM,
     "que_se_ve": "lo que dice, en grande"},
    {"tipo": "palabra", "t0": 28.29, "t1": 29.55, "texto": "IMPOSIBLE", "color": AM, "que_se_ve": "lo que dice"},
    {"tipo": "broll", "t0": 33.05, "t1": 36.23, "clip": "pensando_1", "desde": 1.0,
     "frase": {"lineas": ["LA PASIÓN MUCHAS VECES", "CAMBIA EN TU VIDA"], "t": [33.13, 34.33]},
     "que_se_ve": "alguien leyendo y pensando: la pasión cambia"},
    {"tipo": "broll", "t0": 44.61, "t1": 47.85, "clip": "cantante_3", "desde": 3.0,
     "titulo": {"chica": "PODÉS DEDICARTE A SER", "chica_t": [44.61, 44.87, 45.29, 45.43], "grande": "CANTANTE",
                "grande_t": 45.53, "color": AM},
     "que_se_ve": "una cantante con su banda"},
    {"tipo": "broll", "t0": 47.85, "t1": 52.28, "clip": "profe_canto_1", "desde": 2.0,
     "titulo": {"chica": "EL MEJOR", "chica_t": [48.77, 48.85], "grande": "PROFESOR DE CANTO", "grande_t": 49.11,
                "color": CE},
     "que_se_ve": "una clase de canto"},
    {"tipo": "broll", "t0": 52.28, "t1": 55.39, "clip": "futbol_2", "desde": 2.0,
     "titulo": {"chica": "DEDICARTE AL", "chica_t": [52.57, 52.97], "grande": "FÚTBOL", "grande_t": 53.15,
                "color": AM},
     "que_se_ve": "partido de fútbol"},
    {"tipo": "broll", "t0": 55.39, "t1": 59.90, "clip": "fisio_1", "desde": 1.5,
     "titulo": {"chica": "EL MEJOR", "chica_t": [56.35, 56.49], "grande": "FISIOTERAPEUTA", "grande_t": 56.69,
                "color": CE, "remate": "DEPORTIVO", "remate_t": 57.47},
     "que_se_ve": "fisioterapeuta trabajando con un paciente"},
    {"tipo": "broll", "t0": 64.70, "t1": 67.85, "clip": "pasion_2", "desde": 2.0,
     "frase": {"lineas": ["PERO SÍ PODÉS TRABAJAR", "EN EL SECTOR QUE TE APASIONA"], "t": [64.73, 65.89]},
     "que_se_ve": "alguien trabajando en su taller = el sector que le apasiona"},
    {"tipo": "apilado", "t0": 71.27, "t1": 74.40, "lineas": ["NO TENÉS QUE ELEGIR", "UNA CARRERA", "QUE TE APASIONE"],
     "t": [71.27, 72.39, 73.47], "que_se_ve": "la idea central en texto gigante"},
    {"tipo": "broll", "t0": 74.40, "t1": 77.98, "clip": "estudiantes_1", "desde": 1.0,
     "que_se_ve": "estudiantes charlando: vivir de algo que te apasiona"},
    {"tipo": "broll", "t0": 77.98, "t1": 80.10, "clip": "cuaderno_1", "desde": 2.0,
     "titulo": {"chica": "ELEGÍ UN", "chica_t": [77.98, 78.44], "grande": "SECTOR", "grande_t": 78.58, "color": AM,
                "remate": "QUE TE APASIONA", "remate_t": 79.08},
     "que_se_ve": "alguien anotando su decisión"},
]

# jump cuts en el set: alternar 1,0 y 1,2 (spec corte.punch_in_set). Bordes en un corte o en una pausa entre palabras.
ZOOM: list[dict] = [
    {"t0": 3.66, "t1": 4.44, "z": 1.2, "modo": "punch"},
    {"t0": 7.62, "t1": 9.04, "z": 1.2, "modo": "punch"},
    {"t0": 13.86, "t1": 14.54, "z": 1.2, "modo": "punch"},
    {"t0": 15.42, "t1": 16.88, "z": 1.2, "modo": "punch"},
    {"t0": 21.95, "t1": 24.33, "z": 1.2, "modo": "punch"},
    {"t0": 27.50, "t1": 33.05, "z": 1.2, "modo": "punch"},
    {"t0": 36.23, "t1": 38.86, "z": 1.2, "modo": "punch"},
    {"t0": 42.19, "t1": 44.61, "z": 1.2, "modo": "punch"},
    {"t0": 80.10, "t1": 82.40, "z": 1.2, "modo": "punch"},
]

# efectos del banco de Tiago: pegados a cortes y entradas de texto (spec sfx: click, golpe, pop)
EFECTOS: list[tuple] = [
    (0.05, "impacto_intro"), (0.85, "clic_select"), (2.02, "pop_duro"), (4.44, "whoosh_aire"), (11.58, "impacto_grave"),
    (14.54, "whoosh_barrido"), (15.42, "clic_check"), (16.88, "impacto_whoosh"),
    (24.33, "pop_duro"), (33.05, "whoosh_rapido"), (44.61, "clic_check"), (45.53, "pop_duro"), (49.11, "impacto_zoom"),
    (53.15, "clic_burbuja"), (56.69, "impacto_grave"), (64.70, "whoosh_barrido"), (77.98, "whoosh_rapido"),
    (78.58, "impacto_zoom"),
]

# cama instrumental (spec: 6 de 6 con música; Vyaw 120 bpm)
MUSICA: dict | None = {"tema": "mixkit-sad-jazz-649", "desde": None, "entra": 0}


def mediana(v):
    v = sorted(v)
    return v[len(v) // 2] if v else None


def fin_voz(t, e, umbral=-38.0, hueco=0.12):
    """Segundo en que termina la voz que sigue a t: primer tramo de `hueco` s por debajo de `umbral` dB."""
    k, n = int(t * 100), int(hueco * 100)
    while k < len(e) - n:
        if (e[k:k + n] < umbral).all():
            return k / 100
        k += 1
    return len(e) / 100


def preparar_broll(r, errores):
    """Corta y convierte el clip a 1920x1080, a la cadencia del crudo, sin audio (una vez; se reusa si ya está)."""
    src = BROLL_CRUDO / f"{r['clip']}.mp4"
    if not src.exists():
        errores.append(f"broll {r['t0']}: no está {src.name}")
        return
    largo = r["t1"] - r["t0"] + 0.5
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                         "csv=p=0", str(src)]).decode())
    if r["desde"] + largo > dur:
        errores.append(f"broll {r['t0']}: {r['clip']} dura {dur:.1f} s, no alcanza desde {r['desde']}")
        return
    nombre = f"{r['clip']}_{r['desde']:.1f}_{largo:.2f}_{FPS_TXT.replace('/', '-')}.mp4"
    r["src"] = f"media/broll/{nombre}"
    dst = BROLL_PUB / nombre
    if dst.exists():
        return
    BROLL_PUB.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{r['desde']:.3f}", "-t", f"{largo:.3f}",
                    "-i", str(src), "-an", "-vf",
                    "scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,fps=" + FPS_TXT + ",setsar=1",
                    "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", str(dst)], check=True)


def main():
    plan = json.load(open(T / "plan.json"))
    c = json.load(open(T / "tmp/cortes.json"))
    ws = json.load(open(T / plan.get("palabras", "palabras/crudo.json")))["words"]
    dur, n = c["dur"], min(round(c["dur"] * FPS), int(c["dur_video"] * FPS))
    errores, avisos = [], []
    sys.path.insert(0, str(Path.home() / ".claude/skills/edicion-youtube/scripts"))
    import numpy as np
    from energia import db
    voz = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(T / "tmp/voz.wav"), "-ac", "1",
                                        "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    energia = db(voz)

    pal = []
    for p in c["piezas"]:
        for w in ws:
            if p["desde"] <= (w["start"] + w["end"]) / 2 < p["hasta"]:
                t = p["sal"] + max(w["start"], p["desde"]) - p["desde"]
                t1 = p["sal"] + min(w["end"], p["hasta"]) - p["desde"]
                pal.append({"w": w["word"].strip(), "t": round(t, 3), "t1": round(max(t1, t + 0.05), 3)})
    (T / "palabras.txt").write_text("".join(f"{k:4d}  {w['t']:7.2f}  {w['w']}\n" for k, w in enumerate(pal)))

    car = json.load(open(T / "tmp/caras.json"))
    k = ANCHO / car["ancho"]
    caras = {int(f): [v * k for v in b] for f, b in car["cajas"].items()}
    cx = mediana([b[0] + b[2] / 2 for b in caras.values()]) or ANCHO / 2
    cy = mediana([b[1] + b[3] / 2 for b in caras.values()]) or ALTO * 0.4

    # un borde de zoom vale si cae en un corte, en el borde de un b-roll o en una pausa entre palabras
    bordes_broll = [x for r in RECURSOS if r["tipo"] == "broll" for x in (r["t0"], r["t1"])]
    for z in ZOOM:
        if z["modo"] not in ("punch", "suave"):
            errores.append(f"zoom {z['t0']}: modo {z['modo']} (punch o suave)")
        if not 1.03 <= z["z"] <= 1.25:
            errores.append(f"zoom {z['t0']}: z {z['z']} fuera de 1,03 a 1,25")
        for borde in (z["t0"], z["t1"]):
            if not 0.05 < borde < dur - 0.05:
                continue
            en_corte = any(abs(borde - s) <= 0.07 for s in c["saltos"] + bordes_broll)
            en_pausa = not any(w["t"] + 0.03 < borde < w["t1"] - 0.03 for w in pal)
            if not (en_corte or en_pausa):
                avisos.append(f"zoom {z['t0']}-{z['t1']}: {borde} parte una palabra")

    def z_en(f):
        t = f / FPS
        return max([q["z"] for q in ZOOM if q["t0"] <= t < q["t1"]] or [1.0])

    bocas = sorted(cy + (b[1] + 0.8 * b[3] - cy) * z_en(f) for f, b in caras.items())
    boca = bocas[int(0.98 * (len(bocas) - 1))] if bocas else 0
    sub_top = max(SUB["y"], round(boca + SUB["margen_boca"]))
    if sub_top > 1026 - SUB["alto"]:
        errores.append(f"el subtítulo taparía la boca (boca en y {boca:.0f} con el zoom)")

    # textos sobre el set (palabra, apilado): debajo del mentón de ese tramo (con el zoom), nunca sobre boca ni nariz
    def menton(t0, t1):
        v = sorted(cy + (b[1] + b[3] - cy) * z_en(f) for f, b in caras.items() if t0 * FPS <= f < t1 * FPS)
        return v[int(0.95 * (len(v) - 1))] if v else cy + 200
    def tiempos(r):
        """Entradas de todas las palabras/líneas del texto del recurso (para saber cuándo empieza y termina)."""
        tx = r.get("titulo") or r.get("frase") or {}
        g = tx.get("grande_t", [])
        v = list(tx.get("chica_t", [])) + list(tx.get("t", [])) + (g if isinstance(g, list) else [g])
        v += [tx["remate_t"]] if "remate_t" in tx else []
        v += list(r.get("t", [])) if r["tipo"] == "apilado" else [r["t0"]] if r["tipo"] == "palabra" else []
        return sorted(v)

    sin_sub = []
    for r in RECURSOS:
        tx = r.get("titulo") or r.get("frase")
        # última palabra dicha del texto. La última entrada puede traer varias palabras (línea de frase o apilado,
        # grande o remate de una vez, palabra de 2 términos): se cuentan.
        k_ult = None
        if tiempos(r):
            src = tx or {}
            ent = [(x, 1) for x in src.get("chica_t", [])]
            g = src.get("grande_t")
            ent += [(x, 1) for x in g] if isinstance(g, list) else [(g, len(src["grande"].split()))] if g is not None else []
            ent += [(src["remate_t"], len(src["remate"].split()))] if "remate_t" in src else []
            ent += [(x, len(l.split())) for x, l in zip(src.get("t", []), src.get("lineas", []))]
            ent += [(x, len(l.split())) for x, l in zip(r.get("t", []), r.get("lineas", []))]
            ent += [(r["t0"], len(r["texto"].split()))] if r["tipo"] == "palabra" else []
            t_u, n_u = max(ent)
            k = min(range(len(pal)), key=lambda j: abs(pal[j]["t"] - t_u))
            k_ult = min(len(pal) - 1, k + n_u - 1)
        if tx and "hasta" not in tx and k_ult is not None:
            # sale apenas termina la voz de la última palabra del texto (más 0,08 s), nunca después del plano.
            ult = pal[k_ult]
            tx["hasta"] = round(min(r["t1"], max(ult["t"] + 0.25, fin_voz(ult["t"] + 0.1, energia) + 0.08)), 2)
        if tiempos(r) and r["t0"] < HOOK_FIN:
            fin = tx["hasta"] if tx else r["t1"]
            if fin - tiempos(r)[0] > TOPE_PREGUNTA + 0.05:
                avisos.append(f"hook {r['tipo']} {r['t0']}: el texto queda {fin - tiempos(r)[0]:.2f} s (tope "
                              f"{TOPE_PREGUNTA} s): partirlo en otro plano o sacarlo antes")
        if r["tipo"] in ("palabra", "apilado"):
            r["top"] = round(menton(r["t0"], r["t1"]) + 24)
            libre = 1026 - r["top"]
            n_l = len(r.get("lineas", [])) or 1
            px = min(180 if r["tipo"] == "apilado" else 170, libre / (n_l * (1.08 if n_l > 1 else 1.0)))
            if px < 90:
                errores.append(f"{r['tipo']} {r['t0']}: debajo del mentón entra a {px:.0f} px (mín 90): menos líneas o "
                               f"sacar el zoom de ese tramo")
            if r["tipo"] == "palabra" and r.get("color") == "rojo":
                errores.append(f"palabra {r['t0']}: rojo sobre el set no se lee; amarillo (rojo solo en título de stock)")
        if not (0 <= r["t0"] < r["t1"] <= dur + 0.01):
            errores.append(f"{r['tipo']} {r['t0']}-{r['t1']}: fuera del video ({dur:.2f} s)")
        if r["t1"] - r["t0"] < 0.4:
            errores.append(f"{r['tipo']} {r['t0']}: dura menos de 0,4 s")
        if not r.get("que_se_ve"):
            errores.append(f"{r['tipo']} {r['t0']}: falta que_se_ve")
        if r["tipo"] == "broll":
            preparar_broll(r, errores)
        if r["tipo"] in ("apilado", "palabra"):
            sin_sub.append([r["t0"], r["t1"]])
        elif r.get("titulo") or r.get("frase"):
            # el subtítulo sigue hasta que entra la primera palabra del título (stock solo al principio del plano)
            tx = r.get("titulo") or r.get("frase")
            ini = tiempos(r)[0] if tiempos(r) else r["t0"]
            desde = max(r["t0"], ini - 0.05) if ini - r["t0"] > 0.6 else r["t0"]
            k_ini = min(range(len(pal)), key=lambda j: abs(pal[j]["t"] - ini))
            if (r["t0"] < HOOK_FIN and k_ini and pal[k_ini - 1]["t"] >= r["t0"] - 0.02
                    and not pal[k_ini - 1]["w"].endswith((".", "?", "!"))):
                desde = r["t0"]   # hook: el bloque de subtítulo anterior adelantaría las palabras del título
            sin_sub.append([desde, tx.get("hasta", r["t1"])])
        if (r["tipo"] in ("apilado", "palabra") or tx) and k_ult is not None and k_ult + 1 < len(pal):
            # el subtítulo no repite lo que ya dijo el texto: vuelve recién con la palabra siguiente (si es dentro de 3 s)
            sig = pal[k_ult + 1]["t"]
            if 0 < sig - sin_sub[-1][1] < 3:
                sin_sub[-1][1] = round(sig - 0.02, 2)
        gt = r.get("titulo", {}).get("grande_t")
        for lista, ts in ((r.get("titulo", {}).get("chica", "").split(), r.get("titulo", {}).get("chica_t", [])),
                          (r.get("titulo", {}).get("grande", "").split() if isinstance(gt, list) else [], gt
                           if isinstance(gt, list) else []),
                          (r.get("lineas", []), r.get("t", [])),
                          (r.get("frase", {}).get("lineas", []), r.get("frase", {}).get("t", []))):
            if len(lista) != len(ts):
                errores.append(f"{r['tipo']} {r['t0']}: {len(lista)} palabras/líneas y {len(ts)} tiempos")

    # ritmo: cambios de plano (saltos + bordes de b-roll + bordes de zoom) por minuto y tiempo sin la cara
    cambios = sorted({round(x, 2) for x in c["saltos"] + bordes_broll + [b for z in ZOOM for b in (z["t0"], z["t1"])]
                      if 0.05 < x < dur - 0.05})
    # hook: ningún plano quieto más de TOPE_PLANO_HOOK
    bordes_hook = [0.0] + [x for x in cambios if x < HOOK_FIN] + [HOOK_FIN]
    largos = [(a, b) for a, b in zip(bordes_hook, bordes_hook[1:]) if b - a > TOPE_PLANO_HOOK + 0.05]
    for a, b in largos:
        avisos.append(f"hook: plano {a:.2f}-{b:.2f} quieto {b - a:.2f} s (tope {TOPE_PLANO_HOOK} s): stock, punch-in o corte")
    n_h = len(bordes_hook) - 2
    print(f"hook 0-{HOOK_FIN}: {n_h} cambios = {n_h / HOOK_FIN * 60:.0f}/min, plano más largo "
          f"{max(b - a for a, b in zip(bordes_hook, bordes_hook[1:])):.2f} s")
    sin_cara = sum(r["t1"] - r["t0"] for r in RECURSOS if r["tipo"] == "broll")
    print(f"ritmo: {len(cambios)} cambios de plano = {len(cambios) / dur * 60:.1f}/min; "
          f"sin la cara {sin_cara:.1f} s = {sin_cara / dur * 100:.0f} %")

    avisos += B.revisar_efectos(EFECTOS)
    if MUSICA:
        sys.path.insert(0, str(Path.home() / "Claude-bases/musica-sin-copyright"))
        import musica as M
        motivo = M.chequear(MUSICA["tema"], str(T))
        if motivo:
            errores.append(f"música {MUSICA['tema']}: {motivo}")

    datos = {"n": n, "fps": FPS, "palabras": pal, "clave": CLAVE, "recursos": RECURSOS, "zoom": ZOOM,
             "cara": {"x": round(cx), "y": round(cy)}, "sub_top": sub_top, "sin_sub": sin_sub,
             "efectos": [list(e) for e in EFECTOS], "musica": MUSICA,
             "hook_fin": HOOK_FIN, "tope_pregunta": TOPE_PREGUNTA}
    json.dump(datos, open(T / "proyecto/src/datos.json", "w"), ensure_ascii=False, indent=1)
    print(f"datos.json: {dur:.2f} s ({n} cuadros), {len(pal)} palabras, {len(RECURSOS)} recursos, {len(ZOOM)} zoom, "
          f"{len(EFECTOS)} efectos, música {MUSICA['tema'] if MUSICA else 'no'}; cara en ({cx:.0f}, {cy:.0f}), "
          f"boca hasta y {boca:.0f}, subtítulo arriba en y {sub_top}")
    for a_ in avisos:
        print("AVISO", a_)
    if errores:
        sys.exit("ERRORES:\n  " + "\n  ".join(errores))


if __name__ == "__main__":
    main()
