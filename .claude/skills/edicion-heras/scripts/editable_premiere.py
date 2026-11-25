#!/usr/bin/env python3
"""Arma las piezas sueltas para la secuencia editable de Premiere (pedido del 29/09/26).

Cada pildora, item de la lista, tarjeta del duelo, titulo y palabra gigante queda como clip propio:
  tarjeta (PNG de vidrio translucido) + icono (PNG) + texto (titulo nativo de Premiere, .mogrt con el texto adentro).
Quedan como video (.mov de capas_premiere.py): contadores, linea mes a mes, grilla, calendario, cohete, flash, CTA y regalo.

uso: ~/.local/share/demucs-venv/bin/python editable_premiere.py [carpeta_salida]
Deja en la carpeta: png/, plantillas/, subtitulos.srt (sin los tramos que tapa una palabra gigante) y plan.json,
que despues se coloca en Premiere con execute_extendscript (ver colocar_jsx()).
"""
from __future__ import annotations

import json, os, sys
from pathlib import Path

os.environ.setdefault("MUSICA", "A")
from PIL import Image, ImageDraw, ImageFilter

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ / "premiere_mogrt"))
import heras as Hh  # noqa: E402
import mogrt  # noqa: E402

S = Hh.S
FPS, W, H = Hh.FPS, Hh.W, Hh.H
INTRO_F = int(round(getattr(S, "INTRO_S", 1.2) * FPS))   # entrada con IA (spec.INTRO_S; 0 si no hay)
POSTSCRIPT = {Hh.POP_SB: "Poppins-SemiBold", Hh.ANTON: "Anton-Regular", Hh.SERIF: "InstrumentSerif-Regular",
              Hh.SERIF_I: "InstrumentSerif-Italic"}
# tipos de evento que pasan a piezas sueltas (el resto queda como .mov de capas_premiere.py)
TIPOS_SUELTOS = ("pildoras", "titulo", "checklist", "duelo", "imagen", "foto")
# varios videos en un mismo proyecto (29/09/26): colocar_jsx busca los PNG por nombre en todo el proyecto, asi que cada
# video les pone su prefijo (PREFIJO="V03 "). BASE_PISTA = indice de la primera pista libre arriba de los .mov
# (1 + pistas_mov de capas.json si se exporto con EDITABLE=1; 4 en el anuncio de la agencia).
PREFIJO = os.environ.get("PREFIJO", "")
BASE_PISTA = int(os.environ.get("BASE_PISTA", "4"))
FOTO_PISTA = int(os.environ.get("FOTO_PISTA", "-1") or -1)   # pista de las fotos a pantalla completa (1 = V2), de capas.json


def reemplazados(ctx):
    """Nombres de los .mov de capas_premiere.py que esta secuencia reemplaza (misma regla de nombres)."""
    out = [f"grafico_{j:02d}_{ev['tipo']}.mov" for j, ev in enumerate(ctx["eventos"]) if ev["tipo"] in TIPOS_SUELTOS]
    out += [f"grafico_g{j:02d}_{''.join(c for c in g['grande'].lower() if c.isalnum())[:14]}.mov"
            for j, g in enumerate(ctx["gigantes"])]
    return out + ["subtitulos.mov"]


def t_seq(t):
    """Tiempo de salida -> tiempo en la secuencia, redondeado al cuadro como capas_premiere.py."""
    return (int(t * FPS) + INTRO_F) / FPS


def t_seq_fin(t0, t1):
    return (max(int(t0 * FPS) + 1, int(t1 * FPS)) + INTRO_F) / FPS


def linea_base(fn, tam, cy):
    """texto_img centra la caja asc+desc en cy: la linea de base queda en cy + (asc - desc) / 2."""
    asc, desc = Hh.fuente(fn, tam).getmetrics()
    return cy + (asc - desc) / 2


# ------------------------------------------------------------------ imagenes
def tarjeta(w, h, radio, tinte=None):
    """Vidrio translucido como el de las capas (sombra + relleno oscuro + borde fino); el centro del PNG es el de la tarjeta."""
    img = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((40, 50, w + 39, h + 49), radio, fill=(0, 0, 0, 90))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(24)))
    capa = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(capa).rounded_rectangle((0, 0, w - 1, h - 1), radio, fill=(30, 32, 40, 150),
                                           outline=(255, 255, 255, 60), width=2)
    if tinte:
        t = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(t).rounded_rectangle((0, 0, w - 1, h - 1), radio, fill=tinte)
        capa.alpha_composite(t)
    img.alpha_composite(capa, (40, 40))
    return img


def icono_circulo(r, tipo):
    lado = int(2 * r + 8)
    img = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    (Hh.check_icono if tipo == "check" else Hh.x_icono)(ImageDraw.Draw(img), lado / 2, lado / 2, r)
    return img


def puntos(n, activo):
    img = Image.new("RGBA", (int((n - 1) * 34 + 16 + 8), 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for j in range(n):
        cx = 12 + j * 34
        d.ellipse((cx - 8, 4, cx + 8, 20), fill=(255, 255, 255, 235 if j <= activo else 70))
    return img


class Plan:
    def __init__(self, dest):
        self.dest = Path(dest)
        (self.dest / "png").mkdir(parents=True, exist_ok=True)
        (self.dest / "plantillas").mkdir(parents=True, exist_ok=True)
        self.items = []
        self.n = 0

    def _id(self, nombre):
        self.n += 1
        limpio = "".join(c if c.isalnum() else "_" for c in nombre)[:28].strip("_")
        return f"{PREFIJO}{self.n:03d}_{limpio}"

    def png(self, img, nombre, capa, ini, fin, x, y, entra=0.22, sale=0.18, ruta=None, kb=None):
        if ruta is None:
            ruta = self.dest / "png" / f"{self._id(nombre)}.png"
            img.save(ruta)
        self.items.append(dict(tipo="png", capa=capa, nombre=nombre, ruta=str(ruta), ini=ini, fin=fin,
                               x=round(x, 2), y=round(y, 2), entra=entra, sale=sale, kb=kb))
        return ruta

    def texto(self, txt, fn, tam, capa, ini, fin, x, y_base, track_px=0.0, brillo=None, sombra=None,
              interlineado=0, entra=0.22, sale=0.18, pop=None):
        ruta = self.dest / "plantillas" / f"{self._id(txt.replace(chr(13), ' '))}.mogrt"
        mogrt.hacer(str(ruta), txt, POSTSCRIPT[fn], tam, tracking=round(track_px / tam * 1000),
                    brillo=brillo, sombra_oscura=sombra, interlineado=interlineado, nombre=txt.replace("\r", " "))
        self.items.append(dict(tipo="mogrt", capa=capa, nombre=txt.replace("\r", " "), ruta=str(ruta), ini=ini,
                               fin=fin, x=round(x, 2), y=round(y_base, 2), entra=entra, sale=sale, pop=pop))


def armar(dest):
    ctx = Hh.preparar()
    Hh.MODO_CAPAS = True
    P = Plan(dest)
    cache_png = {}

    def png_compartido(clave, fabricar, nombre):
        if clave not in cache_png:
            ruta = P.dest / "png" / f"{PREFIJO}{nombre}.png"
            fabricar().save(ruta)
            cache_png[clave] = ruta
        return cache_png[clave]

    for ev in ctx["eventos"]:
        tipo = ev["tipo"]
        fin_ev = ev.get("fin", ctx["lin"].dur)

        if tipo == "pildoras":
            for p in ev["items"]:
                tam, alto, icono = p.get("tam", 46), p.get("alto", 96), p.get("icono")
                f = Hh.fuente(Hh.POP_SB, tam)
                tw = Hh.ancho_texto(p["txt"], f, -1)
                extra = alto - 18 if icono else 0
                w = int(tw + 2 * 34 + extra)
                ini, fin = t_seq(p["t"]), t_seq_fin(p["t"], fin_ev)
                # pildora de color (verde "Activos", roja "No te va a asegurar..."): la tarjeta lleva ese color encima
                P.png(tarjeta(w + 32, alto, alto // 2, tinte=p.get("fondo")), f"pildora {p['txt']}", "tarjeta", ini, fin, p["x"], p["y"])
                izq = p["x"] - w / 2
                if icono:
                    r = (alto - 36) / 2
                    ruta = png_compartido(("circ", icono, r), lambda: icono_circulo(r, icono), f"icono_{icono}_{int(r)}")
                    P.png(None, f"{icono} {p['txt']}", "icono", ini, fin, izq + 34 + (alto - 30) / 2 - 6, p["y"], ruta=ruta)
                asc, desc = f.getmetrics()
                base = p["y"] + (asc - desc) / 2 - 2
                P.texto(p["txt"], Hh.POP_SB, tam, "texto", ini, fin, izq + 34 + extra + tw / 2, base, -1)

        elif tipo == "checklist":
            n = len(ev["items"])
            alto, letra, tam_ic = ev.get("alto", 170), ev.get("letra", 54), ev.get("tam_icono", 150)
            izq = W / 2 - 940 / 2
            f = Hh.fuente(Hh.POP_SB, letra)
            asc, desc = f.getmetrics()
            for i, it in enumerate(ev["items"]):
                t0 = it["t"]
                t1 = ev["items"][i + 1]["t"] if i + 1 < n else fin_ev
                ini, fin = t_seq(t0), t_seq_fin(t0, t1)
                primero, ultimo = i == 0, i == n - 1
                entra = 0.2
                sale = 0.18 if ultimo else 0.0
                P.png(tarjeta(940, alto, 34), f"lista {i + 1} tarjeta", "tarjeta", ini, fin, W / 2, ev["y"], entra, sale)
                ic = Hh.png(it["icono"], tam_ic)
                if ic.height > alto + 10:
                    ic = ic.resize((int(ic.width * (alto + 10) / ic.height), alto + 10), Image.LANCZOS)
                P.png(ic, f"lista {i + 1} {it['icono']}", "icono", ini, fin, izq + 20 + ic.width / 2, ev["y"], entra, sale)
                tw = Hh.ancho_texto(it["txt"], f, -1)
                P.texto(it["txt"], Hh.POP_SB, letra, "texto", ini, fin, izq + tam_ic + 44 + tw / 2,
                        ev["y"] + (asc - desc) / 2 - 2, -1, entra=entra, sale=sale)
                r = min(34, alto * 0.28)
                ruta = png_compartido(("circ", "check", r), lambda: icono_circulo(r, "check"), f"icono_check_{int(r)}")
                t_ok = t0 + 0.18
                if t_ok < t1:
                    P.png(None, f"lista {i + 1} check", "icono", t_seq(t_ok), fin, izq + 940 - 66, ev["y"], 0.08, sale, ruta=ruta)
                P.png(puntos(n, i), f"lista {i + 1} puntos", "icono", ini, fin, W / 2, ev["y"] + alto / 2 + 40,
                      0.2 if primero else 0.0, sale)

        elif tipo == "duelo":
            # pedido 29/09: rojo y verde desde que aparece cada tarjeta, hasta "literal"
            w, h, letra = ev.get("ancho", 470), ev.get("alto", 410), ev.get("letra", 56)
            f = Hh.fuente(Hh.POP_SB, letra)
            asc, _ = f.getmetrics()
            for lado, it in (("izq", ev["a"]), ("der", ev["b"])):
                gana = lado == "der"
                cx = W / 2 + (-258 if lado == "izq" else 258)
                top = ev["y"] - h / 2
                ini, fin = t_seq(it["t"]), t_seq_fin(it["t"], fin_ev)
                tinte = (83, 200, 60, 72) if gana else (232, 0, 24, 72)
                P.png(tarjeta(w, h, 34, tinte), f"duelo {lado} tarjeta", "tarjeta", ini, fin, cx, ev["y"])
                lineas = it["txt"].split("\n")
                # mLeading se suma al interlineado automatico de Premiere (~1,2 x tamano): 1,36 x tamano como el original
                P.texto("\r".join(lineas), Hh.POP_SB, letra, "texto", ini, fin, cx, top + 60 + asc, -1.5,
                        interlineado=round(letra * 0.16))
                # el icono va en la esquina de arriba: abajo tapaba el tercer renglon ahora que se ve desde el principio
                r = ev.get("r_icono", 42)
                P.png(icono_circulo(r, "check" if gana else "x"), f"duelo {lado} icono", "icono", ini, fin,
                      cx + w / 2 - 44, top + 44)

        elif tipo == "imagen":
            t0 = ev.get("t", ev["ini"])
            ini, fin = t_seq(t0), t_seq_fin(t0, fin_ev)
            if ev.get("circulo_vidrio"):
                dia = int(ev["ancho"] * 1.32)
                P.png(tarjeta(dia, dia, dia // 2), f"{ev['archivo']} circulo", "tarjeta", ini, fin, ev["x"], ev["y"])
            P.png(Hh.png(ev["archivo"], ev["ancho"]), ev["archivo"], "icono", ini, fin, ev["x"], ev["y"])

        elif tipo == "foto":
            # prueba social (29/09/26): tarjeta con la foto recortada, o foto a pantalla completa con acercamiento lento
            fx, fy = ev.get("foco", (0.5, 0.5))
            ini, fin = t_seq(ev["ini"]), t_seq_fin(ev["ini"], fin_ev)
            nombre = f"foto {Path(ev['archivo']).stem}"
            if ev.get("modo") == "completa":
                P.png(Hh.foto_completa(ev["archivo"], fx, fy, ev.get("ajuste", "cubrir"), ev.get("cy", 780)), nombre, "foto",
                      ini, fin, W / 2, H / 2, 0.08, 0.08,
                      kb=list(ev.get("zoom", (1.0, 1.07))))
            else:
                P.png(Hh.foto_tarjeta(ev["archivo"], int(ev["ancho"]), int(ev["alto"]), fx, fy, ev.get("radio", 30)),
                      nombre, "tarjeta", ini, fin, ev["x"], ev["y"])

        elif tipo == "titulo":
            ini, fin = t_seq(ev["ini"]), t_seq_fin(ev["ini"], fin_ev)
            for txt, fn, tam, dy, _col in ev["lineas"]:
                anton = fn == Hh.ANTON
                P.texto(txt, fn, tam, "texto", ini, fin, ev.get("x", W / 2), linea_base(fn, tam, ev["y"] + dy),
                        2 if anton else 0, brillo=(35, 30) if anton else None, sombra=None if anton else (60, 20),
                        entra=0.25)

    for g in ctx["gigantes"]:
        _, _, _, modo, _ = Hh.estado_camara(g["t_grande"], ctx["modos"])
        y = g.get("y") or (S.GIG_Y_CARA if modo == "cara" else S.GIG_Y_PANEL)
        tam = g.get("tam", 230 if modo != "cara" else S.GIG_TAM_CARA)
        f = Hh.fuente(Hh.ANTON, tam)
        while Hh.ancho_texto(g["grande"], f, 2) > 960 and tam > 90:
            tam -= 10
            f = Hh.fuente(Hh.ANTON, tam)
        brillo = (round(g["glow"][0][3] / 255 * 100), 40) if g.get("glow") else None
        P.texto(g["grande"], Hh.ANTON, tam, "texto", t_seq(g["t_grande"]), t_seq_fin(g["t_grande"], g["fin"]),
                W / 2, linea_base(Hh.ANTON, tam, y + 20), 2, brillo=brillo, sombra=None if brillo else (70, 30),
                entra=0.0, sale=0.0, pop=g.get("pop", getattr(S, "POP_GIGANTE", 1.12)))

    # pistas: tarjetas abajo, iconos en el medio, textos arriba; sin superposicion dentro de cada grupo
    base = BASE_PISTA  # agencia: V5 queda libre al sacar subtitulos.mov
    for it in P.items:
        if it["capa"] == "foto" and FOTO_PISTA >= 0:
            it["pista"] = FOTO_PISTA        # debajo de los .mov (contadores) que van encima de la foto
    for capa in ("foto", "tarjeta", "icono", "texto"):
        if capa == "foto" and FOTO_PISTA >= 0:
            continue
        mias = sorted((it for it in P.items if it["capa"] == capa), key=lambda it: it["ini"])
        fines = []
        for it in mias:
            for k, fn in enumerate(fines):
                if it["ini"] >= fn - 1e-6:
                    fines[k] = it["fin"]; it["carril"] = k; break
            else:
                fines.append(it["fin"]); it["carril"] = len(fines) - 1
        for it in mias:
            it["pista"] = base + it["carril"]
        base += len(fines)
    P.items.sort(key=lambda it: (it["ini"], it["pista"]))

    # subtitulos: los mismos cortes del .mov, sin los tramos que tapa una palabra gigante
    lin, subs, modos, gig = ctx["lin"], ctx["subs"], ctx["modos"], ctx["gigantes"]
    ocultar = ctx["ocultar_sub"]
    cues = []
    for s_ in subs:
        f0, f1 = int(s_["ini"] * FPS), int(s_["fin"] * FPS)
        tramo = None
        for fr in range(f0, max(f0 + 1, f1)):
            ts = fr / FPS
            _, _, _, modo, _ = Hh.estado_camara(ts, modos)
            g_act = [g for g in gig if g["ini"] <= ts < g["fin"]]
            tapa = any((modo != "cara") or ts >= g["t_grande"] for g in g_act) or any(a <= ts < b for a, b in ocultar)
            if not tapa:
                tramo = [fr, fr + 1] if tramo is None else [tramo[0], fr + 1]
            elif tramo:
                cues.append((tramo, s_["txt"])); tramo = None
        if tramo:
            cues.append((tramo, s_["txt"]))

    def tc(fr):
        t = (fr + INTRO_F) / FPS
        h, r = divmod(t, 3600); m, r = divmod(r, 60); s = int(r); ms = int(round((r - s) * 1000))
        return f"{int(h):02d}:{int(m):02d}:{s:02d},{min(ms, 999):03d}"
    with open(P.dest / "subtitulos.srt", "w") as f:
        k = 0
        for (a, b), txt in cues:
            if b - a < 2: continue
            k += 1
            f.write(f"{k}\n{tc(a)} --> {tc(b)}\n{txt}\n\n")

    plan = {"reemplazados": reemplazados(ctx), "pistas": base, "items": P.items}
    (P.dest / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    n_png = len(set(it["ruta"] for it in P.items if it["tipo"] == "png"))
    n_mog = sum(1 for it in P.items if it["tipo"] == "mogrt")
    print(f"{len(P.items)} clips ({n_png} png, {n_mog} titulos) en pistas V{BASE_PISTA + 1}-V{base}; {k} subtitulos")


def subtitulos_nativos(dest, pista):
    """Subtitulos como titulos nativos (pedido 29/09: la pista de subtitulos de Premiere sale con su letra de fabrica y
    su estilo no se puede tocar por script). Mismo estilo que dibujar_sub: Poppins SemiBold 62 bajo el menton con la
    camara a cara, 58 al pie del recuadro con graficos; se cortan donde los tapa una palabra gigante."""
    ctx = Hh.preparar()
    dest = Path(dest)
    (dest / "plantillas").mkdir(parents=True, exist_ok=True)
    subs, modos, gig, ocultar = ctx["subs"], ctx["modos"], ctx["gigantes"], ctx["ocultar_sub"]
    tramos = []
    for s_ in subs:
        f0, f1 = int(s_["ini"] * FPS), int(s_["fin"] * FPS)
        cur = None
        for fr in range(f0, max(f0 + 1, f1)):
            ts = fr / FPS
            _, _, _, modo, _ = Hh.estado_camara(ts, modos)
            g_act = [g for g in gig if g["ini"] <= ts < g["fin"]]
            tapa = any((modo != "cara") or ts >= g["t_grande"] for g in g_act) or any(a <= ts < b for a, b in ocultar)
            if tapa:
                if cur: tramos.append(cur); cur = None
                continue
            if cur and cur["modo"] != modo:
                tramos.append(cur); cur = None
            if cur is None:
                cur = {"a": fr, "b": fr + 1, "modo": modo, "txt": s_["txt"]}
            else:
                cur["b"] = fr + 1
        if cur: tramos.append(cur)
    items = []
    for n, tr in enumerate(t for t in tramos if t["b"] - t["a"] >= 2):
        _, _, _, modo, k = Hh.estado_camara((tr["a"] + tr["b"]) / 2 / FPS, modos)
        hacia_pip = k if modo != "cara" else 1 - k
        tam = int(S.SUB_TAM + (S.SUB_TAM_PIP - S.SUB_TAM) * hacia_pip)
        f = Hh.fuente(Hh.POP_SB, tam)
        while Hh.ancho_texto(tr["txt"], f, -1.5) > (S.SUB_W_PIP if hacia_pip > 0.5 else 940) and f.size > 40:
            f = Hh.fuente(Hh.POP_SB, f.size - 2)
        tam = f.size
        x = W / 2 + (S.SUB_X_PIP - W / 2) * hacia_pip
        y = S.SUB_Y_CARA + (S.SUB_Y_PIP - S.SUB_Y_CARA) * hacia_pip
        ruta = dest / "plantillas" / f"sub_{n + 1:03d}.mogrt"
        mogrt.hacer(str(ruta), tr["txt"], POSTSCRIPT[Hh.POP_SB], tam, tracking=round(-1.5 / tam * 1000),
                    sombra_oscura=(75, 20), nombre=f"sub {n + 1:03d} {tr['txt']}", liviano=True)
        items.append(dict(tipo="mogrt", capa="subtitulo", nombre=f"sub {n + 1:03d} {tr['txt']}", ruta=str(ruta),
                          pista=pista, ini=(tr["a"] + INTRO_F) / FPS, fin=(tr["b"] + INTRO_F) / FPS, x=round(x, 2),
                          y=round(linea_base(Hh.POP_SB, tam, y), 2), entra=0.0, sale=0.0, pop=None))
    (dest / "subtitulos.json").write_text(json.dumps(items, ensure_ascii=False, indent=1))
    print(f"{len(items)} subtitulos en la pista V{pista + 1}")
    return items


JSX_FUNCS = r"""
function _t(x){var t=new Time(); t.seconds=x; return t;}
function _clipEn(tr, ini){for(var i=0;i<tr.clips.numItems;i++){if(Math.abs(tr.clips[i].start.seconds-ini)<0.02) return tr.clips[i];} return null;}
function _item(bin, nombre){for(var i=0;i<bin.children.numItems;i++){var c=bin.children[i]; if(c.type==2){var r=_item(c,nombre); if(r) return r;} else if(c.name==nombre) return c;} return null;}
function _opacidad(c, dur, entra, sale){
  if(!(entra>0) && !(sale>0)) return;
  var op=c.components[0].properties[0]; op.setTimeVarying(true); var i0=c.inPoint.seconds;
  if(entra>0){var e=Math.min(entra, dur/2); op.addKey(_t(i0)); op.setValueAtKey(_t(i0),0,1); op.addKey(_t(i0+e)); op.setValueAtKey(_t(i0+e),100,1);}
  if(sale>0){var s2=Math.min(sale, dur/2); op.addKey(_t(i0+dur-s2)); op.setValueAtKey(_t(i0+dur-s2),100,1); op.addKey(_t(i0+dur)); op.setValueAtKey(_t(i0+dur),0,1);}
}
function colocar(e){
  var s=app.project.activeSequence, tr=s.videoTracks[e.pista], c=null;
  if(e.tipo=='mogrt'){ s.importMGT(e.ruta, _t(e.ini).ticks, e.pista, 0); c=_clipEn(tr, e.ini); }
  else { var it=_item(app.project.rootItem, e.ruta.split('/').pop()); if(!it) return 'sin item '+e.ruta; tr.overwriteClip(it, _t(e.ini).ticks); c=_clipEn(tr, e.ini); }
  if(!c) return 'no quedo '+e.nombre;
  c.end=_t(e.fin);
  var dur=e.fin-e.ini;
  if(e.tipo=='mogrt'){
    var P=c.components[3].properties; P[2].setValue([e.x/1080, e.y/1920],1);
    if(e.pop){ var sc=P[3]; sc.setTimeVarying(true); var i0=c.inPoint.seconds; sc.addKey(_t(i0)); sc.setValueAtKey(_t(i0),e.pop*100,1); sc.addKey(_t(i0+0.13)); sc.setValueAtKey(_t(i0+0.13),100,1); }
    else P[3].setValue(100,1);
  } else {
    c.components[1].properties[0].setValue([e.x/1080, e.y/1920],1);
    if(e.kb){ var sc=c.components[1].properties[1], i0=c.inPoint.seconds; sc.setTimeVarying(true);
      sc.addKey(_t(i0)); sc.setValueAtKey(_t(i0), e.kb[0]*100, 1); sc.addKey(_t(i0+dur)); sc.setValueAtKey(_t(i0+dur), e.kb[1]*100, 1); }
  }
  _opacidad(c, dur, e.entra, e.sale);
  return 'ok';
}
"""


def colocar_jsx(items):
    """ExtendScript que coloca una tanda de clips del plan (en orden de inicio) en la secuencia activa."""
    datos = json.dumps(items, ensure_ascii=False)
    return ("(function(){" + JSX_FUNCS + "var L=" + datos + "; var out=[];"
            "for(var i=0;i<L.length;i++){var r; try{r=colocar(L[i]);}catch(err){r='ERR '+err;} if(r!='ok') out.push(L[i].nombre+': '+r);}"
            "return 'colocados '+L.length+(out.length?' | '+out.join(' | '):'');})()")


if __name__ == "__main__":
    destino = sys.argv[1] if len(sys.argv) > 1 else str(RAIZ / "premiere_editable")
    armar(destino)
    # los subtitulos van en la primera pista libre arriba de los textos
    subtitulos_nativos(destino, json.load(open(Path(destino) / "plan.json"))["pistas"])
