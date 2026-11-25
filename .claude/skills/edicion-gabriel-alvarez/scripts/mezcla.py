#!/usr/bin/env python3
"""Audio final estilo Gabriel (la mezcla de la v6, genérica). Voz cortada (tmp/voz_g.wav) comprimida 3:1; música
(config.MUSICA desde config.MUSICA_DESDE) con EQ_VOZ, fundidos y ducking, a OBJ_LU bajo la voz (9; Gabriel 6).
Total -14 LUFS, pico <= -1 dBTP. Pega el audio a tmp/video.mp4.
PY mezcla.py [--pisar]   -> salida/<FECHA> <CLIENTE> <TEMA> estilo Gabriel <VERSION> <CAMBIO>.mp4 (chequea y registra la música)
PY mezcla.py --sugerir   -> sin mezclar: DESDE para que el bajón de la música caiga en el destello (lee tmp/linea.json
                            de `render.py linea`); poner el elegido en config.MUSICA_DESDE
PY mezcla.py --prueba    -> con tmp/video_prueba.mp4 (render.py <desde> <hasta>) -> tmp/mezcla_prueba.mp4, sin chequear
                            ni registrar la música
PY = ~/.local/share/demucs-venv/bin/python (o python3 con numpy)."""
import json, re, subprocess, sys
from pathlib import Path

import numpy as np

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
sys.path.insert(0, str(Path.home() / "Claude-bases/musica-sin-copyright"))
import musica as M
import comun as CM

AQUI, TMP = CM.AQUI, CM.TMP
TEMA, DESDE = CM.MUSICA, CM.MUSICA_DESDE
OBJ_LU, TOTAL, TECHO = 9.0, -13.6, -1.0      # -13,6 lineal: el limitador baja ~0,4 -> -14,0
COMP = "highpass=f=70,acompressor=threshold=0.1:ratio=3:attack=5:release=120:makeup=1"
SR = M.SR
PRUEBA = "--prueba" in sys.argv


def wav(x, p):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "pcm_f32le", str(p)], input=np.ascontiguousarray(x, np.float32).tobytes(), check=True)


def ebur(p):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(p), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)[-1])


def sugerir():
    """bajón = donde la música cae más: energía 2 s antes contra 1,5 s después. DESDE = bajón - destello."""
    L = json.load(open(TMP / "linea.json"))
    dest, dur = L["DESTELLO"], L["DUR"]
    x = M.leer(M.ruta(TEMA))
    largo = len(x) / SR
    m = x.mean(axis=1) if x.ndim > 1 else x
    paso = int(0.1 * SR)
    e = np.array([np.sqrt(np.mean(m[k:k + paso] ** 2) + 1e-12) for k in range(0, len(m) - paso, paso)])
    db = 20 * np.log10(e)
    cand = []
    for k in range(20, len(db) - 15):
        t = k * 0.1
        desde = t - dest
        if desde < 0 or desde + dur > largo - 0.5:
            continue
        cand.append((db[k - 20:k].mean() - db[k:k + 15].mean(), t, desde))
    if not cand:
        sys.exit(f"el tema ({largo:.1f} s) no alcanza para {dur:.1f} s con el destello en {dest:.2f} s")
    cand.sort(reverse=True)
    print(f"tema {TEMA} ({largo:.1f} s) · destello {dest:.2f} s · video {dur:.1f} s")
    vistos = []
    for caida, t, desde in cand:
        if all(abs(t - v) > 3 for v in vistos):
            vistos.append(t)
            print(f"  bajón en {t:5.1f} s del tema (cae {caida:4.1f} dB) -> MUSICA_DESDE = {desde:.2f}")
        if len(vistos) == 3:
            break
    print("escuchar el tramo antes de elegir; la v6 de Leandro usó el bajón 45-48 s de mixkit-yoga-tune-325 (DESDE 3,97)")


if "--sugerir" in sys.argv:
    sugerir(); sys.exit(0)

VIDEO = CM.VIDEO_PRUEBA if PRUEBA else CM.VIDEO_RENDER
SALIDA = TMP / "mezcla_prueba.mp4" if PRUEBA else CM.SALIDA
if not VIDEO.exists():
    sys.exit(f"falta {VIDEO.name}: correr render.py" + (" <desde> <hasta>" if PRUEBA else ""))
if SALIDA.exists() and not PRUEBA and "--pisar" not in sys.argv:
    sys.exit(f"ya existe {SALIDA.name}: subí VERSION/CAMBIO en config.py o pasá --pisar")
if not PRUEBA:      # licencia, sin voces, que no esté en OTRO video (ruta = carpeta del proyecto)
    motivo = M.chequear(TEMA, str(CM.PROYECTO))
    assert motivo is None, motivo

# en --prueba, el tramo del video: leer de dónde arranca (render.py <desde> <hasta> deja el nombre sin tiempos;
# se toma la duración del mp4 y el desde de tmp/prueba.json si existe, si no 0)
ini = 0.0
if PRUEBA and (TMP / "prueba.json").exists():
    ini = json.load(open(TMP / "prueba.json"))["desde"]
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(CM.VOZ_CORTADA), "-af", f"aresample={SR},{COMP}",
                "-ac", "1", "-c:a", "pcm_f32le", str(TMP / "voz_comp.wav")], check=True)
v = M.leer(TMP / "voz_comp.wav")
n = len(v)
D = n / SR
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(DESDE), "-t", f"{D:.3f}", "-i", str(M.ruta(TEMA)),
                "-af", f"aresample={SR},{M.EQ_VOZ},afade=t=in:d=0.3,afade=t=out:st={D - 1.2:.2f}:d=1.2",
                "-ac", "2", "-c:a", "pcm_f32le", str(TMP / "musica_eq.wav")], check=True)
m = M.leer(TMP / "musica_eq.wav")
assert len(m) >= n - SR // 10, f"la música es más corta que el video ({len(m) / SR:.1f} s de {D:.1f}): bajar MUSICA_DESDE"
m = np.concatenate([m, np.zeros((max(0, n - len(m)), 2))])[:n]
m = m * M.ducking(v, n)[:, None]
gm = M.nivelar(v, m, OBJ_LU)
m = m * gm
g = 10 ** ((TOTAL - M.lufs(v + m)) / 20)
v, m = v * g, m * g
print(f"voz x{g:.2f} · música {20 * np.log10(gm * g):+.1f} dB · {M.texto_medida(M.medir(v, m))}")
print(f"(objetivo: música {OBJ_LU:.0f} LU bajo la voz; el 'FUERA' del chequeo de 15,5 LU de la base no aplica acá)")
wav(v, TMP / "voz_mezcla.wav")
wav(m, TMP / "musica_mezcla.wav")
wav(v + m, TMP / "mezcla_lineal.wav")
SALIDA.parent.mkdir(exist_ok=True)
for techo in (-2.0, -2.5, -3.0, -3.5):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(TMP / "mezcla_lineal.wav"), "-af",
                    f"aresample=192000,alimiter=limit={10 ** (techo / 20):.4f}:attack=1:release=60:level=false,aresample={SR}",
                    "-c:a", "pcm_s16le", str(TMP / "mezcla.wav")], check=True)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(VIDEO), "-ss", f"{ini:.3f}",
                    "-i", str(TMP / "mezcla.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(SALIDA)], check=True)
    i, tp = ebur(SALIDA)
    print(f"techo {techo} dBFS -> final {i:.1f} LUFS, pico {tp:.1f} dBTP")
    if tp <= TECHO:
        break
print("->", SALIDA)
if not PRUEBA:
    M.registrar(TEMA, f"{CM.C.CLIENTE} {CM.C.TEMA} estilo Gabriel", "edicion-gabriel-alvarez", str(CM.PROYECTO), DESDE)
