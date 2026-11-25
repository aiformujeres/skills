import sys,os,re
for p in sys.argv[1:]:
    if os.path.isdir(p) or p.endswith(('.json','.tsv','.ttf','.cube','.md','.txt','.pyc','.lock')) or 'antes-' in p: continue
    try: L=open(p,errors='ignore').read().splitlines()
    except: continue
    out=[]
    for l in L[:40]:
        s=l.strip()
        if s.startswith(('#!','import ','from ','export {','"use')) or not s: 
            if out and not s: break
            continue
        if s.startswith(('#','//','/*','*','"""',"'''")) or (out and not s.startswith(('def ','const ','function','export','import'))):
            out.append(s[:220])
            if len(out)>=6: break
        elif out: break
    print(f"## {p} ({len(L)} l)"); print("  "+"\n  ".join(out[:6]))
