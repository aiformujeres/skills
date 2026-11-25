"""Que graficos del plan hace Remotion y como se pasan a sus datos (29/09/26).

Lo usan heras.py (con REMOTION=1 no dibuja lo que hace Remotion) y graficos_remotion.py (arma graficos.json).
Remotion hace: titulos en Anton o Instrument Serif, pildoras, contadores, imagenes (con o sin circulo de vidrio),
la flecha del CTA y las palabras gigantes sin frase chica. El resto (lista, duelo, calendario, linea, grilla, regalo,
flash, fotos, clips de IA) lo sigue dibujando el motor.
"""
ANTON = "Anton-Regular.ttf"
SERIF = "InstrumentSerif-Regular.ttf"
SERIF_I = "InstrumentSerif-Italic.ttf"


def css(col):
    if not col:
        return None
    r, g, b = col[:3]
    a = col[3] / 255 if len(col) > 3 else 1
    return f"rgba({r},{g},{b},{a:.3f})"


def cubierto(ev):
    t = ev["tipo"]
    if t == "titulo":
        return all(l[1] in (ANTON, SERIF, SERIF_I) for l in ev["lineas"])
    if t == "pildoras":
        return True
    if t == "contador":
        return not ev.get("sobre")
    if t == "imagen":
        return not ev.get("sombra_fondo")
    if t == "cta":
        return ev.get("boton") is None
    return False


def gigante_cubierto(g):
    return not g.get("chica") and not g.get("glow")


def _modo_en(modos, t):
    m = [x for x in modos if x["t"] <= t + 1e-6]
    return m[-1]["modo"] if m else "cara"


def elementos(ctx, Hh, copiar_png):
    """ctx = heras.preparar(). copiar_png(nombre, ancho) -> ruta relativa del PNG dentro del public de Remotion."""
    S = Hh.S
    els = []
    for g in ctx["gigantes"]:
        if not gigante_cubierto(g):
            continue
        modo = _modo_en(ctx["modos"], g["t_grande"])
        y = g.get("y") or (S.GIG_Y_CARA if modo == "cara" else S.GIG_Y_PANEL)
        tam = g.get("tam", 230 if modo != "cara" else S.GIG_TAM_CARA)
        f = Hh.fuente(ANTON, tam)
        while Hh.ancho_texto(g["grande"], f, 2) > 960 and tam > 90:
            tam -= 10
            f = Hh.fuente(ANTON, tam)
        els.append(dict(tipo="gigante", ini=g["t_grande"], fin=g["fin"], txt=g["grande"], tam=tam,
                        pop=g.get("pop", getattr(S, "POP_GIGANTE", 1.12)), y=y + 18, color=css(g.get("color"))))
    for ev in ctx["eventos"]:
        if not cubierto(ev):
            continue
        t = ev["tipo"]
        if t == "titulo":
            for txt, fn, tam, dy, col in ev["lineas"]:
                base = dict(ini=ev["ini"], fin=ev["fin"], txt=txt, x=ev.get("x", 540), y=ev["y"] + dy, tam=tam,
                            color=css(col))
                if fn == ANTON:
                    els.append(dict(base, tipo="anton"))
                else:
                    els.append(dict(base, tipo="serif", italica=(fn == SERIF_I)))
        elif t == "pildoras":
            for p in ev["items"]:
                els.append(dict(tipo="pildora", ini=p["t"], fin=ev["fin"], txt=p["txt"], x=p["x"], y=p["y"],
                                tam=p.get("tam", 46), alto=p.get("alto", 96), icono=p.get("icono"),
                                fondo=css(p.get("fondo"))))
        elif t == "contador":
            fmt = ev["fmt"]
            els.append(dict(tipo="contador", ini=ev["ini"], fin=ev["fin"], x=ev.get("x", 540), y=ev["y"],
                            tam=ev.get("tam", 240), desde=ev.get("desde", 0), hasta=ev["hasta"],
                            prefijo=fmt[:fmt.index("{")], sufijo=fmt[fmt.index("}") + 1:],
                            digitos=len(str(int(ev["hasta"]))), puntos="," in fmt, tContar=ev["t_contar"],
                            durContar=ev["dur"], sub=ev.get("sub"), tamSub=ev.get("tam_txt", 58)))
        elif t == "imagen":
            els.append(dict(tipo="circulo", ini=ev.get("t", ev["ini"]), fin=ev["fin"],
                            src=copiar_png(ev["archivo"], ev["ancho"]), x=ev["x"], y=ev["y"], ancho=ev["ancho"],
                            flotar=bool(ev.get("flotar")), circulo=bool(ev.get("circulo_vidrio"))))
        elif t == "cta":
            els.append(dict(tipo="flecha", ini=ev["ini"], fin=min(ev["fin"], ctx["total"]), y=ev["y"] - 4))
    # piezas que reemplazan a otra en el mismo lugar: la vieja sale para arriba mientras entra la nueva
    moviles = [e for e in els if e["tipo"] in ("pildora", "contador", "circulo")]
    for a in moviles:
        for b in moviles:
            if a is b:
                continue
            if a["tipo"] != b["tipo"] and "pildora" in (a["tipo"], b["tipo"]):
                continue   # una pildora solo rueda contra otra pildora
            tol = 30 if a["tipo"] == b["tipo"] else 60
            if abs(a["fin"] - b["ini"]) < 0.05 and abs(a["x"] - b["x"]) < tol and abs(a["y"] - b["y"]) < tol:
                a["rodarSalida"] = True
                b["rodarEntrada"] = True
    for e in els:
        for k in [k for k, v in e.items() if v is None]:
            del e[k]
    return sorted(els, key=lambda e: e["ini"])
