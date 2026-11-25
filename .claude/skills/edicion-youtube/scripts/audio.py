#!/usr/bin/env python3
"""Audio final + mux. Voz: compresor 3:1, ganancia previa AUTOMATICA, limitador, fundidos y loudnorm de 2 pasadas en
modo lineal a -14 LUFS / -1,5 dBTP. Despues junta con el video renderizado (sin tocar la imagen).
La ganancia previa se busca sola (hasta 4 mediciones) para que loudnorm no caiga en modo dinamico.
uso: python audio.py <T> <video_mudo.mp4> <salida.mp4> [desde hasta]   (desde/hasta: segundos de salida, para un tramo)"""
import json, re, subprocess, sys
from pathlib import Path
T = Path(sys.argv[1]); vid, out = sys.argv[2], sys.argv[3]
rango = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else None
tema = json.load(open(T / "proyecto/src/tema.json"))
voz = T / "tmp/voz.wav"; fin = T / "tmp/voz_final.wav"
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(voz)]))
corte = ""
if rango:
    corte = f"atrim={rango[0]:.3f}:{rango[1]:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,"
    dur, fd = rango[1] - rango[0], 0.3
else:
    fd = tema["fundido_final_s"]


def pre(g):
    return (f"{corte}acompressor=threshold=-22dB:ratio=3:attack=4:release=120:knee=4,volume={g:.2f}dB,"
            f"alimiter=limit=-2.5dB:attack=4:release=60:level=disabled,afade=t=out:st={max(0, dur - fd):.3f}:d={fd}")


def medir(cadena):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(voz), "-af", cadena, "-f", "null", "-"], capture_output=True, text=True)
    return json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])


LN = "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json"
g = 0.0
m = medir(pre(0) + "," + LN)
g = max(-6.0, min(24.0, -15.0 - float(m["input_i"])))      # primera estimacion: dejar la voz cerca de -15 antes de loudnorm
for _ in range(4):
    m = medir(pre(g) + "," + LN)
    sobra = float(m["input_tp"]) + (-14 - float(m["input_i"])) - (-1.6)   # > 0: loudnorm no puede ser lineal
    if sobra <= 0:
        break
    g += sobra + 0.3                                         # mas ganancia: el limitador baja los picos y sube el nivel
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
      f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true:print_format=json")
r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y", "-i", str(voz), "-af", pre(g) + "," + ln, "-ar", "48000", str(fin)],
                   capture_output=True, text=True)
tipo = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])["normalization_type"]
if tipo != "linear":
    print(f"AVISO: loudnorm quedo en modo {tipo} (ganancia previa {g:.1f} dB)")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", vid, "-i", str(fin), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], check=True)
r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", out, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]; p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1]
print(f"{out}: {i} LUFS, pico {p} dBTP, loudnorm {tipo}, ganancia previa {g:.1f} dB")
