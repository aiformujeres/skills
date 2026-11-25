"""Paso 10 (lo llama render.sh): voz y música del corte de edicion-heras (trabajo/voz.wav y musica_bus.wav) más los
efectos del plan (trabajo/efectos.json: [cuadro, sonido de edicion-heras/sfx, dB bajo el pico de la voz]; el pico del
sonido cae en el cuadro). Estilo inmenta: casi sin sonido agregado. Deja trabajo/audio.wav a -14 LUFS y lo junta con
trabajo/video.mp4 en salida/<nombre>.mp4.
source "$T/config.sh" && python mezcla.py "<nombre>"
MUESTRA=<seg> (lo pone render.sh): junta trabajo/muestra.mp4 en vez de video.mp4 y corta en esos segundos; el audio.wav
sale entero igual."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, soundfile as sf
from comun import T, N, FPS

SR, DUR = 48000, N / FPS
SFX = os.path.expanduser("~/.claude/skills/edicion-heras/sfx")
NOMBRE = sys.argv[1] if len(sys.argv) > 1 else "video"

def leer(f, t0=0.0, dur=None):
    a = ["ffmpeg", "-nostdin", "-v", "error", "-ss", str(t0), "-i", str(f)] + (["-t", str(dur)] if dur else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()

n = int(DUR * SR)
voz = leer(T / "trabajo/voz.wav", 0, DUR)[:n]
mezcla = np.zeros((n, 2), np.float32); mezcla[:len(voz)] += voz
if (T / "trabajo/musica_bus.wav").exists():
    mus = leer(T / "trabajo/musica_bus.wav", 0, DUR)[:n]; mezcla[:len(mus)] += mus
pico = np.percentile(np.abs(voz), 99.9)
ef = T / "trabajo/efectos.json"
for cuadro, f, db in (json.load(open(ef)) if ef.exists() else []):
    s = leer(os.path.join(SFX, f)); s = s / (np.abs(s).max() + 1e-9) * pico * 10 ** (-db / 20)
    i = int(round(cuadro / FPS * SR)) - int(np.argmax(np.abs(s).mean(1)))
    i = max(0, i); m = min(len(s), n - i); mezcla[i:i + m] += s[:m]
k = int(0.12 * SR); mezcla[-k:] *= np.linspace(1, 0, k)[:, None]
tmp = T / "trabajo/mezcla_pre.wav"; sf.write(tmp, mezcla, SR, subtype="FLOAT")
out = T / "trabajo/audio.wav"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(tmp), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), str(out)], check=True)
tmp.unlink()
(T / "salida").mkdir(exist_ok=True)
final = T / f"salida/{NOMBRE}.mp4"
MUESTRA = float(os.environ.get("MUESTRA") or 0)
video, dur_sal = (T / "trabajo/muestra.mp4", min(MUESTRA, DUR)) if MUESTRA else (T / "trabajo/video.mp4", DUR)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(video), "-i", str(out), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", str(dur_sal), "-movflags", "+faststart", str(final)], check=True)
print("listo", final)
