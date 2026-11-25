#!/usr/bin/env python3
"""Paso 2 de edicion-escenas cuando la fuente es un podcast horizontal (no un crudo a cámara): corte y crudo recortado.

uso: ~/.local/share/demucs-venv/bin/python cortes_podcast.py <T> <spec.json> <clip> <x0> <ancho> [--margen 3] [--fuente F]
     [--ajustes '[[i, d_ini, d_fin], ...]']
- --ajustes: corre el inicio/fin de la pieza i (desde 0, en orden de salida) en segundos (+ = más tarde). Para cuando el
  control de cortes da ❌ (voz al borde o unión < 0,05 s): medir la energía del crudo en 20 ms y correr hasta el piso
  (19/10/26: "apretar" dejó «comunicar» sin la última sílaba y 3 uniones sin aire). Si el fin de i queda igual al
  inicio de i+1 (misma pieza de la fuente), se unen: sirve cuando hay respiración a los dos lados y no hay aire posible.

- Piezas del clip con clipear-podcast/cortes.py plan (verificar + apretar: pausas > 0,35 s quedan en 0,13; caché de
  _verificacion, sin Whisper nuevo si ya se verificó). Mismo motor que franja v1 (aprobada sobre el Podcast 28).
- <T>/crudo/crudo.mov: solo el tramo que usa el clip (± margen), recortado en x0..x0+ancho a todo el alto (la persona que
  habla sola, sin conductores), h264 crf 12. Así base.py no decodifica una hora de 4K y la cara de Haar es la suya.
- <T>/salida/cortes.txt en el formato de heras.py, con tiempos del crudo recortado (fuente - inicio del tramo).
- <T>/tmp/voz.wav: voz cortada por muestra con el mismo mapa y la cadena de la base (comun.voz).
- <T>/tmp/palabras_salida.json: palabras de la transcripción de la fuente pasadas al tiempo de salida.
"""
import json, subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path.home() / ".claude/skills/clipear-podcast/scripts"))
sys.path.insert(0, str(Path.home() / ".claude/skills/analizar-edicion/base"))
import cortes as K  # noqa: E402
import comun as B  # noqa: E402

T, spec_p, clip_n, x0, ancho = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
margen = float(sys.argv[sys.argv.index("--margen") + 1]) if "--margen" in sys.argv else 3.0
for d in ("crudo", "salida", "tmp"):
    (T / d).mkdir(parents=True, exist_ok=True)
spec = K.cargar_spec(spec_p)
if "--fuente" in sys.argv:   # la misma fuente en otra ruta (la caché de verificar va por huella del contenido)
    spec["fuente"] = sys.argv[sys.argv.index("--fuente") + 1]
clip = next(c for c in spec["clips"] if c["n"] == clip_n)
pz = K.plan(spec, clip, verificar=True, apretar=True)
subs = [s for p in pz for s in p["sub"]]
if "--ajustes" in sys.argv:
    subs = [list(s) for s in subs]
    for i, da, db in json.loads(sys.argv[sys.argv.index("--ajustes") + 1]):
        subs[i][0] += da; subs[i][1] += db
    subs = [tuple(s) for s in subs]
    for p in pz:   # que las piezas de palabras usen los mismos bordes; las que quedan pegadas se unen (sin corte)
        sub = [subs.pop(0) for _ in p["sub"]]
        p["sub"] = [sub[0]]
        for a_, b_ in sub[1:]:
            if abs(a_ - p["sub"][-1][1]) < 0.002:
                p["sub"][-1] = (p["sub"][-1][0], b_)
            else:
                p["sub"].append((a_, b_))
    subs = [s for p in pz for s in p["sub"]]
t0 = max(0.0, np.floor(min(a for a, b in subs) - margen))
t1 = max(b for a, b in subs) + margen
lin, o = [], 0.0
for a, b in subs:
    lin.append(f"{o:9.3f}  crudo {a - t0:9.3f}-{b - t0:9.3f} ({b - a:.3f})")
    o += b - a
lin.append(f"total {o:.3f}")
(T / "salida/cortes.txt").write_text("\n".join(lin) + "\n")
json.dump({"fuente": spec["fuente"], "t0": t0, "t1": t1, "x0": x0, "ancho": ancho, "piezas": subs},
          open(T / "tmp/corte_fuente.json", "w"), indent=1)
print("\n".join(lin))

# crudo recortado (si no existe o cambió el tramo)
crudo = T / "crudo/crudo.mov"
marca = T / "tmp/crudo_tramo.txt"
clave = f"{spec['fuente']}|{t0}|{t1}|{x0}|{ancho}"
if not crudo.exists() or not marca.exists() or marca.read_text() != clave:
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", spec["fuente"],
                    "-map", "0:v:0", "-map", "0:a:0", "-dn", "-write_tmcd", "0",   # sin timecode: base.py cuenta paquetes
                    "-vf", f"crop={ancho}:ih:{x0}:0", "-c:v", "libx264", "-crf", "12", "-preset", "medium",
                    "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-color_range", "tv", "-c:a", "pcm_s16le", "-ar", "48000", str(crudo)], check=True)
    marca.write_text(clave)
    print(f"crudo recortado: {t0:.2f}-{t1:.2f} s, x {x0}-{x0 + ancho}")

# voz: mismo mapa, por muestra, desde el crudo recortado (arranque de audio incluido)
sr = 48000
tmpw = T / "tmp/crudo_audio.wav"
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(crudo), "-vn", "-ac", "1", "-ar", str(sr),
                "-c:a", "pcm_f32le", str(tmpw)], check=True)
x, _ = sf.read(tmpw, dtype="float32")
arr = B.inicio_audio(crudo) if hasattr(B, "inicio_audio") else 0.0
partes = []
for a, b in subs:
    i, j = round((a - t0 - arr) * sr), round((b - t0 - arr) * sr)
    seg = x[max(0, i): j].copy()
    f = min(len(seg) // 2, int(0.004 * sr))       # 4 ms de rampa en cada borde: sin clic en la unión
    if f:
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    partes.append(seg)
sf.write(T / "tmp/voz_cruda.wav", np.concatenate(partes), sr, subtype="FLOAT")
B.voz(T / "tmp/voz_cruda.wav", T / "tmp/voz.wav")
tmpw.unlink()

# palabras de la fuente al tiempo de salida: solo las de cada pieza verificada (ks), por el mismo mapa
W_ = K.palabras(spec["palabras"])
out, o = [], 0.0
offs, acc = [], 0.0
for a, b in subs:
    offs.append((a, b, acc)); acc += b - a
for p in pz:
    for k in p["ks"]:
        w = W_[k]
        s0 = w["start"]
        a, b, oo = min((x for x in offs if p["src0"] - 0.01 <= x[0] <= p["src1"]),
                       key=lambda x: 0 if x[0] - 0.02 <= s0 < x[1] else min(abs(s0 - x[0]), abs(s0 - x[1])))
        t = oo + min(max(0.0, s0 - a), b - a - 0.05)
        out.append({"w": w.get("ver") or w["word"].strip(), "t": round(t, 3),
                    "t1": round(oo + min(b - a, max(0.05, w["end"] - a)), 3)})
out.sort(key=lambda x: x["t"])
json.dump(out, open(T / "tmp/palabras_salida.json", "w"), ensure_ascii=False, indent=0)
print(f"{len(out)} palabras, voz {acc:.2f} s")
