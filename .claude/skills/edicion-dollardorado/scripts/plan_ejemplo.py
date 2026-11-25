"""Plan del 06 de Persona en el estilo de Dollar Dorado (H2): escribe remotion/src/datos.json.
Texto en pantalla = solo palabras dichas (palabras.json). Cada bloque: 'antes | grande | cola' (chico + palabra grande + cola chica),
'~ frase' = remate serif escrito palabra por palabra. Medidas en referencia/estilo.md de la skill y en el ANALISIS."""
import json, sys
from pathlib import Path

C = Path(__file__).parent
FPS = 30
pal = json.load(open(C.parent / "trabajo/palabras.json"))
# Whisper metió una 'y' entre 'Estados' y 'Unidos' (20.86): no se dice, se saca
pal = [p for p in pal if not (p["w"] == "y" and abs(p["t"] - 20.86) < 0.02)]
VOZ_FIN = 50.19

BLOQUES = [
    "Coach, consultor, | infoproductor, |",
    "si hoy estás haciendo tus | anuncios, |",
    "escribes, editas y los lanzas | tú, |",
    "~ déjame hacerlos yo por ti.",
    "tú dedícate a tus | clientes |",
    "y yo me voy a | dedicar | a poder hacer",
    "tus guiones, ||",                     # tarjeta: la pastilla hace de grande
    "editar tus videos ||",
    "configurar tus campañas ||",
    "e implementar una estrategia ||",
    "que me ha permitido | escalar |",
    "a más de | 50 | negocios de servicios,",
    "coaching y | consultoría |",
    "en | Latinoamérica, | Europa y Estados Unidos",
    "Y en menos de | 14 | días",
    "vamos a poder | implementar |",
    "esta estrategia en tu | negocio. |",
    "Porque | delegar | la operación",
    "a un equipo de | expertos |",
    "es lo que te va a | permitir |",
    "poder | escalar | a más de",
    "~ 200 mil dólares al mes.",
    "como lo hemos hecho con más de | 10 | negocios.",
    "Y si tú también quieres | escalar |",
    "con una | agencia | que se dedique",
    "| 100% | a escalar tus anuncios,",
    "haz | clic | acá abajo",
    "y agenda una | asesoría |",
    "100% | gratuita |",
    "en donde te vamos a | decir |",
    "si podemos trabajar | juntos |",
    "y qué es lo que más te | conviene |",
    "para tus | campañas. |",
    "Así que si quieres | saber, |",
    "haz | clic | acá abajo",
    "~ y nos estamos viendo.",
]
CIFRAS = {"50", "14", "10", "100%"}

def norm(w): return w.lower().strip(" ,.;:!?¿¡")

i = 0
bloques = []
for b in BLOQUES:
    if b.startswith("~"):
        toks = b[1:].split()
        partes = {"tipo": "serif", "palabras": []}
        for tk in toks:
            assert norm(pal[i]["w"]) == norm(tk), (tk, pal[i], i)
            partes["palabras"].append({"w": pal[i]["w"], "t": pal[i]["t"]}); i += 1
    else:
        antes, grande, cola = [s.split() for s in b.split("|")]
        partes = {"tipo": "texto", "antes": [], "grande": None, "cola": []}
        for tk in antes:
            assert norm(pal[i]["w"]) == norm(tk), (tk, pal[i], i)
            partes["antes"].append({"w": pal[i]["w"], "t": pal[i]["t"]}); i += 1
        for tk in grande:
            assert norm(pal[i]["w"]) == norm(tk), (tk, pal[i], i)
            partes["grande"] = {"w": pal[i]["w"].rstrip(","), "t": pal[i]["t"], "cifra": norm(tk) in CIFRAS}; i += 1
        for tk in cola:
            assert norm(pal[i]["w"]) == norm(tk), (tk, pal[i], i)
            partes["cola"].append({"w": pal[i]["w"], "t": pal[i]["t"]}); i += 1
    todas = partes.get("palabras") or (partes["antes"] + ([partes["grande"]] if partes["grande"] else []) + partes["cola"])
    partes["t0"] = min(p["t"] for p in todas)
    partes["lado"] = "izq"
    bloques.append(partes)
assert i == len(pal), (i, len(pal))
for a, b in zip(bloques, bloques[1:]):
    a["t1"] = b["t0"]
bloques[-1]["t1"] = VOZ_FIN

# Piezas: punch-in seco en la palabra fuerte (la grande o el remate serif), 3 tamaños que se alternan (Toni: 19-27 % por plano,
# cambio cada ~2 s, nunca más de ~3,2 s sin cambio); vuelve al plano abierto en las frases de transición.
NIVELES = [1.00, 1.12, 1.00, 1.22, 1.06, 1.17]
candidatos = []   # (t, fuerza): el remate serif y las cifras siempre cortan; el resto si pasó 1,45 s
for b in bloques:
    if b["tipo"] == "serif": candidatos.append((b["palabras"][0]["t"], 2))
    elif b["grande"]: candidatos.append((b["grande"]["t"], 2 if b["grande"]["cifra"] else 1))
    else: candidatos.append((b["t0"], 0))
INICIOS = [0.0]
cands = sorted(set(candidatos))
for j, (c, fuerza) in enumerate(cands):
    fuerte_cerca = any(f2 == 2 and 0 < c2 - c <= 0.9 for c2, f2 in cands[j + 1:])
    if fuerza < 2 and fuerte_cerca: continue           # el remate o la cifra que viene se lleva el corte
    if c - INICIOS[-1] >= (0.9 if fuerza == 2 else 1.45 if fuerza == 1 else 2.0):
        INICIOS.append(round(c, 2))
# tope de 3,2 s sin cambio: cortar en el bloque que empieza antes de ese tope
extra = []
for a, b in zip(INICIOS, INICIOS[1:] + [VOZ_FIN]):
    if b - a > 3.2:
        medio = [q["t0"] for q in bloques if a + 1.3 <= q["t0"] <= b - 1.3]
        if medio: extra.append(round(medio[len(medio) // 2], 2))
INICIOS = sorted(set(INICIOS + extra))
ZOOMS = [NIVELES[i % len(NIVELES)] for i in range(len(INICIOS))]
piezas = [{"t0": a, "t1": b, "zoom": z} for a, b, z in zip(INICIOS, INICIOS[1:] + [VOZ_FIN + 0.01], ZOOMS)]

def t_de(w, cerca):
    return next(p["t"] for p in pal if norm(p["w"]) == norm(w) and abs(p["t"] - cerca) < 0.6)

tarjeta = {"t0": t_de("guiones", 10.57), "t1": t_de("me", 14.85),
           "items": [{"w": "Guiones", "t": t_de("guiones", 10.57)}, {"w": "Videos", "t": t_de("videos", 11.69)},
                     {"w": "Campañas", "t": t_de("campañas", 12.86)}, {"w": "Estrategia", "t": t_de("estrategia", 14.10)}]}
PLACA_T0 = 50.20
placa = {"t0": PLACA_T0, "t1": PLACA_T0 + 1.0, "bold": "Haz clic", "regular": "acá abajo."}
n = round(placa["t1"] * FPS)

# Pantallas rehechas (Toni O2: Google rehecho) dentro de la franja mientras la lista se tilda: guion, línea de tiempo, administrador de anuncios
insertos = [{"tipo": "doc", "t0": t_de("guiones", 10.57), "t1": t_de("videos", 11.69)},
            {"tipo": "timeline", "t0": t_de("videos", 11.69), "t1": t_de("campañas", 12.86)},
            {"tipo": "ads", "t0": t_de("campañas", 12.86), "t1": t_de("una", 14.00)}]
for b in bloques:
    if b["tipo"] == "serif": b["lado"] = "centro"     # remates serif centrados bajo la cara (Toni O1 'nada.', O3 'por ti.')
efectos = [[piezas[1]["t0"], "whoosh_aire"], [7.08, "riser_reverso"], [7.08, "impacto_grave"], [tarjeta["t0"] - 0.1, "whoosh_rapido"]]

datos = {"n": n, "fps": FPS, "cuadros_camara": 1506,
         "franja": {"y": 565, "alto": 790, "ventana_x": 200, "ventana_ancho": 788, "escala": 0.73, "desplaza_y": 90, "ancla": [371, 260]},
         "columna": {"izq": [65, 400], "der": [600, 880], "top": 870, "alto": 360, "top_tarjeta": 690, "alto_tarjeta": 280, "centro": [60, 1020], "top_centro": 1120, "alto_centro": 150},
         "tarjeta_y": 990,
         "bloques": bloques, "piezas": piezas, "insertos": insertos, "tarjeta": tarjeta, "placa": placa, "efectos": efectos,
         "musica": {"tema": "mixkit-chill-bro-494", "desde": 14.0, "corte": [6.20, 7.08], "lu": 14.8, "sube_placa_db": 6}}
json.dump(datos, open(C / "remotion/src/datos.json", "w"), ensure_ascii=False, indent=1)
dur = [b["t1"] - b["t0"] for b in bloques]
import statistics as st
print(f"{len(bloques)} bloques en {VOZ_FIN:.1f} s = {len(bloques)/VOZ_FIN*60:.0f}/min, mediana {st.median(dur):.2f} s, máx {max(dur):.2f} s; "
      f"{len(piezas)} piezas máx {max(q['t1']-q['t0'] for q in piezas):.2f} s mediana {st.median([p['t1']-p['t0'] for p in piezas]):.2f} s; n={n} cuadros ({n/FPS:.2f} s)")
