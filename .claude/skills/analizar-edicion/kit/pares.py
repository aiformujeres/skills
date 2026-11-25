#!/usr/bin/env python3
"""Compara un reel con sus re-subidas (mismo audio de voz): duracion, caption, cuadros en los mismos tiempos,
diferencia de imagen por segundo y parecido del audio. Deja una hoja por grupo en _analisis/pares/.
Uso: python pares.py <original.mp4> <repetido.mp4> [...]"""
import sys, json, subprocess, csv
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
vs = [Path(a) for a in sys.argv[1:]]
vistas = {r['codigo']: r for r in csv.DictReader(open('_analisis/reels_todos.csv'))}
def dur(v): return float(json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","json",str(v)]))["format"]["duration"])
_cache = {}
def cuadros(v):
    # un solo ffmpeg por video: 2 cuadros por segundo a 216x384
    if v not in _cache:
        r = subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(v),"-vf","fps=2,scale=216:384","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
        _cache[v] = np.frombuffer(r,np.uint8).reshape(-1,384,216,3)
    return _cache[v]
def cuadro(v, t, w=216):
    F = cuadros(v); i = int(round(t*2))
    if i >= len(F): return None
    c = F[i]
    return c if w == 216 else c[::2, ::2]
def audio(v):
    r = subprocess.run(["ffmpeg","-nostdin","-v","error","-i",str(v),"-ac","1","-ar","8000","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(r,np.float32)
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 14)
D = [dur(v) for v in vs]
T = [0, 0.5, 1, 1.5, 2, 3, 4, 6, 10, 20, 40, 60, min(D)-0.5]
T = sorted(set(t for t in T if t < min(D)))
info = []
A0 = audio(vs[0])
for v, d in zip(vs, D):
    cod = v.stem.split('_', 1)[1]
    ij = json.load(open(v.with_suffix('.info.json')))
    a = audio(v); n = min(len(a), len(A0))
    # parecido del audio: correlacion de la envolvente (50 ms) y de la onda
    env = lambda x: np.sqrt(np.convolve(x[:n]**2, np.ones(400)/400, 'valid')[::400])
    ce = float(np.corrcoef(env(A0), env(a))[0,1])
    cw = float(np.corrcoef(A0[:n], a[:n])[0,1])
    # diferencia de imagen contra el original, por segundo
    difs = []
    for t in np.arange(0.5, min(d, D[0]) - 0.6, 1.0):
        c0, c1 = cuadro(vs[0], t, 108), cuadro(v, t, 108)
        if c0 is not None and c1 is not None: difs.append(float(np.abs(c0.astype(int)-c1.astype(int)).mean()))
    igual = sum(x < 6 for x in difs)
    info.append({"video": v.stem, "codigo": cod, "fecha_hora": vistas.get(cod,{}).get('fecha'), "vistas": int(vistas.get(cod,{}).get('vistas',0)),
                 "likes": ij.get('like_count'), "comentarios": ij.get('comment_count'), "dur": round(d,2),
                 "caption": (ij.get('description') or '')[:200], "audio_corr_envolvente": round(ce,3), "audio_corr_onda": round(cw,3),
                 "seg_imagen_igual_al_original": f"{igual}/{len(difs)}", "dif_imagen_por_seg": [round(x,1) for x in difs]})
# hoja: una fila por version
W = 216; Hh = W*16//9
hoja = Image.new("RGB", (len(T)*(W+2)+260, len(vs)*(Hh+2)), "black"); dr = ImageDraw.Draw(hoja)
for i, v in enumerate(vs):
    it = info[i]
    dr.text((4, i*(Hh+2)+4), f"{it['codigo']}\n{it['vistas']:,} vistas\n{it['dur']} s\naudio {it['audio_corr_envolvente']}\nimagen igual {it['seg_imagen_igual_al_original']}", fill="white", font=font)
    for j, t in enumerate(T):
        c = cuadro(v, t)
        if c is None: continue
        im = Image.fromarray(c); d2 = ImageDraw.Draw(im); d2.rectangle([0,0,44,16], fill="yellow"); d2.text((2,1), f"{t:.1f}", fill="black", font=font)
        hoja.paste(im, (260 + j*(W+2), i*(Hh+2)))
nombre = vs[0].stem
hoja.save(f"_analisis/pares/{nombre}.jpg", quality=80)
json.dump(info, open(f"_analisis/pares/{nombre}.json","w"), ensure_ascii=False, indent=1)
for it in info: print({k: it[k] for k in ("codigo","vistas","dur","audio_corr_envolvente","audio_corr_onda","seg_imagen_igual_al_original","caption")})
