#!/usr/bin/env python3
"""Vlog chisme: la edición simple (simple.py, aprobada) con el estilo de un vlog de humor (Creadora, 26/10/26).
Suma, sin cambiar simple.py:
  1. Paleta de la marca: rosa chicle + magenta (título: blanca chica + palabra gigante magenta; destellos y placa).
  2. Placa final de vlog: miniatura real, "Mirá el video completo en mi canal", marca "ícono YouTube + nombre" (sin
     "Podcast").
  3. Subtítulo de dos colores: la dueña del canal en blanco, la otra voz en rosa (--rosa-dice: frases de la otra voz).
  4. Remate congelado (APAGADO 27/10/26, solo con --congelado: a Leandro no le gusta): después de la frase del remate, el cuadro se congela en blanco y negro ~0,7 s con un golpe. Se
     agrega tiempo (la voz no se corta): voz y música callan durante el congelado y siguen donde estaban.
  5. Número gigante: cuando dice la palabra (p. ej. "17"), el número en magenta detrás de la persona (recorte con
     Vision de Apple, kit de analizar-edicion) ~1,3 s, con un whoosh suave.

uso:
  PY=~/.local/share/demucs-venv/bin/python; S=~/.claude/skills/edicion-simple/scripts
  $PY $S/vlog_chisme.py --spec spec.json --clip 1 --hook "CONTEXTO|PALABRA" --musica auto --mood ludico \
      --marca "Creadora|" --miniatura miniatura.jpg --sin-apretar --salida <carpeta> \
      [--remate "seguridad del edificio"] [--remate-t <s de la fuente>] [--remate-dur 0.7] [--numero 17] [--numero-busca "diecisiete"] [--numero-dur 1.3] \
      [--rosa-dice "frase de la otra voz;otra frase"] [--nombre "01 - tema"]
[--look-calido] [--zoom]
Colores: --color (palabra del título, magenta #EB06BF) y --rosa (#FAC4E1). Lo demás igual que simple.py.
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
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import simple as S  # noqa: E402

FR, B, K, MU = S.FR, S.B, S.K, S.MU
W, H, SR = S.W, S.H, S.SR
TI, SB, CAM, MA, PL = S.TI, S.SB, S.CAM, S.MA, S.PL
arg, rgb, letra = S.arg, S.rgb, S.letra
RECORTE = Path.home() / ".claude/skills/analizar-edicion/kit/recorte"
MAGENTA_DEF, ROSA_DEF = "#EB06BF", "#FAC4E1"


def norm(t):
    return K.norm(t) if hasattr(K, "norm") else re.sub(r"[^\wáéíóúñü]", "", t.lower())


def buscar_frase(W_, subs, frase):
    """Índices (en W_) de la última aparición de la frase dentro de las palabras del clip."""
    ks = [k for s in subs for k in s["ks"]]
    obj = [norm(x) for x in frase.split()]
    hallado = None
    for i in range(len(ks) - len(obj) + 1):
        if [norm(W_[ks[i + j]]["ver"]) for j in range(len(obj))] == obj:
            hallado = ks[i:i + len(obj)]
    return hallado


def a_salida(subs, t_src):
    for s in subs:
        if s["src0"] - 1e-6 <= t_src <= s["src1"] + 1e-6:
            return s["out0"] + t_src - s["src0"]
    return None


# ---------------------------------------------------------------- 4. congelado del remate
def punto_congelado(W_, subs, fuente, frase):
    """Punto de la fuente donde se congela: el valle más callado entre el fin de la última palabra del remate y la
    palabra siguiente (o 0,5 s después), dentro del tramo. None si no se encuentra la frase."""
    ks = buscar_frase(W_, subs, frase)
    if not ks:
        print(f"AVISO remate: no encuentro «{frase}» en el clip: sin congelado", flush=True)
        return None
    k = ks[-1]
    s = next(s for s in subs if k in s["ks"])
    sig = min([W_[j]["s0"] for j in s["ks"] if W_[j]["s0"] > W_[k]["s0"]] + [W_[k]["e0"] + 0.6, s["src1"] - 0.02])
    a = W_[k]["e0"]
    if sig - a < 0.06:
        return min(s["src1"], a)
    x = FR.leer_voz(fuente, a, sig)
    h = int(SR * 0.01)
    e = np.sqrt((x[: len(x) // h * h].reshape(-1, h) ** 2).mean(1)) if len(x) >= h else np.zeros(1)
    e = np.convolve(e, np.ones(3) / 3, mode="same")
    return a + (int(np.argmin(e)) + 0.5) * 0.01


def partir_para_congelar(subs, tf, dur, W_=None):
    """Parte el tramo que contiene tf y corre todo lo que sigue dur segundos (el hueco es el congelado). Las palabras
    que empiezan antes de tf quedan en la primera parte y el resto en la segunda (si no, el subtítulo se repite)."""
    import copy
    subs = copy.deepcopy(subs)
    i = next(i for i, s in enumerate(subs) if s["src0"] < tf < s["src1"])
    s = subs[i]
    antes = [k for k in s["ks"] if W_ is None or W_[k]["s0"] < tf]
    a = dict(s, src1=tf, ks=antes, out1=s["out0"] + tf - s["src0"])
    b = dict(s, src0=tf, ks=[k for k in s["ks"] if k not in antes], out0=a["out1"] + dur,
             out1=a["out1"] + dur + s["src1"] - tf)
    a.pop("fundido_sale", None)
    subs[i:i + 1] = [a, b]
    for s2 in subs[i + 2:]:
        s2["out0"] += dur; s2["out1"] += dur
    return subs, a["out1"]


def instalar_fundido_entra(entradas):
    """"fundido_entra": <s> en una pieza del spec (27/10/26, clip 05 de Mica): la pieza entra con un fundido de la voz
    en vez de seca. Para cuando la pieza viene de otra grabación con ruido de ambiente fuerte y sin ningún silencio (la
    despedida del 05: ambiente a -22 dB, la pieza de antes a -55): entrar seco salta el ambiente y el control de
    cortes da ❌ en cualquier punto. Solo actúa en los tramos que arrancan a menos de 0,35 s de esa entrada (sanear
    puede correr el borde hasta 0,3 s); los clips sin "fundido_entra" no cambian."""
    audio_orig = FR.audio

    def audio(subs, total, fuente, musica, trabajo):
        leer_orig = FR.leer_voz

        def leer(f, a, b):
            x = leer_orig(f, a, b)
            g = next((d for t, d in entradas if abs(a - t) < 0.35), 0)
            if g:
                n = min(len(x), int(g * FR.SR)); x[:n] *= np.linspace(0, 1, n) ** 2
            return x
        FR.leer_voz = leer
        try:
            return audio_orig(subs, total, fuente, musica, trabajo)
        finally:
            FR.leer_voz = leer_orig
    FR.audio = audio
    print("fundido de entrada en " + ", ".join(f"{t:.2f} ({d:.2f} s)" for t, d in entradas), flush=True)


def callar_musica(trabajo, t0, t1):
    """La música calla durante el congelado (fundido de 40 ms a cada lado) y sigue después."""
    p = trabajo / "musica.wav"
    if not p.exists():
        return
    m, sr = sf.read(p)
    i0, i1, f = int(t0 * sr), int(t1 * sr), int(0.04 * sr)
    m[i0:i1] = 0
    m[max(0, i0 - f):i0] *= np.linspace(1, 0, min(f, i0))
    m[i1:i1 + f] *= np.linspace(0, 1, len(m[i1:i1 + f]))
    sf.write(p, m, sr, subtype="FLOAT")


def sumar_sfx(wav, nombre, t_pico, nivel, desde=0.0, fade_in=0.01):
    """Suma un efecto a la mezcla con su pico en t_pico (s), a nivel x pico de la voz. desde: recorta la entrada."""
    x, sr = sf.read(wav)
    g = np.array(S.leer_mono(S.SK / "sfx" / nombre)[int(desde * SR):], dtype=float)   # copia: leer_mono da un arreglo de solo lectura
    f = int(fade_in * SR); g[:f] *= np.linspace(0, 1, f)
    pico = int(np.argmax(np.abs(g)))
    voz = sf.read(Path(wav).parent / "voz_comp.wav")[0]
    g = g / (np.abs(g).max() + 1e-9) * np.abs(voz).max() * nivel
    i = int(t_pico * SR) - pico
    j0, j1 = max(0, i), min(len(x), i + len(g))
    x[j0:j1] += g[j0 - i:j1 - i]
    sf.write(wav, x, sr, subtype="FLOAT")


def blanco_y_negro(lien, k, n):
    """Cuadro congelado: blanco y negro con contraste y un empuje de 6 % hacia la cara durante el congelado."""
    g = cv2.cvtColor(lien, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    g = np.clip((g - 0.5) * 1.25 + 0.5, 0, 1)
    g = (g * 255).astype(np.uint8)
    z = 1 + 0.06 * (1 - (1 - k / max(1, n - 1)) ** 2)
    cy = CAM["cara_y"] * H
    M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, cy * (1 - z)]])
    g = cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return np.ascontiguousarray(np.stack([g] * 3, -1))


# ---------------------------------------------------------------- 5. número gigante detrás de la persona
def capa_numero(txt, color, alto_y, escala, alfa):
    """El número en Poppins Black al 92 % del ancho, centrado en x, con el centro en alto_y. Sombra suave."""
    px = 1400
    while letra("Poppins-Black.ttf", px).getlength(txt) > W * 0.92 and px > 200:
        px -= 10
    px = int(px * escala)
    f = letra("Poppins-Black.ttf", px)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.text((W / 2, alto_y), txt, font=f, fill=rgb(color) + (255,), anchor="mm")
    capa = S._sombra(capa, 14, 0.5, dy=6)
    a = np.array(capa); a[:, :, 3] = (a[:, :, 3] * alfa).astype(np.uint8)
    return a


def mascara_persona(lien, carpeta, f):
    carpeta.mkdir(exist_ok=True)
    jpg, png = carpeta / f"{f:05d}.jpg", carpeta / f"{f:05d}.png"
    cv2.imwrite(str(jpg), cv2.cvtColor(lien, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    subprocess.run([str(RECORTE), str(jpg), str(png), "preciso"], capture_output=True)
    m = cv2.imread(str(png), cv2.IMREAD_GRAYSCALE)
    if m is None:
        return None
    m = cv2.resize(m, (W, H)).astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), 1.5)[:, :, None]


def numero_detras(lien, capa, mask):
    al = capa[:, :, 3:4].astype(np.float32) / 255
    if mask is not None:
        al = al * (1 - mask)
    return (lien.astype(np.float32) * (1 - al) + capa[:, :, :3].astype(np.float32) * al).astype(np.uint8)


# ---------------------------------------------------------------- 3. subtítulo de dos colores
def capa_sub(txt, y, color):
    fnt = letra("Montserrat-VF.ttf", SB["px"], SB["peso"])
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    if fnt.getlength(txt) > W - 2 * SB["margen_x"]:
        fnt = letra("Montserrat-VF.ttf", int(SB["px"] * (W - 2 * SB["margen_x"]) / fnt.getlength(txt)), SB["peso"])
    d.text((W / 2, y), txt, font=fnt, fill=color + (255,), anchor="mm")
    return S._sombra(capa, 6, SB["sombra"], dy=2)


def lineas_rosa(lineas, frases):
    """Índices de las líneas de subtítulo que dice la otra voz: las que contienen alguna de las frases,
    las que están adentro de una frase (2+ palabras) o comparten con ella 3+ palabras en una punta.
    Antes solo la primera: una frase partida en dos líneas no pintaba ninguna (clip 10 de Melody, 27/10/26)."""
    out = set()
    for fr in [f for f in frases if f.strip()]:
        fw = [w for w in (norm(x) for x in fr.split()) if w]
        n = " ".join(fw)
        for i, (_, _, t) in enumerate(lineas):
            lw = [w for w in (norm(x) for x in t.split()) if w]
            l = " ".join(lw)
            if not n or not l:
                continue
            borde = any(lw[-k:] == fw[:k] or lw[:k] == fw[-k:] for k in range(3, min(len(lw), len(fw)) + 1))
            if n in l or (len(lw) >= 2 and f" {l} " in f" {n} ") or borde:
                out.add(i)
    return out


# ---------------------------------------------------------------- 2. placa de vlog
def capa_placa(fondo, mini, marca, rosa, textos):
    im = Image.fromarray(fondo).filter(S.ImageFilter.GaussianBlur(PL["desenfoque"]))
    im = Image.fromarray((np.array(im).astype(np.float32) * PL["oscuro"]).astype(np.uint8)).convert("RGBA")
    im = Image.alpha_composite(im, S.capa_marca(marca, 1.0, PL["marca_y"]))
    # borde rosa de 6 px alrededor de la miniatura (la paleta de la marca)
    x0, y0 = PL["mini_xy"]; mw, mh = PL["mini"]
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0 - 7, y0 - 7, x0 + mw + 7, y0 + mh + 7], radius=14, fill=rgb(rosa) + (255,))
    im.alpha_composite(mini.convert("RGBA"), (x0, y0))
    d = ImageDraw.Draw(im)
    S.flecha(d, rgb(rosa) + (255,))
    fnt = letra("Poppins-Light.ttf", PL["px"])
    fb = letra("Poppins-SemiBold.ttf", PL["px"])
    for i, t in enumerate(textos):
        d.text((W / 2, PL["texto_y"] + i * PL["paso"]), t, font=fb if i == len(textos) - 1 else fnt,
               fill=(255, 255, 255, 255) if i < len(textos) - 1 else rgb(rosa) + (255,), anchor="mm")
    return np.array(im.convert("RGB"))


# ---------------------------------------------------------------- cámara de vlog (cámara en mano)
def corte_exacto(fuente, c, umbral=0.2):
    """La detección va a 10 cps: el corte real puede estar hasta 0,1 s antes. Busca el cuadro de la fuente donde
    cambia la imagen (el de mayor puntaje de escena) y devuelve un poco antes de él, para que el plano nuevo
    arranque justo en ese cuadro y no 2-3 cuadros después (se veía como un segundo salto)."""
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-copyts", "-ss", f"{max(0.0, c - 0.25):.3f}", "-i", fuente,
                        "-frames:v", "9", "-an", "-vf", "scale=160:-2,select='gte(scene\\,0)',metadata=print:file=-",
                        "-f", "null", "-"], capture_output=True, text=True)
    mejor, t = (0.0, None), None
    for linea in r.stdout.splitlines():
        if "pts_time:" in linea:
            t = float(linea.split("pts_time:")[1].split()[0])
        elif "scene_score=" in linea and t is not None:
            v = float(linea.split("=")[1])
            if v > mejor[0]:
                mejor = (v, t)
    return mejor[1] - 0.02 if mejor[0] > umbral else c


def sin_destellos(cuadros, n):
    """Saca el cuadro suelto de otra toma (1-2 cuadros) al empezar o terminar un tramo: pasa cuando el borde de
    audio cae justo al lado de un corte de su editor. Lo reemplaza por el cuadro vecino de la toma buena (la
    imagen queda quieta 1-2 cuadros, no se nota; el sonido no se toca)."""
    def dif(a, b):
        ma = cv2.resize(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), (48, 27), interpolation=cv2.INTER_AREA).astype(float)
        mb = cv2.resize(cv2.cvtColor(b, cv2.COLOR_RGB2GRAY), (48, 27), interpolation=cv2.INTER_AREA).astype(float)
        return float(np.abs(ma - mb).mean())
    UMBRAL = 22.0                         # el de cambio de cámara de franja
    buf = []
    for c in cuadros:
        buf.append(c)
        if len(buf) == 3:
            break
    lead = 0
    for j in range(len(buf) - 1):
        if dif(buf[j], buf[j + 1]) > UMBRAL:
            lead = j + 1
    buf = [buf[max(i, lead)] for i in range(len(buf))]
    for c in cuadros:                     # con 3 cuadros de retraso, para mirar la cola antes de soltarla
        buf.append(c)
        if len(buf) > 3:
            yield buf.pop(0)
    if len(buf) == 3:
        for k in (1, 2):
            if dif(buf[k - 1], buf[k]) > UMBRAL:
                buf[k:] = [buf[k - 1]] * (3 - k)
                break
    yield from buf


def caras_vs_textos(cam, det, fps, SW, SH, exactos, lineas, caja_marca, ysub):
    """El subtítulo nunca sobre la cara (Leandro, 27/10/26: en el primer plano cerrado de la amiga del clip 03 de Mica
    el subtítulo caía sobre la nariz y la marca sobre la boca). Plano por plano (un plano = entre dos cortes visibles:
    corte de la fuente, salto de tiempo o de encuadre), con las caras ya detectadas (10 cps) llevadas al cuadro de
    salida:
      - si en >= 30 % de las detecciones una cara de verdad (>= 250 px de alto en la salida: las fotos de la pared
        miden menos) queda bajo la franja del subtítulo (de las cejas a debajo de la boca), el subtítulo de ESE plano
        va a la altura libre más cercana (fuera de pelo y mentón de todas las caras, entre y 300 y 1520);
      - si la cara (cejas a mentón) cae bajo la marca, la marca se esconde en ese plano.
    Los planos sin choque siguen a la altura única del clip (no salta de altura en cada plano); un clip sin choques
    sale igual que antes. Devuelve (cam, cuadros sin marca, líneas para camara.txt)."""
    fs = sorted(cam)
    if not fs:
        return cam, set(), []
    planos, actual = [], [fs[0]]
    for a, b in zip(fs, fs[1:]):
        ta, tb = cam[a][0], cam[b][0]
        corte = (abs((tb - ta) - 1 / fps) > 1.5 / fps or abs(cam[b][1] - cam[a][1]) > 24 or
                 abs(cam[b][2] - cam[a][2]) > 24 or abs(cam[b][4] - cam[a][4]) > 1 or
                 any(ta < c <= tb + 0.5 / fps for c in exactos))
        if corte:
            planos.append(actual); actual = []
        actual.append(b)
    planos.append(actual)
    juntos, corto = [], round(0.5 * fps)          # un "plano" de menos de 0,5 s (1-2 cuadros junto a un corte) va con
    for pl in planos:                              # el de antes: si no, el subtítulo saltaba 1 cuadro a otra altura
        if juntos and len(pl) < corto:
            juntos[-1] = juntos[-1] + pl
        else:
            juntos.append(pl)
    if len(juntos) > 1 and len(juntos[0]) < corto:
        juntos[1] = juntos[0] + juntos[1]; juntos.pop(0)
    planos = juntos
    fnt = letra("Montserrat-VF.ttf", SB["px"], SB["peso"])
    MEDIO = 24                                     # media altura de la línea de subtítulo (40 px)
    my0, my1, mx0, mx1 = (caja_marca[:4] if caja_marca is not None else (0, 0, 0, 0))
    sin_marca, notas, cambios = set(), [], []
    for i, pl in enumerate(planos):
        ts = np.array([cam[f][0] for f in pl])
        o0, o1 = pl[0] / fps, (pl[-1] + 1) / fps
        anchos = [min(fnt.getlength(t), W - 2 * SB["margen_x"]) for a, b, t in lineas if a < o1 and b > o0]
        dets = []
        for e in det:
            if not (ts.min() - 0.06 <= e["t"] <= ts.max() + 0.06):
                continue
            k = int(np.argmin(np.abs(ts - e["t"])))
            if abs(ts[k] - e["t"]) > 0.08:
                continue
            _, x0, y0, aw, ah, _ = cam[pl[k]]
            caras = []
            for c in e["caras"]:
                x, y, w, h = c["b"]
                X0, X1 = (x * SW - x0) / aw * W, ((x + w) * SW - x0) / aw * W
                Y0, Hh = (y * SH - y0) / ah * H, h * SH / ah * H
                if Hh >= 250 and X1 > 0 and X0 < W:
                    caras.append((X0, X1, Y0, Hh))
            dets.append(caras)
        if not dets or not any(dets):
            continue
        tw = max(anchos) if anchos else 0

        def pisa(y, c, a0, a1, pad, tw=tw):
            X0, X1, Y0, Hh = c
            return (X1 > W / 2 - tw / 2 - pad and X0 < W / 2 + tw / 2 + pad and
                    y + MEDIO + pad > Y0 + a0 * Hh and y - MEDIO - pad < Y0 + a1 * Hh)

        def fraccion(prueba, dets=dets):
            return sum(1 for cs in dets if any(prueba(c) for c in cs)) / len(dets)
        choca_sub = tw > 0 and fraccion(lambda c: pisa(ysub, c, 0.0, 0.85, 0)) >= 0.3
        choca_marca = caja_marca is not None and fraccion(
            lambda c: c[1] > mx0 and c[0] < mx1 and my1 > c[2] and my0 < c[2] + c[3]) >= 0.3
        if not (choca_sub or choca_marca):
            continue

        def costo(y, fraccion=fraccion, pisa=pisa, choca_marca=choca_marca):
            malo = fraccion(lambda c: pisa(y, c, -0.35, 1.1, 16))
            sobre_marca = not choca_marca and caja_marca is not None and y + MEDIO + 10 > my0 and y - MEDIO - 10 < my1
            return (malo > 0.05, sobre_marca, malo, abs(y - ysub))
        cambios.append(dict(i=i, pl=pl, sub=choca_sub, marca=choca_marca, costo=costo, o=(o0, o1), tw=tw))
    # planos seguidos con choque: UNA altura para todo el grupo (la más libre para todos, pesada por duración), así el
    # subtítulo cambia de altura una sola vez, en el corte donde empieza el grupo, y vuelve en el corte donde termina
    grupos = []
    for c in cambios:
        if grupos and c["i"] == grupos[-1][-1]["i"] + 1:
            grupos[-1].append(c)
        else:
            grupos.append([c])
    alturas = range(300, 1521, 10)
    for g in grupos:
        con_texto = [c for c in g if c["tw"] > 0]
        mover = any(c["sub"] for c in g) and con_texto
        y_nuevo = ysub
        if mover:
            n_tot = sum(len(c["pl"]) for c in con_texto)

            def costo_g(y, con_texto=con_texto, n_tot=n_tot):
                ks = [c["costo"](y) for c in con_texto]
                malo = sum(len(c["pl"]) * k[2] for c, k in zip(con_texto, ks)) / n_tot
                tapa_marca = sum(len(c["pl"]) for c, k in zip(con_texto, ks) if k[1]) / n_tot
                return (malo > 0.05, tapa_marca > 0, malo, abs(y - ysub))
            y_nuevo = min(alturas, key=costo_g)
        for c in g:
            if mover:
                if c["costo"](y_nuevo)[1]:     # el lugar libre es el de la marca: la marca se esconde en ese plano
                    c["marca"] = True
                for f in c["pl"]:
                    cam[f] = cam[f][:5] + (y_nuevo,)
            if c["marca"]:
                sin_marca.update(c["pl"])
            notas.append(f"cara bajo {'el subtítulo' if c['sub'] else ''}{' y ' if c['sub'] and c['marca'] else ''}"
                         f"{'la marca' if c['marca'] else ''}: plano {c['o'][0]:6.2f}-{c['o'][1]:6.2f} s  "
                         f"subtítulo y {y_nuevo}{'  sin marca' if c['marca'] else ''}")
            print("caras: " + notas[-1], flush=True)
    return cam, sin_marca, notas


def camino_vlog(subs, det, fps, SW, SH, fuente, lineas=None, caja_marca=None):
    """S.camino con dos cambios para un vlog grabado con el celular en la mano (Leandro, 26/10/26: "saltos de
    imágenes y de subtítulos"). La cámara que se mueve o gira da "cortes de cámara" de a ráfagas (uno cada 1-3
    cuadros): cada uno era un plano nuevo con otro encuadre y otra altura de subtítulo.
    1. Solo cuenta un corte de cámara suelto (sin otro a menos de 0,5 s) y a más de 1 s del anterior: el corte real
       de su editor. En una ráfaga la cámara se mueve: el recorte la sigue suave dentro del mismo plano.
    2. El subtítulo va a una sola altura en todo el clip (la más baja que pedían los planos con cara: nunca tapa la boca).
    3. Cada corte real se corre al cuadro exacto de la fuente (corte_exacto).
    5. Excepción a la altura única: el plano donde una cara cae bajo el subtítulo o la marca (caras_vs_textos).
    Devuelve (cam, registro, cuadros sin marca)."""
    det_caras = det
    cortes = sorted(e["t"] for e in det if e.get("corte"))
    reales, ultimo = set(), -9.0
    for i, c in enumerate(cortes):
        suelto = (i == 0 or c - cortes[i - 1] > 0.5) and (i == len(cortes) - 1 or cortes[i + 1] - c > 0.5)
        if suelto and c - ultimo >= 1.0:
            reales.add(c); ultimo = c
    det = [dict(e, corte=False) if e.get("corte") else e for e in det]
    exactos = [corte_exacto(fuente, c) for c in sorted(reales)]
    for c in exactos:                     # 3. el plano nuevo arranca en el cuadro exacto del corte
        det.append(dict(t=c, caras=[], corte=True))
    det.sort(key=lambda e: e["t"])
    print(f"cámara en mano: {len(cortes)} cortes de cámara detectados, {len(reales)} reales", flush=True)
    cam, registro = S.camino(subs, det, fps, SW, SH)
    ysub = max(v[5] for v in cam.values())
    cam = {f: v[:5] + (ysub,) for f, v in cam.items()}
    # 4. un cambio de plano por pausa o por quien habla, a menos de 0,35 s antes de un corte de la fuente que no
    #    quedó como real, hacía doble salto (20,2 y 20,3 s en el clip 1): el plano cambia recién con el corte.
    fs = sorted(cam)
    for b in fs[1:]:
        if b - 1 not in cam:
            continue
        salto = abs(cam[b][1] - cam[b - 1][1]) > 24 or cam[b][3] != cam[b - 1][3]
        if not salto or any(abs(cam[b][0] - c) < 0.1 for c in exactos):
            continue
        t = corte_exacto(fuente, cam[b][0] + 0.2, 0.12)   # corte entre dos tomas de la misma cocina: ~0,17
        if t == cam[b][0] + 0.2 or t < cam[b][0] + 0.03:
            continue
        fc = next((f for f in range(b, b + round(0.4 * fps)) if f in cam and cam[f][0] >= t), None)
        if fc is None or any(cam[f][0] - cam[f - 1][0] > 1.5 / fps for f in range(b + 1, fc + 1)):
            continue                      # el tramo hasta el corte tiene que seguir en la misma toma
        for f in range(b, fc):
            cam[f] = (cam[f][0],) + cam[b - 1][1:5] + (ysub,)
        print(f"cámara en mano: el plano de {b / fps:.2f} s pasa al corte de la fuente en {fc / fps:.2f} s", flush=True)
    registro = [r.rsplit("subtítulo y", 1)[0] + f"subtítulo y {ysub}" for r in registro]
    sin_marca = set()
    if lineas is not None:                # 5. cara bajo el subtítulo o la marca: cambia solo ese plano
        cam, sin_marca, notas = caras_vs_textos(cam, det_caras, fps, SW, SH, exactos, lineas, caja_marca, ysub)
        registro += notas
    return cam, registro, sin_marca


# ---------------------------------------------------------------- render (el de simple.py con lo de arriba)
def render(spec, clip, salida):
    fuente = spec["fuente"]
    if B.info(fuente)["hdr"]:
        raise SystemExit("la fuente es HDR: pasarla a SDR antes")
    fps, fps_s, SW, SH = FR.fps_fuente(fuente)
    partes = [x.strip() for x in arg("--hook").split("|")]
    l1, l2 = (partes[0], partes[1]) if len(partes) > 1 else ("", partes[0])
    color = arg("--color", MAGENTA_DEF)
    rosa = arg("--rosa", ROSA_DEF)
    marca = arg("--marca", "Creadora|")
    if "|" not in marca:
        marca += "|"
    textos = (arg("--placa-texto") or "Mirá el video completo|en mi canal").split("|")
    subs, total, W_, sup = FR.plan(spec, clip)
    nombre = arg("--nombre") or f"{clip['n']:02d} - {re.sub(r'[/:?*<>|]', '', clip['titulo'])[:70]}"
    trabajo = salida / "_trabajo" / f"{clip['n']:02d}"; trabajo.mkdir(parents=True, exist_ok=True)
    if "--con-muletillas" not in sys.argv:
        subs, total = S.sacar_muletillas(subs, W_, fuente, trabajo)
    subs, total = S.sanear_cortes(subs, W_, fuente, trabajo, fps)
    if "--solo-cortes-previo" in sys.argv:
        raise SystemExit(f"cortes sanos ({len(subs)} tramos, {total:.1f} s): se puede renderizar")

    # 4. congelado: se parte el tramo en el valle después del remate y se agrega el hueco
    cong = None
    # 27/10/26: Leandro: el congelado en blanco y negro "queda horrible". Apagado; solo con --congelado.
    if arg("--remate") and "--congelado" in sys.argv:
        # --remate-t: punto de la fuente a mano, cuando Whisper estira la última palabra (risas, 26/10/26)
        tf = float(arg("--remate-t")) if arg("--remate-t") else punto_congelado(W_, subs, fuente, arg("--remate"))
        if tf is not None:
            nf = max(1, round(float(arg("--remate-dur", 0.7)) * fps))
            subs, t_cong = partir_para_congelar(subs, tf, nf / fps, W_)
            total += nf / fps
            f0c = round(t_cong * fps)
            cong = (f0c, nf)
            print(f"congelado: fuente {tf:.3f} -> salida {t_cong:.2f} s, {nf} cuadros", flush=True)
    out = salida / f"{nombre}.mp4"
    print(f"clip {clip['n']:02d}: {len(subs)} tramos, {total:.1f} s, fuente {SW}x{SH} a {fps:.3f} cps", flush=True)

    musica, medida = None, None
    if "--sin-musica" not in sys.argv:
        tema = arg("--musica") or sys.exit("Falta --musica <tema|auto> (o --sin-musica)")
        temas = S.elegir_tema(arg("--mood", S.EST["musica"]["mood_defecto"]), total + PL["dur_s"], out)[:4] \
            if tema == "auto" else [tema]
        for tema in temas:
            motivo = MU.chequear(tema, out)
            # --repetir-musica: la tanda de un mismo video usa el tema aprobado (Mica, 27/10/26). Vale solo si todos
            # los usos anteriores del tema son de la misma carpeta de salida (la misma tanda); si no, frena igual.
            if motivo and "ya se usó" in motivo and "--repetir-musica" in sys.argv and all(
                    Path(u["ruta"]).parent == out.parent.resolve() for u in MU.usadas() if u["tema"] == MU.tema_id(tema)):
                print(f"música: {tema} ya se usó en esta misma tanda (--repetir-musica): sigue", flush=True)
                motivo = None
            if motivo:
                raise SystemExit(f"música: {motivo}")
            desde = float(arg("--desde")) if arg("--desde") else MU.tramo_parejo(tema, total + PL["dur_s"])[0]
            print(f"música {tema} desde {desde:.0f} s", flush=True)
            musica = (MU.ruta(tema), desde)
            wav, medida = FR.audio(subs, total, fuente, musica, trabajo)
            print(MU.texto_medida(medida), flush=True)
            if not medida["ok"]:
                wav, medida = S.bajar_musica(trabajo, medida)
            if medida["ok"]:
                break
    else:
        FR.audio(subs, total, fuente, None, trabajo)
    if cong:
        callar_musica(trabajo, cong[0] / fps, (cong[0] + cong[1]) / fps)
    nvoz = round(total * fps)
    placa_s = 0.0 if "--sin-placa" in sys.argv else PL["dur_s"]
    nplaca = round(placa_s * fps); nfr = nvoz + nplaca
    wav, medida = S.mezcla_final(trabajo, subs, total, nfr / fps, musica, medida)

    # correcciones del spec y, encima, las del clip (las del clip solo tocan este clip)
    lineas = FR.tiempos_subs(subs, W_, {**spec.get("correcciones", {}), **clip.get("correcciones", {})}, sup)
    if cong:      # ninguna línea cruza el congelado: la que estaba queda fija encima del cuadro congelado
        tc0, tc1 = cong[0] / fps, (cong[0] + cong[1]) / fps
        for ln in lineas:
            if ln[0] < tc0 < ln[1] and ln[1] <= tc1 + 0.4:
                ln[1] = tc1
            # --remate-sub (27/10/26, clip 06 de Mica): la línea del remate que termina justo antes del congelado
            # (hasta 0,3 s: el remate termina en la palabra y el congelado va en el silencio de después) también queda
            # fija encima. Sin el flag, igual que antes.
            elif "--remate-sub" in sys.argv and ln[0] < tc0 and tc0 - 0.3 <= ln[1] <= tc0:
                ln[1] = tc1
    rosas = lineas_rosa(lineas, (arg("--rosa-dice") or "").split(";"))
    (trabajo / "subtitulos.txt").write_text("\n".join(f"{a:6.2f} {b:6.2f}  {'[rosa] ' if i in rosas else ''}{t}"
                                                     for i, (a, b, t) in enumerate(lineas)))

    # 5. número gigante
    num = None
    if arg("--numero"):
        # --numero-busca: cómo lo dice Whisper cuando no es el número escrito ("Diez de diez" para "10/10", 27/10/26)
        ks = buscar_frase(W_, subs, arg("--numero-busca") or arg("--numero"))
        if ks:
            t_n = a_salida(subs, W_[ks[0]]["s0"])
            if t_n is not None:
                num = (round((t_n - 0.04) * fps), round(float(arg("--numero-dur", 1.3)) * fps), arg("--numero"))
                sumar_sfx(wav, "whoosh_aire.mp3", t_n + 0.02, 0.22, desde=0.35, fade_in=0.05)
                print(f"número «{num[2]}» en {t_n:.2f} s ({num[1]} cuadros)", flush=True)
        if not num:
            print(f"AVISO número: no encuentro «{arg('--numero')}» en el clip", flush=True)
    if cong:
        sumar_sfx(wav, "impacto_whoosh.mp3", cong[0] / fps + 0.02, S.EST["musica"]["golpe"] * 0.9, desde=0.42)
    niv = trabajo / "mezcla_-14.wav"
    B.nivelar(wav, niv)

    hook_s = float(arg("--hook-dur", TI["dur_s"]))
    titulo, medidas_t = S.capa_titulo(l1, l2, color)
    capa_t = FR.recortar(np.array(titulo))
    capa_m = FR.recortar(np.array(S.capa_marca(marca, MA["alfa"], MA["y"])))
    cam, registro, sin_marca = camino_vlog(subs, FR.detectar(subs, fuente, trabajo), fps, SW, SH, fuente, lineas, capa_m)
    (trabajo / "camara.txt").write_text("\n".join(registro) + "\n")
    cache_sub = {}

    def sub_de(t, y, c):
        if (t, y, c) not in cache_sub:
            cache_sub[(t, y, c)] = FR.recortar(np.array(capa_sub(t, y, c)))
        return cache_sub[(t, y, c)]

    def poner_subs(lien, t, ysub):
        if t >= sub_desde:
            for i, (a, b, txt) in enumerate(lineas):
                if a <= t < b:
                    S.pegar(lien, sub_de(txt, ysub, rgb(rosa) if i in rosas else (255, 255, 255)),
                            alfa=min(1.0, (t - a) * fps / 2 + 0.5))

    json.dump({"estilo": "vlog chisme", "hook": [l1, l2], "hook_s": hook_s, "titulo_px": medidas_t, "color": color,
               "rosa": rosa, "marca": marca, "musica": musica and Path(musica[0]).stem, "dur": total,
               "placa_s": placa_s, "congelado": cong and [cong[0] / fps, cong[1] / fps],
               "numero": num and [num[0] / fps, num[1] / fps, num[2]], "lineas_rosa": sorted(rosas)},
              open(trabajo / "datos.json", "w"), ensure_ascii=False, indent=1)
    mini = Image.open(Path(arg("--miniatura")).expanduser()).convert("RGB").resize(PL["mini"], Image.LANCZOS)
    mini.save(trabajo / "miniatura.png")

    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", fps_s, "-i", "-", "-i", str(niv), "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", *B.ETIQ,
                            "-bsf:v", B.VUI,
                            "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
                            str(out)], stdin=subprocess.PIPE)
    fh = round(hook_s * fps); fade = TI["fade_cuadros"]; sub_desde = hook_s - SB["antes_fin_titulo_s"]
    hechos, limpio, ult = 0, None, None
    mascaras = trabajo / "mascaras"
    for s in subs:
        o, n1 = round(s["out0"] * fps), min(round(s["out1"] * fps), nvoz)
        # el congelado va antes de este tramo; si el clip termina en el congelado, este tramo tiene 0 cuadros y
        # el congelado igual se escribe (antes se salteaba y la placa no tenía fondo, clip 10 Mica 27/10/26)
        if cong and o == cong[0] + cong[1] and ult is not None and (n1 > o or s is subs[-1]):
            base, ysub_c, _, marca_c = ult
            for k in range(cong[1]):
                f = cong[0] + k
                lien = blanco_y_negro(base, k, cong[1])
                if k < 2:
                    lien = S.destello(lien, (255, 255, 255), 0.55 if k == 0 else 0.25)
                poner_subs(lien, f / fps, ysub_c)
                if marca_c:
                    S.pegar(lien, capa_m)
                enc.stdin.write(lien.tobytes()); hechos += 1
        if n1 <= o:
            continue
        x = s["src0"] + (o / fps - s["out0"])
        x = (round(x * fps) - 0.5) / fps if x > 0.5 / fps else 0.0
        dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{x:.5f}", "-i", fuente, "-frames:v",
                                str(n1 - o), "-vf", f"setpts=PTS-STARTPTS,fps={fps_s},tpad=stop_mode=clone:stop=3,"
                                + LOOK_V, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
        tam = SW * SH * 3

        def leidos(dec=dec, s=s, o=o, n1=n1):
            for f in range(o, n1):
                buf = dec.stdout.read(tam)
                if len(buf) < tam:
                    raise SystemExit(f"clip {clip['n']}: el tramo de {s['src0']:.2f} se quedó sin cuadros en {f}")
                yield np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)
        for f, src in zip(range(o, n1), sin_destellos(leidos(), n1 - o)):
            _, x0, y0, aw, ah, ysub = cam[f]
            rec = src[int(y0):int(y0 + ah), int(x0):int(x0 + aw)]
            lien = np.ascontiguousarray(cv2.resize(rec, (W, H), interpolation=cv2.INTER_AREA if ah > H else cv2.INTER_LANCZOS4))
            if f >= nvoz - 3:
                limpio = lien.copy()
            # el más nítido del último 1,5 s (el último venía movido, 26/10/26). --remate-ventana <s> (27/10/26, clip 06):
            # ventana más corta cuando en ese 1,5 s cambia la pose o la toma (el congelado salía de otro plano: salto)
            if cong and cong[0] - round(float(arg("--remate-ventana", 1.5)) * fps) <= f < cong[0]:
                nit = cv2.Laplacian(cv2.cvtColor(lien, cv2.COLOR_RGB2GRAY), cv2.CV_64F).var()
                if ult is None or nit > ult[2]:
                    ult = (lien.copy(), ysub, nit, f not in sin_marca)
            t = f / fps
            if num and num[0] <= f < num[0] + num[1]:
                k, n = f - num[0], num[1]
                ent, sal_ = min(1.0, (k + 1) / 5), min(1.0, (n - k) / 5)
                esc = 1.0 + 0.18 * (1 - ent) ** 2 + 0.02 * k / n           # entra grande y asienta, deriva leve
                capa = capa_numero(num[2], color, CAM["cara_y"] * H - 40, esc, min(ent, sal_))
                lien = numero_detras(lien, capa, mascara_persona(lien, mascaras, f))
            poner_subs(lien, t, ysub)
            if f < fh:
                S.pegar(lien, capa_t, alfa=min(1.0, (fh - f) / fade))
            if f not in sin_marca:          # cara bajo la marca en este plano (caras_vs_textos)
                S.pegar(lien, capa_m)
            if f >= nvoz - 2 and nplaca:                   # destello magenta al salir de la voz
                lien = S.destello(lien, rgb(color), 0.35 if f == nvoz - 2 else 0.55)
            enc.stdin.write(lien.tobytes()); hechos += 1
        dec.stdout.close(); dec.wait()
    if nplaca:
        if limpio is None and ult is not None:          # terminó en el congelado: fondo de la placa = el cuadro congelado
            limpio = ult[0]
        placa = capa_placa(limpio, mini, marca, rosa, textos)
        Image.fromarray(placa).save(trabajo / "placa.png")
        for k in range(nplaca):
            cuadro = S.destello(placa, (255, 255, 255), 0.8 if k == 0 else 0.4) if k < 2 else placa
            enc.stdin.write(np.ascontiguousarray(cuadro).tobytes()); hechos += 1
    enc.stdin.close(); enc.wait()
    print(f"listo {out.name}: {hechos} cuadros ({nfr} esperados)", flush=True)
    _, malos = FR.controlar_cortes(subs, W_, out, trabajo, fuente)
    if cong:      # la unión del congelado no es un corte: el tramo sigue donde estaba (mismo punto de la fuente)
        tc = (cong[0] + cong[1]) / fps
        antes = len(malos)
        malos = [m for m in malos if abs(float(m.split(" s ")[0]) - tc) > 0.15]
        if len(malos) < antes:
            print("aviso: el control marcó la vuelta del congelado (es el mismo punto de la fuente): mirarla", flush=True)
    cel = salida / "para ver en el celular" / f"{out.stem} (celular).mp4"
    if not malos:
        cel.parent.mkdir(exist_ok=True)
        B.ff("-i", out, "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "2M", "-maxrate",
             "2.5M", "-bufsize", "4M", "-pix_fmt", "yuv420p", *B.ETIQ, "-bsf:v", B.VUI, "-c:a", "aac", "-b:a", "128k",
             "-movflags", "+faststart", cel)
    ok = S.controlar(out, cel, nfr, fps, medida, malos, hook_s, placa_s, trabajo)
    if malos:
        raise SystemExit(f"clip {clip['n']:02d}: CORTES CON ❌, NO ENTREGAR: {'; '.join(malos)}")
    if not ok:
        raise SystemExit(f"clip {clip['n']:02d}: el control tiene rojos ({trabajo / 'CONTROL.md'}): no se muestra")
    if musica:
        MU.registrar(Path(musica[0]).stem, nombre, "edicion-simple vlog chisme", out, musica[1])
    return out


LOOK_V = "null"


def main():
    if "--hook" not in sys.argv or "--miniatura" not in sys.argv:
        raise SystemExit(__doc__ + "\n(--hook y --miniatura son obligatorios)")
    salida = Path(arg("--salida", ".")).expanduser().resolve(); salida.mkdir(parents=True, exist_ok=True)
    # Un vlog ya viene corregido por su editor: sin el color cálido de podcast (piel rosada y dura) y con el plano
    # abierto, sin agrandar la fuente 1080p de más (se veía blando). Leandro, 26/10/26: "se ve raro".
    # --look-calido y --zoom vuelven a lo de simple.py.
    global LOOK_V
    LOOK_V = S.LOOK if "--look-calido" in sys.argv else "null"
    if "--zoom" not in sys.argv:
        CAM["agrandar_max"] = 1.0
    spec = K.cargar_spec(arg("--spec") or sys.exit("Falta --spec <spec.json> --clip N"))
    clip = next(c for c in spec["clips"] if c["n"] == int(arg("--clip")))
    # "palabras" por clip (27/10/26, clip 03 de Mica): una transcripción propia del clip (ruta relativa al spec) cuando
    # a la común le falta un tramo. Solo cambia el clip que la trae; los demás siguen con la del spec.
    if clip.get("palabras"):
        p = Path(clip["palabras"])
        spec["palabras"] = str(p if p.is_absolute() else (Path(spec["_spec"]).parent / p).resolve())
    ents = [(float(p["entrada"]), float(p["fundido_entra"])) for p in clip["piezas"] if p.get("fundido_entra")]
    if ents:
        instalar_fundido_entra(ents)
    render(spec, clip, salida)


if __name__ == "__main__":
    main()
