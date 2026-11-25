#!/usr/bin/env python3
"""Edición simple (volumen, sistema 1 de UTN) al estilo "Simple" de Tengo un Plan: clip vertical 9:16 recortado del
podcast, título de tesis en 2 líneas (blanco chico + palabra fuerte grande de color) los primeros ~3,8 s, subtítulo
chico blanco al medio sin caja, marca del programa fija al 50 %, cortes en salto de plano (medio / cerrado) y placa
final con miniatura del episodio y "Mirá ya el episodio completo". Música libre, -14 LUFS, bt709, copia liviana.

uso:
  PY=~/.local/share/demucs-venv/bin/python; S=~/.claude/skills/edicion-simple/scripts
  # clip de una lista de clipear-podcast (spec.json): el corte sale de ahí, verificado y apretado
  $PY $S/simple.py --spec <spec.json> --clip N --hook "CONTEXTO|PALABRA" --color "#EF0000" \
      --musica <tema|auto> [--mood calmo] [--desde S] [--marca "Programa"] [--miniatura img] --salida <carpeta>
  # un clip o crudo suelto: se transcribe con Groq, se recorta a la primera y última palabra y se aprieta
  $PY $S/simple.py --archivo <video> --hook ... (lo demás igual)
Opciones: --sin-musica · --hook-dur S (título; si no, 3,8 s como la referencia) · --nombre "NN - tema" ·
          --sin-apretar · --sin-placa · --solo-cortes-previo (solo control y arreglo de cortes, sin render) ·
          --solo-cortes (control completo de cortes sobre un render hecho)

Qué reusa (no se reescribe): el corte de clipear-podcast (cortes.plan con verificar y apretar), la voz, la música,
las caras y quién habla y el control de cortes de edicion-franja (franja.py), nivelar/etiquetas de
analizar-edicion/base/comun.py y el color de edicion-podcast-multicam. Medidas: referencia/estilo.md.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter1d, median_filter

CASA = Path.home()
SK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / ".claude/skills/edicion-franja/scripts"))
import franja as FR  # noqa: E402  (trae cortes de clipear-podcast como FR.K y musica-sin-copyright como FR.MU)
sys.path.insert(0, str(CASA / ".claude/skills/analizar-edicion/base"))
import comun as B  # noqa: E402

K, MU = FR.K, FR.MU
EST = json.load(open(SK / "estilo.json"))
W, H = 1080, 1920
FUENTES = SK / "fuentes"
TI, SB, CAM, MA, PL = EST["titulo"], EST["subtitulo"], EST["camara"], EST["marca"], EST["placa"]
SR = 48000
LOOK = json.load(open(CASA / ".claude/skills/edicion-podcast-multicam/estilo.json"))["color"]["look"]   # mismo color cálido


def arg(n, d=None):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d


def rgb(hexa):
    h = hexa.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def letra(nombre, px, peso=None):
    f = ImageFont.truetype(str(FUENTES / nombre), px)
    if peso:
        f.set_variation_by_axes([peso])
    return f


# ---------------------------------------------------------------- entrada
def spec_de_archivo(archivo: Path, trabajo: Path) -> dict:
    """Clip o crudo suelto: Groq (transcribir.py de clipear-podcast) y un spec de un clip con una pieza de la primera
    a la última palabra. cortes.plan lo corta en silencio, lo verifica y aprieta las pausas como a un clip del spec."""
    trabajo.mkdir(parents=True, exist_ok=True)
    fuente = B.sdr(archivo, trabajo / "sdr.mov")          # HDR del iPhone -> SDR bt709; si no es HDR, el mismo
    tr = trabajo / "transcripcion"
    js = tr / f"{Path(fuente).stem}.json"
    if not js.exists():
        subprocess.run([sys.executable, str(CASA / ".claude/skills/clipear-podcast/scripts/transcribir.py"),
                        str(fuente), str(tr)], check=True)
    ws = json.load(open(js))["words"]
    sp = {"fuente": str(fuente), "palabras": str(js), "correcciones": {},
          "clips": [{"n": int(arg("--clip", 1)), "titulo": archivo.stem,
                     "piezas": [[round(ws[0]["start"], 3), round(ws[-1]["end"], 3)]]}]}
    p = trabajo / "spec.json"
    p.write_text(json.dumps(sp, ensure_ascii=False, indent=1))
    return K.cargar_spec(str(p))


# ---------------------------------------------------------------- cámara 9:16
def camino(subs, det, fps, SW, SH):
    """Por cuadro de salida: (tiempo en la fuente, x0, y0, ancho, alto, y del subtítulo) del recorte 9:16 en píxeles
    de la fuente. Planos como en franja (uno por pieza, partido en cada cambio de cámara de la fuente, donde cambia
    quién habla y en cada pausa apretada si la toma ya dura toma_min_s); un plano de más de plano_max_s se parte
    igual (Tengo un Plan corta cada 8-11 s aunque sea a mitad de frase).
    Cada plano nuevo alterna medio (cara ~cara_medio del alto) y cerrado (~cara_cerrado): el salto de escala hace que
    cada unión se lea como corte de cámara, como el multicámara de la referencia. Sin empuje ni zoom digital (la
    referencia no tiene). El subtítulo va en y 960 (sobre el pecho); si el mentón baja de ahí, debajo del mentón."""
    cortes_cam = sorted(x["t"] for x in det if x.get("corte"))
    ch_max = min(SH, SW * 16 / 9)
    ch_min = min(ch_max, max(SH / CAM["agrandar_fuente_max"], H / CAM["agrandar_max"]))
    tope = int(round(CAM["plano_max_s"] * fps)); minimo_h = int(round(CAM["toma_min_s"] * fps))
    planos = []
    for g in sorted({s["grupo"] for s in subs}):
        fr, src, huecos, fin = [], [], set(), None
        for s in [s for s in subs if s["grupo"] == g]:
            o, n1 = round(s["out0"] * fps), round(s["out1"] * fps)
            if fin is not None and s["src0"] - fin > CAM["hueco_s"]:
                huecos.add(o)                     # pausa apretada: la imagen salta, que se lea como corte
            fin = s["src1"]
            for f in range(o, n1):
                fr.append(f); src.append(s["src0"] + f / fps - s["out0"])
        actual = ([], [])
        for f, t in zip(fr, src):
            if actual[0] and (any(actual[1][-1] < c <= t for c in cortes_cam) or
                              (f in huecos and len(actual[0]) >= minimo_h) or len(actual[0]) >= tope):
                planos.append(actual); actual = ([], [])
            actual[0].append(f); actual[1].append(t)
        if actual[0]:
            planos.append(actual)
    cam, registro, nivel, prev = {}, [], 1, None
    minimo = minimo_h
    for fr, src in planos:
        src = np.array(src)
        dets = [e for e in det if src.min() - 0.06 <= e["t"] <= src.max() + 0.06 and
                not any(src.min() < c <= e["t"] for c in cortes_cam if c > src.min())]
        ps = FR.pistas(dets)
        if not ps:
            objetivo = [None] * len(fr)
        elif len(ps) == 1:
            objetivo = [0] * len(fr)
        else:
            ts, lab = FR.quien_habla(ps, dets)
            idx = np.clip(np.searchsorted(ts, src), 0, len(ts) - 1)
            grande = int(np.argmax([np.median(p["h"]) for p in ps]))
            objetivo = [lab[i] if isinstance(lab[i], (int, np.integer)) else grande for i in idx]
        for _ in range(3):        # cada toma dura al menos toma_min_s: una más corta se pega a la de al lado
            k = 0
            while k < len(fr):
                j = k
                while j < len(fr) and objetivo[j] == objetivo[k]: j += 1
                if j - k < minimo and (k > 0 or j < len(fr)):
                    nuevo = objetivo[k - 1] if k > 0 else objetivo[j]
                    for q in range(k, j): objetivo[q] = nuevo
                k = j
        segs, k = [], 0
        while k < len(fr):
            j = k
            while j < len(fr) and objetivo[j] == objetivo[k]: j += 1
            segs.append((k, j, objetivo[k])); k = j
        for k, j, ob in segs:
            t = src[k:j]
            nivel = 1 - nivel                     # medio, cerrado, medio...
            if ob is not None:
                p = ps[ob]
                cx = np.interp(t, p["t"], p["cx"]) * SW; cy = np.interp(t, p["t"], p["cy"]) * SH
                h = float(np.median(p["h"])) * SH
                medio = float(np.clip(h / CAM["cara_medio"], ch_min, ch_max))
                cerrado = float(np.clip(h / CAM["cara_cerrado"], ch_min, ch_max))
                if medio / cerrado < CAM["salto_min"]:          # la fuente no da para los dos: abrir el medio
                    medio = min(ch_max, cerrado * CAM["salto_min"])
                    cerrado = max(ch_min, medio / CAM["salto_min"])
                ch = cerrado if nivel else medio
                if prev == (ob, ch) and len(segs) == 1:
                    ch = medio if nivel else cerrado
            else:
                cx = np.full(len(t), SW / 2); cy = np.full(len(t), SH * 0.4); h = 0.0
                ch = ch_max if nivel == 0 else max(ch_min, ch_max / CAM["salto_min"])
            prev = (ob, ch)
            cw = ch * 9 / 16
            cx = gaussian_filter1d(median_filter(cx, 5, mode="nearest"), 0.45 * fps, mode="nearest")
            cy = gaussian_filter1d(median_filter(cy, 5, mode="nearest"), 0.8 * fps, mode="nearest")
            x0s = np.clip(cx - cw / 2, 0, SW - cw)
            y0s = np.clip(cy - CAM["cara_y"] * ch, 0, SH - ch)
            menton = float(np.median((cy + CAM["menton"] * h - y0s) / ch * H)) if h else 0.0
            ysub = int(min(SB["y_max"], max(SB["y"], menton + SB["bajo_menton"])))
            for q in range(j - k):
                cam[fr[k + q]] = (t[q], float(x0s[q]), float(y0s[q]), cw, ch, ysub)
            registro.append(f"{fr[k] / fps:6.2f}-{fr[j - 1] / fps:6.2f}  fuente {t[0]:8.2f}  {len(ps)} cara(s)  "
                            f"mira a: {ob}  {'cerrado' if nivel else 'medio'} (alto {ch:.0f} px, "
                            f"x{H / ch:.2f})  subtítulo y {ysub}")
    return cam, registro


# ---------------------------------------------------------------- cortes sanos antes de renderizar
def revisar_cortes(subs, W_, fuente, trabajo, fps, completo=False):
    """Control de cortes (kit-cortes/chequear_cortes.py) sobre un video provisorio negro con la voz ya cortada.
    Rápido (--rapido: audio, sin Whisper) o completo (con Whisper sobre cada corte: ve palabras comidas sin silencio,
    tipo «secunda-»). Devuelve las filas ❌ con el índice del tramo que entra en ese corte."""
    carpeta = "cortes_previo_completo" if completo else "cortes_previo"
    total = subs[-1]["out1"]
    FR.audio(subs, total, fuente, None, trabajo)                 # deja trabajo/voz_comp.wav
    prov = trabajo / "provisorio.mp4"
    B.ff("-f", "lavfi", "-i", f"color=black:s=320x180:r={fps:.3f}", "-i", trabajo / "voz_comp.wav", "-t", f"{total:.3f}",
         "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-b:a", "192k", "-shortest", prov)
    sal = trabajo / carpeta; sal.mkdir(exist_ok=True)
    json.dump([[round(x["out0"], 4), round(x["src0"], 4), round(x["src1"], 4)] for x in subs], open(sal / "piezas.json", "w"))
    extra = ["--rapido"]
    if completo:
        txt = []
        for x in subs:
            for k in x["ks"]:
                w = W_[k]
                t = min(max(w["s0"], x["src0"]), x["src1"]) - x["src0"] + x["out0"]
                f = min(max(w["e0"], x["src0"]), x["src1"]) - x["src0"] + x["out0"]
                txt.append({"w": w["ver"], "t": round(t, 3), "f": round(max(f, t + 0.02), 3)})
        json.dump(txt, open(sal / "palabras_linea.json", "w"), ensure_ascii=False)
        extra = ["--texto", str(sal / "palabras_linea.json"), "--fuente", str(fuente), "--desfase", "0"]
    r = subprocess.run(["python3", str(FR.KIT), str(prov), "--salida", str(sal), "--piezas", str(sal / "piezas.json"),
                        "--voz", str(trabajo / "voz_comp.wav")] + extra, capture_output=True, text=True)
    (sal / "salida.txt").write_text(r.stdout + r.stderr)
    if not (sal / "cortes.json").exists():
        raise SystemExit(f"el control rápido de cortes no corrió (ver {sal / 'salida.txt'})")
    malos = []
    for m in json.load(open(sal / "cortes.json")):
        if m["total"] == "❌":
            i = min(range(1, len(subs)), key=lambda k: abs(subs[k]["out0"] - m["t"]))
            malos.append((i, m))
    return malos


def _valle(fuente, a, b, borde, ultimo):
    """Punto más callado de la fuente entre a y b (energía de 5 ms suavizada a 30 ms). Entre los que están a 3 dB del
    mínimo, el primero (ultimo=False) o el último (ultimo=True): el más pegado a la palabra que queda. Si no es al menos
    6 dB más callado que el borde actual, deja el borde como está."""
    x = FR.leer_voz(fuente, a, b)
    h = int(FR.SR * 0.005)
    e = 20 * np.log10(np.sqrt((x[: len(x) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-9)
    e = np.convolve(e, np.ones(6) / 6, mode="same")
    ok = np.nonzero(e <= e.min() + 3)[0]
    # dentro del silencio, 40 ms hacia el lado de afuera: que la cola o el ataque de la palabra queden enteros
    i = ok[-1] if ultimo else ok[0]
    lado = ok[ok <= i][::-1] if ultimo else ok[ok >= i]
    corrido = lado[np.argmax(np.abs(lado - i) > 8)] if (np.abs(lado - i) > 8).any() else (lado[-1] if len(lado) else i)
    t = a + corrido * 0.005 + 0.0025
    actual = e[int(np.clip((borde - a) / 0.005, 0, len(e) - 1))]
    return t if actual - e.min() >= 6 or abs(t - borde) > 0.01 else borde


MOVER = 0.3   # lo más que se corre un borde para buscar silencio


def sanear_cortes(subs, W_, fuente, trabajo, fps, rondas=4):
    """Regla de Leandro: si un corte queda mal, no va. Antes de renderizar, hasta 3 rondas de control rápido:
    - ❌ en una pausa apretada (mismo tramo de la fuente, sin palabras en el hueco): se devuelve la pausa (se unen los
      dos tramos: el audio vuelve a ser continuo).
    - ❌ en un borde (unión de piezas o salto de un tropiezo): el fin del tramo que sale y el arranque del que entra se
      corren al punto más callado cercano de la fuente (hasta 0,3 s del borde del plan).
    Si después de las rondas queda alguno, frena: ese clip necesita mover el borde a mano en el spec."""
    import copy
    subs = copy.deepcopy(subs)
    registro, completo = [], False
    for ronda in range(rondas):
        malos = revisar_cortes(subs, W_, fuente, trabajo, fps, completo)
        if not malos and not completo:
            # el rápido no oye palabras comidas sin silencio: con el rápido limpio, una pasada con Whisper
            completo = True
            malos = revisar_cortes(subs, W_, fuente, trabajo, fps, completo)
        if not malos:
            break
        unir = set()
        for i, m in malos:
            a, b = subs[i - 1], subs[i]
            hueco = (b["src0"] - a["src1"])
            palabras_en_hueco = any(a["src1"] < w["s0"] < b["src0"] for w in W_)
            ya_corrido = "src1_plan" in a or "src0_plan" in b
            if a["grupo"] == b["grupo"] and 0 < hueco < 2.0 and not palabras_en_hueco:
                unir.add(i)
                registro.append(f"ronda {ronda + 1}: {m['t']:.2f} s «{m['sale']} | {m['entra']}» pausa devuelta ({hueco:.2f} s)")
            elif 0 < hueco < 3.0 and ya_corrido:
                # el borde ya se corrió y sigue mal: no hay silencio para cortar ahí (habla de corrido). Se devuelve lo
                # que el plan había sacado (tropiezo, repetición o la unión de dos piezas pegadas): mejor 1 a 3 s de
                # más que un corte malo. Queda anotado con lo que dice para revisarlo
                unir.add(i)
                dice = " ".join(w["ver"] for w in W_ if a["src1"] <= (w["s0"] + w["e0"]) / 2 < b["src0"])
                registro.append(f"ronda {ronda + 1}: {m['t']:.2f} s «{m['sale']} | {m['entra']}» tramo devuelto "
                                f"({hueco:.2f} s: «{dice}»)")
            else:
                # nunca más de 0,3 s del borde que dio el plan: más lejos ya suma o saca palabras (cambia lo que dice)
                o1, o0 = a.setdefault("src1_plan", a["src1"]), b.setdefault("src0_plan", b["src0"])
                n1 = _valle(fuente, max(a["src0"] + 0.2, o1 - 0.1), o1 + MOVER, a["src1"], ultimo=False)
                n0 = _valle(fuente, o0 - MOVER, min(b["src1"] - 0.2, o0 + 0.1), b["src0"], ultimo=True)
                if completo:
                    # Whisper oye una palabra comida: el silencio de verdad está más afuera; buscar solo hacia afuera
                    # del lado que dice el control («antes» = la que sale, «después» = la que entra)
                    por = str(m.get("por", "")) + str(m.get("txt_por", ""))
                    if "después" not in por and a["src1"] + 0.03 < o1 + MOVER:
                        n1 = _valle(fuente, a["src1"] + 0.03, o1 + MOVER, a["src1"], ultimo=False)
                    else:
                        n1 = a["src1"]
                    if "antes" not in por and o0 - MOVER < b["src0"] - 0.03:
                        n0 = _valle(fuente, o0 - MOVER, b["src0"] - 0.03, b["src0"], ultimo=True)
                    else:
                        n0 = b["src0"]
                if b["src0"] > a["src1"]:                 # no pisar lo que ya está en el otro tramo
                    n1, n0 = min(n1, b["src0"] - 0.02), max(n0, a["src1"] + 0.02)
                registro.append(f"ronda {ronda + 1}: {m['t']:.2f} s «{m['sale']} | {m['entra']}» borde corrido "
                                f"(sale {a['src1']:.3f}->{n1:.3f}, entra {b['src0']:.3f}->{n0:.3f})")
                a["src1"], b["src0"] = round(n1, 4), round(n0, 4)
        for i in sorted(unir, reverse=True):
            subs[i - 1]["src1"] = subs[i]["src1"]; subs[i - 1]["ks"] += subs[i]["ks"]
            subs[i - 1].pop("fundido_sale", None)
            if "fundido_sale" in subs[i]:
                subs[i - 1]["fundido_sale"] = subs[i]["fundido_sale"]
            del subs[i]
            subs[i - 1].pop("src1_plan", None)
        t = 0.0
        for x in subs:
            x["out0"], x["out1"] = t, t + (x["src1"] - x["src0"]); t = x["out1"]
            # palabras de cada tramo de nuevo (un borde corrido puede sumar o sacar una palabra del subtítulo)
            x["ks"] = [k for k, w in enumerate(W_) if x["src0"] <= (w["s0"] + w["e0"]) / 2 < x["src1"]]
    else:
        malos = revisar_cortes(subs, W_, fuente, trabajo, fps, completo=True)
    (trabajo / "cortes_arreglados.txt").write_text("\n".join(registro) + "\n")
    for r in registro:
        print(r, flush=True)
    if malos:
        raise SystemExit("cortes con ❌ que no se arreglan solos, NO SE RENDERIZA: " + "; ".join(
            f"{m['t']:.2f} s «{m['sale']} | {m['entra']}» ({m['por']})" for _, m in malos) +
            ". Mover ese borde en el spec (\"entrada\"/\"salida\" en la pieza) o sacar esa parte.")
    return subs, subs[-1]["out1"]


FUNDIDO_EH = 0.08     # la palabra pegada al «eh» se apaga en 80 ms (corte en voz: seco, el control lo rechaza)
EH = {"eh", "ehh", "em", "emm", "ehm", "mm", "mmm", "mmmm"}      # "este" no: casi siempre es palabra ("con este")


def _sacar_eh_pegado(V, fuente, E, a, b, tramos, t, cache):
    """El «eh» pegado a la palabra de antes, sin silencio en el medio («imposible-eh», clip 08 de Manu): sacar_extra
    solo prueba saltos entre silencios de un mismo tramo y no lo saca. Acá los puntos de corte son también los valles
    chicos de la energía (mínimos locales) cerca de donde Whisper oye el «eh» (sus tiempos se corren hasta 0,5 s) y los
    bordes del tramo (a, b): un «eh» al final de un tramo se saca acortando el tramo. Se escucha con el clip como
    queda (tramos), no solo el tramo. Un salto vale si, en las dos ventanas y para los dos modelos, se oyen todas las
    palabras de antes sin tocar ninguna (los «eh» no cuentan: con el prompt de muletillas Whisper a veces pone uno
    donde hay un corte). Entre los que valen, el que saca más voz: si no se perdió ninguna palabra, la voz que se fue
    es el «eh». Devuelve (c0, c1) dentro de [a, b]."""
    e = np.convolve(E.e, np.ones(3) / 3, mode="same")
    lo, hi = max(a + 0.15, t - 0.7), min(b - 0.05, t + 0.5)
    pts = [E.t(k) for k in range(max(E.i(lo), 1), min(E.i(hi), len(e) - 1))
           if e[k] <= e[k - 1] and e[k] < e[k + 1] and e[k] < E.u_valle + 6]
    pts = [p for j, p in enumerate(pts) if j == 0 or p - pts[j - 1] > 0.04]
    pts = ([a] if t - a <= 0.8 else []) + pts + ([b] if b - t <= 0.6 else [])
    voz = lambda c0, c1: sum(1 for k in range(E.i(c0), E.i(c1)) if E.e[k] > E.u_valle) * V.PASO
    # el que saca más voz primero; con la misma voz (los puntos dentro de un silencio), el salto más corto
    pares = sorted(((-round(voz(c0, c1) / 0.03), c1 - c0, c0, c1) for j, c0 in enumerate(pts) for c1 in pts[j + 1:]
                    if 0.12 <= c1 - c0 <= 0.9 and voz(c0, c1) >= 0.12 and (c0, c1) != (a, b)))
    # un par por cuánta voz saca (los demás de ese grupo son el mismo salto con más o menos silencio)
    pares = [x for j, x in enumerate(pares) if j == 0 or x[0] != pares[j - 1][0]]
    if not pares:
        return None, None

    def ventana(w0, w1, c=None):
        out = []
        for x, y in tramos:
            for x2, y2 in (V.tramos_de(x, y, [c]) if c and x <= c[0] and c[1] <= y else [(x, y)]):
                if min(y2, w1) - max(x2, w0) > 0.05:
                    out.append((max(x2, w0), min(y2, w1)))
        return out
    sin_eh = lambda ws: [w["n"] for w in ws if w["n"] not in EH]
    ventanas = []
    for w0, w1 in ((t - 3.5, t + 3.5), (t - 2.0, t + 2.5)):
        ventanas.append((w0, w1, {m: sin_eh(ws) for m, ws in V.oir(fuente, ventana(w0, w1), cache).items()
                                  if len(ws) >= 4}))
    vivos = [(c0, c1) for _, _, c0, c1 in pares]
    for m in (V.TURBO, V.V3):
        for w0, w1, obj in ventanas:
            if m not in obj or not vivos:
                continue
            oidos = V.oir_muchos(fuente, [ventana(w0, w1, c) for c in vivos], cache, (m,))
            vivos = [c for c, o in zip(vivos, oidos) if V.igual_salvo_bordes(obj[m], sin_eh(o[m]))]
    return (vivos[0], "muletilla pegada") if vivos else (None, None)


def sacar_muletillas(subs, W_, fuente, trabajo):
    """Regla de Leandro (19/10/26, clip 08: «Es imposible, eh, por lo menos para mí»): ojo con la muletilla del «eh».
    El verificar de clipear-podcast escucha pieza por pieza y a veces no oye el «eh» (Whisper cambia con la ventana).
    Acá se escucha el clip entero como queda, con los dos modelos y el prompt de muletillas, y cada «eh/em/mmm» o
    tropiezo que oye alguno se saca con verificar.sacar_extra: el salto más corto entre dos huecos que lo saca sin
    tocar nada más (probado en dos ventanas). Si ningún salto lo saca limpio, queda y se anota en muletillas.txt.
    Después el control de cortes revisa los saltos nuevos como cualquier otro corte."""
    import copy
    sys.path.insert(0, str(CASA / ".claude/skills/clipear-podcast/scripts"))
    import verificar as V
    cache = trabajo / "escucha"; cache.mkdir(exist_ok=True)
    esperadas = [W_[k]["ver"] for s in subs for k in s["ks"]]
    oido = V.oir(fuente, [(s["src0"], s["src1"]) for s in subs], cache)
    cands = []
    for m, ws in oido.items():
        for x in V.comparar(esperadas, ws)["medio"]:
            if (x["tropiezo"] or all(w["n"] in EH for w in x["extra"])) and \
                    not any(abs(x["extra"][0]["t"] - y["extra"][0]["t"]) < 0.6 for y in cands):
                cands.append(x)
    subs, registro = copy.deepcopy(subs), []
    saltar, pegados = {i: [] for i in range(len(subs))}, []
    for x in sorted(cands, key=lambda x: x["extra"][0]["t"]):
        t, que = x["extra"][0]["t"], " ".join(w["word"] for w in x["extra"])
        # el tramo donde cae (o el más cerca: Whisper corre los tiempos y puede ponerlo en el hueco apretado)
        lejos = lambda i: max(subs[i]["src0"] - t, 0, t - subs[i]["src1"])
        i = min(range(len(subs)), key=lejos)
        if lejos(i) > 0.5:
            registro.append(f"queda «{que}» en {t:.2f} (fuera de los tramos)"); continue
        s = subs[i]
        E = V.Energia(fuente, s["src0"] - 1.0, s["src1"] + 1.0)
        s_, tipo = V.sacar_extra(fuente, E, [W_[k]["ver"] for k in s["ks"]], s["src0"], s["src1"], saltar[i], x, cache)
        if not s_ and not x["tropiezo"]:
            ahora = [z for j, q in enumerate(subs) for z in V.tramos_de(q["src0"], q["src1"], saltar[j])]
            s_, tipo = _sacar_eh_pegado(V, fuente, E, s["src0"], s["src1"], ahora, t, cache)
        if s_:
            saltar[i].append(s_)
            if tipo == "muletilla pegada":
                pegados.append(s_)
            registro.append(f"{tipo} «{que}»: se saltea {s_[0]:.2f}-{s_[1]:.2f} ({s_[1] - s_[0]:.2f} s)")
        else:
            registro.append(f"queda «{que}» en {t:.2f} (ningún salto lo saca sin tocar lo de al lado): escuchar")
    nuevos = []
    for i, s in enumerate(subs):
        for a, b in V.tramos_de(s["src0"], s["src1"], saltar[i]):
            nuevos.append(dict(s, src0=a, src1=b))
            if any(abs(q[0] - b) < 0.002 for q in pegados):
                nuevos[-1]["fundido_sale"] = FUNDIDO_EH
    t = 0.0
    for x in nuevos:
        x["out0"], x["out1"] = t, t + (x["src1"] - x["src0"]); t = x["out1"]
        x["ks"] = [k for k, w in enumerate(W_) if x["src0"] <= (w["s0"] + w["e0"]) / 2 < x["src1"]]
    (trabajo / "muletillas.txt").write_text("\n".join(registro or ["no se oye ningún «eh» ni tropiezo"]) + "\n")
    for r in registro:
        print("muletillas:", r, flush=True)
    return nuevos, t

# ---------------------------------------------------------------- texto
def _sombra(capa, radio, alfa, dy=3):
    """Sombra suave debajo de todo lo dibujado en la capa (sin borde: como la referencia)."""
    a = np.array(capa)[:, :, 3]
    s = Image.fromarray(a).filter(ImageFilter.GaussianBlur(radio))
    s = np.roll((np.array(s).astype(np.float32) * alfa).astype(np.uint8), dy, axis=0)
    base = Image.new("RGBA", capa.size, (0, 0, 0, 0)); base.putalpha(Image.fromarray(s))
    return Image.alpha_composite(base, capa)


def _alto_mayus(fnt):
    b = fnt.getbbox("H", anchor="ls")
    return -b[1]


def capa_titulo(l1, l2, color):
    """Tesis en 2 líneas justificadas (mismo ancho): arriba chica blanca (Poppins Bold), abajo la palabra fuerte grande
    en el color del clip (Poppins Black). Mayúsculas. Centro del bloque en TI["y_centro"] (sobre el pecho)."""
    l1, l2 = l1.upper(), l2.upper()
    px2 = TI["px2_max"]
    while px2 > TI["px2_min"] and letra("Poppins-Black.ttf", px2).getlength(l2) > TI["ancho_max"]:
        px2 -= 2
    # 27/10/26: px2_min no alcanzaba para "SIN MI CONSENTIMIENTO" (se salía por los costados): sigue achicando
    while px2 > 40 and letra("Poppins-Black.ttf", px2).getlength(l2) > TI["ancho_max"]:
        px2 -= 2
    f2 = letra("Poppins-Black.ttf", px2); ancho = f2.getlength(l2)
    f1, px1 = None, TI["px1_max"]
    if l1:
        while px1 > TI["px1_min"] and letra("Poppins-Bold.ttf", px1).getlength(l1) > max(ancho, TI["ancho_min"]):
            px1 -= 1
        f1 = letra("Poppins-Bold.ttf", px1)
        a1 = f1.getlength(l1)
        if a1 > ancho:                     # la línea de arriba es larga: la de abajo crece hasta igualarla
            while px2 < TI["px2_max"] and letra("Poppins-Black.ttf", px2 + 2).getlength(l2) <= min(a1, TI["ancho_max"]):
                px2 += 2
            f2 = letra("Poppins-Black.ttf", px2); ancho = f2.getlength(l2)
        if a1 > TI["ancho_max"] + 2:
            print(f"AVISO título: la línea de arriba no entra ({a1:.0f} px a {px1} px): acortarla")
    h1 = _alto_mayus(f1) if f1 else 0; h2 = _alto_mayus(f2)
    gap = round(h1 * TI["aire"]) if f1 else 0
    alto = h1 + gap + h2
    top = TI["y_centro"] - alto / 2
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    if f1:
        d.text((W / 2, top + h1), l1, font=f1, fill=(255, 255, 255, 255), anchor="ms")
    d.text((W / 2, top + h1 + gap + h2), l2, font=f2, fill=rgb(color) + (255,), anchor="ms")
    return _sombra(capa, 10, TI["sombra"]), (px1 if f1 else 0, px2, ancho)


def capa_sub(txt, y):
    """Una línea, Montserrat Medium chica, blanca, sombra suave, sin caja ni borde."""
    fnt = letra("Montserrat-VF.ttf", SB["px"], SB["peso"])
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    if fnt.getlength(txt) > W - 2 * SB["margen_x"]:
        fnt = letra("Montserrat-VF.ttf", int(SB["px"] * (W - 2 * SB["margen_x"]) / fnt.getlength(txt)), SB["peso"])
    d.text((W / 2, y), txt, font=fnt, fill=(255, 255, 255, 255), anchor="mm")
    return _sombra(capa, 6, SB["sombra"], dy=2)


def capa_marca(texto, alfa, y):
    """Ícono de YouTube + nombre en negrita + "Podcast" fino, centrado. alfa 0,5 en el video, 1 en la placa."""
    nombre, _, resto = texto.partition("|")
    fb, fr_ = letra("Poppins-Bold.ttf", MA["px"]), letra("Poppins-Regular.ttf", MA["px"])
    ic_w, ic_h = round(MA["px"] * 0.95), round(MA["px"] * 0.68)
    esp = MA["px"] * 0.3
    total = ic_w + esp + fb.getlength(nombre) + (fr_.getlength(" " + resto) if resto else 0)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    x = (W - total) / 2
    d.rounded_rectangle([x, y - ic_h / 2, x + ic_w, y + ic_h / 2], radius=ic_h * 0.28, fill=(237, 28, 36, 255))
    cx, cy = x + ic_w / 2 + ic_w * 0.04, y
    t = ic_h * 0.2
    d.polygon([(cx - t * 0.8, cy - t), (cx - t * 0.8, cy + t), (cx + t, cy)], fill=(255, 255, 255, 255))
    x += ic_w + esp
    d.text((x, y), nombre, font=fb, fill=(255, 255, 255, 255), anchor="lm")
    if resto:
        d.text((x + fb.getlength(nombre), y), " " + resto, font=fr_, fill=(255, 255, 255, 255), anchor="lm")
    a = np.array(capa); a[:, :, 3] = (a[:, :, 3] * alfa).astype(np.uint8)
    return Image.fromarray(a)


def miniatura(cuadro, cara, l1, l2, marca):
    """Miniatura 16:9 del episodio, armada con un cuadro del clip: cara del que habla a la derecha, degradé oscuro a la
    izquierda, el nombre chico y el gancho (arriba blanco, la palabra fuerte en caja amarilla, como las de la
    referencia). cuadro: imagen de la fuente; cara: (cx, cy, alto) en píxeles de la fuente."""
    SW_, SH_ = cuadro.size
    cx, cy, h = cara
    th = min(SH_, max(h / PL["mini_cara"], SH_ * 0.35)); tw = th * 16 / 9
    if tw > SW_:
        tw = SW_; th = tw * 9 / 16
    x0 = float(np.clip(cx - PL["mini_cara_x"] * tw, 0, SW_ - tw)); y0 = float(np.clip(cy - 0.42 * th, 0, SH_ - th))
    A, B_ = 2 * PL["mini"][0], 2 * PL["mini"][1]      # se dibuja al doble y se achica: letra nítida
    im = cuadro.crop((round(x0), round(y0), round(x0 + tw), round(y0 + th))).resize((A, B_), Image.LANCZOS).convert("RGBA")
    g = np.zeros((B_, A), np.float32)
    g[:] = np.clip(1 - np.linspace(0, 1, A) / 0.62, 0, 1) ** 1.2 * 0.85
    oscuro = Image.new("RGBA", (A, B_), (0, 0, 0, 0)); oscuro.putalpha(Image.fromarray((g * 255).astype(np.uint8)))
    im = Image.alpha_composite(im, oscuro); d = ImageDraw.Draw(im)
    m = round(A * 0.045)
    d.text((m, m), marca.partition("|")[0], font=letra("Poppins-SemiBold.ttf", round(B_ * 0.055)),
           fill=(255, 255, 255, 230), anchor="lt")
    ancho_txt = A * 0.56
    pal = (l1 + " " + l2).split()
    px = round(B_ * 0.15)
    while px > 20:
        fnt = letra("Poppins-Bold.ttf", px)
        lineas, cur = [], ""
        for w in l1.split():
            if cur and fnt.getlength(cur + " " + w) > ancho_txt:
                lineas.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        if cur:
            lineas.append(cur)
        if len(lineas) <= 3 and fnt.getlength(l2) + px * 0.5 <= ancho_txt:
            break
        px -= 2
    paso = px * 1.22
    y = B_ * 0.62 - (len(lineas) + 1) * paso / 2 + paso / 2
    for li in lineas:
        d.text((m, y), li, font=fnt, fill=(255, 255, 255, 255), anchor="lm"); y += paso
    w2 = fnt.getlength(l2); pad = px * 0.22
    d.rectangle([m - pad, y - px * 0.62, m + w2 + pad, y + px * 0.55], fill=rgb(PL["mini_caja"]) + (255,))
    d.text((m, y), l2, font=fnt, fill=(0, 0, 0, 255), anchor="lm")
    del pal
    return im.resize(PL["mini"], Image.LANCZOS)


def flecha(d, color):
    """Flecha curva gris que sube hacia la miniatura (la de la referencia)."""
    (x0, y0), (x1, y1) = PL["flecha_desde"], PL["flecha_hasta"]
    cx, cy = x1 - 10, y0 + 10                                   # control: la curva sale para la derecha y sube
    pts = [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1)
           for t in np.linspace(0, 1, 40)]
    d.line(pts, fill=color, width=PL["flecha_grosor"], joint="curve")
    ang = np.arctan2(y1 - pts[-4][1], x1 - pts[-4][0]); L = 34
    for s in (+0.55, -0.55):
        d.line([(x1, y1), (x1 - L * np.cos(ang + s), y1 - L * np.sin(ang + s))], fill=color, width=PL["flecha_grosor"])
    r = PL["flecha_grosor"] / 2
    d.ellipse([x0 - r, y0 - r, x0 + r, y0 + r], fill=color)


def capa_placa(fondo, mini, marca):
    """Placa final: el último cuadro desenfocado y oscuro, la marca, la miniatura, la flecha y "Mirá ya el episodio
    completo". fondo: cuadro 1080x1920 (numpy rgb)."""
    im = Image.fromarray(fondo).filter(ImageFilter.GaussianBlur(PL["desenfoque"]))
    im = Image.fromarray((np.array(im).astype(np.float32) * PL["oscuro"]).astype(np.uint8)).convert("RGBA")
    im = Image.alpha_composite(im, capa_marca(marca, 1.0, PL["marca_y"]))
    im.alpha_composite(mini.convert("RGBA"), tuple(PL["mini_xy"]))
    d = ImageDraw.Draw(im)
    gris = tuple(PL["gris"]) + (255,)
    flecha(d, gris)
    fnt = letra("Poppins-Light.ttf", PL["px"])
    for i, t in enumerate(PL["texto"]):
        d.text((W / 2, PL["texto_y"] + i * PL["paso"]), t, font=fnt, fill=gris, anchor="mm")
    return np.array(im.convert("RGB"))


def pegar(lien, r, alfa=1.0):
    if r is None:
        return
    y0, y1, x0, x1, rgb_, al = r
    if alfa < 1.0:
        al = al * alfa
    zona = lien[y0:y1, x0:x1].astype(np.float32)
    lien[y0:y1, x0:x1] = (zona * (1 - al) + rgb_ * al).astype(np.uint8)


def destello(lien, color, u):
    return (lien.astype(np.float32) * (1 - u) + np.array(color, np.float32) * u).astype(np.uint8)


# ---------------------------------------------------------------- audio
def leer_mono(archivo):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(archivo), "-ac", "1", "-ar",
                                         str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)


def mezcla_final(trabajo, subs, total, dur, musica, medida):
    """Voz cortada + música a ~17 LU debajo (más baja que franja, como la referencia) que no se apaga al terminar la
    voz: sigue sola en la placa (+3 dB) y se va en 1,2 s. Golpe con whoosh justo en la entrada de la placa."""
    voz = sf.read(trabajo / "voz_comp.wav")[0]
    n = int(round(dur * SR)); nv = int(total * SR)
    salida = np.zeros(n); salida[:min(len(voz), n)] = voz[:n]
    if musica:
        pista = sf.read(trabajo / "musica.wav")[0][:nv]
        d = EST["musica"]["lu_bajo_voz"] - medida["dif"] if medida and medida["dif"] is not None else 0
        if d > 0:
            pista = pista * 10 ** (-d / 20)
        medida = MU.medir(voz[:len(pista)], pista)
        print(f"música a {EST['musica']['lu_bajo_voz']} LU: " + MU.texto_medida(medida), flush=True)
        mu = sf.read(trabajo / "musica_eq.wav")[0]
        fin_g0 = max(s["out1"] for s in subs if s["grupo"] == subs[0]["grupo"])          # el mismo "entra" de franja
        entra = (fin_g0 if fin_g0 <= 5.0 else next((s["out1"] for s in subs if s["out1"] >= 1.5), 2.0)) + 0.1
        al = np.zeros(n); i0 = int(entra * SR); m = min(len(mu), n - i0)
        if m > 0:
            al[i0:i0 + m] = mu[:m]
        a, b = int(max(entra + 1, total * 0.3) * SR), int((total - 2) * SR)
        g = np.sqrt(np.mean(pista[a:b] ** 2)) / (np.sqrt(np.mean(al[a:b] ** 2)) + 1e-9) if b > a else 0.1
        cola = int(1.6 * SR)                       # franja la apagaba al final de la voz: acá sigue a la placa
        pista2 = np.zeros(n); pista2[:len(pista)] = pista
        pista2[nv - cola:nv] = al[nv - cola:nv] * g
        sube = np.ones(n - nv) * 10 ** (EST["musica"]["placa_db"] / 20)
        r = int(0.3 * SR); sube[:r] = np.linspace(1, sube[0], r)
        f = int(EST["musica"]["placa_fade_s"] * SR); sube[-f:] *= np.linspace(1, 0, f) ** 1.5
        pista2[nv:] = al[nv:] * g * sube
        salida += pista2
    golpe = leer_mono(SK / "sfx" / "impacto_whoosh.mp3")
    pico = int(np.argmax(np.abs(golpe)))
    golpe = golpe / (np.abs(golpe).max() + 1e-9) * np.abs(voz).max() * EST["musica"]["golpe"]
    i = int((total + 0.08) * SR) - pico
    j0, j1 = max(0, i), min(n, i + len(golpe))
    salida[j0:j1] += golpe[j0 - i:j1 - i]
    out = trabajo / "mezcla_total.wav"; sf.write(out, salida, SR, subtype="FLOAT")
    return out, medida


# ---------------------------------------------------------------- control
def controlar(out, cel, esperado, fps, medida, malos, hook_s, placa_s, trabajo):
    d = B.info(out)
    lufs, pico = B.sonoridad(out)
    brillo = B.brillo_final(out, "9x16")
    n = int(B.sh(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                  "stream=nb_read_packets", "-of", "csv=p=0", out]).strip().split(",")[0])
    filas = []

    def pon(ok, que, valor):
        filas.append(f"{'✅' if ok else '❌'} {que}: {valor}")
        return ok
    ok = all([
        pon((d.get("width"), d.get("height")) == ("1080", "1920"), "1080x1920", f"{d.get('width')}x{d.get('height')}"),
        pon(d.get("color_transfer") == "bt709" and d.get("color_primaries") == "bt709" and d.get("color_range") == "tv",
            "bt709 rango tv", f"{d.get('color_primaries')}/{d.get('color_transfer')}/{d.get('color_range')}"),
        pon(abs(lufs + 14) <= 0.5, "sonoridad -14 LUFS", f"{lufs:.1f}"),
        pon(pico <= -1.0 + 0.05, "pico <= -1 dBTP", f"{pico:.1f}"),
        pon(abs(n - esperado) <= 1, "cuadros", f"{n} de {esperado}"),
        pon(not malos, "cortes sin ❌", "; ".join(malos) or "0 ❌"),
        pon(medida is None or medida["ok"], "música 14-18 LU bajo la voz", MU.texto_medida(medida) if medida else "sin música"),
        pon(TI["min_s"] - 0.01 <= hook_s <= TI["max_s"] + 0.01, "título 3-4,5 s", f"{hook_s:.2f} s"),
        pon(placa_s == 0 or abs(placa_s - PL["dur_s"]) < 0.05, "placa final", f"{placa_s:.2f} s"),
        pon(brillo > 0.04, "final no negro", f"{brillo:.2f}"),
        pon(cel.exists() and cel.stat().st_size < 30e6, "copia liviana < 30 MB",
            f"{cel.stat().st_size / 1e6:.1f} MB" if cel.exists() else "falta"),
    ])
    txt = f"# Control {out.name}\n\n" + "\n".join(filas) + "\n"
    (trabajo / "CONTROL.md").write_text(txt)
    print(txt, flush=True)
    return ok


# ---------------------------------------------------------------- render
def render(spec, clip, salida):
    fuente = spec["fuente"]
    if B.info(fuente)["hdr"]:
        raise SystemExit(f"la fuente es HDR: pasarla a SDR antes (python3 {B.__file__} sdr <fuente> <salida.mov>) y "
                         "apuntar el spec a esa copia")
    fps, fps_s, SW, SH = FR.fps_fuente(fuente)
    partes = [x.strip() for x in arg("--hook").split("|")]
    l1, l2 = (partes[0], partes[1]) if len(partes) > 1 else ("", partes[0])
    color = arg("--color", EST["paleta"][0])
    marca = arg("--marca", MA["defecto"])
    if "|" not in marca:
        marca += "|Podcast"
    subs, total, W_, sup = FR.plan(spec, clip)
    nombre = arg("--nombre") or f"{clip['n']:02d} - {re.sub(r'[/:?*<>|]', '', clip['titulo'])[:70]}"
    trabajo = salida / "_trabajo" / f"{clip['n']:02d}"; trabajo.mkdir(parents=True, exist_ok=True)
    if "--con-muletillas" not in sys.argv:
        subs, total = sacar_muletillas(subs, W_, fuente, trabajo)
    subs, total = sanear_cortes(subs, W_, fuente, trabajo, fps)
    if "--solo-cortes-previo" in sys.argv:
        raise SystemExit(f"cortes sanos ({len(subs)} tramos, {total:.1f} s): se puede renderizar")
    out = salida / f"{nombre}.mp4"
    print(f"clip {clip['n']:02d}: {len(subs)} tramos, {total:.1f} s, fuente {SW}x{SH} a {fps:.3f} cps", flush=True)

    musica, medida = None, None
    if "--sin-musica" not in sys.argv:
        tema = arg("--musica") or sys.exit("Falta --musica <tema|auto> (o --sin-musica)")
        temas = elegir_tema(arg("--mood", EST["musica"]["mood_defecto"]), total + PL["dur_s"], out)[:4] \
            if tema == "auto" else [tema]
        for tema in temas:
            motivo = MU.chequear(tema, out)
            if motivo:
                raise SystemExit(f"música: {motivo}. Elegir otro: $PY {MU.__file__} elegir --mood calmo --dur {total:.0f}")
            desde = float(arg("--desde")) if arg("--desde") else MU.tramo_parejo(tema, total + PL["dur_s"])[0]
            print(f"música {tema} desde {desde:.0f} s", flush=True)
            musica = (MU.ruta(tema), desde)
            wav, medida = FR.audio(subs, total, fuente, musica, trabajo)
            print(MU.texto_medida(medida), flush=True)
            if not medida["ok"]:
                wav, medida = bajar_musica(trabajo, medida)
            if medida["ok"]:
                break
    else:
        FR.audio(subs, total, fuente, None, trabajo)
    nvoz = round(total * fps)
    placa_s = 0.0 if "--sin-placa" in sys.argv else PL["dur_s"]
    nplaca = round(placa_s * fps); nfr = nvoz + nplaca
    wav, medida = mezcla_final(trabajo, subs, total, nfr / fps, musica, medida)
    niv = trabajo / "mezcla_-14.wav"
    B.nivelar(wav, niv)

    lineas = FR.tiempos_subs(subs, W_, spec.get("correcciones", {}), sup)
    (trabajo / "subtitulos.txt").write_text("\n".join(f"{a:6.2f} {b:6.2f}  {t}" for a, b, t in lineas))
    hook_s = float(arg("--hook-dur", TI["dur_s"]))
    titulo, medidas_t = capa_titulo(l1, l2, color)
    capa_t = FR.recortar(np.array(titulo))
    capa_m = FR.recortar(np.array(capa_marca(marca, MA["alfa"], MA["y"])))
    cam, registro = camino(subs, FR.detectar(subs, fuente, trabajo), fps, SW, SH)
    (trabajo / "camara.txt").write_text("\n".join(registro) + "\n")
    cache_sub = {}

    def sub_de(t, y):
        if (t, y) not in cache_sub:
            cache_sub[(t, y)] = FR.recortar(np.array(capa_sub(t, y)))
        return cache_sub[(t, y)]
    json.dump({"hook": [l1, l2], "hook_s": hook_s, "titulo_px": medidas_t, "color": color, "marca": marca,
               "musica": musica and Path(musica[0]).stem, "dur": total, "placa_s": placa_s},
              open(trabajo / "datos.json", "w"), ensure_ascii=False, indent=1)

    # miniatura: la del episodio (--miniatura) o una armada con el cuadro más cerrado del clip
    if arg("--miniatura"):
        mini = Image.open(Path(arg("--miniatura")).expanduser()).convert("RGB").resize(PL["mini"], Image.LANCZOS)
    else:
        f_mini = min(cam, key=lambda f: (cam[f][4], abs(f - nvoz * 0.4)))
        t_m, x0, y0, cw, ch, _ = cam[f_mini]
        png = trabajo / "cuadro_mini.png"
        B.ff("-ss", f"{t_m:.3f}", "-i", fuente, "-frames:v", "1", "-vf", LOOK, png)
        mini = miniatura(Image.open(png).convert("RGB"), (x0 + cw / 2, y0 + CAM["cara_y"] * ch, ch * CAM["cara_cerrado"]),
                         l1, l2, marca)
    mini.save(trabajo / "miniatura.png")

    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", fps_s, "-i", "-", "-i", str(niv), "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", *B.ETIQ,
                            "-bsf:v", B.VUI,
                            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
                            str(out)], stdin=subprocess.PIPE)
    fh = round(hook_s * fps); fade = TI["fade_cuadros"]; sub_desde = hook_s - SB["antes_fin_titulo_s"]
    hechos, limpio = 0, None
    for s in subs:
        o, n1 = round(s["out0"] * fps), min(round(s["out1"] * fps), nvoz)
        if n1 <= o:
            continue
        x = s["src0"] + (o / fps - s["out0"])
        x = (round(x * fps) - 0.5) / fps if x > 0.5 / fps else 0.0
        dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{x:.5f}", "-i", fuente, "-frames:v",
                                str(n1 - o), "-vf", f"setpts=PTS-STARTPTS,fps={fps_s},tpad=stop_mode=clone:stop=3,"
                                + LOOK, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
        tam = SW * SH * 3
        for f in range(o, n1):
            buf = dec.stdout.read(tam)
            if len(buf) < tam:
                raise SystemExit(f"clip {clip['n']}: el tramo de {s['src0']:.2f} se quedó sin cuadros en {f} "
                                 "(si la fuente está en el KINGSTON, revisar que siga conectado)")
            src = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)
            _, x0, y0, aw, ah, ysub = cam[f]
            rec = src[int(y0):int(y0 + ah), int(x0):int(x0 + aw)]
            lien = np.ascontiguousarray(cv2.resize(rec, (W, H), interpolation=cv2.INTER_AREA if ah > H else cv2.INTER_LANCZOS4))
            if f >= nvoz - 3:
                limpio = lien.copy()                       # fondo de la placa: el último cuadro sin letras
            t = f / fps
            if t >= sub_desde:
                for a, b, txt in lineas:
                    if a <= t < b:
                        pegar(lien, sub_de(txt, ysub), alfa=min(1.0, (t - a) * fps / 2 + 0.5))
            if f < fh:
                pegar(lien, capa_t, alfa=min(1.0, (fh - f) / fade))
            pegar(lien, capa_m)
            if f >= nvoz - 2 and nplaca:                   # destello naranja al salir de la voz
                lien = destello(lien, (255, 150, 60), 0.35 if f == nvoz - 2 else 0.6)
            enc.stdin.write(lien.tobytes()); hechos += 1
        dec.stdout.close(); dec.wait()
    if nplaca:
        placa = capa_placa(limpio, mini, marca)
        Image.fromarray(placa).save(trabajo / "placa.png")
        for k in range(nplaca):
            cuadro = destello(placa, (255, 255, 255), 0.8 if k == 0 else 0.4) if k < 2 else placa
            enc.stdin.write(np.ascontiguousarray(cuadro).tobytes()); hechos += 1
    enc.stdin.close(); enc.wait()
    print(f"listo {out.name}: {hechos} cuadros ({nfr} esperados)", flush=True)
    _, malos = FR.controlar_cortes(subs, W_, out, trabajo, fuente)
    cel = salida / "para ver en el celular" / f"{out.stem} (celular).mp4"
    if not malos:
        cel.parent.mkdir(exist_ok=True)
        B.ff("-i", out, "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "2M", "-maxrate",
             "2.5M", "-bufsize", "4M", "-pix_fmt", "yuv420p", *B.ETIQ, "-bsf:v", B.VUI, "-c:a", "aac", "-b:a", "128k",
             "-movflags", "+faststart", cel)
    ok = controlar(out, cel, nfr, fps, medida, malos, hook_s, placa_s, trabajo)
    if malos:
        raise SystemExit(f"clip {clip['n']:02d}: CORTES CON ❌, NO ENTREGAR: {'; '.join(malos)}. Arreglar el corte "
                         "(spec.json: mover el borde al silencio, otra toma o sacar esa parte) y volver a renderizar.")
    if not ok:
        raise SystemExit(f"clip {clip['n']:02d}: el control tiene rojos ({trabajo / 'CONTROL.md'}): no se muestra")
    if musica:   # solo si el clip sale: un render fallido no gasta el tema
        MU.registrar(Path(musica[0]).stem, nombre, "edicion-simple", out, musica[1])
    return out


def bajar_musica(trabajo, medida):
    """Si la música queda bien en promedio pero se acerca de más a la voz en algunos tramos (peor 10 % < 10 LU: la voz
    tiene partes bajas), baja la música lo justo para llegar a 10,3 sin pasarse de 18 LU en promedio. Rehace la mezcla."""
    if medida["dif"] is None or medida["peor10"] is None:
        return trabajo / "mezcla.wav", medida
    d = min(MU.PEOR10_MIN + 0.3 - medida["peor10"], MU.RANGO_LU[1] - 0.2 - medida["dif"])
    if d <= 0:
        return trabajo / "mezcla.wav", medida
    voz, sr = sf.read(trabajo / "voz_comp.wav")
    pista, _ = sf.read(trabajo / "musica.wav")
    n = len(pista)
    pista = pista * 10 ** (-d / 20)
    sf.write(trabajo / "musica.wav", pista, sr, subtype="FLOAT")
    out = trabajo / "mezcla.wav"; sf.write(out, voz[:n] + pista, sr, subtype="FLOAT")
    medida = MU.medir(voz[:n], pista)
    print(f"música bajada {d:.1f} dB (la voz tiene tramos bajos): " + MU.texto_medida(medida), flush=True)
    if medida["peor10"] is not None and round(medida["peor10"], 1) < MU.PEOR10_MIN:
        pista = _bajar_tramos(voz[:n], pista, sr)
        sf.write(trabajo / "musica.wav", pista, sr, subtype="FLOAT"); sf.write(out, voz[:n] + pista, sr, subtype="FLOAT")
        medida = MU.medir(voz[:n], pista)
        print("música bajada solo donde la voz es baja: " + MU.texto_medida(medida), flush=True)
    return out, medida


def _bajar_tramos(voz, pista, sr, meta=10.8, vueltas=4):
    """27/10/26 (clip 07 de Melody: «Mmm» y frases susurradas): bajar toda la música no alcanzaba sin pasarse de 18 LU.
    Baja la música solo en las ventanas de habla donde queda a menos de `meta` LU de la voz, con rampas de 0,15 s."""
    vi = MU.lufs(voz)
    for _ in range(vueltas):
        ev, em = MU._energias(voz), MU._energias(pista)
        lv, lm = MU._lu(ev), MU._lu(em)
        habla = (lv > vi - 10) & (lm > -70)
        falta = np.where(habla, np.clip(meta - (lv - lm), 0, 12), 0)
        if not falta.any():
            break
        paso, largo = int(0.1 * sr), int(0.4 * sr)
        db = np.zeros(len(pista))
        for i in np.nonzero(falta)[0]:
            a = i * paso; db[a:a + largo] = np.maximum(db[a:a + largo], falta[i])
        r = int(0.15 * sr)
        db = np.convolve(np.pad(db, r, mode="edge"), np.ones(2 * r + 1) / (2 * r + 1), "same")[r:-r]
        g = 10 ** (-db / 20)
        pista = pista * (g[:, None] if pista.ndim == 2 else g)
    m = MU.medir(voz, pista)              # bajar tramos baja el promedio: se sube todo lo que sobre, sin pasar de 17,6 LU
    if m["dif"] is not None and m["dif"] > MU.RANGO_LU[1] - 0.4:
        sube = min(m["dif"] - (MU.RANGO_LU[1] - 0.4), m["peor10"] - (MU.PEOR10_MIN + 0.3))
        if sube > 0:
            pista = pista * 10 ** (sube / 20)
    return pista


def elegir_tema(mood, dur, out):
    """Temas sin usar de ese mood, del tramo más parejo al menos (como musica.py elegir), sin voces y libres. Si el mood
    se quedó sin temas, sigue con los de otros climas (avisa)."""
    cands, otros = [], []
    for t, r in MU.catalogo().items():
        if MU.chequear(t, out):
            continue
        try:
            desde, rango = MU.tramo_parejo(t, dur)
        except Exception:
            continue
        if rango <= 6:
            (cands if mood in r.get("mood", "") else otros).append((rango, t))
    if not cands and otros:
        print(f"aviso: no quedan temas '{mood}' sin usar; uso de otro clima (bajar más: $PY {MU.__file__} bajar-mixkit)")
        cands = otros
    if not cands:
        raise SystemExit(f"no quedan temas '{mood}' sin usar: probar otro --mood o bajar más "
                         f"($PY {MU.__file__} bajar-mixkit, gratis)")
    return [t for _, t in sorted(cands)]


def main():
    if "--hook" not in sys.argv and "--solo-cortes" not in sys.argv:
        raise SystemExit(__doc__)
    salida = Path(arg("--salida", ".")).expanduser().resolve(); salida.mkdir(parents=True, exist_ok=True)
    if arg("--archivo"):
        archivo = Path(arg("--archivo")).expanduser().resolve()
        spec = spec_de_archivo(archivo, salida / "_trabajo" / f"{int(arg('--clip', 1)):02d}" / "entrada")
        clip = spec["clips"][0]
        if not arg("--nombre"):
            limpio = re.sub(r"^\d+\s*-\s*", "", archivo.stem)   # "09 - tema" no queda "09 - 09 - tema"
            sys.argv += ["--nombre", f"{clip['n']:02d} - {limpio[:70]}"]
    else:
        spec = K.cargar_spec(arg("--spec") or sys.exit("Falta --spec <spec.json> --clip N o --archivo <video>"))
        clip = next(c for c in spec["clips"] if c["n"] == int(arg("--clip")))
    if "--solo-cortes" in sys.argv:
        subs, _, W_, _ = FR.plan(spec, clip)
        nombre = arg("--nombre") or f"{clip['n']:02d} - {re.sub(r'[/:?*<>|]', '', clip['titulo'])[:70]}"
        _, malos = FR.controlar_cortes(subs, W_, salida / f"{nombre}.mp4", salida / "_trabajo" / f"{clip['n']:02d}",
                                       spec["fuente"])
        raise SystemExit(f"CORTES CON ❌: {'; '.join(malos)}" if malos else 0)
    render(spec, clip, salida)


if __name__ == "__main__":
    main()
