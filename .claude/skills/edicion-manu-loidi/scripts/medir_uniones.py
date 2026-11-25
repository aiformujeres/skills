# Silencio real en cada union del corte (voz.wav): tramo bajo el umbral alrededor de cada corte. uso: medir_uniones.py T
import sys, json, numpy as np, soundfile as sf
T = sys.argv[1]; x, sr = sf.read(f'{T}/tmp/voz.wav')
if x.ndim > 1: x = x.mean(1)
h = int(sr*0.01); db = np.array([20*np.log10(np.sqrt(np.mean(x[i:i+h]**2))+1e-9) for i in range(0, len(x)-h, h)])
umbral = np.median(db[db > -70]) - 25
P = json.load(open(f'{T}/tmp/piezas.json')); res = []
for p in P[1:]:
    k = int(round(p[0]*100)); a = k; b = k
    while a > 0 and db[a-1] < umbral: a -= 1
    while b < len(db)-1 and db[b] < umbral: b += 1
    res.append(((b-a)/100, p[0]))
L = np.array([r[0] for r in res])
print('umbral', round(umbral,1), 'uniones', len(L), 'mediana', round(float(np.median(L)),3), 'max', round(float(L.max()),3),
      '350-600ms', int(((L>=0.35)&(L<0.6)).sum()))
print(' '.join(f'{t:.2f}:{d:.2f}' for d, t in res))
