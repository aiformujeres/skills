#!/usr/bin/env python3
"""Audio de un tramo de la v2: voz + música de la v1 (13,5 dB bajo la voz) + los efectos del tramo, con el pico de cada
efecto en su cuadro, todo a -14 LUFS / -1 dBTP (loudnorm dos pasadas, lineal). Une con el video mudo.
Los efectos y tiempos salen del mismo .tramo.json que usa la composición (src/v2/comunes/Sonido.tsx):
  {"f0": 354, "dur": 121, "t": {"titulo": 16, "ic": [62, 76]}, "efectos": [{"en": "titulo", "mas": 0, "sfx": "nota_do5", "db": -6}]}
  en = cuadro (número) o tiempo de t ("ic.1" = t.ic[1]); db = nivel del PICO del efecto. t y en son locales (0 = f0),
  o globales de la base 24 si el json tiene "global": true.
uso: ~/.local/share/demucs-venv/bin/python scripts/v2_mezcla.py <tramo.json> <mudo.mp4> <salida.mp4>
     (con dos argumentos usa src/v2/tecnica5s.tramo.json, como antes)
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

P = Path(__file__).resolve().parent.parent
PUB = P / "public"
SR, FPS = 48000, 24
MED = json.load(open(P / "src" / "sonido_medidas.json"))["sfx"]


def eventos(tramo):
    """(cuadro local, efecto, dB del pico) de cada efecto del tramo"""
    out = []
    for e in tramo["efectos"]:
        en = e["en"]
        if isinstance(en, str):
            k, _, i = en.partition(".")
            v = tramo["t"][k]
            en = v[int(i or 0)] if isinstance(v, list) else v
        out.append((en + e.get("mas", 0) - (tramo["f0"] if tramo.get("global") else 0), e["sfx"], e["db"]))
    return out


def leer(path, t0=0.0, dur=None):
    x, sr = sf.read(str(path), always_2d=True, dtype="float32")
    if sr != SR:
        raise SystemExit(f"{path}: {sr} Hz")
    x = x.mean(1) if x.shape[1] > 1 else x[:, 0]
    a = int(round(t0 * SR))
    return x[a:] if dur is None else x[a:a + int(round(dur * SR))]


def rms_voz(x):
    w = int(0.4 * SR)
    v = np.array([np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, len(x) - w, w)])
    return np.median(v[v > 10 ** (-40 / 20)])


def main():
    args = sys.argv[1:]
    if len(args) == 2:
        args = [str(P / "src" / "v2" / "tecnica5s.tramo.json")] + args
    tramo = json.load(open(args[0]))
    mudo, salida = args[1], args[2]
    F0, DUR = tramo["f0"], tramo["dur"]
    t0, d = F0 / FPS, DUR / FPS
    N = int(round(d * SR))
    voz = np.zeros(N, np.float32)
    v = leer(PUB / "base24" / "voz.wav", t0, d)
    voz[:len(v)] = v
    mus = np.zeros(N, np.float32)
    m = leer(PUB / "base24" / "musica" / "musica_v4.wav", t0, d)
    mus[:len(m)] = m
    if np.abs(mus).max() > 0:
        mus *= rms_voz(voz) / (np.sqrt(np.mean(mus ** 2)) + 1e-9) * 10 ** (-13.5 / 20)
    fx = np.zeros(N, np.float32)
    for c, nombre, db in eventos(tramo):
        tmp = Path(tempfile.mkdtemp()) / "e.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(PUB / "sfx" / f"{nombre}.mp3"), "-ac", "1", "-ar", str(SR), str(tmp)], check=True)
        e = leer(tmp)
        e *= 10 ** ((db - MED[nombre]["pico_db"]) / 20)
        ini = int(round((c / FPS - MED[nombre]["pico_s"]) * SR))
        a, b = max(0, ini), min(N, ini + len(e))
        if b > a:
            fx[a:b] += e[a - ini:b - ini]
    mez = voz + mus + fx
    fade = int(0.01 * SR)
    mez[:fade] *= np.linspace(0, 1, fade)
    mez[-fade:] *= np.linspace(1, 0, fade)
    tmpd = Path(tempfile.mkdtemp())
    sf.write(tmpd / "m.wav", mez, SR)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmpd / "m.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(re.findall(r"\{[^{}]+\}", r)[-1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mudo, "-i", str(tmpd / "m.wav"), "-af", af, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", salida], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", salida, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1]
    print(f"{salida}: {i} LUFS, pico {tp} dBTP, medido antes {j['input_i']} LUFS")


if __name__ == "__main__":
    main()
