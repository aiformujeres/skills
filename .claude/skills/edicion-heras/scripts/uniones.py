#!/usr/bin/env python3
"""Busca trabas en las uniones (30/09/26). Whisper no las oye (limpia las repeticiones), asi que se buscan en el
audio del crudo: en el borde de cada pieza, un silencio seguido de algo que vuelve a sonar es el arranque de otra
toma que se colo ("im-implementar"), o un pedazo de la anterior al principio.

uso: python uniones.py <carpeta_video> [<carpeta_video> ...]     (lee crudo/crudo.mov, palabras/ y salida/cortes.txt)
"""
import glob, json, subprocess, sys
from pathlib import Path
import numpy as np

UMBRAL = -48.0      # dB, el mismo del motor
BORDE = 0.30        # s que se miran en cada punta de la pieza


def energia(crudo):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(crudo), "-map", "0:a:0", "-ac", "1",
                                      "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    n = 160
    return 20 * np.log10(np.sqrt((x[: len(x) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-9)


def revisar(T):
    T = Path(T)
    e = energia(T / "crudo/crudo.mov")
    pal = json.load(open(glob.glob(str(T / "palabras/*.json"))[0]))["words"]
    pz = []
    for l in (T / "salida/cortes.txt").read_text().splitlines():
        if "crudo" in l:
            o = float(l.split()[0])
            a, b = [float(v) for v in l.split("crudo")[1].split("(")[0].split("-") if v.strip()]
            pz.append((o, a, b))
    hallazgos = []
    med = float(np.median(e[e > UMBRAL]))
    for o, a, b in pz:
        # final: la pieza termina EN PLENO SONIDO y antes hubo un silencio de 50 ms o mas: lo ultimo es el arranque de
        # otra cosa (en el 06: "campañas" [silencio] "e imple-" y corte)
        k1 = int(b * 100) - 1
        if 0 <= k1 < len(e) and e[k1] > max(UMBRAL + 6, med - 22):
            ven = e[int((b - 0.35) * 100): k1 + 1]
            q = np.where(ven <= UMBRAL + 4)[0]
            if len(q) >= 4:
                corridas = np.split(q, np.where(np.diff(q) > 1)[0] + 1)
                larga = [c for c in corridas if len(c) >= 4]
                if larga:
                    t = b - 0.35 + (larga[-1][-1] + 1) / 100
                    hallazgos.append((o + (t - a), "se cuela al final", t, b))
        # principio: arranca EN PLENO SONIDO, hay un silencio de 50 ms o mas y recien despues lo que va
        k0 = int(a * 100)
        if 0 <= k0 < len(e) and e[k0] > max(UMBRAL + 6, med - 22):
            ven = e[k0: int((a + 0.35) * 100)]
            q = np.where(ven <= UMBRAL + 4)[0]
            if len(q) >= 4:
                corridas = np.split(q, np.where(np.diff(q) > 1)[0] + 1)
                larga = [c for c in corridas if len(c) >= 4]
                if larga:
                    t = a + larga[0][0] / 100
                    hallazgos.append((o, "se cuela al principio", a, t))
    print(f"== {T.name}: {len(hallazgos)} uniones con algo colado")
    for o, tipo, t0, t1 in hallazgos:
        cerca = " ".join(w["word"] for w in pal if t0 - 0.6 <= w["start"] <= t1 + 0.4)
        print(f"   video {o:6.2f} s | {tipo:22} | crudo {t0:.2f}-{t1:.2f} | {cerca}")
    return hallazgos


if __name__ == "__main__":
    for T in sys.argv[1:]:
        revisar(T)
