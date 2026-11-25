# Base vertical multicámara (1080x1920, 60 cps, sin audio): los celulares sincronizados por audio, encuadre FIJO por toma
# siguiendo la cara (escala 1,0-1,5, sin saltos de zoom ni barridos) y fundido de 4 cuadros en las uniones dentro de una
# misma toma (salto chico de la misma cámara). Debajo de las imágenes sigue el celular que grabó ese momento.
# uso (desde la carpeta del video): python3 base.py [--seco]
#   -> trabajo/base/base.mp4 + base.json, copiado a remotion/public/base_color.mp4
#   --seco: solo calcula tramos y escalas (trabajo/base/base_seco.json), sin leer video ni codificar.
import json, subprocess, sys, os, shutil, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tomas import PLAN, TOMAS, CAMS, CAMARAS, FPS, piezas, duracion, tramos as partir
W, H = 1080, 1920
SECO = '--seco' in sys.argv
pz = piezas()
N = round(duracion(pz) * FPS)
OBJ = getattr(PLAN, 'CARA_ALTO', {})   # alto de la cara en la salida por cámara (v3: 0,100 y 0,105)
TOPE = 300                              # y de arriba de la cara en la salida (Loidi ~19 % del alto)
ZMAX = 1.5                              # escala máxima: más que eso se ve pixelado y "zoom de golpe"
GRADO = 'eq=contrast=1.08:saturation=1.15:gamma=0.95'   # look v6b: color natural del aula, apenas más vivo
tramos = partir(pz)
usadas = sorted({c for _, _, c, _ in tramos})
if 'charla' in usadas:
    print('AVISO: hay tramos sin celular que los cubra: se ve la cámara de la charla (juez v3: destello). '
          'Mover la imagen o la toma para que no pase.')
# seguimiento de cara por cámara, en tiempo de la fuente (trabajo/caras/<cam>.json de caras.py)
seg = {}
for c in usadas:
    f = f'trabajo/caras/{c}.json'
    if not os.path.exists(f): sys.exit(f'falta {f}: correr caras.py')
    d = [r for r in json.load(open(f)) if r['cara']]
    if not d: sys.exit(f'{f}: Vision no encontró ninguna cara')
    t = np.array([r['t'] for r in d]); cx = np.array([r['cara'][0] + r['cara'][2] / 2 for r in d])
    cy = np.array([r['cara'][1] for r in d]); ch = np.array([r['cara'][3] for r in d])
    g = np.arange(t[0], t[-1], 0.05)
    from scipy.ndimage import gaussian_filter1d
    sm = lambda v, s: gaussian_filter1d(np.interp(g, t, v), s / 0.05)
    seg[c] = (g, sm(cx, 0.7), sm(cy, 0.7), np.interp(g, t, ch))
def pos(c, ts):
    g, X, Y, Hh = seg[c]; return np.interp(ts, g, X), np.interp(ts, g, Y), np.interp(ts, g, Hh)
# escala fija por toma (mediana del alto de cara en esa toma)
esc_toma = {}
for a, b, q in TOMAS:
    if q not in CAMARAS: continue
    hs = [np.median(pos(q, np.arange(cr, cr + (x1 - x0) / FPS, 0.1) - CAMS[q][1])[2]) for x0, x1, c, cr in tramos
          if c == q and a * FPS - 1 <= x0 < b * FPS]
    esc_toma[(a, q)] = min(max(OBJ.get(q, 0.10) / np.median(hs), 1.0), ZMAX) if hs else 1.2
# debajo de una imagen sigue el encuadre de la toma anterior (misma cámara) o el de la siguiente: así no hay salto de zoom
for i, (a, b, q) in enumerate(TOMAS):
    if q in CAMS: continue
    ant = next(((x, c) for x, y, c in reversed(TOMAS[:i]) if c in CAMS), None)
    sig = next(((x, c) for x, y, c in TOMAS[i + 1:] if c in CAMS), None)
    for c in CAMS:
        if ant and ant[1] == c and ant in esc_toma: esc_toma[(a, c)] = esc_toma[ant]
        elif sig and sig[1] == c and sig in esc_toma: esc_toma[(a, c)] = esc_toma[sig]
def toma_de(k):
    for a, b, q in TOMAS:
        if a * FPS - 0.5 <= k < b * FPS - 0.5: return a
    return TOMAS[-1][0]
def leer(c, t0, n):
    src, off = CAMS[c]
    st = t0 - off
    lead = 0
    if st < 0: lead = int(round(-st * FPS)); st = 0  # la fuente arranca después: congelar el primer cuadro
    sw, sh = (1920, 1080) if c == 'charla' else (W, H)
    vf = f'fps={FPS},scale={sw}:{sh}'   # el clip de 4K (IMG_1605) también entra a 1080x1920
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{st:.3f}', '-i', src, '-vf', vf, '-frames:v', str(n - lead),
                        '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    fr = np.frombuffer(r, np.uint8).reshape(-1, sh, sw, 3)
    if lead: fr = np.concatenate([np.repeat(fr[:1], lead, 0), fr])
    if len(fr) < n: fr = np.concatenate([fr, np.repeat(fr[-1:], n - len(fr), 0)])
    return fr[:n]
def encuadrar(c, frs, t0, esc):
    import cv2
    src, off = CAMS[c]
    ts = t0 - off + np.arange(len(frs)) / FPS
    X, Y, Hh = pos(c, ts); out = []
    for f, x, y in zip(frs, X, Y):
        if c == 'charla':
            cw = 1080 * 9 / 16; x0 = min(max(x * 1920 - cw / 2, 0), 1920 - cw)
            out.append(cv2.resize(f[:, int(x0):int(x0 + cw)], (W, H), interpolation=cv2.INTER_CUBIC)); continue
        cw, chh = W / esc, H / esc
        x0 = min(max(x * 1080 - cw / 2, 0), 1080 - cw); y0 = min(max(y * 1920 - TOPE / esc, 0), 1920 - chh)
        out.append(f if esc <= 1.001 else cv2.resize(f[int(y0):int(y0 + chh), int(x0):int(x0 + cw)], (W, H), interpolation=cv2.INTER_CUBIC))
    return np.array(out)
X = 2  # cuadros de fundido a cada lado de la unión (4 en total)
os.makedirs('trabajo/base', exist_ok=True)
if not SECO:
    enc = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-vf', GRADO, '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', 'trabajo/base/base.mp4'], stdin=subprocess.PIPE)
log = []
for i, (k0, k1, c, cr) in enumerate(tramos):
    a = toma_de(k0); esc = esc_toma.get((a, c), 1.2)
    sig = tramos[i + 1] if i + 1 < len(tramos) else None
    ant = tramos[i - 1] if i else None
    fundir_fin = sig and sig[2] == c and toma_de(sig[0]) == a and abs(sig[3] - (cr + (k1 - k0) / FPS)) > 0.02
    fundir_ini = ant and ant[2] == c and toma_de(ant[0]) == a and abs(cr - (ant[3] + (ant[1] - ant[0]) / FPS)) > 0.02
    n = k1 - k0
    if not SECO:
        frs = encuadrar(c, leer(c, cr - X / FPS, n + 2 * X), cr - X / FPS, esc).astype(np.float32)
        cuerpo = frs[X:X + n].copy()
        if fundir_ini:  # los primeros X cuadros se mezclan con la cola de la pieza anterior
            for j in range(X):
                wb = (X + j + 0.5) / (2 * X)
                cuerpo[j] = wb * cuerpo[j] + (1 - wb) * cola[j]
        if fundir_fin:  # los últimos X cuadros se mezclan con lo que viene
            sfr = encuadrar(c, leer(c, sig[3] - X / FPS, X), sig[3] - X / FPS, esc).astype(np.float32)
            for j in range(X):
                wb = (j + 0.5) / (2 * X)
                cuerpo[n - X + j] = (1 - wb) * cuerpo[n - X + j] + wb * sfr[j]
        cola = frs[X + n:X + n + X]
        enc.stdin.write(np.clip(cuerpo, 0, 255).astype(np.uint8).tobytes())
    log.append(f'{k0/FPS:6.2f}-{k1/FPS:6.2f} {c:7s} crudo {cr:7.2f} esc {esc:.2f} fundido {int(bool(fundir_ini))}{int(bool(fundir_fin))}')
    print(log[-1], flush=True)
res = {'esc': {f'{a}:{q}': float(v) for (a, q), v in esc_toma.items()}, 'tramos': log}
if SECO:
    json.dump(res, open('trabajo/base/base_seco.json', 'w'), indent=1)
    print('en seco: trabajo/base/base_seco.json')
else:
    enc.stdin.close(); enc.wait()
    json.dump(res, open('trabajo/base/base.json', 'w'), indent=1)
    os.makedirs('remotion/public', exist_ok=True)
    shutil.copy2('trabajo/base/base.mp4', 'remotion/public/base_color.mp4')
    print('listo: trabajo/base/base.mp4 -> remotion/public/base_color.mp4')
