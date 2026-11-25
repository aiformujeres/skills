#!/usr/bin/env python3
"""Audio del video entero (voz + música + efectos) de un anuncio estilo Gael Troncoso, sobre una carpeta de proyecto.
Mismas cuentas y niveles que la mezcla aprobada del anuncio 06 (03/10/26).

uso: python3 mezcla.py [salida.wav] [--proyecto <dir>] [--voz <wav>] [--musica <wav>] [--mus-entra 0] [--sonidos <dir>]
                       [--lu-mus 15.6] [--ajuste -3.7] [--lu-mx X] [--juntos-literal]
  proyecto: --proyecto, si no la variable PROYECTO, si no la carpeta actual. Rutas relativas: desde el proyecto.
  salida: <proyecto>/renders/mezcla.wav; el log queda en <proyecto>/trabajo/<nombre del wav>.log.
  ejemplo (el 06 aprobado): python3 mezcla.py --proyecto <dir> --mus-entra 7.12 --lu-mx 12

Entrada (forma del proyecto: remotion/, trabajo/, renders/, entrega/)
  voz: <proyecto>/trabajo/voz.wav (--voz), entera y en su tiempo real: el video y la voz empiezan juntos (1 s de voz = 1 s de video).
  música: <proyecto>/trabajo/musica.wav (--musica). Muda hasta --mus-entra s, fundido de entrada de 0,3 s, fundido de
    salida de 0,5 s al final del video. Si no existe, mezcla solo voz y efectos y lo avisa.
  sonidos: <proyecto>/trabajo/sonidos/e<N>.json (--sonidos, o la variable SONIDOS_DIR), N = número de escena de indice.ts:
    lista de {t, accion, tipo, dur}, t en s de la voz. Los que no existan no se usan (se pueden ir sumando escenas de a una).
  <proyecto>/remotion/src/escenas3d/indice.ts (solo se lee): cuadros de cada escena (cortes) y TOTAL.
  efectos de archivo: ~/.claude/skills/edicion-heras/sfx.

Efectos (tipos, síntesis, niveles, variación)
  viaje y golpe: 10 y 8 dB bajo la voz por sonoridad momentánea máxima (400 ms); los chicos (clic, encaje, interruptor,
  deslizador, corte, chispa, tecleo, curva): 16 dB por el máximo de la RMS de 50 ms. Después, ajuste de todos los efectos
  (por defecto -3,7 dB, el aprobado: música+efectos queda cerca de 12 LU bajo la voz).
  Variación entre repeticiones del mismo tipo (tono +-5-9 %, volumen +-2 dB; +-1 dB en viajes): el contador es por tipo
  y por escena (así una escena suena igual con o sin las demás); los whoosh de corte tienen su propio contador (por corte).
  Tiempos de cada tipo: viaje, pico en t+dur/2; curva, pico en t+0,8*dur; tecleo, clics de t a t+dur;
  chispa, tics en t y t+0,06/0,16/0,26.

Whoosh en cada corte entre escenas (cuadro `desde` de cada escena, salvo la 1)
  Si algún "viaje" de los json queda a menos de 0,15 s del corte (distancia del corte al intervalo [t, t+dur] del viaje),
  ese ya es el whoosh del corte. Si no, se agrega uno de 0,30 s con su pico en el corte. Los archivos (whoosh_barrido /
  whoosh_aire) nunca se repiten en dos cortes seguidos: los de los json no se tocan (salvo choque entre dos de ellos, que
  se cambia el segundo si no es largo) y los agregados se adaptan al corte anterior y al siguiente.
Sonidos chicos a menos de 40 ms (por su instante ancla): queda el más fuerte (RMS 50 ms ya con su ajuste). Las "curva" no
  entran en esta regla (son barridos que suben hasta su ancla, no clics): en el 06 la curva del cable (13,832 s) y la chispa
  (13,840 s) están a 8 ms y las dos están en la mezcla aprobada. Con --juntos-literal la regla vale para todos.

Salida: -14 LUFS integrados, pico real <= -1 dBTP (limitador solo si hace falta). Deja el wav (24 bits, 48 kHz, estéreo)
y el log con LUFS, pico, música/efectos vs voz, largo, sonidos por escena y comprobaciones de tiempos.
Música: por defecto sola a 15,6 LU bajo la voz; la suma música+efectos queda donde caiga (se informa, por tramos de 5 s
también). Con --lu-mx X la música se ajusta para que música+efectos quede a X LU bajo la voz (aprobado: 12)."""
import argparse, json, os, re, subprocess, sys
from functools import lru_cache
from pathlib import Path
import numpy as np

ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
ap.add_argument("salida", nargs="?", default=None, help="wav de salida (por defecto <proyecto>/renders/mezcla.wav)")
ap.add_argument("--proyecto", default=None, help="carpeta del proyecto (si no, la variable PROYECTO o la carpeta actual)")
ap.add_argument("--voz", default=None, help="voz entera (por defecto <proyecto>/trabajo/voz.wav)")
ap.add_argument("--musica", default=None, help="música (por defecto <proyecto>/trabajo/musica.wav; si no existe, mezcla sin música)")
ap.add_argument("--mus-entra", type=float, default=0.0, help="segundo del video en que entra la música (antes, muda)")
ap.add_argument("--sonidos", default=None, help="carpeta con los e<N>.json (por defecto SONIDOS_DIR o <proyecto>/trabajo/sonidos)")
ap.add_argument("--lu-mus", type=float, default=15.6, help="música sola, LU bajo la voz (15,6 = como en el 06)")
ap.add_argument("--ajuste", type=float, default=-3.7, help="ajuste de todos los efectos en dB (-3,7 = aprobado)")
ap.add_argument("--lu-mx", type=float, default=None, help="si se da: música+efectos a estos LU bajo la voz (la música se ajusta; ignora --lu-mus)")
ap.add_argument("--juntos-literal", action="store_true", help="la regla de <40 ms también vale para las 'curva'")
args = ap.parse_args(); ARGS = args

R = Path(args.proyecto or os.environ.get("PROYECTO") or os.getcwd()).expanduser().resolve()   # carpeta del proyecto


def en_proyecto(ruta):
    """ruta del usuario: absoluta tal cual, relativa desde el proyecto."""
    q = Path(ruta).expanduser()
    return q if q.is_absolute() else R / q


SR = 48000
FPS = 30
INDICE = R / "remotion/src/escenas3d/indice.ts"
SON = en_proyecto(args.sonidos or os.environ.get("SONIDOS_DIR") or "trabajo/sonidos")
VOZ = en_proyecto(args.voz or "trabajo/voz.wav")
MUS = en_proyecto(args.musica or "trabajo/musica.wav")
SFX = Path.home() / ".claude/skills/edicion-heras/sfx"
MUS_ENTRA, FUNDIDO_MUS_IN, FUNDIDO_MUS_FIN, FUNDIDO_FIN = args.mus_entra, 0.3, 0.5, 0.05
BAJO_VIAJE, BAJO_GOLPE, BAJO_CHICO = 10.0, 8.0, 16.0
VAR_P = [1.00, 1.07, 0.94, 1.05, 0.92, 1.09]      # tono entre repeticiones del mismo tipo
VAR_V = [0.0, 1.5, -1.5, 2.0, -2.0, 0.8]          # dB
OBJ_LUFS, LIM_TP = -14.0, -1.0
DIST_VIAJE_CORTE = 0.15                            # s: un viaje de los json a menos de esto del corte ya es el whoosh del corte
DUR_WHOOSH_CORTE = 0.30
CHICOS_JUNTOS = 0.040                              # s
LARGO_VIAJE = 0.6                                  # s: un viaje de esta duración o más usa el whoosh_aire largo
ARCH2 = ["whoosh_barrido", "whoosh_aire"]
PARAMS_VIAJE = {"whoosh_barrido": (0.26, 0.5, 0.05, 0.2), "whoosh_aire": (0.25, 0.5, 0.06, 0.25)}
PARAMS_LARGO = (0.6, 0.9, 0.2, 0.3)

OUT = en_proyecto(args.salida or "renders/mezcla.wav")
LOGF = R / "trabajo" / f"{OUT.stem}.log"
LU_MUS, AJUSTE_EFX = args.lu_mus, args.ajuste
LOG = []
for q, que in ((INDICE, "indice.ts"), (VOZ, "la voz"), (SFX, "la carpeta de efectos")):
    if not q.exists(): sys.exit(f"no existe {que}: {q}")
HAY_MUS = MUS.is_file()


def p(*a, log=True, ver=True):
    s = " ".join(str(x) for x in a)
    if ver: print(s)
    if log: LOG.append(s)


# ---------- escenas y cortes (indice.ts, solo lectura) ----------
txt = INDICE.read_text()
DEFS = [(int(a), int(b), int(c)) for a, b, c in re.findall(r"\{n:\s*(\d+),\s*desde:\s*(\d+),\s*hasta:\s*(\d+)", txt)]
TOTAL = int(re.search(r"export const TOTAL\s*=\s*(\d+)", txt).group(1))
assert DEFS and DEFS[-1][2] == TOTAL and all(DEFS[i][2] == DEFS[i + 1][1] for i in range(len(DEFS) - 1)), "indice.ts: escenas no consecutivas"
DUR = TOTAL / FPS
N = round(DUR * SR)
CORTES_T = [(n, d / FPS) for n, d, _ in DEFS[1:]]          # (escena que entra, instante del corte en s)


def escena_de(t):
    for n, d, h in DEFS:
        if d / FPS <= t < h / FPS: return n
    return DEFS[-1][0] if t >= DUR else DEFS[0][0]


# ---------- utilidades ----------
def leer(path):
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def ebur(x):
    """(integrado LUFS, momentáneo máximo LUFS, pico real dBTP) de un array estéreo float."""
    r = subprocess.run(["ffmpeg", "-nostdin", "-nostats", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-af", "ebur128=peak=true:metadata=1,ametadata=mode=print:file=-", "-f", "null", "-"],
                       input=np.ascontiguousarray(x, np.float32).tobytes(), capture_output=True)
    t = r.stdout.decode(errors="replace")
    M = [float(v) for v in re.findall(r"lavfi\.r128\.M=(-?[\d.]+)", t)]
    I = float(re.findall(r"lavfi\.r128\.I=(-?[\d.]+)", t)[-1])
    tp = float(re.findall(r"lavfi\.r128\.true_peak=([\d.]+)", t)[-1])
    return I, (max(M) if M else -99.0), 20 * np.log10(max(tp, 1e-9))


def lufs(x):
    return ebur(x)[0]


def ajustar(x):
    x = x[:N]
    return np.pad(x, ((0, N - len(x)), (0, 0))) if len(x) < N else x


def env(x, ms=50):
    """raíz de la media de cuadrados en ventana de `ms` centrada (máximo de los dos canales); suma acumulada, rápida en largos."""
    w = max(1, int(ms / 1000 * SR))
    a = (np.abs(x).max(1) if x.ndim > 1 else np.abs(x)).astype(np.float64) ** 2
    c = np.concatenate([[0.0], np.cumsum(a)])
    i = np.arange(len(a)); lo = np.clip(i - w // 2, 0, len(a)); hi = np.clip(i - w // 2 + w, 0, len(a))
    return np.sqrt(np.maximum(c[hi] - c[lo], 0) / w)


def rampa(n, sube):
    r = np.sin(np.linspace(0, np.pi / 2, n)) ** 2          # curva suave sin click
    return (r if sube else r[::-1])[:, None]


def db(x):
    return 20 * np.log10(max(x, 1e-9))


# ---------- síntesis (todo mono, se pasa a estéreo al final) ----------
def banda(x, f1, f2):
    """pasa banda por FFT (bordes suaves de 15 %)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((f - f1 * 0.85) / (f1 * 0.15 + 1e-9), 0, 1) * np.clip((f2 * 1.15 - f) / (f2 * 0.15 + 1e-9), 0, 1)
    return np.fft.irfft(X * m, len(x))


def tiempo(ms):
    return np.arange(int(ms / 1000 * SR)) / SR


def clic(rng, f0, tau_ms, dur_ms=25, ruido=0.45):
    """clic seco: seno de f0 con ruido filtrado alrededor de f0, caída exponencial rápida, ataque de 0,2 ms. Pico = 1."""
    t = tiempo(dur_ms); e = np.exp(-t / (tau_ms / 1000)) * (1 - np.exp(-t / 0.0002))
    ru = banda(rng.standard_normal(len(t)), f0 * 0.6, f0 * 1.7); ru /= np.abs(ru).max() + 1e-9
    s = ((1 - ruido) * np.sin(2 * np.pi * f0 * t + rng.uniform(0, 6.28)) + ruido * ru) * e
    return s / (np.abs(s).max() + 1e-9)


def golpecito(f, tau_ms, dur_ms=60):
    """cuerpo grave corto (seno que cae), ataque de 0,6 ms."""
    t = tiempo(dur_ms)
    return np.sin(2 * np.pi * f * t) * np.exp(-t / (tau_ms / 1000)) * (1 - np.exp(-t / 0.0006))


def sumar(buf, s, t_s, amp=1.0):
    """suma el mono s (con su primera muestra en t_s s) en buf mono; los que se salen se recortan."""
    i = int(round(t_s * SR)); j = max(0, -i); i = max(0, i)
    k = min(len(s) - j, len(buf) - i)
    if k > 0: buf[i:i + k] += amp * s[j:j + k]


def suma(*xs):
    """suma mono de largos distintos (empiezan juntos)."""
    y = np.zeros(max(len(x) for x in xs))
    for x in xs: y[:len(x)] += x
    return y


def sint_tecleo(rng, pm, dur):
    """máquina de escribir: ráfaga de clics (golpe de tecla + cuerpo grave) irregulares de 0 a dur; el primero en 0."""
    n = max(4, int(round(dur / 0.034)))
    ts = np.linspace(0, dur - 0.012, n) + rng.uniform(-0.009, 0.009, n); ts[0] = 0; ts = np.sort(np.clip(ts, 0, dur))
    L = int((dur + 0.06) * SR); mono = np.zeros(L); Rr = np.zeros(L)
    for t in ts:
        a = rng.uniform(0.55, 1.0) if t > 0 else 1.0
        c = clic(rng, rng.uniform(2300, 4600) * pm, rng.uniform(2.0, 3.2), 18)
        th = golpecito(rng.uniform(150, 230) * pm, 7, 40) * 0.2
        pan = rng.uniform(-0.25, 0.25)
        for buf, g in ((mono, np.cos((pan + 1) * np.pi / 4)), (Rr, np.sin((pan + 1) * np.pi / 4))):
            sumar(buf, c, t, a * g); sumar(buf, th, t, a * g)
    return np.stack([mono, Rr], 1) * 1.0, 0, ts


def sint_encaje(rng, pm):
    """dos clics graves juntos (el primero más fuerte, el segundo 17 ms después y un poco más agudo)."""
    L = int(0.12 * SR); m = np.zeros(L)
    sumar(m, suma(golpecito(185 * pm, 13, 90), clic(rng, 1900 * pm, 2.5, 20) * 0.28,
                  banda(rng.standard_normal(int(0.03 * SR)), 70, 800) * np.exp(-tiempo(30) / 0.006) * 0.5), 0.0)
    sumar(m, suma(golpecito(265 * pm, 11, 80) * 0.7, clic(rng, 2300 * pm, 2.2, 20) * 0.18), 0.017)
    return np.stack([m, m], 1), 0


def sint_interruptor(rng, pm):
    """clic de interruptor: tic agudo y un 'tac' más grave 24 ms después, con cuerpo de plástico."""
    L = int(0.1 * SR); m = np.zeros(L)
    sumar(m, suma(clic(rng, 3300 * pm, 2.6, 20, 0.5), golpecito(420 * pm, 5, 30) * 0.22), 0.0)
    sumar(m, suma(clic(rng, 2100 * pm, 3.4, 20, 0.5) * 0.6, golpecito(300 * pm, 5, 30) * 0.15), 0.024)
    return np.stack([m, m], 1), 0


def sint_deslizador(rng, pm, dur=0.2):
    """deslizador: tic de agarre al principio y barrido corto de ruido filtrado (banda que sube) mientras se arrastra."""
    L = int((dur + 0.05) * SR); m = np.zeros(L); n = int(dur * SR)
    ru = rng.standard_normal(n)
    f = np.linspace(1500, 3300, n) * pm; q = 0.16                      # filtro de estado variable, centro que sube
    lp = bp = 0.0; y = np.zeros(n)
    for i in range(n):
        F = 2 * np.sin(np.pi * f[i] / SR); hp = ru[i] - lp - q * bp; bp += F * hp; lp += F * bp; y[i] = bp
    x = np.linspace(0, 1, n)
    amp = np.sin(np.pi * x ** 0.7) ** 1.2 * (1 + 0.35 * np.convolve(rng.standard_normal(n), np.ones(400) / 400, "same") * 6)
    y = y / (np.abs(y).max() + 1e-9) * np.clip(amp, 0, None)
    m[:n] += y * 0.28
    sumar(m, clic(rng, 3600 * pm, 2.4, 20), 0.0)
    return np.stack([m, m], 1), 0


def tic_chispa(rng, f0, pm):
    """tic de chispa: clic fino de 4-6 kHz de 1,5 ms con dos microchasquidos pegados detrás."""
    t = tiempo(16); m = np.zeros(len(t))
    sumar(m, clic(rng, f0 * pm, 1.5, 10, 0.55), 0.0)
    sumar(m, clic(rng, f0 * pm * 1.15, 1.0, 8, 0.6) * 0.45, rng.uniform(0.004, 0.006))
    sumar(m, clic(rng, f0 * pm * 0.9, 0.9, 8, 0.6) * 0.28, rng.uniform(0.009, 0.012))
    return m


def sint_corte(rng, pm):
    """navaja: barrido agudo de 45 ms que sube, tic seco del corte y 3 chasquidos de chispa detrás. Pico en el tic (t=0.06)."""
    L = int(0.3 * SR); m = np.zeros(L); t0 = 0.06
    sw = banda(rng.standard_normal(int(0.045 * SR)), 4500 * pm, 13000) * np.sin(np.linspace(0, np.pi / 2, int(0.045 * SR))) ** 2
    sw = sw / (np.abs(sw).max() + 1e-9) * 0.4
    sumar(m, sw, t0 - 0.045)
    sumar(m, suma(clic(rng, 5200 * pm, 3.0, 25, 0.5), clic(rng, 1800 * pm, 5, 25, 0.4) * 0.45), t0)
    for k, (dt, a) in enumerate(((0.03, 0.42), (0.075, 0.28), (0.14, 0.17))):
        sumar(m, tic_chispa(rng, rng.uniform(4800, 6400), pm), t0 + dt + rng.uniform(-0.004, 0.004), a)
    return np.stack([m, m], 1), int(t0 * SR)


def sint_chispa(rng, pm, ts_rel):
    """cadena de tics de chispa (en los instantes ts_rel, con amplitudes parejas) y 4 microtics sueltos entre medio."""
    L = int((max(ts_rel) + 0.06) * SR); m = np.zeros(L)
    for k, tr in enumerate(ts_rel):
        sumar(m, tic_chispa(rng, rng.uniform(4400, 6200), pm * (1 + 0.04 * (k % 2))), tr, 1.0 if k < 3 else 0.9)
    for tr in (0.035, 0.1, 0.13, 0.215):
        sumar(m, tic_chispa(rng, rng.uniform(4800, 6800), pm), tr + rng.uniform(-0.005, 0.005), 0.22)
    return np.stack([m, m], 1), 0


# ---------- biblioteca ----------
@lru_cache(maxsize=None)
def lib(nombre):
    s = leer(SFX / f"{nombre}.mp3")
    return s[:np.flatnonzero(np.abs(s).max(1) > 1e-4)[-1] + 1]


def tono(s, f):
    """cambia el tono (y el largo) en un factor f por FFT: f>1 sube."""
    n = len(s); m = max(2, int(round(n / f)))
    out = []
    for c in range(s.shape[1]):
        X = np.fft.rfft(s[:, c]); k = min(len(X), m // 2 + 1)
        Y = np.zeros(m // 2 + 1, complex); Y[:k] = X[:k]
        out.append(np.fft.irfft(Y, m) * m / n)
    return np.stack(out, 1).astype(np.float32)


def recortar(s, pico, pre, post, fi, fo):
    """toma [pico-pre, pico+post] s alrededor de la muestra `pico`; fundidos de fi y fo s; devuelve (s, índice del pico)."""
    a = max(0, pico - int(pre * SR)); b = min(len(s), pico + int(post * SR))
    y = s[a:b].copy(); i = pico - a
    k = min(len(y), int(fi * SR)); y[:k] *= rampa(k, True) if k > 0 else 1
    k = min(len(y), int(fo * SR)); y[-k:] *= rampa(k, False) if k > 0 else 1
    return y, i


def pico_env(s, ms):
    return int(env(s, ms).argmax())


# ---------- entrada: voz, música, json de escenas ----------
voz = ajustar(leer(VOZ))
if HAY_MUS:
    mus = ajustar(leer(MUS))
    a0 = int(round(MUS_ENTRA * SR)); mus[:a0] = 0
    f = int(FUNDIDO_MUS_IN * SR); mus[a0:a0 + f] *= rampa(f, True)
    f = int(FUNDIDO_MUS_FIN * SR); mus[-f:] *= rampa(f, False)
else:
    mus = np.zeros((N, 2), np.float32)
LV = lufs(voz)
p(f"video {TOTAL} cuadros a {FPS} cps = {DUR:.4f} s ({N} muestras) | voz {len(leer(VOZ)) / SR:.4f} s: {LV:.2f} LUFS | "
  + (f"música {MUS_ENTRA} s - fin (fundido de entrada {FUNDIDO_MUS_IN} s, de salida {FUNDIDO_MUS_FIN} s)" if HAY_MUS else "sin música"))
if not HAY_MUS: p(f"AVISO: no existe la música ({MUS}): se mezcla solo voz y efectos")
p(f"voz {VOZ} | música {MUS if HAY_MUS else '-'} | sonidos {SON}")
if not SON.is_dir(): p(f"AVISO: no existe la carpeta de sonidos ({SON}): solo los whoosh de los cortes")
p(f"parámetros: música sola {LU_MUS} LU bajo la voz | ajuste de todos los efectos {AJUSTE_EFX:+.1f} dB | out {OUT}")

eventos = []; escenas_json = []
for fj in sorted(SON.glob("e*.json"), key=lambda q: q.name):
    m_ = re.fullmatch(r"e(\d+)\.json", fj.name)
    if not m_ or not any(d[0] == int(m_.group(1)) for d in DEFS):
        p(f"AVISO: {fj.name} ignorado (no es e<N>.json con N entre 1 y {len(DEFS)})"); continue
    esc = int(m_.group(1)); escenas_json.append(esc)
    acc = sorted(json.loads(fj.read_text()), key=lambda a: a["t"])
    cuenta = {}
    for k, a in enumerate(acc):
        tp = a["tipo"]; n = cuenta.get(tp, 0); cuenta[tp] = n + 1
        eventos.append(dict(esc=esc, k=k, n=n, tipo=tp, t=float(a["t"]), dur=float(a["dur"]), accion=a.get("accion", ""), origen="json"))
p(f"escenas con json: {', '.join(f'E{e}' for e in escenas_json) or 'ninguna'} | {len(eventos)} sonidos de json")

# ---------- whoosh de corte: cuáles ya existen en los json, archivos sin repetir ----------
def dist_corte(ev, tc):
    return max(0.0, ev["t"] - tc, tc - (ev["t"] + ev["dur"]))


def arch_viaje(ev):
    return "whoosh_aire" if ev["dur"] >= LARGO_VIAJE else ARCH2[ev["n"] % 2]


for ev in eventos:
    if ev["tipo"] == "viaje": ev["arch"] = arch_viaje(ev)
cortes = []
for ci, (esc_in, tc) in enumerate(CORTES_T):
    cand = [(dist_corte(ev, tc), ev) for ev in eventos if ev["tipo"] == "viaje" and dist_corte(ev, tc) < DIST_VIAJE_CORTE]
    cub = min(cand, key=lambda q: q[0])[1] if cand else None
    cortes.append(dict(ci=ci, esc=esc_in, t=tc, cub=cub, dist=(min(cand, key=lambda q: q[0])[0] if cand else None)))
def otro(a):
    return ARCH2[1] if a == ARCH2[0] else ARCH2[0]


# los archivos de los viajes de los json no se tocan (salvo choque entre dos cortes seguidos); los agregados alternan:
# los que quedan antes del primer json se asignan hacia atrás desde él, los demás hacia adelante desde el corte anterior.
arch = [None] * len(cortes)
ij = [i for i, c in enumerate(cortes) if c["cub"] is not None]
if ij:
    arch[ij[0]] = cortes[ij[0]]["cub"]["arch"]
    for i in range(ij[0] - 1, -1, -1): arch[i] = otro(arch[i + 1])
    ini_ = ij[0] + 1
else:
    arch[0] = ARCH2[0]; ini_ = 1
for i in range(ini_, len(cortes)):
    c = cortes[i]; prev = arch[i - 1]
    if c["cub"] is not None:
        ev = c["cub"]
        if ev["arch"] == prev and ev["dur"] < LARGO_VIAJE:
            nuevo_ = otro(prev)
            p(f"AVISO: corte {i + 1} (E{c['esc'] - 1}->E{c['esc']}): el viaje de E{ev['esc']} ({ev['t']:.2f} s) usaba {ev['arch']} igual que el corte anterior; pasa a {nuevo_}")
            ev["arch"] = nuevo_
        elif ev["arch"] == prev:
            p(f"AVISO: corte {i + 1}: el viaje largo de E{ev['esc']} repite {ev['arch']} del corte anterior (no se cambia: el largo solo existe con ese archivo)")
        arch[i] = ev["arch"]
    else:
        arch[i] = otro(prev)
for ci, c in enumerate(cortes):
    c["arch"] = arch[ci]
    if c["cub"] is None:
        ev = dict(esc=c["esc"], k=-1, n=ci, tipo="viaje", t=c["t"] - DUR_WHOOSH_CORTE / 2, dur=DUR_WHOOSH_CORTE,
                  accion=f"whoosh del corte {ci + 1} (E{c['esc'] - 1} a E{c['esc']})", origen="corte", arch=c["arch"])
        eventos.append(ev); c["cub"] = ev
eventos.sort(key=lambda e: (e["t"], e["origen"] != "json"))
for ci, c in enumerate(cortes):
    p(f"corte {ci + 1:2d} E{c['esc'] - 1}->E{c['esc']} en {c['t']:.4f} s: " + (f"viaje de los json (E{c['cub']['esc']}, t {c['cub']['t']:.2f} s, dur {c['cub']['dur']:.2f} s, a {c['dist']:.3f} s del corte) {c['arch']}"
                                                                          if c["cub"]["origen"] == "json" else f"whoosh agregado, pico en el corte, {c['arch']}"))

# ---------- construir cada sonido ----------
cuenta_ev = {}
sonidos = []
for ev in eventos:
    tp = ev["tipo"]; n = ev["n"]; d = ev["dur"]
    pm = VAR_P[n % 6]; vv = VAR_V[n % 6]
    # semilla de la mezcla aprobada del 06 (14 escenas, contada desde E5): se deja igual para que el 06 suene idéntico
    rng = np.random.default_rng(100 + ev["k"] + 1000 * ((ev["esc"] - 5) % 14)) if ev["k"] >= 0 else None
    t = ev["t"]; clase = "chico"; bajo = BAJO_CHICO; usa = ""; esp = t; ts_k = None
    tag = (f"E{ev['esc']:02d} {ev['k'] + 1:02d} {tp}" if ev["origen"] == "json" else f"C{ev['n'] + 1:02d} corte→E{ev['esc']}")
    if tp == "viaje":
        clase = "mom"; bajo = BAJO_VIAJE; vv *= 0.5; esp = t + d / 2
        nom = ev["arch"]; pre, post, fi, fo = PARAMS_LARGO if d >= LARGO_VIAJE else PARAMS_VIAJE[nom]
        s = tono(lib(nom), pm); s, ip = recortar(s, pico_env(s, 50), pre, post, fi, fo); usa = nom
    elif tp == "tecleo":
        s, ip, ts_k = sint_tecleo(rng, pm, d); usa = f"síntesis ({len(ts_k)} golpes de tecla)"
    elif tp == "encaje":
        s, ip = sint_encaje(rng, pm); usa = "síntesis"
    elif tp == "clic":
        s = tono(lib("clic_select"), pm); s, ip = recortar(s, int(np.abs(s).max(1).argmax()), 0.004, 0.22, 0.0005, 0.06); usa = "clic_select"
    elif tp == "corte":
        s, ip = sint_corte(rng, pm); usa = "síntesis (navaja + tic + chispa)"
    elif tp == "interruptor":
        s, ip = sint_interruptor(rng, pm); usa = "síntesis"
    elif tp == "deslizador":
        s, ip = sint_deslizador(rng, pm, d); usa = "síntesis"
    elif tp == "curva":
        esp = t + 0.8 * d
        nom = "whoosh_rapido" if n % 2 == 0 else "brillo_whoosh"
        pre, post = 0.8 * d, 0.2 * d
        s = tono(lib(nom), pm)
        if nom == "whoosh_rapido": ipk = pico_env(s, 30)
        else: ipk = int(0.28 * SR) + int(0.8 * d * SR)                 # tramo que sube de brillo_whoosh (0,28 s en adelante)
        s, ip = recortar(s, ipk, pre, post, 0.12 if nom == "whoosh_rapido" else pre, post); usa = nom   # brillo: sube en todo el tramo
        if nom == "whoosh_rapido": s = np.stack([banda(s[:, c], 2500, 20000) for c in (0, 1)], 1).astype(np.float32)
    elif tp == "chispa":
        s, ip = sint_chispa(rng, pm, [0.0, 0.06, 0.16, 0.26]); usa = "síntesis (tics en t y destellos)"
    elif tp == "golpe":
        clase = "mom"; bajo = BAJO_GOLPE
        s = tono(lib("impacto_grave"), pm); ipk = int(env(s[:int(0.4 * SR)], 8).argmax())
        s, ip = recortar(s, ipk, 0.03, 0.9, 0.004, 0.25); usa = "impacto_grave"
    else:
        raise SystemExit(f"tipo desconocido: {tp} ({tag})")
    sonidos.append(dict(tag=tag, tipo=tp, esc=ev["esc"], origen=ev["origen"], accion=ev["accion"], t=t, esp=esp, ts_k=ts_k,
                        s=s.astype(np.float32), ip=ip, clase=clase, bajo=bajo, voldb=vv, pm=pm, usa=usa, dur=d))


def nivelar(x, clase, bajo):
    """escala x para que su nivel quede `bajo` dB bajo la voz: momentáneo máximo (400 ms) o máximo de la RMS de 50 ms."""
    if clase == "mom":
        m = ebur(np.pad(x, ((0, max(0, SR - len(x))), (0, 0))))[1]
        return x * 10 ** ((LV - bajo - m) / 20)
    e = env(x, 50).max()
    return x * 10 ** ((LV - bajo - db(e)) / 20)


for z in sonidos:
    z["x"] = (nivelar(z["s"], z["clase"], z["bajo"]) * 10 ** ((z["voldb"] + AJUSTE_EFX) / 20)).astype(np.float32)
    z["ini"] = int(round(z["esp"] * SR)) - z["ip"]
    z["fuerza"] = db(env(z["x"], 50).max())
    del z["s"]

# ---------- sonidos chicos a menos de 40 ms: queda el más fuerte ----------
descartados = []
while True:
    ch = sorted([z for z in sonidos if z["clase"] == "chico" and (ARGS.juntos_literal or z["tipo"] != "curva")], key=lambda z: z["esp"])
    par = next(((a, b) for a, b in zip(ch, ch[1:]) if b["esp"] - a["esp"] < CHICOS_JUNTOS), None)
    if par is None: break
    a, b = par; perd = a if a["fuerza"] < b["fuerza"] else b; gan = b if perd is a else a
    sonidos.remove(perd); descartados.append((perd, gan))
    p(f"JUNTOS (<{CHICOS_JUNTOS * 1000:.0f} ms): se saca {perd['tag']} ({perd['esp']:.3f} s, {perd['fuerza']:.1f} dBFS) y queda {gan['tag']} ({gan['esp']:.3f} s, {gan['fuerza']:.1f} dBFS)")
if not descartados: p(f"JUNTOS: ningún par de sonidos chicos a menos de {CHICOS_JUNTOS * 1000:.0f} ms" + ("" if ARGS.juntos_literal else " (las 'curva' no cuentan: son barridos, no clics)"))

efx = np.zeros((N, 2), np.float32)
p("SONIDOS (instante ancla = pico del sonido, en s del video = s de la voz):", ver=False)
for z in sonidos:
    x, ini = z["x"], z["ini"]
    i, j = max(0, ini), max(0, -ini); k = min(len(x) - j, N - i)
    z["cortado"] = (ini + len(x) > N) or ini < 0
    if k > 0: efx[i:i + k] += x[j:j + k]
    p(f"  {z['tag']:22s} voz {z['t']:.2f} s | ancla {z['esp']:.3f} s | {z['usa']} | tono x{z['pm']:.2f} | vol {z['voldb'] + AJUSTE_EFX:+.1f} dB | "
      f"{z['bajo']:.0f} dB bajo la voz{' (mom.)' if z['clase'] == 'mom' else ' (RMS 50 ms)'} | {z['accion'][:50]}"
      + (" | CORTADO por el borde del video" if z["cortado"] else ""), ver=False)

# ---------- ganancia de la música: música sola a LU_MUS bajo la voz ----------
mus_ef = lufs(efx)
p(f"efectos solos: {LV - mus_ef:.2f} LU bajo la voz (ajuste de todos los efectos {AJUSTE_EFX:+.1f} dB)")
gdb = 0.0
for _ in range(10 if HAY_MUS else 0):                 # sin música no hay nada que ajustar
    if ARGS.lu_mx is None: err = (LV - lufs(mus * 10 ** (gdb / 20))) - LU_MUS          # >0: está muy bajo, hay que subir
    else: err = (LV - lufs(mus * 10 ** (gdb / 20) + efx)) - ARGS.lu_mx
    if abs(err) < 0.02: break
    gdb += err
musg = mus * 10 ** (gdb / 20)
if HAY_MUS: p(f"ganancia música {gdb:+.2f} dB | música sola {LV - lufs(musg):.2f} LU bajo la voz | música+efectos {LV - lufs(musg + efx):.2f}")
if not HAY_MUS and ARGS.lu_mx is not None: p(f"AVISO: --lu-mx {ARGS.lu_mx} no se puede cumplir sin música (los efectos quedan donde caen)")

# ---------- mezcla, fundido final, -14 LUFS, limitador ----------
ff = int(FUNDIDO_FIN * SR)


def fundido_fin(x):
    x = x.copy(); x[-ff:] *= rampa(ff, False); return x


mix = fundido_fin(voz + musg + efx)


def limitar(x, limite):
    """alimiter de ffmpeg con su retardo compensado."""
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
                        f"alimiter=limit={limite:.4f}:attack=3:release=60:level=disabled", "-f", "f32le", "-"],
                       input=np.pad(x, ((0, 1000), (0, 0))).astype(np.float32).tobytes(), capture_output=True, check=True)
    y = np.frombuffer(r.stdout, np.float32).reshape(-1, 2)
    nfft = 1 << 22; c = np.fft.irfft(np.fft.rfft(y[:, 0], nfft) * np.conj(np.fft.rfft(np.pad(x, ((0, 1000), (0, 0)))[:, 0], nfft)), nfft)
    lag = int(c.argmax()); return y[lag:lag + N].copy()


g = OBJ_LUFS - lufs(mix); limite = 0.84; usa_limitador = False
for it in range(8):
    fin = mix * 10 ** (g / 20)
    if usa_limitador: fin = limitar(fin, limite)
    I, _, tp_ = ebur(fin)
    p(f"  vuelta {it}: ganancia {g:+.2f} dB{' + limitador %.3f' % limite if usa_limitador else ''} -> {I:.2f} LUFS, pico real {tp_:.2f} dBTP")
    if abs(I - OBJ_LUFS) <= 0.03 and tp_ <= LIM_TP: break
    if tp_ > LIM_TP:
        if usa_limitador: limite *= 10 ** ((LIM_TP - tp_ - 0.1) / 20)
        usa_limitador = True
    g += OBJ_LUFS - I
OUT.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                "-c:a", "pcm_s24le", str(OUT)], input=fin.astype(np.float32).tobytes(), check=True)
fin = ajustar(leer(OUT)); I, _, tp_ = ebur(fin)

# ---------- medidas ----------
gl = 10 ** (g / 20)
voz_f = fundido_fin(voz * gl); mus_f = fundido_fin(musg * gl); efx_f = fundido_fin(efx * gl)
LVf = lufs(voz_f)
p(f"FINAL: {I:.2f} LUFS integrados | pico real {tp_:.2f} dBTP | largo {len(fin)} muestras = {len(fin) / SR:.4f} s (video {DUR:.4f} s) | "
  f"limitador: {'sí %.3f' % limite if usa_limitador else 'no'}")
p(f"voz {LVf:.2f} LUFS | música sola {f'{LVf - lufs(mus_f):.2f}' if HAY_MUS else '-'} LU bajo la voz | efectos solos {LVf - lufs(efx_f):.2f} | "
  f"música+efectos {LVf - lufs(mus_f + efx_f):.2f} LU bajo la voz")
pk_voz = np.abs(voz_f).max(); pk_efx = np.abs(efx_f).max()
p(f"picos de muestra: voz {db(pk_voz):.1f} dBFS | efectos {db(pk_efx):.1f} dBFS ({db(pk_voz) - db(pk_efx):.1f} dB bajo la voz) | "
  f"mezcla {db(np.abs(fin).max()):.1f} dBFS")
# ritmo de loudness: música+efectos vs voz por tramos de 5 s (para ver que no se desbalancee en algún tramo)
tr_ = []
for a in range(0, N, 5 * SR):
    b = min(N, a + 5 * SR)
    if b - a < 2 * SR: continue
    try: tr_.append(f"{a / SR:.0f}-{b / SR:.0f} s {lufs(voz_f[a:b]) - lufs(mus_f[a:b] + efx_f[a:b]):.1f}")
    except Exception: pass
p("música+efectos bajo la voz por tramo de 5 s (LU): " + " | ".join(tr_))

# ---------- sonidos por escena ----------
p("SONIDOS POR ESCENA (después de sacar los juntos; 'whoosh corte' = el que entra a esa escena):")
tot = 0
for n, d, h in DEFS:
    zs = [z for z in sonidos if z["esc"] == n]
    cu = {}
    for z in zs: cu[z["tipo"] + (" (corte)" if z["origen"] == "corte" else "")] = cu.get(z["tipo"] + (" (corte)" if z["origen"] == "corte" else ""), 0) + 1
    p(f"  E{n:02d} ({d / FPS:.2f}-{h / FPS:.2f} s{'' if n in escenas_json else ', sin json'}): {len(zs):3d} sonidos" + (" | " + ", ".join(f"{k} {v}" for k, v in cu.items()) if cu else ""))
    tot += len(zs)
p(f"  total {tot} sonidos ({sum(1 for z in sonidos if z['origen'] == 'corte')} whoosh de corte agregados, "
  f"{sum(1 for c in cortes if c['cub']['origen'] == 'json')} de {len(cortes)} cortes ya traían viaje en el json, {len(descartados)} sonidos sacados por juntos)")

# ---------- niveles por sonido (en el archivo final) ----------
p("NIVELES POR SONIDO (ya con la ganancia final; dB bajo la voz integrada):", ver=False)
niv = {"mom": [], "chico": []}
for z in sonidos:
    pf = z["x"] * gl; z["pf"] = pf
    mom = LVf - ebur(np.pad(pf, ((0, max(0, SR - len(pf))), (0, 0))))[1]
    r50 = LVf - db(env(pf, 50).max()); z["niv"] = (mom, r50)
    niv[z["clase"]].append(mom if z["clase"] == "mom" else r50)
    p(f"  {z['tag']:22s} momentáneo máx {mom:5.1f} | RMS 50 ms máx {r50:5.1f} | pico de muestra {db(np.abs(pf).max()):6.1f} dBFS "
      f"({db(pk_voz) - db(np.abs(pf).max()):5.1f} dB bajo el pico de la voz)", ver=False)
if niv["mom"]: p(f"niveles: viaje/golpe momentáneo máx {min(niv['mom']):.1f} a {max(niv['mom']):.1f} dB bajo la voz | chicos RMS 50 ms {min(niv['chico']):.1f} a {max(niv['chico']):.1f}")

# ---------- comprobación de tiempos ----------
res = fin - (voz_f + mus_f)
dif_res = db(np.abs(res - efx_f).max())
p(f"el archivo final contiene exactamente los efectos: residual (final - voz - música) vs suma de pistas, diferencia máxima {dif_res:.1f} dBFS")
p("COMPROBACIÓN A: pico de cada sonido en su propia pista (tolerancia 30 ms)", ver=False)
ok_todo = True; n_ok = n_t = 0; fuera = []
filas_esc = {}


def pico_local(e, ini, c, w):
    """instante (s) del máximo de la envolvente local e (la pista empieza en la muestra ini) dentro de c+-w; None si queda fuera."""
    a = int((c - w) * SR) - ini; b = int((c + w) * SR) - ini
    a = max(0, a); b = min(len(e), b)
    return None if b <= a else (ini + a + int(e[a:b].argmax())) / SR


for z in sonidos:
    pf = z["pf"]; tp = z["tipo"]; e = z["esp"]; ini = z["ini"]; items = []
    if tp in ("viaje", "curva"):
        items = [(z["tag"], e, pico_local(env(pf, 50), ini, e, 0.25), "pico RMS 50 ms")]
    elif tp == "encaje":
        pb = np.stack([banda(pf[:, c].astype(np.float64), 60, 600) for c in (0, 1)], 1)
        items = [(z["tag"], e, pico_local(env(pb, 6), ini, e, 0.06), "pico RMS 6 ms (60-600 Hz)")]
    elif tp == "tecleo":
        e3 = env(pf, 3)
        items = [(f"{z['tag']} golpe {k + 1:2d}", e + tk, pico_local(e3, ini, e + tk, 0.012), "pico RMS 3 ms") for k, tk in enumerate(z["ts_k"])]
    elif tp == "chispa":
        e3 = env(pf, 3)
        items = [(f"{z['tag']} tic {k + 1}", e + r_, pico_local(e3, ini, e + r_, 0.02), "pico RMS 3 ms") for k, r_ in enumerate((0.0, 0.06, 0.16, 0.26))]
    else:
        items = [(z["tag"], e, pico_local(env(pf, 3), ini, e, 0.06), "pico RMS 3 ms")]
    for tag, ee, t_, modo in items:
        if t_ is None:
            p(f"  {tag:30s} esperado {ee:.3f} s | fuera del video, no se mide"); continue
        dif = 1000 * (t_ - ee); ok = abs(dif) <= 30; ok_todo &= ok; n_ok += ok; n_t += 1
        filas_esc.setdefault(z["esc"], [0, 0]); filas_esc[z["esc"]][0] += ok; filas_esc[z["esc"]][1] += 1
        if not ok: fuera.append(tag)
        if tp != "tecleo" or not ok or "golpe  1" in tag or tag.endswith(f"golpe {len(z['ts_k']):2d}"):
            p(f"  {tag:30s} esperado {ee:.3f} s | medido {t_:.3f} s | dif {dif:+5.0f} ms {'OK' if ok else 'FUERA'} | {modo}", ver=not ok)
p(f"COMPROBACIÓN A: {n_ok} de {n_t} instantes dentro de 30 ms" + ("" if ok_todo else "  <-- HAY FUERA: " + ", ".join(fuera[:10])))
p("   por escena: " + " | ".join(f"E{e} {a}/{b}" for e, (a, b) in sorted(filas_esc.items())))

# B: lo mismo en el residual del archivo final, con detección de transitorios (envolvente de 2 ms menos la de 30 ms);
# un sonido chico pegado a uno grande puede quedar tapado y no se ve ahí.
p("COMPROBACIÓN B: transitorios en el residual del archivo final (puede quedar tapado por un vecino más fuerte)", ver=False)
trn = np.maximum(0, env(res, 2) - env(res, 30))
rb = np.stack([banda(res[:, c].astype(np.float64), 60, 600) for c in (0, 1)], 1); e6 = env(rb, 6)
n_okb = n_tb = 0; tapados = []
for z in sonidos:
    if z["tipo"] in ("viaje", "curva", "tecleo"): continue
    tps = [(z["esp"] + r_, f"{z['tag']} tic {k + 1}") for k, r_ in enumerate((0.0, 0.06, 0.16, 0.26))] if z["tipo"] == "chispa" else [(z["esp"], z["tag"])]
    for ee, tag in tps:
        u = e6 if z["tipo"] == "encaje" else trn
        t_ = pico_local(u, 0, ee, 0.045)
        if t_ is None: continue
        dif = 1000 * (t_ - ee); ok = abs(dif) <= 30; n_okb += ok; n_tb += 1
        if not ok: tapados.append(tag)
        p(f"  {tag:30s} esperado {ee:.3f} s | medido {t_:.3f} s | dif {dif:+5.0f} ms {'OK' if ok else 'TAPADO/FUERA'}", ver=False)
p(f"COMPROBACIÓN B: {n_okb} de {n_tb} dentro de 30 ms" + ("" if not tapados else "  (tapados por un vecino: " + ", ".join(tapados[:8]) + ")"))
LOGF.parent.mkdir(parents=True, exist_ok=True)
LOGF.write_text("\n".join(LOG) + "\n")
p(f"log: {LOGF}", log=False)
