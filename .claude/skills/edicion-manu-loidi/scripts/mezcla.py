# Mezcla (receta de la v6b): voz suave + doble click al entrar cada imagen después de Manu + whoosh suave entre dos
# imágenes (alternando aire y barrido) + tecleo en el tipeo del gancho + golpe en la palabra grande + música ~15 LU bajo
# la voz, todo a -14 LUFS. Tema, desde y fin del gancho salen de plan.py.
# Uso: ~/.local/share/demucs-venv/bin/python mezcla.py <carpeta del video> <video mudo> <salida.mp4>
#   (con el python de demucs-venv: el python3 del sistema no tiene soundfile ni scipy; error de la v3)
import sys, os, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.expanduser('~/Claude-bases/musica-sin-copyright'))
import musica as M

B, VID, OUT = [os.path.abspath(x) for x in sys.argv[1:4]]
os.chdir(B)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tomas import PLAN, TOMAS
SR = M.SR; FPS = 60
SFX = os.path.expanduser('~/.claude/skills/edicion-heras/sfx')
TEMA, DESDE = PLAN.MUSICA
HOOK_FIN = getattr(PLAN, 'HOOK_FIN', TOMAS[0][1])   # fin del gancho (por defecto, fin de la primera toma)
CLIC_LU, WHOOSH_LU, TECLEO_LU = 15, 18, 19   # LU bajo la voz (Loidi: click 11-19)
MUS_LU, MUS_HOOK_DB = 10.5, -5              # v6: 1,5 dB menos (mediana de los 4 reels: 16,3 LU); hook ~27 LU como DaX y Da7q

d = json.load(open(f'{B}/remotion/src/datos.json'))
voz = M.leer(f'{B}/trabajo/voz_limpia.wav')   # voz suave de la v6b (limpiar_voz.py)
n = len(voz)
lv = M.lufs(voz)

def sfx_lufs(x):  # nivel del efecto mientras suena (sin la compuerta de silencio larga)
    e = (M._k(x) ** 2).sum(1); e = e[e > e.max() * 1e-3]
    return M._lu(e.mean())

def poner(pista, x, t, lu_bajo):
    g = 10 ** ((lv - lu_bajo - sfx_lufs(x)) / 20)
    i = max(0, int(t * SR)); j = min(n, i + len(x))
    pista[i:j] += x[: j - i] * g

efectos = np.zeros_like(voz)
leer = lambda c: M.leer(f'{SFX}/{c}.mp3')
golpe = lambda x: np.argmax(np.abs(x).max(1) > np.abs(x).max() * 0.5) / SR   # primer pico (el golpe del click)
pico = lambda x: np.argmax(np.abs(x).max(1)) / SR                               # máximo (el centro del whoosh)
eventos = []
IMPACTO_LU = 12

def doble(c):   # doble click tipo obturador (Da7dnsBM8Hl, Da7qFRrsU0E): el mismo click y una copia 0,11 s después
    x = leer(c); k = int(0.11 * SR); y = np.zeros((len(x) + k, 2)); y[:len(x)] += x; y[k:] += x * 0.7
    return y

# imagen después de Manu: doble click ~80 ms antes, 3 variantes rotando (nunca dos iguales seguidos, cada una 2 veces)
VARIANTES = ('clic_check', 'clic_select', 'clic_burbuja')
cortes = [p for k, p in enumerate(d['broll']) if k == 0 or d['broll'][k - 1]['b'] != p['a']]
for k, p in enumerate(cortes):
    c = VARIANTES[k % 3]; x = doble(c); t = p['a'] / FPS - 0.08
    poner(efectos, x, t - golpe(x), CLIC_LU); eventos.append((f'd{c}', round(t, 2)))
# empujes y latigazos: whoosh con el centro en el corte (DaXwezaRq-x, Dac3cisRJ2X: whoosh en cada empuje)
golpes = sorted([p['a'] / FPS for k, p in enumerate(d['broll']) if k and d['broll'][k - 1]['b'] == p['a']])
WH = ['whoosh_aire', 'whoosh_barrido']  # alternados: la tarjeta marcó el mismo dos veces en 2 s
for k, t in enumerate(golpes):
    x = leer(WH[k % len(WH)]); poner(efectos, x, t - pico(x), WHOOSH_LU); eventos.append((WH[k % len(WH)], round(t, 2)))
# tipeos: tecleo en el 1.º y el 3.º, ticks sueltos en el del medio (Da7dnsBM8Hl, Da7qFRrsU0E: sonido en cada tipeo)
tecleo = leer('tecleo_celular'); tick = leer('clic_select'); tick = tick[int(golpe(tick) * SR) - 40: int(golpe(tick) * SR) + int(0.035 * SR)].copy()
tick[-200:] *= np.linspace(1, 0, 200)[:, None]
rng = np.random.default_rng(7)
for k, tp in enumerate(d['tipeos']):
    t = tp['a'] / FPS; dur = len(tp['txt']) / 30 + 0.05
    if k % 2 == 0:
        x = tecleo[: int(dur * SR)].copy(); f = int(0.03 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]
        poner(efectos, x, t, TECLEO_LU); eventos.append(('tecleo', round(t, 2)))
    else:
        x = np.zeros((int((dur + 0.1) * SR), 2)); u = 0.0
        while u < dur:
            i = int(u * SR); j = min(len(x), i + len(tick)); x[i:j] += tick[: j - i] * 10 ** (rng.uniform(-3, 3) / 20); u += rng.uniform(0.09, 0.14)
        poner(efectos, x, t, TECLEO_LU - 2); eventos.append(('ticks', round(t, 2)))
# palabra grande: golpe grave al entrar (Da7qFRrsU0E: golpe en cada "cambió")
if d.get('grande'):
    x = leer('impacto_grave'); t = d['grande']['a'] / FPS
    poner(efectos, x, t - golpe(x), IMPACTO_LU); eventos.append(('impacto_grave', round(t, 2)))

mus = M.leer(M.ruta(TEMA), desde=DESDE, dur=n / SR + 0.1)[:n]
if len(mus) < n: mus = np.concatenate([mus, np.zeros((n - len(mus), 2))])
mus = mus * M.ducking(voz, n)[:, None]
mus *= M.nivelar(voz, mus, MUS_LU)
env = np.ones(n); h = int(HOOK_FIN * SR); r = int(0.4 * SR)
env[:h] = 10 ** (MUS_HOOK_DB / 20); env[h:h + r] = np.linspace(10 ** (MUS_HOOK_DB / 20), 1, r)
mus *= env[:, None]
fo = int(1.2 * SR); mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
# Crestas de la pista: donde la música queda a menos de PISO_LU de la voz, se baja solo esa ventana (suavizado 0,3 s)
from scipy.ndimage import uniform_filter1d, minimum_filter1d
PISO_LU = 12.0
lvz = M._lu(M._energias(voz)); lmz = M._lu(M._energias(mus)); habla = lvz > M.lufs(voz) - 10
baja = np.where(habla, np.minimum(0, (lvz - PISO_LU) - lmz), 0)          # dB, por ventana de 0,1 s
baja = uniform_filter1d(minimum_filter1d(baja, 3), 3)
g = 10 ** (np.interp(np.arange(n) / SR, np.arange(len(baja)) * 0.1 + 0.2, baja) / 20)
mus *= g[:, None]
medida = M.medir(voz[h:], mus[h:])

mezcla = voz + efectos + mus
def limitar(x, techo=0.93):   # limitador: baja solo los picos (5 ms de anticipo, 5 ms de suelta)
    e = np.abs(x).max(1); g = np.minimum(1, techo / np.maximum(e, 1e-9))
    g = uniform_filter1d(minimum_filter1d(g, 480), 240)
    return x * np.minimum(g, techo / max(np.abs(x * g[:, None]).max(), 1e-9))[:, None]
for _ in range(3):
    mezcla *= 10 ** ((-14.0 - M.lufs(mezcla)) / 20)
    mezcla = limitar(mezcla)
sf.write(f'{B}/trabajo/mezcla.wav', mezcla.astype(np.float32), SR)
sf.write(f'{B}/trabajo/musica_sola.wav', mus.astype(np.float32), SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', VID, '-i', f'{B}/trabajo/mezcla.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', OUT], check=True)
open(f'{B}/trabajo/efectos.txt', 'w').write(''.join(f'{t} {k}\n' for k, t in sorted(eventos, key=lambda e: e[1])))
print(f'mezcla {M.lufs(mezcla):.1f} LUFS; {M.texto_medida(medida)}; efectos: {len(eventos)}')
