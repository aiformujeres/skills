#!/usr/bin/env python3
"""Auditoría de cortes estilo Mateo (de la v4 de Manu, 08/10/26). No usa el piso de chequear_cortes.py: es la otra mirada.
Por cada unión de piezas (trabajo/tmp/piezas.json):
- energía cada 2,5 ms (ventana 5 ms) de la voz editada (trabajo/tmp/voz.wav) ±150 ms; piso = p2 sin ±20 ms de cada corte;
  callado = piso + 6, voz = piso + 14. Mide el hueco callado entre la voz de A y la de B (< 0,05 s = PEGADA) y los
  trozos aislados entre medio (< 25 ms chasquido, 25-120 residuo, > 120 respiración).
- bordes en la fuente (VOZ de config.py, con su DESFASE): dB de los últimos 10 ms de A y los primeros 10 ms de B
  (tienen que estar callados).
- fundido de 8 ms: |muestra| en la unión.
- Whisper large-v3 (Groq por el módulo común de kit-cortes, con caché; mlx local solo de respaldo) sobre ±1 s y ±2,5 s del editado; compara con las palabras esperadas (palabras_linea.json).
- hojas de pares (último cuadro antes | primer cuadro después) del mp4 final.
~/.local/share/demucs-venv/bin/python auditar_cortes.py [--proyecto <carpeta>] [<mp4 final>] [--whisper]
  mp4 por defecto = la SALIDA de config.py (mezcla.py). --whisper vuelve a transcribir aunque haya caché.
  -> control/cortes/<VERSION>/cortes.json, whisper/, pares_1..N.jpg"""
import json, subprocess, sys, unicodedata, re, difflib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
    print(__doc__); sys.exit(0)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from proyecto import cargar, PYW

CM, AQUI, ARGS = cargar()            # AQUI = control/cortes/<VERSION>/ (salidas)
T = CM.AQUI                          # <proyecto>/trabajo
_mp4 = [a for a in ARGS if not a.startswith("--")]
MP4 = Path(_mp4[0]) if _mp4 else CM.SALIDA
SR, D = 48000, CM.DESFASE
P = json.load(open(T / "tmp/piezas.json"))
PAL = json.load(open(T / "tmp/palabras_linea.json"))
CORTES = [p[0] for p in P[1:]]
FPS = CM.FPS


def leer(p, extra=()):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", *extra, "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).astype(np.float64)


def env_db(x, hop=120, win=240):
    e = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, "same")[::hop] + 1e-12)
    return 20 * np.log10(e)


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    w = re.sub(r"[^a-z0-9ñ]", "", w)
    # Groq escribe "5" donde mlx (y palabras_linea) dicen "cinco" (10/10/26): sin esto baja sim sin que falte nada
    return NUM.get(w, w)


NUM = dict(enumerate("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince".split()))
NUM = {str(k): v for k, v in NUM.items()}


v = leer(T / "tmp/voz.wav")
f = leer(CM.VOZ)
dbv = env_db(v)                      # cada 2,5 ms
mask = np.ones(len(dbv), bool)
for c in CORTES:
    mask[max(0, int((c - 0.02) * 400)):int((c + 0.02) * 400)] = False
piso = np.percentile(dbv[mask], 2)
CALL, VOZ = piso + 6, piso + 14
dbf = env_db(f)
pisof = np.percentile(dbf, 2)
print(f"editado: piso {piso:.1f} callado {CALL:.1f} voz {VOZ:.1f} · fuente piso {pisof:.1f}")

out = []
wdir = AQUI / "whisper"; wdir.mkdir(exist_ok=True)
lista = []
for n, c in enumerate(CORTES, 1):
    i0, i1 = int((c - 0.15) * 400), int((c + 0.15) * 400)
    seg = dbv[i0:i1]; ic = int(c * 400) - i0
    # última voz de A antes del corte y primera de B después
    a_voz = np.where(seg[:ic] > VOZ)[0]; b_voz = np.where(seg[ic:] > VOZ)[0]
    ta = (a_voz[-1] if len(a_voz) else 0); tb = ic + (b_voz[0] if len(b_voz) else len(seg) - ic - 1)
    tramo = seg[ta + 1:tb]
    callado = float((tramo < CALL).sum() / 400)
    # trozos aislados no callados entre la voz de A y la de B
    trozos, run = [], None
    for k, s in enumerate(tramo >= CALL):
        if s and run is None: run = k
        if (not s or k == len(tramo) - 1) and run is not None:
            trozos.append(((ta + 1 + run - ic) / 400, (k - run + (1 if s else 0)) / 400)); run = None
    aisl = []
    for (t, L) in trozos:
        a = int(t * 400) + ic - (ta + 1); b = a + int(L * 400)
        if (tramo[max(0, a - 12):a] < CALL).all() and a >= 12 and (tramo[b:b + 12] < CALL).all() and b + 12 <= len(tramo):
            aisl.append({"t": round(t, 4), "dur": round(L, 4),
                         "tipo": "chasquido" if L < 0.025 else "residuo" if L < 0.12 else "respiración"})
    pz_a, pz_b = P[n - 1], P[n]
    fa = dbf[int((pz_a[2] + D - 0.01) * 400):int((pz_a[2] + D) * 400)].max()
    fb = dbf[int((pz_b[1] + D) * 400):int((pz_b[1] + D + 0.01) * 400)].max()
    js = int(round(c * SR))
    union = float(np.abs(v[js - 24:js + 24]).max())
    wa = [w["w"] for w in PAL if w["f"] <= c + 0.01][-2:]
    wb = [w["w"] for w in PAL if w["t"] >= c - 0.01][:2]
    r = {"n": n, "t": round(c, 3), "antes": " ".join(wa), "despues": " ".join(wb), "callado_s": round(callado, 3),
         "voz_a_ms": round((ic - ta) / 0.4), "voz_b_ms": round((tb - ic) / 0.4), "aislados": aisl,
         "fuente_fin_A_db": round(float(fa), 1), "fuente_ini_B_db": round(float(fb), 1), "union_abs": round(union, 4),
         "db_en_corte": round(float(seg[ic]), 1)}
    out.append(r)
    for rad in (1.0, 2.5):
        a, b = max(0, c - rad), min(len(v) / SR, c + rad)
        w = wdir / f"c{n:02d}_{rad}.wav"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-c:a", "pcm_s16le", str(w)], input=v[int(a * SR):int(b * SR)].tobytes(), check=True)
        lista.append([str(w), str(w.with_suffix(".json"))])
        r[f"rec_{rad}"] = a

if not all(Path(o).exists() for _, o in lista) or "--whisper" in sys.argv:
    # 10/10/26: por el módulo común. Acá solo se compara el TEXTO: Groq large-v3 en un lote (antes mlx local sin
    # candado), con caché por huella; cae a mlx local (con el candado de la Mac) solo sin clave o con Groq cortado.
    sys.path.insert(0, str(Path.home() / "Claude-bases" / "kit-cortes"))
    import transcripcion_comun as TC
    rs = TC.transcribir_lote([Path(w) for w, _ in lista], modelo="whisper-large-v3", idioma="es", segmentos=False)
    for (_, o), rr in zip(lista, rs):
        json.dump([{"w": x["word"], "t": x["start"], "f": x["end"]} for x in rr["words"]], open(o, "w"),
                  ensure_ascii=False)
for r in out:
    c = r["t"]
    for rad in (1.0, 2.5):
        oid = json.load(open(wdir / f"c{r['n']:02d}_{rad}.json"))
        lo = 1.0 if rad == 2.5 else 0.85
        esp = [w for w in PAL if w["t"] >= c - lo and w["f"] <= c + lo]
        oi = [w for w in oid if r[f"rec_{rad}"] + w["t"] >= c - lo - 0.3 and r[f"rec_{rad}"] + w["f"] <= c + lo + 0.3] if rad == 2.5 else oid
        sm = difflib.SequenceMatcher(a=[norm(w["w"]) for w in esp], b=[norm(w["w"]) for w in oi], autojunk=False)
        r[f"oye_{rad}"] = " ".join(w["w"] for w in oi)
        r[f"esp_{rad}"] = " ".join(w["w"] for w in esp)
        r[f"sim_{rad}"] = round(sm.ratio(), 2)
json.dump(out, open(AQUI / "cortes.json", "w"), ensure_ascii=False, indent=1)
for r in out:
    print(f"{r['n']:2d} {r['t']:6.2f} [{r['antes']} | {r['despues']}] callado {r['callado_s']:.3f}s "
          f"corte {r['db_en_corte']:.0f}dB fuente {r['fuente_fin_A_db']:.0f}/{r['fuente_ini_B_db']:.0f} "
          f"aisl {[(a['tipo'], a['dur']) for a in r['aislados']]} sim {r['sim_1.0']}/{r['sim_2.5']}")
    if min(r['sim_1.0'], r['sim_2.5']) < 0.8:
        print(f"     esp±1: {r['esp_1.0']}\n     oye±1: {r['oye_1.0']}\n     oye±2.5: {r['oye_2.5']}")

# hojas de pares del mp4 final
fr = lambda t: int(round(t * FPS))
ks = sorted({q for r in out for q in (fr(r["t"]) - 1, fr(r["t"]))})
sel = "+".join(f"eq(n\\,{q})" for q in ks)
raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(MP4), "-vf", f"select='{sel}',scale=300:533",
                      "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
im = {q: Image.frombytes("RGB", (300, 533), raw[i * 300 * 533 * 3:(i + 1) * 300 * 533 * 3]) for i, q in enumerate(ks)}
cuad = [(r, [im[fr(r["t"]) - 1], im[fr(r["t"])]]) for r in out]   # último cuadro de A | primer cuadro de B
try:
    fnt = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
except Exception:
    fnt = ImageFont.load_default()
POR = 14
for h in range(0, len(cuad), POR):
    grupo = cuad[h:h + POR]
    cols = 4; filas = (len(grupo) + cols - 1) // cols
    hoja = Image.new("RGB", (cols * 620, filas * 570), "white")
    d = ImageDraw.Draw(hoja)
    for i, (r, par) in enumerate(grupo):
        x, y = (i % cols) * 620, (i // cols) * 570
        hoja.paste(par[0], (x + 5, y + 32)); hoja.paste(par[1], (x + 312, y + 32))
        d.text((x + 8, y + 4), f"{r['n']} {r['t']:.2f}s  {r['antes'][-14:]} | {r['despues'][:14]}", fill="black", font=fnt)
    hoja.save(AQUI / f"pares_{h // POR + 1}.jpg", quality=85)
print("hojas:", (len(cuad) + POR - 1) // POR)
