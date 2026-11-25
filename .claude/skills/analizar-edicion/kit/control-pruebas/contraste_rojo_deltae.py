import numpy as np, cv2, glob, json
res=[]
for f in sorted(glob.glob("c2/*.jpg"))+sorted(glob.glob("arcos/*.jpg")):
    im=cv2.imread(f); r=im.astype(int); B,G,R=r[...,0],r[...,1],r[...,2]
    red=((R>110)&(R>1.9*G)&(R>1.9*B)).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(red,8)
    keep=np.zeros_like(red)
    for k in range(1,n):
        x,y,w,h,a=st[k]
        if a>150 and 12<h<900 and a/(w*h)<0.85: keep[lab==k]=1   # glifos, no planos rojos llenos
    if keep.sum()<800: continue
    k1=cv2.dilate(keep,np.ones((7,7),np.uint8)); k2=cv2.dilate(keep,np.ones((31,31),np.uint8))
    ring=(k2>0)&(k1==0)
    Y=0.299*R+0.587*G+0.114*B
    ring&=~(Y>190)  # sin letra blanca
    if ring.sum()<500: continue
    lab_im=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(float); lab_im[...,0]*=100/255; lab_im[...,1:]-=128
    a=lab_im[keep>0].mean(0); b=lab_im[ring].mean(0)
    de=float(np.linalg.norm(a-b))
    res.append((f.split("/")[0]+"/"+f.split("/")[-1][:4], int(f.split("/")[-1][:4])/30, round(de,1), [round(x) for x in a], [round(x) for x in b]))
res.sort(key=lambda x:x[2])
print("cuadros con letra roja:",len(res)," ΔE<30:",sum(1 for r in res if r[2]<30)," 30-50:",sum(1 for r in res if 30<=r[2]<50))
for r in res[:15]: print(r)
json.dump(res,open("rojo.json","w"))
