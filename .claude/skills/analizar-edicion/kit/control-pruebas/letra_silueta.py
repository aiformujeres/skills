import numpy as np, cv2, json, glob
from PIL import Image
T="/Users/lean/Downloads/Prueba estilo Barsol - anuncio 06 2026-09-30/v6/trabajo/"
P=json.load(open(T+"plan.json"))
caras={}
for l in open("arcos_caras.jsonl"):
    d=json.loads(l); caras[d["img"]]=d["cara"]
def plano(n):
    t=n/30
    for i,p in enumerate(P["planos"]):
        if p["ini"]<=t<p["fin"]: return i
res={}
for f in sorted(glob.glob("arcos/*.jpg")):
    k=f.split("/")[-1][:4]; n=int(k); pl=plano(n); c=caras.get(k)
    if not c: continue
    im=cv2.imread(f).astype(int); H,W=im.shape[:2]
    m=np.array(Image.open(f"arcosm/{k}.png").convert("L").resize((W,H)))>128
    B,G,R=im[...,0],im[...,1],im[...,2]; Y=0.299*R+0.587*G+0.114*B
    mx=np.maximum(np.maximum(R,G),B); mn=np.minimum(np.minimum(R,G),B); S=(mx-mn)/(mx+1e-6)
    txt=((Y>190)&(S<0.25))|((R>110)&(R>1.9*G)&(R>1.9*B))
    fx,fy,fw,fh=c[0]*W,c[1]*H,c[2]*W,c[3]*H
    zona=np.zeros_like(txt); y1=int(fy+0.25*fh); zona[:y1,:]=True
    # solo cerca de la cabeza (600 px)
    dist_out=cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5)
    zona&=dist_out<600
    t=txt&zona
    t=cv2.morphologyEx(t.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
    if t.sum()<300: continue
    sobre=(t&m).sum()/t.sum()
    d=dist_out[t&~m]
    res.setdefault(pl,[]).append((n,round(float(np.percentile(d,5)) if len(d) else 0,1),round(float(sobre)*100,1),int(t.sum())))
for pl,v in sorted(res.items()):
    p5=[x[1] for x in v]; sb=[x[2] for x in v]
    print(f"plano {pl} ({P['planos'][pl]['ini']}-{P['planos'][pl]['fin']}): cuadros con texto {len(v)}; p5 distancia texto-silueta min/mediana {min(p5)}/{np.median(p5)} px; % de letra sobre la persona max/mediana {max(sb)}/{np.median(sb)}")
    print("   ", v)
