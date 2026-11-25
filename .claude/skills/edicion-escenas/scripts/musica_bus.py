#!/usr/bin/env python3
"""Bus de música de edicion-escenas: tema del catálogo libre, hook mudo, entra con fundido de 12 cuadros, ducking 4 dB,
EQ -3 dB en 2,5 kHz, 15,5 LU bajo la voz mientras habla y calla antes del remate (LISTA_COMUN 5).
uso: ~/.local/share/demucs-venv/bin/python musica_bus.py <T> <tema> --entra S --calla S [--desde S] [--lu 15.5]
  --entra: segundo del video donde entra (la primera escena); --calla: donde terminó de bajar (antes del remate)
  --desde: segundo del tema (por defecto musica.tramo_parejo). Deja <T>/escenas/musica_bus.wav y <T>/tmp/musica_bus.wav.
Antes: musica.py chequear <tema> --ruta <T>; después: musica.py registrar.
"""
import subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf

sys.path.insert(0, str(Path.home() / "Claude-bases/musica-sin-copyright"))
import musica as MU  # noqa: E402

a = sys.argv[1:]
T, tema = Path(a[0]).resolve(), a[1]
op = lambda k, d=None: float(a[a.index(k) + 1]) if k in a else d
entra, calla, lu = op("--entra"), op("--calla"), op("--lu", 15.5)
C = T / "escenas"; SR = MU.SR; FPS = 30
voz = MU.leer(C / "voz.wav"); n = len(voz)
desde = op("--desde")
if desde is None:
    desde = MU.tramo_parejo(tema, n / SR)[0]
src = MU.ruta(tema)
eq = T / "tmp/musica_eq.wav"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{desde:.3f}", "-i", str(src), "-t", f"{n / SR + 1:.3f}",
                "-af", "equalizer=f=2500:t=q:w=1.0:g=-3", "-ac", "2", "-ar", str(SR), str(eq)], check=True)
m = MU.leer(eq)[:n]
m = np.concatenate([m, np.zeros((n - len(m), 2), np.float32)]) if len(m) < n else m
env = np.zeros(n, np.float32)
i0, i1 = int(entra * SR), int((entra + 12 / FPS) * SR)          # fundido de 12 cuadros
fin1 = int(calla * SR); fin0 = fin1 - int(1.0 * SR)             # baja en 1 s y calla antes del remate
env[i0:i1] = np.linspace(0, 1, i1 - i0); env[i1:fin0] = 1; env[fin0:fin1] = np.linspace(1, 0, fin1 - fin0)
# la música arranca desde `desde` en el segundo `entra` (no desde el 0 del video)
m = np.concatenate([np.zeros((i0, 2), np.float32), m[: n - i0]])
m *= (env * MU.ducking(voz, n))[:, None]
for _ in range(4):
    r = MU.medir(voz, m)
    if r["dif"] is None:
        sys.exit("la música no suena mientras habla")
    m *= 10 ** ((r["dif"] - lu) / 20)
r = MU.medir(voz, m)
print(MU.texto_medida(r), f"(tema {tema} desde {desde:.1f} s, entra {entra} s, calla {calla} s)")
for p in (C / "musica_bus.wav", T / "tmp/musica_bus.wav"):
    sf.write(p, m, SR, subtype="FLOAT")
