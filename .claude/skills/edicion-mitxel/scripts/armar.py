#!/usr/bin/env python3
"""Arma el video estilo Mitxel Gonzalez (De4FxgKubnm) de un proyecto. Sale de armar.py de "Recaída y acción" v4
(31/10/26); todo lo propio del video sale de <proyecto>/plan.json (ráfagas, claves, pico, nombre, versión, entrega).

Pasos: camara.py (si falta tmp/camara.mp4 o con --camara) -> datos.json (subtítulo De4F + ráfagas de
broll/rafagas.json, o marcador gris si todavía no está) -> Remotion (Mitxel.tsx, --concurrency=2, con el regulador)
-> voz a -14,5 LUFS + música (musica/musica.wav) 9 LU abajo, ganancia fija, pico_baja_db en la ráfaga pico ->
limitador -1 dBTP -> entrega en plan.entrega (vacío: <proyecto>/salida) y versión celular (< 25 MB) -> tmp/medidas.json.
uso: ~/.local/share/demucs-venv/bin/python armar.py <proyecto> [--camara] [--still s,s,...] [--sin-render] [--normal]
                                                    [--solo-audio] [--pisar]
     --still: solo esos segundos a control/still_<s>.png (+ hoja de comparación con De4F, pares en plan.comparar)
     --normal: subtítulo blanco liso en vez de fusión "difference"
     --solo-audio: rehace la mezcla sobre tmp/video_mudo.mp4 ya renderizado
     --pisar: deja pisar una entrega que ya existe (si no, corta antes de renderizar)
"""
import json, os, re, shutil, subprocess, sys, unicodedata
from pathlib import Path
import numpy as np

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import plan as PL  # noqa: E402

AQUI = PL.proyecto()
PLN = PL.cargar(AQUI)
E = PLN["_entrega"]
TMP = AQUI / "tmp"
R = AQUI / "remotion"
CTRL = AQUI / "control"
PY = str(Path.home() / ".local/share/demucs-venv/bin/python")
REG = str(Path.home() / "Claude-bases/kit-cortes/regulador.py")
REF = Path.home() / "Claude-bases/2026-10-31 analisis edicion Mitxel Gonzalez/videos/20261024_De4FxgKubnm.mp4"
RAFAGAS_JSON = AQUI / "broll/rafagas.json"
MUSICA = AQUI / "musica/musica.wav"
VERSION = PLN["version"]
NOMBRE = PLN["nombre"]
FPS = 30
CAJA = {"y": 555, "w": 1080, "h": 810}                 # el 4:3 de De4F en el 1080x1920
RAFAGAS = PL.tiempos(PLN)                             # v4: R1 5,91-10,59 · R2 20,02-26,48 · R3 38,38-44,95 · R4 51,09-55,92
VOZ_LUFS = -14.5
MUSICA_LU = 9                                         # De4F: cama 9 LU bajo la voz, sin ducking

# ---- subtítulo (De4F, IMAGEN.md §3). Inter: altura de mayúscula = 0,7275 del cuerpo.
CAP = 0.7275
CHICA_CAP, CLAVE_CAP = 48, 94                          # px de mayúscula en el 1080x1920 (pedido: 46-52 y 90-100; 1,96x)
MAXW = 940                                            # ancho máximo del bloque (87 % del 4:3; De4F 46 % del ancho, con letra 0,75x)
# línea de base: De4F 600-694 de 1080 (IMAGEN.md); medida con medir_sub.py en 4 cuadros: 61-63,5 % del 4:3, centro
# 58-61 %. Acá 63,5 % del 4:3 (y 1069 de 1920): el centro de una clave cae en 57,7 % y el de un bloque solo de chicas en
# 60,5 % del 4:3, a la altura del pecho, igual que De4F. (58-62 % del alto TOTAL sería y 1114-1190: 69-78 % del 4:3,
# más abajo que en De4F; se respeta la posición de De4F, regla de orgánico del PLAN.)
BASE = CAJA["y"] + round(0.635 * CAJA["h"])
SUB = {"base": BASE, "peso_chica": 400, "peso_clave": 700, "color_chica": "#FEFDFF", "color_clave": "#F2F2F0",
       "fusion": "difference", "f_chica": 3, "f_clave": 7, "gris": 0.28, "espacio": 18}   # espacio: Inter 0,26 em de la chica (los span flex no muestran el espacio)
DOBLE = {"opac": [0.72, 0.52, 0.34, 0.17], "modo": "screen"}   # 4 cuadros al volver de cada ráfaga

# palabras clave (~1 cada 1,3-1,4 s): sustantivos y verbos de concepto, pares opuestos (bien/mal). (palabra, segundo)
CLAVES = [(w, float(t)) for w, t in PLN["claves"]]


def sh(c, **k):
    return subprocess.run(c, check=True, capture_output=True, text=True, **k).stdout


def lufs(args):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner"] + args + ["-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])
    return i, tp


def norm(w):
    w = re.sub(r"[.,;:!?¿¡\"“”…]", "", w).lower()
    return unicodedata.normalize("NFC", w)


def titulo(w):
    w = re.sub(r"[.,;:!?¿¡\"“”…]", "", w)
    return w[:1].upper() + w[1:].lower() if w else w


# ---- medidas de texto (solo para decidir cortes y achicar claves largas; el navegador arma la línea)
_fuentes = {}


def ancho(txt, px, clave):
    from PIL import ImageFont
    key = (px, clave)
    if key not in _fuentes:
        f = ImageFont.truetype(str(R / ("public/fuentes/InterItalic.ttf" if clave else "public/fuentes/Inter.ttf")), px)
        f.set_variation_by_axes([32, 700 if clave else 400])
        _fuentes[key] = f
    return _fuentes[key].getlength(txt) * (0.99 if clave else 1.0)


def px_de(cap):
    return round(cap / CAP)


def ancho_bloque(ws):
    chica = px_de(CHICA_CAP)
    esp = ancho(" ", chica, False)
    return sum(ancho(w["txt"], w["px"], w["clave"]) for w in ws) + esp * (len(ws) - 1)


def subs_de(pal, claves, n):
    """bloques de 1-4 palabras; la clave cierra el bloque; corta en puntuación y en pausas; parte las frases largas
    en mitades parejas. Las palabras se revelan en su cuadro; el bloque dura hasta que entra el siguiente."""
    chica, clave_px = px_de(CHICA_CAP), px_de(CLAVE_CAP)
    ws = []
    for i, w in enumerate(pal):
        es = i in claves
        txt = titulo(w["w"])
        px = clave_px
        if es:                                        # las claves muy largas no se agrandan del todo (De4F)
            while ancho(txt, px, True) > MAXW - 40 and px > chica * 1.25:
                px -= 2
        ws.append({"txt": txt, "t": w["t"], "f": w["f"], "clave": es, "px": px if es else chica,
                   "corte": bool(re.search(r"[.,;:!?…]$", w["w"]))})
    frases, cur = [], []
    for i, w in enumerate(ws):
        if cur and w["t"] - ws[i - 1]["f"] > 0.35:
            frases.append(cur); cur = []
        cur.append(w)
        if w["clave"] or w["corte"] or i == len(ws) - 1:
            frases.append(cur); cur = []
    bloques = []
    for fr in frases:
        k = -(-len(fr) // 4)
        while True:
            tam = [len(fr) // k + (1 if j < len(fr) % k else 0) for j in range(k)]
            partes, a = [], 0
            for t in tam:
                partes.append(fr[a:a + t]); a += t
            if all(ancho_bloque(p) <= MAXW for p in partes) or k >= len(fr):
                break
            k += 1
        bloques += partes
    subs = []
    for j, b in enumerate(bloques):
        f0 = round(b[0]["t"] * FPS)
        if j + 1 < len(bloques):
            sig = round(bloques[j + 1][0]["t"] * FPS)
            fin = round((b[-1]["f"] + 0.4) * FPS)
            f1 = sig if bloques[j + 1][0]["t"] - b[-1]["f"] < 0.8 else min(sig, fin)
        else:
            f1 = n
        subs.append({"f0": f0, "f1": max(f1, f0 + 1), "maxpx": max(w["px"] for w in b),
                     "palabras": [{"txt": w["txt"], "f": max(f0, round(w["t"] * FPS)), "clave": w["clave"], "px": w["px"]}
                                  for w in b]})
    return subs


def rafagas_de(pal):
    """ráfagas para Remotion + palabras que ilustran las imágenes (para que sean claves)"""
    raf = json.loads(RAFAGAS_JSON.read_text()) if RAFAGAS_JSON.exists() else None
    pub = R / "public/broll"
    shutil.rmtree(pub, ignore_errors=True); pub.mkdir(parents=True)
    out, extra = [], []
    for rid, (t0, t1) in RAFAGAS.items():
        f0, f1 = round(t0 * FPS), round(t1 * FPS)
        items, f = [], f0
        if raf and raf.get(rid):
            for it in raf[rid]:
                src = AQUI / "broll" / it["archivo"]
                dst = pub / it["archivo"]
                dst.parent.mkdir(parents=True, exist_ok=True)
                if src.exists():
                    os.link(src, dst)                 # enlace duro: Remotion no copia symlinks al bundle (404)
                items.append({"src": f"broll/{it['archivo']}" if src.exists() else None, "f0": f, "d": int(it["cuadros"]),
                              "clave": bool(it.get("clave")), "palabra": it.get("palabra")})
                if it.get("clave") and it.get("palabra"):
                    extra.append((norm(it["palabra"]), f / FPS))
                f += int(it["cuadros"])
        else:                                         # marcador gris de 4 cuadros (para probar sin las imágenes)
            while f < f1:
                items.append({"src": None, "f0": f, "d": min(4, f1 - f), "clave": False, "palabra": None}); f += 4
        out.append({"id": rid, "f0": f0, "f1": f1, "items": items})
    return out, extra, raf is not None


def indices_clave(pal, lista, tol=0.35):
    idx = set()
    for w, t in lista:
        cand = [i for i, p in enumerate(pal) if norm(p["w"]) == w and abs(p["t"] - t) <= tol]
        if cand:
            idx.add(min(cand, key=lambda i: abs(pal[i]["t"] - t)))
        else:
            print(f"  aviso: clave '{w}' en {t:.2f} s no está en palabras.json")
    return idx


def hoja_comparacion(segs):
    """nuestros cuadros al lado de De4F puesto igual (4:3 a 1080x810 centrado en 1080x1920): misma escala"""
    from PIL import Image, ImageDraw, ImageFont
    pares = PLN["comparar"]                           # {"<s nuestro>": <s De4F>}; sin par: 16,35 s de De4F
    tiles = []
    fnt = ImageFont.truetype(str(R / "public/fuentes/Inter.ttf"), 28)
    for s in segs:
        nuestro = Image.open(CTRL / f"still_{s}.png").convert("RGB")
        tr = pares.get(s, 16.35)
        b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{tr}", "-i", str(REF), "-frames:v", "1",
                            "-vf", "scale=1080:810,pad=1080:1920:0:555:black", "-f", "image2pipe", "-vcodec", "png", "-"],
                           capture_output=True).stdout
        import io
        ref = Image.open(io.BytesIO(b)).convert("RGB")
        par = Image.new("RGB", (1080, 1920 // 2 * 1), "black")
        for j, (im, et) in enumerate([(nuestro, f"Leandro {s} s"), (ref, f"De4F {tr} s")]):
            t = im.resize((540, 960), Image.LANCZOS)
            par.paste(t, (j * 540, 0))
            ImageDraw.Draw(par).text((j * 540 + 12, 10), et, fill=(255, 230, 0), font=fnt)
        tiles.append(par)
    cols = 4
    filas = -(-len(tiles) // cols)
    hoja = Image.new("RGB", (cols * 1080 + (cols - 1) * 12, filas * 960 + (filas - 1) * 12), (60, 60, 60))
    for i, t in enumerate(tiles):
        hoja.paste(t, ((i % cols) * 1092, (i // cols) * 972))
    hoja.save(CTRL / "hoja_comparacion.jpg", quality=88)


def main():
    CTRL.mkdir(exist_ok=True)
    if "--camara" in sys.argv or not (TMP / "camara.mp4").exists():
        subprocess.run([sys.executable, REG, "esperar"], check=False, capture_output=True)
        print(sh([PY, str(SCRIPTS / "camara.py"), str(AQUI)]).strip())
    (R / "public/media").mkdir(parents=True, exist_ok=True)
    (R / "public/media/camara.mp4").unlink(missing_ok=True)
    os.link(TMP / "camara.mp4", R / "public/media/camara.mp4")
    voz = TMP / "voz.wav"
    dur = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(voz)]))
    n = round(dur * FPS)
    pal = json.loads((TMP / "palabras.json").read_text())
    for a, b in zip(pal, pal[1:]):                    # "fue" viene con el mismo arranque que "depresión"
        if b["t"] <= a["t"]:
            b["t"] = min(a["f"], b["f"] - 0.05)
    rafagas, extra, hay_raf = rafagas_de(pal)
    claves = indices_clave(pal, CLAVES) | indices_clave(pal, extra, tol=0.25)
    sub = dict(SUB, fusion="normal" if "--normal" in sys.argv else SUB["fusion"])
    datos = {"fps": FPS, "n": n, "caja": CAJA, "sub": sub, "subs": subs_de(pal, claves, n), "rafagas": rafagas,
             "doble": DOBLE}
    (R / "src/datos.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1))
    nb = len(datos["subs"])
    print(f"{n} cuadros ({n / FPS:.3f} s), {nb} bloques, {len(claves)} claves (1 cada {n / FPS / len(claves):.2f} s), "
          f"ráfagas: {'rafagas.json' if hay_raf else 'MARCADOR GRIS (falta broll/rafagas.json)'}")
    rem = str(R / "node_modules/.bin/remotion")
    bundle = TMP / "bundle"
    if "--still" in sys.argv:
        segs = sys.argv[sys.argv.index("--still") + 1].split(",")
        shutil.rmtree(bundle, ignore_errors=True)
        sh([rem, "bundle", "src/index.ts", f"--out-dir={bundle}", "--log=error"], cwd=R)
        for s in segs:
            sh([rem, "still", str(bundle), "Mitxel", str(CTRL / f"still_{s}.png"), f"--frame={round(float(s) * FPS)}",
                "--log=error"], cwd=R)
        hoja_comparacion(segs)
        print(f"stills y {CTRL / 'hoja_comparacion.jpg'}")
        return
    if "--sin-render" in sys.argv:
        return
    if not MUSICA.exists():
        sys.exit(f"falta {MUSICA}")

    # ---- audio: voz (pasa-altos 70 Hz + compresión suave 2:1) a -14,5 LUFS; música 9 LU abajo, ganancia fija
    vozp = TMP / "voz_proc.wav"
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(voz), "-af",
        "highpass=f=70,acompressor=threshold=-24dB:ratio=2:attack=15:release=250:makeup=2,aresample=48000,pan=stereo|c0=c0|c1=c0",  # en estéreo: medida en mono daba 3 LU de menos
        "-c:a", "pcm_s24le", str(vozp)])
    lv0, _ = lufs(["-i", str(vozp)])
    gv = VOZ_LUFS - lv0
    lm0, _ = lufs(["-i", str(MUSICA)])
    gm = (VOZ_LUFS - MUSICA_LU) - lm0
    pre = TMP / "mezcla_pre.wav"
    R2_BAJA = "volume={}dB:enable='between(t,{},{})'".format(PLN["pico_baja_db"], *RAFAGAS[PLN["pico"]])   # v4: en R2 la música tapaba la voz (3,5 LU)
    fc = (f"[0:a]aresample=48000,volume={gv:.2f}dB,pan=stereo|c0=c0|c1=c0[v];"
          f"[1:a]aresample=48000,volume={gm:.2f}dB,{R2_BAJA},atrim=duration={dur:.4f}[m];"
          f"[v][m]amix=inputs=2:normalize=0:duration=first[x]")
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(vozp), "-i", str(MUSICA), "-filter_complex", fc, "-map", "[x]",
        "-ac", "2", "-c:a", "pcm_s24le", str(pre)])
    lpre, tppre = lufs(["-i", str(pre)])
    ajuste = 0.0 if -15 <= lpre <= -13 else (-14 - lpre)
    mez = TMP / "mezcla.wav"
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(pre), "-af",
        f"volume={ajuste:.2f}dB,alimiter=limit=0.89:attack=3:release=60:level=disabled,aresample=48000",
        "-c:a", "pcm_s24le", str(mez)])
    # pistas sueltas con la misma ganancia, para medir
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(vozp), "-af", f"volume={gv + ajuste:.2f}dB", str(TMP / "voz_sola.wav")])
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(MUSICA), "-af", f"volume={gm + ajuste:.2f}dB,{R2_BAJA},atrim=duration={dur:.4f}",
        str(TMP / "musica_sola.wav")])

    final = E / f"{NOMBRE}.mp4"
    if final.exists() and "--pisar" not in sys.argv:
        sys.exit(f"ya existe {final}: subir la versión en plan.json (nombre y version) o correr con --pisar")
    E.mkdir(parents=True, exist_ok=True)
    # ---- video mudo (Remotion, concurrency 2, con el regulador)
    subprocess.run([sys.executable, REG, "esperar"], check=False, capture_output=True)
    mudo = TMP / "video_mudo.mp4"
    if "--solo-audio" not in sys.argv or not mudo.exists():          # --solo-audio: rehace la mezcla sobre el video ya renderizado
        sh([rem, "render", "src/index.ts", "Mitxel", str(mudo), "--concurrency=2", "--muted", "--log=error", "--crf=16"], cwd=R)
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(mudo), "-i", str(mez), "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-af", "apad", "-t", f"{n / FPS:.4f}", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
        str(final)])
    cel = E / f"{NOMBRE} celular.mp4"
    sh(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(final), "-c:v", "h264_videotoolbox", "-b:v", "2300k",
        "-maxrate", "3200k", "-bufsize", "5000k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", str(cel)])

    # ---- medidas
    m = {}
    m["voz_lufs"], _ = lufs(["-i", str(TMP / "voz_sola.wav")])
    m["musica_lufs"], _ = lufs(["-i", str(TMP / "musica_sola.wav")])
    m["musica_bajo_voz_lu"] = round(m["voz_lufs"] - m["musica_lufs"], 1)
    m["mezcla_lufs"], m["mezcla_pico_dbtp"] = lufs(["-i", str(final)])
    m["celular_lufs"], _ = lufs(["-i", str(cel)])
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-sseof", "-0.1", "-i", str(final), "-update", "1", "-frames:v", "1",
                        "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    g = np.frombuffer(b[-1080 * 1920:], np.uint8)
    m["brillo_ultimo_cuadro"] = round(float(g.mean()) / 255, 3)
    m["brillo_ultimo_cuadro_4x3"] = round(float(g.reshape(1920, 1080)[555:1365].mean()) / 255, 3)
    m["peso_mb"] = round(final.stat().st_size / 1e6, 1)
    m["peso_celular_mb"] = round(cel.stat().st_size / 1e6, 1)
    m["cuadros"] = int(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                           "stream=nb_read_packets", "-of", "csv=p=0", str(final)]).strip().strip(","))
    m["rafagas"] = "rafagas.json" if hay_raf else "marcador gris"
    (TMP / "medidas.json").write_text(json.dumps(m, ensure_ascii=False, indent=1))
    print(f"LISTO {final}\n      {cel}\n{json.dumps(m, ensure_ascii=False)}")


main()
