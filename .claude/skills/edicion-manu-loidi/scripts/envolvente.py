# Imprime el nivel (dB, cada 20 ms) del crudo alrededor de cada segundo pedido. uso: envolvente.py crudo t1 t2 ...
import sys, subprocess, numpy as np
f = sys.argv[1]
for t in map(float, sys.argv[2:]):
    a = subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(t-0.4),'-t','0.8','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    x = np.frombuffer(a, np.float32); h = int(sys.argv[0] and 160)
    db = [20*np.log10(np.sqrt(np.mean(x[i:i+h]**2))+1e-9) for i in range(0, len(x)-h+1, h)]
    print(f'{t:7.2f}', ' '.join(f'{t-0.4+i*0.01:.2f}:{d:.0f}' for i, d in enumerate(db)))
