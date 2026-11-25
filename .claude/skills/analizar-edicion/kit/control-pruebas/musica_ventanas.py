#!/usr/bin/env python3
"""Feedback de Leandro sobre el volumen: tanda de Persona "la música está bastante fuerte" (7-10 dB bajo la voz),
Heras v4 aprobada a 13,5 dB, clientea "muy bajita, no se escucha". Mide en el video entero v2 cuánto queda la voz
por encima de la música sola y de la música + efectos (LUFS integrados y por ventanas de 400 ms donde él habla)."""
import re, subprocess
from pathlib import Path
import numpy as np, soundfile as sf

V4 = Path(__file__).resolve().parents[2]
SR = 48000
pre, _ = sf.read(V4 / "mezcla_v4_pre.wav", dtype="float32")
mus, _ = sf.read(V4 / "solo_musica_v4.wav", dtype="float32")
voz, _ = sf.read(Path.home() / "Downloads/Prueba tiempos de corte - anuncio 06 2026-09-29/tmp/voz.wav", dtype="float32")
n = len(pre)
d = int(0.05 * SR)
voz = np.pad(voz, ((0, max(0, n - len(voz))), (0, 0)))[:n]
voz = np.concatenate([np.zeros((d, 2), np.float32), voz[:-d]])
efx = pre - voz - mus
print("residuo de la reconstrucción (efectos fuera de efectos, primeros 0,4 s sin efectos):",
      f"{20*np.log10(np.abs(efx[:int(0.4*SR)]).max()+1e-9):.1f} dBFS")

def lufs(x):
    sf.write("/tmp/_lufs_fb.wav" if False else str(Path(__file__).with_name("_tmp.wav")), x, SR)
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", str(Path(__file__).with_name("_tmp.wav")), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])

i0 = int(1.45 * SR)
Lv, Lm, Lme = lufs(voz), lufs(mus[i0:]), lufs((mus + efx)[i0:])
print(f"LUFS integrados: voz {Lv:.1f} | música (desde que entra) {Lm:.1f} | música+efectos {Lme:.1f}")
print(f"voz sobre música: {Lv-Lm:.1f} LU | voz sobre música+efectos: {Lv-Lme:.1f} LU")

# ventanas de 400 ms donde él habla
w = int(0.4 * SR)
def rms_db(x): return 10 * np.log10(np.mean(x ** 2) + 1e-12)
dif_m, dif_me = [], []
for i in range(i0, n - w, w // 2):
    v = rms_db(voz[i:i + w])
    if v < -40: continue
    dif_m.append(v - rms_db(mus[i:i + w])); dif_me.append(v - rms_db((mus + efx)[i:i + w]))
dm, dme = np.array(dif_m), np.array(dif_me)
print(f"mientras habla (RMS, {len(dm)} ventanas): voz sobre música p10/p50/p90 = {np.percentile(dm,10):.1f} / {np.median(dm):.1f} / {np.percentile(dm,90):.1f} dB")
print(f"                          voz sobre música+efectos p10/p50/p90 = {np.percentile(dme,10):.1f} / {np.median(dme):.1f} / {np.percentile(dme,90):.1f} dB")
print(f"ventanas donde música+efectos quedan a menos de 6 dB de la voz: {np.mean(dme<6)*100:.0f} %  (a menos de 3 dB: {np.mean(dme<3)*100:.0f} %)")
Path(__file__).with_name("_tmp.wav").unlink()
