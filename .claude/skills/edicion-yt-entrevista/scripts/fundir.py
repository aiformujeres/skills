#!/usr/bin/env python3
"""Fundido cruzado (potencia constante) en uniones elegidas de tmp/voz.wav, sin cambiar la duración. Para cortes dentro
de un audio con música de fondo: el fundido de 8 ms de cortar.py deja un hueco y la música salta. Correr DESPUÉS de
cortar.py y ANTES de control_cortes.py. Reconstruye el audio del crudo igual que cortar.py (mismo -ss y -t).
uso: python fundir.py <T> <ms> <hasta_crudo_1> [<hasta_crudo_2> ...] [--entra <ms>]   (fin de la pieza que se une con
     la siguiente). --entra: la pieza que entra sube más lento (desde la mitad del fundido hasta <ms> después de la
     unión), para que el aire con música antes de la palabra no cuente como voz; tiene que terminar antes del ataque.
     --entra-desde <ms>: la pieza que entra queda muda hasta <ms> después de la unión y sube en --entra ms (corte que
     entra en el hueco corto antes de una palabra con música debajo: 3.a vuelta, 'experiencia. | Yo', 19/10)."""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
T = Path(sys.argv[1]); D = float(sys.argv[2]) / 2000; a_ = sys.argv[3:]
ENTRA, DESDE = 0.0, 0.0
if "--entra-desde" in a_:
    k = a_.index("--entra-desde"); DESDE = float(a_[k + 1]) / 1000; a_ = a_[:k] + a_[k + 2:]
if "--entra" in a_:
    k = a_.index("--entra"); ENTRA = float(a_[k + 1]) / 1000; a_ = a_[:k] + a_[k + 2:]
fines = [float(a) for a in a_]
plan = json.load(open(T / "plan.json")); c = json.load(open(T / "tmp/cortes.json")); pz = c["piezas"]
SR = 48000; crudo = T / plan["crudo"]
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(crudo)]))
A0 = max(0.0, plan["piezas"][0]["desde"] - 2.0); A1 = min(dur, plan["piezas"][-1]["hasta"] + 2.0)
x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{A0:.3f}", "-t", f"{A1 - A0:.3f}", "-i", str(crudo),
                                  "-map", "0:a:0", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
v, sr = sf.read(str(T / "tmp/voz.wav"), dtype="float32"); assert sr == SR
n = int(round(D * SR)); g = np.linspace(0, np.pi / 2, 2 * n, dtype=np.float32)[:, None]
for k in range(len(pz) - 1):
    a, b = pz[k], pz[k + 1]
    if not any(abs(a["hasta"] - f) < 0.02 for f in fines):
        continue
    ia = int(round((a["hasta"] - A0) * SR)); ib = int(round((b["desde"] - A0) * SR))
    s = sum(int(round((p["hasta"] - p["desde"]) * SR)) for p in pz[:k + 1])   # muestra de la unión en voz.wav
    # control: lo que dejó cortar.py coincide con el crudo lejos de la rampa
    err = np.abs(v[s + 2 * n:s + 2 * n + 200] - x[ib + 2 * n:ib + 2 * n + 200]).max()
    sigue_a = x[ia - n:ia + n]; antes_b = x[ib - n:ib + n]
    if DESDE:                                           # muda hasta s+DESDE, sube en ENTRA
        d0, m = int(round(DESDE * SR)), max(1, int(round(ENTRA * SR)))
        ge = np.concatenate([np.zeros(n + d0, np.float32), np.sin(np.linspace(0, np.pi / 2, m, dtype=np.float32))])[:, None]
        m = d0 + m
    else:
        m = max(n, int(round(ENTRA * SR)))              # la que entra sube en [s-n, s+m]
        ge = np.sin(np.linspace(0, np.pi / 2, n + m, dtype=np.float32))[:, None]
    v[s - n:s + m] = x[ib - n:ib + m] * ge
    v[s - n:s + n] += sigue_a * np.cos(g)
    print(f"unión {b['sal']:.3f} s (crudo {a['hasta']:.3f} -> {b['desde']:.3f}): fundido {2 * n / SR * 1000:.0f} ms, error de alineación {err:.1e}")
sf.write(str(T / "tmp/voz.wav"), v, SR, subtype="PCM_24")
