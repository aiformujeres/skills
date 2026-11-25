# Posición de la cara (Vision, 10 cps) en el tramo de cada celular que usa el plan (lo calcula solo, ±1 s).
# uso (desde la carpeta del video): python3 caras.py  -> trabajo/caras/<cam>.json  [{t, cara:[x,y,w,h]}]
# (t en segundos del clip; fracciones, y desde arriba)
import json, os, sys, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tomas import CAMS, piezas, tramos, _dur_fuente
K = os.path.expanduser('~/.claude/skills/analizar-edicion/kit/recorte_lote')
FPS = 60
rangos = {}
for k0, k1, c, cr in tramos(piezas()):
    s0, s1 = cr - CAMS[c][1], cr + (k1 - k0) / FPS - CAMS[c][1]
    a, b = rangos.get(c, (s0, s1)); rangos[c] = (min(a, s0), max(b, s1))
for cam, (a, b) in rangos.items():
    src = CAMS[cam][0]
    a, b = max(0.0, a - 1), min(_dur_fuente(src), b + 1)
    d = f'trabajo/caras/{cam}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + '/f')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', src, '-vf', 'fps=10,scale=540:-2',
                    '-q:v', '4', f'{d}/f/%05d.jpg'], check=True)
    out = subprocess.run([K, f'{d}/f', f'{d}/m', 'rapido'], capture_output=True, text=True).stdout
    res = []
    for ln in out.splitlines():
        if not ln.startswith('{'): continue
        j = json.loads(ln); n = int(j['img'].split('.')[0])
        res.append({'t': round(a + (n - 1) / 10, 2), 'cara': j['cara']})
    res.sort(key=lambda r: r['t'])
    json.dump(res, open(f'trabajo/caras/{cam}.json', 'w'))
    shutil.rmtree(f'{d}/m', ignore_errors=True)
    con = sum(1 for r in res if r['cara'])
    print(f'{cam}: {a:.1f}-{b:.1f} s del clip, {len(res)} cuadros, {con} con cara' + ('  <-- POCAS CARAS: revisar' if con < 0.7 * len(res) else ''))
