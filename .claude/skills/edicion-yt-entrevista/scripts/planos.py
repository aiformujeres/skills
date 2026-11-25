#!/usr/bin/env python3
"""Motor del plan de edicion-yt-entrevista: pasa los PLANOS (en segundos del CRUDO/maestro) a segundos de salida,
controla las reglas del formato (spec del análisis) y escribe proyecto/src/datos.json y palabras.txt.
Lo usa <T>/plan.py (copia de plan_ejemplo.py):  import planos; planos.armar(T, TEMA, BAJADA, ROTULOS, PLANOS, ...)

PLANOS: lista ordenada de dicts; cada plano dura hasta que empieza el siguiente (no quedan huecos). Claves:
  "c":      segundo del crudo donde empieza (o "palabra~segundo", como en plan.json)
  "tipo":   "intro" (Manu a cámara, pantalla completa) | "doble" | "solo" | "placa" | "broll"
  "quien":  en "solo": "invitado" o "manu"
  "texto":  en "placa": la pregunta; la palabra clave entre asteriscos ("¿Cuánto gana un *data analyst*?")
  "etiqueta": en "placa": arriba de la pregunta ("Pregunta 3"); por defecto "Pregunta N" con N automático: UNO POR
            PREGUNTA, 1, 2, 3... en orden, aunque vengan seguidas en la misma intervención (Leandro 19/10/26). Una placa
            con "etiqueta" propia ("Gracias por mirarlo") no gasta número
  "fondo", "fondo_desde": en "broll" (obligatorio): video de proyecto/public/ (ej. "media/broll_1.mp4") y desde qué
            segundo. En "placa" NO: el diseño A pide placa lisa (el stock oscurecido detrás se ve plantilla y deja dos
            looks de placa; juez 19/10). Solo si Manu lo pide: "fondo" + "fondo_pedido": True.
  "congelar": [hasta, en] (segundos del crudo): hasta 'hasta' la cámara muestra el cuadro de 'en' (tapa un pedazo
            roto de la cámara, por ejemplo el Zoom crudo de la referencia en la entrada a la llamada). Que sea
            corto (< 0,4 s, tapado por la entrada de las tarjetas): una cara quieta mientras se oye la voz se ve rara
  "congelar_desde": segundo del crudo: desde ahí hasta el fin del plano la cámara queda en ese cuadro (tapa una cola
            rota, como el desenfoque al final de una intro grabada con transición; mejor todavía: cortar antes)
  "cajas":  {"manu": [x,y,w,h], "invitado": [...]} para recortar distinto en ese plano (por defecto las de maestro.json)
Reglas (spec.json del análisis; avisos, no errores, salvo lo que se ve roto):
  después del intro: doble 41-56 % (mediana 49), solo 11-36 % (21), placas + b-roll 15-38 % (30);
  cambios de plano 3,8-6,9 por min (4,8); intervenciones con placa 0,73-1,58 por min (1,03); b-roll 4,5-11,5 s;
  doble y solo de 4 s o más; intro de Manu 64-98 s (76).
Placas que siguen la voz (Leandro 19/10/26): si Manu hace varias preguntas seguidas, una placa POR PREGUNTA que entra
  ~0,15 s antes de que la diga y la reemplaza la siguiente cuando arranca la próxima; nunca una placa fija para todas.
  Duración: la placa dura lo que dura la pregunta + 0,3-1 s, SIN mínimo fijo (antes 4,5 s: una pregunta corta quedaba
  colgada; Leandro 19/10/26). Aviso si la última placa de una tanda sigue más de 1 s después de que termina la pregunta
  o se va antes de 0,2 s (fin de la pregunta estimado con palabras/crudo.json: Whisper puede correrlo ~0,2 s).
Cadencia: la de cortes.json (cortar.py con "fps": "crudo" en plan.json = la del crudo), nunca 30 fijo: un crudo a
  24 o 25 cps llevado a 30 repite cuadros y la cara va a tirones (Leandro 19/10/26)."""
from __future__ import annotations

import json, re, subprocess, sys
from pathlib import Path

FPS = 30          # solo por defecto: armar() lo pisa con el "fps" de tmp/cortes.json (la cadencia del crudo)
TIPOS = ("intro", "doble", "solo", "placa", "broll")
ASPECTO = {"doble": 840 / 735, "solo": 1188 / 760, "intro": 1920 / 1080}   # = Estilo.tsx


def _seg(ws, v):
    if isinstance(v, (int, float)):
        return float(v)
    pal, t = v.rsplit("~", 1)
    t = float(t)
    norm = lambda s: re.sub(r"[^\wáéíóúñü]", "", s.lower())
    cand = [w for w in ws if norm(w["word"]) == norm(pal)]
    if not cand:
        sys.exit(f"ERROR: no encuentro '{pal}' cerca de {t}")
    w = min(cand, key=lambda w: abs(w["start"] - t))
    return w["start"]


def fin_pregunta(ws, texto, c0, c1):
    """Segundo del crudo donde termina la pregunta de una placa (estimado): la última palabra dicha entre c0 y c1 que
    coincide (5 primeras letras) con una palabra de 4+ letras del texto, estirada hasta la primera que termina en '?'
    dentro de 2 s (Whisper la pone al final de la pregunta). None si no encuentra ninguna."""
    norm = lambda x: re.sub(r"[^\wáéíóúñü]", "", x.lower())
    claves = {norm(x)[:5] for x in texto.replace("*", " ").split() if len(norm(x)) >= 4}
    dentro = [w for w in ws if c0 - 0.3 <= w["start"] < c1]
    hits = [k for k, w in enumerate(dentro) if norm(w["word"])[:5] in claves]
    if not hits:
        return None
    fin = dentro[hits[-1]]["end"]
    for w in dentro[hits[-1]:]:
        if w["start"] > fin + 2:
            break
        if w["word"].strip().endswith("?"):
            return w["end"]
    return fin


def a_salida(piezas, t):
    """segundo del crudo -> de salida; si cae en algo que se sacó, el arranque de la pieza siguiente"""
    for p in piezas:
        if t < p["desde"]:
            return p["sal"]
        if t < p["hasta"]:
            return p["sal"] + t - p["desde"]
    return piezas[-1]["sal"] + piezas[-1]["hasta"] - piezas[-1]["desde"]


def proponer(T, preguntas=()):
    """Borrador de PLANOS desde crudo/quien.json (pistas separadas): doble al arrancar cada respuesta, solo del invitado
    si la respuesta sigue más de 12 s, y vuelta a doble cada ~20 s de solo. 'preguntas' = [(segundo del crudo, texto)]
    agrega la placa ~0,15 s antes de cada pregunta de Manu (una por pregunta, aunque vengan seguidas). Es un borrador: leerlo contra palabras.txt y retocar."""
    q = json.load(open(T / "crudo/quien.json"))
    m, i, paso, d0 = q["manu"], q["invitado"], q["paso"], q["desde"]
    hablan = []
    for k in range(min(len(m), len(i))):
        h = "manu" if m[k] > i[k] + 0.3 else "invitado" if i[k] > m[k] + 0.3 else None
        hablan.append(h)
    turnos, cur, t0 = [], None, 0
    for k, h in enumerate(hablan + [None]):
        if h and h != cur:
            if cur:
                turnos.append((cur, d0 + t0 * paso, d0 + k * paso))
            cur, t0 = h, k
    if cur:
        turnos.append((cur, d0 + t0 * paso, d0 + len(hablan) * paso))
    # unir turnos cortos (< 1,5 s) al anterior
    unidos = []
    for t in turnos:
        if unidos and (t[2] - t[1] < 1.5 or unidos[-1][0] == t[0]):
            unidos[-1] = (unidos[-1][0], unidos[-1][1], t[2])
        else:
            unidos.append(t)
    P = [{"c": 0, "tipo": "intro"}] if d0 > 0 else []
    for quien, a, b in unidos:
        P.append({"c": round(a, 2), "tipo": "doble"})
        if quien == "invitado" and b - a > 12 + 4:
            s = a + 12
            while s < b - 4:
                P.append({"c": round(s, 2), "tipo": "solo", "quien": "invitado"})
                s += 20
                if s < b - 6:
                    P.append({"c": round(s, 2), "tipo": "doble"}); s += 10
    for t, texto in preguntas:
        P.append({"c": round(t - 0.15, 2), "tipo": "placa", "texto": texto})
    P.sort(key=lambda p: p["c"])
    for p in P:
        print(json.dumps(p, ensure_ascii=False) + ",")
    return P


def armar(T, tema, bajada, rotulos, planos, foco=None, musica=None, efectos=()):
    T = Path(T)
    plan = json.load(open(T / "plan.json"))
    c = json.load(open(T / "tmp/cortes.json"))
    mj = json.load(open(T / "crudo/maestro.json"))
    ws = json.load(open(T / plan.get("palabras", "palabras/crudo.json")))["words"]
    pz = c["piezas"]
    global FPS
    FPS = c.get("fps", 30)             # la cadencia del corte (= la del crudo con "fps": "crudo" en plan.json)
    if plan.get("fps") != "crudo":
        avisos0 = [f'plan.json sin "fps": "crudo": la salida va a {FPS} cps aunque el crudo tenga otra cadencia '
                   f'(24 o 25 llevado a 30 repite cuadros)']
    else:
        avisos0 = []
    dur, n = c["dur"], min(round(c["dur"] * FPS), int(c["dur_video"] * FPS + 1e-6))
    F = lambda t: round(t * FPS) / FPS
    errores, avisos = [], avisos0

    # palabras en segundos de salida (para escribir los PLANOS y las placas)
    pal = []
    for p in pz:
        for w in ws:
            if p["desde"] <= (w["start"] + w["end"]) / 2 < p["hasta"]:
                pal.append((p["sal"] + max(w["start"], p["desde"]) - p["desde"], w["start"], w["word"].strip()))
    (T / "palabras.txt").write_text("salida   crudo   palabra\n" + "".join(f"{s:7.2f} {c0:7.2f}  {w}\n" for s, c0, w in pal))

    foco = foco or {"manu": [0.5, 0.45], "invitado": [0.5, 0.45], "intro": [0.5, 0.45]}
    por_plano = mj.get("por_plano", {})
    sal, numero, visto, tandas = [], 0, {}, []        # numero: uno por pregunta (Leandro 19/10/26)
    for k, p in enumerate(planos):
        tipo = p["tipo"]
        if tipo not in TIPOS:
            errores.append(f"plano {k}: tipo '{tipo}' ({', '.join(TIPOS)})"); continue
        t0 = F(a_salida(pz, _seg(ws, p["c"])))
        t1 = F(a_salida(pz, _seg(ws, planos[k + 1]["c"]))) if k + 1 < len(planos) else F(n / FPS)
        if t1 - t0 < 1 / FPS:
            avisos.append(f"plano {k} ({tipo} en {p['c']}): dura 0 en la salida (cae en algo que se sacó)"); continue
        q = {"tipo": tipo, "t0": round(t0, 3), "t1": round(t1, 3)}
        cajas = {}
        for quien in (["intro"] if tipo == "intro" else ["manu", "invitado"] if tipo == "doble" else
                      [p.get("quien", "invitado")] if tipo == "solo" else []):
            cajas[quien] = (p.get("cajas", {}).get(quien) or por_plano.get(tipo, {}).get(quien) or mj.get(quien))
            if not cajas[quien]:
                errores.append(f"plano {k}: no hay caja para {quien} (maestro.json)")
            visto.setdefault(quien, q["t0"])
        if cajas:
            q["cajas"] = cajas
            q["foco"] = {quien: foco.get(quien, [0.5, 0.45]) for quien in cajas}
            for quien, b in cajas.items():
                if b and abs(b[2] / b[3] - ASPECTO[tipo]) > 0.12:
                    avisos.append(f"plano {k} ({tipo}): la caja de {quien} es {b[2] / b[3]:.2f} y la tarjeta "
                                  f"{ASPECTO[tipo]:.2f}: se recorta (mirar que no corte la cabeza)")
        if tipo == "solo":
            q["quien"] = p.get("quien", "invitado")
        if tipo == "placa":
            seguida = bool(sal) and sal[-1]["tipo"] == "placa"     # misma tanda (intervención) que la anterior
            if not seguida:
                tandas.append([])
            if "etiqueta" not in p:
                numero += 1                                        # cada pregunta su número, aunque sea seguida
            texto = p.get("texto", "")
            if texto.count("*") != 2:
                avisos.append(f"placa {k}: sin palabra clave entre *asteriscos* (va en menta #7DE6DB)")
            q["texto"], q["etiqueta"] = texto, p.get("etiqueta", f"Pregunta {numero}")
            c0 = _seg(ws, p["c"])
            c1 = _seg(ws, planos[k + 1]["c"]) if k + 1 < len(planos) else c0 + (t1 - t0)
            tandas[-1].append((q, texto, c0, c1))
        if tipo == "placa" and p.get("fondo") and not p.get("fondo_pedido"):
            avisos.append(f"placa {k}: se saca el 'fondo' (diseño A: placa lisa; 'fondo_pedido': True si Manu lo pide)")
            p = {kk: vv for kk, vv in p.items() if kk not in ("fondo", "fondo_desde")}
        if tipo in ("placa", "broll") and p.get("fondo"):
            if not (T / "proyecto/public" / p["fondo"]).exists():
                errores.append(f"plano {k}: no existe proyecto/public/{p['fondo']}")
            q["fondo"], q["fondo_desde"] = p["fondo"], float(p.get("fondo_desde", 0))
        if tipo == "broll" and not p.get("fondo"):
            errores.append(f"plano {k}: broll sin 'fondo'")
        if p.get("congelar"):
            h, en = p["congelar"]
            q["congelar"] = [round(F(a_salida(pz, h)), 3), round(F(a_salida(pz, en)), 3)]
        if p.get("congelar_desde") is not None:
            q["congelar_desde"] = round(F(a_salida(pz, p["congelar_desde"])), 3)
        sal.append(q)

    # placas: SIN mínimo fijo (Leandro 19/10/26): la última de cada tanda vuelve a la cámara 0,3-1 s después de que
    # termina la pregunta. Las anteriores de la tanda terminan cuando arranca la pregunta siguiente.
    for tanda in tandas:
        q, texto, c0, c1 = tanda[-1]
        fin = fin_pregunta(ws, texto, c0, c1)
        if fin is None:
            avisos.append(f"placa '{texto[:30]}': no encuentro el final de la pregunta en palabras/crudo.json "
                          f"(mirar a mano: pregunta + 0,3-1 s)")
            continue
        sobra = q["t1"] - F(a_salida(pz, fin))
        if sobra > 1:
            avisos.append(f"placa '{texto[:30]}': sigue {sobra:.1f} s después de que termina la pregunta "
                          f"(crudo {fin:.2f}); volver a la cámara 0,3-1 s después (regla: pregunta + 0,3-1 s)")
        elif sobra < 0.2:
            avisos.append(f"placa '{texto[:30]}': se va {sobra:.1f} s después del final de la pregunta (crudo {fin:.2f}): "
                          f"la corta antes de que termine (regla: pregunta + 0,3-1 s; medir el final por energía)")

    # entrada a la llamada: el primer doble/solo que viene después del intro (o el primero de todos)
    for k, q in enumerate(sal):
        if q["tipo"] in ("doble", "solo"):
            q["entra"] = True; break

    # ---- reglas del formato
    llamada = [q for q in sal if q["tipo"] != "intro"]
    L = sum(q["t1"] - q["t0"] for q in llamada)
    pct = lambda tipos: 100 * sum(q["t1"] - q["t0"] for q in llamada if q["tipo"] in tipos) / L if L else 0
    cambios = sum(1 for a, b in zip(sal, sal[1:]) if a["tipo"] != b["tipo"] or a.get("quien") != b.get("quien"))
    plac = [q for q in sal if q["tipo"] == "placa"]
    intro = sum(q["t1"] - q["t0"] for q in sal if q["tipo"] == "intro")
    for nombre, v, (lo, hi) in (("doble %", pct({"doble"}), (41, 56)), ("solo %", pct({"solo"}), (11, 36)),
                                ("placas + b-roll %", pct({"placa", "broll"}), (15, 38)),
                                ("cambios de plano por min", cambios / (dur / 60), (3.8, 6.9)),
                                ("intervenciones con placa por min", len(tandas) / (L / 60) if L else 0, (0.73, 1.58))):
        (avisos.append if not lo <= v <= hi else (lambda s: None))(f"{nombre}: {v:.1f} (el formato: {lo}-{hi})")
    if intro and not 64 <= intro <= 98:
        avisos.append(f"intro de Manu: {intro:.0f} s (el formato: 64-98, mediana 76)")
    for q in sal:
        d = q["t1"] - q["t0"]
        if q["tipo"] in ("doble", "solo") and d < 4:
            avisos.append(f"{q['tipo']} en {q['t0']:.1f} s: {d:.1f} s (menos de 4 s se siente salto)")
        if q["tipo"] == "broll" and not 4.5 <= d <= 11.5:
            avisos.append(f"broll en {q['t0']:.1f} s: {d:.1f} s (4,5-11,5)")

    datos = {"n": n, "fps": FPS, "maestro": {"src": "media/cortado.mp4", "ancho": mj["ancho"], "alto": mj["alto"]},
             "tema": tema, "bajada": bajada, "rotulos": rotulos, "planos": sal,
             "rotulo_desde": {k: round(v + 0.5, 3) for k, v in visto.items() if k != "intro"},
             "musica": musica, "efectos": list(efectos)}
    json.dump(datos, open(T / "proyecto/src/datos.json", "w"), ensure_ascii=False, indent=1)
    print(f"datos.json: {dur:.2f} s ({n} cuadros), {len(sal)} planos, {cambios} cambios ({cambios / (dur / 60):.1f}/min), "
          f"doble {pct({'doble'}):.0f} %, solo {pct({'solo'}):.0f} %, placas+broll {pct({'placa', 'broll'}):.0f} %, "
          f"{len(plac)} placas en {len(tandas)} tandas, {FPS} cps, intro {intro:.1f} s")
    for q in sal:
        print(f"  {q['t0']:7.2f}-{q['t1']:7.2f}  {q['tipo']}{' ' + q['quien'] if 'quien' in q else ''}"
              f"{'  ' + q['etiqueta'] + ': ' + q['texto'] if 'texto' in q else ''}{'  (entra)' if q.get('entra') else ''}")
    for a in avisos:
        print("AVISO:", a)
    for e in errores:
        print("ERROR:", e)
    return not errores
