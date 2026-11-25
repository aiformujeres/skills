"""Cuadros raros: busca cuadros sueltos de otra escena (un cuadro que se parece poco a sus dos vecinos mientras los
vecinos se parecen entre sí; típico de un corte mal puesto o de una escena que se asoma un cuadro). Gris a 54x96.
uso: python3 raros.py <video.mp4>
Cómo leerlo: imprime (cuadro, dif con el anterior, dif con el siguiente, dif entre anterior y siguiente). Lista vacía = bien;
cada cuadro listado hay que mirarlo (hoja de cortes.py alrededor de ese número)."""
import sys, subprocess, numpy as np
f=sys.argv[1]
w,h=54,96
raw=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",f"scale={w}:{h}","-f","rawvideo","-pix_fmt","gray","-"],capture_output=True).stdout
a=np.frombuffer(raw,np.uint8).reshape(-1,h,w).astype(float)
n=len(a); out=[]
for i in range(1,n-1):
    dp=np.abs(a[i]-a[i-1]).mean(); dn=np.abs(a[i]-a[i+1]).mean(); dpn=np.abs(a[i-1]-a[i+1]).mean()
    if min(dp,dn)>12 and dpn<0.5*min(dp,dn): out.append((i,round(dp,1),round(dn,1),round(dpn,1)))
print(f, n, "cuadros; raros:", out)
