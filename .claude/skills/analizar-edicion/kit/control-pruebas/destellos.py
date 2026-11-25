# Brillo medio (0-1) y cambio contra el cuadro anterior (0-255, en 108x192) de cada cuadro. Solo lee cuadros con ffmpeg.
import subprocess, sys, json, numpy as np, os
W, H = 108, 192
def serie(v):
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-threads', '2', '-i', v, '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    out, prev = [], None
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        im = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(float)
        g = im.mean(2)
        out.append({'b': round(float(g.mean() / 255), 3), 'd': round(float(np.abs(g - prev).mean()), 1) if prev is not None else 0.0,
                    'rojo': round(float(((im[..., 0] - im[..., 1:].mean(2)) > 60).mean()), 3)})
        prev = g
    return out
PB = os.path.expanduser('~/Downloads/Prueba estilo Barsol - anuncio 06 2026-09-30')
BAR = os.path.expanduser('~/Downloads/Barsolmedia - analisis edicion 2026-09-29/videos/20260824_DcbdZShTGoZ.mp4')
res = {'barsol': serie(BAR), 'v6': serie(PB + '/08 - v6 - segunda vuelta.mp4'), 'v5': serie(PB + '/07 - v5 - comparada con Barsol.mp4')}
json.dump(res, open('serie_brillo.json', 'w'))
for k, s in res.items():
    b = np.array([e['b'] for e in s]); d = np.array([e['d'] for e in s])
    print(k, len(s), 'brillo med %.3f' % np.median(b), 'saltos>40: %d' % (d > 40).sum(), 'cuadros>0.8: %d' % (b > 0.8).sum(), 'cuadros<0.06: %d' % (b < 0.06).sum())
