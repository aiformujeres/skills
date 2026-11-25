#!/usr/bin/env python3
"""Plan del clip 02 "Si te interrumpe" (formato A, podcast multicámara): planos (recortes del 4K por quien habla),
subtítulo por plano, título de tesis, marca, destello y placa. Escribe planos.json (para multicam.py camara) y
remotion/src/datos.json.

uso: cd <T>/podcast-multicam && ~/.local/share/demucs-venv/bin/python plan.py [--hoja]
  --hoja: control/recortes.jpg con un cuadro de cada plano (para mirar encuadres antes de armar la cámara).

Quién habla (ESTADO.md punto 6): contenido + f0 por palabra (L = R, la boca de perfil no sirve).
El 4K ya viene editado: ángulo M (Manu por el hombro) antes de 3183,16; C (conductores cerrados) hasta 3188,67;
G (general de 3) después. En G están los 3: los planos de escucha salen del mismo momento.
"""
import json, subprocess, sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path.home() / ".claude/skills/analizar-edicion/base"))
import comun as B  # noqa: E402

AQUI = Path(__file__).resolve().parent
T = AQUI.parent
FPS = 24000 / 1001
CORTES_FUENTE = (3183.16, 3188.67)        # cortes duros del 4K ya editado (scdet)
ALTO = {"general": 2160, "medio": 1620, "primer": 1080, "cerrado": 1440}
CARA_Y = 0.35                              # centro de la cara a 35 % del alto en planos recortados (Darle Forma 32-35 %)
# aire hacia donde mira: Manu mira a la izquierda (cara a 55 % del ancho; 58 corta el pelo en primer plano), los conductores a la derecha (42 %)
LADO = {"manu": 0.55, "azul": 0.42, "verde": 0.42, "dos": 0.5}

# (t0 en salida, quién, plano). t1 = t0 del siguiente. Cada unión de tramos (encuadre.json cortes_toma) cambia de plano;
# al que habla se corta 3-8 cuadros antes de su voz; escuchas de 1,6 s.
PLANOS = [
    (0.000, "manu", "primer"),     # hook: "si te interrumpe, decirle, pará, no terminé de hablar" + título
    (1.750, "manu", "cerrado"),    # ángulo M (por el hombro), cara 27 % (x1,4 contra el hook): "la muletilla es..."
    (3.932, "azul", "general"),    # ángulo C: azul "además es como un mecanismo de defensa..."
    (7.502, "azul", "cerrado"),    # ángulo C más cerca (x1,5)
    (8.942, "dos", "medio"),       # corte del propio 4K al general: azul sigue ("claro, porque muchas veces...")
    (14.672, "azul", "primer"),    # unión: azul "...se me interrumpa"
    (15.827, "manu", "medio"),     # Manu "Claro, es ese miedo..." (voz 16,03: 5 cuadros antes)
    (20.257, "dos", "medio"),      # escucha 1,6 s: "Y pasa, porque seguramente..."
    (21.857, "manu", "medio"),
    (23.692, "manu", "primer"),    # unión
    (28.932, "manu", "medio"),     # unión: "Ahora, el punto está en..."
    (33.802, "dos", "medio"),      # escucha 1,6 s sobre "que la gente te esté escuchando"
    (35.407, "manu", "general"),
    (36.782, "manu", "primer"),    # unión: "Pero para eso primero tenés que dejar la muletilla"
    (39.232, "manu", "medio"),     # unión: "Y bancarte si alguien viene y te interrumpe"
    (40.797, "manu", "primer"),    # unión: "Es duro. Pero hay que hacerlo."
    (42.497, "manu", "medio"),     # unión: "¿Ustedes tienen muletillas?"
    (44.202, "verde", "primer"),   # verde "Cualquier cantidad" (voz 44,41: 5 cuadros antes)
    (45.352, "manu", "primer"),    # Manu "¿Sí?" (voz 45,54)
    (46.317, "azul", "primer"),    # unión: azul "Sí, pero me da bronca..."
    (48.692, "dos", "medio"),      # unión: azul "Pero cada vez más intento..."
    (50.102, "manu", "medio"),     # el silencio del chiste: Manu escucha (regla 2 de Darle Forma)
    (52.202, "manu", "primer"),    # Manu "Silencio. Bien. ¡Ey! Bien ahí." (voz 52,42)
]

# palabras que no van al subtítulo (astillas de la palabra anterior al tramo)
QUITAR = {0}                               # 0 = cola de la "Y" que abre el hook (la "Y" antes de "Es duro" se sacó del corte el 19/10)
TITULO = {"tipo": "titulo", "t0": 0.0, "t1": 2.30, "hook": 1.75, "l1": "SI TE INTERRUMPE:", "l2": "PARÁ",
          "color": "#FF5A4E", "que_se_ve": "la frase del hook, dicha por Manu en 0-1,75 s (en mudo es lo que retiene)"}
ENFASIS = [("autoridad", 32.15, 33.70),   # palabra, segundo aprox. donde se dice, hasta cuándo queda (antes del corte)
           ("silencio", 52.42, 53.70)]    # "desarrollar una autoridad" (la tesis) y "Silencio." (el chiste del silencio)
EFECTOS = [(55.402, "impacto_whoosh")]      # único efecto: el destello a la placa (las dos referencias)


def angulo(ts):
    return "M" if ts < CORTES_FUENTE[0] else ("C" if ts < CORTES_FUENTE[1] else "G")


def quien(ang, b):
    cx = b[0] + b[2] / 2
    if ang == "M":
        return "manu"
    if ang == "C":
        return "verde" if cx < 0.47 else "azul"
    return "verde" if cx < 0.29 else ("azul" if cx < 0.45 else "manu")


def main():
    enc = json.load(open(AQUI / "encuadre.json"))
    car = sorted(json.load(open(T / "tmp/caras/caras_c7ef31a626.json")), key=lambda c: c["t"])
    tramos, vd, dur = enc["tramos"], enc["voz_dur"], enc["dur"]

    def fuente(t):
        f = max((f for f in tramos if f["o"] <= t + 1e-6), key=lambda f: f["o"])
        return f["a"] + (t - f["o"])

    def caras_en(ts):
        c = min(car, key=lambda c: abs(c["t"] - ts))
        return c["caras"] if abs(c["t"] - ts) < 0.11 else []

    errores, planos = [], []
    cortes = [p[0] for p in PLANOS[1:]]
    for k in enc["cortes_toma"]:
        if not any(abs(k - c) < 0.02 for c in cortes):
            errores.append(f"unión {k:.3f} sin cambio de plano")
    for i, (t0, who, tipo) in enumerate(PLANOS):
        t1 = PLANOS[i + 1][0] if i + 1 < len(PLANOS) else vd
        cajas, angs = [], set()
        t = t0 + 0.05
        while t < t1 - 0.02:
            ts = fuente(t); a = angulo(ts); angs.add(a)
            cs = [c["b"] for c in caras_en(ts)]
            if who == "dos":
                v = [b for b in cs if quien(a, b) == "verde"]; z = [b for b in cs if quien(a, b) == "azul"]
                if v and z:
                    cajas.append(((v[0][0] + v[0][2] / 2 + z[0][0] + z[0][2] / 2) / 2,
                                  (v[0][1] + v[0][3] / 2 + z[0][1] + z[0][3] / 2) / 2,
                                  max(v[0][1] + v[0][3], z[0][1] + z[0][3]), z[0][3]))
            else:
                for b in cs:
                    if quien(a, b) == who:
                        cajas.append((b[0] + b[2] / 2, b[1] + b[3] / 2, b[1] + b[3], b[3]))
            t += 0.1
        if len(angs) > 1:
            errores.append(f"plano {t0:.2f}: cruza un corte del 4K ({sorted(angs)})")
        if not cajas:
            errores.append(f"plano {t0:.2f} {who}: sin cara detectada"); continue
        cx, cy, mb = median(c[0] for c in cajas), median(c[1] for c in cajas), median(c[2] for c in cajas)
        h = ALTO[tipo]; w = h * 9 / 16
        cara = median(c[3] for c in cajas) * 2160 * 1920 / h     # alto de la cara en la salida (px)
        x = min(max(cx * 3840 - LADO[who] * w, 0), 3840 - w)
        y = 0 if h >= 2160 else min(max(cy * 2160 - CARA_Y * h, 0), 2160 - h)
        barbilla = (mb * 2160 - y) * 1920 / h
        if t1 - t0 < 0.8:
            errores.append(f"plano {t0:.2f}: dura {t1 - t0:.2f} s (< 0,8)")
        if who == "manu" and t1 - t0 > 11:
            errores.append(f"plano {t0:.2f}: Manu {t1 - t0:.1f} s (> 11)")
        if planos and planos[-1]["quien"] == who and max(cara, planos[-1]["cara"]) / min(cara, planos[-1]["cara"]) < 1.3:
            errores.append(f"plano {t0:.2f}: misma persona y cara x{max(cara, planos[-1]['cara']) / min(cara, planos[-1]['cara']):.2f} (< x1,3, control §1)")
        planos.append({"t0": round(t0, 3), "t1": round(t1 if i + 1 < len(PLANOS) else dur, 3), "x": round(x), "y": round(y),
                       "h": h, "quien": who, "tipo": tipo, "ang": list(angs)[0], "barbilla": round(barbilla), "cara": round(cara),
                       "src": round(fuente(t0 + 0.05), 2)})
    json.dump(planos, open(AQUI / "planos.json", "w"), indent=1)

    if "--hoja" in sys.argv:
        return hoja(planos, enc)

    W = json.load(open(AQUI / "palabras.json"))
    palabras = [{"w": w["w"], "t": w["t"], "t1": w.get("t1", w["t"] + 0.4)} for k, w in enumerate(W) if k not in QUITAR]
    # título justificado (Tengo un Plan: 2 líneas del mismo ancho, 74 % del cuadro): medir con la Poppins del render
    from PIL import ImageFont
    fuente = str(AQUI / "remotion/public/fuentes/Poppins-Bold.ttf")
    anchura = lambda txt, px: ImageFont.truetype(fuente, px).getlength(txt)
    ANCHO = 720
    TITULO["ancho"] = ANCHO
    TITULO["px1"] = int(100 * ANCHO / anchura(TITULO["l1"], 100))
    TITULO["px2"] = int(100 * ANCHO / anchura(TITULO["l2"], 100))
    primera = next(w for w in palabras if w["t"] >= TITULO["hook"])
    TITULO["t1"] = round(primera["t"] + 8 / FPS, 3)          # sale en 8 cuadros cuando entra el primer subtítulo
    alto = TITULO["px1"] + 8 + TITULO["px2"] * 0.86
    # sobre el pecho, bajo el mentón del primer plano, sin pasar el borde de abajo de la zona (1248)
    TITULO["y"] = min(max(round(planos[0]["barbilla"] + 50), 900), round(1240 - alto))
    if TITULO["y"] + alto > 1248:
        errores.append(f"título sale de la zona: y {TITULO['y']} + {alto:.0f} > 1248")
    print(f"título: px {TITULO['px1']} / {TITULO['px2']}, y {TITULO['y']}-{TITULO['y'] + alto:.0f}, sale {TITULO['t1']}")
    recursos = [TITULO,
                {"tipo": "marca", "t0": 0.0, "t1": vd, "texto": "Manu Casaubon", "que_se_ve": "quién habla (no hay logo)"},
                {"tipo": "destello", "t0": round(vd - 1 / FPS, 3), "t1": round(vd + 1.2 / FPS, 3), "color": "#FF5A4E",
                 "que_se_ve": "golpe coral de 2 cuadros en el corte a la placa"},
                {"tipo": "placa", "t0": vd, "t1": dur, "nombre": "Manu Casaubon", "tesis": "Si te interrumpe:",
                 "tesis2": "«pará, no terminé de hablar»", "color": "#FF5A4E",
                 "que_se_ve": "la tesis dicha en el hook, sobre el general desenfocado"}]
    # palabras gigantes de énfasis (Darle Forma "NATY"): mayúscula ~95 px, bajo el mentón del plano (en estos planos
    # y 783-877 tapa la boca: barbillas 791-942), centrada y fuera de los botones (x <= 878); se achica si no entra.
    from fontTools.ttLib import TTFont
    negra = str(AQUI / "remotion/public/fuentes/Poppins-Black.ttf")
    tt = TTFont(negra); upm = tt["head"].unitsPerEm; asc, desc = tt["hhea"].ascent / upm, -tt["hhea"].descent / upm
    cap = tt["OS/2"].sCapHeight / upm
    dy = round(asc - (asc + desc - 1) / 2 - cap, 4)          # line-height 1: de la caja al alto de la mayúscula
    for txt, cerca, hasta in ENFASIS:
        w = min((w for w in palabras if w["w"].strip(".,¿?¡!").lower() == txt.lower()), key=lambda w: abs(w["t"] - cerca))
        t0 = round(w["t"] - 1 / FPS, 3)
        p = next(q for q in planos if q["t0"] <= w["t"] < q["t1"])
        if hasta > p["t1"]:
            errores.append(f"énfasis {txt}: pasa el corte de plano {p['t1']:.2f}")
        px = round(95 / cap)
        ancho = ImageFont.truetype(negra, px).getlength(txt.upper())
        if ancho > 878 - 65:
            px = int(px * (878 - 65) / ancho); ancho = ImageFont.truetype(negra, px).getlength(txt.upper())
        x = max(65, min(540 - ancho / 2, 878 - ancho))
        y = max(783, round(p["barbilla"] + 0.28 * p["cara"] + 24))
        alto = round(px * cap)
        if y + alto + 34 + 90 > 1248:
            errores.append(f"énfasis {txt}: no entra con el subtítulo debajo (y {y})")
        recursos.append({"tipo": "enfasis", "t0": t0, "t1": hasta, "texto": txt.upper(), "px": px, "dy": dy, "alto": alto,
                         "x": round(x), "ancho": round(ancho) + 2, "y": y, "que_se_ve": f"palabra gigante '{txt}'",
                         # espaciado de entrada: lo que entra a los dos lados sin salir de x 65-878 (tope 0,18 em)
                         "esp": round(min(0.18, 2 * min(x - 65, 878 - x - ancho) / (len(txt) * px)), 3)})
        print(f"énfasis {txt.upper()}: {t0}-{hasta}, px {px} (mayúscula {alto}), x {x:.0f}-{x + ancho:.0f}, y {y}-{y + alto}")
    for r in recursos:
        if not (0 <= r["t0"] < r["t1"] <= dur + 0.01):
            errores.append(f"{r['tipo']}: fuera del video")
    avisos = B.revisar_efectos(EFECTOS)
    datos = {"n": round(dur * FPS), "fps": FPS, "voz_dur": vd, "palabras": palabras, "clave": [],
             "planos": [{k: p[k] for k in ("t0", "t1", "barbilla", "cara", "quien", "tipo")} for p in planos],
             "recursos": recursos, "efectos": [list(e) for e in EFECTOS], "barbilla": planos[0]["barbilla"]}
    json.dump(datos, open(AQUI / "remotion/src/datos.json", "w"), ensure_ascii=False, indent=1)
    print(f"datos.json: {dur:.2f} s, {len(planos)} planos, {len(palabras)} palabras, {len(recursos)} recursos")
    for p in planos:
        print(f"  {p['t0']:6.2f}-{p['t1']:6.2f} {p['quien']:5s} {p['tipo']:8s} {p['ang']} x{p['x']:5d} y{p['y']:5d} "
              f"h{p['h']} cara {p['cara']} barbilla {p['barbilla']}")
    for a in avisos:
        print("AVISO", a)
    if errores:
        sys.exit("ERRORES:\n  " + "\n  ".join(errores))


def hoja(planos, enc):
    from PIL import Image, ImageDraw
    crudo, out = enc["crudo"], T / "control"
    out.mkdir(exist_ok=True)
    tmp = T / "tmp/recortes"; tmp.mkdir(parents=True, exist_ok=True)
    tw, th = 270, 480
    hj = Image.new("RGB", (tw * 8, th * ((len(planos) + 7) // 8)), "black")
    for i, p in enumerate(planos):
        w = round(p["h"] * 9 / 16 / 2) * 2
        f = tmp / f"p{i:02d}.jpg"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{p['src'] + 0.3:.3f}", "-i", crudo,
                        "-frames:v", "1", "-vf", f"crop={w}:{p['h']}:{p['x']}:{p['y']},scale={tw}:{th}", str(f)], check=True)
        im = Image.open(f); d = ImageDraw.Draw(im)
        yb = p["barbilla"] * th / 1920
        d.line([(0, yb), (tw, yb)], fill="yellow")
        d.text((6, 6), f"{p['t0']:.1f} {p['quien']} {p['tipo']}", fill="red")
        hj.paste(im, ((i % 8) * tw, (i // 8) * th))
    hj.save(out / "recortes.jpg", quality=85)
    print("hoja:", out / "recortes.jpg")


if __name__ == "__main__":
    main()
