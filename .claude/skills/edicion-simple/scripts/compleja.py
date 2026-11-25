#!/usr/bin/env python3
"""Nivel COMPLEJA de Tengo un Plan (pedido de Black, 19/10/26): lo mismo que la Simple (corte, cámara, subtítulo chico
blanco al medio, marca al 50 %, color cálido, música libre, -14 LUFS) más lo que agrega la compleja: algo nuevo cada
~1-2 s. Medido en 3 reels (referencia/compleja.md):
  - acercamientos bruscos en el podcast (plano medio, cerrado, muy cerrado) en el arranque de las frases
  - b-roll a pantalla completa con líneas de tele vieja y el subtítulo en negrita más grande
  - tarjeta: el podcast o un b-roll dentro de un rectángulo de bordes blandos sobre negro, entra con un destello de luz
    (variante película: blanco y negro con perforaciones)
  - pantalla de texto: el cuadro desenfocado y oscuro, la frase (normal + negrita), un trazo de marcador del color del
    clip y una palabra gigante en cursiva que entra de costado
  - fondo: la persona recortada (Vision, local) sobre un fondo del tema, como gancho de arranque
  - sin título de gancho y sin placa: al terminar la voz, la marca sola sobre el último cuadro oscuro
  - un whoosh en cada entrada, pop en la palabra gigante
simple.py no se toca: este script lo importa y reusa sus piezas.

uso:
  PY=~/.local/share/demucs-venv/bin/python; S=~/.claude/skills/edicion-simple/scripts
  $PY $S/compleja.py --spec <spec.json> --clip N --solo-subs --salida <carpeta>       # cortes y subtitulos.txt
  #   con subtitulos.txt se escribe el plan (eventos.json, formato abajo) y se baja el b-roll (broll.py)
  $PY $S/compleja.py --spec <spec.json> --clip N --plan eventos.json --broll <carpeta b-roll> --color "#EF0000" \
      --musica <tema|auto> [--mood calmo] [--marca "Programa|Podcast"] --salida <carpeta>
  (o --archivo <video> en vez de --spec/--clip, como simple.py)

eventos.json (tiempos del clip ya cortado, en s; se arman sobre subtitulos.txt para que entren con la frase):
  {"eventos": [
    {"tipo": "fondo",   "t0": 0, "t1": 2.2, "broll": "12748"},                     # persona recortada sobre b-roll
    {"tipo": "broll",   "t0": 4.5, "t1": 5.7, "broll": "4809", "desde": 1.0, "bn": false},
    {"tipo": "tarjeta", "t0": 7.8, "t1": 9.6},                                     # el podcast en tarjeta
    {"tipo": "tarjeta", "t0": 0, "t1": 1.9, "broll": "241", "pelicula": true},     # b-roll en tarjeta de película
    {"tipo": "texto",   "t0": 13.2, "t1": 14.7, "l1": "¿Por", "negrita": "qué?", "grande": "exigir"},
    {"tipo": "luz",     "t0": 20.0}                                                # destello naranja en un corte
  ]}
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
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import simple as S  # noqa: E402
from simple import (B, CAM, EST, FR, H, K, LOOK, MA, MU, SB, SK, SR, W, arg, capa_marca, capa_sub,  # noqa: E402
                    leer_mono, letra, pegar, rgb)

CO = EST["compleja"]
SFX_TIAGO = Path.home() / ".claude/skills/edicion-tiago/remotion/public/sfx"
RECORTE = Path.home() / ".claude/skills/analizar-edicion/kit/recorte_lote"


# ---------------------------------------------------------------- capas
def capa_sub_broll(txt):
    """Sobre b-roll el subtítulo pasa a negrita y más grande, con sombra más fuerte (Denw 93-96, DeZp 29,7)."""
    c = CO["broll"]
    fnt = letra("Montserrat-VF.ttf", c["sub_px"], c["sub_peso"])
    if fnt.getlength(txt) > W - 2 * SB["margen_x"]:
        fnt = letra("Montserrat-VF.ttf", int(c["sub_px"] * (W - 2 * SB["margen_x"]) / fnt.getlength(txt)), c["sub_peso"])
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.text((W / 2, c["sub_y"]), txt, font=fnt, fill=(255, 255, 255, 255), anchor="mm")
    return S._sombra(S._sombra(capa, 10, 0.9, dy=3), 3, 0.7, dy=1)


def lineas_tele(alto, ancho, paso, alfa):
    """Líneas horizontales de tele vieja (CRT): multiplicador por fila."""
    m = np.ones((alto, 1, 1), np.float32)
    m[::paso] = 1 - alfa
    m[1::paso] = 1 - alfa * 0.5
    return m


def mascara_tarjeta():
    """Rectángulo redondeado con bordes muy blandos (tele vieja), 0..1."""
    c = CO["tarjeta"]
    m = Image.new("L", (c["w"], c["h"]), 0)
    b = c["borde_suave"]
    ImageDraw.Draw(m).rounded_rectangle([b, b, c["w"] - b, c["h"] - b], radius=c["radio"], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(b * 0.6))
    return (np.array(m).astype(np.float32) / 255)[:, :, None]


def perforaciones(img):
    """Variante película: franja negra arriba y abajo con agujeros claros."""
    c = CO["tarjeta"]
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    banda = round(c["h"] * 0.11)
    d.rectangle([0, 0, c["w"], banda], fill=(8, 8, 8)); d.rectangle([0, c["h"] - banda, c["w"], c["h"]], fill=(8, 8, 8))
    aw, ah, paso = round(banda * 0.75), round(banda * 0.5), round(banda * 1.5)
    for x in range(round(paso * 0.6), c["w"] - aw, paso):
        for y in (round((banda - ah) / 2), c["h"] - banda + round((banda - ah) / 2)):
            d.rounded_rectangle([x, y, x + aw, y + ah], radius=ah * 0.25, fill=(225, 225, 215))
    return np.array(im)


def patron_luz(w, h, semilla):
    """Destello de luz (fuga de película): manchas naranjas y blancas desde un costado, 0..1 por canal."""
    rng = np.random.default_rng(semilla)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    lado = rng.choice([0, 1])
    acc = np.zeros((h, w, 3), np.float32)
    for k in range(3):
        cx = (w * (1.05 if lado else -0.05)) + rng.uniform(-0.15, 0.15) * w
        cy = rng.uniform(0.15, 0.85) * h
        r = rng.uniform(0.35, 0.6) * max(w, h)
        g = np.exp(-(((xx - cx) / r) ** 2 + ((yy - cy) / (r * 1.4)) ** 2) * 2.2)
        col = np.array([(255, 120, 30), (255, 190, 90), (255, 245, 230)][k], np.float32) / 255
        acc += g[:, :, None] * col * (1.0 if k < 2 else 0.8)
    return np.clip(acc, 0, 1)


def pantalla(a, luz, u):
    """Mezcla 'pantalla' de la luz sobre la imagen con intensidad u."""
    a = a.astype(np.float32) / 255
    return ((1 - (1 - a) * (1 - luz * u)) * 255).astype(np.uint8)


def capa_texto(ev, color, u_trazo):
    """Pantalla de texto: frase chica (normal + negrita) y trazo de marcador del color del clip que se dibuja (u_trazo
    0..1). La palabra gigante va aparte (entra de costado)."""
    c = CO["texto"]
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    fr = letra("Montserrat-VF.ttf", c["px"], 400); fb = letra("Montserrat-VF.ttf", c["px"], 800)
    l1, l2 = ev.get("l1", ""), ev.get("negrita", "")
    a1 = fr.getlength(l1 + (" " if l1 and l2 else "")); a2 = fb.getlength(l2)
    x = (W - a1 - a2) / 2; y = c["y"]
    # trazo: diagonal desde arriba a la izquierda que apunta a la negrita (Denw 15,9: rojo con brillo)
    x1, y1 = x + a1 + a2 * 0.15, y - c["px"] * 0.55
    x0, y0 = x1 - 210, y1 - 260
    xe, ye = x0 + (x1 - x0) * u_trazo, y0 + (y1 - y0) * u_trazo
    if u_trazo > 0:
        brillo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(brillo).line([(x0, y0), (xe, ye)], fill=rgb(color) + (200,), width=70)
        capa = Image.alpha_composite(capa, brillo.filter(ImageFilter.GaussianBlur(22)))
        d = ImageDraw.Draw(capa)
        d.line([(x0, y0), (xe, ye)], fill=rgb(color) + (255,), width=30)
        d.ellipse([x0 - 15, y0 - 15, x0 + 15, y0 + 15], fill=rgb(color) + (255,))
        d.ellipse([xe - 15, ye - 15, xe + 15, ye + 15], fill=rgb(color) + (255,))
    d.text((x, y), l1 + (" " if l1 and l2 else ""), font=fr, fill=(255, 255, 255, 255), anchor="lm")
    d.text((x + a1, y), l2, font=fb, fill=(255, 255, 255, 255), anchor="lm")
    return S._sombra(capa, 8, 0.7, dy=2)


def capa_grande(palabra):
    """Palabra gigante en cursiva (Poppins Black inclinada), blanca, con sombra. Devuelve RGBA recortada al texto."""
    c = CO["texto"]
    px = c["grande_px_max"]
    while px > 90 and letra("Poppins-Black.ttf", px).getlength(palabra) > c["grande_ancho"]:
        px -= 4
    f = letra("Poppins-Black.ttf", px)
    ancho = int(f.getlength(palabra) + px * 0.6); alto = int(px * 1.6)
    im = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((px * 0.15, alto * 0.5), palabra, font=f, fill=(255, 255, 255, 255), anchor="lm")
    k = 0.2   # cursiva: inclinar
    im = im.transform((ancho + int(alto * k), alto), Image.AFFINE, (1, k, -alto * k, 0, 1, 0), Image.BICUBIC)
    return S._sombra(im, 14, 0.85, dy=5), px


# ---------------------------------------------------------------- b-roll
class Broll:
    """Lee un b-roll en orden, cubriendo w x h (recorte al centro), a los cuadros por segundo del clip."""

    def __init__(self, archivo, desde, n, w, h, fps_s, bn=False):
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps_s},"
              f"eq=saturation={0 if bn else CO['broll']['saturacion']}:contrast={1.12 if bn else 1.0}")
        self.w, self.h = w, h
        self.p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-stream_loop", "-1", "-ss", f"{desde:.3f}",
                                   "-i", str(archivo), "-frames:v", str(n + 2), "-vf", vf, "-pix_fmt", "rgb24",
                                   "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
        self.ult = np.zeros((h, w, 3), np.uint8)

    def cuadro(self):
        buf = self.p.stdout.read(self.w * self.h * 3)
        if len(buf) == self.w * self.h * 3:
            self.ult = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
        return self.ult

    def cerrar(self):
        self.p.stdout.close(); self.p.kill()


# ---------------------------------------------------------------- cámara
def zooms(lineas, eventos, nvoz, fps):
    """Acercamiento por cuadro (1 = el plano de la Simple). Cambia en el arranque de una frase, como mínimo cada
    CO['zoom_min_s'], recorriendo los niveles sin repetir el anterior (medio, cerrado, muy cerrado)."""
    niveles = CO["zoom"]
    orden = [0, 1, 0, 2, 1, 0, 1, 2]
    z = np.ones(nvoz, np.float32)
    ult, k, actual = -9.0, 0, niveles[0]
    marcas = []
    for a, _, _ in lineas:
        if a - ult >= CO["zoom_min_s"]:
            k += 1; actual = niveles[orden[k % len(orden)]]; ult = a
            marcas.append((a, actual))
    for a, nivel in marcas:
        z[int(round(a * fps)):] = nivel
    return z


def recorte_zoom(x0, y0, aw, ah, z):
    """Achica el recorte alrededor de la cara (horizontal al centro, alto en CAM['cara_y'])."""
    if z == 1:
        return x0, y0, aw, ah
    ax, ay = aw / 2, CAM["cara_y"] * ah
    return x0 + ax * (1 - 1 / z), y0 + ay * (1 - 1 / z), aw / z, ah / z


def recorte_tarjeta(x0, y0, aw, ah, SW, SH):
    """Plano abierto apaisado para la tarjeta, centrado en la cara."""
    c = CO["tarjeta"]
    th = min(SH, ah * c["abre"]); tw = th * c["w"] / c["h"]
    if tw > SW:
        tw = SW; th = tw * c["h"] / c["w"]
    cx, cy = x0 + aw / 2, y0 + CAM["cara_y"] * ah
    tx = float(np.clip(cx - tw / 2, 0, SW - tw)); ty = float(np.clip(cy - 0.4 * th, 0, SH - th))
    return tx, ty, tw, th


# ---------------------------------------------------------------- audio
def mezcla(trabajo, subs, total, dur, musica, medida, eventos, fps):
    """Voz + música (objetivo CO['musica_lu'] bajo la voz, dentro del 14-18 de musica.py y del 12-16 de Leandro con
    los efectos) que sigue en la cola y se va; whoosh en cada entrada, pop en la palabra gigante."""
    voz = sf.read(trabajo / "voz_comp.wav")[0]
    n = int(round(dur * SR)); nv = int(total * SR)
    salida = np.zeros(n); salida[:min(len(voz), n)] = voz[:n]
    if musica:
        pista = sf.read(trabajo / "musica.wav")[0][:nv]
        if medida and medida["dif"] is not None:
            d = CO["musica_lu"] - medida["dif"]
            if medida.get("peor10") is not None:      # la voz tiene tramos bajos: que el peor 10 % no baje de 10 LU
                d = max(d, MU.PEOR10_MIN + 0.3 - medida["peor10"])
            d = float(np.clip(d, -4, min(6, MU.RANGO_LU[1] - 0.2 - medida["dif"])))
            pista = pista * 10 ** (-d / 20)
        medida = MU.medir(voz[:len(pista)], pista)
        print(f"música a {CO['musica_lu']} LU: " + MU.texto_medida(medida), flush=True)
        mu = sf.read(trabajo / "musica_eq.wav")[0]
        a, b = int(total * 0.3 * SR), int((total - 2) * SR)
        g = np.sqrt(np.mean(pista[a:b] ** 2)) / (np.sqrt(np.mean(mu[a:b] ** 2)) + 1e-9) if b > a else 0.1
        pista2 = np.zeros(n); pista2[:len(pista)] = pista
        cola = mu[nv:n] * g if len(mu) >= n else np.zeros(n - nv)
        sube = np.ones(n - nv) * 10 ** (3 / 20)
        r = int(0.3 * SR); sube[:r] = np.linspace(1, sube[0], min(r, len(sube)))[:len(sube[:r])]
        f = min(len(sube), int((dur - total) * SR)); sube[-f:] *= np.linspace(1, 0, f) ** 1.5
        pista2[nv:nv + len(cola)] = cola * sube[:len(cola)]
        salida += pista2
    pico_voz = np.abs(voz).max()
    whooshes = [SFX_TIAGO / "whoosh_rapido.mp3", SFX_TIAGO / "whoosh_barrido.mp3", SK / "sfx" / "whoosh_aire.mp3",
                SFX_TIAGO / "brillo_whoosh.mp3"]
    cache = {}

    def poner(archivo, t, nivel, en_pico=True):
        if archivo not in cache:
            x = leer_mono(archivo); cache[archivo] = x / (np.abs(x).max() + 1e-9)
        x = cache[archivo] * pico_voz * nivel
        i = int(t * SR) - (int(np.argmax(np.abs(x))) if en_pico else 0)
        j0, j1 = max(0, i), min(n, i + len(x))
        if j1 > j0:
            salida[j0:j1] += x[j0 - i:j1 - i]
    k = 0
    for ev in eventos:
        if ev["tipo"] in ("broll", "tarjeta", "texto", "fondo"):
            poner(whooshes[k % len(whooshes)], ev["t0"], CO["sfx"]["whoosh"]); k += 1
        if ev["tipo"] == "texto" and ev.get("grande"):
            poner(SFX_TIAGO / "pop_duro.mp3", ev.get("grande_t", ev["t0"] + CO["texto"]["grande_desde_s"]) + CO["texto"]["entra_s"],
                  CO["sfx"]["pop"])
        if ev["tipo"] == "luz":
            poner(SFX_TIAGO / "brillo.mp3", ev["t0"], CO["sfx"]["luz"], en_pico=False)
    poner(SK / "sfx" / "impacto_whoosh.mp3", total + 0.05, CO["sfx"]["cierre"])
    out = trabajo / "mezcla_total.wav"; sf.write(out, salida, SR, subtype="FLOAT")
    return out, medida


# ---------------------------------------------------------------- control
def controlar(out, cel, esperado, medida, malos, cambios_min, trabajo):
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
        pon(cambios_min >= CO["cambios_min_min"], f"algo nuevo cada ~1-2 s (>= {CO['cambios_min_min']}/min)",
            f"{cambios_min:.0f}/min"),
        pon(brillo > 0.04, "final no negro", f"{brillo:.2f}"),
        pon(cel.exists() and cel.stat().st_size < 30e6, "copia liviana < 30 MB",
            f"{cel.stat().st_size / 1e6:.1f} MB" if cel.exists() else "falta"),
    ])
    txt = f"# Control {out.name}\n\n" + "\n".join(filas) + "\n"
    (trabajo / "CONTROL.md").write_text(txt)
    print(txt, flush=True)
    return ok


# ---------------------------------------------------------------- render
def preparar(spec, clip, salida):
    fuente = spec["fuente"]
    if B.info(fuente)["hdr"]:
        raise SystemExit(f"la fuente es HDR: pasarla a SDR antes (python3 {B.__file__} sdr <fuente> <salida.mov>)")
    fps, fps_s, SW, SH = FR.fps_fuente(fuente)
    subs, total, W_, sup = FR.plan(spec, clip)
    trabajo = salida / "_trabajo" / f"{clip['n']:02d}"; trabajo.mkdir(parents=True, exist_ok=True)
    if "--con-muletillas" not in sys.argv:
        subs, total = S.sacar_muletillas(subs, W_, fuente, trabajo)
    subs, total = S.sanear_cortes(subs, W_, fuente, trabajo, fps)
    lineas = FR.tiempos_subs(subs, W_, spec.get("correcciones", {}), sup)
    (trabajo / "subtitulos.txt").write_text("\n".join(f"{a:6.2f} {b:6.2f}  {t}" for a, b, t in lineas))
    return fuente, fps, fps_s, SW, SH, subs, total, W_, trabajo, lineas


def cuadros(subs, fuente, fps, fps_s, SW, SH, nvoz, solo=None):
    """(f, cuadro de la fuente) en orden; con solo=set de cuadros, decodifica solo los tramos que los tocan."""
    for s in subs:
        o, n1 = round(s["out0"] * fps), min(round(s["out1"] * fps), nvoz)
        if n1 <= o or (solo is not None and not any(o <= f < n1 for f in solo)):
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
                raise SystemExit(f"el tramo de {s['src0']:.2f} se quedó sin cuadros en {f} (¿KINGSTON conectado?)")
            yield f, np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)
        dec.stdout.close(); dec.wait()


def plano(src, cam, f, z):
    _, x0, y0, aw, ah, _ = cam[f]
    x0, y0, aw, ah = recorte_zoom(x0, y0, aw, ah, z)
    rec = src[int(y0):int(y0 + ah), int(x0):int(x0 + aw)]
    return np.ascontiguousarray(cv2.resize(rec, (W, H), interpolation=cv2.INTER_AREA if ah > H else cv2.INTER_LANCZOS4))


def render(spec, clip, salida):
    fuente, fps, fps_s, SW, SH, subs, total, W_, trabajo, lineas = preparar(spec, clip, salida)
    if "--solo-subs" in sys.argv:
        raise SystemExit(f"{trabajo / 'subtitulos.txt'}: {len(lineas)} frases, {total:.2f} s. Escribir el plan.")
    eventos = json.load(open(Path(arg("--plan")).expanduser()))["eventos"]
    dir_b = Path(arg("--broll", ".")).expanduser()
    for ev in eventos:
        if ev.get("broll") and not (dir_b / f"{ev['broll']}.mp4").exists():
            raise SystemExit(f"falta el b-roll {ev['broll']} en {dir_b} (python3 broll.py bajar ...)")
        if ev["t0"] >= total:
            raise SystemExit(f"evento {ev} empieza después del final ({total:.2f} s): rehacer el plan")
    color = arg("--color", EST["paleta"][0])
    marca = arg("--marca", MA["defecto"])
    if "|" not in marca:
        marca += "|Podcast"
    nombre = arg("--nombre") or f"{clip['n']:02d} - {re.sub(r'[/:?*<>|]', '', clip['titulo'])[:70]}"
    out = salida / f"{nombre}.mp4"
    print(f"clip {clip['n']:02d}: {len(subs)} tramos, {total:.1f} s, {len(eventos)} eventos", flush=True)

    nvoz = round(total * fps); ncola = round(CO["cola_s"] * fps); nfr = nvoz + ncola
    musica, medida = None, None
    if "--sin-musica" not in sys.argv:
        tema = arg("--musica") or sys.exit("Falta --musica <tema|auto> (o --sin-musica)")
        temas = S.elegir_tema(arg("--mood", EST["musica"]["mood_defecto"]), nfr / fps, out)[:4] if tema == "auto" else [tema]
        for tema in temas:
            motivo = MU.chequear(tema, out)
            if motivo:
                raise SystemExit(f"música: {motivo}")
            desde = float(arg("--desde")) if arg("--desde") else MU.tramo_parejo(tema, nfr / fps)[0]
            musica = (MU.ruta(tema), desde)
            _, medida = FR.audio(subs, total, fuente, musica, trabajo)
            if medida["dif"] is not None:
                break
    else:
        FR.audio(subs, total, fuente, None, trabajo)
    wav, medida = mezcla(trabajo, subs, total, nfr / fps, musica, medida, eventos, fps)
    niv = trabajo / "mezcla_-14.wav"
    B.nivelar(wav, niv)

    # --- qué hay en cada cuadro
    tipo = np.array(["podcast"] * nvoz, dtype=object); ev_de = [None] * nvoz
    for ev in eventos:
        if ev["tipo"] == "luz":
            continue
        a, b = round(ev["t0"] * fps), min(round(ev["t1"] * fps), nvoz)
        tipo[a:b] = ev["tipo"]
        for f in range(a, b):
            ev_de[f] = ev
    z = zooms(lineas, eventos, nvoz, fps)
    cam, registro = S.camino(subs, FR.detectar(subs, fuente, trabajo), fps, SW, SH)
    (trabajo / "camara.txt").write_text("\n".join(registro) + "\n")

    # cambios por minuto: cortes de cámara, cambios de acercamiento y entradas/salidas de eventos
    firma = [(tipo[f], id(ev_de[f]), float(z[f]), round(cam[f][4])) for f in range(nvoz)]
    cambios = sum(1 for f in range(1, nvoz) if firma[f] != firma[f - 1]) + sum(e["tipo"] == "luz" for e in eventos)
    cambios_min = cambios / (total / 60)
    json.dump({"color": color, "marca": marca, "musica": musica and Path(musica[0]).stem, "dur": total,
               "cola_s": CO["cola_s"], "eventos": eventos, "cambios_min": round(cambios_min, 1)},
              open(trabajo / "datos.json", "w"), ensure_ascii=False, indent=1)

    # --- fondo: máscara de la persona con Vision (local) antes del render
    fondo_f = [f for f in range(nvoz) if tipo[f] == "fondo"]
    mascaras = trabajo / "mascaras"
    if fondo_f:
        dcu = trabajo / "cuadros_fondo"; dcu.mkdir(exist_ok=True); mascaras.mkdir(exist_ok=True)
        falta = [f for f in fondo_f if not (mascaras / f"{f:05d}.png").exists()]
        if falta:
            for f, src in cuadros(subs, fuente, fps, fps_s, SW, SH, nvoz, solo=set(falta)):
                if f in falta:
                    Image.fromarray(plano(src, cam, f, z[f])).resize((540, 960)).save(dcu / f"{f:05d}.jpg", quality=92)
            subprocess.run([str(RECORTE), str(dcu), str(mascaras), "preciso"], capture_output=True)

    # --- capas fijas
    capa_m = FR.recortar(np.array(capa_marca(marca, MA["alfa"], MA["y"])))
    capa_mc = FR.recortar(np.array(capa_marca(marca, 1.0, CO["cola_marca_y"])))
    ct = CO["tarjeta"]; mk = mascara_tarjeta()
    tx0, ty0 = (W - ct["w"]) // 2, ct["y"] - ct["h"] // 2
    tele = lineas_tele(H, W, CO["broll"]["lineas_paso"], CO["broll"]["lineas_alfa"])
    tele_t = lineas_tele(ct["h"], ct["w"], CO["broll"]["lineas_paso"], CO["broll"]["lineas_alfa"])
    cache_sub, cache_bsub, cache_txt, cache_big = {}, {}, {}, {}

    def sub_de(t, y):
        if (t, y) not in cache_sub:
            cache_sub[(t, y)] = FR.recortar(np.array(capa_sub(t, y)))
        return cache_sub[(t, y)]

    def bsub_de(t):
        if t not in cache_bsub:
            cache_bsub[t] = FR.recortar(np.array(capa_sub_broll(t)))
        return cache_bsub[t]

    def linea_en(t):
        for a, b, txt in lineas:
            if a <= t < b:
                return a, txt
        return None, None

    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", fps_s, "-i", "-", "-i", str(niv), "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", *B.ETIQ,
                            "-bsf:v", B.VUI, "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest",
                            "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    lectores, fondos_txt, luces = {}, {}, {}
    luz_f = {round(e["t0"] * fps): e for e in eventos if e["tipo"] == "luz"}
    curva_luz = CO["luz_curva"]
    hechos, limpio = 0, None
    for f, src in cuadros(subs, fuente, fps, fps_s, SW, SH, nvoz):
        t = f / fps; ev = ev_de[f]; tp = tipo[f]
        k_ev = (f - round(ev["t0"] * fps)) if ev else 0
        n_ev = (min(round(ev["t1"] * fps), nvoz) - round(ev["t0"] * fps)) if ev else 0
        lec = None
        if ev and ev.get("broll"):
            key = id(ev)
            if key not in lectores:
                for kk in list(lectores):
                    lectores.pop(kk).cerrar()
                if tp == "broll" or tp == "fondo":
                    e = 1 + CO["broll"]["empuje"]
                    lectores[key] = Broll(dir_b / f"{ev['broll']}.mp4", ev.get("desde", 0.0), n_ev,
                                          int(W * e) // 2 * 2, int(H * e) // 2 * 2, fps_s, ev.get("bn", False))
                else:
                    lectores[key] = Broll(dir_b / f"{ev['broll']}.mp4", ev.get("desde", 0.0), n_ev, ct["w"], ct["h"],
                                          fps_s, ev.get("bn", False) or ev.get("pelicula", False))
            lec = lectores[key]

        if tp in ("broll", "fondo"):
            bc = lec.cuadro()
            u = k_ev / max(1, n_ev - 1); e = CO["broll"]["empuje"] * (1 - u)        # empuje lento hacia adentro
            bw, bh = int(W * (1 + e)), int(H * (1 + e))
            ox, oy = (bc.shape[1] - bw) // 2, (bc.shape[0] - bh) // 2
            fondo = cv2.resize(bc[oy:oy + bh, ox:ox + bw], (W, H), interpolation=cv2.INTER_AREA)
            fondo = (fondo.astype(np.float32) * tele)
            if tp == "fondo":
                persona = plano(src, cam, f, z[f])
                mp = mascaras / f"{f:05d}.png"
                if mp.exists():
                    m = cv2.resize(cv2.imread(str(mp), cv2.IMREAD_GRAYSCALE), (W, H)).astype(np.float32) / 255
                    m = cv2.GaussianBlur(m, (0, 0), 2.5)[:, :, None]
                    fondo = fondo * CO["fondo"]["oscuro"]
                    lien = (persona * m + fondo * (1 - m)).astype(np.uint8)
                else:
                    lien = persona
            else:
                lien = np.clip(fondo, 0, 255).astype(np.uint8)
        elif tp == "tarjeta":
            if lec:
                cont = lec.cuadro().copy()
            else:
                _, x0, y0, aw, ah, _ = cam[f]
                rx, ry, rw, rh = recorte_tarjeta(x0, y0, aw, ah, SW, SH)
                cont = cv2.resize(src[int(ry):int(ry + rh), int(rx):int(rx + rw)], (ct["w"], ct["h"]),
                                  interpolation=cv2.INTER_AREA)
            if ev.get("pelicula"):
                g = cv2.cvtColor(cont, cv2.COLOR_RGB2GRAY)
                cont = perforaciones(np.repeat(g[:, :, None], 3, axis=2))
            cont = (cont.astype(np.float32) * tele_t).astype(np.uint8)
            if k_ev < len(curva_luz):                                       # entra con destello de luz
                if id(ev) not in luces:
                    luces[id(ev)] = patron_luz(ct["w"], ct["h"], int(ev["t0"] * 100))
                cont = pantalla(cont, luces[id(ev)], curva_luz[k_ev])
            lien = np.zeros((H, W, 3), np.uint8)
            zona = lien[ty0:ty0 + ct["h"], tx0:tx0 + ct["w"]].astype(np.float32)
            lien[ty0:ty0 + ct["h"], tx0:tx0 + ct["w"]] = (cont * mk + zona * (1 - mk)).astype(np.uint8)
        elif tp == "texto":
            if id(ev) not in fondos_txt:
                base = Image.fromarray(plano(src, cam, f, 1.0)).filter(ImageFilter.GaussianBlur(CO["texto"]["desenfoque"]))
                fondos_txt[id(ev)] = (np.array(base).astype(np.float32) * CO["texto"]["oscuro"]).astype(np.uint8)
            lien = fondos_txt[id(ev)].copy()
            u = min(1.0, k_ev / max(1, round(CO["texto"]["trazo_s"] * fps)))
            clave = (id(ev), round(u, 2))
            if clave not in cache_txt:
                cache_txt[clave] = FR.recortar(np.array(capa_texto(ev, color, u)))
            pegar(lien, cache_txt[clave])
            if ev.get("grande"):
                kg = k_ev - round((ev.get("grande_t", ev["t0"] + CO["texto"]["grande_desde_s"]) - ev["t0"]) * fps)
                if kg >= 0:
                    if id(ev) not in cache_big:
                        cache_big[id(ev)] = capa_grande(ev["grande"])[0]
                    gi = cache_big[id(ev)]
                    ue = min(1.0, kg / max(1, round(CO["texto"]["entra_s"] * fps)))
                    ue = 1 - (1 - ue) ** 3
                    xf = (W - gi.width) / 2; xi = -gi.width
                    x = int(xi + (xf - xi) * ue); y = int(CO["texto"]["grande_y"] - gi.height / 2)
                    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); capa.alpha_composite(gi, (max(x, 0), y),
                                                                                         (max(0, -x), 0))
                    pegar(lien, FR.recortar(np.array(capa)))
        else:
            lien = plano(src, cam, f, z[f])
            if f >= nvoz - 3:
                limpio = lien.copy()

        # subtítulo
        a, txt = linea_en(t)
        if txt and tp != "texto":
            al = min(1.0, (t - a) * fps / 2 + 0.5)
            if tp == "broll":
                pegar(lien, bsub_de(txt), alfa=al)
            elif tp == "tarjeta":
                pegar(lien, sub_de(txt, ct["sub_y"]), alfa=al)
            else:
                ysub = cam[f][5]
                if z[f] > 1:
                    yc = CAM["cara_y"] * H
                    ysub = int(min(SB["y_max"], yc + (ysub - yc) * z[f] ** 0.6))
                pegar(lien, sub_de(txt, ysub), alfa=al)
        if f in luz_f or any(0 < f - g < len(curva_luz) for g in luz_f):     # destello en un corte del podcast
            g = max(g for g in luz_f if g <= f)
            if g not in luces:
                luces[g] = patron_luz(W, H, g)
            lien = pantalla(lien, luces[g], curva_luz[f - g])
        pegar(lien, capa_m)
        if limpio is None and f >= nvoz - 3:
            limpio = lien.copy()
        enc.stdin.write(np.ascontiguousarray(lien).tobytes()); hechos += 1
    for kk in list(lectores):
        lectores.pop(kk).cerrar()
    # cola: el último cuadro oscuro y desenfocado con la marca entera (la referencia corta a negro con la marca; negro
    # puro no: parpadea cuando Reels repite, preferencias.json brillo_final)
    fondo = Image.fromarray(limpio).filter(ImageFilter.GaussianBlur(18))
    fondo = (np.array(fondo).astype(np.float32) * CO["cola_oscuro"]).astype(np.uint8)
    for k in range(ncola):
        c = fondo.copy()
        pegar(c, capa_mc, alfa=min(1.0, (k + 1) / 6))
        enc.stdin.write(np.ascontiguousarray(c).tobytes()); hechos += 1
    enc.stdin.close(); enc.wait()
    print(f"listo {out.name}: {hechos} cuadros ({nfr} esperados), {cambios_min:.0f} cambios/min", flush=True)
    _, malos = FR.controlar_cortes(subs, W_, out, trabajo, fuente)
    cel = salida / "para ver en el celular" / f"{out.stem} (celular).mp4"
    cel.parent.mkdir(exist_ok=True)
    B.ff("-i", out, "-vf", "scale=720:1280", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "2.4M", "-maxrate",
         "3M", "-bufsize", "5M", "-pix_fmt", "yuv420p", *B.ETIQ, "-bsf:v", B.VUI, "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart", cel)
    ok = controlar(out, cel, nfr, medida, malos, cambios_min, trabajo)
    if malos:
        raise SystemExit(f"clip {clip['n']:02d}: CORTES CON ❌, NO ENTREGAR: {'; '.join(malos)}")
    if not ok:
        raise SystemExit(f"clip {clip['n']:02d}: el control tiene rojos ({trabajo / 'CONTROL.md'}): no se muestra")
    if musica:
        MU.registrar(Path(musica[0]).stem, nombre, "edicion-simple compleja", out, musica[1])
    usadas = dir_b / "usadas.txt"
    with open(usadas, "a") as fu, open(SK / "broll_usadas.txt", "a") as fg:
        for ev in eventos:
            if ev.get("broll"):
                fu.write(f"{ev['broll']}\t{nombre}\n"); fg.write(f"{ev['broll']}\t{nombre}\n")
    return out


def main():
    if "--plan" not in sys.argv and "--solo-subs" not in sys.argv:
        raise SystemExit(__doc__)
    salida = Path(arg("--salida", ".")).expanduser().resolve(); salida.mkdir(parents=True, exist_ok=True)
    if arg("--archivo"):
        archivo = Path(arg("--archivo")).expanduser().resolve()
        spec = S.spec_de_archivo(archivo, salida / "_trabajo" / f"{int(arg('--clip', 1)):02d}" / "entrada")
        clip = spec["clips"][0]
        if not arg("--nombre"):
            limpio = re.sub(r"^\d+\s*-\s*", "", archivo.stem)
            sys.argv += ["--nombre", f"{clip['n']:02d} - {limpio[:70]}"]
    else:
        spec = K.cargar_spec(arg("--spec") or sys.exit("Falta --spec <spec.json> --clip N o --archivo <video>"))
        clip = next(c for c in spec["clips"] if c["n"] == int(arg("--clip")))
    render(spec, clip, salida)


if __name__ == "__main__":
    main()
