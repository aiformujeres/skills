#!/usr/bin/env python3
"""Secuencia de Premiere (FCP7 xmeml v4) del video, leída del pipeline de trabajo/ (no toca nada de trabajo/).
~/.local/share/demucs-venv/bin/python armar_xml.py
  -> premiere/<SECUENCIA>.xml, .srt y premiere/capas/ (fotos ya recortadas y ubicadas, PNG del tamaño del cuadro)
Necesita tmp/video.mp4 mezclado (comun.SALIDA), tmp/voz_mezcla.wav y tmp/musica_mezcla.wav (mezcla.py).
Después: empaquetar.py (copia medios, completa con la persona recortada, subtítulos PNG y audio procesado, LEEME, zip).
V1 crudo de cámara cortado en las piezas (cuadro a cuadro igual que linea.cuadro_camara) · A1 VOZ con los mismos
cortes y DESFASE (enlazada a V1) · V2+ fotos (PNG con alfa) y clips (Movimiento + Recortar) · V arriba y A3: el mp4 final
apagado de referencia · A2 música desde MUSICA_DESDE con el nivel de la mezcla."""
import json, re, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
import numpy as np
from PIL import Image

import comun as K
from imagenes import nombre as _nombre
import linea as L          # noqa: E402
import render as R         # noqa: E402
sys.path.insert(0, str(Path.home() / "Claude-bases/musica-sin-copyright"))
import musica as M         # noqa: E402

AQUI = K.AQUI
RAIZ = K.PROYECTO
T = AQUI
NOMBRE = K.SECUENCIA
XML = K.PREMIERE / f"{NOMBRE}.xml"
SRT = K.PREMIERE / f"{NOMBRE}.srt"
CAPAS = K.PREMIERE / "capas"
CRUDO = K.CRUDO.resolve()
VOZ = K.VOZ.resolve()
FINAL = K.SALIDA
TEMA = M.ruta(K.MUSICA).resolve()
MUSICA_DESDE = K.MUSICA_DESDE
DESFASE = K.DESFASE
W, H, FPS, N = K.W, K.H, K.FPS, L.N
TPS = 254016000000                     # ticks de Premiere por segundo
TPF = TPS * K.C.FPS_DEN // K.C.FPS_NUM  # por cuadro (8475667200 a 29,97)
RATE, TIMEBASE = K.rate_xml()


def fr(t):
    return int(round(t * FPS))


def probe(p, campo, stream="v:0"):
    return subprocess.run(["ffprobe", "-v", "error", "-select_streams", stream, "-show_entries", campo, "-of",
                           "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip().split(",")[0]


def dur_f(p):
    return int(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                     str(p)], capture_output=True, text=True).stdout) * FPS)


def lufs(p):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(p), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])




# ---------------------------------------------------------------- V1 / A1: piezas
def piezas():
    out = []
    for i, (t0, a, b) in enumerate(L.PIEZAS):
        s = L.CORTES[i]
        e = L.CORTES[i + 1] if i + 1 < len(L.CORTES) else N
        off = int(round((a - t0) * FPS))       # cuadro de cámara = cuadro de salida + off (como linea.cuadro_camara)
        out.append({"s": s, "e": e, "in": s + off, "out": e + off, "t0": t0, "a": a, "b": b})
    # control: el mapa cuadro a cuadro es el mismo que usó render.py
    for p in out:
        for n in range(p["s"], p["e"]):
            assert n - p["s"] + p["in"] == L.cuadro_camara(n), (n, p)
    return out


# ---------------------------------------------------------------- fotos y clips
def entradas():
    es = sorted(R.ENTRADAS, key=lambda e: e["a"])
    out = []
    for k, e in enumerate(es):
        # mismo lugar: la nueva reemplaza a la vieja (render.visibles)
        fin = min([e["b"], N] + [x["a"] for x in es[k + 1:] if x["lugar"] == e["lugar"] and x["a"] > e["a"]])
        if fin > e["a"]:
            out.append(dict(e, b=fin))
    # pistas: cada una arriba de las que se ven al mismo tiempo y entraron antes (orden de dibujo de render.componer)
    for k, e in enumerate(out):
        pisadas = [x["pista"] for x in out[:k] if x["a"] < e["b"] and e["a"] < x["b"]]
        e["pista"] = max(pisadas, default=1) + 1
    return out


def capa_png(e, k):
    x0, y0, x1, y1 = e["caja"]
    lienzo = np.zeros((H, W, 4), np.uint8)
    lienzo[y0:y1, x0:x1, :3] = R.foto(e["img"], x1 - x0, y1 - y0)
    lienzo[y0:y1, x0:x1, 3] = 255
    # la caja va en el nombre: si cambia la posición, es otro archivo (Premiere no relee un archivo ya visto)
    p = CAPAS / f"{k:03d} {e['a'] / FPS:05.2f}s {e['lugar']} x{x0}y{y0}w{x1 - x0}h{y1 - y0} {Path(_nombre(e['img'])).stem[:40]}.png"
    if not p.exists():
        Image.fromarray(lienzo).save(p, optimize=False, compress_level=3)
    return p


def movimiento_clip(e):
    """Clip 960x540 llevado a su caja como render.recorte(fy=0.5): escala que cubre + Recortar lo que sobra.
    Centro (FCP7, como lo lee Premiere): (0,0) el centro del cuadro; horiz Y vert en unidades de MEDIO ANCHO (W/2 px),
    vert negativo = arriba. En 1080x1920: horiz=(x-540)/540, vert=(y-960)/540 (el borde de arriba es vert -1,78).
    Escala en % del tamaño propio del clip; Recortar en % del clip."""
    x0, y0, x1, y1 = e["caja"]
    w, h = x1 - x0, y1 - y0
    cw, ch = 960, 540
    s = max(w / cw, h / ch)
    sw, sh = cw * s, ch * s
    lr = (sw - w) / 2 / sw * 100
    tb = (sh - h) / 2 / sh * 100
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    motion = ("<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory>"
              "<effecttype>motion</effecttype><mediatype>video</mediatype>"
              f"<parameter><parameterid>scale</parameterid><name>Scale</name><valuemin>0</valuemin><valuemax>1000</valuemax>"
              f"<value>{s * 100:.3f}</value></parameter>"
              "<parameter><parameterid>rotation</parameterid><name>Rotation</name><valuemin>-8640</valuemin>"
              "<valuemax>8640</valuemax><value>0</value></parameter>"
              f"<parameter><parameterid>center</parameterid><name>Center</name><value><horiz>{(cx - W / 2) / (W / 2):.5f}</horiz>"
              f"<vert>{(cy - H / 2) / (W / 2):.5f}</vert></value></parameter>"
              "<parameter><parameterid>centerOffset</parameterid><name>Anchor Point</name><value><horiz>0</horiz>"
              "<vert>0</vert></value></parameter></effect></filter>")
    crop = ("<filter><effect><name>Crop</name><effectid>crop</effectid><effectcategory>motion</effectcategory>"
            "<effecttype>motion</effecttype><mediatype>video</mediatype>"
            + "".join(f"<parameter><parameterid>{k}</parameterid><name>{k}</name><valuemin>0</valuemin>"
                      f"<valuemax>100</valuemax><value>{v:.3f}</value></parameter>"
                      for k, v in (("left", lr), ("right", lr), ("top", tb), ("bottom", tb)))
            + "</effect></filter>")
    return motion + (crop if max(lr, tb) > 0.05 else ""), dict(escala=s * 100, centro_px=(cx, cy), recorte=(lr, tb))


# ---------------------------------------------------------------- XML
class Archivos:
    def __init__(self):
        self.ids = {}

    def el(self, p, video=True, audio=0, w=W, h=H, dur=None, tc=None):
        p = Path(p)
        if p in self.ids:
            return f'<file id="{self.ids[p]}"/>'
        fid = f"file-{len(self.ids) + 1}"
        self.ids[p] = fid
        med = ""
        if video:
            med += (f"<video><samplecharacteristics>{RATE}<width>{w}</width><height>{h}</height>"
                    "<anamorphic>FALSE</anamorphic><pixelaspectratio>square</pixelaspectratio>"
                    "<fielddominance>none</fielddominance></samplecharacteristics></video>")
        if audio:
            med += ("<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics>"
                    f"<channelcount>{audio}</channelcount></audio>")
        t = ""
        if tc:
            t = (f"<timecode>{RATE}<string>{tc}</string><frame>{tc_frame(tc)}</frame>"
                 "<displayformat>NDF</displayformat></timecode>")
        return (f'<file id="{fid}"><name>{escape(p.name)}</name><pathurl>file://localhost{quote(str(p))}</pathurl>'
                f"{RATE}<duration>{dur if dur is not None else dur_f(p)}</duration>{t}<media>{med}</media></file>")


def tc_frame(tc):
    h, m, s, f = map(int, tc.split(":"))
    return ((h * 60 + m) * 60 + s) * TIMEBASE + f


def nivel(db):
    g = 10 ** (db / 20)
    return ("<filter><effect><name>Audio Levels</name><effectid>audiolevels</effectid>"
            "<effectcategory>audiolevels</effectcategory><effecttype>audiolevels</effecttype><mediatype>audio</mediatype>"
            "<parameter><parameterid>level</parameterid><name>Level</name><valuemin>0</valuemin><valuemax>3.98109</valuemax>"
            f"<value>{g:.5f}</value></parameter></effect></filter>")


def clip(cid, nombre, s, e, i, o, file_el, extra="", enabled=True, links="", audio=False, canales=2):
    # sin pproTicksIn/Out: con esas marcas (y premiereTrackType, numOutputChannels, outputchannelindex) Premiere arma la
    # secuencia SIN pistas de audio (08/10/26). El audio entra cortado a cuadro.
    t = ""
    attr = f' premiereChannelType="{"stereo" if canales == 2 else "mono"}"' if audio else ""
    src = "<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>" if audio else ""
    return (f'<clipitem id="{cid}"{attr}><name>{escape(nombre)}</name><enabled>{"TRUE" if enabled else "FALSE"}</enabled>'
            f"<duration>{o - i}</duration>{RATE}<start>{s}</start><end>{e}</end><in>{i}</in><out>{o}</out>{t}"
            f"{file_el}{src}{extra}{links}</clipitem>")


def link(cid, tipo, pista, idx):
    return (f"<link><linkclipref>{cid}</linkclipref><mediatype>{tipo}</mediatype><trackindex>{pista}</trackindex>"
            f"<clipindex>{idx}</clipindex></link>")


def pista_v(items, enabled=True):
    return f"<track><enabled>{'TRUE' if enabled else 'FALSE'}</enabled><locked>FALSE</locked>{''.join(items)}</track>"


def pista_a(items, enabled=True):
    # FCP7 puro: sin premiereTrackType ni outputchannelindex (Premiere descarta el audio si están)
    return f"<track><enabled>{'TRUE' if enabled else 'FALSE'}</enabled><locked>FALSE</locked>{''.join(items)}</track>"


def main():
    CAPAS.mkdir(parents=True, exist_ok=True)
    assert FINAL.exists(), f"falta el mp4 final {FINAL} (mezcla.py)"
    P = piezas()
    E = entradas()
    A = Archivos()
    tc_crudo = probe(CRUDO, "stream_tags=timecode", "d:0") or None

    # niveles: los de la mezcla final (voz comprimida y música con ducking), medidos contra las fuentes crudas
    tmp = Path(tempfile.mkdtemp(prefix="premiere_xml_"))
    rec = tmp / "a1.wav"
    corte_voz(P, rec, ticks=False)
    db_voz = lufs(T / "tmp/voz_mezcla.wav") - lufs(rec)
    seg = tmp / "musica.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(MUSICA_DESDE), "-t", f"{N / FPS:.3f}", "-i",
                    str(TEMA), "-c:a", "pcm_f32le", str(seg)], check=True)
    db_mus = lufs(T / "tmp/musica_mezcla.wav") - lufs(seg)

    # V1 + A1, enlazadas
    v1, a1 = [], []
    for k, p in enumerate(P):
        vid, aid = f"v1-{k + 1}", f"a1-{k + 1}"
        lk = link(vid, "video", 1, k + 1) + link(aid, "audio", 1, k + 1)
        v1.append(clip(vid, CRUDO.name, p["s"], p["e"], p["in"], p["out"],
                       A.el(CRUDO, True, 2, W, H, tc=tc_crudo), links=lk))
        seg_in = p["in"] / FPS + DESFASE                        # m4a = cámara + DESFASE
        a1.append(clip(aid, VOZ.name, p["s"], p["e"], int(round(seg_in * FPS)), int(round(seg_in * FPS)) + p["e"] - p["s"],
                       A.el(VOZ, False, 2), extra=nivel(db_voz), links=lk, audio=True))

    # V2+: fotos y clips
    npistas = max(e["pista"] for e in E)
    pistas = {n: [] for n in range(2, npistas + 1)}
    notas_clips = []
    for k, e in enumerate(E):
        cid = f"v{e['pista']}-{k + 1}"
        if e["img"].startswith("c:"):
            p = (T / _nombre(e["img"])).resolve()
            largo = dur_f(p)
            o = min(e["b"] - e["a"], largo)
            fx, info = movimiento_clip(e)
            pistas[e["pista"]].append(clip(cid, p.name, e["a"], e["a"] + o, 0, o, A.el(p, True, 0, 960, 540, largo), extra=fx))
            notas_clips.append((e, info, o < e["b"] - e["a"]))
        else:
            p = capa_png(e, k)
            d = e["b"] - e["a"]
            pistas[e["pista"]].append(clip(cid, p.name, e["a"], e["b"], 0, d, A.el(p, True, 0, W, H, d)))
    # referencia: el mp4 final, apagado, en la pista de más arriba y en A3
    ref_v = clip("vref", FINAL.name, 0, N, 0, N, A.el(FINAL, True, 2, W, H), enabled=False)
    ref_a = clip("aref", FINAL.name, 0, N, 0, N, A.el(FINAL), enabled=False, audio=True)
    # A2: música desde el segundo 8 (cortada a cuadro), nivel de la mezcla
    mi = int(round(MUSICA_DESDE * FPS))
    a2 = clip("a2-1", TEMA.name, 0, N, mi, mi + N, A.el(TEMA, False, 2), extra=nivel(db_mus), audio=True)

    # capas de una versión anterior del plan: fuera
    usadas = {Path(x) for x in A.ids}
    for f in CAPAS.glob("*.png"):
        if f not in usadas:
            f.unlink()
    video = pista_v(v1) + "".join(pista_v(pistas[n]) for n in sorted(pistas)) + pista_v([ref_v], enabled=True)
    audio = pista_a(a1) + pista_a([a2]) + pista_a([ref_a])
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4">'
           f'<sequence id="secuencia-1"><name>{escape(NOMBRE)}</name><duration>{N}</duration>{RATE}'
           f"<timecode>{RATE}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode>"
           "<media><video><format><samplecharacteristics>"
           f"{RATE}<width>{W}</width><height>{H}</height><anamorphic>FALSE</anamorphic><pixelaspectratio>square"
           "</pixelaspectratio><fielddominance>none</fielddominance><colordepth>24</colordepth></samplecharacteristics>"
           f"</format>{video}</video><audio><format><samplecharacteristics>"
           "<depth>16</depth><samplerate>48000</samplerate></samplecharacteristics></format>"
           f"{audio}</audio></media></sequence></xmeml>\n")
    XML.write_text(xml, encoding="utf-8")

    # subtítulos
    def ts(n):
        ms = int(round(n / FPS * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    SRT.write_text("".join(f"{k + 1}\n{ts(b['a'])} --> {ts(b['b'])}\n{b['texto']}\n\n" for k, b in enumerate(R.SUBS)),
                   encoding="utf-8")

    resumen = {"piezas": len(P), "cuadros": N, "segundos": round(N / FPS, 3), "fotos_png": sum(1 for e in E if not e["img"].startswith("c:")),
               "clips": len(notas_clips), "pistas_video_fotos": npistas - 1, "db_voz": round(db_voz, 2),
               "db_musica": round(db_mus, 2), "subtitulos": len(R.SUBS), "tc_crudo": tc_crudo,
               "clips_cortos": [(round(e["a"] / FPS, 2), e["img"]) for e, _, c in notas_clips if c],
               "clips_detalle": [(round(e["a"] / FPS, 2), e["lugar"], e["img"], round(i["escala"], 1), i["centro_px"],
                                  tuple(round(x, 1) for x in i["recorte"])) for e, i, _ in notas_clips],
               "tmp": str(tmp), "arriba": [(round(e["a"] / FPS, 2), e["lugar"]) for e in E if e["lugar"] in R.ARRIBA]}
    print(json.dumps(resumen, ensure_ascii=False, indent=1))


def corte_voz(P, dest, ticks=True):
    """A1 armado como lo leería Premiere (cada trozo de voz.m4a en su lugar), mono 48 kHz, para medir y validar."""
    SR = 48000
    x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(VOZ), "-ac", "1", "-ar", str(SR),
                                      "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    out = np.zeros(int(N / FPS * SR) + SR, np.float32)
    for p in P:
        seg_in = p["in"] / FPS + DESFASE if ticks else int(round((p["in"] / FPS + DESFASE) * FPS)) / FPS
        n = int(round((p["e"] - p["s"]) / FPS * SR))
        i0, d0 = int(round(seg_in * SR)), int(round(p["s"] / FPS * SR))
        out[d0:d0 + n] = x[i0:i0 + n]
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "pcm_f32le", str(dest)], input=out[:int(N / FPS * SR)].tobytes(), check=True)


if __name__ == "__main__":
    main()
