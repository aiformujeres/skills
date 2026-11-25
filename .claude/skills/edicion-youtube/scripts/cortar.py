#!/usr/bin/env python3
"""Paso 4: corta el crudo segun plan.json. Deja tmp/cortado.mp4 (imagen CFR a 30 cps o a la del crudo con "fps": "crudo", sin audio), tmp/voz.wav (48 kHz),
tmp/cortes.json (piezas con su inicio en la salida y los saltos pasados a segundos de salida) y tmp/piezas.json.

Piezas:
- Si el plan trae "piezas" [{desde, hasta, aire_despues?}], se usan tal cual (control fino a mano).
- Si no, se arman solas: "tramo" [t0, t1] (por defecto todo el crudo) menos "sacar" [[a, b], ...] (errores, muletillas,
  repeticiones; los bordes se pegan al valle de energia a +-0,12 s) menos las pausas de mas de "pausa_max" (0,5 s),
  que quedan en "respiro" (0,3 s). Los cortes caen en silencio medido por energia y nunca en medio de una palabra.
  Si algo quedo mal, copiar tmp/piezas.json al plan como "piezas" y retocarlo.
- "saltos_crudo": ausente o "auto" = detectar los saltos que ya trae el crudo (saltos.py) dentro de las piezas;
  lista = esos segundos; [] = ninguno. Si un salto cae a menos de 0,2 s de un borde y el pedazo es silencio, el borde
  se corre al salto (evita planos de 1 a 5 cuadros).
- "aire_despues" (solo en piezas a mano): congela el ultimo cuadro y rellena con tono de sala ("tono_sala" [a, b] o el
  tramo mas silencioso).
Audio: fundidos de 8 ms en cada union.
uso: python cortar.py <T>"""
import json, math, subprocess, sys
from fractions import Fraction
from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, str(Path(__file__).parent))
from energia import db
from saltos import detectar
from comun import palabras as cargar_palabras

T = Path(sys.argv[1]); plan = json.load(open(T / "plan.json"))
crudo = T / plan["crudo"]; tmp = T / "tmp"; tmp.mkdir(exist_ok=True)
info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                           "stream=r_frame_rate:format=duration", "-of", "json", str(crudo)]))
FPS_IN = Fraction(info["streams"][0]["r_frame_rate"]); DUR = float(info["format"]["duration"])
SR = 48000
# cadencia de salida: plan.json "fps" (número o "crudo"; por defecto 30). "crudo" = la del crudo (24000/1001 queda
# 24000/1001): convertir 23,976 a 30 repite 1 cuadro de cada 5 y la cara se ve a tirones (Leandro 19/10/26).
_fps = plan.get("fps", 30)
FPS = FPS_IN if _fps == "crudo" else Fraction(str(_fps))
cuadro = lambda t: round(t * FPS_IN)
seg = lambda k: float(k / FPS_IN)

tramo = plan.get("tramo", [0, DUR])
A0 = max(0.0, (plan["piezas"][0]["desde"] if "piezas" in plan else tramo[0]) - 2.0)
A1 = min(DUR, (plan["piezas"][-1]["hasta"] if "piezas" in plan else tramo[1]) + 2.0)
# audio del tramo (no del crudo entero: un crudo de 1 h serian 1,4 GB)
x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{A0:.3f}", "-t", f"{A1 - A0:.3f}", "-i", str(crudo),
                                  "-map", "0:a:0", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                                 capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
E = db(x.mean(1), SR)                                 # dB cada 10 ms desde A0
ei = lambda t: min(len(E) - 1, max(0, int(round((t - A0) * 100))))
piso = np.percentile(E, 5); alto = np.percentile(E, 90)
UMBRAL = piso + max(10.0, 0.35 * (alto - piso))       # por debajo = silencio


def valle(t, r=0.12):
    a, b = ei(t - r), ei(t + r)
    return A0 + (a + int(np.argmin(E[a:b + 1]))) / 100


def silencio(a, b):
    return b <= a or float(E[ei(a):ei(b) + 1].max()) < UMBRAL


if "piezas" in plan:
    crudas = [{"desde": p["desde"], "hasta": p["hasta"], "aire": float(p.get("aire_despues", 0))} for p in plan["piezas"]]
else:
    ws = cargar_palabras(T, plan)
    t0, t1 = tramo
    quitar = [(valle(a), valle(b)) for a, b in plan.get("sacar", [])]
    PMAX, RESP = plan.get("pausa_max", 0.5), plan.get("respiro", 0.3)
    sil = E < UMBRAL; k = ei(t0); kfin = ei(t1)
    while k < kfin:                                   # pausas largas medidas por energia
        if sil[k]:
            j = k
            while j < kfin and sil[j]:
                j += 1
            a, b = A0 + k / 100, A0 + j / 100
            if b - a > PMAX:
                ca, cb = a + RESP / 2, b - RESP / 2
                # nunca en medio de una palabra (el centro de ninguna palabra adentro del corte)
                if not any(ca < (w["start"] + w["end"]) / 2 < cb for w in ws):
                    quitar.append((ca, cb))
            k = j
        else:
            k += 1
    quitar.sort()
    crudas, cur = [], t0
    for a, b in quitar:
        if b <= cur or a >= t1:
            cur = max(cur, b); continue
        if a - cur > 0.12:
            crudas.append({"desde": cur, "hasta": a, "aire": 0.0})
        cur = max(cur, b)
    if t1 - cur > 0.12:
        crudas.append({"desde": cur, "hasta": t1, "aire": 0.0})

# saltos del creador
sc = plan.get("saltos_crudo", "auto")
if sc == "auto":
    sc = []
    for p in crudas:
        sc += [t for t, _ in detectar(str(crudo), p["desde"], p["hasta"])]
# bordes pegados a un salto cercano si lo que se pierde es silencio
for p in crudas:
    for s in sc:
        if p["desde"] < s < p["desde"] + 0.2 and silencio(p["desde"], s):
            p["desde"] = s
        if p["hasta"] - 0.2 < s < p["hasta"] and silencio(s, p["hasta"]):
            p["hasta"] = s
piezas = []
for p in crudas:
    a, b = seg(cuadro(p["desde"])), seg(cuadro(p["hasta"]))
    if b - a >= 0.1:
        piezas.append({"desde": a, "hasta": b, "aire": p["aire"]})
json.dump([{"desde": round(p["desde"], 3), "hasta": round(p["hasta"], 3), **({"aire_despues": p["aire"]} if p["aire"] else {})}
           for p in piezas], open(tmp / "piezas.json", "w"), indent=1)

# ---------- imagen: select por cuadro (una sola pasada, sin acumular cuadros en memoria aunque haya cientos de piezas)
K0 = max(0, cuadro(piezas[0]["desde"]) - int(FPS_IN))
S0 = seg(K0)
terminos, loops, acum = [], [], 0
for p in piezas:
    ka, kb = cuadro(p["desde"]) - K0, cuadro(p["hasta"]) - K0
    # medio abierto y a -0,25 cuadro (21/10/26): el crudo del iPhone traía tramos con los cuadros corridos medio cuadro
    # (pts en (k-0,5)/fps, justo en el borde de between): cada pieza sumaba un cuadro y la imagen se iba 0,57 s atrás.
    terminos.append(f"gte(t,{(ka - 0.25) / FPS_IN:.5f})*lt(t,{(kb - 0.25) / FPS_IN:.5f})")
    acum += kb - ka
    if p["aire"] > 0:
        n = round(p["aire"] * FPS_IN)
        loops.append(f"loop=loop={n}:size=1:start={acum - 1}")
        acum += n
expr = "+".join(terminos)
# fps= delante (21/10/26): el crudo del iPhone traía 7 cuadros a 16,7 ms (dos cuadros en un mismo lugar de la grilla);
# select por tiempo los tomaba a los dos y la imagen se atrasaba 0,1 s al final. fps= los lleva a la grilla (no-op si es pareja).
vf = (f"fps={FPS_IN},select='{expr}',setpts=N/FRAME_RATE/TB" + "".join("," + l for l in loops) +
      f",setpts=N/FRAME_RATE/TB,fps={FPS},format=yuv420p")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{S0:.5f}", "-t", f"{piezas[-1]['hasta'] - S0 + 0.5:.3f}",
                # intermedio (Remotion lo vuelve a codificar): chip -q:v 90 >= x264 crf12 en VMAF, SSIM y PSNR (10/10/26)
                "-i", str(crudo), "-an", "-vf", vf, "-c:v", "h264_videotoolbox", "-q:v", "90",
                "-g", "15", str(tmp / "cortado.mp4")], check=True)

# ---------- audio
F = int(0.008 * SR); rampa = np.linspace(0, 1, F, dtype=np.float32)[:, None]
if any(p["aire"] for p in piezas):
    if "tono_sala" in plan:
        ta, tb = plan["tono_sala"]
    else:                                             # los 0,4 s mas silenciosos
        m = np.convolve(E, np.ones(40) / 40, "valid"); k = int(np.argmin(m)); ta, tb = A0 + k / 100, A0 + (k + 40) / 100
    sala = x[int((ta - A0) * SR):int((tb - A0) * SR)].copy()
partes, salida, t = [], [], 0.0
for p in piezas:
    y = x[int(round((p["desde"] - A0) * SR)):int(round((p["hasta"] - A0) * SR))].copy()
    y[:F] *= rampa; y[-F:] *= rampa[::-1]
    partes.append(y)
    salida.append({"desde": p["desde"], "hasta": p["hasta"], "sal": round(t, 4), "aire": p["aire"]})
    t += p["hasta"] - p["desde"]
    if p["aire"] > 0:
        n = int(round(p["aire"] * SR)); rep = np.resize(sala, (n, 2)).copy()
        rep[:F] *= rampa; rep[-F:] *= rampa[::-1]
        partes.append(rep); t += p["aire"]
sf.write(str(tmp / "voz.wav"), np.concatenate(partes), SR, subtype="PCM_24")


def a_salida(tc):
    for q in salida:
        if q["desde"] <= tc < q["hasta"]:
            return q["sal"] + tc - q["desde"]
    return None


saltos = sorted({round(a_salida(s), 4) for s in sc if a_salida(s) is not None and a_salida(s) > 0.05} |
                {q["sal"] for q in salida[1:]})
dur_v = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                       str(tmp / "cortado.mp4")]))
json.dump({"piezas": salida, "saltos": saltos, "saltos_crudo": [round(s, 3) for s in sc], "dur": round(t, 4),
           "dur_video": dur_v, "fps": int(FPS) if FPS.denominator == 1 else float(FPS), "fps_txt": str(FPS)}, open(tmp / "cortes.json", "w"), indent=1)
lk = T / "proyecto/public/media/cortado.mp4"           # el estudio lo ve por enlace; bundle.sh lo copia de verdad
if not lk.is_symlink() and not lk.exists():
    lk.parent.mkdir(parents=True, exist_ok=True); lk.symlink_to("../../../tmp/cortado.mp4")
quitado = (tramo[1] - tramo[0]) - t if "piezas" not in plan else 0
print(f"{len(piezas)} piezas, audio {t:.3f} s, video {dur_v:.3f} s" + (f" (se sacaron {quitado:.1f} s)" if quitado else ""))
print(f"saltos en la salida: {len(saltos)} ({len(sc)} del crudo)")
if abs(dur_v - t) > 0.1:
    print(f"AVISO: imagen y audio difieren {dur_v - t:+.3f} s")
