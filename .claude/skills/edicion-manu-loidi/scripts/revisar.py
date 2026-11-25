# Chequeo en seco antes de renderizar (no lee video): plan.py + piezas del motor + remotion/src/datos.json.
# Lo que el juez de la v3 marcó y un script puede medir solo. Sale 1 si hay algún ❌ (no renderizar).
# uso (desde la carpeta del video, después de datos.py): python revisar.py
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tomas import TOMAS, CAMS, CAMARAS, COBERTURA, FPS, piezas, duracion, tramos
mal, ojo = [], []
d = json.load(open('remotion/src/datos.json'))
F = d.get('fundido', 8)
pz = piezas(); N = round(duracion(pz) * FPS)
# 1. Tomas: arrancan en 0, sin huecos, gancho y cierre a cámara
if abs(TOMAS[0][0]) > 0.01: mal.append(f'la primera toma arranca en {TOMAS[0][0]} s, no en 0')
for (a, b, q), (c, _, r) in zip(TOMAS, TOMAS[1:]):
    if abs(b - c) > 0.01: mal.append(f'hueco o encimado entre tomas: {q} termina {b} y {r} empieza {c}')
for t, nom in ((TOMAS[0], 'gancho'), (TOMAS[-1], 'cierre')):
    if t[2] not in CAMS: mal.append(f'el {nom} tiene que ser a cámara (es la imagen "{t[2]}")')
    if t[2] == 'charla': mal.append(f'el {nom} usa la cámara de la charla')
# 2. Imágenes: 38-48 % del tiempo, ninguna de más de 3,2 s, la PNG existe
br = d['broll']
pct = sum(x['b'] - x['a'] for x in br) / N * 100
(mal if not 35 <= pct <= 50 else ojo if not 38 <= pct <= 48 else []).append(f'imágenes {pct:.1f} % del tiempo (meta 40-45)')
for x in br:
    s = (x['b'] - x['a']) / FPS
    if s > 4.0: mal.append(f"{x['src']} dura {s:.1f} s (más de ~3 s se ve quieta)")
    elif s > 3.2: ojo.append(f"{x['src']} dura {s:.1f} s (meta: hasta ~3 s)")
    if not os.path.exists(f"remotion/public/{x['src']}"):
        (ojo if os.path.exists(f"ia/{x['src']}") else mal).append(f"falta remotion/public/{x['src']}" +
                                                               (' (está en ia/: render.sh la copia)' if os.path.exists(f"ia/{x['src']}") else ''))
# 3. Cámaras: nunca la de la charla; cada cambio de celular tapado por una imagen ya entera
tr = tramos(pz)
for k0, k1, c, cr in tr:
    if c == 'charla': mal.append(f'{k0/FPS:.2f}-{k1/FPS:.2f} s se ve la cámara de la charla (ningún celular cubre): mover la toma')
    elif c in COBERTURA:  # el celular tiene que haber grabado ese momento; si falta poco, base.py congela un cuadro
        falta = max(COBERTURA[c][0] - cr, cr + (k1 - k0) / FPS - COBERTURA[c][1], 0)
        if falta > 0.3: mal.append(f'{k0/FPS:.2f}-{k1/FPS:.2f} s: la toma pide {c} en el crudo {cr:.1f} s y ese celular no lo '
                                   f'grabó (cubre {COBERTURA[c][0]:.1f}-{COBERTURA[c][1]:.1f}): otra cámara o una imagen')
        elif falta > 0.05: ojo.append(f'{k0/FPS:.2f}-{k1/FPS:.2f} s: {c} no cubre {falta:.2f} s: se congela un cuadro (v3: gancho, 0,19 s)')
inicio_toma = {round(a * FPS): q for a, b, q in TOMAS}
for (_, _, c1, _), (k, _, c2, _) in zip(tr, tr[1:]):
    if c1 == c2: continue
    if any(x['a'] + F <= k <= x['b'] for x in br): continue  # la imagen ya entró (y se va recién después del cambio)
    previa = next((q for a, b, q in reversed(TOMAS) if round(a * FPS) < k), None)
    if k in inicio_toma and previa in CAMS and inicio_toma[k] in CAMS:
        ojo.append(f'{k/FPS:.2f} s: corte directo {c1} -> {c2} entre tomas (vale solo entre ideas)')
    else:
        mal.append(f'{k/FPS:.2f} s: cambio {c1} -> {c2} a la vista: que una imagen entre antes (a + {F} cuadros <= {k/FPS:.2f})')
# 4. Escalas fijas entre 1 y 1,5 (si ya se calcularon)
for f in ('trabajo/base/base.json', 'trabajo/base/base_seco.json'):
    if os.path.exists(f):
        for k, v in json.load(open(f))['esc'].items():
            if not 0.999 <= v <= 1.501: mal.append(f'escala {v:.2f} en {k} (fuera de 1-1,5)')
        break
# 5. Subtítulos: sin pisarse, 15 cuadros o más, sin punto final
ss = d['subs']
for x, y in zip(ss, ss[1:]):
    if x['b'] > y['a']: mal.append(f"subtítulos encimados {x['b'] - y['a']} cuadros en {y['a']/FPS:.2f} s: '{x['txt']}' / '{y['txt']}'")
for x in ss:
    if x['b'] - x['a'] < 15: ojo.append(f"subtítulo de {x['b'] - x['a']} cuadros en {x['a']/FPS:.2f} s: '{x['txt']}'")
    if len(x['txt'].split()) > 3: mal.append(f"subtítulo de más de 3 palabras en {x['a']/FPS:.2f} s: '{x['txt']}'")
print(f"{N/FPS:.1f} s, {len(br)} imágenes ({pct:.1f} %), {len(ss)} subtítulos, cámaras: {sorted({c for *_, c, _ in tr})}")
for m in mal: print('❌', m)
for m in ojo: print('🟡', m)
if not mal: print('✅ listo para renderizar' + (' (mirar los 🟡)' if ojo else ''))
sys.exit(1 if mal else 0)
