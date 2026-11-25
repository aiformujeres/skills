# Compone la musica original estilo De4F (Mitxel Gonzalez): latido + dron en Re + pad + texturas por rafaga.
# Sale de musica/componer.py de la v4 (31/10/26): mismos sonidos y misma semilla (31102026, mismo orden de llamadas al
# azar: latido, sub, pad, reverb, R1 estatica + pitidos, R2, R3, R4, aire); los tiempos salen de plan.json y los que
# eran fijos quedan como desfases desde las rafagas (con el plan de ejemplo da la misma musica que la v4).
# Uso: ~/.local/share/demucs-venv/bin/python componer.py <proyecto>
# Salida: <proyecto>/musica/musica.wav (48 kHz, estereo, 24 bits, mismo largo en samples que tmp/voz.wav) y
#         <proyecto>/tmp/_capas.npz + _tiempos.json (para medir_musica.py). Ganancias: musica/ganancias.json si existe.
import numpy as np, soundfile as sf, os, sys, json
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan as PL  # noqa: E402

PROY = PL.proyecto()
PLN = PL.cargar(PROY)
W = str(PROY)
AQUI = os.path.join(W, 'musica')
os.makedirs(AQUI, exist_ok=True)
SR = 48000
N = sf.info(os.path.join(W, 'tmp', 'voz.wav')).frames      # v4: 3291200 = 68,5667 s = 2057 cuadros a 30 fps
T = N / SR
t = np.arange(N) / SR
rng = np.random.default_rng(31102026)

def r6(x): return round(x, 6)     # los desfases no tienen que mover ni un sample contra la v4

# Tiempos del plan: cada papel de la musica sale de la rafaga con ese sonido (v4: R1 5,91-10,59 · R2 20,02-26,48 ·
# R3 38,38-44,95 · R4 51,09-55,92 · quiebre 31-38,38 · final 66,4)
R1 = PL.por_sonido(PLN, 'estatica'); R2 = PL.por_sonido(PLN, 'pico')
R3 = PL.por_sonido(PLN, 'bloques'); R4 = PL.por_sonido(PLN, 'riser')
QUIEBRE = tuple(float(x) for x in PLN['quiebre']); FINAL = float(PLN['final'])
DRON_FIN = r6(R1[1] + 4.91); DRON_OFF = r6(R1[1] + 5.81)          # v4: 15,5 y 16,4 (dron entre R1 y R2)
SUAVE = [r6(R3[1] + d) for d in (0.35, 0.65, 2.45, 3.75)]       # v4: 45,3 45,6 47,4 48,7 (dron suave que se apaga)
PAD_BAJA = r6(R3[1] + 3.05)                                     # v4: 48,0 (pad y aire bajan)
PITIDOS = r6(R1[1] - 1.64)                                      # v4: 8,95 (pitidos al final de R1)
# Bloques de dron en R3 (prendido/apagado en seco), de ~1,1 s como De4F; los dos ultimos mas cortos (desde la entrada)
BLOQUES_R3 = [(r6(R3[0] + a), r6(R3[0] + b)) for a, b in ((0, 1.1), (2.0, 3.1), (4.0, 4.3), (4.9, 5.3))]
RAMPA = 0.003   # 3 ms: corte seco sin click de banda ancha

D1 = 36.708; D3 = 146.832; A3 = 220.0; D4 = 293.665; D5 = 587.330; D6 = 1174.66

def s2i(x): return int(round(x * SR))

def env_pts(pts):
    """Envolvente lineal por puntos [(t, g), ...]."""
    xs, ys = zip(*pts)
    return np.interp(t, xs, ys)

def puerta(a, b, r=RAMPA):
    """1 entre a y b, con rampas de r segundos (corte seco)."""
    return np.clip(np.minimum((t - a) / r + 1, (b - t) / r), 0, 1) if r > 0 else ((t >= a) & (t < b)).astype(float)

def bp(x, lo, hi, order=4):
    if lo and hi: sos = signal.butter(order, [lo, hi], 'bandpass', fs=SR, output='sos')
    elif lo: sos = signal.butter(order, lo, 'highpass', fs=SR, output='sos')
    else: sos = signal.butter(order, hi, 'lowpass', fs=SR, output='sos')
    return signal.sosfiltfilt(sos, x, axis=-1)

def sat(x, drive):
    return np.tanh(drive * x) / np.tanh(drive)

def ruido(n=N):
    return rng.standard_normal((2, n))

# ---------------------------------------------------------------- 1. LATIDO (808 con pitch que cae)
def kick(vel=1.0, f0=52.0, f1=100.0, tau_f=0.045, dur=0.62, tau_a=0.26):
    n = s2i(dur); tt = np.arange(n) / SR
    f = f0 + f1 * np.exp(-tt / tau_f)
    ph = 2 * np.pi * np.cumsum(f) / SR
    a = np.exp(-tt / tau_a) * np.minimum(tt / 0.002, 1)
    a *= np.clip((dur - tt) / 0.08, 0, 1)                  # cola sin corte
    x = sat(np.sin(ph) * a, 2.2)                           # armonicos 90-150 Hz para que se oiga en el celular
    cl = rng.standard_normal(n) * np.exp(-tt / 0.004) * 0.10
    cl = bp(cl, None, 2500, 2)
    return vel * (x + cl)

lat = np.zeros(N)
latidos = []
k = 0
while True:
    a = 0.04 + k * 1.26
    if a >= R2[0] - 0.5: break
    for off, vel in ((0.0, 1.0), (0.31, 0.62)):
        g = vel * (0.72 if R1[1] <= a < DRON_FIN else 1.0)    # mas suave bajo el dron
        kk = kick(g); i = s2i(a + off)
        lat[i:i + len(kk)] += kk[:N - i]
        latidos.append(round(a + off, 3))
    k += 1
lat = bp(lat, None, 320, 4)
lat = np.vstack([lat, lat])

# ---------------------------------------------------------------- 2. DRON en Re (sierra filtrada + saturacion)
def sierra(f, nh, ph0=0.0):
    x = np.zeros(N)
    for h in range(1, nh + 1):
        x += np.sin(2 * np.pi * f * h * t + ph0 * h) / h
    return x

dL = sierra(D1 - 0.11, 7, 0.3) + sierra(D1 + 0.09, 7, 1.7) + 0.6 * sierra(D1 * 2 + 0.05, 4, 2.2)
dR = sierra(D1 + 0.12, 7, 2.9) + sierra(D1 - 0.08, 7, 0.9) + 0.6 * sierra(D1 * 2 - 0.06, 4, 0.4)
dron = np.vstack([dL, dR]) / 3.0
dron = sat(dron, 1.8)
dron = bp(dron, 26, 200, 4)

g_dron = env_pts([(0, 0), (R1[1], 0), (R1[1] + 0.8, 0.75), (DRON_FIN, 0.75), (DRON_OFF, 0),
                  (R2[0] - 0.001, 0), (R2[0], 0.8), (R2[1], 0.8), (R2[1] + 0.4, 1.15), (QUIEBRE[0] - 0.45, 1.05), (QUIEBRE[0], 0), (T, 0)])
ond = 0.72 + 0.28 * np.cos(2 * np.pi * 0.36 * (t - R2[1]))         # vale 1 en 26,48: sin salto           # ondulante despues de R2
g_dron = np.where((t > R2[1]) & (t < QUIEBRE[0]), g_dron * ond, g_dron)
g_dron *= np.where(t < R2[0], 1, puerta(R2[0], 1e9))                  # entra en seco con R2
for a, b in BLOQUES_R3:
    g_dron += 1.35 * puerta(a, b)
g_dron += env_pts([(0, 0), (SUAVE[0], 0), (SUAVE[1], 0.6), (SUAVE[2], 0.45), (SUAVE[3], 0), (T, 0)])   # dron suave que se apaga
g_dron += 0.50 * puerta(R4[0], R4[1]) * np.clip((t - R4[0]) / 1.2, 0, 1)                # sosten debajo de R4
dron *= g_dron

# ---------------------------------------------------------------- 3. SUB DROP (R2) + golpe de entrada
sub = np.zeros(N)
i0 = s2i(R2[0]); n = s2i(2.9); tt = np.arange(n) / SR
f = 30 + 125 * np.exp(-tt / 0.75)                                    # ~155 Hz -> 30 Hz
a = np.minimum(tt / 0.004, 1) * np.where(tt < 2.2, 1, np.clip(1 - (tt - 2.2) / 0.7, 0, 1))
sub[i0:i0 + n] = sat(np.sin(2 * np.pi * np.cumsum(f) / SR) * a, 2.5)
kk = kick(1.25, f0=40, f1=120, dur=0.9, tau_a=0.4); sub[i0:i0 + len(kk)] += kk
sub = np.vstack([sub, sub])

# ---------------------------------------------------------------- 4. PAD agudo sostenido (Re3, Re4, Re5) con reverb larga
def voz_pad(f, nv=4, det=0.25):
    out = np.zeros((2, N))
    for v in range(nv):
        fv = f * (1 + det * (v - (nv - 1) / 2) / 1200 * 6)           # +-0,75 cents aprox por voz
        ph = rng.uniform(0, 2 * np.pi)
        x = np.sin(2 * np.pi * fv * t + ph) + 0.18 * np.sin(4 * np.pi * fv * t + 2 * ph)
        lfo = 0.65 + 0.35 * np.sin(2 * np.pi * rng.uniform(0.05, 0.13) * t + rng.uniform(0, 6.3))
        pan = (v / (nv - 1)) if nv > 1 else 0.5
        out[0] += x * lfo * np.cos(pan * np.pi / 2); out[1] += x * lfo * np.sin(pan * np.pi / 2)
    return out / nv

pad = 1.00 * voz_pad(D3) + 0.22 * voz_pad(A3) + 0.40 * voz_pad(D4) + 0.20 * voz_pad(D5) + 0.05 * voz_pad(D6)
# reverb larga: ruido con caida exponencial (5,5 s), decorrelada por canal
nir = s2i(5.5); ti = np.arange(nir) / SR
ir = rng.standard_normal((2, nir)) * np.exp(-ti / 1.1) * np.minimum(ti / 0.03, 1)
ir = bp(ir, 120, 5000, 2); ir /= np.sqrt((ir ** 2).sum(axis=1, keepdims=True))
# para que la cola ya este presente en el cuadro 0, se calcula la reverb sobre 6 s de "antes"
pre = s2i(6.0)
padx = np.hstack([pad[:, -pre:], pad])                                # (el pad es estacionario: sirve de pre-roll)
wet = np.vstack([signal.fftconvolve(padx[c], ir[c])[pre:pre + N] for c in range(2)])
pad = 0.45 * pad + 0.9 * wet
pdb = env_pts([(0, -12), (2.0, 0), (R1[0], 0), (R1[0] + 0.6, 3.5), (R1[1], 3.5), (R1[1] + 0.6, 0),
               (QUIEBRE[0], 0), (QUIEBRE[0] + 0.5, 1.0), (R3[0], 1.0), (R3[0] + 0.3, 0), (R3[1], 0), (PAD_BAJA, -5), (FINAL, -5), (FINAL + 0.25, 10), (T, 10)])
pad *= 10 ** (pdb / 20)

# ---------------------------------------------------------------- 5. TEXTURAS POR RAFAGA
def estatica(n):
    x = bp(ruido(n), 2000, 12000, 4)
    # crepitar: compuerta aleatoria rapida + chasquidos sueltos
    gate = np.repeat(rng.uniform(0.25, 1.0, (2, n // 480 + 1)), 480, axis=1)[:, :n]
    gate = signal.sosfiltfilt(signal.butter(2, 120, fs=SR, output='sos'), gate, axis=1)
    pops = (rng.uniform(size=(2, n)) < 25 / SR) * rng.uniform(1, 4, (2, n))
    pops = bp(pops, 3000, 14000, 2)
    return x * gate + 0.6 * pops

sfx = np.zeros((2, N))
# R1: estatica que crece (2 s) y corta en seco al salir; pitidos finos de 6 kHz (y 12,5 kHz) al final
a, b = s2i(R1[0]), s2i(R1[1])
e = estatica(b - a)
crece = 10 ** (env_pts([(0, -30), (R1[0], -30), (R1[0] + 2.0, 0), (T, 0)])[a:b] / 20)
sfx[:, a:b] += 0.45 * e * crece * puerta(R1[0], R1[1])[a:b]
pit = np.zeros(N)
tp = PITIDOS
while tp < R1[1] - 0.06:
    d = rng.choice([0.03, 0.05, 0.08]); fq = 6000 if rng.uniform() < 0.8 else 12500
    i, m = s2i(tp), s2i(d); tt = np.arange(m) / SR
    pit[i:i + m] += np.sin(2 * np.pi * fq * tt) * np.minimum(1, np.minimum(tt, d - tt) / 0.002)
    tp += d + rng.choice([0.03, 0.06, 0.09, 0.14])
sfx += 0.45 * np.vstack([pit, pit * 0.9])

# R2: rafaga de ruido fuerte en la entrada que baja a un colchon y corta en seco a 26,48
a, b = s2i(R2[0]), s2i(R2[1])
e = 0.52 * bp(ruido(b - a), 1800, 14000, 4) + 1.7 * bp(ruido(b - a), 30, 160, 2)
tt = np.arange(b - a) / SR
env = (0.30 + 0.70 * np.exp(-tt / 1.4)) * np.minimum(tt / 0.006, 1)
env *= 0.85 + 0.15 * np.sin(2 * np.pi * 7.3 * tt)                     # flameo
sfx[:, a:b] += 1.6 * e * env * puerta(R2[0], R2[1])[a:b]

# R3: subida de ruido de 0,3 s que desemboca en el corte a la cabeza (44,95)
a, b = s2i(R3[1] - 0.32), s2i(R3[1])
tt = np.arange(b - a) / SR
sfx[:, a:b] += 1.1 * bp(ruido(b - a), 2500, 12000, 4) * (tt / tt[-1]) ** 2.5 * puerta(0, R3[1])[a:b]

# R4: estatica mas suave + riser que se corta en seco al salir (55,92)
a, b = s2i(R4[0]), s2i(R4[1])
e = estatica(b - a)
sfx[:, a:b] += 0.40 * e * np.clip((t[a:b] - R4[0]) / 1.0, 0, 1) * puerta(R4[0], R4[1])[a:b]
ra = s2i(R4[1] - 3.0)
nr = b - ra
f_, tq, Z = signal.stft(ruido(nr), fs=SR, nperseg=2048)
fc = 1800 * (9000 / 1800) ** (tq / tq[-1])                              # banda que sube de 1,8 a 9 kHz
mask = np.exp(-0.5 * (np.log2(np.maximum(f_[:, None], 1) / fc[None, :]) / 0.35) ** 2)
_, rz = signal.istft(Z * mask[None], fs=SR, nperseg=2048)
rz = rz[:, :nr]
tt = np.arange(nr) / SR
fs_ = 2600 * (6200 / 2600) ** (tt / tt[-1])                             # tono que sube, fuera del medio de la voz
ton = np.sin(2 * np.pi * np.cumsum(fs_) / SR) * 0.25
amp = (tt / tt[-1]) ** 2.2
sfx[:, ra:b] += 1.3 * (rz + ton) * amp * puerta(0, R4[1])[ra:b]

# aire: siseo muy bajo y constante (en De4F los tramos de cabeza tienen agudos a -56 dB; la estatica sube +12 dB sobre eso)
aire = bp(ruido(), 2500, 11000, 2)
aire *= 10 ** (env_pts([(0, 0), (QUIEBRE[0], 0), (QUIEBRE[0] + 0.5, -4), (R3[0], -4), (R3[0] + 0.01, 0), (R3[1], 0), (PAD_BAJA, -4), (T, -4)]) / 20)

# ---------------------------------------------------------------- 6. MEZCLA DE CAPAS Y BUS
G = json.load(open(os.path.join(AQUI, 'ganancias.json'))) if os.path.exists(os.path.join(AQUI, 'ganancias.json')) \
    else {'latido': -17.4, 'dron': -17.4, 'sub': -20.4, 'pad': -16.5, 'sfx': -28.0, 'aire': -50.0, 'total': 0.7}
capas = {'latido': lat, 'dron': dron, 'sub': sub, 'pad': pad, 'sfx': sfx, 'aire': aire}
for kx in capas:
    capas[kx] = capas[kx] * 10 ** (G[kx] / 20)
mix = sum(capas.values())

# hueco para la voz: -6 dB de 250 Hz a 2 kHz (curva suave, fase cero) + pasaaltos 22 Hz
def eq_bus(x):
    F = np.fft.rfft(x, axis=1); fr = np.fft.rfftfreq(x.shape[1], 1 / SR)
    lf = np.log2(np.maximum(fr, 1))
    hueco = 0.5 * (np.tanh((lf - np.log2(250)) * 4) - np.tanh((lf - np.log2(2000)) * 4)) * -6.0
    hp = 1 / np.sqrt(1 + (22 / np.maximum(fr, 1e-3)) ** 8)
    return np.fft.irfft(F * 10 ** (hueco / 20) * hp, n=x.shape[1], axis=1)

for kx in capas:
    capas[kx] = eq_bus(capas[kx]) * 10 ** (G['total'] / 20)
arr = np.minimum(t / 0.005, 1)                                          # 5 ms al inicio para que el cuadro 0 no haga click
for kx in capas: capas[kx] = capas[kx] * arr
mix = sum(capas.values())
pk = np.abs(mix).max()
print('pico', round(20 * np.log10(pk), 2), 'dBFS')
if pk > 0.89:                                                         # techo -1 dBFS
    mix *= 0.89 / pk
    for kx in capas: capas[kx] *= 0.89 / pk
assert mix.shape[1] == N
sf.write(os.path.join(AQUI, 'musica.wav'), mix.T.astype(np.float32), SR, subtype='PCM_24')
np.savez_compressed(os.path.join(os.environ.get('CAPAS_DIR', os.path.join(os.path.dirname(AQUI), 'tmp')), '_capas.npz'), **{k: v.astype(np.float32) for k, v in capas.items()})
json.dump({'latidos': latidos, 'bloques_r3': BLOQUES_R3, 'N': N}, open(os.path.join(os.environ.get('CAPAS_DIR', os.path.join(os.path.dirname(AQUI), 'tmp')), '_tiempos.json'), 'w'))
print('ok', N, 'samples', N / SR, 's')
