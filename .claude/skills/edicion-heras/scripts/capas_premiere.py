#!/usr/bin/env python3
"""Exporta la edicion como proyecto de Premiere (XML de Final Cut 7, que Premiere importa) con todo en pistas.

uso: python capas_premiere.py <carpeta_salida>
Deja en <carpeta_salida>:
  proyecto.xml           File > Import en Premiere
  subtitulos.srt         para crear subtitulos editables (Captions) si se prefiere
  media/                 hablante.mp4, intro.mp4, una capa .mov con transparencia por grafico, subtitulos.mov,
                         voz.wav, musica A y B por seccion, un .wav por efecto
Pistas: V1 hablante (cortado en las piezas) + entrada IA, V2.. graficos y palabras gigantes, arriba subtitulos.
        A1 voz (+ sonido de la entrada), A2 musica A, A3 musica B (apagada), A4.. efectos.
"""
from __future__ import annotations

import json, os, subprocess, sys
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

import numpy as np
import soundfile as sf
from PIL import Image

import heras as Hh

S = Hh.S
FPS, W, H, SR = Hh.FPS, Hh.W, Hh.H, Hh.SR
INTRO_F = int(round(getattr(Hh.S, "INTRO_S", 1.2) * Hh.FPS))   # entrada con IA (spec.INTRO_S; 0 si no hay)
NOMBRE_SECUENCIA = os.environ.get("SECUENCIA", "Anuncio agencia - edicion Heras")
# EDITABLE=1 (29/09/26, tanda de 10 videos): no fabrica como .mov lo que editable_premiere.py arma como pieza nativa
# (pildoras, titulos, lista, duelo, imagenes, palabras gigantes, subtitulos) ni el audio (va por stems_premiere.py y
# efectos_premiere.py). El XML queda con V1 hablante + los .mov que siguen siendo video, y capas.json dice cuantas
# pistas ocupan, para que las piezas arranquen justo arriba.
EDITABLE = bool(os.environ.get("EDITABLE"))
TIPOS_SUELTOS = ("pildoras", "titulo", "checklist", "duelo", "imagen", "foto")   # los mismos de editable_premiere.py


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def premult(lienzo):
    """Premiere lee el alfa de estas capas como premultiplicado: multiplicar el color por el alfa."""
    a = np.asarray(lienzo).astype(np.float32)
    a[..., :3] *= a[..., 3:4] / 255.0
    return a.astype(np.uint8).tobytes()


def enc_qtrle(ruta):
    return subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb",
                             str(ruta)], stdin=subprocess.PIPE)


def carriles(items):
    """Asigna pistas sin superposicion: items = [(ini_f, fin_f, ...)]; devuelve lista de indices de pista."""
    fines, out = [], []
    for it in items:
        for k, f in enumerate(fines):
            if it[0] >= f:
                fines[k] = it[1]; out.append(k); break
        else:
            fines.append(it[1]); out.append(len(fines) - 1)
    return out


def main(dest):
    dest = Path(dest); med = dest / "media"; med.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MUSICA", "A")
    ctx = Hh.preparar()
    Hh.MODO_CAPAS = True
    lin, pz, subs, modos = ctx["lin"], ctx["pz"], ctx["subs"], ctx["modos"]
    eventos, gigantes, ocultar = ctx["eventos"], ctx["gigantes"], ctx["ocultar_sub"]
    n_out = int(lin.dur * FPS)
    clips_v, clips_a = [], []   # (pista_nombre, archivo, inicio_f, dur_f, in_f)

    # ---------------- V1: hablante (camara, recuadro y fondo), sin graficos ni subtitulos
    hab = med / "hablante.mp4"
    if not hab.exists():
        necesarios = [int(round(lin.crudo(i / FPS) * FPS)) for i in range(n_out)]
        enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "16",
                                "-pix_fmt", "yuv420p", str(hab)], stdin=subprocess.PIPE)
        dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(ctx["crudo"]), "-vf", Hh.GIRO,
                                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        tam = Hh.SRC_W * Hh.SRC_H * 3; idx, actual = -1, None
        for i in range(n_out):
            while idx < necesarios[i]:
                buf = dec.stdout.read(tam)
                if len(buf) < tam: break
                idx += 1
                if idx == necesarios[i]:
                    actual = Image.frombuffer("RGB", (Hh.SRC_W, Hh.SRC_H), buf, "raw", "RGB", 0, 1)
            lienzo = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            Hh.dibujar_hablante(lienzo, actual, i / FPS, modos)
            enc.stdin.write(lienzo.convert("RGB").tobytes())
        dec.kill(); enc.stdin.close(); enc.wait()
        print("hablante listo", flush=True)
    if INTRO_F:
        intro = med / "intro_ia.mp4"
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(Hh.TMP / "intro_v.mp4"), "-c", "copy", str(intro)])
        clips_v.append(("V1", intro, 0, INTRO_F, 0))
    if os.environ.get("LIVIANO"):
        clips_v.append(("V1", hab, INTRO_F, n_out, 0))
    else:
        for (a, b), o in zip(pz, lin.o):
            f0 = int(round(o * FPS)); f1 = int(round((o + b - a) * FPS))
            clips_v.append(("V1", hab, INTRO_F + f0, f1 - f0, f0))

    # ---------------- graficos y palabras gigantes: una capa .mov con transparencia cada uno
    capas = []
    for j, ev in enumerate(eventos):
        if EDITABLE and ev["tipo"] in TIPOS_SUELTOS:
            continue
        fin = min(ev.get("fin", lin.dur), lin.dur)
        capas.append((ev["ini"], fin, f"{j:02d}_{ev['tipo']}", ("ev", ev)))
    for j, g in enumerate(gigantes if not EDITABLE else []):
        nombre = "".join(c for c in g["grande"].lower() if c.isalnum())[:14]
        capas.append((g["ini"], min(g["fin"], lin.dur), f"g{j:02d}_{nombre}", ("gig", g)))
    capas.sort(key=lambda c: c[0])
    # 29/09: con EDITABLE las fotos a pantalla completa van en V2 (piezas de editable_premiere.py) y los .mov arriba:
    # si no, la foto (pieza, pista alta) tapaba el contador (.mov, pista baja) que tenia que ir encima
    desp = 1 if EDITABLE and any(ev["tipo"] == "foto" and ev.get("modo") == "completa" for ev in eventos) else 0
    pistas = carriles([(int(c[0] * FPS), int(c[1] * FPS)) for c in capas])
    if os.environ.get("LIVIANO"):
        for pista in sorted(set(pistas)):
            ruta = med / f"graficos_pista_{pista + 1}.mov"
            mias = [c for c, p_ in zip(capas, pistas) if p_ == pista]
            if not ruta.exists():
                enc = enc_qtrle(ruta)
                for i in range(n_out):
                    ts = i / FPS
                    lienzo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    _, _, _, modo, k = Hh.estado_camara(ts, modos)
                    for t0, t1, _, (tipo, obj) in mias:
                        if t0 <= ts < t1:
                            if tipo == "ev": Hh.DIBUJAR[obj["tipo"]](lienzo, obj, ts)
                            else: Hh.dibujar_gigante(lienzo, obj, ts, modo)
                    enc.stdin.write(premult(lienzo))
                enc.stdin.close(); enc.wait()
            clips_v.append((f"V{2 + desp + pista}", ruta, INTRO_F, n_out, 0))
        capas_iter = []
    else:
        capas_iter = list(zip(capas, pistas))
    for (t0, t1, nombre, (tipo, obj)), pista in capas_iter:
        f0, f1 = int(t0 * FPS), max(int(t0 * FPS) + 1, int(t1 * FPS))
        ruta = med / f"grafico_{nombre}.mov"
        if not ruta.exists():
            enc = enc_qtrle(ruta)
            for i in range(f0, f1):
                ts = i / FPS
                lienzo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                _, _, _, modo, k = Hh.estado_camara(ts, modos)
                if tipo == "ev":
                    Hh.DIBUJAR[obj["tipo"]](lienzo, obj, ts)
                else:
                    Hh.dibujar_gigante(lienzo, obj, ts, modo)
                enc.stdin.write(premult(lienzo))
            enc.stdin.close(); enc.wait()
        clips_v.append((f"V{2 + desp + pista}", ruta, INTRO_F + f0, f1 - f0, 0))
    n_graf = max(pistas) + 1 if pistas else 0
    print(f"{len(capas)} capas de graficos en {n_graf} pistas", flush=True)

    # ---------------- subtitulos: una capa con transparencia + .srt
    if EDITABLE:
        (dest / "capas.json").write_text(json.dumps({"pistas_mov": n_graf + desp, "pista_fotos": 1 if desp else None,
                                                      "capas": [c[2] for c in capas]}))
        escribir_xml(dest / "proyecto.xml", clips_v, [], INTRO_F + n_out)
        print("listo (editable)", dest)
        return
    ruta_sub = med / "subtitulos.mov"
    if not ruta_sub.exists():
        enc = enc_qtrle(ruta_sub)
        for i in range(n_out):
            ts = i / FPS
            lienzo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            _, _, _, modo, k = Hh.estado_camara(ts, modos)
            g_act = [g for g in gigantes if g["ini"] <= ts < g["fin"]]
            tapa = any((modo != "cara") or ts >= g["t_grande"] for g in g_act) or any(a <= ts < b for a, b in ocultar)
            if not tapa:
                for s_ in subs:
                    if s_["ini"] <= ts < s_["fin"]:
                        Hh.dibujar_sub(lienzo, s_["txt"], modo, k); break
            enc.stdin.write(premult(lienzo))
        enc.stdin.close(); enc.wait()
    clips_v.append((f"V{2 + n_graf}", ruta_sub, INTRO_F, n_out, 0))

    def tc(t):
        t += INTRO_F / FPS
        h, r = divmod(t, 3600); m, r = divmod(r, 60); s_ = int(r); ms = int(round((r - s_) * 1000))
        return f"{int(h):02d}:{int(m):02d}:{s_:02d},{min(ms, 999):03d}"
    with open(dest / "subtitulos.srt", "w") as f:
        for n, s_ in enumerate(subs, 1):
            f.write(f"{n}\n{tc(s_['ini'])} --> {tc(s_['fin'])}\n{s_['txt']}\n\n")

    # ---------------- audio: voz, musica A y B por seccion, efectos
    voz, _ = sf.read(Hh.TMP / "voz.wav", dtype="float32")
    ganancia = {}
    stems_por = {}
    for version in ("A", "B"):
        os.environ["MUSICA"] = version
        plan_v = S.plan(ctx["at"], ctx["fin_bloque"], lin.dur)
        st = {}
        mix = Hh.mezclar(voz, lin, plan_v["sonido"], lin.dur, stems=st)
        ganancia[version] = 10 ** ((-14.0 - Hh.lufs_de(mix)) / 20)
        stems_por[version] = st
    g = ganancia["A"]
    sf.write(med / "voz.wav", np.clip(voz * g, -1, 1), SR)
    clips_a.append(("A1", med / "voz.wav", INTRO_F, int(len(voz) / SR * FPS), 0))
    if INTRO_F:
        intro_a = med / "intro_ia_sonido.wav"
        run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(Hh.TMP / "intro_a.wav"), str(intro_a)])
        clips_a.append(("A1", intro_a, 0, INTRO_F, 0))
    for version, pista in (("A", "A2"), ("B", "A3")):
        for k, (t0, seg, archivo) in enumerate(stems_por[version]["musica"]):
            r = med / f"musica_{version}_{k + 1}.wav"
            sf.write(r, np.clip(seg * ganancia[version], -1, 1), SR)
            clips_a.append((pista, r, INTRO_F + int(t0 * FPS), max(1, int(len(seg) / SR * FPS)), 0))
    efx = stems_por["A"]["efectos"]
    items = [(INTRO_F + int(t0 * FPS), INTRO_F + int(t0 * FPS) + max(1, int(len(x) / SR * FPS))) for t0, x, _ in efx]
    pist = carriles(items)
    for k, ((t0, x, nombre), p) in enumerate(zip(efx, pist)):
        r = med / f"efecto_{k:02d}_{nombre}.wav"
        sf.write(r, np.clip(x * g, -1, 1), SR)
        clips_a.append((f"A{4 + p}", r, items[k][0], items[k][1] - items[k][0], 0))

    if os.environ.get("LIVIANO"):
        for f in med.glob("efecto_*.wav"): f.unlink()
        for f in med.glob("musica_*.wav"): f.unlink()
        clips_a = []
    escribir_xml(dest / "proyecto.xml", clips_v, clips_a, INTRO_F + n_out)
    print("listo", dest)


# ============================================================ XML (Final Cut Pro 7 / xmeml v4)
def rate():
    return "<rate><timebase>30</timebase><ntsc>FALSE</ntsc></rate>"


def escribir_xml(ruta, clips_v, clips_a, dur_total):
    ids, n = {}, [0]

    def file_el(path, es_video, dur_f, alpha=False):
        path = Path(path)
        if path in ids:
            return f'<file id="{ids[path]}"/>'
        n[0] += 1; fid = f"file-{n[0]}"; ids[path] = fid
        url = "file://localhost" + quote(str(path.resolve()))
        if es_video:
            media = (f"<media><video><samplecharacteristics>{rate()}<width>{W}</width><height>{H}</height>"
                     f"<pixelaspectratio>square</pixelaspectratio></samplecharacteristics></video>"
                     + "</media>")
        else:
            media = ("<media><audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate>"
                     "</samplecharacteristics><channelcount>2</channelcount></audio></media>")
        return (f'<file id="{fid}"><name>{escape(path.name)}</name><pathurl>{url}</pathurl>{rate()}'
                f"<duration>{dur_f}</duration>{media}</file>")

    def dur_archivo(path, es_video):
        r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                capture_output=True, text=True)
        return int(round(float(r.stdout.strip()) * FPS))

    durs = {}
    def dur_de(p, v):
        if p not in durs: durs[p] = dur_archivo(p, v)
        return durs[p]

    def pistas(clips, es_video):
        por = {}
        for c in clips: por.setdefault(c[0], []).append(c)
        orden = sorted(por, key=lambda k: int(k[1:]))
        if es_video and orden:
            orden = [f"V{i}" for i in range(1, int(orden[-1][1:]) + 1)]
        out = []
        cid = [0]
        for nombre in orden:
            items = []
            for _, path, ini, dur, in_f in sorted(por.get(nombre, []), key=lambda c: c[2]):
                cid[0] += 1
                alpha = path.suffix == ".mov"
                items.append(
                    f'<clipitem id="{"v" if es_video else "a"}clip-{cid[0]}"><name>{escape(Path(path).name)}</name>'
                    f"<enabled>TRUE</enabled><duration>{dur_de(path, es_video)}</duration>{rate()}"
                    f"<start>{ini}</start><end>{ini + dur}</end><in>{in_f}</in><out>{in_f + dur}</out>"
                    + (f"<alphatype>straight</alphatype>" if (es_video and alpha) else "")
                    + file_el(path, es_video, dur_de(path, es_video), alpha)
                    + ("" if es_video else "<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>")
                    + "</clipitem>")
            habil = "FALSE" if (not es_video and nombre == "A3") else "TRUE"
            attr = "" if es_video else ' premiereTrackType="Stereo"'
            out.append(f"<track{attr}><enabled>{habil}</enabled><locked>FALSE</locked>{''.join(items)}</track>")
        return "".join(out)

    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4">'
           '<sequence id="sequence-1"><name>' + escape(NOMBRE_SECUENCIA) + '</name>'
           f"<duration>{dur_total}</duration>{rate()}"
           "<timecode><rate><timebase>30</timebase><ntsc>FALSE</ntsc></rate><string>00:00:00:00</string>"
           "<frame>0</frame><displayformat>NDF</displayformat></timecode>"
           "<media><video><format><samplecharacteristics>"
           f"{rate()}<width>{W}</width><height>{H}</height><pixelaspectratio>square</pixelaspectratio>"
           "<fielddominance>none</fielddominance></samplecharacteristics></format>"
           + pistas(clips_v, True) +
           "</video><audio><numOutputChannels>2</numOutputChannels><format><samplecharacteristics>"
           "<depth>16</depth><samplerate>48000</samplerate></samplecharacteristics></format>"
           + pistas(clips_a, False) +
           "</audio></media></sequence></xmeml>\n")
    Path(ruta).write_text(xml, encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
