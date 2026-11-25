#!/usr/bin/env python3
"""Plan de un video de edicion-academico: qué recurso va en qué frase y qué efecto en qué momento. Se reescribe entero
para cada guion (lo copia preparar.sh a <T>/academico/plan.py) y escribe remotion/src/datos.json.

uso: cd <T>/academico && ~/.local/share/demucs-venv/bin/python plan.py
Para cada recurso escribir en `que_se_ve` qué de la frase se ve (LISTA_COMUN b6): si no hay respuesta, cambiarlo.
Todo texto en pantalla lo dice la voz (b12). Palabras numeradas en palabras.txt.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude/skills/analizar-edicion/base"))
import comun as B  # noqa: E402

AQUI = Path(__file__).resolve().parent
FPS = 30

# palabras clave del subtítulo (amarillo #FDB317 itálica): las que Cachetada resalta, 1 o 2 por frase
CLAVE: list[str] = ["talento", "experiencia", "ideas", "invisible", "pensar", "estrategia", "claridad", "listo", "cámara",
                    "amateurs", "profesional", "serio", "perfecto", "oficio", "libre", "vida", "jueves", "horario",
                    "trabajo", "crear", "todos", "contenido", "presión", "cambiar", "claves", "resistencia", "privado"]

# nombre chico arriba todo el video (Cachetada pone su marca; acá el del creador)
MARCA = "MANU CASAUBON"


def G(t0, t1, *lineas, que, modo="pila", alinear="izquierda", y=None):
    """palabras grandes: (texto, t) o (texto, t, clave) por línea, escritas como se ven (MAYÚSCULA para el hook y las
    frases fuertes, minúscula para conceptos y listas: 40/60 en los 9). modo "una": cada palabra reemplaza a la anterior.
    Sin clave marcada, la última de una pila de 2 o más va amarilla itálica y las sueltas van blancas.
    alinear="repartida": las palabras de la línea a los dos bordes ("LA      TUYA", 6 de 11), para 2 palabras cortas."""
    ls = [{"texto": x[0], "t": x[1], **({"clave": x[2]} if len(x) > 2 else {})} for x in lineas]
    return {"tipo": "grandes", "t0": t0, "t1": t1, "lineas": ls, "modo": modo, "alinear": alinear, **({"y": y} if y else {}), "que_se_ve": que}


def I(t0, t1, clip, que, bn=False):
    """inserto a pantalla completa; bn=True lo pasa a blanco y negro (Cachetada mezcla color y blanco y negro, 8/9)"""
    return {"tipo": "inserto", "t0": t0, "t1": t1, "archivo": f"ins_{clip}.mp4", "que_se_ve": que, "bn": bn}


def T(t0, t1, clip, que, forma="redondeada", ancho=860, bn=False):
    """tarjeta: la toma chica al medio sobre negro, con el subtítulo encima (6 de 9; una forma por video)"""
    return {"tipo": "tarjeta", "t0": t0, "t1": t1, "archivo": f"ins_{clip}.mp4", "forma": forma, "ancho": ancho,
            "que_se_ve": que, "bn": bn}


def N(t0, t1, *lineas, que):
    """pantalla negra: (texto, t, clave) una palabra o frase corta por vez"""
    return {"tipo": "negro", "t0": t0, "t1": t1, "lineas": [{"texto": x, "t": t, "clave": c} for x, t, c in lineas],
            "que_se_ve": que}


# Variante de este video (tabla de variantes en referencia/estilo.md): palabras a la izquierda; hook en MAYÚSCULA que se
# apila y sigue palabra por palabra en el mismo lugar (0326); 7 de 16 en mayúscula; tarjetas rectangulares (9 de 20), una grande y una chica; 2 palabras repartidas a lo ancho;
# 1 pantalla negra (el remate); inserts de cine apagados + 1 en blanco y negro; cierre sin logo (como 1206: el crudo termina en el CTA).
RECURSOS: list[dict] = [
    G(0.03, 1.46, ("STEVEN", 0.03), ("PRESSFIELD", 0.24), y=700, que="(arriba del libro que muestra) "+"el hook: el nombre en mayúscula, 2 líneas (PSICÓPATAS / Y NARCISISTAS de 0914)"),
    G(1.88, 3.66, ("mejores libros", 1.92), ("de marca personal", 2.58), y=760,
      que="la frase larga en minúscula, la última línea amarilla (juez v3: los bloques largos en mayúscula eran el estilo viejo)"),
    I(9.00, 10.30, "talento", "talento: manos tocando el piano"),
    G(9.00, 10.70, ("talento", 9.04), ("y experiencia", 9.64), que="la lista en minúscula sobre el insert y la cara"),
    G(14.88, 15.50, ("CINCO", 14.92), ("PUNTOS", 15.08), que="la promesa: cinco puntos"),
    G(15.55, 16.58, ("LECCIÓN", 15.57), ("UNO", 15.94), que="título de la lección 1 (cada título armado distinto, juez v3)"),
    T(16.84, 17.80, "ideas", "ideas: anotador lleno de ideas sobre negro", forma="rectangular"),
    G(18.66, 19.66, ("resistencia", 18.70), que="la palabra del libro sola, blanca, sobre la cara (1 sola pantalla negra por video)"),
    I(20.74, 22.00, "invisible", "fuerza invisible: humo que se mueve sin forma"),
    G(20.74, 22.00, ("fuerza invisible", 20.78), alinear="repartida", que="fuerza invisible repartida a lo ancho sobre el humo"),
    I(25.44, 26.60, "pensar", "pensar: alguien pensando frente a la compu"),
    G(25.44, 27.70, ("pensar", 25.48), ("una mejor", 26.80), ("estrategia", 27.10),
      que="las excusas en lista minúscula (como probar / rotar / experimentar de 0326)"),
    G(31.60, 32.30, ("claridad", 31.62), que="una palabra sola, blanca"),
    G(33.60, 34.22, ("lección dos", 33.62), que="título de la lección 2, una línea en minúscula"),
    I(37.78, 38.95, "camara", "prender la cámara: la cámara se enciende"),
    G(40.98, 42.32, ("amateurs", 41.02), ("profesionales", 41.72), que="amateurs contra profesionales, minúscula"),
    G(48.48, 49.22, ("lección", 48.50), ("tres", 48.96), que="título de la lección 3, minúscula con el número amarillo"),
    I(50.30, 51.40, "oficio", "oficio: carpintero trabajando"),
    I(53.10, 54.10, "libre", "tiempo libre: alguien descansando", bn=True),
    G(53.10, 54.10, ("tiempo libre", 53.22), alinear="repartida", que="tiempo libre repartido a lo ancho sobre el insert en blanco y negro"),
    G(57.84, 58.74, ("CUATRO", 58.36), que="lección 4: solo el número en mayúscula"),
    G(58.76, 61.10, ("no negocies nunca", 58.78), ("con la resistencia", 59.80),
      que="la regla de la lección 4 en minúscula, la última línea amarilla"),
    T(63.60, 64.80, "horario", "horario: el reloj chico, 1/3 del ancho, sobre negro (4 de 11)", forma="rectangular", ancho=400),
    I(69.14, 70.30, "crear", "crear: Manu grabando (su B-roll)"),
    G(71.72, 72.58, ("lección", 71.74), ("número", 71.90), ("cinco", 72.08), que="título de la lección 5, tres líneas en minúscula como dice la voz"),
    I(76.52, 77.30, "mundo", "todo el mundo: multitud en blanco y negro"),
    G(76.52, 77.30, ("todo el", 76.58), ("mundo", 76.74), que="todo el mundo sobre la multitud"),
    N(78.66, 79.80, ("contenido", 78.66, True), ("punto", 79.24, False), que="remate en negro: contenido, punto (la palabra entra con el corte)"),
    I(80.90, 82.00, "vida", "cambiar la vida: amanecer"),
    G(80.90, 82.00, ("cambiar", 80.96), ("la vida", 81.20), que="cambiar la vida sobre el amanecer"),
    G(85.82, 87.875, ("COMENTÁ", 85.84), ("RESISTENCIA", 86.54), que="el CTA: la palabra a comentar"),
]

# efectos del banco de Tiago (remotion/public/sfx): (segundo, nombre[, dB de pico]); sin dB, el nivel de la base
EFECTOS: list[tuple] = [
    (79.24, "impacto_intro"),   # 'punto' en la segunda pantalla negra
]


def main():
    W = json.load(open(AQUI / "palabras.json"))
    enc = json.load(open(AQUI / "encuadre.json"))
    dur = enc["dur"]
    errores = []
    for r in RECURSOS:
        if not (0 <= r["t0"] < r["t1"] <= dur + 0.01):
            errores.append(f"{r['tipo']} {r['t0']}-{r['t1']}: fuera del video ({dur:.2f} s)")
        if r["t1"] - r["t0"] < 0.4:
            errores.append(f"{r['tipo']} {r['t0']}: dura menos de 0,4 s")
        if not r.get("que_se_ve"):
            errores.append(f"{r['tipo']} {r['t0']}: falta que_se_ve (qué de la frase se ve)")
    orden = sorted(RECURSOS, key=lambda r: r["t0"])
    for a, b in zip(orden, orden[1:]):
        encima = {a["tipo"], b["tipo"]} in ({"inserto", "grandes"}, {"tarjeta", "grandes"})  # la palabra grande va sobre el insert
        if b["t0"] < a["t1"] - 0.001 and not encima:
            errores.append(f"{a['tipo']} {a['t0']} se pisa con {b['tipo']} {b['t0']}")
    avisos = B.revisar_efectos(EFECTOS)
    palabras = [{"w": w["w"], "t": w["t"], "t1": w.get("t1", (W[k + 1]["t"] if k + 1 < len(W) else w["t"] + 0.4))}
                for k, w in enumerate(W)]
    datos = {"n": round(dur * FPS), "fps": FPS, "barbilla": enc["cara"]["barbilla"], "palabras": palabras,
             "clave": CLAVE, "marca": MARCA, "recursos": RECURSOS, "efectos": [list(e) for e in EFECTOS]}
    json.dump(datos, open(AQUI / "remotion/src/datos.json", "w"), ensure_ascii=False, indent=1)
    print(f"datos.json: {dur:.2f} s, {len(palabras)} palabras, {len(RECURSOS)} recursos, {len(EFECTOS)} efectos")
    for a in avisos:
        print("AVISO", a)
    if errores:
        sys.exit("ERRORES:\n  " + "\n  ".join(errores))


if __name__ == "__main__":
    main()
