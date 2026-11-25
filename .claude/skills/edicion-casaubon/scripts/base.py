#!/usr/bin/env python3
"""Paso 3 de edicion-casaubon: el plano de cámara y las palabras del corte.

uso:  ~/.local/share/demucs-venv/bin/python base.py <T> [--sin-palabras]

<T> es la carpeta de trabajo de edicion-heras donde ya corrió `heras.py --solo-audio` (salida/cortes.txt,
tmp/voz.wav, tmp/musica_bus.wav, crudo/crudo.mov, spec.py). Deja en <T>/casaubon/:

  remotion/public/media/camara.mp4   el corte a 1080x1920 y 30 cps, encuadrado como Manuel
  voz.wav, musica_bus.wav            la voz cortada y la música del motor (misma línea de tiempo)
  palabras.json / palabras.txt       cada palabra dicha con su arranque en la salida, numerada (para escribir plan.py)
  encuadre.json                      escala, desplazamiento, dónde queda la cara y los cortes de toma

Encuadre (medido en los 4 reels): la cara ocupa ~0,25 del alto del cuadro y su centro queda en y ~0,30 (576 px).
Con el crudo de Persona (1080x1620, de costado) eso es el crudo a tamaño nativo subido 116 px. Lo que falta abajo se
rellena con el mismo cuadro reflejado, desenfocado y oscurecido: cae debajo de la interfaz del anuncio (y > 1248).

Cada cuadro de salida n sale del mismo mapa que la voz: crudo = a + (n/30 - o) de su pieza + el arranque del audio del
.mov (start_time: el audio suele empezar ~40 ms después que el video). Así la boca va con la voz (memoria
`video-y-voz-del-mismo-mapa`): nada de trim + concat por pieza.
"""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

import cv2
import numpy as np
import soundfile as sf

SK = Path(__file__).resolve().parent
FPS, W, H = 30, 1080, 1920
# base común (19/10/26): otro estilo usa este mismo paso con su encuadre y su carpeta (analizar-edicion/base/LEEME.md):
#   CARA_ALTO=0.22 CARA_Y=0.32 CARPETA=<estilo> $PY base.py <T>     (sin variables, Casaubon como siempre)
import os
CARA_ALTO = float(os.environ.get("CARA_ALTO", 0.25))   # alto de la cara (caja de Haar) / alto del cuadro, mediana de Manuel 0,23-0,26
CARA_Y = float(os.environ.get("CARA_Y", 0.30))         # centro de la cara / alto del cuadro (Manuel 0,27-0,34)
CARPETA = os.environ.get("CARPETA", "casaubon")
ZONA_ABAJO = 1248         # hasta acá tiene que haber imagen real (zona segura de anuncios)


def sh(cmd, **k):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **k).stdout


def probe(p):
    j = json.loads(sh(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(p)]))
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), {})
    n, d = v["r_frame_rate"].split("/")
    return float(n) / float(d), float(a.get("start_time", 0) or 0) - float(v.get("start_time", 0) or 0)


def spec_valor(T, nombre, defecto):
    s = (T / "spec.py").read_text() if (T / "spec.py").exists() else ""
    m = re.search(rf'^{nombre}\s*=\s*(.+?)\s*(#.*)?$', s, re.M)
    if not m:
        return defecto
    try:
        return eval(m.group(1), {})
    except Exception:
        return defecto


def piezas(T):
    P = []
    for l in (T / "salida/cortes.txt").read_text().splitlines():
        m = re.match(r"\s*([\d.]+)\s+crudo\s+([\d.]+)-\s*([\d.]+)", l)
        if m:
            P.append(tuple(float(x) for x in m.groups()))
    tot = float(re.search(r"total\s+([\d.]+)", (T / "salida/cortes.txt").read_text()).group(1))
    return P, tot


def cuadro_crudo(crudo, giro, t):
    out = sh_bytes(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", str(crudo), "-frames:v", "1",
                    "-vf", giro, "-f", "image2pipe", "-vcodec", "png", "-"])
    return cv2.imdecode(np.frombuffer(out, np.uint8), cv2.IMREAD_COLOR)


def sh_bytes(cmd):
    return subprocess.run(cmd, check=True, capture_output=True).stdout


def medir_cara(crudo, giro, P):
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    ts = []
    n = max(3, -(-12 // max(1, len(P))))   # con una o dos piezas (el 15 de ClienteB) 3 cuadros no llegan a 5
    for o, a, b in P:
        ts += list(np.linspace(a + 0.1, b - 0.1, n))
    ts = ts[:: max(1, len(ts) // 36)]
    hs, xs, ys = [], [], []
    for t in ts:
        f = cuadro_crudo(crudo, giro, t)
        if f is None:
            continue
        k = 480 / f.shape[0]
        g = cv2.cvtColor(cv2.resize(f, (round(f.shape[1] * k), 480)), cv2.COLOR_BGR2GRAY)
        r = casc.detectMultiScale(g, 1.1, 5, minSize=(30, 30))
        if len(r):
            x, y, w, h = max(r, key=lambda q: q[2] * q[3])
            hs.append(h / k); xs.append((x + w / 2) / k); ys.append((y + h / 2) / k)
    if len(hs) < 5:
        sys.exit(f"No encontré la cara en el crudo ({len(hs)} de {len(ts)} cuadros). Revisar GIRO en spec.py.")
    return float(np.median(hs)), float(np.median(xs)), float(np.median(ys)), f.shape[1], f.shape[0]


def energia_db(v, sr, paso=0.01):
    m = v.mean(1) if v.ndim > 1 else v
    n = int(paso * sr)
    k = len(m) // n
    r = np.sqrt((m[: k * n].reshape(k, n) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(r)


def _alinear(G, Hs):
    """Empareja las palabras de Groq con las del motor de Heras POR ORDEN (difflib sobre el texto normalizado), no por
    cercanía en el tiempo. Une tokens seguidos de Groq que juntos dan una palabra del motor ("Ben" + "Corde" =
    "Bencorde"). Devuelve, por cada índice de G, el índice de Hs que le corresponde (o None) y los grupos unidos."""
    import difflib
    nn = lambda x: re.sub(r"[^\wáéíóúñü%]", "", x.lower())
    g, h = [nn(w["word"]) for w in G], [nn(w["w"]) for w in Hs]
    par = [None] * len(G)
    unir = []                                   # (i_g_inicio, n_tokens, i_h)
    sm = difflib.SequenceMatcher(a=g, b=h, autojunk=False)
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "equal":
            for k in range(a1 - a0):
                par[a0 + k] = b0 + k
        elif op == "replace":                    # probar uniones de 2-3 tokens de Groq contra una palabra del motor
            ia, ib = a0, b0
            while ia < a1 and ib < b1:
                hecho = False
                for n in (2, 3):
                    if ia + n <= a1 and "".join(g[ia:ia + n]) == h[ib]:
                        unir.append((ia, n, ib)); par[ia] = ib; ia += n; ib += 1; hecho = True
                        break
                if not hecho:
                    if a1 - a0 == b1 - b0:           # mismo largo: emparejar uno a uno (palabra mal escrita)
                        par[ia] = ib
                    ia += 1; ib += 1
    return par, unir


def palabras(C, T=None):
    """Transcribe la voz cortada (Groq, castellano) y corrige cada arranque (memoria
    `texto-a-destiempo-verificar-tiempos`):
    1. Arranca en silencio: se corre al ataque de la energía (Whisper mete la pausa al principio de la palabra).
    2. Cruza un corte de toma: Groq pone la primera palabra de una toma antes del corte (en el 07, 14 de 17 ajustes a
       mano eran esto: "Ben" en 27,06 con el corte en 27,29). Si el motor de Heras la pone después del corte, se corre al
       primer ataque después del corte. Acierta en la mayoría (9 de 17 en el 07, Bencorde incluido); cuando el motor se
       equivoca la palabra queda tarde, nunca antes (en el 06: "a", "100%", "decir"), y por eso va a palabras_revisar.txt.
    3. Groq pega dos palabras ("escribes, editas": "editas" 0,3 s tarde): no se corrige solo (buscar la caída de energía
       adelantaba palabras que estaban bien); queda en palabras_revisar.txt para mirarla con `casaubon.py energia`.
    Después aplica palabras_ajustes.json (correcciones a mano)."""
    # si se volvió a cortar, la transcripción vieja no sirve. No re-paga: palabras.py pasa por la caché por huella
    # del audio (transcripcion_comun, 10/10/26), así que si voz.wav no cambió sale de la caché.
    shutil.rmtree(C / "palabras_groq", ignore_errors=True)
    subprocess.run([sys.executable, str(SK / "palabras.py"), "--groq", str(C / "palabras_groq"), str(C / "voz.wav")],
                   check=True, env={**__import__("os").environ, "IDIOMA": "es"})
    G = json.load(open(C / "palabras_groq/voz.json"))["words"]
    v, sr = sf.read(C / "voz.wav")
    e = energia_db(v, sr)
    umbral = np.percentile(e[e > -90], 50) - 20
    cortes = json.load(open(C / "encuadre.json"))["cortes_toma"]
    hs = (T / "tmp/palabras_salida.json") if T else None
    Hs = json.load(open(hs)) if hs and hs.exists() else []
    par, unir = _alinear(G, Hs) if Hs else ([None] * len(G), [])
    saltar = {ia + k for ia, n, ib in unir for k in range(1, n)}
    texto_unido = {ia: Hs[ib]["w"] for ia, n, ib in unir}

    def ataque_desde(t0, hasta=0.35):
        i = int(t0 / 0.01)
        j = i
        while j < min(len(e), i + int(hasta / 0.01)) and e[j] < umbral:
            j += 1
        return j * 0.01 if j < min(len(e), i + int(hasta / 0.01)) else None

    W_, rev = [], []
    for n, w in enumerate(G):
        if n in saltar:
            continue
        t, motivo = w["start"], ""
        th = Hs[par[n]]["t"] if par[n] is not None else None
        i = int(t / 0.01)
        if i < len(e) and e[i] < umbral:                                  # 1. arranca en silencio
            a = ataque_desde(t)
            if a is not None:
                t, motivo = a, "ataque"
        if th is not None:                                                # 2. cruza un corte de toma
            # solo si en Groq la palabra CRUZA el corte (empieza antes y termina después): las que terminan antes del corte
            # son de la toma anterior aunque el motor las mande después (en el 06: "a", "decir", "100%")
            c = next((c for c in cortes if t < c <= th + 0.03 and w.get("end", t) > c + 0.04), None)
            if c is not None and c - t < 0.6:
                a = ataque_desde(c)
                t, motivo = (a if a is not None else c), "corte"
        # el texto del motor sale de los BLOQUES corregidos ("Bencorde", "Parraguez"): manda sobre lo que oyó Groq
        palabra = texto_unido.get(n) or (Hs[par[n]]["w"] if par[n] is not None else w["word"].strip())
        W_.append({"w": palabra, "t": round(t, 3), "t_groq": round(w["start"], 3),
                   "t_heras": round(th, 3) if th is not None else None, "ajuste": motivo})
    W_ = __import__("casaubon").aplicar_ajustes(C, W_)
    for k, w in enumerate(W_):
        tras_corte = any(0 <= w["t"] - c < 0.35 for c in cortes)
        coincide = w["t_heras"] is not None and abs(w["t_heras"] - w["t"]) <= 0.06
        if (w["t_heras"] is not None and abs(w["t_heras"] - w["t"]) > 0.12 and w["ajuste"] != "a mano") or \
                (tras_corte and w["ajuste"] != "a mano" and not coincide) or w["ajuste"] == "corte":
            rev.append(f"{k:4d}  {w['w']:<16s} groq {w['t']:6.2f}   heras "
                       f"{'  -   ' if w['t_heras'] is None else format(w['t_heras'], '6.2f')}"
                       f"{'   (primera de una toma)' if tras_corte else ''}{'   (movida al corte: verificar)' if w['ajuste'] == 'corte' else ''}")
    movidas = sum(1 for w in W_ if w["ajuste"])
    print(f"{len(W_)} palabras ({movidas} corregidas: ataque, corte de toma o a mano) -> palabras.txt")
    (C / "palabras_revisar.txt").write_text(
        "Palabras a mirar: donde Groq y el motor de Heras difieren más de 0,12 s, y la primera palabra de cada toma.\n"
        "Si una abre una línea de texto: S=~/.claude/skills/edicion-casaubon/scripts; PY=~/.local/share/demucs-venv/bin/python\n"
        "$PY $S/casaubon.py energia \"$T\" t0 t1   y anotar el arranque real (justo después del valle) en\n"
        "casaubon/palabras_ajustes.json; después  $PY $S/casaubon.py ajustes \"$T\". Ante la duda, el tiempo más tarde.\n\n"
        + "\n".join(rev) + "\n")
    print(f"{len(rev)} palabras para revisar -> palabras_revisar.txt")


def main():
    T = Path(sys.argv[1]).expanduser().resolve()
    C = T / CARPETA
    if "--solo-audio" in sys.argv:
        # cambio de música solamente (heras.py --solo-audio con otro MUSICA_EXTRA_DB o MUSICAS): copiar voz y música sin
        # rehacer la cámara ni la transcripción. Si el corte cambió, eso no alcanza.
        enc = json.load(open(C / "encuadre.json"))
        P, tot = piezas(T)
        if [round(o, 3) for o, a, b in P[1:]] != enc["cortes_toma"] or abs(tot - enc["dur"]) > 0.02:
            sys.exit("El corte cambió (cortes.txt distinto): correr base.py entero, no --solo-audio")
        shutil.copy(T / "tmp/voz.wav", C / "voz.wav")
        shutil.copy(T / "tmp/musica_bus.wav", C / "musica_bus.wav")
        print("voz.wav y musica_bus.wav copiados (siguiente: render.sh ... --solo-mezcla)")
        return
    MEDIA = C / "remotion/public/media"
    MEDIA.mkdir(parents=True, exist_ok=True)
    crudo = T / "crudo/crudo.mov"
    giro = spec_valor(T, "GIRO", "transpose=1") or "null"   # mismo valor por defecto que heras.py
    P, tot = piezas(T)
    fps_src, arr = probe(crudo)
    n_crudo = int(sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                      "stream=nb_read_packets", "-of", "csv=p=0", str(crudo)]).strip().split(",")[0] or 0)  # iPhone: "3729,"

    # --- encuadre
    h, cx, cy, sw, shh = medir_cara(crudo, giro, P)
    s = max(CARA_ALTO * H / h, W / sw)                  # cara como Manuel, sin dejar bordes a los costados
    for _ in range(4):
        y_off = min(0.0, CARA_Y * H - s * cy)          # que no quede negro arriba
        x_off = min(0.0, max(W - s * sw, W / 2 - s * cx))
        abajo = y_off + s * shh
        if abajo >= ZONA_ABAJO - 0.5:
            break
        # la imagen no llega a la zona segura: agrandar manteniendo el centro de la cara en y 576
        s2 = max(s * 1.001, (ZONA_ABAJO - CARA_Y * H) / (shh - cy))
        print(f"AVISO: con la cara como Manuel la imagen termina en y {abajo:.0f} (antes de 1248); agrando a {s2:.3f}")
        s = s2
    # sin relleno abajo (09/11/26, Leandro sobre la franja oscura de reflejo: "saca ese error de todas"): si la imagen
    # no llega a y 1920, agrandar hasta que llegue; para agrandar lo menos posible la cara baja de y 576 hasta 680 como
    # mucho, con la barbilla en y 1000 o menos. RELLENO_ABAJO=1 vuelve al reflejo desenfocado de antes.
    if abajo < H - 0.5 and os.environ.get("RELLENO_ABAJO") != "1":
        mejor = None
        for c in range(round(CARA_Y * H), 681, 4):
            s3 = max(s, (H - c) / (shh - cy))
            if c + s3 * h / 2 <= 1000 or mejor is None:
                mejor = (c, s3)
        c, s = mejor
        y_off = min(0.0, c - s * cy)
        x_off = min(0.0, max(W - s * sw, W / 2 - s * cx))
        abajo = y_off + s * shh
        print(f"sin relleno abajo: escala {s:.3f}, cara en y {y_off + s * cy:.0f}, imagen real hasta y {abajo:.0f}")
    enc = {"escala": round(s, 4), "x_off": round(x_off, 1), "y_off": round(y_off, 1), "fin_imagen": round(abajo),
           "cara": {"x": round(x_off + s * cx), "y": round(y_off + s * cy), "alto": round(s * h),
                    "alto_frac": round(s * h / H, 3), "barbilla": round(y_off + s * (cy + h / 2))},
           "crudo": {"w": sw, "h": shh, "fps": fps_src, "arranque_audio": round(arr, 4), "giro": giro},
           "cortes_toma": [round(o, 3) for o, a, b in P[1:]], "dur": tot}
    # si el corte cambió, las correcciones a mano de palabras_ajustes.json son de los tiempos viejos: aplicadas sobre el
    # corte nuevo enganchan la palabra equivocada cuando el corrimiento es chico (01/10, 07: "delegó" quedó después de
    # "la"). Se apartan y se vuelven a hacer sobre palabras_revisar.txt.
    viejo = json.load(open(C / "encuadre.json")) if (C / "encuadre.json").exists() else None
    if viejo and (viejo.get("cortes_toma") != enc["cortes_toma"] or abs(viejo.get("dur", 0) - enc["dur"]) > 0.02):
        aj = C / "palabras_ajustes.json"
        if aj.exists():
            aj.rename(C / "palabras_ajustes_corte_anterior.json")
            print("AVISO: el corte cambió: palabras_ajustes.json pasó a palabras_ajustes_corte_anterior.json (rehacer "
                  "las correcciones con palabras_revisar.txt)")
    json.dump(enc, open(C / "encuadre.json", "w"), indent=1)
    print(f"encuadre: escala {s:.3f}, subido {-y_off:.0f} px, cara alto {s * h / H:.2f} del cuadro, centro y "
          f"{enc['cara']['y']}, barbilla {enc['cara']['barbilla']}; imagen real hasta y {abajo:.0f}")
    if enc["cara"]["barbilla"] > 1040:
        print(f"AVISO: la barbilla queda en y {enc['cara']['barbilla']} (más de 1040): el subtítulo le va a tapar el "
              "mentón. Parar y avisarle a Leandro (el crudo está muy cerrado para este formato).")

    # --- mapa de cuadros (mismo que la voz)
    N = round(tot * FPS)
    mapa = []
    for n in range(N):
        t = n / FPS
        o, a, b = max((p for p in P if p[0] <= t + 1e-9), key=lambda p: p[0])
        mapa.append(min(max(0, round((a + (t - o) + arr) * fps_src)), max(0, n_crudo - 1)))
    assert all(mapa[i] <= mapa[i + 1] for i in range(N - 1)), "el mapa tiene que ir hacia adelante"
    necesarios = {}
    for n, k in enumerate(mapa):
        necesarios.setdefault(k, []).append(n)

    # --- componer
    sw2, sh2 = round(sw * s), round(shh * s)
    y0, x0 = round(y_off), round(x_off)
    fin = min(H, y0 + sh2)
    # crudo HDR del iPhone (HLG / Dolby Vision, 17/10/26): sin convertir sale lavado y la piel pálida. VideoToolbox lo
    # pasa a SDR BT.709 como lo muestra el iPhone (memoria `crudos-hdr-iphone`). medir_cara sigue con el cuadro crudo.
    # con VideoToolbox ffmpeg no endereza solo: la rotación del iPhone se aplica a mano antes del giro
    info = dict(x.split("=", 1) for x in sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                "stream=color_transfer,pix_fmt:stream_side_data=rotation", "-of", "default=nw=1", str(crudo)]).split("\n")
                if "=" in x)
    trc, baja = info.get("color_transfer", ""), ("p010le" if "10" in info.get("pix_fmt", "") else "nv12")
    rot = {"-90": "transpose=clock,", "90": "transpose=cclock,", "180": "hflip,vflip,", "-180": "hflip,vflip,"}.get(
        info.get("rotation", "0").split(".")[0], "")
    if trc in ("arib-std-b67", "smpte2084"):
        print(f"crudo HDR ({trc}): pasado a SDR BT.709 con VideoToolbox")
        dec_cmd = ["ffmpeg", "-nostdin", "-v", "error", "-hwaccel", "videotoolbox", "-hwaccel_output_format",
                   "videotoolbox_vld", "-i", str(crudo), "-vf",
                   "scale_vt=color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,hwdownload,format=" + baja + "," + rot
                   + giro, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    else:
        dec_cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", str(crudo), "-vf", giro, "-f", "rawvideo",
                   "-pix_fmt", "bgr24", "-"]
    dec = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    enc_p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                              # intermedio (Remotion lo vuelve a codificar): chip -q:v 90 >= x264 crf14 (10/10/26)
                              "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "h264_videotoolbox", "-q:v", "90",
                              "-pix_fmt", "yuv420p", "-g", "15", str(MEDIA / "camara.mp4")], stdin=subprocess.PIPE)
    tam = sw * shh * 3
    k = escritos = 0
    while escritos < N:
        buf = dec.stdout.read(tam)
        if len(buf) < tam:
            break
        if k in necesarios:
            f = np.frombuffer(buf, np.uint8).reshape(shh, sw, 3)
            g = cv2.resize(f, (sw2, sh2), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR) if s != 1 else f
            out = np.zeros((H, W, 3), np.uint8)
            ya, yb = max(0, y0), fin
            xa = min(-x0, g.shape[1] - W)
            out[ya:yb] = g[ya - y0: yb - y0, xa: xa + W]
            if fin < H:                                   # relleno de abajo: reflejo desenfocado que se apaga
                r = H - fin
                ref = out[max(0, fin - r): fin][::-1]
                ref = cv2.GaussianBlur(ref, (0, 0), 18)
                grad = np.linspace(0.55, 0.15, len(ref))[:, None, None]
                out[fin: fin + len(ref)] = (ref * grad).astype(np.uint8)
            for _ in necesarios[k]:
                enc_p.stdin.write(out.tobytes())
                escritos += 1
                if escritos % max(1, N // 10) == 0:
                    print(f"  cámara {100 * escritos // N} %", flush=True)
        k += 1
    faltan = N - escritos
    if 0 < faltan <= 3 and "out" in dir():            # el crudo terminó 1-3 cuadros antes: repetir el último
        for _ in range(faltan):
            enc_p.stdin.write(out.tobytes())
            escritos += 1
    dec.stdout.close(); dec.terminate()
    enc_p.stdin.close(); enc_p.wait()
    print(f"camara.mp4: {escritos} de {N} cuadros ({tot:.2f} s)")
    if escritos < N:
        sys.exit("Faltaron cuadros: el crudo terminó antes que el mapa")

    # --- audio del motor
    shutil.copy(T / "tmp/voz.wav", C / "voz.wav")
    if (T / "tmp/musica_bus.wav").exists():
        shutil.copy(T / "tmp/musica_bus.wav", C / "musica_bus.wav")
    else:
        print("AVISO: no hay tmp/musica_bus.wav (correr heras.py --solo-audio con MUSICA=A)")
    if "--sin-palabras" not in sys.argv:
        palabras(C, T)


if __name__ == "__main__":
    main()
