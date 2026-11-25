#!/usr/bin/env python3
"""Biblioteca para escribir el plan de un video en estilo Casaubon "comunicadores".

El plan de cada video es un archivo <T>/casaubon/plan.py que empieza con:

    import sys; sys.path.insert(0, "/Users/lean/.claude/skills/edicion-casaubon/scripts")
    from casaubon import *
    iniciar(__file__)              # carga palabras.json y encuadre.json de esa carpeta

y después arma las pantallas con pant(...) y bloque(...), y termina con finalizar(SFX). Modelo completo:
`plan_ejemplo_06.py`. Reglas para decidir qué pantalla va en cada frase: `referencia/pantallas.md`.

Medidas (4 reels de Manuel + Loom de su editor, `referencia/estilo.md`), adaptadas a la zona segura de anuncios
(x 65-1015, y 270-1248). Todo tiempo en segundos de la salida; cada línea entra 2 cuadros después de su primera
palabra y el bloque sale por corte 2 cuadros antes del siguiente.

Utilidades desde la terminal:
    python casaubon.py palabras <T>       las palabras numeradas (índice, segundo, palabra)
    python casaubon.py paleta <T>         colores sugeridos sacados del fondo del video (cuentagotas, como el editor)
    python casaubon.py energia <T> 4 5    energía de la voz cada 20 ms con las palabras marcadas (para palabras_revisar.txt)
    python casaubon.py ajustes <T>        vuelve a aplicar palabras_ajustes.json y reescribe palabras.json / palabras.txt
"""
import colorsys, json, re, sys
from pathlib import Path

from PIL import ImageFont

SK = Path(__file__).resolve().parent.parent
FPS = 30
TTF = {"light": SK / "fuentes/SequelSans-LightHead.ttf", "semi": SK / "fuentes/SequelSans-SemiBoldHead.ttf"}
ZONA = (65, 270, 1015, 1248)

# ---------------------------------------------------------------- tipografía (medida en los 4 reels)
CHICA = {"peso": "light", "px": 74, "track": -0.05}      # Light Head: Manuel 55-80 px (Rolón, el más nuevo, 80)
GRANDE = {"peso": "semi", "px": 104, "track": -0.05}     # SemiBold Head: ~101-105 px; énfasis 130-180
CHICA_SEMI = {"peso": "semi", "px": 66, "track": -0.05}  # la chica en pantallas de palabra sola (la Light se pierde)
ANCHO_MAX = 880                                           # Manuel: ~880 px

# ---------------------------------------------------------------- colores de referencia
CREMA = "#f2ede5"       # Rolón #f2e9e1, Kuc #fdfdf5
BLANCO = "#fbfaf7"      # Nico #fdfdfd (lista)
LIMA = "#e0e63a"        # texto del b-roll en blanco y negro (Nico)

_ST = {"W": None, "C": None, "P": [], "enc": None}


def iniciar(plan_py: str):
    """Carga palabras.json y encuadre.json de la carpeta del plan (<T>/casaubon/)."""
    C = Path(plan_py).resolve().parent
    _ST["C"] = C
    _ST["W"] = json.load(open(C / "palabras.json"))
    _ST["enc"] = json.load(open(C / "encuadre.json"))
    _ST["P"] = []
    return C


def dur():
    return _ST["enc"]["dur"]


def t(i: int) -> float:
    """Arranque de la palabra número i (ver palabras.txt)."""
    return _ST["W"][i]["t"]


def _norm(x: str) -> str:
    return re.sub(r"[^\wáéíóúñü]", "", x.lower())


def buscar(texto: str, desde: float = 0.0) -> int:
    """Índice de la primera palabra igual a `texto` (sin puntuación ni mayúsculas: "100" encuentra "100%") a partir
    del segundo `desde`. Para palabras cortas repetidas ("y", "a", "de") pasar siempre `desde`."""
    n = _norm(texto)
    for i, w in enumerate(_ST["W"]):
        if w["t"] >= desde - 1e-6 and _norm(w["w"]) == n:
            return i
    raise ValueError(f"no encontré '{texto}' desde {desde}: mirar palabras.txt")


def q(x: float) -> float:
    return round(x * FPS) / FPS


def ancho(txt: str, peso: str, px: int, track: float) -> float:
    f = ImageFont.truetype(str(TTF[peso]), px)
    return f.getlength(txt) + track * px * max(0, len(txt) - 1)


ANCHO_LISTA = 670        # en la lista el texto va alineado a la izquierda desde x 345 hasta 1015


def linea(txt: str, cuando: float, estilo=None, px=None, color=None, max_ancho=ANCHO_MAX) -> dict:
    """Una línea de texto que entra en `cuando` (+2 cuadros). Si no entra en max_ancho se achica sola (en los ítems de
    una lista, finalizar() la vuelve a achicar a ANCHO_LISTA)."""
    e = dict(estilo or CHICA)
    if px:
        e["px"] = px
    pedido = e["px"]
    while ancho(txt, e["peso"], e["px"], e["track"]) > max_ancho and e["px"] > 40:
        e["px"] -= 2
    # rol por lo que se PIDIÓ (una grande achicada sigue siendo grande para el control)
    d = {"txt": txt, "t": q(cuando + 2 / FPS), **e, "px_pedido": pedido, "rol": "grande" if pedido >= 96 else "chica"}
    if color:
        d["color"] = color
    return d


def ch(txt, i, **k):
    """Línea chica (Light) que entra con la palabra i."""
    return linea(txt, t(i), CHICA, **k)


def chs(txt, i, **k):
    """Línea chica en SemiBold (pantallas de palabra sola)."""
    return linea(txt, t(i), CHICA_SEMI, **k)


def gr(txt, i, **k):
    """Línea grande (SemiBold): la palabra que carga la frase."""
    return linea(txt, t(i), GRANDE, **k)


def pant(tipo, t0, t1, **k):
    """Una pantalla. Tipos: split, camara, color, palabra, lista, broll (ver referencia/pantallas.md)."""
    _ST["P"].append({"tipo": tipo, "t0": q(t0), "t1": q(t1), **k})


def bloque(t0, lineas, zona, **k):
    """Bloque de líneas que se ven juntas. Zonas: cam (pecho), franja (hook partido), titulo (arriba de la tarjeta),
    centro (palabra sola), arriba (b-roll en blanco y negro). cta={"txt": "“PALABRA”", "t": ..., "px": 118} deja la
    palabra fija; los bloques siguientes con cta="sigue" la mantienen."""
    return {"t0": q(t0), "t1": None, "lineas": lineas, "zona": zona, **k}


def tarjeta(t0, src, encaje="cover", pos="50% 50%"):
    """Imagen o video en la tarjeta de 880x620 (1,42). encaje="cover" llena y recorta (fotos horizontales, b-roll);
    "contain" la muestra entera sobre la misma imagen desenfocada (capturas de perfil de Instagram, que son muy anchas,
    o cualquier cosa que no se pueda cortar). pos = object-position del recorte: "50% 20%" para fotos verticales de
    personas (no cortar la cabeza). En los ítems de la lista, las mismas claves: {"encaje": ..., "pos": ...}."""
    return {"t0": q(t0), "src": src, "encaje": encaje, "pos": pos}


# ---------------------------------------------------------------- ajustes a mano de los tiempos
def _nn(x):
    return re.sub(r"[^\wáéíóúñü%]", "", x.lower())


def escribir_palabras(C: Path, W_):
    json.dump(W_, open(C / "palabras.json", "w"), ensure_ascii=False, indent=0)
    with open(C / "palabras.txt", "w") as f:
        for i, w in enumerate(W_):
            f.write(f"{i:4d}  {w['t']:7.2f}  {w['w']}{'   (' + w['ajuste'] + ')' if w.get('ajuste') else ''}\n")


def aplicar_ajustes(C: Path, W_=None):
    """Aplica palabras_ajustes.json ([{"w": "editas", "cerca": 4.58, "t": 4.26}]) sobre palabras.json y reescribe
    palabras.json y palabras.txt. Lo llama base.py; a mano: `casaubon.py ajustes <T>` (sin volver a correr base.py)."""
    if W_ is None:
        W_ = json.load(open(C / "palabras.json"))
    aj = C / "palabras_ajustes.json"
    if aj.exists():
        for a in json.load(open(aj)):
            c = [w for w in W_ if _nn(w["w"]) == _nn(a["w"]) and abs(w["t"] - a["cerca"]) < 0.6]
            if c:
                w = min(c, key=lambda w: abs(w["t"] - a["cerca"]))
                w["t"], w["ajuste"] = a["t"], "a mano"
            else:
                print(f"AVISO: el ajuste de '{a['w']}' cerca de {a['cerca']} ya no encuentra la palabra (¿cambió el corte?)")
    escribir_palabras(C, W_)
    return W_


# ---------------------------------------------------------------- paleta
def sugerir_paleta(C: Path):
    """Color dominante del fondo del video (lejos de la cara), como el cuentagotas del editor. Devuelve un tono oscuro
    para las pantallas con tarjeta (como el bordó de Rolón) y uno medio para las palabras solas."""
    import cv2
    import numpy as np
    enc = json.load(open(C / "encuadre.json"))
    cap = cv2.VideoCapture(str(C / "remotion/public/media/camara.mp4"))
    px = []
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    for k in np.linspace(10, n - 10, 8).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(k))
        ok, f = cap.read()
        if not ok:
            continue
        m = np.ones(f.shape[:2], bool)
        cx, cy, a = enc["cara"]["x"], enc["cara"]["y"], enc["cara"]["alto"]
        m[max(0, cy - a):cy + 2 * a, max(0, cx - a):cx + a] = False      # fuera la cara y el cuerpo
        m[enc["fin_imagen"]:] = False
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        sel = m & (hsv[..., 1] > 70) & (hsv[..., 2] > 30)
        px.append(f[sel])
    px = np.concatenate(px)
    if len(px) < 500:
        return {"oscuro": "#2d0c00", "medio": "#984f18", "nota": "fondo sin color: usé la paleta de Rolón"}
    b, g, r = np.median(px, 0)
    h, s_, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    hexa = lambda hh, ss, vv: "#%02x%02x%02x" % tuple(int(255 * c) for c in colorsys.hsv_to_rgb(hh, ss, vv))
    return {"fondo_medido": "#%02x%02x%02x" % (int(r), int(g), int(b)), "oscuro": hexa(h, 0.78, 0.47),
            "medio": hexa(h, 0.75, 0.56), "nota": "oscuro = pantallas con tarjeta; medio = palabra sola (pareja de la crema)"}


# ---------------------------------------------------------------- cierre
DESTELLO_LARGO = []   # tiempos de cambio de sección donde el destello dura 6 cuadros en vez de 4


def finalizar(sfx=None, largos=None):
    """Cierra bloques e ítems, calcula destellos y cortes de toma, escribe remotion/src/datos.json e imprime el reparto
    y los avisos (líneas que se ven menos de 0,4 s, que entran pegadas, pantallas que no calzan)."""
    P, C, enc = _ST["P"], _ST["C"], _ST["enc"]
    D = enc["dur"]
    for p in P:                                            # todo tiempo al cuadro
        for c in p.get("tarjetas", []) + p.get("items", []):
            c["t0"] = q(c["t0"])
    for p in P:
        bl = p.get("bloques", [])
        for k, b in enumerate(bl):
            fin = bl[k + 1]["t0"] if k + 1 < len(bl) else p["t1"]
            b["t1"] = q(fin - (2 / FPS if k + 1 < len(bl) else 0))
            for l in b["lineas"]:
                l["t"] = max(l["t"], b["t0"])
        for k, it in enumerate(p.get("items", [])):
            it["t1"] = p["items"][k + 1]["t0"] if k + 1 < len(p["items"]) else p["t1"]
        for k, c in enumerate(p.get("tarjetas", [])):
            c["t1"] = p["tarjetas"][k + 1]["t0"] if k + 1 < len(p["tarjetas"]) else p["t1"]
    avisos, errores = [], []
    for p in P:
        nombre = f"{p['tipo']} {p['t0']:.2f}-{p['t1']:.2f}"
        if round(p["t1"] * FPS) - round(p["t0"] * FPS) < 1:
            errores.append(f"la pantalla {nombre} dura 0 cuadros o menos")
        if p["tipo"] == "color" and not p.get("tarjetas"):
            errores.append(f"la pantalla {nombre} no tiene tarjetas")
        if p["tipo"] == "lista" and not p.get("items"):
            errores.append(f"la pantalla {nombre} no tiene ítems")
        for c in p.get("tarjetas", []) + p.get("items", []):
            if not (p["t0"] - 1e-6 <= c["t0"] < p["t1"]) or round(c["t1"] * FPS) - round(c["t0"] * FPS) < 1:
                errores.append(f"tarjeta/ítem en {c['t0']:.2f} fuera de su pantalla {nombre} o de 0 cuadros")
            elif c["t1"] - c["t0"] < 0.3:
                avisos.append(f"tarjeta/ítem en {c['t0']:.2f} dura {c['t1'] - c['t0']:.2f} s (mínimo 0,3: se lee como muy rápido)")
        for it in p.get("items", []):                      # la lista va a la izquierda: menos ancho
            for l in it["lineas"]:
                while ancho(l["txt"], l["peso"], l["px"], l["track"]) > ANCHO_LISTA and l["px"] > 40:
                    l["px"] -= 2
        for l in [l for b in p.get("bloques", []) for l in b["lineas"]] + [l for it in p.get("items", []) for l in it["lineas"]]:
            ped = l.get("px_pedido", l["px"])
            if (l.get("rol") == "grande" and l["px"] < 96) or l["px"] < 0.9 * ped:
                avisos.append(f"'{l['txt']}' se achicó de {ped} a {l['px']} px para entrar: partirla (la grande lleva "
                              "2-3 palabras; en el hook, una o dos)")
        for b in p.get("bloques", []):
            if b["t1"] is not None and b["t1"] <= b["t0"]:
                errores.append(f"bloque '{b['lineas'][0]['txt']}' de {nombre} dura 0 o menos")
    if errores:
        sys.exit("ERROR en el plan (Remotion no lo puede renderizar):\n  " + "\n  ".join(errores))
    for a, b in zip(P, P[1:]):
        if abs(a["t1"] - b["t0"]) > 1e-6:
            avisos.append(f"hueco o solape entre {a['tipo']} ({a['t1']}) y {b['tipo']} ({b['t0']})")
    if P[0]["t0"] != 0 or abs(P[-1]["t1"] - D) > 0.04:
        avisos.append(f"las pantallas tienen que ir de 0 a {D:.2f} (van de {P[0]['t0']} a {P[-1]['t1']})")

    # destellos: cámara (o b-roll / hook partido) <-> pantalla gráfica; entre gráficas y de cámara a palabra sola, corte
    GRAF = {"color", "lista"}
    largos = [q(x) for x in (largos or [])]
    dest = []
    for a, b in zip(P, P[1:]):
        if (a["tipo"] in GRAF) != (b["tipo"] in GRAF) or {a["tipo"], b["tipo"]} == {"camara", "broll"}:
            dest.append({"t": b["t0"], "cuadros": 6 if b["t0"] in largos else 4})
    for p in P:
        if p["tipo"] == "camara":
            p["tomas"] = [q(c) for c in enc["cortes_toma"] if p["t0"] + 0.3 < c < p["t1"] - 0.3]

    for p in P:
        for b in p.get("bloques", []):
            ls = b["lineas"]
            ult = max(l["t"] for l in ls)
            if b["t1"] - ult < 0.395:
                avisos.append(f"'{ls[-1]['txt']}' se ve {b['t1'] - ult:.2f} s (mínimo 0,4): juntar con otro bloque")
            ts = sorted(l["t"] for l in ls)
            if any(y - x < 0.15 for x, y in zip(ts, ts[1:])):
                avisos.append(f"líneas pegadas en '{ls[0]['txt']}' (menos de 0,15 s entre una y otra)")
    datos = {"fps": FPS, "n": round(D * FPS), "pantallas": P, "destellos": dest, "sfx": sfx or [],
             "cara": {"x": enc["cara"]["x"], "y": enc["cara"]["y"]}}
    (C / "remotion/src").mkdir(parents=True, exist_ok=True)
    (C / "remotion/src/datos.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1))
    rep = {}
    for p in P:
        rep[p["tipo"]] = rep.get(p["tipo"], 0) + p["t1"] - p["t0"]
    print("reparto:", ", ".join(f"{k} {100 * v / D:.0f} %" for k, v in rep.items()),
          "| aceptado: cámara 27-54, color 18-32, palabra 4-12, lista 0-11, b-roll 3-31, hook 4-9 (referencia/control.md)")
    print(f"{len(P)} pantallas ({60 * (len(P) - 1) / D:.1f} cambios/min; aceptado 13,3-20,1) · {len(dest)} destellos · "
          f"cámara más larga {max((p['t1'] - p['t0'] for p in P if p['tipo'] == 'camara'), default=0):.1f} s (<= 11,8)")
    for a in avisos:
        print("  AVISO:", a)
    return datos


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "ajustes":
        aplicar_ajustes(Path(sys.argv[2]).expanduser() / "casaubon")
        print("ajustes aplicados -> palabras.json y palabras.txt")
    elif len(sys.argv) >= 3 and sys.argv[1] == "palabras":
        print((Path(sys.argv[2]).expanduser() / "casaubon/palabras.txt").read_text())
    elif len(sys.argv) >= 5 and sys.argv[1] == "energia":
        # energía de la voz cada 20 ms entre t0 y t1, con las palabras marcadas: el ataque (subida después de un valle)
        # es donde empieza la palabra
        import numpy as np
        import soundfile as sf
        C = Path(sys.argv[2]).expanduser() / "casaubon"
        v, sr = sf.read(C / "voz.wav")
        m = v.mean(1) if v.ndim > 1 else v
        a_, b_ = float(sys.argv[3]), float(sys.argv[4])
        W_ = json.load(open(C / "palabras.json"))
        for k in range(int(a_ * 50), int(b_ * 50)):
            x = m[int(k * 0.02 * sr): int((k + 1) * 0.02 * sr)]
            db = 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
            marca = " ".join(f"<{w['w']}" for w in W_ if k * 0.02 <= w["t"] < (k + 1) * 0.02)
            print(f"{k * 0.02:6.2f} {db:6.1f} {'#' * max(0, int((db + 60) / 1.5))} {marca}")
    elif len(sys.argv) >= 3 and sys.argv[1] == "paleta":
        print(json.dumps(sugerir_paleta(Path(sys.argv[2]).expanduser() / "casaubon"), indent=1))
    else:
        print(__doc__)
