# Mide <proyecto>/musica/musica.wav (y sus capas) contra los numeros de De4F, por tramos sacados del plan.
# Uso: ~/.local/share/demucs-venv/bin/python medir_musica.py <proyecto> [--ffmpeg]   -> tmp/_medidas.json
import numpy as np, soundfile as sf, os, sys, json, subprocess, re
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan as PL  # noqa: E402

PROY = PL.proyecto()
PLN = PL.cargar(PROY)
AQUI = os.path.join(str(PROY), 'musica')
CAP = os.environ.get('CAPAS_DIR', os.path.join(str(PROY), 'tmp'))
SR = 48000
VOZ_OBJ = -14.5          # la voz va a -14,5 LUFS en la mezcla (PLAN: -15,5 a -13,5)
R1 = PL.por_sonido(PLN, 'estatica'); R2 = PL.por_sonido(PLN, 'pico')
R3 = PL.por_sonido(PLN, 'bloques'); R4 = PL.por_sonido(PLN, 'riser')
Q0 = float(PLN['quiebre'][0]); FIN = float(PLN['final'])
# tramo: (nombre, de, a, objetivo musica respecto de la voz en LU, segun De4F con voz total -14,9)
TRAMOS = [('cabeza', 0, R1[0], -8.5), ('R1 estatica', R1[0], R1[1], -8.1), ('dron+latido', R1[1], R2[0], -8.9),
          ('R2 pico', R2[0], R2[1], -5.8), ('dron ondulante', R2[1], Q0, -8.1), ('quiebre', Q0, R3[0], -13.7),
          ('R3 bloques', R3[0], R3[1], -6.8), ('pad bajo', R3[1], R4[0], -14.6), ('R4 riser', R4[0], R4[1], -11.0),
          ('pad solo', R4[1], FIN, -18.0), ('final', FIN, 999, -7.0)]
TRAMOS = [(f'{n} {a:.2f}-{min(b, 999):.2f}', a, b, o) for n, a, b, o in TRAMOS]

def kw(x):
    # filtros K de BS.1770 a 48 kHz
    b1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]; a1 = [1, -1.69065929318241, 0.73248077421585]
    b2 = [1.0, -2.0, 1.0]; a2 = [1, -1.99004745483398, 0.99007225036621]
    return signal.lfilter(b2, a2, signal.lfilter(b1, a1, x, axis=-1), axis=-1)

def lufs(x):
    if x.ndim == 1: x = x[None]
    y = kw(x); bl = int(0.4 * SR); hop = int(0.1 * SR)
    if y.shape[1] < bl: return -99.0
    ms = np.array([(y[:, i:i + bl] ** 2).mean(axis=1).sum() for i in range(0, y.shape[1] - bl + 1, hop)])
    l = -0.691 + 10 * np.log10(ms + 1e-20)
    ms = ms[l > -70]
    if not len(ms): return -99.0
    rel = -0.691 + 10 * np.log10(ms.mean()) - 10
    ms2 = ms[-0.691 + 10 * np.log10(ms) > rel]
    return round(-0.691 + 10 * np.log10(ms2.mean()), 1)

def ffmpeg_lufs(path, a, b):
    r = subprocess.run(['ffmpeg', '-nostats', '-hide_banner', '-ss', str(a), '-t', str(b - a), '-i', path,
                        '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', r)
    return float(m[-1]) if m else None

def bandas(x):
    f, p = signal.welch(x.mean(axis=0), SR, nperseg=16384)
    tot = p[(f >= 20) & (f < 20000)].sum()
    lims = [20, 60, 250, 1000, 4000, 10000, 20000]
    out = {f'{lims[i]}-{lims[i+1]}': round(100 * p[(f >= lims[i]) & (f < lims[i + 1])].sum() / tot, 1) for i in range(6)}
    cen = (f * p).sum() / p.sum()
    return out, round(cen)

def agudos_db(x, a, b):
    seg = x[:, int(a * SR):int(b * SR)].mean(axis=0)
    y = signal.sosfiltfilt(signal.butter(4, [2000, 12000], 'bandpass', fs=SR, output='sos'), seg)
    return round(10 * np.log10((y ** 2).mean() + 1e-20), 1)

if __name__ == '__main__':
    x, sr = sf.read(os.path.join(AQUI, 'musica.wav'), always_2d=True); x = x.T
    caps = np.load(os.path.join(CAP, '_capas.npz')) if os.path.exists(os.path.join(CAP, '_capas.npz')) else None
    res = {'samples': x.shape[1], 'seg': x.shape[1] / SR, 'pico_dbfs': round(20 * np.log10(np.abs(x).max()), 2)}
    res['lufs_total'] = lufs(x); res['bajo_voz_lu'] = round(VOZ_OBJ - res['lufs_total'], 1)
    res['bandas_pct'], res['centroide_hz'] = bandas(x)
    res['abajo_250_pct'] = round(res['bandas_pct']['20-60'] + res['bandas_pct']['60-250'], 1)
    filas = []
    for nom, a, b, obj in TRAMOS:
        b = min(b, x.shape[1] / SR)
        seg = x[:, int(a * SR):int(b * SR)]
        fila = {'tramo': nom, 'lufs': lufs(seg), 'obj': round(VOZ_OBJ + obj, 1), 'agudos_db': agudos_db(x, a, b)}
        if caps is not None:
            for k in caps.files: fila[k] = lufs(caps[k][:, int(a * SR):int(b * SR)])
        if '--ffmpeg' in sys.argv: fila['ffmpeg'] = ffmpeg_lufs(os.path.join(AQUI, 'musica.wav'), a, b)
        filas.append(fila)
    res['tramos'] = filas
    if '--ffmpeg' in sys.argv: res['lufs_total_ffmpeg'] = ffmpeg_lufs(os.path.join(AQUI, 'musica.wav'), 0, 99)
    if caps is not None:
        e = {k: float((caps[k] ** 2).sum()) for k in caps.files}; s = sum(e.values())
        res['capas_energia_pct'] = {k: round(100 * v / s, 1) for k, v in e.items()}
        res['capas_lufs'] = {k: lufs(caps[k]) for k in caps.files}
    print(json.dumps(res, ensure_ascii=False, indent=1))
    json.dump(res, open(os.path.join(CAP, '_medidas.json'), 'w'), ensure_ascii=False, indent=1)
