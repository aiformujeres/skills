#!/usr/bin/env python3
"""Control de sincronía: copia la voz de la v4 aprobada a voz.wav y comprueba, pieza por pieza, que la imagen elegida
(tiempos.json) va con el audio. Para cada pieza correlaciona la voz (150-4000 Hz) contra el audio del crudo alrededor del
tiempo de crudo que usan los cuadros (t_crudo_ideal_s); el desfase medido tiene que dar ~0 ms. Además resume cuánto se
corre cada cuadro real elegido respecto de ese tiempo ideal (desvio_ms de tiempos.json, contra el reloj de la cámara).
El audio del crudo se saca con el arranque de 38,6 ms rellenado (aresample first_pts=0), así muestra 0 = tiempo 0 del video.
Uso: python verificar_audio.py   -> voz.wav (copia exacta) y "sincronia" agregado a tiempos.json"""
import json, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np, scipy.io.wavfile as wav, scipy.signal as ss

BASE = Path(__file__).resolve().parent.parent
CRUDO = Path.home() / "Claude-bases/Prueba tiempos de corte - anuncio 06 2026-09-29/crudo/crudo.mov"
V4 = Path.home() / "Claude-bases/Prueba estilo Casaubon comunicadores - anuncio 06 2026-09-30/trabajo"
shutil.copy2(V4 / "voz.wav", BASE / "voz.wav")
TI = json.load(open(BASE / "tiempos.json"))
sr, voz = wav.read(BASE / "voz.wav")
voz = voz.astype(np.float64).mean(1) if voz.ndim > 1 else voz.astype(np.float64)
with tempfile.TemporaryDirectory() as td:
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(CRUDO), "-vn", "-af",
                    f"aresample={sr}:async=1:first_pts=0", "-ac", "1", f"{td}/c.wav"], check=True)
    _, cr = wav.read(f"{td}/c.wav")
cr = cr.astype(np.float64)
b, a = ss.butter(4, [150, 4000], "bandpass", fs=sr)
voz, cr = ss.filtfilt(b, a, voz), ss.filtfilt(b, a, cr)
R = int(0.15 * sr)
fps = TI["fps"]
res = []
for p in TI["piezas"]:
    t0, t1 = p["voz_inicio_s"] + 0.05, p["voz_fin_s"] - 0.05
    seg = voz[int(t0 * sr):int(t1 * sr)]
    T0 = t0 + p["desfase_crudo_s"]
    i0 = int(round(T0 * sr))
    win = cr[i0 - R:i0 + len(seg) + R]
    x = ss.correlate(win, seg, "valid")
    nrm = np.sqrt(np.convolve(win ** 2, np.ones(len(seg)), "valid") * (seg ** 2).sum()) + 1e-9
    xc = x / nrm
    lag = (int(np.argmax(xc)) - R) / sr * 1000
    cs = [c for c in TI["cuadros"] if c["pieza"] == p["pieza"]]
    corr = [c["desvio_ms"] for c in cs]
    res.append({"pieza": p["pieza"], "desfase_voz_ms": round(lag, 1), "correlacion": round(float(xc.max()), 3),
                "imagen_vs_ideal_ms": [round(min(corr), 1), round(max(corr), 1)]})
    print(f"pieza {p['pieza']:2d}: voz vs crudo {lag:+5.1f} ms (corr {xc.max():.2f}); "
          f"cuadro real vs ideal {min(corr):+5.1f} a {max(corr):+5.1f} ms")
dv = np.array([r_["desfase_voz_ms"] for r_ in res])
print(f"voz: desfase medio {dv.mean():+.1f} ms, máx |{np.abs(dv).max():.1f}| ms | duración voz {len(voz) / sr:.3f} s, "
      f"video {TI['cuadros_total']} cuadros = {TI['cuadros_total'] / fps:.3f} s")
TI["sincronia"] = {"voz": "voz.wav (copia de la v4 aprobada, 48 kHz estéreo), arranca en el cuadro 1",
                   "voz_duracion_s": round(len(voz) / sr, 4), "video_duracion_s": round(TI["cuadros_total"] / fps, 4),
                   "por_pieza": res}
json.dump(TI, open(BASE / "tiempos.json", "w"), ensure_ascii=False, indent=1)
