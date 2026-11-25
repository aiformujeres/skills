# datos.json para Remotion (60 cps): planos de Manu (un plano por toma, empuje lento), imágenes con fundido de entrada
# de 8 cuadros y empuje de 4,5 %/s, subtítulos blancos de hasta 3 palabras (sin pisarse, 15 cuadros mínimo), tipeo del
# gancho, una palabra grande y un énfasis al cierre. Todo sale de plan.py del video.
# uso (desde la carpeta del video): python3 datos.py  -> remotion/src/datos.json
import json, sys, re, os, difflib, unicodedata, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tomas import PLAN, TOMAS, CAMS, FPS, piezas, duracion
F = 8                 # fundido de entrada de las imágenes (la salida es de 4 cuadros, en Loidi.tsx)
EMPUJE = 0.045        # 4,5 % por segundo (juez v3b: con 1,07 %/s las fotos se veían quietas)
pz = piezas()
# texto: palabras_salida.json (completo, con puntuación). Tiempos: palabras_video.json (linea.py); el motor deja
# t=0 en los bloques del medio. Las que faltan se interpolan; la primera de cada bloque no arranca antes que su pieza.
pal = json.load(open('trabajo/heras/tmp/palabras_salida.json'))
vid = json.load(open('trabajo/palabras_video.json'))
norm = lambda x: ''.join(c for c in unicodedata.normalize('NFD', x.lower()) if c.isalpha())
sm = difflib.SequenceMatcher(None, [norm(w['w']) for w in pal], [norm(w['w']) for w in vid], autojunk=False)
for w in pal: w['t'] = None
for bl in sm.get_matching_blocks():
    for k in range(bl.size): pal[bl.a + k]['t'] = vid[bl.b + k]['a']
INI_BLOQUE = {}
bloques = []
for w in pal:
    if not bloques or bloques[-1] != w['bloque']: bloques.append(w['bloque'])
spec = importlib.util.spec_from_file_location('spec', 'trabajo/heras/spec.py'); sp = importlib.util.module_from_spec(spec); spec.loader.exec_module(sp)
ini_crudo = {b['id'] if isinstance(b, dict) else b[0]: (b['ini'] if isinstance(b, dict) else b[1]) for b in sp.BLOQUES}
for bq in bloques:
    c = ini_crudo[bq]
    INI_BLOQUE[bq] = next(tv for tv, ini, fin in pz if abs(ini - c) < 0.5)
prev = None
for k, w in enumerate(pal):
    if prev is None or prev['bloque'] != w['bloque']:
        w['t'] = max(w['t'] if w['t'] is not None else 0, INI_BLOQUE[w['bloque']] + 0.05) if w['bloque'] != bloques[0] else (w['t'] or 0.0)
    elif w['t'] is None or w['t'] <= prev['t']:
        sig = next((x['t'] for x in pal[k + 1:] if x['t'] is not None and x['t'] > prev['t']), prev['t'] + 0.3)
        w['t'] = prev['t'] + min(0.3, (sig - prev['t']) / 2)
    prev = w
DUR = duracion(pz)
N = round(DUR * FPS)
fr = lambda t: round(t * FPS)
planos, broll = [], []
LUZ = getattr(PLAN, 'LUZ', {})      # imagen oscura: más luz (v3: el aula desde atrás, x1,35)
IMG = getattr(PLAN, 'IMG', {})      # punto hacia el que empuja cada imagen (x, y en fracciones)
for i, (a, b, q) in enumerate(TOMAS):
    b = min(b, DUR)
    if q in CAMS:
        if planos: planos[-1]['b'] = fr(a)
        planos.append({'a': fr(a), 'b': fr(b), 's': 1.0, 'oy': 0.2, 'desde': fr(a)})
    else:
        if not planos: planos.append({'a': 0, 'b': fr(b), 's': 1.0, 'oy': 0.2, 'desde': 0})
        planos[-1]['b'] = fr(b)
        fx, fy = IMG.get(q, (0.5, 0.45))
        broll.append({'a': fr(a), 'b': fr(b), 'src': f'{q}.png', 'tipo': 'foto', 'desde': 0, 'z0': 1.0, 'z1': 1.0 + EMPUJE * (b - a),
                      'fx': fx, 'fy': fy, 'entra': 'fundido', 'luz': LUZ.get(q, 1)})
planos[-1]['b'] = N
# palabras con fin (el inicio de la siguiente, como mucho +0,6 s)
for k, w in enumerate(pal):
    w['f'] = min(pal[k + 1]['t'] if k + 1 < len(pal) else DUR, w['t'] + 0.6)
TIPEO = getattr(PLAN, 'TIPEO', None)     # (desde, hasta, 'TEXTO') en MAYÚS con cursor, sobre el gancho
GRANDE = getattr(PLAN, 'GRANDE', None)   # (desde, hasta, 'TEXTO') palabra remate grande, con impacto grave
ENF = getattr(PLAN, 'ENF', None)         # (desde, hasta, [[renglón 1], [renglón 2]]) énfasis del cierre, palabra por palabra
especiales = [x for x in (TIPEO, GRANDE, ENF) if x]
libre = lambda t: not any(a - 0.01 <= t < b - 0.01 for a, b, *_ in especiales)
# subtítulos: hasta 3 palabras y 18 letras, corte después de puntuación
subs, cur = [], []
def cerrar():
    if cur: subs.append({'a': cur[0]['t'], 'b': cur[-1]['f'], 'txt': ' '.join(w['w'] for w in cur)})
for w in pal:
    if not libre(w['t']): cerrar(); cur = []; continue
    largo = len(' '.join(x['w'] for x in cur + [w]))
    if cur and (cur[-1]['bloque'] != w['bloque'] or len(cur) >= 3 or largo > 18 or w['t'] - cur[-1]['f'] > 0.35): cerrar(); cur = []
    cur.append(w)
    if re.search(r'[.,?!]$', w['w']): cerrar(); cur = []
cerrar()
# cada subtítulo queda hasta que entra el siguiente (si el hueco es corto)
for s, t in zip(subs, subs[1:]):
    if t['a'] - s['b'] < 0.5: s['b'] = t['a']
subs[-1]['b'] = DUR
def limpiar(t):  # sin punto ni coma al final (Loidi), deja ? y !
    return re.sub(r'[.,]+$', '', t)
datos = {
    'n': N, 'sub_y': 880,
    'planos': planos, 'broll': broll, 'oscuro': [], 'trans': [], 'fundido': F,
    'subs': [{'a': fr(s['a']) - 2, 'b': fr(s['b']), 'txt': limpiar(s['txt']), 'color': '#FBFBFD'} for s in subs],
    'tipeos': [{'a': fr(TIPEO[0]), 'b': fr(TIPEO[1]), 'txt': TIPEO[2]}] if TIPEO else [],
    'grande': {'a': fr(GRANDE[0]), 'b': fr(GRANDE[1]), 'txt': GRANDE[2]} if GRANDE else None,
}
for x, y in zip(datos['subs'], datos['subs'][1:]): x['b'] = min(x['b'], y['a'])  # el adelanto de 2 cuadros no pisa el anterior
ss = datos['subs']  # ninguno dura menos de 0,25 s (15 cuadros): entra antes y acorta el anterior
for i, x in enumerate(ss):
    if x['b'] - x['a'] < 15:
        na = x['b'] - 15
        if i and ss[i - 1]['b'] > na and na - ss[i - 1]['a'] >= 15: ss[i - 1]['b'] = na; x['a'] = na
# énfasis: cada palabra aparece con la voz
datos['enfasis'] = None
if ENF:
    ws = [w for w in pal if ENF[0] - 0.01 <= w['t'] < ENF[1]]
    if len(ws) < sum(len(r) for r in ENF[2]):
        sys.exit(f'ENF: el texto tiene {sum(len(r) for r in ENF[2])} palabras y la voz {len(ws)} entre {ENF[0]} y {ENF[1]} s')
    it = iter(ws); ren = []
    for r in ENF[2]:
        ren.append([{'txt': x, 'f': fr(next(it)['t'] - ENF[0])} for x in r])
    datos['enfasis'] = {'a': fr(ENF[0]), 'b': fr(ENF[1]), 'renglones': ren}
    print('énfasis', [[w['txt'] for w in r] for r in ren], [w['t'] for w in ws])
json.dump(datos, open('remotion/src/datos.json', 'w'), ensure_ascii=False, indent=1)
img = sum(b['b'] - b['a'] for b in broll) / N
print(f'{N} cuadros, {len(subs)} subtítulos, imágenes {img*100:.1f} %')
for s in datos['subs']: print(f"{s['a']/60:6.2f}-{s['b']/60:6.2f} {s['txt']}")
