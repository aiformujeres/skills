# Agrega la cola de la placa final: voz + 0,75 s de silencio, música sigue (misma pista, mismo nivel) con fundido.
import numpy as np, subprocess, sys, json, re
D, M, COLA, OFF = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
def lee(f, ss=None, t=None):
    cmd=["ffmpeg","-v","error"]+(["-ss",str(ss)] if ss is not None else [])+(["-t",str(t)] if t else [])+["-i",f,"-ac","2","-ar","48000","-f","f32le","-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32).reshape(-1,2)
def esc(a,f):
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar","48000","-ac","2","-i","-","-c:a","pcm_s16le",f],input=np.clip(a,-1,1).astype(np.float32).tobytes(),check=True)
voz=lee(D+"/tmp/voz.wav"); bus=lee(D+"/tmp/musica_bus.wav"); fin=len(bus)/48000
n=int(COLA*48000)
ref=bus[-48000:]; src=lee(M, fin-1-OFF, 1.0)[:len(ref)]
g=np.sqrt((ref**2).mean()/((src**2).mean()+1e-12))
tail=lee(M, fin-OFF, COLA+0.1)[:n]*g
tail*=np.linspace(1,0,n)[:,None]**2
esc(np.vstack([voz,np.zeros((n,2),np.float32)]), D+"/tmp/voz.wav")
esc(np.vstack([bus,tail]), D+"/tmp/musica_bus.wav")
P=json.load(open(D+"/tmp/piezas.json")); P[-1][2]=round(P[-1][2]+COLA,3); json.dump(P,open(D+"/tmp/piezas.json","w"))
c=open(D+"/salida/cortes.txt").read(); tot=float(re.search(r"total\s+([\d.]+)",c).group(1))
c=re.sub(r"total\s+[\d.]+", f"total {tot+COLA:.2f}", c); open(D+"/salida/cortes.txt","w").write(c)
print(f"ganancia {20*np.log10(g):.1f} dB, total {tot:.2f} -> {tot+COLA:.2f}, última pieza hasta crudo {P[-1][2]}")
