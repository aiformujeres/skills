#!/usr/bin/env python3
"""Plan de un video de edicion-llamada (el de la prueba 01 metodologia AREI de Manu, como ejemplo): título del hook,
nombres de las ventanas y las pantallas de interfaz con sus tiempos sacados de palabras.json (nunca a ojo).
Se reescribe para cada guion (preparar.sh lo copia a <T>/llamada/plan.py) y escribe remotion/src/datos.json.

uso: cd <T>/llamada && ~/.local/share/demucs-venv/bin/python plan.py
Reglas: todo texto en pantalla lo dice la voz (b12); cada pantalla con `que_se_ve` (b6); pantallas de 5-7 s, una cada
6-17 s de llamada, entran y salen por corte seco; los elementos entran 0,2 s antes de su palabra; sin efectos de sonido.
"""
import json, re, sys, unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ANTES = 0.2      # los elementos entran antes de la voz (Naza: 7-16 cuadros, mediana 10 a 30 cps)
NOMBRES = {"a": "Manu Casaubon", "b": "Conductor"}
TITULO = ["UNA FORMA MUY FÁCIL", "DE EXPLICAR UNA IDEA"]   # 2 líneas, palabras que él dice (b12)


def limpio(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def plan(W, dur, hook_fin):
    def t(frase, desde=0.0):
        """segundo de salida de la primera palabra de `frase` (busca la secuencia desde `desde`)"""
        q = limpio(frase).split()
        for k in range(len(W) - len(q) + 1):
            if W[k]["t"] >= desde and [limpio(W[k + j]["w"]) for j in range(len(q))] == q:
                return W[k]["t"]
        sys.exit(f"no encontré «{frase}» desde {desde} s")

    def fin(frase, desde=0.0):
        """fin de la última palabra de `frase` (inicio de la palabra siguiente)"""
        q = limpio(frase).split()
        k = next(i for i, w in enumerate(W) if abs(w["t"] - t(frase, desde)) < 1e-6)
        return W[k + len(q)]["t"] if k + len(q) < len(W) else dur

    # Juez 1 (6,5): placas que ACTÚAN la idea (figuras con halo naranja), armado distinto en cada una, entran ya con
    # título + primer elemento en t0 (sin segundo vacío con tipeo). Tipos de Estilo.tsx: lista, cadena, evidencia, cierre.
    p1 = t("la metodología")
    filas = [{"letra": l, "texto": x, "t": max(p1, t(x.lower(), p1) - ANTES)}
             for l, x in zip("AREI", ["ARGUMENTO", "RAZONAMIENTO", "EVIDENCIA", "IMPACTO"])]
    filas[0]["t"] = p1                                    # la primera fila entra con el título
    pantallas = [
        {"tipo": "lista", "t0": p1, "t1": fin("lo que vos opinás") - 0.04, "titulo": "METODOLOGÍA AREI", "letra": "A",
         "filas": filas,
         "activa": {"letra": "A", "t": t("a de argumento") - ANTES, "sub": "LO QUE VOS OPINÁS", "tSub": t("lo que vos opinás") - 0.05},
         "que_se_ve": "título y A juntos; R, E, I con su palabra; abajo una persona con globo de 'escribiendo'; con 'A de "
                      "argumento' la A y la persona se prenden en naranja y el globo dice 'lo que vos opinás'"},
    ]
    p2 = t("porque al crear contenido") - ANTES
    pantallas.append(
        {"tipo": "cadena", "t0": p2, "t1": t("evidencia ok") - 0.07, "titulo": "R · RAZONAMIENTO", "letra": "R",
         "nodos": [
             {"icono": "camara", "lineas": ["CREAR CONTENIDO"], "t": p2},
             {"icono": "habla", "lineas": ["CAPACIDAD DE", "COMUNICAR"], "t": t("la capacidad de comunicar") - ANTES},
             {"icono": "sube", "lineas": ["MEJORA SUS", "HABILIDADES", "PROFESIONALES"], "t": t("mejora sustancialmente") - ANTES,
              "naranja": True}],
         "que_se_ve": "cadena en zigzag: cámara (crear contenido) -> flecha que se dibuja -> globos (comunicar) -> flecha -> "
                      "gráfico que sube en naranja (habilidades profesionales)"})
    p3 = t("hay un estudio")
    pantallas.append(
        {"tipo": "evidencia", "t0": p3, "t1": t("y por consiguiente") + 0.05, "titulo": "E · EVIDENCIA", "letra": "E",
         "doc": {"sobre": "ESTUDIO DEL", "texto": "MIT", "t": p3},
         "tarjetas": [
             {"icono": "camara", "sobre": "LAS PERSONAS", "lineas": ["FRENTE A", "CÁMARA"], "t": t("frente a cámara") - ANTES},
             {"icono": "idea", "sobre": "TIENEN", "lineas": ["MEJOR", "RACIOCINIO"], "t": t("mejor raciocinio") - ANTES,
              "naranja": True}],
         "que_se_ve": "documento del MIT que se dibuja con halo; abajo cámara con persona -> lamparita naranja (mejor raciocinio)"})
    p4 = t("eso es una forma") - 0.07
    pantallas.append(
        {"tipo": "cierre", "t0": p4, "t1": dur, "titulo": "METODOLOGÍA AREI",
         "naranjaTodas": t("ordenada", p4) - ANTES, "impacto": t("con impacto", p4) - ANTES,
         "pildoras": [{"texto": "ORDENADA", "t": t("ordenada", p4) - ANTES},
                      {"texto": "CON IMPACTO", "t": t("con impacto", p4) - ANTES, "naranja": True}],
         "que_se_ve": "las 4 letras grandes en fila; una persona le habla a tres; con 'ordenada' se pintan las letras, con "
                      "'con impacto' se prenden los que escuchan; queda hasta el final (cierre en la placa)"})
    return pantallas


def main():
    W = json.load(open(AQUI / "palabras.json"))
    enc = json.load(open(AQUI / "encuadre.json"))
    dur, fps = enc["dur"], enc.get("fps", 48)
    piezas = json.load(open(AQUI.parent / "tmp/piezas.json"))
    hook_fin = piezas[1][0]          # la primera pieza es el hook (copia de la frase de pago)
    pal = [{"w": w["w"], "t": w["t"], "t1": W[k + 1]["t"] if k + 1 < len(W) else w["t"] + 0.4} for k, w in enumerate(W)]
    pantallas = plan(pal, dur, hook_fin)
    errores = []
    previo = hook_fin
    for p in pantallas:
        largo = p["t1"] - p["t0"]
        if not 4.0 <= largo <= 8.0:  # Naza 5,4-7,2
            errores.append(f"pantalla {p['titulo']} {p['t0']:.2f}: dura {largo:.2f} s (Naza 5,4-7,2)")
        if p["t0"] - previo < 4.0:
            errores.append(f"pantalla {p['titulo']}: solo {p['t0'] - previo:.2f} s de llamada antes (Naza 6-17)")
        if not p.get("que_se_ve"):
            errores.append(f"pantalla {p['titulo']}: falta que_se_ve")
        previo = p["t1"]
    total = sum(p["t1"] - p["t0"] for p in pantallas)
    datos = {"n": enc["cuadros"], "fps": fps, "hookFin": hook_fin, "nombres": NOMBRES, "palabras": pal,
             "titulo": {"lineas": TITULO, "t0": 0.15, "t1": hook_fin}, "pantallas": pantallas, "efectos": []}
    (AQUI / "remotion/src").mkdir(parents=True, exist_ok=True)
    json.dump(datos, open(AQUI / "remotion/src/datos.json", "w"), ensure_ascii=False, indent=1)
    print(f"datos.json: {dur:.2f} s, {enc['cuadros']} cuadros a {fps}, hook hasta {hook_fin:.2f}, {len(pantallas)} pantallas "
          f"({total:.1f} s, {100 * total / dur:.1f} % del video; Naza 28,5 %)")
    for p in pantallas:
        print(f"  {p['t0']:6.2f}-{p['t1']:6.2f} ({p['t1'] - p['t0']:.2f} s) {p['titulo']}")
    if errores:
        sys.exit("ERRORES:\n  " + "\n  ".join(errores))


if __name__ == "__main__":
    main()
