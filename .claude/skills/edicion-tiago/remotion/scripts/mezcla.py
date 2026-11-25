#!/usr/bin/env python3
"""Audio de la entrega: voz + música (según HOOK_CON_MUSICA, con fundidos donde entra y donde sale: nunca a golpe)
+ efectos del plan, a SONIDO.lufs (-14) / SONIDO.picoDb (-1 dBTP) con loudnorm en dos pasadas y modo lineal (una sola
ganancia, sin compresión). Si los picos no dejan subir lineal, antes se limitan solo los picos. Informe contra
analizar-edicion/aprendizaje/preferencias.json.

La música se ajusta sola para quedar BAJO_VOZ (13,5) - musicaDb dB bajo la voz con la medida de chequeo.py (mediana de
las ventanas de 0,4 s con voz; música + efectos, mono). El informe da esa y los LU integrados (los dos del chequeo).
Efectos: arrancan en t, desde `desde` s adentro del archivo (exportar.ts los pone por su pico, con su nivel).
Con [carpeta_stems] deja ahí voz.wav, musica.wav y efectos.wav (con la misma ganancia final) y sonido.json (con
musicaGanDb, la ganancia que quedó): render.sh los corta al tramo junto al mp4 y el chequeo los usa.

uso: ~/.local/share/demucs-venv/bin/python scripts/mezcla.py <sonido.json> <mezcla.wav> [carpeta_stems]
     (sonido.json lo hace scripts/exportar.mjs)"""
import json, math, re, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 48000
PREF = Path.home() / ".claude/skills/analizar-edicion/aprendizaje/preferencias.json"
UMBRAL = 1e-4  # -80 dBFS: debajo, la música está callada
HUECO_MIN = 0.3  # s: un silencio más corto no es una salida de la música (el kit cuenta huecos desde 0,3 s)
ANTICLIC = 0.015  # s: en esos microcortes solo un fundido corto para que no haga clic

MARGEN_AAC = 0.5  # dB: el AAC sube el pico real ~0,1-0,3 dB (sub5: la wav a -1,0 dio -0,9 en el mp4); se apunta a picoDb - 0,5
BAJO_VOZ = 13.5  # dB, mediana de ventanas con voz (control.md:80-83: 12-16, mejor 13-14)
if len(sys.argv) not in (3, 4):
    sys.exit(__doc__)
D = json.load(open(sys.argv[1]))
PICO_ENTREGA = D["picoDb"]  # el máximo del mp4 entregado
D["picoDb"] = PICO_ENTREGA - MARGEN_AAC  # lo que piden loudnorm y el limitador a la wav
OUT = Path(sys.argv[2]).expanduser().resolve()
PUB = Path(D["publico"])
N = int(round(D["duracion"] * SR))
TMP = Path(tempfile.mkdtemp(prefix="mezcla-"))


def ff(*args, **kw):
    return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", *map(str, args)], capture_output=True, **kw)


def leer(p):
    r = ff("-v", "error", "-i", p, "-f", "f32le", "-ac", 2, "-ar", SR, "-", check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def ajustar(x):
    x = x[:N]
    return np.pad(x, ((0, N - len(x)), (0, 0))) if len(x) < N else x


def rampa(k, sube=True):
    """Coseno elevado 0 -> 1 (o 1 -> 0) en k muestras."""
    r = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k)) if k > 0 else np.zeros(0)
    return (r if sube else r[::-1])[:, None]


def tramos_que_suenan(x):
    """[(ini, fin)] en muestras donde la música suena (bloques de 5 ms sobre UMBRAL, al borde exacto de la muestra)."""
    a = np.abs(x).max(1) > UMBRAL
    b = 240
    nb = len(a) // b
    blo = np.r_[a[: nb * b].reshape(nb, b).any(1), a[nb * b:].any()] if len(a) % b else a.reshape(nb, b).any(1)
    out, i = [], 0
    while i < len(blo):
        if blo[i]:
            j = i
            while j < len(blo) and blo[j]:
                j += 1
            ini = i * b + int(np.argmax(a[i * b:(i + 1) * b]))
            seg = a[(j - 1) * b:j * b]
            fin = (j - 1) * b + len(seg) - int(np.argmax(seg[::-1]))
            out.append([ini, fin])
            i = j
        else:
            i += 1
    return out


def fundir(x, ent, sal):
    """Fundido de entrada al arrancar cada tramo y de salida al terminar; en microcortes (< HUECO_MIN) solo anticlic."""
    tr = tramos_que_suenan(x)
    hecho = []
    for k, (ini, fin) in enumerate(tr):
        hueco_antes = ini - tr[k - 1][1] if k else N  # el arranque del video también es una entrada
        hueco_despues = tr[k + 1][0] - fin if k + 1 < len(tr) else N  # el final del video también es una salida
        largo = fin - ini
        fe = int((ent if hueco_antes >= HUECO_MIN * SR else ANTICLIC) * SR)
        fs = int((sal if hueco_despues >= HUECO_MIN * SR else ANTICLIC) * SR)
        fe, fs = min(fe, largo // 2), min(fs, largo // 2)
        x[ini:ini + fe] *= rampa(fe)
        x[fin - fs:fin] *= rampa(fs, sube=False)
        if fe > ANTICLIC * SR + 1:
            hecho.append(f"entra {ini / SR:.2f}")
        if fs > ANTICLIC * SR + 1:
            hecho.append(f"sale {fin / SR:.2f}")
    return x, hecho


def loudnorm(src, extra=""):
    """Primera pasada (o segunda con `extra`): devuelve el JSON que imprime loudnorm."""
    r = ff("-i", src, "-af", f"loudnorm=I={D['lufs']}:TP={D['picoDb']}:LRA={LRA}{extra}:print_format=json",
           "-f", "null", "-", text=True)
    return json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])


def ebur128(src):
    r = ff("-i", src, "-af", "ebur128=peak=true", "-f", "null", "-", text=True).stderr
    s = r[r.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1))
    lra = float(re.search(r"LRA:\s+(-?[\d.]+) LU", s).group(1))
    tp = float(re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS", s).group(1))
    return i, lra, tp


def lufs_de(x):
    p = TMP / "medir.wav"
    sf.write(p, x, SR, subtype="FLOAT")
    return ebur128(p)[0]


def bajo_la_voz(voz, acomp):
    """LUFS integrados de la voz - los del acompañamiento, con las pistas limpias (la cuenta de
    kit/scripts_datos_base/musica.py: la v4 da 15,0). Se compara la música sola: el kit (medir.py, Demucs sobre el
    video) mide el colchón con el percentil 20 en 2 s, que deja afuera los efectos (golpes cortos); así la v4 con
    efectos le da 15,5. Integrados, los efectos pesan de más (la v4 + la Demo: ~9 LU) y no se comparan."""
    return lufs_de(voz) - lufs_de(acomp)


# ---------------------------------------------------------------- pistas
voz = ajustar(leer(PUB / D["voz"]))
mus = ajustar(leer(PUB / D["musica"]))
mus, fundidos = fundir(mus, D["fundido"]["entra"], D["fundido"]["sale"])
efx = np.zeros((N, 2), np.float32)
cache = {}
for e in D["efectos"]:
    s = cache.setdefault(e["archivo"], leer(PUB / e["archivo"]))
    s = s / (np.abs(s).max() + 1e-9) * 10 ** (e["db"] / 20)
    s = s[int(round(e.get("desde", 0) * SR)):]
    i = int(round(e["t"] * SR))
    k = min(len(s), N - i)
    if k <= 0:
        continue
    cortado = len(s) > k
    s = s[:k].copy()
    if cortado:  # cortado por el final del video: que no termine en clic
        q = min(k, int(ANTICLIC * SR))
        s[k - q:] *= rampa(q, sube=False)
    efx[i:i + k] += s


# ---------------------------------------------------------------- música: la medida del chequeo (ventanas con voz)
def mono(x):
    return (x[:, 0] + x[:, 1]) * 0.7071


def sumas(x, w=0.4, hop=0.1):
    k, h = int(w * SR), int(hop * SR)
    return np.array([x[i:i + k].sum() / k for i in range(0, max(1, len(x) - k), h)])


vm, mm, em = mono(voz), mono(mus), mono(efx)
v = 20 * np.log10(np.sqrt(sumas(vm ** 2)) + 1e-9)
act = v > np.percentile(v, 90) - 15
A2, AB, B2 = sumas(mm * mm)[act], sumas(mm * em)[act], sumas(em * em)[act]


def mediana_bajo(gdb):
    g = 10 ** (gdb / 20)
    m = 20 * np.log10(np.sqrt(np.maximum(g * g * A2 + 2 * g * AB + B2, 0)) + 1e-9)
    return float(np.median(v[act] - m))


objetivo = BAJO_VOZ - D["musicaDb"]
lo, hi = -40.0, 30.0  # dB de ganancia: más ganancia, menos bajo la voz
for _ in range(50):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if mediana_bajo(mid) > objetivo else (lo, mid)
gmus = (lo + hi) / 2
mus *= 10 ** (gmus / 20)
mix = (voz + mus + efx).astype(np.float32)
pre = TMP / "pre.wav"
sf.write(pre, mix, SR, subtype="FLOAT")

# ---------------------------------------------------------------- loudnorm en dos pasadas, lineal
LRA = 20
m1 = loudnorm(pre)
LRA = min(50, max(11, math.ceil(float(m1["input_lra"])) + 1))  # lineal pide LRA medido <= LRA pedido
limitado = 0.0  # dBFS del limitador de picos (0 = no hizo falta)
for intento in range(4):
    gan = D["lufs"] - float(m1["input_i"])
    sobra = float(m1["input_tp"]) + gan - D["picoDb"]
    if sobra <= -0.1:
        break
    # los picos no dejan subir lineal: se limitan solo los picos (sobremuestreado x4, para el pico real) y se vuelve a medir
    lim = 10 ** ((D["picoDb"] - 0.3 - 0.4 * intento - gan) / 20)
    if lim < 0.0625:
        sys.exit(f"mezcla: harían falta {-20 * math.log10(lim):.1f} dB de limitador; revisá los niveles")
    lim = min(lim, 1.0)
    src = TMP / f"lim{intento}.wav"
    ff("-v", "error", "-y", "-i", pre, "-af",
       f"aresample={4 * SR},alimiter=limit={lim:.5f}:attack=2:release=60:level=disabled:latency=1,aresample={SR}",
       "-c:a", "pcm_f32le", src, check=True)
    pre, limitado = src, 20 * math.log10(lim)
    m1 = loudnorm(pre)
    LRA = min(50, max(LRA, math.ceil(float(m1["input_lra"])) + 1))

medido = (f":measured_I={m1['input_i']}:measured_TP={m1['input_tp']}:measured_LRA={m1['input_lra']}"
          f":measured_thresh={m1['input_thresh']}:offset={m1['target_offset']}:linear=true")
OUT.parent.mkdir(parents=True, exist_ok=True)
r = ff("-y", "-i", pre, "-af", f"loudnorm=I={D['lufs']}:TP={D['picoDb']}:LRA={LRA}{medido}:print_format=json",
       "-ar", SR, "-c:a", "pcm_s24le", OUT, text=True)
if r.returncode:
    sys.exit(r.stderr[-2000:])
m2 = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
if m2["normalization_type"] != "linear":
    sys.exit(f"mezcla: loudnorm quedó {m2['normalization_type']}, no lineal (TP {m1['input_tp']}, LRA {m1['input_lra']})")
gan = D["lufs"] - float(m1["input_i"])

# ---------------------------------------------------------------- informe
I, lra, tp = ebur128(OUT)
pref = json.load(open(PREF)) if PREF.exists() else {}


def rango(clave, v, unidad):
    p = pref.get(clave, {})
    lo, hi = p.get("min"), p.get("max")
    ok = (lo is None or v >= lo) and (hi is None or v <= hi)
    return f"{v:.1f} {unidad} (pref {lo} a {hi}) {'OK' if ok else 'FUERA'}" if p else f"{v:.1f} {unidad}"


print(f"mezcla: {OUT}")
print(f"  música {Path(D['musica']).name} a {gmus:+.1f} dB (objetivo {objetivo:.1f} dB bajo la voz); fundidos: {', '.join(fundidos) or 'ninguno'}"
      + ("  (HOOK_CON_MUSICA sin decidir: hook sin música)" if D.get("hookConMusica") is None else ""))
print(f"  {len(D['efectos'])} efectos; loudnorm lineal {gan:+.2f} dB"
      + (f", antes limitador de picos a {limitado:.1f} dBFS" if limitado else ", sin limitador"))
print(f"  total {rango('total_lufs', I, 'LUFS')} | pico real {tp:.1f} dBTP ({'OK' if tp <= D['picoDb'] else 'FUERA'},"
      f" máx {D['picoDb']}) | LRA {lra:.1f}")
print(f"  voz sola {rango('voz_lufs', lufs_de(voz) + gan, 'LUFS')}")
print(f"  música bajo la voz (como chequeo.py): mediana con voz {mediana_bajo(gmus):.1f} dB (objetivo {objetivo:.1f});"
      f" integrados (música + efectos) {lufs_de(vm) - lufs_de(mono(mus + efx)):.1f} LU (12-16)"
      f" | música sola {rango('musica_bajo_voz_lu', bajo_la_voz(voz, mus), 'LU')}")
if len(sys.argv) == 4:  # stems con la misma ganancia que la mezcla (sin limitador)
    ST = Path(sys.argv[3])
    ST.mkdir(parents=True, exist_ok=True)
    k = 10 ** (gan / 20)
    for nom, x in (("voz", voz), ("musica", mus), ("efectos", efx)):
        sf.write(ST / f"{nom}.wav", (x * k).astype(np.float32), SR, subtype="FLOAT")
    json.dump(dict(D, picoDb=PICO_ENTREGA, musicaGanDb=round(gmus, 2), ganFinalDb=round(gan, 2)), open(ST / "sonido.json", "w"), indent=1, ensure_ascii=False)
    print(f"  stems: {ST}")
for f in TMP.iterdir():
    f.unlink()
TMP.rmdir()
