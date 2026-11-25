#!/usr/bin/env python3
"""Base común del anuncio 06: cuadros REALES del crudo a 24 cps (método Slider, sin intermedios de flujo óptico).

- El crudo dice 30 cps pero trae ~24 reales (repite 1 de cada 5). Paso 1: se detectan los repetidos (diferencia media
  en gris 160x108 contra el cuadro anterior; < 0,15 = repetido). Lo que queda son los cuadros reales.
- Tiempo: la voz de la v4 aprobada (voz.wav) se armó con piezas.json [o, a, b] = (inicio en la salida, inicio y fin en el
  audio del crudo). Imagen del crudo para el tiempo t de salida, en la pieza k: T = t + (a_k - o_k) + arranque_audio
  (38,6 ms: el audio del crudo arranca después que el video). Es el mismo mapa que mapa_cuadros.json pero sin redondear
  a cuadros de 30 (el redondeo corría la boca hasta 15 ms; lo confirma la correlación con la voz, ver verificar_audio.py).
- Corte a 24 cps: el cuadro j es de la pieza que cubre su centro ((j + 0,5) / 24), o sea el corte cae en el borde de
  cuadro más cercano al corte de la voz.
- Dentro de cada pieza se avanza de a 1 cuadro real por cuadro de salida (la cámara va a ~23,97 reales/s: deriva de
  0,1 cuadro en la pieza más larga). Se elige el desfase entero que mejor sigue el tiempo ideal. El tiempo ideal se mide
  contra el reloj de la cámara (posición de cada real en el crudo, suavizada con una recta local de 121 reales), NO
  contra el cuadro de 30 donde aparece: ese tiene un diente de sierra de hasta 1 cuadro, y el "greedy" de Slider
  (resincronizar si se pasa de 0,6) en la pieza 19 repetía y salteaba un cuadro cada 4 (temblor). Solo si una pieza se
  pasara de 0,75 cuadros se resincroniza (repetido o salteado "inevitable").
- Decodificación: matriz BT.709 rango tv (el crudo no trae etiqueta; los reproductores lo muestran como 709), interpolación
  de croma completa. JPG calidad 95, croma 4:4:4.
Salida (en la carpeta de arriba de scripts/): cuadros/NNNN.jpg (1080x1620, desde 0001), tiempos.json.
Uso: python base24.py      (python del kit: ~/.local/share/demucs-venv/bin/python; pasarlo por turno.sh)"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, cv2
from scipy.signal import savgol_filter

BASE = Path(__file__).resolve().parent.parent
CRUDO = Path.home() / "Claude-bases/Prueba tiempos de corte - anuncio 06 2026-09-29/crudo/crudo.mov"
V4 = Path.home() / "Claude-bases/Prueba estilo Casaubon comunicadores - anuncio 06 2026-09-30/trabajo"
MAPA = json.load(open(V4 / "mapa_cuadros.json"))
PIEZAS = json.load(open(V4 / "piezas.json"))            # [o, a, b] en segundos
ARRANQUE = MAPA["arranque_audio"]                       # 0.038594
FPS, W, H = 24, 1080, 1620
UMBRAL = 0.15
DUR_VOZ = PIEZAS[-1][0] + PIEZAS[-1][2] - PIEZAS[-1][1]   # 50,19 s
N = int(np.ceil(DUR_VOZ * FPS - 1e-6))                    # 1205 cuadros (50,208 s)
OUT = BASE / "cuadros"
OUT.mkdir(parents=True, exist_ok=True)

# ---------- paso 1: cuadros reales del crudo ----------
p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(CRUDO), "-map", "0:v:0", "-fps_mode", "passthrough",
                      "-vf", "scale=160:108,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
prev, dif = None, []
while True:
    b = p.stdout.read(160 * 108)
    if len(b) < 160 * 108:
        break
    f = np.frombuffer(b, np.uint8).astype(np.float32)
    dif.append(999.0 if prev is None else float(np.abs(f - prev).mean()))
    prev = f
p.wait()
dif = np.array(dif)
NSLOT = len(dif)
UNI = np.array([i for i, d in enumerate(dif) if d >= UMBRAL])
gaps = np.diff(UNI)
reales_ok = set(gaps.tolist()) <= {1, 2}
print(f"crudo: {NSLOT} cuadros a 30, {len(UNI)} reales ({30 / np.polyfit(np.arange(len(UNI)), UNI, 1)[0]:.3f} reales/s); "
      f"separación repetidos máx {dif[dif < UMBRAL].max():.3f} / reales mín {dif[dif >= UMBRAL].min():.3f}; "
      f"huecos entre reales {sorted(set(gaps.tolist()))}")
if not reales_ok:
    print("AVISO: patrón de repetidos irregular (hueco > 2): revisar UMBRAL", file=sys.stderr)

# ---------- paso 2: qué cuadro real va en cada cuadro de salida ----------
o = np.array([pz[0] for pz in PIEZAS]); a = np.array([pz[1] for pz in PIEZAS]); bb = np.array([pz[2] for pz in PIEZAS])
off = a - o + ARRANQUE                                   # tiempo de video del crudo = t + off[k]
fin = np.append(o[1:], DUR_VOZ)
RANGO = np.arange(len(UNI))
RELOJ = savgol_filter(UNI.astype(np.float64), 121, 1, mode="interp")     # reloj de la cámara, en cuadros de 30
assert np.all(np.diff(RELOJ) > 0)
pieza_de = np.array([int(np.searchsorted(o, (j + 0.5) / FPS, side="right") - 1) for j in range(N)])
T_ideal = np.array([j / FPS + off[pieza_de[j]] for j in range(N)])       # segundos de video del crudo
rf = np.interp(T_ideal * 30, RELOJ, RANGO)                               # rango real fraccionario (ideal)

r = np.zeros(N, int)
resinc = []
for k in range(len(PIEZAS)):
    js = np.nonzero(pieza_de == k)[0]
    if len(js) == 0:
        continue
    d = int(np.round(np.median(rf[js] - (js - js[0]))))
    cand = js - js[0] + d
    if np.abs(cand - rf[js]).max() <= 0.75:
        r[js] = cand
    else:                                                  # deriva larga: greedy de Slider
        rr = int(round(rf[js[0]]))
        for i, j in enumerate(js):
            if i and abs(rr + 1 - rf[j]) <= 0.6:
                rr += 1
            elif i:
                rr = int(round(rf[j])); resinc.append(int(j))
            r[j] = rr
r = np.clip(r, 0, len(UNI) - 1)
slot = UNI[r]

# controles de selección
rep_dentro = [int(j) for j in range(1, N) if pieza_de[j] == pieza_de[j - 1] and r[j] == r[j - 1]]
salto_dentro = [int(j) for j in range(1, N) if pieza_de[j] == pieza_de[j - 1] and r[j] != r[j - 1] + 1]
cortes_flojos = [(int(j), int(r[j] - r[j - 1])) for j in range(1, N) if pieza_de[j] != pieza_de[j - 1]
                 and r[j] - r[j - 1] <= 1]
desvio = np.abs(r - rf)
print(f"salida: {N} cuadros ({N / FPS:.3f} s; voz {DUR_VOZ:.3f} s), {len(PIEZAS)} piezas, "
      f"{len(set(r.tolist()))} reales distintos")
print(f"dentro de pieza: repetidos {len(rep_dentro)}, salteos {len(salto_dentro)}, resincronizaciones {len(resinc)}; "
      f"desvío máx contra el tiempo ideal {desvio.max():.2f} cuadros reales ({desvio.max() / 23.99 * 1000:.0f} ms)")
if cortes_flojos:
    print(f"cortes donde el crudo avanza 0 o 1 real (salto casi invisible): {cortes_flojos}")

# ---------- paso 3: extraer los cuadros reales a resolución completa ----------
necesarios = {}
for j, s in enumerate(slot):
    necesarios.setdefault(int(s), []).append(j)
VF = "transpose=1,scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=bgr24"
dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", str(CRUDO), "-map", "0:v:0", "-fps_mode", "passthrough",
                        "-frames:v", str(max(necesarios) + 1), "-vf", VF, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
PARAM = [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]
pool = ThreadPoolExecutor(6)
futs, k, tam, ultimo = [], 0, W * H * 3, max(necesarios)
dif_real = {}
prevg = None
while k <= ultimo:
    buf = dec.stdout.read(tam)
    if len(buf) < tam:
        break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (108, 160), interpolation=cv2.INTER_AREA).astype(np.float32)
    if k in necesarios:
        dif_real[k] = 999.0 if prevg is None else float(np.abs(g - prevg).mean())
        f = f.copy()
        for j in necesarios[k]:
            futs.append(pool.submit(cv2.imwrite, str(OUT / f"{j + 1:04d}.jpg"), f, PARAM))
    prevg = g
    k += 1
dec.stdout.close(); dec.terminate()
ok = sum(1 for x in futs if x.result())
pool.shutdown()
print(f"escritos {ok} de {N} jpg; crudo leído hasta el cuadro {k - 1}; "
      f"diferencia mín de un cuadro elegido contra su anterior (a 30): {min(dif_real.values()):.3f}")
assert ok == N, "faltan cuadros"

# ---------- tiempos.json ----------
piezas_out = []
for kk in range(len(PIEZAS)):
    js = np.nonzero(pieza_de == kk)[0]
    piezas_out.append({
        "pieza": kk + 1, "cuadro_inicio": int(js[0]) + 1, "cuadro_fin": int(js[-1]) + 1, "cuadros": int(len(js)),
        "inicio_s": round(js[0] / FPS, 4), "fin_s": round((js[-1] + 1) / FPS, 4),
        "voz_inicio_s": float(o[kk]), "voz_fin_s": round(float(fin[kk]), 4),
        "crudo_audio_s": [float(a[kk]), float(bb[kk])], "desfase_crudo_s": round(float(off[kk]), 6),
        "real_inicio": int(r[js[0]]), "real_fin": int(r[js[-1]])})
cuadros = [{"cuadro": j + 1, "archivo": f"{j + 1:04d}.jpg", "t_salida_s": round(j / FPS, 5),
            "pieza": int(pieza_de[j]) + 1, "real": int(r[j]), "crudo_cuadro30": int(slot[j]),
            "t_crudo_s": round(slot[j] / 30, 5), "t_crudo_ideal_s": round(float(T_ideal[j]), 5),
            "desvio_cuadros_reales": round(float(r[j] - rf[j]), 3),
            "desvio_ms": round(float(r[j] - rf[j]) / 23.97 * 1000, 1)} for j in range(N)]
json.dump({
    "fps": FPS, "ancho": W, "alto": H, "cuadros_total": N, "duracion_s": round(N / FPS, 5), "voz_duracion_s": DUR_VOZ,
    "piezas_total": len(PIEZAS),
    "nota": "cuadro N (1..) = archivo cuadros/NNNN.jpg = frame N-1 de Remotion a 24 cps. t_crudo_s = tiempo de video del "
            "crudo (sin rotar) del cuadro real usado; real = índice del cuadro real (0..) en reales_crudo30.",
    "crudo": str(CRUDO), "rotacion": "transpose=1 (90° horario)", "decodificacion": "BT.709 rango tv -> RGB",
    "arranque_audio_s": ARRANQUE, "umbral_repetido": UMBRAL,
    "control": {"repetidos_dentro_de_pieza": rep_dentro, "salteos_dentro_de_pieza": salto_dentro,
                "resincronizaciones": resinc, "desvio_max_cuadros_reales": round(float(desvio.max()), 3),
                "cortes_que_avanzan_0_o_1_real": cortes_flojos, "patron_repetidos_regular": bool(reales_ok)},
    "piezas": piezas_out, "cuadros": cuadros, "reales_crudo30": UNI.tolist()},
    open(BASE / "tiempos.json", "w"), ensure_ascii=False, indent=1)
print("tiempos.json listo")
