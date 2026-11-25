"""Ritmo de uno o varios videos, para comparar con Gael: actividad (diferencia media entre cuadros seguidos, en gris a
108x192), picos de actividad por segundo, sacudida (cambio de la actividad de un cuadro al siguiente), % de cuadros casi
quietos y desplazamiento global de la imagen. uso: python3 ritmo.py <video1.mp4> [video2.mp4 ...]
Cómo leerlo: menos picos/s y menos sacudida p90 = más fluido. Gael: 0,40 picos/s y sacudida p90 0,65; el 06 aprobado
(renders/v5_mudo.mp4): 1,20 picos/s y sacudida p90 1,97. Si picos/s sube mucho, sobran golpes o destellos (ver picos.py)."""
import sys, subprocess, numpy as np
def load(f, w=108, h=192):
    raw = subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",f"fps=30,scale={w}:{h}","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,h,w).astype(np.float32)
def shift(a,b):
    # desplazamiento global por correlación de fase (px a 108 de ancho)
    A=np.fft.fft2(a-a.mean()); B=np.fft.fft2(b-b.mean()); R=A*np.conj(B); R/=np.abs(R)+1e-6
    r=np.abs(np.fft.ifft2(R)); y,x=np.unravel_index(r.argmax(),r.shape)
    h,w=a.shape; y=y-h if y>h//2 else y; x=x-w if x>w//2 else x
    return np.hypot(x,y), r.max()
for f in sys.argv[1:]:
    V=load(f); n=len(V)
    d=np.array([np.abs(V[i]-V[i-1]).mean() for i in range(1,n)])
    sh=np.array([shift(V[i],V[i-1])[0] for i in range(1,n)])
    cortes=(d>18).sum()
    # picos de actividad: máximos locales que superan 2x la mediana móvil de 1 s
    med=np.array([np.median(d[max(0,i-15):i+15]) for i in range(len(d))])
    picos=sum(1 for i in range(1,len(d)-1) if d[i]>d[i-1] and d[i]>=d[i+1] and d[i]>max(2*med[i],3))
    jerk=np.abs(np.diff(d))
    quieto=(d<0.6).mean()
    print(f"{f.split('/')[-1][:40]:40s} {n/30:5.1f}s | actividad mediana {np.median(d):4.2f} p90 {np.percentile(d,90):5.2f} | cortes/s {cortes/(n/30):4.2f} | picos/s {picos/(n/30):4.2f} | sacudida (jerk) mediana {np.median(jerk):4.2f} p90 {np.percentile(jerk,90):4.2f} | % cuadros casi quietos {100*quieto:4.1f} | desplaz. global mediano {np.median(sh):4.2f}px p90 {np.percentile(sh,90):4.1f}")
