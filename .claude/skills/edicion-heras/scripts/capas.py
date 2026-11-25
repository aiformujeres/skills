#!/usr/bin/env python3
"""Escena en capas (prueba del 06 de Persona 30/09/26; la B2 aprobada el 02/10/26: "a mi tambien se ve mejor").

Arma cada cuadro por capas en vez de pegar los graficos encima del video terminado:
  fondo del cuarto (sin la persona) -> palabra gigante -> persona (con microfono) -> recuadro -> graficos -> subtitulo -> grano
con una sola camara que mueve todo junto. Las capas van SOLO en el plano abierto (cara con palabra gigante):
  1. el plano se abre (persona a 1,124 en vez de la cara a 1,33) y la palabra gigante queda DETRAS de la cabeza
     (la coronilla tapa ~30 % de la altura de las letras, que arrancan en y >= 292)
  2. camara compartida: empuje lento con paralaje (persona 3,5 %/s, palabra 60 % de eso, cuarto 35 %) y foco que se
     va al hablante cuando entra la palabra
  3. la luz de la palabra toca el borde del pelo y los hombros (sin IA: la palabra desenfocada, solo en el borde)
  + transicion cara <-> recuadro con resorte (200/24) y desenfoque de movimiento (5 muestras, obturador de 180 grados)
En cara y recuadro el video va tal cual (igual a la premium); el recuadro empuja 0,5 %/s con los graficos.
DESCARTADO (30/09): la cabeza saliendo por arriba del recuadro ("se ve transparente", "demasiado chico").

Pasos (desde la carpeta del video, con heras.py y spec.py; ver SKILL.md seccion H):
  python capas_fuente.py                      capas/fuente + capas/linea.json
  silueta capas/fuente capas/mascaras         (swiftc -O silueta.swift -o capas/silueta)
  instancias capas/fuente/0000.png capas/inst_0000   (swiftc -O instancias.swift -o capas/instancias)
  python graficos_remotion.py --solo-datos --premium   remotion_datos/graficos.json
  python capas.py datos                       pone cada gigante detras de la cabeza -> capas/b_*.json
  python capas.py remotion                    capas/capa_detras, capa_frente, capa_grano, vineta.png
  python capas.py video [--cuadros 0.2,3.0]   salida/capas-A.mp4 (o cuadros sueltos en capas/)
"""
import argparse, json, math, os, shutil, subprocess, sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

os.environ.setdefault("FLUIDO", "1"); os.environ.setdefault("MUSICA", "A")
RAIZ = Path(__file__).resolve().parent
TR = Path(os.environ.get("CAPAS_DIR", RAIZ / "capas"))
PROYECTO = Path.home() / ".claude/skills/edicion-heras/remotion"
sys.path.insert(0, str(RAIZ))
import heras as Hh  # noqa: E402
S = Hh.S

W, H, FPS = 1080, 1920, 30
SW, SH = Hh.SRC_W, Hh.SRC_H
L = json.load(open(TR / "linea.json"))
N = L["n"]

# plano abierto: la persona a 1,124 (la cara de 1,12 es 1,33) con los ojos en y=793; arriba queda lugar para la palabra.
# Calibrado con el encuadre de Persona (ojos del crudo girado en 530,617): en otro crudo medir E_SRC sobre una mascara.
AB_S, E_SRC, E_OUT = 1.124, (530.0, 617.0), (540.0, 793.0)
EMPUJE_AB, PARALAJE_FONDO, PARALAJE_PALABRA = 0.035, 0.35, 0.60
EMPUJE_CARA = 0.02
EMPUJE_PANEL, C_PANEL = 0.005, (540.0, 960.0)
# 02/10 (06 entero): con 0,5 %/s lineal, un recuadro de 14 s crece 7 % y las pildoras salen de la zona segura. El empuje
# arranca igual y se frena suave hacia 4 % (tanh; la B2 llegaba a 4,2 % en el s 15): en 4 s da 1,9 % en vez de 2,1.
TOPE_PANEL = 0.04
TRANS = 0.45                  # resorte (rigidez 200, amortiguacion 24): casi sin rebote
HALO = np.array([1.0, 0.89, 0.77], np.float32) * 50     # contraluz de la premium (max ~+25 en la pared)
LUZ_PALABRA = 0.45
HALO_ABIERTO = 0.5            # en el plano abierto el cuarto esta mas oscuro: el halo de la premium se notaba el doble
# palabra detras de la cabeza (capas.py datos)
TAPA_CORONILLA, TOPE_LETRAS, ANCHO_MAX, TAM_MAX = 0.30, 292, 960, 300


# ---------------------------------------------------------------- tiros (planos)
def tiros():
    """cara con palabra gigante -> 'abierto'; varios abiertos seguidos = un solo plano (sin escalones).
    Si la palabra cae despues de que empieza el plano (14 DIAS del 06: plano en 21,38, palabra en 21,80), el plano sigue
    en cara hasta que cae y ahi corta al abierto: con el plano abierto antes, el subtitulo quedaba sobre el menton."""
    gig = L["gigantes"]
    out = []
    for m in L["modos"]:
        if m["t"] >= N / FPS:
            break
        modo = m["modo"]
        zoom = float(m.get("zoom", S.ZOOM_A) or S.ZOOM_A)
        g = next((g for g in gig if g["ini"] - 1e-3 <= m["t"] < g["fin"]), None) if modo == "cara" else None
        if g is not None and g["t_grande"] > m["t"] + 0.05:
            out.append({"t": m["t"], "modo": "cara", "zoom": zoom})
            m, modo = {"t": g["t_grande"]}, "abierto"
        elif g is not None:
            modo = "abierto"
        if out and out[-1]["modo"] == modo == "abierto":
            continue
        out.append({"t": m["t"], "modo": "panel" if modo != "cara" and modo != "abierto" else modo, "zoom": zoom})
    return out


TIROS = tiros()


def resorte():
    x, v, ks = 0.0, 0.0, []
    dt = 1 / 600
    for _ in range(int(TRANS * 600) + 1):
        a = 200 * (1 - x) - 24 * v
        v += a * dt; x += v * dt; ks.append(x)
    ks[-1] = 1.0
    return np.array(ks)


K_RES = resorte()


def k_de(tau):
    return float(K_RES[min(len(K_RES) - 1, max(0, int(tau * 600)))])


def geo(tiro, t):
    tau = max(0.0, t - tiro["t"])
    g = dict(rel=1.0, Q=E_OUT, blur=0.0, dark=1.0, clip=(0.0, 0.0, W, H, 0.0), halo=0.0, pw=1.0,
             front=1.0, fondo_panel=1.0, panel=0.0, capas=0.0)
    if tiro["modo"] == "abierto":
        p = 1 + EMPUJE_AB * tau
        s = AB_S * p
        foco = Hh.e_out(min(1.0, tau / 0.35))
        g.update(s=s, tx=E_OUT[0] - E_SRC[0] * s, ty=E_OUT[1] - E_SRC[1] * s,
                 rel=(1 + PARALAJE_FONDO * (p - 1)) / p, blur=1.5 + 5.5 * foco, dark=1 - 0.12 * foco, halo=HALO_ABIERTO,
                 pw=1 + PARALAJE_PALABRA * (p - 1), capas=1.0)
    elif tiro["modo"] == "cara":
        x0, y0, w, h = Hh.ventana_cara(tiro["zoom"])
        s0 = H / h
        p = 1 + EMPUJE_CARA * tau
        cx, cy = 540.0, float(S.OJOS_OUT)
        g.update(s=s0 * p, tx=cx + (-x0 * s0 - cx) * p, ty=cy + (-y0 * s0 - cy) * p, halo=1.0, Q=(cx, cy))
    else:
        pp = 1 + TOPE_PANEL * math.tanh(EMPUJE_PANEL * tau / TOPE_PANEL)
        s0 = S.PIP_RECT[2] / S.PIP_VENT[2]
        tx0, ty0 = S.PIP_RECT[0] - S.PIP_VENT[0] * s0, S.PIP_RECT[1] - S.PIP_VENT[1] * s0
        cx, cy = C_PANEL
        x, y, w, h = S.PIP_RECT
        g.update(s=s0 * pp, tx=cx + (tx0 - cx) * pp, ty=cy + (ty0 - cy) * pp,
                 clip=(cx + (x - cx) * pp, cy + (y - cy) * pp, w * pp, h * pp, S.PIP_RADIO * pp),
                 front=pp, fondo_panel=1 + 0.3 * (pp - 1), panel=1.0)
    return g


def camara(t):
    """Geometria en t (segundos, puede ser fraccion de cuadro). Devuelve (g, modo_sub, k_sub, moviendose)."""
    idx = max(i for i, x in enumerate(TIROS) if x["t"] <= t + 1e-9)
    act = TIROS[idx]
    g1 = geo(act, t)
    if idx > 0:
        prev = TIROS[idx - 1]
        cambia = (prev["modo"] == "panel") != (act["modo"] == "panel")
        if cambia and t - act["t"] < TRANS:
            k = k_de(t - act["t"])
            g0 = geo(prev, t)
            g = {}
            for key in g1:
                a, b = g0[key], g1[key]
                if isinstance(a, tuple):
                    g[key] = tuple(x + (y - x) * k for x, y in zip(a, b))
                else:
                    g[key] = a + (b - a) * k
            g["Q"] = g0["Q"] if act["modo"] == "panel" else g1["Q"]
            modo = "cara" if act["modo"] != "panel" else "panel"
            return g, modo, min(1.0, k), True
    return g1, ("cara" if act["modo"] != "panel" else "panel"), 1.0, False


# ---------------------------------------------------------------- material
def mascara(i):
    return np.asarray(Image.open(TR / f"mascaras/{i:04d}.png"), np.float32) / 255


_inst = TR / "inst_0000/todas.png"
INST = np.asarray(Image.open(_inst), np.float32) / 255 if _inst.exists() else np.zeros((SH, SW), np.float32)
_yy = np.arange(SH, dtype=np.float32)[:, None]
ABAJO = np.clip((_yy - 1150) / 80, 0, 1)
MIC = INST * ABAJO                     # microfono, brazo y pecho: fijos (camara en tripode)


def mascara_fg(i):
    """Persona cuadro a cuadro (suavizada con los vecinos de la misma pieza) + microfono fijo.
    La silueta de Vision deja el microfono a medias (gris); VNGenerateForegroundInstanceMaskRequest (instancias.swift)
    lo da solido junto con la persona y el brazo."""
    pz = L["pieza"]
    m = mascara(i)
    a = mascara(i - 1) if i > 0 and pz[i - 1] == pz[i] else m
    b = mascara(i + 1) if i + 1 < N and pz[i + 1] == pz[i] else m
    m = 0.25 * a + 0.5 * m + 0.25 * b
    return np.maximum(m, MIC)


PADT = 180


def placa():
    """El cuarto sin la persona (cuadro 0, rellenado a 1/4 y desenfocado) y 180 px extra arriba para el plano abierto."""
    ruta = TR / "placa.png"
    if ruta.exists():
        return np.asarray(Image.open(ruta), np.float32)
    src = np.asarray(Image.open(TR / "fuente/0000.png").convert("RGB"))
    fg = (mascara_fg(0) > 0.08).astype(np.uint8)
    fg = cv2.dilate(fg, np.ones((41, 41), np.uint8))
    chico = cv2.resize(src, (SW // 4, SH // 4), interpolation=cv2.INTER_AREA)
    mchico = cv2.resize(fg * 255, (SW // 4, SH // 4), interpolation=cv2.INTER_NEAREST)
    lleno = cv2.inpaint(chico, mchico, 9, cv2.INPAINT_TELEA)
    lleno = cv2.GaussianBlur(lleno, (0, 0), 3)
    grande = cv2.resize(lleno, (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    suave = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 6)[..., None]
    out = src.astype(np.float32) * (1 - suave) + grande * suave
    arriba = cv2.GaussianBlur(np.ascontiguousarray(out[:PADT][::-1]), (0, 0), 14)
    out = np.concatenate([arriba, out], 0)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(ruta)
    return out


def rgba(ruta):
    a = np.asarray(Image.open(ruta).convert("RGBA"), np.float32)
    return a[..., :3], a[..., 3:] / 255


_DIG = {}


def capa(nombre, i):
    """Cuadro i de una capa de Remotion. `render --sequence` rellena el numero segun el cuadro mas alto (465 cuadros
    -> element-000.png, 1.500 -> element-0000.png): se lee el ancho del primer archivo."""
    if nombre not in _DIG:
        primero = sorted((TR / nombre).glob("element-*.png"))[0]
        _DIG[nombre] = len(primero.stem.split("-")[1])
    return rgba(TR / f"{nombre}/element-{i:0{_DIG[nombre]}d}.png")


def warp(img, s, tx, ty, borde=cv2.BORDER_REPLICATE):
    M = np.float32([[s, 0, tx], [0, s, ty]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=borde)


def escalar(img, f, c):
    if abs(f - 1) < 1e-4:
        return img
    M = np.float32([[f, 0, c[0] * (1 - f)], [0, f, c[1] * (1 - f)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def rect_redondo(x, y, w, h, r):
    """Alfa del recuadro redondeado con borde suave (2x y reducido)."""
    big = np.zeros((H * 2, W * 2), np.uint8)
    x, y, w, h, r = [v * 2 for v in (x, y, w, h, r)]
    r = max(0.0, min(r, w / 2, h / 2))
    x0, y0, x1, y1 = int(round(x)), int(round(y)), int(round(x + w)), int(round(y + h))
    ri = int(round(r))
    cv2.rectangle(big, (x0 + ri, y0), (x1 - ri, y1), 255, -1)
    cv2.rectangle(big, (x0, y0 + ri), (x1, y1 - ri), 255, -1)
    if ri > 0:
        for cx, cy in ((x0 + ri, y0 + ri), (x1 - ri, y0 + ri), (x0 + ri, y1 - ri), (x1 - ri, y1 - ri)):
            cv2.circle(big, (cx, cy), ri, 255, -1, lineType=cv2.LINE_AA)
    m = cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA)
    return m.astype(np.float32) / 255


def borde_redondo(x, y, w, h, r, grosor=2):
    big = np.zeros((H * 2, W * 2), np.uint8)
    x, y, w, h, r = [v * 2 for v in (x, y, w, h, r)]
    x0, y0, x1, y1, ri = int(round(x)), int(round(y)), int(round(x + w)), int(round(y + h)), int(round(r))
    g = grosor * 2
    cv2.line(big, (x0 + ri, y0), (x1 - ri, y0), 255, g, cv2.LINE_AA)
    cv2.line(big, (x0 + ri, y1), (x1 - ri, y1), 255, g, cv2.LINE_AA)
    cv2.line(big, (x0, y0 + ri), (x0, y1 - ri), 255, g, cv2.LINE_AA)
    cv2.line(big, (x1, y0 + ri), (x1, y1 - ri), 255, g, cv2.LINE_AA)
    for cx, cy, a0 in ((x0 + ri, y0 + ri, 180), (x1 - ri, y0 + ri, 270), (x1 - ri, y1 - ri, 0), (x0 + ri, y1 - ri, 90)):
        cv2.ellipse(big, (cx, cy), (ri, ri), 0, a0, a0 + 90, 255, g, cv2.LINE_AA)
    return cv2.resize(big, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


# ---------------------------------------------------------------- un cuadro
class Material:
    def __init__(self, i):
        self.i = i
        self.src = np.asarray(Image.open(TR / f"fuente/{i:04d}.png").convert("RGB"), np.float32)
        self.m = mascara_fg(i)
        self.fondo_panel = np.asarray(Hh.fondo_desenfocado(Image.fromarray(self.src.astype(np.uint8))).convert("RGB"),
                                      np.float32)
        self.detras = capa("capa_detras", i)


def escena(mat, t, placa_):
    """Todo lo que mueve la camara: fondo, palabra, persona, recuadro."""
    g, _, _, _ = camara(t)
    s, tx, ty = g["s"], g["tx"], g["ty"]
    # fondo del cuarto (paralaje: escala rel alrededor de Q), desenfoque de foco y oscurecido
    rel, Q = g["rel"], g["Q"]
    sb = s * rel
    tbx, tby = Q[0] + rel * (tx - Q[0]), Q[1] + rel * (ty - Q[1])
    fondo = warp(placa_, sb, tbx, tby - sb * PADT)
    if g["blur"] > 0.3:
        fondo = cv2.GaussianBlur(fondo, (0, 0), g["blur"])
    fondo *= g["dark"]
    # persona y su mascara
    per = warp(mat.src, s, tx, ty)
    mw_crudo = np.clip(warp(mat.m, s, tx, ty, cv2.BORDER_REPLICATE), 0, 1)
    mw = mw_crudo
    if g["capas"] < 0.01:
        # cara y recuadro: el video tal cual, con el contraluz de la premium (sin cuarto rellenado ni recorte)
        contenido = per
        if g["halo"] > 0.01:
            halo = np.clip(cv2.GaussianBlur(mw_crudo, (0, 0), 22) - mw_crudo, 0, 1)
            contenido = per + halo[..., None] * HALO * g["halo"]
        return recuadro(mat, g, contenido)
    # borde mas firme: los pixeles a medias del pelo dejaban pasar el blanco de la palabra (contorno de figurita)
    mw = np.clip((mw - 0.2) / 0.65, 0, 1); mw = mw * mw * (3 - 2 * mw)
    # contraluz de la premium: halo calido en la pared, alrededor de la silueta
    if g["halo"] > 0.01:
        halo = np.clip(cv2.GaussianBlur(mw, (0, 0), 22) - mw, 0, 1)
        fondo += halo[..., None] * HALO * g["halo"]
    # palabra gigante detras de la persona (se mueve con la camara al 60 %)
    rgb_p, a_p = mat.detras
    if a_p.max() > 0.01:
        rgb_p = escalar(rgb_p, g["pw"], E_OUT); a_p = escalar(a_p[..., 0], g["pw"], E_OUT)[..., None]
        fondo = fondo * (1 - a_p) + rgb_p * a_p
        # la luz de la palabra en el borde de la persona (pelo, orejas, hombros)
        luz = cv2.GaussianBlur(rgb_p * a_p, (0, 0), 38)
        borde = np.clip(mw * (1 - cv2.GaussianBlur(mw, (0, 0), 20)) * 1.6, 0, 1)
        per = per + LUZ_PALABRA * luz * borde[..., None]
    contenido = fondo * (1 - mw[..., None]) + per * mw[..., None]
    if g["capas"] < 0.999:
        # entrando o saliendo del plano abierto: se funde con el video tal cual
        contenido = per * (1 - g["capas"]) + contenido * g["capas"]
    return recuadro(mat, g, contenido)


def recuadro(mat, g, contenido):
    x, y, w, h, r = g["clip"]
    completo = x < 0.5 and y < 0.5 and w > W - 1 and h > H - 1
    if completo:
        return contenido
    # recuadro: su video desenfocado de fondo, sombra y borde fino (igual a la premium)
    lienzo = escalar(mat.fondo_panel, g["fondo_panel"], C_PANEL) if g["fondo_panel"] != 1 else mat.fondo_panel.copy()
    ra = rect_redondo(x, y, w, h, r)
    sombra = cv2.GaussianBlur(np.roll(ra, 12, 0), (0, 0), 26) * 0.5
    lienzo *= (1 - sombra[..., None])
    lienzo = lienzo * (1 - ra[..., None]) + contenido * ra[..., None]
    lienzo += (255 - lienzo) * (borde_redondo(x, y, w, h, r) * 70 / 255 * g["panel"])[..., None]
    return lienzo


def sobre(base, rgb, a):
    return base * (1 - a) + rgb * a


def cuadro(i, placa_, vineta, grano=True):
    t = i / FPS
    mat = Material(i)
    g, modo_sub, k_sub, mueve = camara(t)
    if mueve:
        # desenfoque de movimiento de la camara: 5 muestras en medio cuadro
        acc = np.zeros((H, W, 3), np.float32)
        for j in range(5):
            acc += escena(mat, t + (j / 4 - 0.5) * 0.5 / FPS, placa_)
        img = acc / 5
    else:
        img = escena(mat, t, placa_)
    if vineta is not None:
        img = sobre(img, *vineta)
    # graficos que hace el motor y no Remotion (clips de IA, lista, duelo, flash...): mismas funciones, en un lienzo
    # transparente que acompana el empuje del recuadro como la capa de Remotion
    activos = [ev for ev in L.get("motor", []) if ev["ini"] <= t < ev.get("fin", 1e9)]
    if activos:
        lienzo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for ev in activos:
            Hh.DIBUJAR[ev["tipo"]](lienzo, ev, t)
        a = np.asarray(lienzo, np.float32)
        rgb_m, a_m = a[..., :3], a[..., 3:] / 255
        if abs(g["front"] - 1) > 1e-4:
            rgb_m = escalar(rgb_m, g["front"], C_PANEL); a_m = escalar(a_m[..., 0], g["front"], C_PANEL)[..., None]
        img = sobre(img, rgb_m, a_m)
    rgb_f, a_f = capa("capa_frente", i)
    if a_f.max() > 0.01:
        if abs(g["front"] - 1) > 1e-4:
            rgb_f = escalar(rgb_f, g["front"], C_PANEL); a_f = escalar(a_f[..., 0], g["front"], C_PANEL)[..., None]
        img = sobre(img, rgb_f, a_f)
    # subtitulo (quieto): mismas reglas que el motor (se tapa mientras hay palabra gigante)
    g_act = [x for x in L["gigantes"] if x["ini"] <= t < x["fin"]]
    # -1e-6: el plano abierto arranca en t_grande y 654/30 da 21,7999...: sin margen quedaba un cuadro con subtitulo
    tapa = any(modo_sub != "cara" or t >= x["t_grande"] - 1e-6 for x in g_act) or \
        any(a0 <= t < b0 for a0, b0 in L.get("ocultar_sub", []))
    if not tapa:
        for sb in L["subs"]:
            if sb["ini"] <= t < sb["fin"]:
                lienzo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                Hh.dibujar_sub(lienzo, sb["txt"], modo_sub, k_sub)
                a = np.asarray(lienzo, np.float32)
                img = sobre(img, a[..., :3], a[..., 3:] / 255)
                break
    if grano:
        img = sobre(img, *capa("capa_grano", i))
    return np.clip(img, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- pasos
def paso_datos():
    """Pone cada palabra gigante del plano abierto detras de la cabeza: base de las letras en la coronilla + 30 % de la
    altura de las mayusculas, tope de las letras en y >= 292 (zona segura) y ancho <= 960; achica de a 5 hasta que entre.
    La y se guarda dividida por el empuje de la palabra (capas.py la escala pw alrededor de los ojos)."""
    from PIL import ImageFont
    D = RAIZ / "remotion_datos"
    d = json.load(open(D / "graficos.json")); d["duracion"] = round(N / FPS, 3); d["premium"] = True
    fuente = D / "public/fuentes/Anton-Regular.ttf"
    abiertos = [x for x in TIROS if x["modo"] == "abierto"]

    def tiro_abierto(t):
        for k, x in enumerate(TIROS):
            fin = TIROS[k + 1]["t"] if k + 1 < len(TIROS) else N / FPS
            if x["t"] <= t < fin:
                return x if x["modo"] == "abierto" else None
        return None

    def tope_src(i):
        m = np.asarray(Image.open(TR / f"mascaras/{i:04d}.png"))
        r = np.where((m > 128).sum(1) > 20)[0]
        return r[0]

    for e in d["elementos"]:
        if e["tipo"] != "gigante" or e["ini"] >= N / FPS:
            continue
        tm = (e["ini"] + e["fin"]) / 2
        tiro = tiro_abierto(tm)
        if tiro is None:
            e["detras"] = False                     # fuera del plano abierto: va encima de todo, donde estaba
            print(f'  {e["txt"]:14s} en {tm:.1f} s no esta en un plano abierto: queda en la capa de adelante')
            continue
        p = 1 + EMPUJE_AB * (tm - tiro["t"]); pw = 1 + PARALAJE_PALABRA * (p - 1)
        top = np.median([tope_src(i) for i in range(int(e["ini"] * FPS), min(N, int(e["fin"] * FPS)))])
        cabeza = E_OUT[1] - (E_OUT[1] - (E_OUT[1] - (E_SRC[1] - top) * AB_S)) * p       # coronilla en la salida
        tam = TAM_MAX
        while True:
            f = ImageFont.truetype(str(fuente), tam); w = f.getlength(e["txt"]) + 2 * len(e["txt"])
            bb = f.getbbox(e["txt"]); cap = bb[3] - bb[1]
            base = cabeza + TAPA_CORONILLA * cap
            if w <= ANCHO_MAX and base - cap >= TOPE_LETRAS:
                break
            tam -= 5
        asc, desc = f.getmetrics()
        y_final = base - ((tam - (asc + desc)) / 2 + asc) + tam / 2      # CSS line-height 1, caja centrada en y
        e["tam"], e["y"] = tam, round(E_OUT[1] + (y_final - E_OUT[1]) / pw, 1)
        print(f'  {e["txt"]:14s} tam {tam} coronilla {cabeza:.0f} base {base:.0f} tope letras {base - cap:.0f} ancho {w:.0f}')
    json.dump(d, open(TR / "graficos_capas.json", "w"), ensure_ascii=False, indent=1)
    for c in ("detras", "frente", "vineta", "grano"):
        x = dict(d); x["capa"] = c
        json.dump(x, open(TR / f"b_{c}.json", "w"), ensure_ascii=False)
    print(f"{len(abiertos)} planos abiertos; datos en {TR}")
    if L.get("sin_hacer"):
        print("OJO, capas.py NO dibuja:", [(m["tipo"], m["txt"]) for m in L["sin_hacer"]])


def paso_remotion(cuales=("detras", "frente", "grano", "vineta")):
    """Las capas de Remotion, una por vez, desde un solo bundle que se borra al final (cada render sobre src/index.ts
    copia public/ entero a $TMPDIR y no lo borra si se corta: el 30/09/26 llenaron el disco)."""
    pub = RAIZ / "remotion_datos/public"
    paquete = TR / "bundle"
    shutil.rmtree(paquete, ignore_errors=True)
    run = lambda c: subprocess.run(c, check=True, cwd=PROYECTO)
    run(["npx", "remotion", "bundle", "--out-dir", str(paquete), f"--public-dir={pub}"])
    try:
        for c in [c for c in ("detras", "frente", "grano") if c in cuales]:
            sal = TR / f"capa_{c}"
            shutil.rmtree(sal, ignore_errors=True)
            print("capa", c, flush=True)
            run(["npx", "remotion", "render", str(paquete), "Graficos", str(sal), "--sequence", "--image-format=png",
                 f"--frames=0-{N - 1}", f"--props={TR / f'b_{c}.json'}", "--concurrency=2"])
        if "vineta" in cuales:
            run(["npx", "remotion", "still", str(paquete), "Graficos", str(TR / "vineta.png"), "--frame=0",
                 f"--props={TR / 'b_vineta.json'}"])
    finally:
        shutil.rmtree(paquete, ignore_errors=True)


_TRABAJO = {}


def _iniciar(sin_vineta, sin_grano):
    _TRABAJO.update(placa=placa(), vineta=None if sin_vineta else rgba(TR / "vineta.png"), grano=not sin_grano)


def _uno(i):
    return cuadro(i, _TRABAJO["placa"], _TRABAJO["vineta"], _TRABAJO["grano"]).tobytes()


def paso_video(args):
    placa_ = placa()
    vineta = None if args.sin_vineta else rgba(TR / "vineta.png")
    if args.cuadros:
        for tt in args.cuadros.split(","):
            i = int(round(float(tt) * FPS))
            Image.fromarray(cuadro(i, placa_, vineta, not args.sin_grano)).save(TR / f"cuadro_{float(tt):05.2f}.jpg",
                                                                              quality=90)
            print("cuadro", tt, flush=True)
        return
    musica = os.environ["MUSICA"]
    sal = Path(args.salida) if args.salida else RAIZ / "salida" / f"capas-{musica}.mp4"
    audio = Path(args.audio) if args.audio else RAIZ / "salida" / f"heras-base-{musica}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(audio), "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy",
                            "-shortest", "-movflags", "+faststart", str(sal)], stdin=subprocess.PIPE)
    # cada cuadro es independiente: varios procesos (36 GB de RAM: ~400 MB por proceso), el orden lo mantiene imap
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(args.procesos, initializer=_iniciar,
                                      initargs=(args.sin_vineta, args.sin_grano)) as pool:
        for i, buf in enumerate(pool.imap(_uno, range(N), chunksize=2)):
            enc.stdin.write(buf)
            if i % 60 == 0:
                print(f"  {i / FPS:5.1f} s", flush=True)
    enc.stdin.close(); enc.wait()
    print("listo", sal)


def turno():
    """Relanza este script dentro del turnero del kit (analizar-edicion/kit/turno.sh: 2 renders pesados a la vez en
    toda la Mac). Si ya esta adentro de un lugar o con SIN_TURNO=1, sigue directo (10/10/26)."""
    k = Path.home() / ".claude/skills/analizar-edicion/kit/turno.sh"
    lugar = os.environ.get("TURNO_LUGAR")
    if (lugar and Path(lugar).is_dir()) or os.environ.get("SIN_TURNO") or not k.exists():
        return
    sys.stdout.flush()
    os.execvp("zsh", ["zsh", str(k), sys.executable, *sys.argv])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paso", choices=["datos", "remotion", "video"])
    ap.add_argument("--cuadros", default=None, help="solo estos segundos, como jpg en capas/")
    ap.add_argument("--audio", default=None, help="de donde sale el audio (por defecto salida/heras-base-<MUSICA>.mp4)")
    ap.add_argument("--salida", default=None)
    ap.add_argument("--sin-vineta", action="store_true")
    ap.add_argument("--sin-grano", action="store_true")
    ap.add_argument("--capas", default="detras,frente,grano,vineta", help="remotion: cuales renderizar")
    # 6 por defecto (10/10/26): con 16 (cpu_count - 2, ~400 MB cada uno) eran ~6,4 GB y toda la CPU; ver turno() abajo
    ap.add_argument("--procesos", type=int, default=min(6, max(1, (os.cpu_count() or 2) - 2)))
    args = ap.parse_args()
    if args.paso == "remotion" or (args.paso == "video" and not args.cuadros):
        turno()   # lo pesado espera lugar en el turnero (10/10/26)
    {"datos": lambda: paso_datos(), "remotion": lambda: paso_remotion(args.capas.split(",")), "video": lambda: paso_video(args)}[args.paso]()


if __name__ == "__main__":
    main()
