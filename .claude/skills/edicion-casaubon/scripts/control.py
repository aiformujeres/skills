#!/usr/bin/env python3
"""Tarjeta de control: el render contra los números de los 4 reels de Manuel, ANTES de mostrarlo.
Junta en un script los chequeos que en Barsol y John se hicieron después de que Leandro marcara el problema:
escala del texto, zona segura, texto a destiempo, textos que duran muy poco o entran pegados, reparto de pantallas,
ritmo, recurso repetido, efectos repetidos, nivel de música, contraste y texto sobre la cara.

uso: ~/.local/share/demucs-venv/bin/python control.py <T>/casaubon [<video final.mp4>]  ->  <T>/casaubon/CONTROL.md
Sin video mide solo el plan (reparto, ritmo, letra, zona segura, tiempos, efectos): correrlo apenas se escribe plan.py.
Con el video suma cara, contraste, música contra voz y volumen final. Explicación de cada chequeo:
referencia/control.md."""
import json, re, subprocess, sys
from pathlib import Path

import cv2
import numpy as np
from PIL import ImageFont

sys.path.insert(0, str(Path.home() / "Claude-bases/musica-sin-copyright"))
import musica as MU  # noqa: E402  (catálogo sin copyright, registro de temas usados, medición en LU)

C = Path(sys.argv[1]).expanduser().resolve()
SK = Path(__file__).resolve().parent.parent
D = json.load(open(C / "remotion/src/datos.json"))
W = json.load(open(C / "palabras.json"))
FPS, DUR = D["fps"], D["n"] / D["fps"]
TTF = {"light": SK / "fuentes/SequelSans-LightHead.ttf", "semi": SK / "fuentes/SequelSans-SemiBoldHead.ttf"}
ZONA = (65, 270, 1015, 1248)
# Rangos ACEPTADOS para anuncio: lo medido en los 4 reels de Manuel (referencia/estilo.md) abierto hasta donde llegó el
# 06 aprobado (cámara 51 %, b-roll 3 %, hook 7 %, cámara más larga 11,6 s). Sin tolerancias escondidas: la tabla de
# referencia/control.md muestra las dos columnas.
REF = {"camara": (27, 54), "color": (18, 32), "palabra": (4, 12), "lista": (0, 11), "broll": (3, 31), "split": (4, 9),
       "cambios_min": (13.3, 20.1), "cam_max_s": (4, 11.8), "chica_px": (55, 80), "grande_px": (96, 110),
       "destellos_min": (6, 12.5)}
filas = []


def fila(nombre, valor, rango, ok, nota=""):
    filas.append((nombre, valor, rango, "✅" if ok else "❌", nota))


def en(x, r, tol=0.0):
    return r[0] - tol <= x <= r[1] + tol


# ---------------------------------------------------------------- reparto y ritmo
rep = {}
for p in D["pantallas"]:
    rep[p["tipo"]] = rep.get(p["tipo"], 0) + p["t1"] - p["t0"]
for k in ("camara", "color", "palabra", "lista", "broll", "split"):
    v = 100 * rep.get(k, 0) / DUR
    fila(f"% {k}", f"{v:.0f} %", f"{REF[k][0]}-{REF[k][1]} %", en(v, REF[k]))
cm = 60 * (len(D["pantallas"]) - 1) / DUR
fila("cambios de pantalla/min", f"{cm:.1f}", "13,3-20,1 (Manuel 14,8-18,6)", en(cm, REF["cambios_min"]))
cmax = max((p["t1"] - p["t0"] for p in D["pantallas"] if p["tipo"] == "camara"), default=0)
fila("cámara más larga sin cambio", f"{cmax:.1f} s", "<= 11,8 s (Manuel 6-11,5)", cmax <= REF["cam_max_s"][1])
dm = 60 * len(D["destellos"]) / DUR
fila("destellos/min", f"{dm:.1f}", "6-12,5", en(dm, REF["destellos_min"]))
seguidas = [(a["tipo"]) for a, b in zip(D["pantallas"], D["pantallas"][1:]) if a["tipo"] == b["tipo"] and a["tipo"] != "palabra"]
fila("misma pantalla dos veces seguidas", str(len(seguidas)), "0", not seguidas)

# ---------------------------------------------------------------- texto: tamaño, zona segura, tiempos
def caja(l, y, align="center", x=540):
    f = ImageFont.truetype(str(TTF[l["peso"]]), l["px"])
    w = f.getlength(l["txt"]) + l["track"] * l["px"] * (len(l["txt"]) - 1)
    x0 = x - w / 2 if align == "center" else x
    return (x0, y - 0.714 * l["px"], x0 + w, y + 0.2 * l["px"])


def bases(ls, zona):  # misma cuenta que Manu.tsx
    ys = [0.0]
    for i in range(1, len(ls)):
        a, b = ls[i - 1], ls[i]
        extra = (8 if b["peso"] == "semi" else 4 if a["peso"] == "semi" else 14) + (16 if b["px"] >= 118 and a["px"] < 96 else 0)
        ys.append(ys[-1] + 0.72 * b["px"] + extra)
    alto = ys[-1] + 0.72 * ls[0]["px"]
    ult = ls[-1]
    if zona == "cam":
        ancla = 1186 if ult["peso"] == "semi" else 1200
    elif zona == "titulo":
        ancla = 500
    elif zona == "arriba":
        return [y + 440 for y in ys]
    elif zona == "franja":
        ancla = 692 + alto / 2
    else:
        ancla = 960 + alto / 2
    return [y + ancla - ys[-1] for y in ys]


CONECT = {"y", "de", "en", "que", "a", "e", "con", "el", "la", "los", "una", "un", "tu", "tus", "si", "es", "como", "lo"}


def palabra_de(l):
    """La palabra de palabras.json que abre la línea (la ocurrencia más cercana) y si es un conector."""
    norm = lambda x: re.sub(r"[^\wáéíóúñü%]", "", x.lower())
    prim = norm(l["txt"].split()[0])
    c = [w for w in W if norm(w["w"]) == prim]
    if not c:
        return None, False
    return min(c, key=lambda w: abs(w["t"] - l["t"])), prim in CONECT


CORTES = json.load(open(C / "encuadre.json"))["cortes_toma"] if (C / "encuadre.json").exists() else []


def antes_que(l, w):
    """Texto antes de que lo diga, contra fuentes que NO son la del ancla: el motor de Heras (t_heras) y los cortes de
    toma. Las palabras corregidas a mano se dan por verificadas."""
    if w is None:
        return None
    if l["t"] < w["t"] - 0.01:
        return f'{l["txt"]} {l["t"] - w["t"]:+.2f} s'
    th = w.get("t_heras")
    if th is None or w.get("ajuste") == "a mano":
        return None
    if any(l["t"] < c <= th for c in CORTES):
        return f'{l["txt"]}: entra antes del corte de toma y el motor la oye después ({th:.2f})'
    if l["t"] < th - 0.15:
        return f'{l["txt"]}: {th - l["t"]:.2f} s antes que el motor ({th:.2f}); verificar con energía'
    return None


fuera, antes, tarde, cortos, pegados, chicas, grandes, rapidas = [], [], [], [], [], [], [], []
cta = None
for p in D["pantallas"]:
    for b in p.get("bloques", []):
        ls = b["lineas"] + ([{"txt": b["cta"]["txt"], "peso": "semi", "px": b["cta"]["px"], "track": -0.05, "t": b["cta"]["t"]}]
                           if isinstance(b.get("cta"), dict) else [])
        if b.get("cta") == "sigue" and cta:
            ls = b["lineas"] + [cta]
        if isinstance(b.get("cta"), dict):
            cta = ls[-1]
        ys = bases(ls, b["zona"])
        for l, y in zip(ls, ys):
            x0, y0, x1, y1 = caja(l, y)
            if x0 < ZONA[0] or x1 > ZONA[2] or y0 < ZONA[1] or y1 > ZONA[3]:
                fuera.append(f'{l["txt"]} ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f})')
        for l in b["lineas"]:
            (grandes if l.get("rol", "grande" if l["px"] >= 96 else "chica") == "grande" else chicas).append(l["px"])
            w, conector = palabra_de(l)
            if w is not None:
                x = antes_que(l, w)
                if x:
                    antes.append(x)
                if l["t"] - w["t"] > 0.45 and not conector:
                    tarde.append(f'{l["txt"]} {l["t"] - w["t"]:+.2f} s')
            vis = b["t1"] - l["t"]
            if vis < 0.395:
                cortos.append(f'{l["txt"]} {vis:.2f} s')
        ts = sorted(l["t"] for l in b["lineas"])
        pegados += [f'{b["lineas"][0]["txt"]}… {bb - aa:.2f} s' for aa, bb in zip(ts, ts[1:]) if bb - aa < 0.15]
    for it in p.get("items", []):
        ys = bases(it["lineas"], "titulo")
        for l, y in zip(it["lineas"], ys):
            x0, y0, x1, y1 = caja(l, y + 10, "left", 345)
            if x1 > ZONA[2] or y0 < ZONA[1]:
                fuera.append(l["txt"])
            (grandes if l.get("rol", "grande" if l["px"] >= 96 else "chica") == "grande" else chicas).append(l["px"])
            w, conector = palabra_de(l)
            x = antes_que(l, w)
            if x:
                antes.append(x)
            if it["t1"] - l["t"] < 0.395:
                cortos.append(f'{l["txt"]} {it["t1"] - l["t"]:.2f} s')
    for c in p.get("tarjetas", []) + p.get("items", []):
        if c["t1"] - c["t0"] < 0.3:
            rapidas.append(f'{c.get("src", c.get("num", ""))} en {c["t0"]:.2f} ({c["t1"] - c["t0"]:.2f} s)')
fila("texto fuera de la zona segura", str(len(fuera)), "0", not fuera, "; ".join(fuera[:4]))
fila("texto antes de que lo diga", str(len(antes)), "0", not antes, "; ".join(antes[:4]))
fila("texto más de 0,45 s tarde", str(len(tarde)), "0", not tarde, "; ".join(tarde[:4]))
fila("línea visible menos de 0,4 s", str(len(cortos)), "0", not cortos, "; ".join(cortos[:4]))
fila("líneas de un bloque que entran a menos de 0,15 s", str(len(pegados)), "0-2", len(pegados) <= 2, "; ".join(pegados[:3]))
fila("tarjeta o ítem que dura menos de 0,3 s", str(len(rapidas)), "0", not rapidas, "; ".join(rapidas[:3]))
fila("letra chica (mediana)", f"{np.median(chicas):.0f} px", "55-80", en(np.median(chicas), REF["chica_px"]))
fila("letra grande (mediana)", f"{np.median(grandes):.0f} px", "96-110 (Manuel ~101-105)", en(np.median(grandes), REF["grande_px"]))
fila("letra grande mínima", f"{min(grandes) if grandes else 0} px", ">= 96 (si no, partir la línea)", (min(grandes) if grandes else 96) >= 96)
fila("letra mínima", f"{min(chicas + grandes)} px", ">= 40", min(chicas + grandes) >= 40)

# ---------------------------------------------------------------- efectos de sonido
sf_ = [e["f"] for e in sorted(D["sfx"], key=lambda e: e["t"])]
rep_sfx = max((sf_.count(x) for x in set(sf_)), default=0)
seg = sum(1 for a, b in zip(sf_, sf_[1:]) if a == b)
fila("efectos (total / más repetido / iguales seguidos)", f"{len(sf_)} / {rep_sfx} / {seg}", "pocos / <=3 / 0",
     len(sf_) <= 12 and rep_sfx <= 3 and seg == 0, "Manuel casi no usa efectos")

# ---------------------------------------------------------------- video: cara y contraste
if len(sys.argv) > 2:
    v = Path(sys.argv[2]).expanduser()
    if not v.exists():
        v = C / sys.argv[2]
    if not v.exists():
        sys.exit(f"no encuentro el video {sys.argv[2]}")
    v = str(v)
    cap = cv2.VideoCapture(v)
    if not cap.isOpened():
        sys.exit(f"no se pudo abrir {v}")
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    tapa, bajos, n_chk = [], [], 0
    for p in D["pantallas"]:
        for b in p.get("bloques", []):
            if not b["lineas"]:   # bloque solo con CTA (tanda Cliente): no hay texto que medir
                continue
            ult = max(l["t"] for l in b["lineas"])
            dest = [d["t"] for d in D["destellos"]]
            tm = min(b["t1"] - 0.2, ult + 0.3)  # con todo el texto adentro y lejos del destello del corte
            if any(abs(tm - d) < 0.12 for d in dest):
                tm -= 0.15
            fr = int(tm * FPS)
            cap.set(cv2.CAP_PROP_POS_FRAMES, fr)
            ok, img = cap.read()
            if not ok:
                continue
            n_chk += 1
            ls = b["lineas"]
            px_cta = b["cta"]["px"] if isinstance(b.get("cta"), dict) else (cta["px"] if cta else 118)
            ys = bases(ls if not b.get("cta") else ls + [{"peso": "semi", "px": px_cta}], b["zona"])[:len(ls)]
            if p["tipo"] in ("camara", "split"):
                g = cv2.cvtColor(cv2.resize(img, (270, 480)), cv2.COLOR_BGR2GRAY)
                r = casc.detectMultiScale(g, 1.1, 5, minSize=(30, 30))
                if len(r):
                    x, y, w, h = max(r, key=lambda q: q[2] * q[3])
                    cara0, barbilla = y * 4 + 0.35 * h * 4, (y + h) * 4  # de los ojos al mentón
                    top = min(y_ - 0.714 * l["px"] for l, y_ in zip(ls, ys))
                    fondo = max(y_ + 0.2 * l["px"] for l, y_ in zip(ls, ys))
                    if top < barbilla - 10 and fondo > cara0:
                        tapa.append(f'{ls[0]["txt"]} (texto {top:.0f}-{fondo:.0f}, cara {cara0:.0f}-{barbilla})')
            for l, y in zip(ls, ys):
                x0, y0, x1, y1 = [int(c) for c in caja(l, y)]
                caja_img = img[max(0, y0):y1, max(0, x0):x1].astype(float) / 255
                if caja_img.size < 150:
                    continue
                lin = np.where(caja_img <= 0.04045, caja_img / 12.92, ((caja_img + 0.055) / 1.055) ** 2.4)
                lum = lin @ np.array([0.0722, 0.7152, 0.2126])            # luminancia relativa (WCAG), BGR
                borde = np.concatenate([lum[0], lum[-1], lum[:, 0], lum[:, -1]])
                fondo_l = float(np.median(borde))                          # el borde de la caja es fondo
                alto, bajo = np.percentile(lum, 97), np.percentile(lum, 3)
                txt_l = alto if abs(alto - fondo_l) >= abs(bajo - fondo_l) else bajo
                a_, b_ = sorted([txt_l, fondo_l])
                cr = (b_ + 0.05) / (a_ + 0.05)
                if cr < 3:
                    bajos.append(f'{l["txt"]} {cr:.1f}')
    fila("texto sobre la cara (boca/mentón)", str(len(tapa)), "0", not tapa, "; ".join(tapa[:3]))
    fila("contraste del texto (< 3:1)", f"{len(bajos)} de {n_chk} bloques", "0", not bajos, "; ".join(bajos[:4]))
def musica_bajo_voz(C):
    """LU de la voz sobre la música donde suenan las dos (BS.1770, ventanas de 400 ms): la medición compartida de
    ~/Claude-bases/musica-sin-copyright/musica.py (la misma de edicion-franja y mezcla.py). Devuelve (medida, entra)."""
    import soundfile as sf
    voz, sr = sf.read(C / "voz.wav")
    mus = sf.read(C / "musica_bus.wav")[0] if (C / "musica_bus.wav").exists() else np.zeros_like(voz)
    n = min(len(voz), len(mus)); voz, mus = voz[:n], mus[:n]
    suena = (np.abs(mus).max(1) if mus.ndim > 1 else np.abs(mus)) > 1e-4
    return MU.medir(voz, mus), (np.argmax(suena) / sr if suena.any() else None)


# uniones: el silencio real a cada lado de cada corte de toma (01/10/26: en el 07 había uniones de 0,4 s y se sentía
# "menos fluido" que el 06 aprobado, que las tiene en ~0,12 s)
if (C / "voz.wav").exists() and CORTES:
    import soundfile as sf
    vv, srr = sf.read(C / "voz.wav"); mm = vv.mean(1) if vv.ndim > 1 else vv
    nn_ = int(0.01 * srr); kk = len(mm) // nn_
    ee = 20 * np.log10(np.sqrt((mm[:kk * nn_].reshape(kk, nn_) ** 2).mean(1)) + 1e-9)
    sil = ee < np.percentile(ee[ee > -90], 50) - 22
    huecos, i_ = [], 0
    while i_ < kk:
        if sil[i_]:
            j_ = i_
            while j_ < kk and sil[j_]:
                j_ += 1
            huecos.append((i_ * 0.01, (j_ - i_) * 0.01)); i_ = j_
        else:
            i_ += 1
    u_ = [max([x for t_, x in huecos if t_ - 0.25 <= c <= t_ + x + 0.25], default=0.0) for c in CORTES]
    largas = sorted(x for x in u_ if x > 0.32)
    fila("silencio en las uniones (mediana / máximo)", f"{np.median(u_):.2f} / {max(u_):.2f} s",
         "<= 0,16 / <= 0,32 (uno hasta 0,42)", np.median(u_) <= 0.16 and (not largas or (len(largas) == 1 and largas[0] <= 0.42)),
         f"{len(largas)} uniones de más de 0,32 s" if largas else "")
    p35 = 60 * sum(1 for t_, x in huecos if 0.35 <= x < 0.6) / (kk * 0.01)
    fila("pausas de 350-600 ms por minuto", f"{p35:.1f}", "<= 1 (06 aprobado: 0)", p35 <= 1)

# ---------------------------------------------------------------- cortes de toma (08/10/26)
# Regla de Leandro: "los cortes tienen que ser perfectos; si queda mal, no lo pongas". Cada corte de toma se audita con
# ~/Claude-bases/kit-cortes/chequear_cortes.py (LEEME.md) con la mejor combinación: --piezas, --voz, --texto y --fuente
# (lo único que ve una palabra comida sin silencio). Deja <C>/cortes/ (informe.md, pares_N.jpg, audio_N.jpg).
KIT = Path.home() / "Claude-bases/kit-cortes/chequear_cortes.py"
CORTES_MAL = []
PAD = 3.0   # segundos de crudo a cada lado de cada pieza en la fuente (la herramienta mira 2,5 s + 0,4)


def inicio_audio(p):
    """Segundos entre el arranque del archivo y el del audio (el motor lee el audio desde su primera muestra)."""
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=start_time:stream=codec_type,start_time",
                                   "-of", "json", str(p)], capture_output=True, text=True).stdout)
    a = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), {})
    return float(a.get("start_time", 0) or 0) - float(j.get("format", {}).get("start_time", 0) or 0)


def control_cortes(C, video):
    """Arma piezas.json ([t en el video, desde, hasta] en la fuente), palabras_linea.json ([{w,t,f}]) y fuente_piezas.wav
    (el crudo de cada pieza con 3 s a cada lado, de cualquier cantidad de archivos) y corre chequear_cortes.py.
    Devuelve las filas de su cortes.json. Si nada cambió (corte, voz, palabras, imagen) reusa el resultado anterior."""
    import hashlib
    import soundfile as sf
    T, sal = C.parent, C / "cortes"
    ct = T / "salida/cortes.txt"
    if not ct.exists():
        raise RuntimeError("no está salida/cortes.txt del motor de Heras")
    P = []
    for l in ct.read_text().splitlines():
        m = re.match(r"\s*([\d.]+)\s+crudo\s+([\d.]+)-\s*([\d.]+)\s*(?:\([\d.]+\))?\s*(\S+\.\w{3,4})?", l)
        if m:
            arch = T / "crudo" / m.group(4) if m.group(4) else T / "crudo/crudo.mov"
            P.append([float(m.group(1)), float(m.group(2)), float(m.group(3)), arch if arch.exists() else T / "crudo/crudo.mov"])
    clave_in = [ct, C / "palabras.json", C / "voz.wav", C / "video.mp4", T / "tmp/voz_cruda.wav"]
    clave = hashlib.md5(("|".join(f"{p}:{p.stat().st_size}:{p.stat().st_mtime}" for p in clave_in if p.exists())
                         + KIT.read_text()).encode()).hexdigest()
    if (sal / "clave.txt").exists() and (sal / "clave.txt").read_text() == clave and (sal / "cortes.json").exists():
        print("cortes: sin cambios desde el último control, reuso cortes/informe.md", flush=True)
        return json.load(open(sal / "cortes.json"))
    sal.mkdir(exist_ok=True)
    # cortes.txt redondea a 0,01 s: el borde exacto es el fundido de 6 ms del motor en voz_cruda.wav (el mínimo de la "V")
    vc = T / "tmp/voz_cruda.wav"
    if vc.exists():
        x, sr = sf.read(vc, dtype="float32")
        x = np.abs(x if x.ndim == 1 else x[:, 0])
        if abs(len(x) / sr - float(re.search(r"total\s+([\d.]+)", ct.read_text()).group(1))) < 0.05:
            env = np.convolve(x, np.ones(int(0.001 * sr)) / int(0.001 * sr), "same")
            for p in P[1:]:
                i0, i1 = int((p[0] - 0.008) * sr), int((p[0] + 0.008) * sr)
                if 0 < i0 < i1 < len(env):
                    p[0] = round((i0 + int(np.argmin(env[i0:i1]))) / sr, 4)
    # la fuente: cada pieza del crudo con PAD a cada lado, una detrás de otra (sirve con uno o varios archivos)
    SRF, partes, piezas, pos, ini = 48000, [], [], 0.0, {}
    for o, a, b, arch in P:
        if arch not in ini:
            ini[arch] = inicio_audio(arch)
        t0 = a - PAD + ini[arch]
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0.0, t0):.4f}", "-t", f"{b - a + 2 * PAD + min(0.0, t0):.4f}",
                            "-i", str(arch), "-vn", "-ac", "1", "-ar", str(SRF), "-f", "f32le", "-"], capture_output=True, check=True)
        y = np.concatenate([np.zeros(int(round(-min(0.0, t0) * SRF)), np.float32), np.frombuffer(r.stdout, np.float32)])
        n = int(round((b - a + 2 * PAD) * SRF)); y = np.concatenate([y, np.zeros(max(0, n - len(y)), np.float32)])[:n]
        partes.append(y); piezas.append([o, round(pos + PAD, 4), round(pos + PAD + b - a, 4)]); pos += n / SRF
    sf.write(sal / "fuente_piezas.wav", np.concatenate(partes), SRF)
    json.dump(piezas, open(sal / "piezas.json", "w"))
    json.dump([{"w": w["w"], "t": w["t"], "f": w.get("t1", w["t"] + 0.2)} for w in W],
              open(sal / "palabras_linea.json", "w"), ensure_ascii=False)
    r = subprocess.run(["python3", str(KIT), str(video), "--salida", str(sal), "--piezas", str(sal / "piezas.json"),
                        "--voz", str(C / "voz.wav"), "--texto", str(sal / "palabras_linea.json"),
                        "--fuente", str(sal / "fuente_piezas.wav"), "--desfase", "0"], capture_output=True, text=True)
    (sal / "salida.txt").write_text(r.stdout + r.stderr)
    if r.returncode not in (0, 1) or not (sal / "cortes.json").exists():
        raise RuntimeError(f"chequear_cortes.py falló (ver cortes/salida.txt): {r.stderr.strip().splitlines()[-1:]}")
    (sal / "clave.txt").write_text(clave)
    return json.load(open(sal / "cortes.json"))


if len(sys.argv) > 2:
    _v = Path(sys.argv[2]).expanduser()
    _v = _v if _v.exists() else C / sys.argv[2]
    try:
        CF = control_cortes(C, _v)
        n_ = {s: sum(1 for m in CF if m["total"] == s) for s in ("✅", "🟡", "❌")}
        malos = [f'{m["t"]:.2f} s «{m["sale"]} | {m["entra"]}»' for m in CF if m["total"] == "❌"]
        fila("cortes de toma (kit-cortes)", f'✅ {n_["✅"]} · 🟡 {n_["🟡"]} · ❌ {n_["❌"]}',
             "0 ❌; 🟡 escuchados; hojas de pares miradas", not malos,
             ("; ".join(malos[:4]) + "; " if malos else "") + "cortes/informe.md")
        CORTES_MAL += malos
        CORTES_AVISO = (f'cortes: {n_["❌"]} ❌, {n_["🟡"]} 🟡. Mirar {C / "cortes"}/pares_*.jpg (siempre) y, en cada 🟡, '
                        f'audio_*.jpg y el porqué en informe.md.')
    except Exception as e:  # el control de cortes es obligatorio: si no corre, no se entrega
        fila("cortes de toma (kit-cortes)", "no corrió", "0 ❌", False, str(e)[:200])
        CORTES_MAL.append(str(e)); CORTES_AVISO = f"cortes: el control no corrió ({e})"

# música: se mide ya con el plan (solo necesita voz.wav y musica_bus.wav), no recién después del render.
# Reglas 08/10/26 (musica-sin-copyright/LEEME.md): tema libre, uno por video y nunca repetido; 14-18 LU bajo la voz.
MUSICA_MAL = []
T_ = C.parent
if (T_ / "spec.py").exists():
    temas = MU.temas_de_spec(T_ / "spec.py")
    motivos = [m for m in (MU.chequear(a, T_) for a, _ in temas) if m] or ([] if temas else ["MUSICAS['A'] vacío"])
    if len(temas) > 1:
        motivos.append(f"{len(temas)} temas en MUSICAS['A']: va uno por video")
    fila("tema de música (libre, sin repetir)", ", ".join(MU.tema_id(a) for a, _ in temas) or "ninguno",
         "del catálogo sin copyright, uno, no usado en otro video", not motivos, "; ".join(motivos))
    MUSICA_MAL += motivos
if (C / "voz.wav").exists():
    med, entra = musica_bajo_voz(C)
    if med["dif"] is not None:
        dif = med["dif"]
        nota = (f"MUSICA_EXTRA_DB {MU.OBJETIVO_LU - dif:+.1f} en el spec (sección B, solo audio)" if not med["ok"] else "")
        fila("música debajo de la voz (mientras habla)", f"{dif:.1f} LU (peor 10 %: {med['peor10']:.1f})",
             "14-18 LU, peor 10 % >= 10 (06 aprobado: 15,0 / 10,9; Manuel 7,7-14,8)", med["ok"], nota)
        if not med["ok"]:
            MUSICA_MAL.append("nivel")
    if entra is not None:
        fila("hook sin música", f"entra en {entra:.1f} s", ">= 1,5 s (3 de 4 reels)", entra >= 1.5)
    else:
        fila("música", "no hay", "un tema 14-18 LU bajo la voz", False, "revisar el spec de edicion-heras")

if len(sys.argv) > 2:
    def lufs_(p, extra=""):
        r = subprocess.run(["ffmpeg", "-nostdin", "-i", p] + (["-ss", extra] if extra else []) + ["-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True)
        return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])
    lf = lufs_(v)
    fila("volumen final", f"{lf:.1f} LUFS", "-14", abs(lf + 14) < 0.6)

out = ["# Tarjeta de control", "", f"Render contra los 4 reels de Manuel. {sum(f[3] == '✅' for f in filas)} de {len(filas)} en rango.", "",
       "| Chequeo | Nuestro | Manuel / regla | | Nota |", "|---|---|---|---|---|"]
out += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in filas]
(C / "CONTROL.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
if len(sys.argv) > 2:
    print(CORTES_AVISO)
# reglas duras: 2 = música fuera de regla, 4 = algún corte ❌ (o el control de cortes no corrió), 6 = las dos.
# render.sh no registra el tema y avisa.
sys.exit((2 if MUSICA_MAL else 0) | (4 if CORTES_MAL else 0))
