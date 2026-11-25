# En qué segundo de la charla empieza cada clip de celular (correlación de envolventes de audio a 8 kHz, refinada a la
# muestra) y qué tramo del crudo cubre. uso (desde la carpeta del video): python sincro.py <desde> <hasta> nombre...
#   (trabajo/audio/charla8k.wav y trabajo/audio/<nombre>.wav los hace preparar.sh; desde/hasta: el tramo de la charla
#   que se cortó como crudo.mov). Imprime el desfase para CAMS de plan.py: desfase = offset - desde.
# Pico bajo (< 0,3) o parecido al segundo mejor (a más de 1 s): el clip no es de esa charla o el audio no alcanza; no usarlo.
import sys, numpy as np, soundfile as sf
from scipy.signal import fftconvolve
def env(x, sr, hop=80):  # envolvente cada 10 ms
    n = len(x)//hop; e = np.abs(x[:n*hop]).reshape(n, hop).mean(1)
    e = np.log(e + 1e-4); return (e - e.mean())/(e.std()+1e-9)
desde, hasta = float(sys.argv[1]), float(sys.argv[2])
ch, sr = sf.read('trabajo/audio/charla8k.wav'); E = env(ch, sr)
for c in sys.argv[3:]:
    x, _ = sf.read(f'trabajo/audio/{c}.wav'); e = env(x, sr)
    if len(e) >= len(E): print(c, 'más largo que la charla: no se puede'); continue
    cor = fftconvolve(E, e[::-1], mode='valid') / len(e)
    k = int(np.argmax(cor)); lejos = np.r_[cor[:max(0, k - 100)], cor[k + 100:]]  # segundo mejor, a más de 1 s
    a = max(0, k*80-800); seg = ch[a:a+len(x)+1600]   # refinar a la muestra alrededor de k
    cc = fftconvolve(seg, x[::-1], mode='valid'); j = int(np.argmax(np.abs(cc)))
    off = (a+j)/sr; dur = len(x)/sr; c0, c1 = max(off, desde) - desde, min(off + dur, hasta) - desde
    cubre = f'cubre crudo {c0:.1f}-{c1:.1f} s' if c1 > c0 else 'no cubre el tramo'
    dudoso = '  <-- DUDOSO' if cor[k] < 0.3 or (len(lejos) and lejos.max() > 0.8 * cor[k]) else ''
    print(f'{c}: charla {off:.3f} s, desfase {off - desde:.3f}, dura {dur:.1f} s, {cubre}, pico {cor[k]:.2f}{dudoso}')
