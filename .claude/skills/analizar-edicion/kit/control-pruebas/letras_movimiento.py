"""Cómo se mueven las letras: sigue cada palabra cuadro por cuadro (OCR de Vision con esquinas) y mide
- cuánto se mueve después de entrar (px/s en escala de 1080 de ancho, sobre ventanas de 0,25 s para no medir el temblor del OCR)
- cuánto recorre al entrar (primeros 0,25 s desde que se lee)
- inclinación (grados) y tamaño."""
import json, sys, glob, os, math, statistics as st, re
S = os.path.dirname(os.path.abspath(__file__))
FPS = {"v2": 30, "v3": 24}
def cargar(n):
    fr = {}
    for l in open(f"{S}/ocr_{n}.jsonl"):
        try: d = json.loads(l)
        except: continue
        k = int(re.search(r"(\d+)\.jpg", d["img"]).group(1))
        fr[k] = d["textos"]
    return fr
PAL = "/Users/lean/Downloads/Johnbucog - analisis edicion 2026-09-29/_analisis/palabras"
V2 = "/Users/lean/Downloads/Prueba estilo John - anuncio 06 2026-09-30/remotion/src/datos_v2.ts"
def norm(w): return re.sub(r"[^\wáéíóúñ]", "", w.lower())
def dichas(n):
    """(palabra, segundo) de lo que se dice: las del guion de John o los textos de la v2."""
    if n == "v3":
        s = open(V2.replace("datos_v2", "datos_v3")).read(); s = s[s.index("SHOTS_V3: any[] = ") + 18:]; s = s[:s.rindex("]") + 1]
        out = []
        for sh in json.loads(s):
            bl = sh["bloques"] + sh["extra"].get("hook", {}).get("bloques", [])
            out += [(norm(w), p["t"]) for b in bl for l in b["lineas"] for p in l for w in p["texto"].split()]
            out += [(norm(q["texto"]), q["t"]) for q in sh["extra"].get("pastillas", [])]
            if sh["extra"].get("anillo"): out.append((norm(sh["extra"]["anillo"]["texto"]), sh["extra"]["anillo"]["t"]))
        return out
    if n == "v2":
        s = open(V2).read(); s = s[s.index("PLANOS_V2: any[] = ") + 19:]; s = s[:s.rindex("]") + 1]
        return [(norm(w), t["f"] / 30) for p in json.loads(s) for t in p["textos"] for w in t["texto"].split()]
    return [(norm(w["word"]), w["start"]) for w in json.load(open(f"{PAL}/{n}.json"))["words"]]
def parecida(a, b):
    if a == b: return True
    if len(a) >= 3 and len(b) >= 3 and (a in b or b in a): return True
    if len(a) >= 4 and len(b) >= 4 and len(a) == len(b) and sum(x != y for x, y in zip(a, b)) <= 1: return True
    return False
def medir(n):
    fps = FPS.get(n, 24)
    DICHAS = dichas(n)
    img = glob.glob(f"{S}/fr/{n}/0001.jpg")[0]
    from PIL import Image
    W, H = Image.open(img).size
    k = 1080 / W
    fr = cargar(n)
    tracks, vivos = [], []
    for f in sorted(fr):
        nuevos = []
        for t in fr[f]:
            w = re.sub(r"[^\wáéíóúñ]", "", t["t"].lower())
            if len(w) < 2 or t["c"] < 0.5: continue
            pts = [(p[0] * W * k, p[1] * H * k) for p in (t["tl"], t["tr"], t["br"], t["bl"])]
            cx = sum(p[0] for p in pts) / 4; cy = sum(p[1] for p in pts) / 4
            ang = math.degrees(math.atan2(pts[1][1] - pts[0][1], pts[1][0] - pts[0][0]))
            if ang > 90: ang -= 180
            if ang < -90: ang += 180
            alto = math.dist(pts[0], pts[3])
            if alto < 25: continue
            obs = (f, cx, cy, ang, alto)
            # seguir: misma palabra, visto hace <=2 cuadros, a menos de 1,2 altos
            mejor = None
            for tr in vivos:
                if tr["w"] != w or f - tr["o"][-1][0] > 2 or tr["o"][-1][0] == f: continue
                d = math.dist(tr["o"][-1][1:3], (cx, cy))
                if d < 1.2 * max(alto, tr["o"][-1][4]) and (mejor is None or d < mejor[0]): mejor = (d, tr)
            if mejor: mejor[1]["o"].append(obs); nuevos.append(mejor[1])
            else:
                tr = {"w": w, "o": [obs]}; tracks.append(tr); nuevos.append(tr)
        vivos = [t for t in tracks if f - t["o"][-1][0] <= 2]
    L = max(1, round(0.25 * fps))
    vel_post, recorrido, angs, altos, movil = [], [], [], [], []
    for tr in tracks:
        o = tr["o"]
        if len(o) < fps * 0.4: continue   # palabras que se leen al menos 0,4 s
        t0 = o[0][0] / fps
        # solo texto que acompaña la voz (no interfaz ni pantallas grabadas)
        if not any(parecida(tr["w"], w) and t0 - 1.0 <= ts <= t0 + 0.6 for w, ts in DICHAS): continue
        pos = {x[0]: x for x in o}
        f0 = o[0][0]
        if f0 + L in pos: recorrido.append(math.dist(pos[f0][1:3], pos[f0 + L][1:3]))
        vs = []
        for x in o:
            f = x[0]
            if f < f0 + L or f + L not in pos: continue
            vs.append(math.dist(x[1:3], pos[f + L][1:3]) / (L / fps))
        if vs:
            vel_post.append(st.median(vs)); movil.append(sum(v > 40 for v in vs) / len(vs))
        angs += [abs(x[3]) for x in o]; altos.append(st.median(x[4] for x in o))
    q = lambda a, p: sorted(a)[int(p * (len(a) - 1))] if a else float("nan")
    return dict(n=n, palabras=len(vel_post),
        vel_mediana=st.median(vel_post) if vel_post else float("nan"),
        pct_tiempo_moviendose=100 * st.mean(movil) if movil else float("nan"),
        recorrido_entrada=st.median(recorrido) if recorrido else float("nan"),
        recorrido_p75=q(recorrido, .75),
        pct_inclinadas=100 * sum(a > 3 for a in angs) / max(1, len(angs)),
        alto_mediano=st.median(altos) if altos else float("nan"))
if __name__ == "__main__":
    ns = sys.argv[1:] or sorted(os.path.basename(p)[4:-6] for p in glob.glob(f"{S}/ocr_*.jsonl"))
    print(f"{'video':24} {'pal':>4} {'vel px/s':>9} {'%moviendo':>9} {'entra px':>9} {'p75':>6} {'%inclin':>8} {'alto':>6}")
    for n in ns:
        r = medir(n)
        print(f"{n:24} {r['palabras']:4d} {r['vel_mediana']:9.0f} {r['pct_tiempo_moviendose']:9.0f} {r['recorrido_entrada']:9.0f} {r['recorrido_p75']:6.0f} {r['pct_inclinadas']:8.0f} {r['alto_mediano']:6.0f}")
