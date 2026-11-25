#!/usr/bin/env python3
"""Mide un reel editado: cortes, cara (zoom y encuadre), luz, efectos de sonido y musica.

Uso:  python medir.py <video.mp4> <out_dir> [--sin-demucs]

Deja en <out_dir>/<stem>/:
  medidas.json   todo lo medido
  linea.txt      linea de tiempo legible: palabras + cortes + sfx + cara
  linea_fondo.txt  lo que NO es edicion (03/10/26): golpes de la musica y los SFX de linea.txt que caen en uno;
                 medidas_nuevas.py le suma el texto del fondo (OCR). Se lee junto con linea.txt
  hoja_XX.jpg    hojas de contacto a 4 cps con el tiempo en cada cuadro
  stems/         vocals / drums / bass / other de Demucs (htdemucs)
Necesita el python de ~/.local/share/demucs-venv (numpy<2, cv2, soundfile, scipy, demucs).
"""
from __future__ import annotations

import json, subprocess, sys
from pathlib import Path

import cv2
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import median_filter, percentile_filter
from scipy.signal import find_peaks

DEMUCS = str(Path.home() / ".local/share/demucs-venv/bin/demucs")
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def probe(v: Path) -> dict:
    o = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", str(v)]))
    vs = [s for s in o["streams"] if s["codec_type"] == "video"][0]
    n, d = map(int, vs["r_frame_rate"].split("/"))
    return {"dur": float(o["format"]["duration"]), "fps": n / d, "w": vs["width"], "h": vs["height"]}


# ---------------------------------------------------------------- imagen
def medir_imagen(v: Path, info: dict) -> dict:
    W, H = 360, 640
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(v), "-vf", f"scale={W}:{H}",
                          "-pix_fmt", "gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    fps = info["fps"]
    luma, dif, hdif, caras = [], [], [], []
    prev = prevh = None
    i = 0
    while True:
        buf = p.stdout.read(W * H)
        if len(buf) < W * H:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W)
        chico = f[::4, ::4].astype(np.float32)
        h = np.histogram(f, 32, (0, 256))[0].astype(np.float32); h /= h.sum() + 1e-9
        luma.append(float(chico.mean()))
        dif.append(float(np.abs(chico - prev).mean()) if prev is not None else 0.0)
        hdif.append(float(0.5 * np.abs(h - prevh).sum()) if prevh is not None else 0.0)
        prev, prevh = chico, h
        if i % 2 == 0:
            fs = casc.detectMultiScale(f, 1.1, 5, minSize=(28, 28))
            if len(fs):
                x, y, w, hh = max(fs, key=lambda r: r[2] * r[3])
                caras.append([round(i / fps, 3), round((x + w / 2) / W, 3), round((y + hh / 2) / H, 3), round(hh / H, 3)])
            else:
                caras.append([round(i / fps, 3), None, None, 0.0])
        i += 1
    p.wait()
    dif, hdif, luma = np.array(dif), np.array(hdif), np.array(luma)
    # corte = salto de histograma o de diferencia muy por encima del entorno
    base = median_filter(dif, size=15) + 1.0
    score = np.maximum(dif / base, hdif * 12)
    pk, _ = find_peaks(score, height=4.0, distance=max(2, int(fps * 0.08)))
    cortes = [{"t": round(k / fps, 3), "score": round(float(score[k]), 1), "dif": round(float(dif[k]), 1),
               "hist": round(float(hdif[k]), 2)} for k in pk]
    # destellos: luma sube >25 y vuelve en <0,3 s
    fl, _ = find_peaks(luma - median_filter(luma, size=int(fps * 0.6) | 1), height=25, distance=int(fps * 0.2))
    flashes = [{"t": round(k / fps, 3), "luma": round(float(luma[k]), 1)} for k in fl]
    return {"n_frames": i, "luma": [round(x, 1) for x in luma[:: max(1, int(fps / 10))]],
            "movimiento": [round(x, 2) for x in dif[:: max(1, int(fps / 10))]],
            "cortes": cortes, "flashes": flashes, "caras": caras}


# ---------------------------------------------------------------- sonido
def db(x):
    return 20 * np.log10(np.maximum(x, 1e-6))


def rms_frames(y: np.ndarray, sr: int, hop: int) -> np.ndarray:
    n = len(y) // hop
    y = y[: n * hop].reshape(n, hop)
    return np.sqrt((y ** 2).mean(1))


def separar(v: Path, out: Path) -> Path:
    stems = out / "stems"
    if (stems / "vocals.wav").exists():
        return stems
    stems.mkdir(parents=True, exist_ok=True)
    wav = out / "audio.wav"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(v), "-vn", "-ac", "2", "-ar", "44100", str(wav)], check=True)
    subprocess.run([DEMUCS, "-d", "mps", "-n", "htdemucs", "-o", str(out / "_dm"), str(wav)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    d = next((out / "_dm" / "htdemucs").iterdir())
    for s in ("vocals", "drums", "bass", "other"):
        (d / f"{s}.wav").rename(stems / f"{s}.wav")
    return stems


def medir_sonido(v: Path, out: Path) -> dict:
    stems = separar(v, out)
    ld = {s: sf.read(stems / f"{s}.wav")[0] for s in ("vocals", "drums", "bass", "other")}
    sr = sf.info(stems / "vocals.wav").samplerate
    mono = {s: (a.mean(1) if a.ndim == 2 else a) for s, a in ld.items()}
    hop = sr // 100  # 10 ms
    voz = db(rms_frames(mono["vocals"], sr, hop))
    acc_sig = mono["drums"] + mono["bass"] + mono["other"]
    acc = db(rms_frames(acc_sig, sr, hop))
    stem_db = {s: db(rms_frames(mono[s], sr, hop)) for s in ("drums", "bass", "other")}
    hablando = voz > (np.percentile(voz, 95) - 20)
    voz_med = float(np.median(voz[hablando])) if hablando.any() else -60.0
    # colchon de musica = percentil 20 del acompañamiento en 2 s
    cama = percentile_filter(acc, 20, size=200)
    # flujo espectral del acompañamiento
    nfft = 2048
    win = np.hanning(nfft)
    nfr = (len(acc_sig) - nfft) // hop
    frames = np.lib.stride_tricks.as_strided(acc_sig, shape=(nfr, nfft), strides=(acc_sig.strides[0] * hop, acc_sig.strides[0]))
    S = np.abs(np.fft.rfft(frames * win, axis=1)) + 1e-9
    L = np.log(S)
    flux = np.r_[0, np.maximum(L[1:] - L[:-1], 0).mean(1)]
    freqs = np.fft.rfftfreq(nfft, 1 / sr)
    cent = (S * freqs).sum(1) / S.sum(1)
    flat = np.exp(L.mean(1)) / S.mean(1)
    low = S[:, freqs < 150].sum(1) / S.sum(1)
    fmed = median_filter(flux, size=51)
    fmad = median_filter(np.abs(flux - fmed), size=51) + 1e-6
    z = (flux - fmed) / fmad
    m = min(len(z), len(acc))
    pk, _ = find_peaks(z[:m], height=6, distance=8)
    eventos = []
    for k in pk:
        sobre = acc[k: k + 5].max() - cama[k]
        if sobre < 5 or acc[k: k + 5].max() < -50:
            continue
        # fin: vuelve a 3 dB de la cama o 2,5 s
        e = k
        while e < min(m - 1, k + 250) and acc[e] > cama[e] + 3:
            e += 1
        seg = slice(k, max(e, k + 3))
        dur = (e - k) / 100
        # el pico puede llegar tarde (riser): buscar maximo
        kp = k + int(np.argmax(acc[seg]))
        c0, c1 = float(np.median(cent[k:k + 3])), float(np.median(cent[max(k, e - 3):max(e, k + 3)]))
        dom = max(("drums", "bass", "other"), key=lambda s: stem_db[s][kp])
        fl, lo = float(np.median(flat[seg])), float(np.median(low[seg]))
        ataque = (kp - k) / 100
        if dur < 0.09 and c0 > 2500:
            tipo = "click/tick"
        elif lo > 0.45:
            tipo = "golpe grave (boom/impacto)"
        elif ataque > 0.4 and dur > 0.6:
            tipo = "riser/subida"
        elif fl > 0.25 and 0.12 <= dur <= 1.2:
            tipo = "whoosh (ruido)"
        elif fl < 0.08 and dur > 0.2:
            tipo = "tonal (ding/campana/pop)"
        else:
            tipo = "golpe/pop"
        eventos.append({"t": round(k / 100, 2), "pico_t": round(kp / 100, 2), "dur": round(dur, 2),
                        "sobre_cama_db": round(float(sobre), 1), "vs_voz_db": round(float(acc[kp] - voz_med), 1),
                        "centroide_hz": [round(c0), round(c1)], "planitud": round(fl, 2), "graves": round(lo, 2),
                        "stem": dom, "tipo": tipo, "durante_voz": bool(voz[k] > voz_med - 12)})
    # tempo del colchon (autocorrelacion del flujo de drums+bass)
    ritmo = db(rms_frames(mono["drums"] + mono["bass"], sr, hop))
    env = np.maximum(np.diff(ritmo, prepend=ritmo[0]), 0)
    env = env - env.mean()
    ac = np.correlate(env, env, "full")[len(env) - 1:]
    lags = np.arange(len(ac))
    ok = (lags >= 100 * 60 / 180) & (lags <= 100 * 60 / 70)
    bpm = round(6000 / lags[ok][np.argmax(ac[ok])], 1) if ok.any() and ac[0] > 0 else None
    # huecos de musica: la cama cae >10 dB bajo su mediana por >0,3 s
    cmed = float(np.median(cama))
    bajo = cama < cmed - 10
    huecos, i = [], 0
    while i < len(bajo):
        if bajo[i]:
            j = i
            while j < len(bajo) and bajo[j]:
                j += 1
            if j - i >= 30:
                huecos.append([round(i / 100, 2), round(j / 100, 2)])
            i = j
        else:
            i += 1
    return {"voz_mediana_db": round(voz_med, 1), "cama_mediana_db": round(cmed, 1),
            "musica_bajo_voz_db": round(voz_med - cmed, 1), "bpm_aprox": bpm, "huecos_musica": huecos,
            "eventos_sfx": eventos,
            "voz_db_10hz": [round(float(x), 1) for x in voz[::10]],
            "cama_db_10hz": [round(float(x), 1) for x in cama[::10]]}


# ---------------------------------------------------------------- hojas
def hojas(v: Path, out: Path, info: dict, cps: float = 4.0, cols: int = 10, filas: int = 5):
    tmp = out / "_fr"
    tmp.mkdir(exist_ok=True)
    cw = 216
    ch = int(round(cw * info["h"] / info["w"] / 2) * 2)  # respeta la proporcion (hay reels 4:3)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(v), "-vf", f"fps={cps},scale={cw}:{ch}",
                    str(tmp / "%05d.jpg")], check=True)
    fr = sorted(tmp.glob("*.jpg"))
    font = ImageFont.truetype(FONT, 18)
    por = cols * filas
    for n in range(0, len(fr), por):
        lote = fr[n:n + por]
        hoja = Image.new("RGB", (cols * 218, filas * (ch + 2)), "black")
        for j, f in enumerate(lote):
            im = Image.open(f)
            t = (n + j) / cps
            d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 64, 22], fill="yellow")
            d.text((3, 1), f"{t:5.2f}", fill="black", font=font)
            hoja.paste(im, ((j % cols) * 218, (j // cols) * (ch + 2)))
        hoja.save(out / f"hoja_{n // por + 1:02d}.jpg", quality=82)
    for f in fr:
        f.unlink()
    tmp.rmdir()


# ---------------------------------------------------------------- linea de tiempo
def linea(out: Path, med: dict, palabras: dict | None):
    ev = []
    if palabras:
        for w in palabras.get("words", []):
            ev.append((w["start"], f"      {w['word'].strip()}"))
    for c in med["imagen"]["cortes"]:
        ev.append((c["t"], f"  ✂ CORTE score {c['score']} (hist {c['hist']})"))
    for f in med["imagen"]["flashes"]:
        ev.append((f["t"], f"  ☀ DESTELLO luma {f['luma']}"))
    for e in med.get("sonido", {}).get("eventos_sfx", []):
        ev.append((e["t"], f"  ♪ SFX {e['tipo']} dur {e['dur']}s +{e['sobre_cama_db']}dB sobre cama, {e['vs_voz_db']}dB vs voz, "
                           f"{e['centroide_hz'][0]}→{e['centroide_hz'][1]} Hz, {e['stem']}"))
    # cara: resumir cambios de tamaño >15 % o aparicion/desaparicion
    prev = None
    for t, x, y, h in med["imagen"]["caras"]:
        est = "sin cara" if not h else f"cara h={h:.2f} x={x:.2f} y={y:.2f}"
        if prev is None or (not h) != (not prev[3]) or (h and prev[3] and abs(h - prev[3]) / prev[3] > 0.15):
            ev.append((t, f"  ☺ {est}"))
            prev = (t, x, y, h)
    ev.sort(key=lambda e: e[0])
    with open(out / "linea.txt", "w") as f:
        for t, s in ev:
            f.write(f"{t:6.2f} {s}\n")


# ---------------------------------------------------------------- linea_fondo.txt (03/10/26)
CAB_FONDO = "# linea_fondo.txt: lo que NO es edicion, para descontarlo al leer linea.txt"


def golpes_musica(stems: Path, bpm) -> list:
    """Golpes de la musica: subidas de drums+bass (10 ms) que caen en el pulso del colchon (otro golpe a media, una,
    una y media o dos negras, +-40 ms). Un golpe suelto, fuera del pulso, puede ser un efecto: no se lista."""
    if not bpm:
        return []
    a = None
    for s in ("drums", "bass"):
        y, sr = sf.read(stems / f"{s}.wav")
        y = y.mean(1) if y.ndim == 2 else y
        a = y if a is None else a[:min(len(a), len(y))] + y[:min(len(a), len(y))]
    env = db(rms_frames(a, sr, sr // 100))
    sube = np.r_[np.zeros(3), env[3:] - np.minimum.reduce([env[:-3], env[1:-2], env[2:-1]])]
    techo = np.percentile(env, 95)
    pk, _ = find_peaks(sube, height=6, distance=8)
    pk = [k for k in pk if env[k:k + 5].max() > techo - 18]
    t = np.array(pk) / 100
    p = 60 / bpm
    res = []
    for k, ti in zip(pk, t):
        d = np.abs(t - ti)
        if any(np.any(np.abs(d - m * p / 2) <= 0.04) for m in (1, 2, 3, 4)):
            res.append((round(float(ti), 2), round(float(sube[k]), 1)))
    return res


def linea_fondo(out: Path, med: dict):
    """Nuevo archivo, aparte de linea.txt (que no cambia): los golpes de la musica y los SFX de linea.txt que caen en
    uno (el detector cuenta golpes de la musica como efectos: informe de errores frecuentes, 03/10/26).
    medidas_nuevas.py le suma el texto del fondo que lee el OCR."""
    s = med.get("sonido", {})
    ev, nota = [], ""
    if not s:
        nota = "sin sonido medido (--sin-demucs): sin golpes de la musica"
    elif not (out / "stems" / "drums.wav").exists():
        nota = "sin stems/drums.wav: sin golpes de la musica"
    else:
        g = golpes_musica(out / "stems", s.get("bpm_aprox"))
        tg = np.array([x[0] for x in g])
        for ti, dbs in g:
            ev.append((ti, f"  ♫ GOLPE de la musica (drums+bass, +{dbs} dB)"))
        # con musica densa cualquier instante cae cerca de un golpe (Daniel Do, 122 bpm: 40 %): se avisa
        azar = float(np.mean([np.min(np.abs(tg - t)) <= 0.05 for t in np.arange(0, med.get("dur", 0), 0.01)])) \
            if len(tg) and med.get("dur") else 0.0
        que = "probable musica, no efecto" if azar < 0.25 else "puede ser musica (musica densa, confirmar de oido)"
        en = 0
        for e in s.get("eventos_sfx", []):
            d = float(np.min(np.abs(tg - e["t"]))) if len(tg) else 9.0
            if d <= 0.05:
                en += 1
                ev.append((e["t"], f"  ♪≈ SFX {e['tipo']} de linea.txt cae en un golpe de la musica (a {d:.2f} s): "
                                   f"{que}"))
        nota = (f"musica a ~{s.get('bpm_aprox')} bpm: {len(g)} golpes en el pulso; {en} de "
                f"{len(s.get('eventos_sfx', []))} SFX de linea.txt caen en un golpe "
                f"(al azar caeria el {azar:.0%})") if g else \
               f"sin pulso de musica medible (bpm {s.get('bpm_aprox')})"
    ev.sort(key=lambda e: e[0])
    cab = [CAB_FONDO,
           "# ♫ golpe de la musica · ♪≈ SFX que cae en un golpe (probable musica) · ▭ FONDO texto del fondo (OCR)",
           f"# {nota}"]
    (out / "linea_fondo.txt").write_text("\n".join(cab + [f"{t:6.2f} {x}" for t, x in ev]) + "\n")


def main():
    v, od = Path(sys.argv[1]), Path(sys.argv[2])
    out = od / v.stem
    out.mkdir(parents=True, exist_ok=True)
    info = probe(v)
    med = {"video": v.name, **info}
    med["imagen"] = medir_imagen(v, info)
    if "--sin-demucs" not in sys.argv:
        med["sonido"] = medir_sonido(v, out)
    (out / "medidas.json").write_text(json.dumps(med, ensure_ascii=False))
    pal = od.parent / "palabras" / f"{v.stem}.json"
    linea(out, med, json.loads(pal.read_text()) if pal.exists() else None)
    try:  # salida nueva (03/10/26): si falla, lo de siempre sigue igual
        linea_fondo(out, med)
    except Exception as e:
        print(f"AVISO linea_fondo.txt no se pudo escribir: {e}", file=sys.stderr)
    if not list(out.glob("hoja_*.jpg")):
        hojas(v, out, info)
    s = med.get("sonido", {})
    print(f"OK {v.stem}: {info['dur']:.1f}s, {len(med['imagen']['cortes'])} cortes, "
          f"{len(s.get('eventos_sfx', []))} sfx, musica {s.get('musica_bajo_voz_db')} dB bajo la voz, bpm {s.get('bpm_aprox')}")


if __name__ == "__main__":
    main()
