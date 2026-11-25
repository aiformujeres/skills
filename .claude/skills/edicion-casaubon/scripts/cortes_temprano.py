#!/usr/bin/env python3
"""Control de cortes TEMPRANO: corre kit-cortes apenas termina `heras.py --solo-audio`, antes de cámara, palabras y plan.

uso: python3 cortes_temprano.py <T>
Lee <T>/salida/cortes.txt, <T>/tmp/voz.wav, <T>/tmp/voz_cruda.wav y <T>/tmp/palabras_salida.json (las palabras del motor).
Arma un video de control chico (360p, del crudo según los cortes) y deja <T>/cortes_temprano/informe.md.
Sale 1 si hay algún ❌ (igual que chequear_cortes.py).
"""
import json, re, subprocess, sys, time
from pathlib import Path

import numpy as np
import soundfile as sf

KIT = Path.home() / "Claude-bases/kit-cortes/chequear_cortes.py"
PAD = 3.0
t_ini = time.time()
T = Path(sys.argv[1]).expanduser().resolve()
sal = T / "cortes_temprano"
sal.mkdir(exist_ok=True)
ct = (T / "salida/cortes.txt").read_text()
P = []
for l in ct.splitlines():
    m = re.match(r"\s*([\d.]+)\s+crudo\s+([\d.]+)-\s*([\d.]+)\s*(?:\([\d.]+\))?\s*(\S+\.\w{3,4})?", l)
    if m:
        arch = T / "crudo" / m.group(4) if m.group(4) else T / "crudo/crudo.mov"
        P.append([float(m.group(1)), float(m.group(2)), float(m.group(3)), arch if arch.exists() else T / "crudo/crudo.mov"])
total = float(re.search(r"total\s+([\d.]+)", ct).group(1))

# borde exacto: el mínimo del fundido de 6 ms en voz_cruda.wav (igual que control.py)
vc = T / "tmp/voz_cruda.wav"
if vc.exists():
    x, sr = sf.read(vc, dtype="float32")
    x = np.abs(x if x.ndim == 1 else x[:, 0])
    if abs(len(x) / sr - total) < 0.05:
        env = np.convolve(x, np.ones(int(0.001 * sr)) / int(0.001 * sr), "same")
        for p in P[1:]:
            i0, i1 = int((p[0] - 0.008) * sr), int((p[0] + 0.008) * sr)
            if 0 < i0 < i1 < len(env):
                p[0] = round((i0 + int(np.argmin(env[i0:i1]))) / sr, 4)

# fuente: cada pieza del crudo con PAD a cada lado
SRF, partes, piezas, pos = 48000, [], [], 0.0
for o, a, b, arch in P:
    t0 = a - PAD
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0.0, t0):.4f}", "-t", f"{b - a + 2 * PAD + min(0.0, t0):.4f}",
                        "-i", str(arch), "-vn", "-ac", "1", "-ar", str(SRF), "-f", "f32le", "-"], capture_output=True, check=True)
    y = np.concatenate([np.zeros(int(round(-min(0.0, t0) * SRF)), np.float32), np.frombuffer(r.stdout, np.float32)])
    n = int(round((b - a + 2 * PAD) * SRF)); y = np.concatenate([y, np.zeros(max(0, n - len(y)), np.float32)])[:n]
    partes.append(y); piezas.append([o, round(pos + PAD, 4), round(pos + PAD + b - a, 4)]); pos += n / SRF
sf.write(sal / "fuente_piezas.wav", np.concatenate(partes), SRF)
json.dump(piezas, open(sal / "piezas.json", "w"))

# palabras del motor (tiempo de salida): fin = arranque de la siguiente, tope 0,6 s
W = json.load(open(T / "tmp/palabras_salida.json"))
pal = [{"w": w["w"], "t": w["t"], "f": min(W[i + 1]["t"] if i + 1 < len(W) else w["t"] + 0.4, w["t"] + 0.6)} for i, w in enumerate(W)]
json.dump(pal, open(sal / "palabras_linea.json", "w"), ensure_ascii=False)

# video de control 360p: las piezas del crudo, una detrás de otra (solo para las caras; el veredicto es de audio)
fil, ins = [], []
for k, (o, a, b, arch) in enumerate(P):
    ins += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(arch)]
    fil.append(f"[{k}:v]scale=-2:360,fps=30,setpts=PTS-STARTPTS[v{k}]")
fil.append("".join(f"[v{k}]" for k in range(len(P))) + f"concat=n={len(P)}:v=1:a=0[v]")
video = sal / "control_360p.mp4"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-i", str(T / "tmp/voz.wav"), "-filter_complex", ";".join(fil),
                "-map", "[v]", "-map", f"{len(P)}:a", "-c:v", "h264_videotoolbox", "-b:v", "2M", "-c:a", "aac", "-shortest", str(video)],
               check=True)
t_prep = time.time() - t_ini
r = subprocess.run(["python3", str(KIT), str(video), "--salida", str(sal), "--piezas", str(sal / "piezas.json"),
                    "--voz", str(T / "tmp/voz.wav"), "--texto", str(sal / "palabras_linea.json"),
                    "--fuente", str(sal / "fuente_piezas.wav"), "--desfase", "0"], capture_output=True, text=True)
(sal / "salida.txt").write_text(r.stdout + r.stderr)
print(f"preparar {t_prep:.0f} s, chequear {time.time() - t_ini - t_prep:.0f} s")
inf = (sal / "informe.md").read_text() if (sal / "informe.md").exists() else r.stderr[-800:]
print("\n".join(l for l in inf.splitlines() if "❌" in l or "cortes:" in l)[:3000])
sys.exit(r.returncode)
