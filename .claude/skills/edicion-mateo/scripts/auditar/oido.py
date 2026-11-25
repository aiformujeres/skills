#!/usr/bin/env python3
"""Lo que el oído nota y la auditoría de bordes no (08/10/26, después de la v3 de Manu).
Mide sobre la voz editada (sin música) y la fuente:
 1. HUECOS dentro de una pieza (no en un corte): tramos callados >= 90 ms entre dos palabras SIN puntuación en el guion
    ("No | lo cambies"): titubeo / reinicio que quedó adentro de la toma.
 2. ARRASTRES: palabras estiradas. Duración de la palabra (Whisper sobre el editado) por sílaba contra la mediana de la persona,
    y vocales sostenidas (voz con F0 y espectro quietos >= 220 ms).
 3. Por cada corte: F0 (tono) al final de A y al arranque de B, nivel de voz (dB) de los 0,4 s de cada lado, ritmo
    (sílabas/s) de cada pieza; comparados contra los mismos saltos en pausas NATURALES de una misma toma.
 4. Bordes en la fuente: ruido de fondo (piso) de cada toma y si el borde corta una respiración (energía entre piso+6 y
    voz en los 120 ms del otro lado del borde).
~/.local/share/demucs-venv/bin/python oido.py [--proyecto <carpeta>]
  Lee trabajo/tmp/{voz.wav, piezas.json, palabras_linea.json} y la VOZ y el DESFASE de config.py. La transcripción de
  toda la voz editada la hace wh.py (Whisper MLX) la primera vez -> control/cortes/<VERSION>/whisper_voz.json (caché;
  borrarla si cambiaron los cortes). Salida: control/cortes/<VERSION>/oido.txt"""
import json, re, sys, subprocess, unicodedata
from pathlib import Path
import numpy as np

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
AQ = Path(__file__).resolve().parent
sys.path.insert(0, str(AQ))
from f0 import yin
from proyecto import cargar, PYW

CM, OUT, _ = cargar()
SR, D = 48000, CM.DESFASE
FUENTE = CM.VOZ
voz, piezas, pal = CM.TMP / "voz.wav", CM.TMP / "piezas.json", CM.TMP / "palabras_linea.json"
wh, salida = OUT / "whisper_voz.json", OUT / "oido.txt"
if not wh.exists() or wh.stat().st_mtime < voz.stat().st_mtime:
    print("Whisper de toda la voz editada (wh.py)...")
    subprocess.run([str(PYW), str(AQ / "wh.py"), str(voz), str(wh)], check=True, stderr=subprocess.DEVNULL)
P = json.load(open(piezas)); L = json.load(open(pal)); WH = json.load(open(wh))


def leer(p):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).astype(np.float64)


def env(x, hop=120, win=240):
    return 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(win) / win, "same")[::hop] + 1e-12))


x = leer(voz); X = leer(FUENTE)
E = env(x); FR = 400                                   # cuadros de 2,5 ms
CORTES = [p[0] for p in P[1:]]
lejos = np.ones(len(E), bool)
for c in CORTES:
    lejos[max(0, int((c - 0.02) * FR)):int((c + 0.02) * FR)] = False
PISO = np.percentile(E[lejos], 2); CALL = PISO + 6; VOZ = PISO + 14
F0 = yin(x, th=0.3); F0R = 100                         # cada 10 ms
# flujo espectral (10 ms) para vocales sostenidas
N, H = 1024, 480
fr = np.lib.stride_tricks.sliding_window_view(x, N)[::H] * np.hanning(N)
S = np.abs(np.fft.rfft(fr, axis=1)) ** 2
bordes = np.unique(np.geomspace(4, 400, 33).astype(int))     # hasta ~19 kHz, bandas log
B = np.log10(np.stack([S[:, a:b].sum(1) for a, b in zip(bordes[:-1], bordes[1:])], 1) + 1e-10)
FLUJO = np.r_[0, np.abs(np.diff(B, axis=0)).mean(1)]


def sil(w):
    w = unicodedata.normalize("NFD", w.lower()); w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    w = re.sub(r"[^a-zñ]", "", w)
    g = re.findall(r"[aeiouy]+", w)
    n = 0
    for v in g:   # hiato entre fuertes (a, e, o) = dos sílabas
        n += 1 + sum(1 for a, b in zip(v, v[1:]) if a in "aeo" and b in "aeo")
    return max(n, 1)


def mmss(t): return f"{int(t // 60)}:{t % 60:05.2f}".replace(".", ",")


def pieza_de(t): return max(i for i, p in enumerate(P) if p[0] <= t + 1e-6)


out = [f"piso {PISO:.1f} dB, callado {CALL:.1f}, voz {VOZ:.1f}; {len(P)} piezas, {len(CORTES)} cortes"]

# --- 1. huecos dentro de piezas
out.append("\n## 1. Huecos callados dentro de una pieza (>= 90 ms), con la puntuación del guion")
cal = E < CALL
runs, i = [], 0
while i < len(cal):
    if cal[i]:
        j = i
        while j < len(cal) and cal[j]:
            j += 1
        runs.append((i / FR, j / FR)); i = j
    else:
        i += 1
huecos = []
for a, b in runs:
    if b - a < 0.09 or a < 0.05 or b > len(E) / FR - 0.05:
        continue
    if any(a - 0.03 <= c <= b + 0.03 for c in CORTES):
        continue
    antes = [w for w in L if w["t"] < a + 0.02]; despues = [w for w in L if w["t"] >= a + 0.02]
    wa = antes[-1]["w"] if antes else "?"; wb = despues[0]["w"] if despues else "?"
    punt = bool(re.search(r"[.,;:?!…]$", wa))
    huecos.append((a, b, wa, wb, punt))
    out.append(f"{mmss(a)}  {1000 * (b - a):4.0f} ms  '{wa} | {wb}'  {'(pausa con puntuación)' if punt else '<- SIN puntuación'}"
               f"  pieza {pieza_de(a)}")

# --- 2. arrastres
out.append("\n## 2. Palabras largas (Whisper sobre el editado): duración por sílaba / mediana de la persona")
dur = []
for w in WH:
    s = sil(w["w"]); d = w["e"] - w["s"]
    dur.append(d / s)
med = np.median(dur)
for w, d in zip(WH, dur):
    if d > 2.2 * med and w["e"] - w["s"] > 0.3:
        t = w["s"]
        out.append(f"{mmss(t)}  '{w['w']}' {w['e'] - w['s']:.2f} s, {d / med:.1f}x  pieza {pieza_de(t)}"
                   f"{'  (toca un corte)' if any(w['s'] - 0.05 < c < w['e'] + 0.05 for c in CORTES) else ''}")
out.append(f"(mediana {1000 * med:.0f} ms por sílaba)")
out.append("\n## 2b. Vocales sostenidas (voz con F0, flujo espectral bajo, >= 220 ms)")
q = np.nanpercentile(FLUJO, 25)
vo = np.zeros(len(F0), bool)
for k in range(len(F0)):
    m = k * H // 480  # mismo paso de 10 ms
    vo[k] = (not np.isnan(F0[k])) and m < len(FLUJO) and FLUJO[m] < q * 1.2
k = 0
while k < len(vo):
    if vo[k]:
        j = k
        while j < len(vo) and vo[j]:
            j += 1
        if (j - k) / F0R >= 0.22:
            t = k / F0R
            ws = [w["w"] for w in WH if w["s"] - 0.05 <= t <= w["e"] + 0.05]
            out.append(f"{mmss(t)}  {1000 * (j - k) / F0R:.0f} ms  F0 {np.nanmin(F0[k:j]):.0f}-{np.nanmax(F0[k:j]):.0f} Hz  "
                       f"'{' '.join(ws)}'  pieza {pieza_de(t)}")
        k = j
    else:
        k += 1


# --- 3. tono, nivel y ritmo a cada lado de un corte (y en las pausas naturales, de referencia)
def lado(t, sentido, larg=0.4):
    """F0 mediana de los últimos/primeros 150 ms con voz y pendiente (Hz/s) en larg; nivel dB (p75 de la voz)."""
    a, b = (t - larg, t) if sentido < 0 else (t, t + larg)
    ia, ib = max(0, int(a * F0R)), int(b * F0R)
    f = F0[ia:ib]; tt = np.arange(ia, ib) / F0R
    ok = ~np.isnan(f) & (f > 70) & (f < 300)
    if ok.sum() < 4:
        return np.nan, np.nan, np.nan
    fv, tv = f[ok], tt[ok]
    borde = fv[-15:] if sentido < 0 else fv[:15]
    pend = np.polyfit(tv, fv, 1)[0] if ok.sum() > 5 else np.nan
    e = E[int(a * FR):int(b * FR)]
    e = e[e > VOZ]
    return np.median(borde), pend, (np.percentile(e, 75) if len(e) else np.nan)


def ritmo(t0, t1):
    ws = [w for w in L if t0 - 0.01 <= w["t"] < t1 - 0.01]
    s = sum(sil(w["w"]) for w in ws)
    e = E[int(t0 * FR):int(t1 * FR)]
    habla = (e > CALL).sum() / FR
    return s / habla if habla > 0.2 else np.nan


ref = []
for a, b, wa, wb, punt in huecos:
    if punt and b - a >= 0.12:
        fa, pa, ea = lado(a, -1); fb, pb, eb = lado(b, +1)
        ref.append((fb - fa, eb - ea))
ref = np.array(ref) if ref else np.zeros((0, 2))
out.append(f"\n## 3. Cortes: tono y nivel a cada lado (referencia: {len(ref)} pausas naturales con puntuación)")
if len(ref):
    out.append(f"   salto de tono natural: mediana {np.nanmedian(ref[:, 0]):+.0f} Hz, p10-p90 {np.nanpercentile(ref[:, 0], 10):+.0f}"
               f"..{np.nanpercentile(ref[:, 0], 90):+.0f}; salto de nivel natural p10-p90 {np.nanpercentile(ref[:, 1], 10):+.1f}.."
               f"{np.nanpercentile(ref[:, 1], 90):+.1f} dB")
fin = P[-1][0] + P[-1][2] - P[-1][1]
lim = [p[0] for p in P] + [fin]
rit = [ritmo(lim[i], lim[i + 1]) for i in range(len(P))]
out.append("#  t        A termina | B arranca          F0 fin A (pend)  F0 ini B (pend)  salto  nivel A->B  ritmo A->B (síl/s)")
for n, c in enumerate(CORTES, 1):
    fa, pa, ea = lado(c, -1); fb, pb, eb = lado(c, +1)
    wa = [w["w"] for w in L if w["t"] < c - 0.01][-1]; wb = [w["w"] for w in L if w["t"] >= c - 0.01][0]
    marca = []
    if len(ref) and not np.isnan(fb - fa) and not (np.nanpercentile(ref[:, 0], 5) <= fb - fa <= np.nanpercentile(ref[:, 0], 95)):
        marca.append("TONO")
    if len(ref) and not np.isnan(eb - ea) and abs(eb - ea) > max(abs(np.nanpercentile(ref[:, 1], 5)), abs(np.nanpercentile(ref[:, 1], 95))):
        marca.append("NIVEL")
    if not np.isnan(rit[n - 1]) and not np.isnan(rit[n]) and abs(rit[n] - rit[n - 1]) / min(rit[n], rit[n - 1]) > 0.35:
        marca.append("RITMO")
    out.append(f"{n:2d} {mmss(c):>8}  {wa[-14:]:>14} | {wb[:14]:<14}  {fa:5.0f} ({pa:+5.0f})  {fb:5.0f} ({pb:+5.0f})  "
               f"{fb - fa:+5.0f}  {eb - ea:+5.1f} dB  {rit[n - 1]:4.1f}->{rit[n]:4.1f}  {' '.join(marca)}")

# --- 4. fuente: piso de cada toma y respiraciones en el borde
EF = env(X)
out.append("\n## 4. Fuente: piso de ruido alrededor de cada pieza y energía justo afuera de los bordes")
out.append("#  pieza  piso ±1,5 s   afuera antes (120 ms)  afuera después (120 ms)")
for k, (t0, a, b) in enumerate(P):
    ia, ib = int((a + D) * FR), int((b + D) * FR)
    zona = EF[max(0, ia - 600):ib + 600]
    piso = np.percentile(zona, 3)
    antes = EF[max(0, ia - 48):ia]; despues = EF[ib:ib + 48]
    def desc(seg):
        m = np.percentile(seg, 90)
        return f"{m:6.1f} dB{' RESP?' if piso + 8 < m < piso + 22 and (seg > piso + 8).mean() > 0.6 else ''}{' VOZ' if m >= piso + 22 else ''}"
    out.append(f"{k:2d}  {mmss(t0):>8}  {piso:6.1f} dB   {desc(antes)}   {desc(despues)}")
Path(salida).write_text("\n".join(out) + "\n")
print("\n".join(out[:2]))
