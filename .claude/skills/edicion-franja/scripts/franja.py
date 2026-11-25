#!/usr/bin/env python3
"""Franja de Manuel Casaubon sobre un clip de la lista de cortes de `clipear-podcast`.

Lienzo negro 1080x1920, el video horizontal en una franja al medio (encuadrado en la cara, con zoom lento por plano que
vuelve al principio en cada corte), título fijo arriba y subtítulo serif de una línea abajo. Medidas de los tutoriales
de Tella de Manuel (orgánico); --anuncio sube todo a la zona segura de Reels.

uso: $PY franja.py <spec.json> --clip N --titulo "LÍNEA 1|LÍNEA 2" --musica <tema> [--desde S] [--salida <carpeta>]
                   [--anuncio] [--sin-musica] [--celular]
     <tema>: id de ~/Claude-bases/musica-sin-copyright (musica.py elegir). Frena si otro video ya lo usó.
     Al terminar audita cada corte (kit-cortes) y frena si hay ❌. Solo el control sobre un render hecho:
     $PY franja.py <spec.json> --clip N --solo-cortes [--salida <carpeta>]
     PY=~/.local/share/demucs-venv/bin/python

Qué toma de la lista de cortes (cortes.plan con verificar y apretar): las piezas YA cortadas en silencio, sin fugas ni
tropiezos, y con las pausas de más de 0,35 s apretadas a 0,13. Entre piezas NO se suma pausa (cada unión ya trae su
aire; la franja del 01/10 sumaba 0,22 s fijos y quedó en 0,25 de mediana y 0,63 de máximo).

Lee la fuente en 4K: el encuadre y el zoom salen de la imagen completa, no de una copia achicada.
Voz y video del mismo mapa: cada tramo de video arranca en el cuadro que le toca por el tiempo de salida acumulado
(memoria video-y-voz-del-mismo-mapa), así no se acumula desfase.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter1d, median_filter, uniform_filter1d
from scipy.signal import butter, lfilter

AQUI = Path(__file__).resolve().parent
REC = AQUI.parent / "recursos"
sys.path.insert(0, str(Path.home() / ".claude/skills/clipear-podcast/scripts"))
import cortes as K  # noqa: E402
sys.path.insert(0, str(Path.home() / "Claude-bases/musica-sin-copyright"))
import musica as MU  # noqa: E402  (catálogo sin copyright, registro de usadas, ducking y medición en LU)

W, H = 1080, 1920
SR = 48000
LAYOUTS = {   # medidas de Manuel (Tella, orgánico) y la versión para anuncios (zona segura de Reels, y 270-1248)
    "casaubon": dict(BAND_Y=650, BAND_H=616, TIT_TECHO=420, TIT_PISO=553, SUB_TOP=1317),
    "anuncio": dict(BAND_Y=480, BAND_H=608, TIT_TECHO=300, TIT_PISO=418, SUB_TOP=1126),
}
TIT_PASO = 84             # entre líneas del título (medido en su pantalla)
CARA_FRAC = 0.22          # alto de la cara / alto de la franja
CARA_Y = 0.36             # centro de la cara desde arriba de la franja
ZOOM_TOTAL = 70 / 65      # 65 -> 70 % por plano, de punta a punta
COLOR = "curves=all='0/0 0.25/0.21 0.5/0.5 0.75/0.8 1/1',eq=saturation=1.04"   # automático + contraste
# música: MU.OBJETIVO_LU (15,5 LU) bajo la voz mientras habla, ducking de 4 dB; el EQ de Manuel (1150 Hz) + hueco en 2,5 kHz
EQ_MUSICA = "equalizer=f=1150:t=q:w=4:g=-18," + MU.EQ_VOZ
COMP_VOZ = "acompressor=threshold=-28dB:ratio=2:attack=2:release=150:makeup=6.3"
CADENA = "alimiter=limit=0.84:attack=1:release=30:level=disabled"
# 08/10/26: se sacaron Alej, Dragonfly y Ylang Ylang (los temas de Manuel, CON DERECHOS). Solo temas del catálogo libre.
MINUSCULA = {"no", "capaz", "porque", "pero", "y", "que", "entonces", "o", "si", "es", "lo", "la", "el", "los", "las",
             "un", "una", "de", "en", "con", "para", "yo", "vos", "eso", "esto", "tipo", "bueno", "ahora", "como", "cuando"}
CORTE_CAMARA = 22.0       # diferencia media (0-255) entre cuadros a 10 cps que se toma como cambio de cámara


def arg(nombre, defecto=None):
    return sys.argv[sys.argv.index(nombre) + 1] if nombre in sys.argv else defecto


def fps_fuente(fuente):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=r_frame_rate,width,height", "-of", "json", fuente], capture_output=True, text=True, check=True)
    s = json.loads(r.stdout)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return int(n) / int(d), s["r_frame_rate"], int(s["width"]), int(s["height"])


# ---------------------------------------------------------------- plan
def superficie(spec, pz, W_):
    """Cómo se escribe cada palabra en los subtítulos: la transcripción del episodio viene sin signos en tramos
    enteros ("no tiene importancia porque opino que...") y con tuteo ("opinas"). Se toma la forma de la transcripción
    literal de la pieza ya cortada ("¿Por qué opino...? Porque...", "opinás") donde las dos coinciden palabra a palabra."""
    import difflib
    import verificar as V
    cache = Path(spec["_spec"]).parent / "_verificacion"; cache.mkdir(exist_ok=True)
    sup, pausa_despues = {}, set()
    for p in pz:
        # solo v3 (V.oir pedía también turbo, que acá no se usa: 10/10/26)
        lit = V.groq_literal(spec["fuente"], p["sub"], "whisper-large-v3", cache)
        # "intento..." seguido de 2 s de silencio es una pausa de verdad (el chiste): esos puntos suspensivos quedan
        for a_, b_ in zip(lit, lit[1:]):
            if a_["word"].endswith(("...", "…")) and b_["t"] - a_["t"] > 1.2:   # el fin lo estira Whisper
                pausa_despues.add(id(a_))
        a = [W_[k]["n"] for k in p["ks"]]; b = [w["n"] for w in lit]
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op == "equal":
                for q in range(i2 - i1):
                    w = lit[j1 + q]
                    sup[p["ks"][i1 + q]] = w["word"] + ("\u2009" if id(w) in pausa_despues else "")
            elif op == "replace" and "".join(a[i1:i2]) == "".join(b[j1:j2]):
                # "porque" en el episodio y "¿Por qué" en lo que se oye: va la forma que se oye, en la primera palabra
                sup[p["ks"][i1]] = " ".join(w["word"] for w in lit[j1:j2])
                for q in range(i1 + 1, i2):
                    sup[p["ks"][q]] = ""
    # los puntos suspensivos de un tropiezo que se sacó ("mejor...") no van en el subtítulo
    # (los que no tienen pausa después, de un tropiezo que se sacó: "mejor..." -> "mejor")
    return {k: (v.rstrip("\u2009") if v.endswith("\u2009") else re.sub(r"(\.\.\.|…)$", "", v)) for k, v in sup.items()}


def plan(spec, clip):
    W_ = K.palabras(spec["palabras"])
    pz = K.plan(spec, clip, verificar=True, apretar="--sin-apretar" not in sys.argv)
    sup = superficie(spec, pz, W_)
    subs, t = [], 0.0
    for p in pz:
        reparto = [[] for _ in p["sub"]]
        for k in p["ks"]:
            j = next((j for j, (x, y) in enumerate(p["sub"]) if W_[k]["s0"] < y), len(p["sub"]) - 1)
            reparto[j].append(k)
        for j, (x, y) in enumerate(p["sub"]):
            subs.append(dict(src0=x, src1=y, grupo=p["i"], ks=reparto[j], out0=t, out1=t + (y - x)))
            t += y - x
    return subs, t, W_, sup


# ---------------------------------------------------------------- control de cortes (08/10/26)
KIT = Path.home() / "Claude-bases/kit-cortes/chequear_cortes.py"


def controlar_cortes(subs, W_, out, trabajo, fuente):
    """Regla de Leandro: "los cortes tienen que ser perfectos; si queda mal, no lo pongas". Audita cada unión de tramos
    (cortes entre piezas y pausas apretadas) con ~/Claude-bases/kit-cortes/chequear_cortes.py: --piezas (tramos en
    tiempo de la fuente), --voz (voz_comp.wav, la voz del video sin música), --texto (palabras de cada tramo) y --fuente
    (el video original, mismo -ss que leer_voz: desfase 0). Deja _trabajo/NN/cortes/. Devuelve (filas, malos)."""
    sal = trabajo / "cortes"; sal.mkdir(exist_ok=True)
    json.dump([[round(s["out0"], 4), round(s["src0"], 4), round(s["src1"], 4)] for s in subs], open(sal / "piezas.json", "w"))
    txt = []
    for s in subs:
        for k in s["ks"]:
            w = W_[k]
            t = min(max(w["s0"], s["src0"]), s["src1"]) - s["src0"] + s["out0"]
            f = min(max(w["e0"], s["src0"]), s["src1"]) - s["src0"] + s["out0"]
            txt.append({"w": w["ver"], "t": round(t, 3), "f": round(max(f, t + 0.02), 3)})
    json.dump(txt, open(sal / "palabras_linea.json", "w"), ensure_ascii=False)
    r = subprocess.run(["python3", str(KIT), str(out), "--salida", str(sal), "--piezas", str(sal / "piezas.json"),
                        "--voz", str(trabajo / "voz_comp.wav"), "--texto", str(sal / "palabras_linea.json"),
                        "--fuente", str(fuente), "--desfase", "0"], capture_output=True, text=True)
    (sal / "salida.txt").write_text(r.stdout + r.stderr)
    if r.returncode not in (0, 1) or not (sal / "cortes.json").exists():
        raise SystemExit(f"el control de cortes no corrió (ver {sal / 'salida.txt'}): no entregar")
    filas = json.load(open(sal / "cortes.json"))
    n = {e: sum(1 for m in filas if m["total"] == e) for e in ("✅", "🟡", "❌")}
    malos = [f'{m["t"]:.2f} s «{m["sale"]} | {m["entra"]}»' for m in filas if m["total"] == "❌"]
    print(f'cortes: ✅ {n["✅"]} · 🟡 {n["🟡"]} · ❌ {n["❌"]} -> {sal / "informe.md"} (mirar pares_*.jpg siempre; '
          f'en cada 🟡, audio_*.jpg)', flush=True)
    return filas, malos


# ---------------------------------------------------------------- audio
def leer_voz(fuente, a, b):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{a:.4f}", "-i", fuente, "-t", f"{b - a:.4f}",
                        "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32).astype(np.float64)
    n = int(round((b - a) * SR))
    return x[:n] if len(x) >= n else np.concatenate([x, np.zeros(n - len(x))])


def audio(subs, total, fuente, musica, trabajo):
    """musica: (archivo, desde) o None. Devuelve (mezcla.wav, medida de la música contra la voz o None)."""
    voz = np.zeros(int(total * SR) + SR)
    f = int(0.006 * SR)
    for s in subs:
        x = leer_voz(fuente, s["src0"], s["src1"])
        # fundido_sale: salida que corta en voz (un «eh» pegado a la palabra, edicion-simple 19/10/26): la palabra se
        # apaga en vez de cortarse seca
        g = max(f, int(s.get("fundido_sale", 0) * SR))
        x[:f] *= np.linspace(0, 1, f); x[-g:] *= np.linspace(1, 0, g) ** 2
        o = int(round(s["out0"] * SR)); voz[o:o + len(x)] += x
    b, aa = butter(2, 80 / (SR / 2), "high")
    voz = lfilter(b, aa, voz)
    t1, t2 = trabajo / "voz_tmp.wav", trabajo / "voz_comp.wav"
    sf.write(t1, voz, SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(t1), "-af", COMP_VOZ, "-c:a", "pcm_f32le", str(t2)], check=True)
    voz = sf.read(t2)[0][: len(voz)]
    mezcla, medida = voz.copy(), None
    if musica:
        archivo, desde = musica
        teq = trabajo / "musica_eq.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{desde:.2f}", "-i", str(archivo), "-af", EQ_MUSICA, "-ac", "1",
                        "-ar", str(SR), "-c:a", "pcm_f32le", str(teq)], check=True)
        mu = sf.read(teq)[0]
        # entra después de la primera frase (la pieza del gancho), como Manuel (1 a 3,5 s; tope 5 s)
        fin_g0 = max(s["out1"] for s in subs if s["grupo"] == subs[0]["grupo"])
        entra = (fin_g0 if fin_g0 <= 5.0 else next((s["out1"] for s in subs if s["out1"] >= 1.5), 2.0)) + 0.1
        if entra > total - 1.0:     # clip de una sola pieza: no hay "primera frase" antes del final (27/10/26)
            entra = 2.0
        fin = min(total, entra + len(mu) / SR)
        n = int((fin - entra) * SR)
        pista = np.zeros_like(voz)
        pista[int(entra * SR):int(entra * SR) + n] = mu[:n]
        env = np.ones_like(voz)
        i0 = int(entra * SR); fi = int(0.35 * SR)
        env[:i0] = 0; env[i0:i0 + fi] = np.linspace(0, 1, fi)
        fo = int(1.6 * SR); i1 = int(fin * SR)
        env[max(0, i1 - fo):i1] = np.linspace(1, 0, i1 - max(0, i1 - fo)) ** 1.5; env[i1:] = 0
        pista *= env
        pista *= MU.ducking(voz, len(pista))      # baja 4 dB mientras habla y vuelve en las pausas
        pista *= MU.nivelar(voz, pista)           # 15,5 LU bajo la voz mientras habla (antes: 12 dB RMS fijos)
        medida = MU.medir(voz, pista)
        sf.write(trabajo / "musica.wav", pista[: int(total * SR)], SR, subtype="FLOAT")   # para volver a medir
        mezcla = voz + pista
    mezcla = mezcla[: int(total * SR)]
    out = trabajo / "mezcla.wav"; sf.write(out, mezcla, SR, subtype="FLOAT")
    return out, medida


def ganancia(wav, objetivo=-13.4):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(wav), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = float([l for l in r.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    return objetivo - i


# ---------------------------------------------------------------- texto
def buscar(nombres):
    for n in nombres:
        for d in (REC / "fuentes", Path.home() / "Library/Fonts", Path("/Library/Fonts")):
            if (d / n).exists():
                return d / n
    return None


def fuente_titulo():
    p = buscar(["ProximaNova-Semibold.otf", "Proxima Nova Semibold.otf", "ProximaNova-Semibold.ttf"])
    if p:
        return ImageFont.truetype(str(p), 67), "Proxima Nova Semibold 67"
    f = ImageFont.truetype(str(REC / "fuentes/Montserrat[wght].ttf"), 62); f.set_variation_by_axes([600])
    return f, "Montserrat SemiBold 62 (falta Proxima Nova)"


def fuente_sub():
    p = buscar(["EBGaramond-Regular.ttf", "EBGaramond[wght].ttf"])
    f = ImageFont.truetype(str(p), 60)
    try:
        f.set_variation_by_axes([400])
    except Exception:
        pass
    return f, "EB Garamond Regular 60"


def capa_titulo(lineas, L):
    f, _ = fuente_titulo()
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    alto_mayus = -d.textbbox((0, 0), "H", font=f, anchor="ls")[1]
    if len(lineas) == 1:
        bases = [(L["TIT_TECHO"] + L["TIT_PISO"]) / 2 + alto_mayus / 2]
    else:
        bases = [L["TIT_TECHO"] + alto_mayus + k * TIT_PASO for k in range(len(lineas))]
    for base, l in zip(bases, lineas):
        w = d.textlength(l, font=f)
        if w > 1000:
            print(f"  ojo: la línea del título no entra: {l!r}")
        d.text(((W - w) / 2, base), l, font=f, fill="white", anchor="ls")
    return np.array(im)


def capa_sub(txt, L):
    """Una línea: relleno blanco, trazo 1 exterior negro y sombra negra a 135° (distancia 3)."""
    f, _ = fuente_sub()
    if ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(txt, font=f) > 1000:
        print(f"  ojo: el subtítulo no entra en una línea: {txt!r}")
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sombra)
    ds.text((W / 2 + 2.1, L["SUB_TOP"] + 2.1), txt, font=f, fill=(0, 0, 0, 255), anchor="ma", stroke_width=1,
            stroke_fill=(0, 0, 0, 255))
    sombra = sombra.filter(ImageFilter.GaussianBlur(1.2))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((W / 2, L["SUB_TOP"]), txt, font=f, fill="white", anchor="ma", stroke_width=1, stroke_fill=(0, 0, 0, 255))
    sombra.alpha_composite(im)
    return np.array(sombra)


def corregir(txt, correcciones):
    for mal, bien in correcciones.items():
        txt = re.sub(rf"(?i)(?<!\w){re.escape(mal)}(?!\w)",
                     lambda m: bien if m.group(0)[:1].islower() else bien[:1].upper() + bien[1:], txt)
    return txt


def tiempos_subs(subs, W_, correcciones, sup=None):
    """Una línea por bloque (hasta ~30 letras, corta en signos). La línea que arranca con la primera palabra de un
    tramo entra justo con el tramo (los tiempos de Groq se corren; el corte no)."""
    out, mayus = [], True
    for s in subs:
        cur = []
        for j, k in enumerate(s["ks"]):
            w = W_[k]; txt = (sup or {}).get(k, w["ver"])
            if not txt:
                continue
            if mayus:
                txt = txt[:1].upper() + txt[1:]
            elif txt[:1].isupper() and K.norm(txt) in MINUSCULA:
                txt = txt[:1].lower() + txt[1:]      # Groq arranca frase sin punto antes: "hacer No lo hagas"
            mayus = txt[-1:] in ".?!…"
            largo = sum(len(x[2]) + 1 for x in cur) + len(txt)
            if cur and (largo > 30 or cur[-1][2][-1:] in ".,?!:;"):
                out.append(cur); cur = []
            a = s["out0"] if j == 0 else min(max(w["s0"], s["src0"]) - s["src0"] + s["out0"], s["out1"] - 0.15)
            b = min(max(w["e0"], s["src0"]) - s["src0"] + s["out0"], s["out1"])
            cur.append((a, max(b, a + 0.1), txt))
        if cur:
            out.append(cur)
    res = [[c[0][0], c[-1][1], corregir(" ".join(x[2] for x in c), correcciones)] for c in out]
    # en el orden en que se dicen (Groq a veces da "¡Ey!" después de "Bien" aunque se dice antes): tiempos crecientes
    for j in range(1, len(res)):
        res[j][0] = max(res[j][0], res[j - 1][0] + 0.2)
        res[j][1] = max(res[j][1], res[j][0] + 0.3)
    # una línea de 1-2 palabras que dura menos de 0,7 s parpadea ("mundo,", "opinás yo"): se junta con la de al lado
    # si entran las dos en una línea (34 letras) y no las separa un punto
    i = 0
    while i < len(res):
        a, b, t = res[i]
        if b - a < 0.7 or len(t) < 10:
            # nunca a través de una pausa: "intento... [2 s] Silencio." mostraba el remate antes de tiempo
            if i > 0 and len(res[i - 1][2]) + 1 + len(t) <= 38 and res[i - 1][2][-1:] not in ".?!" \
                    and a - res[i - 1][1] <= 0.3:
                res[i - 1] = [res[i - 1][0], b, res[i - 1][2] + " " + t]; del res[i]; continue
            if i + 1 < len(res) and len(t) + 1 + len(res[i + 1][2]) <= 38 and t[-1:] not in ".?!" \
                    and res[i + 1][0] - b <= 0.3:
                res[i + 1] = [a, res[i + 1][1], t + " " + res[i + 1][2]]; del res[i]; continue
        i += 1
    for j in range(len(res)):
        sig = res[j + 1][0] if j + 1 < len(res) else res[j][1] + 0.4
        res[j][1] = sig if sig - res[j][1] <= 0.4 else res[j][1] + 0.15
        if j + 1 < len(res):
            res[j][1] = min(res[j][1], res[j + 1][0])
    return res


# ---------------------------------------------------------------- caras y cámara
def detectar(subs, fuente, trabajo):
    """Cuadros a 10 cps de cada tramo (1920 px: en el plano abierto las caras miden ~90 px), TODAS las caras con
    Vision y qué tan abierta está cada boca, y los cambios de cámara de la fuente."""
    import hashlib
    clave = hashlib.md5(json.dumps([(round(s["src0"], 3), round(s["src1"], 3)) for s in subs]).encode()).hexdigest()[:10]
    dest = trabajo / f"caras_{clave}.json"     # si cambian los cortes, cambia la clave y se vuelve a detectar
    if dest.exists():
        return json.loads(dest.read_text())
    import shutil
    for viejo in trabajo.glob("cuadros*"):
        shutil.rmtree(viejo, ignore_errors=True)
    d = trabajo / f"cuadros_{clave}"; d.mkdir(exist_ok=True)
    tiempos = {}
    for i, s in enumerate(subs):
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{s['src0']:.3f}", "-i", fuente,
                        "-t", f"{s['src1'] - s['src0']:.3f}", "-vf", "fps=10,scale=1920:-2", "-q:v", "3",
                        str(d / f"t{i:03d}_%04d.jpg")], check=True)
        for f in sorted(d.glob(f"t{i:03d}_*.jpg")):
            tiempos[f.name] = s["src0"] + (int(f.stem.split("_")[1]) - 1) / 10 + 0.05
    subprocess.run(["swift", str(AQUI / "caras_boca.swift"), str(d), str(trabajo / "caras_vision2.json")], check=True,
                   capture_output=True)
    det = []
    for c in json.loads((trabajo / "caras_vision2.json").read_text()):
        g = cv2.imread(str(d / c["f"]), cv2.IMREAD_GRAYSCALE)
        det.append(dict(t=tiempos[c["f"]], tramo=int(c["f"][1:4]), caras=c["caras"],
                        mini=cv2.resize(g, (48, 27), interpolation=cv2.INTER_AREA).astype(float).tolist()))
    det.sort(key=lambda x: x["t"])
    for a, b in zip(det, det[1:]):
        b["corte"] = a["tramo"] == b["tramo"] and float(np.abs(np.array(a["mini"]) - np.array(b["mini"])).mean()) > CORTE_CAMARA
    for x in det:
        x.pop("mini")
    dest.write_text(json.dumps(det))
    return det


def pistas(dets):
    """Agrupa las caras de un plano en personas (la cámara no se mueve: cada persona queda en su lugar)."""
    ps = []
    for e in dets:
        for c in e["caras"]:
            x, y, w, h = c["b"]
            cx, cy = x + w / 2, y + h / 2
            mejor = min(ps, key=lambda p: abs(p["cx"][-1] - cx) + abs(p["cy"][-1] - cy), default=None)
            if mejor is not None and abs(mejor["cx"][-1] - cx) < 0.07 and abs(mejor["cy"][-1] - cy) < 0.1 \
                    and mejor["t"][-1] < e["t"]:
                p = mejor
            else:
                p = dict(t=[], cx=[], cy=[], h=[], w=[], boca=[]); ps.append(p)
            p["t"].append(e["t"]); p["cx"].append(cx); p["cy"].append(cy); p["h"].append(h); p["w"].append(w)
            p["boca"].append(c["bi"] if c["bi"] >= 0 else np.nan)
    n = max(1, len(dets))
    return [p for p in ps if len(p["t"]) >= 0.3 * n]      # una cara que aparece de vez en cuando es ruido


def quien_habla(ps, dets):
    """Por cada cuadro detectado, qué persona habla: la boca que más se mueve (desvío en 1,3 s), si se mueve claro
    más que las demás. Si nadie se distingue, sigue la anterior; un cambio tiene que durar 1 s para contar."""
    ts = [e["t"] for e in dets]
    act = np.full((len(ps), len(ts)), np.nan)
    for i, p in enumerate(ps):
        serie = np.interp(ts, p["t"], np.nan_to_num(np.array(p["boca"]), nan=np.nanmedian(p["boca"]) if np.isfinite(np.nanmedian(p["boca"])) else 0))
        presente = np.array([min(abs(t - q) for q in p["t"]) < 0.15 for t in ts])
        for k in range(len(ts)):
            v = serie[max(0, k - 6):k + 7]
            act[i, k] = np.std(v) if presente[k] else np.nan
    lab = []
    for k in range(len(ts)):
        col = act[:, k]
        if np.all(np.isnan(col)):
            lab.append(None); continue
        orden = np.argsort(-np.nan_to_num(col, nan=-1))
        a = col[orden[0]]; b = col[orden[1]] if len(orden) > 1 and np.isfinite(col[orden[1]]) else 0
        lab.append(int(orden[0]) if a > 0.012 and a > 1.3 * b else None)
    # rellenar huecos con la anterior (o la siguiente al principio)
    for k in range(1, len(lab)):
        if lab[k] is None: lab[k] = lab[k - 1]
    for k in range(len(lab) - 2, -1, -1):
        if lab[k] is None: lab[k] = lab[k + 1]
    # tramos de menos de 1 s se pegan al anterior
    k = 0
    while k < len(lab):
        j = k
        while j < len(lab) and lab[j] == lab[k]: j += 1
        if 0 < k and j < len(lab) and ts[j - 1] - ts[k] < 1.0:
            for q in range(k, j): lab[q] = lab[k - 1]
        k = j
    return ts, lab


def camino(subs, det, fps, SW, SH, L):
    """Por cuadro de salida: (tiempo en la fuente, x0, y0, ancho, alto) del recorte en píxeles de la fuente. Encuadra
    a la persona que habla; si no está en cuadro (habla alguien de afuera), a las que están."""
    cortes_cam = sorted(x["t"] for x in det if x.get("corte"))
    planos = []
    for g in sorted({s["grupo"] for s in subs}):
        fr, src = [], []
        for s in [s for s in subs if s["grupo"] == g]:
            o, n1 = round(s["out0"] * fps), round(s["out1"] * fps)
            for f in range(o, n1):
                fr.append(f); src.append(s["src0"] + f / fps - s["out0"])
        actual = ([], [])
        for f, t in zip(fr, src):
            if actual[0] and any(actual[1][-1] < c <= t for c in cortes_cam):
                planos.append(actual); actual = ([], [])
            actual[0].append(f); actual[1].append(t)
        if actual[0]:
            planos.append(actual)
    cam, registro = {}, []
    for fr, src in planos:
        src = np.array(src)
        dets = [e for e in det if src.min() - 0.06 <= e["t"] <= src.max() + 0.06 and
                not any(src.min() < c <= e["t"] for c in cortes_cam if c > src.min())]
        ps = pistas(dets)
        # objetivo por cuadro: (persona o "todos") -> centro y alto de cara equivalentes
        if not ps:
            objetivo = ["centro"] * len(fr)
        elif len(ps) == 1:
            objetivo = [0] * len(fr)
        else:
            ts, lab = quien_habla(ps, dets)
            idx = np.clip(np.searchsorted(ts, src), 0, len(ts) - 1)
            objetivo = [lab[i] if lab[i] is not None else "todos" for i in idx]
        # cada toma dura al menos 1 s en la salida: una más corta se pega a la anterior (o a la siguiente)
        minimo = int(round(1.0 * fps))
        for _ in range(3):
            k = 0
            while k < len(fr):
                j = k
                while j < len(fr) and objetivo[j] == objetivo[k]: j += 1
                if j - k < minimo and (k > 0 or j < len(fr)):
                    nuevo = objetivo[k - 1] if k > 0 else objetivo[j]
                    for q in range(k, j): objetivo[q] = nuevo
                k = j
        # partir el plano donde cambia a quién se mira: ahí se corta (no se panea) y el zoom vuelve a empezar
        segs, k = [], 0
        while k < len(fr):
            j = k
            while j < len(fr) and objetivo[j] == objetivo[k]: j += 1
            segs.append((k, j, objetivo[k])); k = j
        for k, j, ob in segs:
            t = src[k:j]
            if ob == "centro":
                cx = np.full(len(t), 0.5 * SW); cy = np.full(len(t), 0.36 * SH); h = np.full(len(t), 0.22 * SH); ancho_min = 0
            elif ob == "todos":
                x0s = [np.interp(t, p["t"], np.array(p["cx"]) - np.array(p["w"]) / 2) for p in ps]
                x1s = [np.interp(t, p["t"], np.array(p["cx"]) + np.array(p["w"]) / 2) for p in ps]
                lo, hi = np.min(x0s, 0) * SW, np.max(x1s, 0) * SW
                cx = (lo + hi) / 2
                cy = np.mean([np.interp(t, p["t"], p["cy"]) for p in ps], 0) * SH
                h = np.mean([np.interp(t, p["t"], p["h"]) for p in ps], 0) * SH
                ancho_min = (hi - lo) * 1.5
            else:
                p = ps[ob]
                cx = np.interp(t, p["t"], p["cx"]) * SW; cy = np.interp(t, p["t"], p["cy"]) * SH
                h = np.interp(t, p["t"], p["h"]) * SH; ancho_min = 0
            cx = gaussian_filter1d(median_filter(cx, 5, mode="nearest"), 0.45 * fps, mode="nearest")
            cy = gaussian_filter1d(median_filter(cy, 5, mode="nearest"), 0.8 * fps, mode="nearest")
            h = gaussian_filter1d(median_filter(h, 5, mode="nearest"), 1.0 * fps, mode="nearest")
            z = 1 + (ZOOM_TOTAL - 1) * np.arange(j - k) / max(1, j - k - 1)
            for q in range(j - k):
                alto = min(h[q] / CARA_FRAC / z[q], SH)
                ancho = max(alto * W / L["BAND_H"], np.atleast_1d(ancho_min)[q] / z[q] if np.ndim(ancho_min) else 0)
                if ancho > SW:
                    ancho = SW
                alto = ancho * L["BAND_H"] / W
                if alto > SH:
                    alto = SH; ancho = alto * W / L["BAND_H"]
                x0 = float(np.clip(cx[q] - ancho / 2, 0, SW - ancho))
                y0 = float(np.clip(cy[q] - CARA_Y * alto, 0, SH - alto))
                cam[fr[k + q]] = (t[q], x0, y0, ancho, alto)
            registro.append(f"{fr[k] / fps:6.2f}-{fr[j - 1] / fps:6.2f}  fuente {t[0]:8.2f}  "
                            f"{len(ps)} cara(s)  mira a: {ob}" + (f" (x {ps[ob]['cx'][0]:.2f})" if isinstance(ob, int) else ""))
    return cam, registro


# ---------------------------------------------------------------- render
def recortar(capa):
    """Capa RGBA de pantalla completa -> solo el rectángulo con algo dibujado (y0, y1, x0, x1, rgb, alfa)."""
    al = capa[:, :, 3]
    ys, xs = np.nonzero(al)
    if not len(ys):
        return None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return (y0, y1, x0, x1, capa[y0:y1, x0:x1, :3].astype(np.float32), al[y0:y1, x0:x1, None].astype(np.float32) / 255)


def pegar(lien, r):
    y0, y1, x0, x1, rgb, al = r
    zona = lien[y0:y1, x0:x1].astype(np.float32)
    lien[y0:y1, x0:x1] = (zona * (1 - al) + rgb * al).astype(np.uint8)


def render(spec, clip, titulo, salida, musica, L, celular):
    fuente = spec["fuente"]
    fps, fps_s, SW, SH = fps_fuente(fuente)
    subs, total, W_, sup = plan(spec, clip)
    nombre = f"{clip['n']:02d} - {re.sub(r'[/:?*<>|]', '', clip['titulo'])[:70]} - franja"
    trabajo = salida / "_trabajo" / f"{clip['n']:02d}"; trabajo.mkdir(parents=True, exist_ok=True)
    print(f"clip {clip['n']:02d}: {len(subs)} tramos, {total:.1f} s", flush=True)
    out = salida / f"{nombre}.mp4"
    if musica:   # (tema, desde): cada video con un tema distinto, libre de derechos (musica-sin-copyright/LEEME.md)
        tema, desde = musica
        motivo = MU.chequear(tema, out)
        if motivo:
            raise SystemExit(f"clip {clip['n']:02d}: {motivo}. Elegir otro: $PY {MU.__file__} elegir --mood calmo --dur {total:.0f}")
        if desde is None:
            desde, rango = MU.tramo_parejo(tema, total)
            print(f"música {tema} desde {desde:.0f} s (rango {rango:.1f} LU en {total:.0f} s)", flush=True)
        musica = (MU.ruta(tema), desde)
    wav, medida = audio(subs, total, fuente, musica, trabajo)
    if medida:
        print(MU.texto_medida(medida), flush=True)
        if not medida["ok"]:
            raise SystemExit(f"clip {clip['n']:02d}: la música quedó fuera de rango (ver _trabajo/{clip['n']:02d}/musica.wav)")
    capa_t = recortar(capa_titulo(titulo, L))
    lineas = tiempos_subs(subs, W_, spec.get("correcciones", {}), sup)
    (trabajo / "subtitulos.txt").write_text("\n".join(f"{a:6.2f} {b:6.2f}  {t}" for a, b, t in lineas))
    subs_capas = [(a, b, recortar(capa_sub(t, L))) for a, b, t in lineas]
    cam, registro = camino(subs, detectar(subs, fuente, trabajo), fps, SW, SH, L)
    (trabajo / "camara.txt").write_text("\n".join(registro) + "\n")
    nfr = round(total * fps)
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", fps_s, "-i", "-", "-i", str(wav), "-map", "0:v", "-map", "1:a",
                            "-af", f"volume={ganancia(wav):.2f}dB," + CADENA, "-ar", "48000",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    base = np.zeros((H, W, 3), np.uint8)
    hechos = 0
    for s in subs:
        o, n1 = round(s["out0"] * fps), min(round(s["out1"] * fps), nfr)
        if n1 <= o:
            continue
        x = s["src0"] + (o / fps - s["out0"])                     # segundo de la fuente que cae en el cuadro o
        x = (round(x * fps) - 0.5) / fps if x > 0.5 / fps else 0.0
        dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{x:.5f}", "-i", fuente, "-frames:v", str(n1 - o),
                                "-vf", f"setpts=PTS-STARTPTS,fps={fps_s},tpad=stop_mode=clone:stop=3," + COLOR,
                                "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
        tam = SW * SH * 3
        intentos = 0
        for f in range(o, n1):
            buf = dec.stdout.read(tam)
            while len(buf) < tam and intentos < 6:
                # el KINGSTON por USB se desconecta un momento ("Device not configured"): esperar y seguir desde ese cuadro
                intentos += 1
                dec.kill(); dec.wait()
                import time
                time.sleep(15)
                x2 = s["src0"] + (f / fps - s["out0"])
                x2 = (round(x2 * fps) - 0.5) / fps
                dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{x2:.5f}", "-i", fuente,
                                        "-frames:v", str(n1 - f), "-vf",
                                        f"setpts=PTS-STARTPTS,fps={fps_s},tpad=stop_mode=clone:stop=3," + COLOR,
                                        "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
                buf = dec.stdout.read(tam)
                print(f"  reintento {intentos} en el cuadro {f}", flush=True)
            if len(buf) < tam:
                raise SystemExit(f"clip {clip['n']}: el tramo de {s['src0']:.2f} se quedó sin cuadros en {f}")
            src = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)
            _, x0, y0, aw, ah = cam[f]
            recorte = src[int(y0):int(y0 + ah), int(x0):int(x0 + aw)]
            banda = cv2.resize(recorte, (W, L["BAND_H"]),
                               interpolation=cv2.INTER_AREA if aw > W else cv2.INTER_LANCZOS4)
            lien = base.copy(); lien[L["BAND_Y"]:L["BAND_Y"] + L["BAND_H"]] = banda
            t = f / fps
            for r in [capa_t] + [c for a, b, c in subs_capas if a <= t < b]:
                if r is not None:
                    pegar(lien, r)
            enc.stdin.write(lien.tobytes()); hechos += 1
        dec.stdout.close(); dec.wait()
    enc.stdin.close(); enc.wait()
    print(f"listo {out.name}: {hechos} cuadros ({nfr} esperados), {fuente_titulo()[1]} | {fuente_sub()[1]}", flush=True)
    _, malos = controlar_cortes(subs, W_, out, trabajo, fuente)
    if malos:   # no se entrega: ni registro de música ni copia para el celular
        raise SystemExit(f"clip {clip['n']:02d}: CORTES CON ❌, NO ENTREGAR: {'; '.join(malos)}. Arreglar en spec.json "
                         "(mover el borde al silencio, otra toma o sacar esa parte) y volver a renderizar.")
    if musica:
        MU.registrar(tema, nombre, "edicion-franja", out, desde)
    if celular:
        cel = salida / "para ver en el celular"; cel.mkdir(exist_ok=True)
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(out), "-vf", "scale=720:1280",
                        "-c:v", "libx264", "-preset", "veryfast", "-b:v", "2M", "-maxrate", "2.5M", "-bufsize", "4M",
                        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(cel / out.name)], check=True)
    return out


def main():
    if len(sys.argv) < 3 or "--clip" not in sys.argv or ("--titulo" not in sys.argv and "--solo-cortes" not in sys.argv):
        raise SystemExit(__doc__)
    spec = K.cargar_spec(sys.argv[1])
    clip = next(c for c in spec["clips"] if c["n"] == int(arg("--clip")))
    salida = Path(arg("--salida", Path(spec["_spec"]).parent / "franja")).expanduser(); salida.mkdir(parents=True, exist_ok=True)
    if "--sin-musica" in sys.argv or "--solo-cortes" in sys.argv:
        musica = None
    elif arg("--musica"):
        musica = (arg("--musica"), float(arg("--desde")) if arg("--desde") else None)
    else:
        raise SystemExit("Falta --musica <tema> (o --sin-musica). Elegir uno sin usar y que encaje con el clip:\n"
                         f"  $PY {MU.__file__} elegir --mood calmo --dur 60")
    if "--solo-cortes" in sys.argv:   # audita un render ya hecho (mismo spec y clip) sin volver a renderizar
        subs, _, W_, _ = plan(spec, clip)
        nombre = f"{clip['n']:02d} - {re.sub(r'[/:?*<>|]', '', clip['titulo'])[:70]} - franja"
        _, malos = controlar_cortes(subs, W_, salida / f"{nombre}.mp4", salida / "_trabajo" / f"{clip['n']:02d}", spec["fuente"])
        raise SystemExit(f"CORTES CON ❌, NO ENTREGAR: {'; '.join(malos)}" if malos else 0)
    L = LAYOUTS["anuncio" if "--anuncio" in sys.argv else "casaubon"]
    titulo = [x.strip() for x in arg("--titulo").split("|")]
    render(spec, clip, titulo, salida, musica, L, "--celular" in sys.argv)


if __name__ == "__main__":
    main()
