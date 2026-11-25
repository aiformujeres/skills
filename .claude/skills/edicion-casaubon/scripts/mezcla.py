#!/usr/bin/env python3
"""Audio en estilo Casaubon: la voz y la música del motor de edicion-heras (hook sin música, 14-18 LU bajo la voz con
ducking, hueco antes del remate; Rolón deja la música 14,8 LU abajo y la hace entrar con la primera pantalla de color) + los
pocos efectos de datos.json (clicks en las palabras solas, golpe donde entra la música, algún riser, brillo en el CTA).

uso: ~/.local/share/demucs-venv/bin/python mezcla.py <T>/casaubon      -> mezcla.wav a -14 LUFS"""
import json, re, subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path.home() / "Claude-bases/musica-sin-copyright"))
import musica as MU  # noqa: E402  (medición en LU compartida con control.py y edicion-franja)

AQUI = Path(sys.argv[1]).expanduser().resolve()
SFX_DIR = Path.home() / ".claude/skills/edicion-heras/sfx"
SR = 48000
D = json.load(open(AQUI / "remotion/src/datos.json"))
n = int(D["n"] / D["fps"] * SR)


def leer(p):
    # la de musica.py: un mono va entero a los dos canales (con '-ac 2' la voz mono quedaba 3 dB más baja que lo medido)
    return MU.leer(p).astype(np.float32)


def lufs(x):
    sf.write(AQUI / "_tmp.wav", x, SR)
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", str(AQUI / "_tmp.wav"), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


def ajustar(x):
    x = x[:n]
    return np.pad(x, ((0, n - len(x)), (0, 0))) if len(x) < n else x


voz = ajustar(leer(AQUI / "voz.wav"))
if (AQUI / "musica_bus.wav").exists():
    mus = ajustar(leer(AQUI / "musica_bus.wav"))
else:
    print("AVISO: no hay musica_bus.wav: la mezcla sale sin música")
    mus = np.zeros_like(voz)
mus[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))[:, None]
efx = np.zeros((n, 2), np.float32)
cache = {}
for e in D["sfx"]:
    s = cache.setdefault(e["f"], leer(SFX_DIR / e["f"]))
    s = s / (np.abs(s).max() + 1e-9) * 10 ** (e["db"] / 20)
    if "fin" in e:
        # "fin": el efecto TERMINA en fin y dura desde t (un riser que llega al corte). Se usa la cola del archivo, con un
        # fundido de entrada de 20 ms (antes sonaba el archivo entero: el riser de 10 s quedaba debajo de la voz).
        largo = max(0.05, e["fin"] - e.get("t", e["fin"] - len(s) / SR))
        s = s[-int(largo * SR):].copy()
        k = min(len(s), int(0.02 * SR))
        s[:k] *= np.linspace(0, 1, k)[:, None]
        t0 = e["fin"] - len(s) / SR
    else:
        t0 = e["t"]
    if t0 < 0:
        s, t0 = s[int(-t0 * SR):], 0.0
    i = int(t0 * SR)
    kk = min(len(s), n - i)
    if kk > 0:
        efx[i:i + kk] += s[:kk]
mix = voz + mus + efx
sf.write(AQUI / "mezcla_pre.wav", mix, SR)
g = -14.0 - lufs(mix)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(AQUI / "mezcla_pre.wav"), "-af",
                f"volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled", "-ar", str(SR),
                str(AQUI / "mezcla.wav")], check=True)
suena = np.abs(mus).max(1) > 1e-4
print(f"{MU.texto_medida(MU.medir(voz, mus)) if suena.any() else 'música: no hay'}"
      f" | entra en {np.argmax(suena) / SR if suena.any() else 0:.1f} s | final {lufs(leer(AQUI / 'mezcla.wav')):.1f} LUFS")
