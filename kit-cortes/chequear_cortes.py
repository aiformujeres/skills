#!/usr/bin/env python3
"""Audita CADA corte de un video editado y dice ✅/🟡/❌ por corte, con el porqué, más hojas de pares antes|después.

Regla de Leandro (08/10/26): "los cortes tienen que ser perfectos; si queda mal, no lo pongas".
Calibrado con la v2 de "La guerra del arte" (Manu). Umbrales y por qué: LEEME.md al lado. Historia: ESTADO.md.

Uso:
    python3 chequear_cortes.py VIDEO --salida DIR [--cortes cortes.tsv|json] [--voz voz.wav] [--texto palabras.json]
                               [--fuente audio_crudo --piezas piezas.json --desfase S] [--rapido] [--sin-separar]
                               [--etiquetas etiquetas.json]
  Modo a (--cortes o --piezas): se auditan esos cortes.
  Modo b (sin lista): detecta los cortes por imagen (salto de cuadro + salto de cara) y escribe cortes_detectados.tsv
          para corregirlo a mano y volver a correr con --cortes.
  --voz      voz sola ya cortada, alineada con el video. Sin esto se separa la voz con demucs (queda en DIR, caché).
  --texto    palabras esperadas en el tiempo del video [{"w","t","f"}]: nombra las palabras del borde y permite
             ver si Whisper las oye enteras.
  --fuente   audio crudo + --piezas ([t_en_video, desde, hasta] en tiempo de cámara) + --desfase (audio = cámara + S):
             si Whisper no oye entera la palabra del borde, se mira la misma zona en la fuente con 0,4 s más.
  --rapido   sin Whisper ni caras (solo audio y diferencia de cuadros).
Salida: DIR/informe.md, cortes.json, pares_N.jpg (20 por hoja), audio_N.jpg. Código de salida 1 si hay algún ❌.
"""
from __future__ import annotations

import os, sys
from pathlib import Path

try:
    import numpy as np
    from scipy import signal, ndimage
except ImportError:                                   # python3 del sistema sin scipy: usar el venv de demucs
    alt = Path.home() / ".local/share/demucs-venv/bin/python"
    if alt.exists() and Path(sys.executable).resolve() != alt.resolve():
        os.execv(str(alt), [str(alt), str(Path(__file__).resolve())] + sys.argv[1:])
    raise

import argparse, csv, difflib, json, math, re, shutil, subprocess, tempfile, unicodedata
from PIL import Image, ImageDraw, ImageFont

SR = 48000
# ---- energía (ver LEEME.md) ----
H, VENT = 0.0025, 0.005        # energía: ventana 5 ms, paso 2,5 ms
PISO_PCT, PISO_EXCL = 2, 0.02  # piso global = p2 de la energía, sin ±20 ms alrededor de cada corte
# piso por lado del corte (08/10/26, para tono de sala y residuo de demucs; en la v2 da igual al p2):
RUIDO_SUAVE = 0.03             # ruido local = lo más bajo del promedio de 30 ms entre 20 y 600 ms de ese lado
OTRO_LADO = 6                  # ... sin pasar el del otro lado + 6 dB (lado sin pausas: el mínimo es voz, no ruido)
VOZ_PCT = 90                   # voz típica = p90 de la energía
PISO_MIN_VOZ, PISO_MAX_VOZ = 35, 30  # piso entre max(p2, voz típica − 35) y voz típica − 30 dB
CALLADO, VOZ = 8, 14           # dB sobre el piso: "callado" (con +6 las colas de aire dan unión 0) y "voz"
HUECO = 0.03                   # tramos sobre "callado" separados por < 30 ms son uno
VENTANA = 0.6                  # se mira ±0,6 s alrededor del corte
# ---- reglas ❌ ----
UNION_MIN = 0.05               # aire total entre la última voz y la siguiente (buenos: mín 0,057)
AIRE_MIN = 0.02                # aire después del corte antes de la voz (buenos: mín 0,035; malos 0,002-0,008)
BORDE = (0.008, 0.025)         # nivel entre 8 y 25 ms a cada lado del corte (los primeros 8 ms son el fundido)
PIEZA_MIN = 0.25               # pieza más corta que esto = residuo de otra toma
PIEZA_CORTA = 0.6              # pieza más corta que esto, con el otro borde ❌, también cae
# ---- reglas 🟡 ----
UNION_LARGA = 0.35             # unión larga: estilo, no defecto
LU_MAX = 6.0                   # salto de volumen de la voz entre lados (buenos de la v2: hasta 4,7)
CLICK_DB, CLICK_VEN = 14, 0.15 # chasquido: agudos ≥ 14 dB sobre la mediana de 50 ms, a ±150 ms del corte
# ---- imagen ----
DIF_FAC, DIF_MIN = 3, 4        # pico de diferencia de cuadros > max(3 × mediana15, 4)
CARA_SALTO, CARA_FAC, CARA_ESC = 3.0, 3.0, 2.0     # salto de cara ≥ 3 % del alto y ≥ 3 × el movimiento normal, o escala ≥ 2 %
CARA_FUERTE, CARA_FUERTE_FAC = 5.0, 5.0             # evidencia fuerte de corte (si no, el ❌ por voz baja a 🟡 en modo b)
DIF_FUERTE = 6.0               # ... o diferencia de cuadros ≥ 6 × la mediana (falsos de la v2: ≤ 4,4; corte 16: 7,4)
# ---- Whisper ----
WPY = Path.home() / ".local/share/whisper-venv/bin/python"
MPY = Path.home() / ".local/share/mediapipe-venv/bin/python"
DPY = Path.home() / ".local/share/demucs-venv/bin/python"
MODELOS_MP = Path.home() / ".local/share/mediapipe-venv/modelos"
MLX = {"large-v3": "mlx-community/whisper-large-v3-mlx", "turbo": "mlx-community/whisper-large-v3-turbo"}
PROMPT = ("Eh, mi equipo es... escribe, escribe tus guiones. Configura- configuramos tus campañas, eh, y y lanzamos. "
          "Este, o sea, trabajamos uno a... uno a uno contigo. Mmm, de nuevo.")
# 17/11/26: Leandro pidió Groq (la Mac se trababa con 21 videos en fila por el candado de 2 Whisper locales).
# Groq usa los mismos modelos (large-v3 y turbo). KIT_CORTES_MOTOR=local vuelve al mlx local de antes.
MOTOR_WHISPER = "local" if os.environ.get("KIT_CORTES_MOTOR", "groq") == "local" else "auto"   # auto = Groq; local solo si Groq falla
CLIP = 2.5                     # Whisper oye 2,5 s del lado de la palabra (con 1,2 s se come palabras enteras al empezar)
EXTRA_FUENTE = 0.4             # en la fuente se oye 0,4 s más allá del borde
CERCA = 1.0                    # la palabra del borde tiene que aparecer a ±1 s del corte
PARECIDA = 0.9                 # "oída entera" si se parece ≥ 0,9 (existe/existen 0,92 sí; residencia/resistencia 0,86 no)
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
ORDEN = {"✅": 0, "🟡": 1, "❌": 2}


# ------------------------------------------------------------------ utilidades
UN = ("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete "
      "dieciocho diecinueve veinte").split()
DEC = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa"}


def num_es(n: int) -> str:
    if n <= 20: return UN[n]
    if n < 30: return "veinti" + UN[n - 20]
    if n < 100:
        d, u = divmod(n, 10)
        return DEC[d] + ("" if u == 0 else "y" + UN[u])
    if n == 100: return "cien"
    if n < 1000:
        c, r = divmod(n, 100)
        pre = {1: "ciento", 5: "quinientos", 7: "setecientos", 9: "novecientos"}.get(c, UN[c] + "cientos")
        return pre + ("" if r == 0 else num_es(r))
    return str(n)


def norm(w: str) -> str:
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    w = re.sub(r"[^a-z0-9ñ]", "", w)
    if w.isdigit():
        w = num_es(int(w))
    return {"un": "uno", "una": "uno"}.get(w, w)


def ffaudio(p, ini=None, dur=None) -> np.ndarray:
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if ini is not None:
        cmd += ["-ss", f"{max(0.0, ini):.4f}", "-t", f"{dur:.4f}"]
    cmd += ["-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(np.float64)


def info_video(p):
    r = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=width,height,r_frame_rate:format=duration", "-of", "json", str(p)]))
    s = r["streams"][0]
    a, b = s["r_frame_rate"].split("/")
    return int(s["width"]), int(s["height"]), float(a) / float(b), float(r["format"]["duration"])


def escribir_wav(p, x):
    import soundfile as sf
    sf.write(str(p), x, SR, subtype="PCM_16")


def peor(*v):
    return max(v, key=lambda s: ORDEN[s])


def k_weight(x):
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
    return signal.lfilter(b2, a2, signal.lfilter(b1, a1, x))


def env_db(x, ven, paso):
    n, h = int(ven * SR), int(paso * SR)
    return 10 * np.log10(np.convolve(x ** 2, np.ones(n) / n, "same")[::h] + 1e-12)


# ------------------------------------------------------------------ cortes
def a_seg(s: str) -> float:
    s = s.strip().replace(",", ".")
    if ":" in s:
        p = [float(x) for x in s.split(":")]
        return sum(v * 60 ** i for i, v in enumerate(reversed(p)))
    return float(s)


def leer_cortes(p: Path):
    if p.suffix.lower() == ".json":
        d = json.loads(p.read_text())
        if d and isinstance(d[0], (list, tuple)):
            v = [float(x[0]) for x in d]
        elif d and isinstance(d[0], dict):
            v = [float(x["t"]) for x in d]
        else:
            v = [float(x) for x in d]
    else:
        v = []
        dl = "\t" if p.suffix.lower() in (".tsv", ".txt") else ","
        for fila in csv.reader(p.read_text().splitlines(), delimiter=dl):
            if not fila or fila[0].strip().startswith("#"):
                continue
            try:
                v.append(a_seg(fila[0]))
            except ValueError:
                continue                                  # encabezado
    return sorted(t for t in v if t > 0.01)


def gris(video, w=96, h=170):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(video), "-vf", f"scale={w}:{h}", "-pix_fmt", "gray",
                        "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w)


def dif_cuadros(video):
    g = gris(video).astype(np.int16)
    d = np.abs(np.diff(g, axis=0)).mean((1, 2))         # d[i] = cuadro i -> i+1
    return d, signal.medfilt(d, 15)


def picos(d, med):
    return [i + 1 for i in range(1, len(d) - 1)
            if d[i] > max(DIF_FAC * med[i], DIF_MIN) and d[i] >= d[i - 1] and d[i] >= d[i + 1]]


def salto_cara(C, p, d):
    """Salto de la cara en el cuadro p (primer cuadro nuevo): % del alto, veces el movimiento normal, escala %."""
    if C is None or p < 10 or p + 10 >= len(C):
        return None
    P = np.c_[C[:, 1:3], C[:, 8:12]]
    alto = C[:, 3]

    def mv(f):
        if np.isnan(P[f, 0]) or np.isnan(P[f - 1, 0]):
            return np.nan
        return float(np.max(np.abs(P[f] - P[f - 1])) / alto[f] * 100)

    f = max(range(p - 1, p + 2), key=lambda i: d[i - 1] if 0 < i <= len(d) else -1)
    antes, despues = np.isnan(P[f - 1, 0]), np.isnan(P[f, 0])
    if antes != despues:
        return {"f": f, "salto": None, "veces": None, "escala": None, "cara": "aparece" if antes else "desaparece"}
    if antes and despues:
        return {"f": f, "salto": None, "veces": None, "escala": None, "cara": "sin cara"}
    j = np.nanmax([mv(i) for i in (f - 1, f, f + 1)])
    base = np.nanmedian([mv(i) for i in list(range(f - 8, f - 2)) + list(range(f + 3, f + 9))])
    base = 0.3 if np.isnan(base) else max(float(base), 0.3)
    esc = abs(alto[f] / alto[f - 1] - 1) * 100
    return {"f": f, "salto": round(float(j), 1), "veces": round(float(j) / base, 1), "escala": round(float(esc), 1), "cara": "si"}


def es_corte_imagen(s):
    if s is None:
        return False, False
    if s["cara"] in ("aparece", "desaparece"):
        return True, True
    if s["cara"] != "si":
        return False, False
    ok = (s["salto"] >= CARA_SALTO and s["veces"] >= CARA_FAC) or s["escala"] >= CARA_ESC
    fuerte = (s["salto"] >= CARA_FUERTE and s["veces"] >= CARA_FUERTE_FAC) or s["escala"] >= CARA_ESC
    return ok, fuerte


# ------------------------------------------------------------------ voz
def separar_voz(video, sal: Path) -> Path:
    dest = sal / "voz_separada_demucs.wav"
    if dest.exists():
        return dest
    with tempfile.TemporaryDirectory() as td:
        w = Path(td) / "mezcla.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(video), "-vn", "-ac", "2", "-ar", "44100", str(w)], check=True)
        subprocess.run([str(DPY), "-m", "demucs", "--two-stems", "vocals", "-n", "htdemucs", "-o", td, str(w)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shutil.copy(Path(td) / "htdemucs" / "mezcla" / "vocals.wav", dest)
    return dest


class Voz:
    """Energía de la voz con un piso por lado de cada corte (ver LEEME.md, "Umbrales")."""
    def __init__(self, x, cortes):
        self.x = x
        self.db = env_db(x, VENT, H)
        m = np.ones(len(self.db), bool)
        for c in cortes:
            m[max(0, int((c - PISO_EXCL) / H)):int((c + PISO_EXCL) / H)] = False
        v = self.db[m]
        v = v[v > -100]
        self.p2 = float(np.percentile(v, PISO_PCT))
        self.voz_ref = float(np.percentile(v, VOZ_PCT))
        self.piso = max(self.p2, self.voz_ref - PISO_MIN_VOZ)     # el piso más bajo posible
        self.tope = max(self.piso, self.voz_ref - PISO_MAX_VOZ)   # el más alto posible
        n = max(1, int(RUIDO_SUAVE / H))
        self.suave = 10 * np.log10(np.convolve(10 ** (self.db / 10), np.ones(n) / n, "same") + 1e-12)
        self.kx = k_weight(x)

    def i(self, t):
        return int(round(t / H))

    def ruido(self, a, b):
        s = self.suave[max(0, self.i(a)):max(0, self.i(b))]
        s = s[s > -100]                                           # silencio digital (relleno) no cuenta
        return float(s.min()) if len(s) else None

    def pisos(self, c):
        """(piso antes, piso después) del corte c: el ruido de cada toma cerca del corte."""
        ra, rd = self.ruido(c - VENTANA, c - PISO_EXCL), self.ruido(c + PISO_EXCL, c + VENTANA)
        ra = rd if ra is None else ra
        rd = ra if rd is None else rd
        if ra is None:
            return self.piso, self.piso
        ent = lambda v: float(min(max(v, self.piso), self.tope))
        return ent(min(ra, rd + OTRO_LADO)), ent(min(rd, ra + OTRO_LADO))

    def tramos(self, c):
        """Tramos sobre "callado" a ±0,6 s (relativos al corte): (ini, fin, pico sobre el piso de su lado)."""
        i0, i1 = max(0, self.i(c - VENTANA)), min(len(self.db), self.i(c + VENTANA))
        pa, pd = self.pisos(c)
        rel = self.db[i0:i1] - np.where(np.arange(i0, i1) * H < c, pa, pd)
        s = rel > CALLADO
        tr, j = [], 0
        while j < len(s):
            if s[j]:
                q = j
                while q < len(s) and s[q]:
                    q += 1
                tr.append([j, q]); j = q
            else:
                j += 1
        m = []
        for t in tr:
            if m and (t[0] - m[-1][1]) * H < HUECO:
                m[-1][1] = t[1]
            else:
                m.append(t)
        return [((i0 + a) * H - c, (i0 + b) * H - c, float(rel[a:b].max())) for a, b in m]

    def union(self, c):
        tr = [t for t in self.tramos(c) if t[2] >= VOZ]
        for a, b, p in tr:
            if a < 0 < b:
                return 0.0, 0.0, 0.0, True
        A = max([b for a, b, p in tr if b <= 0], default=-VENTANA)
        B = min([a for a, b, p in tr if a >= 0], default=VENTANA)
        return round(B - A, 3), round(-A, 3), round(B, 3), False

    def borde(self, c):
        pa, pd = self.pisos(c)
        def mx(a, b, p):
            s = self.db[max(0, self.i(a)):self.i(b) + 1]
            return float(s.max() - p) if len(s) else -99
        return round(mx(c - BORDE[1], c - BORDE[0], pa), 1), round(mx(c + BORDE[0], c + BORDE[1], pd), 1)

    def lufs(self, a, b):
        a, b = max(0.0, a), min(len(self.x) / SR, b)
        if b - a < 0.2:
            return None
        ii = np.arange(self.i(a), min(len(self.db), self.i(b)))
        ii = ii[self.db[ii] > self.tope + VOZ + 6]
        if len(ii) < 20:
            return None
        k = np.concatenate([self.kx[int(j * H * SR):int((j + 1) * H * SR)] for j in ii])
        return float(-0.691 + 10 * np.log10(np.mean(k ** 2) + 1e-12))


def fallas(V: "Voz", c: float):
    """Reglas ❌ de audio en el corte c: (mal, motivos, medidas)."""
    u, sale, entra, cruza = V.union(c)
    bs, be = V.borde(c)
    pa, pd = V.pisos(c)
    med_ = dict(union_s=u, aire_sale_s=sale, aire_entra_s=entra, borde_sale_db=bs, borde_entra_db=be,
                piso_sale_db=round(pa, 1), piso_entra_db=round(pd, 1))
    por = []
    if cruza:
        por.append("la voz sigue sonando a través del corte (palabra partida)")
    else:
        if u < UNION_MIN:
            por.append(f"unión de {u:.3f} s (< {UNION_MIN}): no hay aire entre palabras")
        if entra < AIRE_MIN:
            por.append(f"la voz entra {entra * 1000:.0f} ms después del corte (< {AIRE_MIN * 1000:.0f}): ataque comido")
    if max(bs, be) > VOZ:
        lado = "antes" if bs > be else "después"
        por.append(f"voz {max(bs, be):.0f} dB sobre el piso a 8-25 ms {lado} del corte")
    return bool(por), por, med_


def chasquidos(x, cortes):
    """Picos de agudos (HP 2 kHz, 2 ms) que suben en < 4 ms, ≥ 14 dB sobre la mediana de 50 ms y sin voz después."""
    Hc = 0.002
    hp = signal.sosfilt(signal.butter(4, 2000, "highpass", fs=SR, output="sos"), x)
    hf, bb = env_db(hp, 0.002, Hc), env_db(x, 0.004, Hc)
    m = np.ones(len(bb), bool)
    for c in cortes:
        m[max(0, int((c - 0.02) / Hc)):int((c + 0.02) / Hc)] = False
    pb = np.percentile(bb[m], 2)
    out = {}
    for k, c in enumerate(cortes):
        res = []
        j0, j1 = max(10, int((c - CLICK_VEN) / Hc)), min(len(hf) - 20, int((c + CLICK_VEN) / Hc))
        if j1 <= j0:
            out[k] = res; continue
        seg = hf[max(0, j0 - 30):j1 + 30]
        med = ndimage.median_filter(seg, 25)
        for j in range(j0, j1):
            q = j - max(0, j0 - 30)
            if (hf[j] - med[q] >= CLICK_DB and hf[j] == hf[j - 2:j + 3].max() and hf[j - 8:j - 2].mean() <= hf[j] - 12
                    and bb[j + 3:j + 15].max() < pb + VOZ and hf[j + 5:j + 10].mean() < hf[j] - 8):
                res.append(round((j * Hc - c) * 1000))
        out[k] = res
    return out


# ------------------------------------------------------------------ Whisper
COD_WHISPER = r"""
import json, sys, mlx_whisper as m
lista, modelo, prompt = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
for wav, out in lista:
    r = m.transcribe(wav, path_or_hf_repo=modelo, language='es', temperature=0.0, initial_prompt=prompt,
                     word_timestamps=True, condition_on_previous_text=False)
    w = [{'w': x['word'].strip(), 't': x['start'], 'f': x['end']} for s in r['segments'] for x in s.get('words', [])]
    json.dump(w, open(out, 'w'), ensure_ascii=False)
"""


def whisper_lote(trabajos, carpeta: Path):
    """trabajos: lista de (nombre, audio np, t0). Devuelve {nombre: {modelo: [palabras con t absoluto]}}.
    10/10/26: va por kit-cortes/transcripcion_comun.py con motor="local" A PROPÓSITO (los umbrales se calibraron con
    mlx local): mismo mlx, mismo prompt y temperatura 0, un proceso por modelo, adentro del candado de la Mac (máx. 2
    Whisper locales) y con la caché compartida por huella del audio (antes la clave era el nombre v{n}_{lado}: si
    cambiaban los cortes, leía un json viejo). COD_WHISPER queda solo de referencia."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import transcripcion_comun as TC
    carpeta.mkdir(exist_ok=True)
    wavs = []
    for nom, x, t0 in trabajos:      # el wav a 48 kHz queda para escuchar; el módulo lo pasa a 16 kHz con ffmpeg (como mlx)
        wav = carpeta / f"{nom}.wav"
        escribir_wav(wav, x)
        wavs.append(str(wav))
    res = {}
    for modelo in MLX:
        outs = TC.transcribir_lote(wavs, modelo=modelo, idioma="es", prompt=PROMPT, segmentos=False, motor=MOTOR_WHISPER,
                                   temperatura_local=0.0) if wavs else []
        for (nom, x, t0), r in zip(trabajos, outs):
            res.setdefault(nom, {})[modelo] = [{"w": p["word"].strip(), "t": p["start"] + t0, "f": p["end"] + t0}
                                               for p in r["words"]]
        # 10/10/26: con el PROMPT fijo, Whisper a veces descarta 2,5 s de voz clara y devuelve 0-1 palabra (M3-01
        # «tienda.»: vacío con prompt, entera sin prompt). Esos recortes se repiten sin prompt y queda lo que oiga más.
        flojos = [i for i, (nom, x, t0) in enumerate(trabajos) if len(res[nom][modelo]) <= 1]
        if flojos:
            outs2 = TC.transcribir_lote([wavs[i] for i in flojos], modelo=modelo, idioma="es", prompt=None, segmentos=False,
                                        motor=MOTOR_WHISPER, temperatura_local=0.0)
            for i, r in zip(flojos, outs2):
                nom, x, t0 = trabajos[i]
                if len(r["words"]) > len(res[nom][modelo]):
                    res[nom][modelo] = [{"w": p["word"].strip(), "t": p["start"] + t0, "f": p["end"] + t0} for p in r["words"]]
    return res


def oye(palabras_modelos, palabra, centro, a=-CERCA, b=CERCA):
    """¿Algún modelo oye la palabra (normalizada, parecido ≥ PARECIDA) cerca de `centro`? Devuelve (sí/no, lo que oyen ahí)."""
    obj = norm(palabra)
    oido, si = {}, False
    for mod, ws in palabras_modelos.items():
        cerca = [w for w in ws if a <= (w["t"] + w["f"]) / 2 - centro <= b]
        oido[mod] = " ".join(w["w"] for w in cerca)
        if any(difflib.SequenceMatcher(a=obj, b=norm(w["w"])).ratio() >= PARECIDA for w in cerca):
            si = True
    return si, oido


def cerca_de(ws, c, r):
    return [norm(w["w"]) for w in ws if abs((w["t"] + w["f"]) / 2 - c) <= r and norm(w["w"])]


# ------------------------------------------------------------------ caras
COD_MP = r"""
import sys, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
video, modelos, salida = sys.argv[1], sys.argv[2], sys.argv[3]
cap = cv2.VideoCapture(video)
W, H = int(cap.get(3)), int(cap.get(4)); fps = cap.get(5)
fl = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=modelos + '/face_landmarker.task'), running_mode=vision.RunningMode.VIDEO, num_faces=1))
cara, n = [], 0
while True:
    ok, f = cap.read()
    if not ok: break
    rgb = cv2.cvtColor(cv2.resize(f, (540, int(H * 540 / W))), cv2.COLOR_BGR2RGB)
    r = fl.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), int(n * 1000 / fps))
    if r.face_landmarks:
        P = np.array([[p.x * W, p.y * H] for p in r.face_landmarks[0]])
        alto = np.linalg.norm(P[10] - P[152])
        x0, y0 = P.min(0); x1, y1 = P.max(0)
        cara.append([np.linalg.norm(P[13] - P[14]) / alto, P[1, 0], P[1, 1], alto, x0, y0, x1, y1, P[33, 0], P[33, 1], P[263, 0], P[263, 1]])
    else:
        cara.append([np.nan] * 12)
    n += 1
np.save(salida, np.array(cara, np.float32))
"""


def caras(video, sal: Path):
    p = sal / "mp_cara.npy"
    if not p.exists():
        subprocess.run([str(MPY), "-c", COD_MP, str(video), str(MODELOS_MP), str(p)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return np.load(p)


# ------------------------------------------------------------------ principal
def main():
    ap = argparse.ArgumentParser(description="Audita cada corte de un video editado (ver LEEME.md).")
    ap.add_argument("video")
    ap.add_argument("--salida", required=True)
    ap.add_argument("--cortes")
    ap.add_argument("--voz")
    ap.add_argument("--texto")
    ap.add_argument("--fuente")
    ap.add_argument("--piezas")
    ap.add_argument("--desfase", type=float, default=0.0)
    ap.add_argument("--rapido", action="store_true")
    ap.add_argument("--sin-separar", action="store_true")
    ap.add_argument("--etiquetas")
    a = ap.parse_args()
    video, sal = Path(a.video), Path(a.salida)
    sal.mkdir(parents=True, exist_ok=True)
    W, Hh, fps, dur = info_video(video)
    piezas = json.loads(Path(a.piezas).read_text()) if a.piezas else None
    log = []

    # imagen: diferencia de cuadros (siempre) y caras
    d, med = dif_cuadros(video)
    C = None if a.rapido else caras(video, sal)

    # cortes
    modo = "a"
    if a.cortes:
        cortes = leer_cortes(Path(a.cortes))
    elif piezas:
        cortes = sorted(float(p[0]) for p in piezas if float(p[0]) > 0.01)
    else:
        modo = "b"
        cand = picos(d, med)
        cortes, img_b = [], {}
        for p in cand:
            s = salto_cara(C, p, d)
            ok, fuerte = es_corte_imagen(s) if C is not None else (True, True)
            fuerte = fuerte or d[p - 1] >= DIF_FUERTE * max(med[p - 1], 0.5)
            if ok:
                t = (p - 0.5) / fps                      # el corte de audio cae en el cuadro anterior al nuevo
                cortes.append(t); img_b[round(t, 3)] = (p, s, fuerte)
        with open(sal / "cortes_detectados.tsv", "w") as f:
            f.write("# t_s\tcuadro\tsalto_cara_%\tveces\tescala_%\tcara\tevidencia\n")
            for t in cortes:
                p, s, fu = img_b[round(t, 3)]
                s = s or {}
                f.write(f"{t:.3f}\t{p}\t{s.get('salto')}\t{s.get('veces')}\t{s.get('escala')}\t{s.get('cara')}\t{'fuerte' if fu else 'débil'}\n")
        log.append(f"Modo b: {len(cand)} picos de imagen, {len(cortes)} con salto de cara -> cortes_detectados.tsv")

    # voz
    if a.voz:
        vozp, fuente_voz = Path(a.voz), "voz dada (--voz)"
    elif a.sin_separar:
        vozp, fuente_voz = video, "audio del video SIN separar (la música tapa las uniones: poco fiable)"
    else:
        vozp, fuente_voz = separar_voz(video, sal), "voz separada con demucs"
    V = Voz(ffaudio(vozp), cortes)
    clk = chasquidos(V.x, cortes)

    texto = json.loads(Path(a.texto).read_text()) if a.texto else None
    etiq = json.loads(Path(a.etiquetas).read_text()) if a.etiquetas else None

    filas = []
    for k, c in enumerate(cortes):
        m = {"n": k + 1, "t": round(c, 3), "audio": "✅", "imagen": "✅", "texto": "✅", "por": [], "img_por": [], "txt_por": [],
             "incierto": False}
        if modo == "a":
            mal_voz, por, med_ = fallas(V, c)
        else:
            # sin lista el corte de audio se sabe solo a ±1 cuadro: se prueba cada punto posible
            p = img_b[round(c, 3)][0]
            res = [(cc,) + fallas(V, cc) for cc in np.arange(p / fps - 0.034, p / fps + 0.0125, 0.0025)]
            limpios = [r for r in res if not r[1]]
            mal_voz, por, med_ = fallas(V, c)
            if limpios:
                cc, _, _, med_ = max(limpios, key=lambda r: min(r[3]["aire_sale_s"], r[3]["aire_entra_s"]))
                if mal_voz:
                    m["incierto"] = True
                    por = ["según dónde caiga exacto el corte (±1 cuadro): en el punto más probable, " + "; ".join(por)]
                    mal_voz = False
                m["t"] = round(float(cc), 3)
        m.update(med_)
        m["chasquidos_ms"] = clk[k]
        m["por"] += por
        u = med_["union_s"]
        if mal_voz:
            m["audio"] = "❌"
        else:
            if m["incierto"]:
                m["audio"] = "🟡"
            if u > UNION_LARGA:
                m["audio"] = "🟡"; m["por"].append(f"unión larga ({u:.2f} s): pausa de estilo, ver si sobra")
            if clk[k]:
                m["audio"] = "🟡"; m["por"].append(f"posible chasquido a {clk[k]} ms del corte (escuchar)")
        la, lb = V.lufs(c - 1.5, c - 0.02), V.lufs(c + 0.02, c + 1.5)
        m["lu_salto"] = None if la is None or lb is None else round(lb - la, 1)
        if m["lu_salto"] is not None and abs(m["lu_salto"]) > LU_MAX and m["audio"] == "✅":
            m["audio"] = "🟡"; m["por"].append(f"salto de volumen de {m['lu_salto']:+.1f} LU (mirar)")

        # imagen
        if modo == "b":
            p, s, fuerte = img_b[round(c, 3)]
        else:
            f0 = int(round(c * fps))
            p = max(range(max(1, f0 - 1), min(len(d), f0 + 3)), key=lambda i: d[i - 1])
            s = salto_cara(C, p, d) if C is not None else None
            fuerte = True
        m["cuadro"] = p
        m["dif"] = round(float(d[p - 1]), 1)
        m["dif_veces"] = round(float(d[p - 1] / max(med[p - 1], 0.5)), 1)
        m["cara"] = s
        if modo == "a" and m["dif"] < max(DIF_MIN, DIF_FAC * float(med[p - 1])):
            m["img_por"].append("sin corte de imagen visible (tapado por foto/zoom o misma toma)")
        if s and s["cara"] == "si" and s["salto"] is not None:
            m["img_por"].append(f"cara salta {s['salto']} % ({s['veces']}×), escala {s['escala']} %")
        elif s:
            m["img_por"].append(f"cara: {s['cara']}")
        if modo == "b" and not fuerte and m["audio"] == "❌":
            m["audio"] = "🟡"
            m["por"].append("posible corte en voz, pero la imagen no muestra un corte claro (solo imagen): mirar")
        filas.append(m)

    # piezas cortas
    lim = [0.0] + cortes + [dur]
    base_mal = [f["audio"] == "❌" for f in filas]
    for j in range(len(lim) - 1):
        dp = lim[j + 1] - lim[j]
        bordes = [b for b in (j - 1, j) if 0 <= b < len(filas)]       # corte j (1-based) e j+1
        if dp < PIEZA_MIN:
            for b in bordes:
                filas[b]["audio"] = "❌"
                filas[b]["por"].append(f"pieza de {dp:.2f} s pegada al corte (< {PIEZA_MIN}): residuo de otra toma")
        elif dp < PIEZA_CORTA and len(bordes) == 2:
            for b, o in ((bordes[0], bordes[1]), (bordes[1], bordes[0])):
                if base_mal[o] and filas[b]["audio"] != "❌":
                    filas[b]["audio"] = "❌"
                    filas[b]["por"].append(f"pieza de {dp:.2f} s cuyo otro borde (corte {o + 1}) está mal: sacarla entera")
                elif filas[o]["incierto"] and filas[b]["audio"] == "✅":
                    filas[b]["audio"] = "🟡"
                    filas[b]["por"].append(f"pieza de {dp:.2f} s cuyo otro borde (corte {o + 1}) es dudoso: si está mal, sacarla entera")

    # texto (Whisper)
    hay_whisper = bool(texto) and not a.rapido and WPY.exists()   # sin texto esperado Whisper no sirve de juez
    if hay_whisper:
        fuente_ok = bool(a.fuente and piezas)
        cl = f"{CLIP:g}"

        def recorte(x, t0, t1):
            return x[int(max(0.0, t0) * SR):int(t1 * SR)], max(0.0, t0)

        # por lado: lo que deja el corte ([c-CLIP, c+0,4] / [c-0,4, c+CLIP]), igual que se mira después en la fuente
        trab, lados = [], []
        for m in filas:
            c = m["t"]
            antes = [w for w in texto if (w["t"] + w["f"]) / 2 < c]
            desp = [w for w in texto if (w["t"] + w["f"]) / 2 >= c]
            m["sale"] = antes[-1]["w"] if antes else ""
            m["entra"] = desp[0]["w"] if desp else ""
            m["oye"] = {}
            for lado, w in (("sale", antes[-1] if antes else None), ("entra", desp[0] if desp else None)):
                if not w or not norm(w["w"]):
                    continue
                t0, t1 = (c - CLIP, c + EXTRA_FUENTE) if lado == "sale" else (c - EXTRA_FUENTE, c + CLIP)
                seg, t0 = recorte(V.x, t0, t1)
                nom = f"v{m['n']:02d}_{lado}_{cl}"
                trab.append((nom, seg, t0)); lados.append((m, lado, w["w"], nom))
        WV = whisper_lote(trab, sal / "whisper")
        fu_trab = []
        for m, lado, pal, nom in lados:
            c = m["t"]
            rng = (-CERCA, EXTRA_FUENTE) if lado == "sale" else (-EXTRA_FUENTE, CERCA)
            si, oido = oye(WV[nom], pal, c, *rng)
            m["oye"][lado] = oido
            if si:
                continue
            desc = (f"«{pal}» ({'antes' if lado == 'sale' else 'después'} del corte) no la oye entera ningún Whisper "
                    f"(large: «{oido.get('large-v3', '')}», turbo: «{oido.get('turbo', '')}»)")
            pz = None
            if fuente_ok:
                if lado == "entra":
                    pz = min(piezas, key=lambda q: abs(float(q[0]) - c))
                    if abs(float(pz[0]) - c) > 0.05: pz = None
                else:
                    fin = lambda q: float(q[0]) + float(q[2]) - float(q[1])
                    pz = min(piezas, key=lambda q: abs(fin(q) - c))
                    if abs(fin(pz) - c) > 0.05: pz = None
            if pz is None:
                m["texto"] = peor(m["texto"], "🟡"); m["txt_por"].append(desc + ": escuchar")
                continue
            borde = (float(pz[2]) if lado == "sale" else float(pz[1])) + a.desfase
            t0 = borde - CLIP if lado == "sale" else borde - EXTRA_FUENTE
            x = ffaudio(a.fuente, t0, CLIP + EXTRA_FUENTE)
            fu_trab.append((m, pal, desc, borde, rng, (f"f{m['n']:02d}_{lado}_{cl}", x, max(0.0, t0))))
        if fu_trab:
            WF = whisper_lote([z[-1] for z in fu_trab], sal / "whisper")
            for m, pal, desc, borde, rng, (nom, _, _) in fu_trab:
                si, oido = oye(WF[nom], pal, borde, *rng)
                if si:
                    m["texto"] = "❌"
                    m["txt_por"].append(desc + f"; la fuente con {EXTRA_FUENTE} s más sí la da entera: el corte se la come")
                else:
                    m["txt_por"].append(desc + f"; en la fuente tampoco (oye «{oido.get('large-v3', '')}»): es Whisper, sin marca")
    else:
        for m in filas:
            m["sale"] = m["entra"] = ""

    for k, m in enumerate(filas):
        m["imagen"] = "✅"                                # la imagen solo informa (la verdad medida es de audio)
        m["total"] = peor(m["audio"], m["texto"], m["imagen"])
        m["etiqueta"] = etiq[k] if etiq and k < len(etiq) else ""

    # hojas
    hojas = hoja_pares(video, filas, C, W, Hh, sal)
    hojas_a = hoja_audio(V, filas, texto, sal)
    (sal / "cortes.json").write_text(json.dumps(filas, ensure_ascii=False, indent=1, default=float))

    n = {s: sum(1 for m in filas if m["total"] == s) for s in ORDEN}
    L = [f"# Cortes de {video.name}", "",
         f"Modo {modo} ({'lista dada' if modo == 'a' else 'cortes detectados por imagen; revisar cortes_detectados.tsv'}). "
         f"{len(filas)} cortes: ✅ {n['✅']} · 🟡 {n['🟡']} · ❌ {n['❌']}.",
         f"Voz: {fuente_voz}. Piso por lado del corte entre {V.piso:.1f} y {V.tope:.1f} dB (p2 {V.p2:.1f}, voz típica "
         f"{V.voz_ref:.1f}); callado = piso + {CALLADO}, voz = piso + {VOZ}.",
         "Whisper: " + ("no (sin --texto, --rapido o sin venv): no se ven palabras comidas sin silencio, tipo «resis-»" if not hay_whisper else
                        "large-v3 y turbo" + (" + fuente" if a.fuente and piezas else " (sin --fuente: lo dudoso queda 🟡)")),
         ""] + [f"- {x}" for x in log] + ([""] if log else []) + [
         "Regla: si queda mal, no lo pongas. ❌ = rehacer o sacar; 🟡 = escuchar/mirar; las hojas de pares se miran SIEMPRE.", "",
         "| # | t (s) | sale \\| entra | audio | texto | total | unión / aire (s) | por qué | imagen (solo informa) |",
         "|---|---|---|---|---|---|---|---|---|"]
    for m in filas:
        por = "; ".join(m["por"] + m["txt_por"]) or "limpio"
        if m["etiqueta"]:
            por += f" [{m['etiqueta']}]"
        L.append(f"| {m['n']} | {m['t']:.3f} | {m['sale']} \\| {m['entra']} | {m['audio']} | {m['texto']} | **{m['total']}** | "
                 f"{m['union_s']:.3f} / {m['aire_sale_s']:.3f}+{m['aire_entra_s']:.3f} | {por} | {'; '.join(m['img_por'])} |")
    L += ["", "Hojas de pares (último cuadro antes | primer cuadro después, con la cara recortada igual en los dos): "
          + ", ".join(h.name for h in hojas), "Hojas de audio (energía ±0,6 s y espectrograma): " + ", ".join(h.name for h in hojas_a),
          "Medidas completas: cortes.json"]
    (sal / "informe.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[2:5]))
    print("->", sal / "informe.md")
    sys.exit(1 if n["❌"] else 0)


def cuadros(video, idx, w, h):
    idx = sorted(set(int(i) for i in idx))
    # 15/10/26: de a 50 cuadros (con 138 el select de ffmpeg fallaba con "Cannot allocate memory": video de 69 cortes)
    out = {}
    for k in range(0, len(idx), 50):
        parte = idx[k:k + 50]
        sel = "+".join(f"eq(n\\,{i})" for i in parte)
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(video), "-vf", f"select={sel},scale={w}:{h}",
                            "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        out.update(zip(parte, np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)))
    return out


def hoja_pares(video, filas, C, W, H_, sal, por_hoja=20, cols=5):
    tw = 180
    th = int(tw * H_ / W)
    cara = 180
    F = cuadros(video, [i for m in filas for i in (m["cuadro"] - 1, m["cuadro"])], W // 2, H_ // 2)
    fnt, fch = ImageFont.truetype(FONT, 15), ImageFont.truetype(FONT, 12)
    bw, bh = 2 * tw + 6, th + (cara if C is not None else 0) + 46
    col = {"✅": (90, 200, 90), "🟡": (240, 190, 40), "❌": (240, 70, 70)}
    txt = {"✅": "ok", "🟡": "MIRAR", "❌": "MAL"}
    hojas = []
    for h0 in range(0, len(filas), por_hoja):
        grupo = filas[h0:h0 + por_hoja]
        rows = math.ceil(len(grupo) / cols)
        im = Image.new("RGB", (cols * bw + 10, rows * bh + 10), (25, 25, 25))
        dr = ImageDraw.Draw(im)
        for k, m in enumerate(grupo):
            x0, y0 = 5 + (k % cols) * bw, 5 + (k // cols) * bh
            f = m["cuadro"]
            dr.text((x0 + 2, y0), f"{m['n']} · {m['t']:.2f}s · {txt[m['total']]}", font=fnt, fill=col[m["total"]])
            dr.text((x0 + 2, y0 + 18), f"{m['sale'][-20:]} | {m['entra'][:20]}", font=fch, fill=(220, 220, 220))
            for j, fi in enumerate((f - 1, f)):
                if fi not in F:
                    continue
                a = Image.fromarray(F[fi])
                im.paste(a.resize((tw, th)), (x0 + j * (tw + 4), y0 + 38))
                if C is not None and f < len(C):
                    ref = C[f - 1] if not np.isnan(C[f - 1][1]) else C[f]
                    if not np.isnan(ref[1]):
                        cx, cy, alto = ref[1:4]
                        r = 0.9 * alto / 2                  # mismo recorte en los dos: el salto se ve
                        box = [int((cx - r) / 2), int((cy - r) / 2), int((cx + r) / 2), int((cy + r) / 2)]
                        im.paste(a.crop(box).resize((cara, cara)), (x0 + j * (tw + 4), y0 + 40 + th))
        p = sal / f"pares_{h0 // por_hoja + 1}.jpg"
        im.save(p, quality=85)
        hojas.append(p)
    return hojas


def hoja_audio(V, filas, texto, sal, por_hoja=15, cols=3):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    hojas = []
    for h0 in range(0, len(filas), por_hoja):
        grupo = filas[h0:h0 + por_hoja]
        rows = math.ceil(len(grupo) / cols)
        fig, ax = plt.subplots(rows * 2, cols, figsize=(cols * 6, rows * 3.6), gridspec_kw={"height_ratios": [1, 0.8] * rows})
        ax = np.atleast_2d(ax)
        tope = V.piso + 50
        for k, m in enumerate(grupo):
            r, cc = 2 * (k // cols), k % cols
            c = m["t"]
            i0, i1 = max(0, V.i(c - VENTANA)), min(len(V.db), V.i(c + VENTANA))
            a = ax[r, cc]
            a.plot(np.arange(i0, i1) * H - c, V.db[i0:i1], lw=0.8, color="k")
            pa, pd = V.pisos(c)                       # piso de cada lado: punteado = callado, naranja = voz
            for x0, x1, p in ((-VENTANA, 0, pa), (0, VENTANA, pd)):
                a.hlines(p + CALLADO, x0, x1, color="gray", lw=0.5, ls=":"); a.hlines(p + VOZ, x0, x1, color="orange", lw=0.6)
            a.axvline(0, color="red", lw=0.8)
            a.axvspan(-m["aire_sale_s"], m["aire_entra_s"], color="red", alpha=0.08)
            for w in texto or []:
                if w["f"] > c - VENTANA and w["t"] < c + VENTANA:
                    a.text((w["t"] + w["f"]) / 2 - c, tope - 4, w["w"], ha="center", fontsize=7, color="blue")
            a.set_xlim(-VENTANA, VENTANA); a.set_ylim(V.piso - 6, tope)
            a.set_title(f"{m['n']} · {c:.2f}s · {m['total']}  unión {m['union_s']:.3f}", fontsize=9)
            a.tick_params(labelsize=6)
            b = ax[r + 1, cc]
            seg = V.x[int(max(0, c - VENTANA) * SR):int((c + VENTANA) * SR)]
            f, t, S = signal.spectrogram(seg, SR, nperseg=512, noverlap=448)
            b.pcolormesh(t - min(VENTANA, c), f / 1000, 10 * np.log10(S + 1e-12), shading="auto", cmap="magma", vmin=-110, vmax=-40)
            b.set_ylim(0, 10); b.axvline(0, color="cyan", lw=0.6); b.set_xlim(-VENTANA, VENTANA); b.tick_params(labelsize=6)
        for k in range(len(grupo), rows * cols):
            ax[2 * (k // cols), k % cols].axis("off"); ax[2 * (k // cols) + 1, k % cols].axis("off")
        fig.tight_layout()
        p = sal / f"audio_{h0 // por_hoja + 1}.jpg"
        fig.savefig(p, dpi=70); plt.close(fig)
        hojas.append(p)
    return hojas


if __name__ == "__main__":
    main()
