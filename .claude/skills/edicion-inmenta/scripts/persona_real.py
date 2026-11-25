"""v4: Persona real sobre la oficina de la IA. La IA solo pone el fondo y la luz; cara, boca, manos y gestos son los del crudo.

Por qué: FLUX 3 Video Edit redibujó la cara cuadro por cuadro (9 % más chica y 11 px más arriba que la real) y devuelve
24 cps. La apertura de la boca de la IA contra la real da correlación 0,2 (tramo A) y -0,43 (tramo B): no sigue la voz.

1. Fondo limpio por tramo (ia/fondo_A.png, fondo_B.png): mediana de los cuadros de la IA donde no está la persona de la
   IA; lo que tapa siempre se rellena desde los bordes (empuje por escalas, sin vetas).
2. Fondo de cada cuadro = cuadro de la IA con su persona borrada (fondo limpio) dentro del rectángulo del crudo; en los
   bordes del crudo y afuera (hombros que completó la IA, brazo del micrófono) queda la IA.
3. Luz: una ganancia por color en luz lineal por tramo (balance de blancos y exposición), medida en la piel de las
   mejillas, frente y nariz de la IA contra la del crudo, con las altas luces redondeadas. Toma el tono cálido y claro de
   la oficina sin tocar rasgos ni boca, deja la remera negra y no titila. (Descartado: la ganancia punto por punto deja
   manchas porque copia la cara de la IA y no solo su luz; la curva por canal quema la frente y tiñe la remera.)
4. Persona real encima con su máscara de Vision; el borde toma el color de adentro (sin halo del cuarto oscuro). Las manos
   son las de la IA: el crudo corta los brazos a los costados y afuera la IA los completó en otro lugar (en 272 de 642
   cuadros la mano real tocaba el borde y quedaba partida). Las manos reales salen (la remera se completa detrás) y las
   de la IA, que siguen el mismo gesto en el mismo momento, van encima.
5. Abajo, la remera real se funde con la de la IA en los últimos 25 px del crudo (negro con negro) y debajo queda la IA:
   su remera, el micrófono entero y la mesa. (Descartado: subir la mesa para tapar el corte deja la base del micrófono,
   que la IA dibujó delante de la mesa, flotando o borrada a manchas.)

Salida: remotion/public/ia4/NNNN.jpg (cuadro completo) y remotion/public/persona4/NNNN.webp (el mismo cuadro con el alfa
de Persona y sus manos, para el texto detrás de la cabeza).
En la skill: source "$T/config.sh" && python persona_real.py fondo | curvas | curvas6 | 60,200 (cuadros sueltos) | todo
Sin variables hace la v8 aprobada (todas las de abajo encendidas, carpetas de preparar.sh).

v5 (02/10/26, contra el parpadeo), con variables de entorno; sin ellas hace lo mismo que la v4:
  IA, MAS, MAS_IA, CARAS_IA, OUT, CAPA, FONDO: carpetas y archivos (la v5 usa ia30, mascaras_t, mascaras3_30t,
    caras_ia30.json, ia5, persona5 y fondo5).
  MIC_DURO=1: el micrófono real opaco. En la v4 su alfa promediaba 0,82: dejaba ver el micrófono de la IA y el borde le
    pintaba encima el color de la remera, distinto en cada cuadro.
  REMERA_SUAVE=1: la ganancia de la remera se decide sobre la imagen suavizada (no píxel por píxel: el ruido del crudo
    la hacía saltar entre la de la piel y la de la remera, un salpicado que titilaba) y la caja de la cara que marca dónde
    empieza la remera se suaviza en el tiempo (mediana de 7 cuadros sin cruzar cortes).
  V6=1 (02/10/26, que no se note el recorte):
    - anillo: donde la persona de la IA asoma por fuera de Persona (la cabeza de la IA está 11 px más arriba) va la pared
      limpia aunque sea relleno; antes asomaba el borde del pelo de la IA y dibujaba una línea alrededor del pelo;
    - luz de relleno en la cara: la diferencia entre un lado y otro de la cara (luz de costado de su cuarto) se baja al
      30 % (solo la cara: la sombra bajo la mandíbula queda) con una ganancia de baja frecuencia medida en la piel sin boca ni ojos (no toca rasgos ni boca);
    - borde: la luz de la pared entra unos píxeles en el contorno y una sombra de contacto muy suave en la pared;
    - costuras: la remera real toma el color de la de la IA (ganancia por mediana, ia/curva6_A/B.npy), el fundido a los
      costados del crudo pasa de 28 a 70 px y ahí solo queda lo oscuro del crudo (sin pedazos de mano cortados en recto);
    - nitidez: Persona apenas suavizado (0,5 px) para parecerse a la oficina, que es un agrandado.
    python persona_real.py curvas6  (antes de todo, con V6=1)
  MANOS_T=1: las manos de la IA se promedian con el cuadro de antes y el de después (cada vecino pesa según cuánto se
    parece la imagen) y la zona de las manos reales que se borran es la de los tres cuadros juntos (sin cruzar cortes).
  v7 (03/10/26): NAT y CARAS_NAT eligen los cuadros del crudo (la v7 usa nat7, sin cuadros repetidos, y caras_nat7.json).
  GRADE7=1: la luz de inmenta sobre la salida sRGB, solo en el brillo (luma 601, el color no cambia): fondo
    Y' = 0,95 Y^2,0 y Persona (alfa de la capa, con las manos de la IA) Y' = 0,97 Y^1,15. Cara clara, fondo a media luz.
  MANOS_FLUJO=1 (v8, 03/10/26): las manos de la IA (color y forma) se promedian con 2 cuadros a cada lado llevados antes a
    este cuadro con flujo óptico: el dibujo de la IA deja de temblar y, como los vecinos están alineados, el gesto rápido no
    deja fantasmas. Cada vecino pesa según la distancia en el tiempo y cuánto se parece después de alinearlo.
    IA_MANOS=ia30b: las manos salen de la IA a 30 cps sin mezclas dobles (interpolar.py con SIN_FANTASMAS=1)."""
import json, os, sys
from pathlib import Path
import cv2, numpy as np

AQ = Path(os.environ["T"]) if os.environ.get("T") else Path(__file__).resolve().parent.parent   # carpeta del video
E = os.environ.get
# en la skill, sin variables hace la v8 aprobada (03/10/26); las carpetas son las de preparar.sh
NAT, MAS = AQ / "remotion/public" / E("NAT", "nat"), AQ / "trabajo" / E("MAS", "mascaras_t")
IA, MAS_IA = AQ / "remotion/public" / E("IA", "ia30"), AQ / "trabajo" / E("MAS_IA", "mascaras_ia_t")
OUT, CAPA = AQ / "remotion/public" / E("OUT", "cuadros"), AQ / "remotion/public" / E("CAPA", "persona")
FONDO = E("FONDO", "fondo")
SI = lambda k: E(k, "1") == "1"
MIC_DURO, MANOS_T, REMERA_SUAVE = SI("MIC_DURO"), SI("MANOS_T"), SI("REMERA_SUAVE")
V6, GRADE7, MANOS_FLUJO = SI("V6"), SI("GRADE7"), SI("MANOS_FLUJO")
W, H = 1080, 1920
# el crudo nativo (1080 x NH; el 06: 1080x1620) va al 60 % centrado y SUBIR px arriba del borde de abajo, igual que en
# tramos.py (el 06: x 216-864, y 528-1500)
S, NH, SUBIR = 0.6, int(E("NH", "1620")), int(E("SUBIR", "420"))
RW, RH = int(1080 * S), int(NH * S)
OX, OY = (1080 - RW) // 2, 1920 - RH - SUBIR
# tramos de la IA: CORTES_IA = primer cuadro de cada tramo después del primero (el 06: "336"); N = cuadros del video
N = int(E("N", "642"))
_ini = [0] + [int(x) for x in E("CORTES_IA", "336").split(",") if x]
TRAMOS = {chr(65 + i): range(a, b) for i, (a, b) in enumerate(zip(_ini, _ini[1:] + [N]))}
# borde de arriba de la mesa que dibujó la IA en cada tramo (y en px de salida; el 06: 1540,1588)
MESA = dict(zip(TRAMOS, [int(x) for x in E("MESA", "1540,1588").split(",")]))
_mic = AQ / "ia/mic_fijo.png"            # micrófono y brazo fijos (instancias.swift menos la silueta); sin micrófono, vacío
MIC = (cv2.imread(str(_mic), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255 if _mic.exists()
       else np.zeros((NH, 1080), np.float32))
MIC = cv2.dilate(MIC, np.ones((7, 7), np.uint8))  # el micrófono entero, con las piezas que Vision deja afuera
if MIC_DURO:
    MIC = cv2.GaussianBlur(np.clip((MIC - 0.25) / 0.25, 0, 1), (0, 0), 0.7)
CN = json.load(open(AQ / "trabajo" / E("CARAS_NAT", "caras_nat.json"))); CI = json.load(open(AQ / "trabajo" / E("CARAS_IA", "caras_ia.json")))
CORTES = set(json.load(open(E("MAPA", str(AQ / "trabajo/mapa_cuadros.json"))))["cortes"])   # cortes del crudo (salida)
BORDE = 28                                     # px de fundido contra la IA a los costados del crudo

def lin(im):                                   # sRGB 8 bits -> lineal
    c = im.astype(np.float32) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def srgb(c):
    c = np.clip(c, 0, 1)
    return (np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055) * 255 + 0.5).astype(np.uint8)

def leer(p, gris=False):
    return cv2.imread(str(p), cv2.IMREAD_GRAYSCALE if gris else cv2.IMREAD_COLOR)

def rellenar(img, valido):
    """Rellena lo no válido empujando el color de los bordes a escalas crecientes (sin las vetas de inpaint)."""
    out = img.astype(np.float32).copy(); hecho = valido.astype(np.float32)
    for s in (2, 4, 8, 16, 32, 64, 128):
        num = cv2.GaussianBlur(img.astype(np.float32) * valido[..., None], (0, 0), s)
        den = cv2.GaussianBlur(valido.astype(np.float32), (0, 0), s)
        ok = (den > 0.02) & (hecho < 0.5)
        out[ok] = num[ok] / den[ok, None]; hecho[ok] = 1
    return out

def rampa_marco(borde_lados, borde_abajo, dentro=0):
    """1 adentro del rectángulo del crudo (achicado 'dentro' px), 0 afuera, con rampas a los costados y abajo."""
    xs = np.arange(W); ys = np.arange(H)
    x = np.clip((np.minimum(xs - OX, OX + RW - 1 - xs) - dentro) / borde_lados, 0, 1)
    y = np.clip((OY + RH - 1 - ys - dentro) / borde_abajo, 0, 1); y[:OY] = 0
    return (x[None, :] * y[:, None]).astype(np.float32)
MARCO = rampa_marco(BORDE, 25)                 # alfa del crudo: se funde con la IA a los costados y abajo
MARCO_FONDO = rampa_marco(BORDE, 25, BORDE)    # fondo limpio solo adentro: en la franja del fundido queda la IA
BORDE6 = 70
MARCO6 = rampa_marco(BORDE6, 25)
BANDAS6 = 1 - rampa_marco(BORDE6 + 20, 1)      # franjas de los costados del crudo (1 cerca del borde)

def alfa_real(n):
    """Máscara de Vision del crudo (endurecida como en tramos.py, más el micrófono fijo) en coordenadas de salida."""
    a = leer(MAS / f"{n + 1:04d}.png", True).astype(np.float32) / 255
    a = np.maximum(np.clip((a - 0.2) / 0.65, 0, 1), MIC)
    a = cv2.GaussianBlur(cv2.resize(a, (RW, RH), interpolation=cv2.INTER_AREA), (0, 0), 0.8)
    o = np.zeros((H, W), np.float32); o[OY:OY + RH, OX:OX + RW] = a
    return o

# ---------- 1. fondo limpio ----------
def fondo(nombre):
    rango = list(TRAMOS[nombre])[::3]
    out = np.zeros((H, W, 3), np.float32); hueco = np.zeros((H, W), bool)
    for y0 in range(0, H, 240):
        tira = []
        for n in rango:
            im = leer(IA / f"{n + 1:04d}.jpg")[y0:y0 + 240].astype(np.float32)
            m = leer(MAS_IA / f"{n + 1:04d}.png", True)[y0:y0 + 240]
            m = cv2.dilate((m > 40).astype(np.uint8), np.ones((25, 25), np.uint8))
            im[m > 0] = np.nan
            tira.append(im)
        with np.errstate(all="ignore"):
            med = np.nanmedian(np.stack(tira), axis=0)
        h = np.isnan(med[..., 0]); hueco[y0:y0 + 240] = h
        out[y0:y0 + 240] = np.nan_to_num(med)
    out = rellenar(out, ~hueco)
    cv2.imwrite(str(AQ / f"ia/{FONDO}_{nombre}.png"), np.clip(out, 0, 255).astype(np.uint8))
    cv2.imwrite(str(AQ / f"ia/{FONDO}_{nombre}_visto.png"), (~hueco).astype(np.uint8) * 255)
    print("fondo", nombre, "hueco", round(hueco.mean() * 100, 1), "%")

def piel_ycc(img):
    ycc = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
    return (ycc[..., 1] >= 135) & (ycc[..., 1] <= 180) & (ycc[..., 2] >= 80) & (ycc[..., 2] <= 135) & (ycc[..., 0] > 40)

def manchas(m, area, caja, rellenar_huecos=False):
    """Componentes de piel con más de 'area' px que no son la cara ni el cuello (caja = cara en las mismas coordenadas)."""
    x, y, w, h = caja
    n, lab, st, cen = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    out = np.zeros(m.shape, np.uint8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] <= area: continue
        comp = lab == i
        if comp[int(y + 0.2 * h):int(y + 0.8 * h), int(x + 0.2 * w):int(x + 0.8 * w)].any(): continue   # la cara
        cx, cy = cen[i]
        if x + 0.05 * w < cx < x + 0.95 * w and y + 0.8 * h < cy < y + 1.9 * h: continue                 # el cuello
        if cy < y + 1.15 * h: continue                                                                   # las orejas
        if rellenar_huecos:   # solo los huecos chicos (sombras de la palma); los grandes son pared entre dedos y brazo
            c = comp.astype(np.uint8); out[comp] = 1
            cs, jer = cv2.findContours(c, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
            for j, cc in enumerate(cs):
                if jer[0][j][3] >= 0 and cv2.contourArea(cc) < 900:
                    cv2.drawContours(out, [cc], -1, 1, -1)
        else:
            out[comp] = 1
    return out

MIC_OUT = np.zeros((H, W), np.float32)
MIC_OUT[OY:OY + RH, OX:OX + RW] = cv2.resize(cv2.dilate(MIC, np.ones((9, 9), np.uint8)), (RW, RH), interpolation=cv2.INTER_AREA)

def manos_reales(n, nat_full):
    """Manos del crudo (piel que no es la cara ni el cuello) en coordenadas de salida. El margen (pulsera, borde movido)
    no se mete en el micrófono."""
    k = f"{n + 1:04d}"
    m = piel_ycc(nat_full) & (leer(MAS / f"{k}.png", True) > 100)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = manchas(m, 400, CN.get(k, [0, 0, 1, 1])).astype(np.float32)
    d = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    o = np.zeros((H, W), np.float32)
    o[OY:OY + RH, OX:OX + RW] = cv2.resize(d, (RW, RH), interpolation=cv2.INTER_AREA)
    e = np.zeros((H, W), np.float32)
    e[OY:OY + RH, OX:OX + RW] = cv2.resize(cv2.dilate(m, np.ones((5, 5), np.uint8)), (RW, RH), interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(np.maximum(o * (1 - MIC_OUT), e), (0, 0), 2)

def manos_ia(n, ia):
    """Manos y antebrazos de la IA: lo que Vision marca como su persona y no es la remera negra (L* > 30; la remera está en
    7-15 y hasta la palma en sombra pasa de 40), sin la cara, el cuello ni el micrófono. Borde suave por L* y por la
    máscara de Vision; solo se rellenan los huecos chicos."""
    k = f"{n + 1:04d}"
    per = leer(MAS_IA / f"{k}.png", True).astype(np.float32) / 255
    L = cv2.cvtColor(ia, cv2.COLOR_BGR2LAB)[..., 0].astype(np.float32) * 100 / 255
    claro = np.clip((L - 24) / 10, 0, 1)
    mic = (MIC_OUT > 0.5) & ~piel_ycc(ia)
    m = (per > 0.5) & (claro > 0.5) & ~mic
    m[MESA[tramo_de(n)]:] = False
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = manchas(m, 300, CI.get(k, [0, 0, 1, 1]), rellenar_huecos=True)
    zona = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(np.float32)
    a = zona * np.maximum(claro, m) * per
    return cv2.GaussianBlur(a, (0, 0), 0.8)

MEMO = {}
def _memo(clave, f):
    if clave not in MEMO:
        if len(MEMO) > 24: MEMO.clear()
        MEMO[clave] = f()
    return MEMO[clave]

def vecinos(n):
    """El cuadro de antes y el de después del mismo tramo, sin cruzar un corte del crudo."""
    v = [n]
    if n - 1 >= 0 and tramo_de(n - 1) == tramo_de(n) and n not in CORTES: v.append(n - 1)
    if n + 1 < N and tramo_de(n + 1) == tramo_de(n) and (n + 1) not in CORTES: v.append(n + 1)
    return v

def manos_ia_t(n):
    """Manos de la IA promediadas con los vecinos; cada vecino pesa según cuánto se parece la imagen en ese punto."""
    def uno(k):
        ia = leer(IA / f"{k + 1:04d}.jpg")
        return manos_ia(k, ia), cv2.GaussianBlur(cv2.cvtColor(ia, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.5)
    m0, g0 = _memo(("mi", n), lambda: uno(n))
    num, den = m0.copy(), np.ones_like(m0)
    for k in vecinos(n)[1:]:
        m, g = _memo(("mi", k), lambda: uno(k))
        w = 0.46 * np.exp(-((g - g0) / 8.0) ** 2)
        num += w * m; den += w
    return num / den

DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
GX, GY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
PESO_T = {1: 0.8, 2: 0.4}
IA_MANOS = AQ / "remotion/public" / E("IA_MANOS", "ia30b")   # v8: ia30b, la IA a 30 cps sin manos dobles

def vecinos2(n):
    """Hasta 2 cuadros a cada lado del mismo tramo, sin cruzar un corte del crudo: [(k, distancia)]."""
    v = []
    for paso in (-1, 1):
        k = n
        for d in (1, 2):
            sig = k + paso
            if not (0 <= sig < N) or tramo_de(sig) != tramo_de(n) or (paso > 0 and sig in CORTES) or (paso < 0 and k in CORTES): break
            k = sig; v.append((k, d))
    return v

def manos_ia_f(n):
    """(alfa, color lineal) de las manos de la IA promediados con los vecinos alineados por flujo óptico."""
    def uno(k):
        ia = leer(IA_MANOS / f"{k + 1:04d}.jpg")
        return manos_ia(k, ia), lin(ia), cv2.GaussianBlur(cv2.cvtColor(ia, cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.5)
    m0, c0, g0 = _memo(("mf", n), lambda: uno(n))
    zona = cv2.dilate((m0 > 0.02).astype(np.uint8), np.ones((61, 61), np.uint8)) > 0
    if not zona.any(): return m0, c0
    num_m, num_c, den = m0.copy(), c0 * 1.0, np.ones_like(m0)
    p0 = cv2.resize(g0, (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.uint8)
    for k, d in vecinos2(n):
        m, c, g = _memo(("mf", k), lambda k=k: uno(k))
        f = DIS.calc(p0, cv2.resize(g, (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.uint8), None)
        f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LINEAR) * 2
        mx, my = GX + f[..., 0], GY + f[..., 1]
        mw = cv2.remap(m, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        cw = cv2.remap(c, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        gw = cv2.remap(g, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        w = PESO_T[d] * np.exp(-(cv2.GaussianBlur(np.abs(gw - g0), (0, 0), 2) / 10.0) ** 2) * zona
        num_m += w * mw; num_c += w[..., None] * cw; den += w
    return num_m / den, num_c / den[..., None]

def manos_reales_t(n):
    """Zona de las manos reales que se borran: la de este cuadro y la de sus vecinos juntas (no aparece y desaparece)."""
    return np.maximum.reduce([_memo(("mr", k), lambda k=k: manos_reales(k, leer(NAT / f"{k + 1:04d}.jpg"))) for k in vecinos(n)])

# ---------- 3. luz ----------
def piel(caja):
    """Mejillas, frente y nariz (sin ojos, cejas ni boca): donde medir el color de la piel."""
    x, y, w, h = caja
    m = np.zeros((H, W), bool)
    for (x0, x1, y0, y1) in ((0.18, 0.42, 0.52, 0.70), (0.58, 0.82, 0.52, 0.70), (0.30, 0.70, 0.10, 0.26), (0.42, 0.58, 0.50, 0.66)):
        m[int(y + y0 * h):int(y + y1 * h), int(x + x0 * w):int(x + x1 * w)] = True
    return m

def curvas(nombre):
    """Ganancia por canal en luz lineal (balance de blancos y exposición) = mediana de la piel de la IA / la del crudo,
    sobre 1 de cada 4 cuadros del tramo. Multiplicar en lineal deja los negros negros y no cambia los tonos. Aparte, la
    de la remera (la real es gris oscura y la de la IA azul marino: se notaba donde se juntan, a los costados)."""
    vr, vi, rr, ri = [], [], [], []
    Y = np.float32([0.0722, 0.7152, 0.2126])
    for n in list(TRAMOS[nombre])[::4]:
        k = f"{n + 1:04d}"
        if k not in CN or k not in CI: continue
        x, y, w, h = CN[k]
        real = np.zeros((H, W, 3), np.uint8)
        real[OY:OY + RH, OX:OX + RW] = cv2.resize(leer(NAT / f"{k}.jpg"), (RW, RH), interpolation=cv2.INTER_AREA)
        ia = leer(IA / f"{k}.jpg")
        vr.append(lin(real[piel((OX + S * x, OY + S * y, S * w, S * h))])); vi.append(lin(ia[piel(CI[k])]))
        # la remera: debajo del cuello, oscura, adentro de cada persona
        lr, li = lin(real), lin(ia)
        zr = np.zeros((H, W), bool); zr[int(OY + S * (y + 1.6 * h)):OY + RH - 50, OX + 44:OX + RW - 44] = True
        zi = np.zeros((H, W), bool); zi[int(CI[k][1] + 1.6 * CI[k][3]):MESA[nombre] - 30, OX + 44:OX + RW - 44] = True
        rr.append(lr[zr & (alfa_real(n) > 0.9) & (lr @ Y < 0.03)])
        ri.append(li[zi & (leer(MAS_IA / f"{k}.png", True) > 230) & (li @ Y < 0.03)])
    g = np.median(np.concatenate(vi), 0) / np.median(np.concatenate(vr), 0)
    gr = np.median(np.concatenate(ri), 0) / np.median(np.concatenate(rr), 0)
    np.save(AQ / f"ia/curva_{nombre}.npy", np.stack([g, gr]).astype(np.float32))
    print("ganancia", nombre, "piel B G R", np.round(g, 2), "remera", np.round(gr, 2))

def hombro(x):
    """Las altas luces se redondean desde 0,75 en vez de quemarse."""
    return np.where(x < 0.75, x, 0.75 + 0.25 * (1 - np.exp(-(x - 0.75) / 0.25)))

LUTS = {}
def curva_de(n):
    t = tramo_de(n)
    if t not in LUTS:
        g, gr = np.load(AQ / f"ia/curva_{t}.npy")
        if V6 and (AQ / f"ia/curva6_{t}.npy").exists():
            gr = np.load(AQ / f"ia/curva6_{t}.npy")[1]
        LUTS[t] = (g, gr)
    return LUTS[t]

def curvas6(nombre):
    """Ganancia de la remera por mediana de toda la remera (no solo lo más oscuro): la real termina con el color de la
    de la IA en la costura. Se mide sobre la persona ya con la ganancia de piel de la v4."""
    Y = np.float32([0.0722, 0.7152, 0.2126]); rr, ri = [], []
    for n in list(TRAMOS[nombre])[::4]:
        k = f"{n + 1:04d}"
        if k not in CN or k not in CI: continue
        x, y, w, h = CN[k]
        real = np.zeros((H, W, 3), np.uint8)
        real[OY:OY + RH, OX:OX + RW] = cv2.resize(leer(NAT / f"{k}.jpg"), (RW, RH), interpolation=cv2.INTER_AREA)
        ia = leer(IA / f"{k}.jpg"); lr, li = lin(real), lin(ia)
        zr = np.zeros((H, W), bool); zr[int(OY + S * (y + 1.7 * h)):OY + RH - 60, OX + 40:OX + RW - 40] = True
        zr &= (alfa_real(n) > 0.95) & (lr @ Y < 0.05) & (alfa_mic() < 0.1) & ~piel_ycc(real)
        xi, yi, wi, hi = CI[k]
        zi = np.zeros((H, W), bool); zi[int(yi + 1.7 * hi):MESA[nombre] - 30, OX + 40:OX + RW - 40] = True
        zi &= (leer(MAS_IA / f"{k}.png", True) > 230) & (li @ Y < 0.08) & ~piel_ycc(ia) & (alfa_mic() < 0.1)
        rr.append(lr[zr]); ri.append(li[zi])
    g, _ = np.load(AQ / f"ia/curva_{nombre}.npy")
    gr = np.median(np.concatenate(ri), 0) / np.median(np.concatenate(rr), 0)
    np.save(AQ / f"ia/curva6_{nombre}.npy", np.stack([g, gr]).astype(np.float32))
    print("remera v6", nombre, "B G R", np.round(gr, 2))

# ---------- 2 y 4. cuadro ----------
FONDOS = {}
def tramo_de(n):
    return next(t for t, r in TRAMOS.items() if n in r)

def fondo_de(n):
    """(fondo limpio lineal, confianza): el relleno solo vale cerca de lo que la IA mostró de verdad (a menos de 30 px);
    más adentro del cuerpo es un gris inventado y conviene el cuadro de la IA, que ahí tiene su remera."""
    t = tramo_de(n)
    if t not in FONDOS:
        visto = leer(AQ / f"ia/{FONDO}_{t}_visto.png", True) > 0
        d = cv2.distanceTransform((~visto).astype(np.uint8), cv2.DIST_L2, 5)
        FONDOS[t] = (lin(leer(AQ / f"ia/{FONDO}_{t}.png")), np.clip(1 - d / 30, 0, 1).astype(np.float32))
    return FONDOS[t]

def componer(n):
    nat_full = leer(NAT / f"{n + 1:04d}.jpg"); ia = leer(IA / f"{n + 1:04d}.jpg")
    real = np.zeros((H, W, 3), np.uint8); real[OY:OY + RH, OX:OX + RW] = cv2.resize(nat_full, (RW, RH), interpolation=cv2.INTER_AREA)
    lr = lin(real); g, gr = curva_de(n)
    # la remera (oscuro, debajo del cuello) toma su propia ganancia; la cara y el pelo, la de la piel
    x, y, w, h = (caja_suave(n) if REMERA_SUAVE else CN.get(f"{n + 1:04d}", [0, 0, 1, 1]))
    t = np.clip((np.arange(H) - (OY + S * (y + 1.3 * h))) / 60, 0, 1).astype(np.float32)[:, None, None]
    lum = lr @ np.float32([0.0722, 0.7152, 0.2126])
    if REMERA_SUAVE: lum = cv2.GaussianBlur(lum, (0, 0), 5)
    d = np.clip((0.06 - lum) / 0.04, 0, 1)[..., None]
    persona = hombro(lr * (g + (gr - g) * t * d))
    ia_lin, a_real = lin(ia), alfa_real(n)
    if V6:
        tramo_actual[0] = tramo_de(n)
        persona = relleno(persona, real, a_real, caja_suave(n))
        persona = cv2.GaussianBlur(persona, (0, 0), 0.5)
    # las manos reales salen: donde estaban sobre la remera, la remera se completa; donde estaban sobre la pared, se ve el fondo
    mr = manos_reales_t(n) if MANOS_T else manos_reales(n, nat_full)
    if V6:   # además de la piel: todo lo claro del crudo debajo del mentón que no es el cuello ni el micrófono
        mr = np.maximum(mr, np.maximum.reduce([_memo(("cl", k), lambda k=k: claros(k)) for k in vecinos(n)]))
    torso = ((a_real > 0.5) & (mr < 0.5)).astype(np.uint8)
    cerrado = cv2.morphologyEx(torso, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (91, 91))).astype(np.float32)
    # detrás de la mano hay remera solo si la IA también tiene cuerpo ahí (si no, es pared)
    cuerpo_ia = cv2.dilate((leer(MAS_IA / f"{n + 1:04d}.png", True) > 128).astype(np.uint8), np.ones((15, 15), np.uint8))
    cerrado *= cuerpo_ia
    valido = (a_real > 0.9) & (mr < 0.05)
    if V6:   # debajo del escote el hueco de la mano se rellena solo con remera (no con el borde movido de la mano);
             # arriba, como antes (cuello y alrededores)
        escote = int(OY + S * (caja_suave(n)[1] + 1.45 * caja_suave(n)[3]))
        oscuro = (persona @ np.float32([0.0722, 0.7152, 0.2126])) < 0.06
        oscuro[:escote] = True
        valido &= oscuro
    if (mr > 0).any():
        chico = rellenar(cv2.resize(persona, (W // 4, H // 4), interpolation=cv2.INTER_AREA),
                         cv2.resize(valido.astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_AREA) > 0.99)
        persona = np.where((mr > 0)[..., None], cv2.resize(chico, (W, H), interpolation=cv2.INTER_LINEAR), persona)
    a_real = a_real * (1 - mr) + cv2.GaussianBlur(cerrado, (0, 0), 2) * mr
    # borde: el color de adentro empujado hacia afuera (el pelo no arrastra el azul oscuro del cuarto)
    dentro = (a_real > 0.97).astype(np.float32)
    if MIC_DURO:   # el micrófono conserva su color: no toma el del borde
        dentro = np.maximum(dentro, (alfa_mic() > 0.5).astype(np.float32))
    emp = cv2.GaussianBlur(persona * dentro[..., None], (0, 0), 3) / np.maximum(cv2.GaussianBlur(dentro, (0, 0), 3), 1e-3)[..., None]
    persona = np.where((dentro > 0)[..., None], persona, emp)
    if V6:
        persona = costura(n, persona, a_real, ia_lin)
    a = np.clip(a_real, 0, 1) * (MARCO6 if V6 else MARCO)
    # fondo: la IA con su persona borrada adentro del rectángulo del crudo
    m_ia = leer(MAS_IA / f"{n + 1:04d}.png", True).astype(np.float32) / 255
    limpio, conf = fondo_de(n)
    if V6:   # pegado a la cabeza de Persona va la pared limpia aunque sea relleno: no asoma la cabeza de la IA (en el
             # cuerpo no: ahí abajo tiene que quedar la remera de la IA, que sigue a los costados del crudo)
        cerca = cv2.GaussianBlur(cv2.dilate((a > 0.5).astype(np.uint8), np.ones((51, 51), np.uint8)).astype(np.float32), (0, 0), 6)
        cx, cy, cw, ch = caja_suave(n)
        menton = OY + S * (cy + 1.05 * ch)
        cerca *= np.clip((menton - np.arange(H)) / 40, 0, 1).astype(np.float32)[:, None]
        conf = np.maximum(conf, cerca)
    w = cv2.GaussianBlur(cv2.dilate((m_ia > 0.15).astype(np.float32), np.ones((31, 31), np.uint8)), (0, 0), 6) * MARCO_FONDO * conf
    base = ia_lin * (1 - w[..., None]) + limpio * w[..., None]
    if V6:   # sombra de contacto muy suave en la pared (la luz de la oficina es de frente y difusa)
        sombra = cv2.GaussianBlur(cv2.dilate((a > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 26)
        sombra = np.roll(sombra, 10, axis=0) * (1 - a)
        base = base * (1 - 0.04 * sombra[..., None])   # la de la IA medía 1-2 %: con 10 % se veía un halo oscuro
    out = base * (1 - a[..., None]) + persona * a[..., None]
    if V6:   # la luz de la pared entra en el contorno (adentro, unos píxeles)
        envuelve = np.clip(a * cv2.GaussianBlur(1 - a, (0, 0), 3) * 2.2, 0, 1) * 0.15   # más se ve como brillo en la remera
        luz = cv2.GaussianBlur(base, (0, 0), 6)
        out = out * (1 - envuelve[..., None]) + luz * envuelve[..., None]
    # manos de la IA encima: siguen el gesto real y continúan los brazos que la IA completó afuera del crudo
    if MANOS_FLUJO:
        mi, ci = manos_ia_f(n)
    else:
        mi, ci = (manos_ia_t(n) if MANOS_T else manos_ia(n, ia)), ia_lin
    out = out * (1 - mi[..., None]) + ci * mi[..., None]
    capa = np.maximum(a, mi)
    if GRADE7:
        luz = capa
        if MANOS_FLUJO:   # v8: donde se borró la mano real y queda a la vista la remera de la IA, la luz es la de Persona
                          # (con la del fondo, Y^2,0, quedaba un hueco negro alrededor de las manos en los gestos rápidos)
            hueco = cv2.GaussianBlur(mr * np.clip((m_ia - 0.3) / 0.4, 0, 1), (0, 0), 4)
            luz = np.maximum(capa, hueco)
        return grade7(srgb(out), luz), capa
    return srgb(out), capa

def grade7(img, capa):
    x = img.astype(np.float32); Y = np.maximum(x @ np.float32([0.114, 0.587, 0.299]), 1e-3)[..., None]
    def g(ga, k): return np.clip(x * (255 * k * (Y / 255) ** ga) / Y, 0, 255)
    a = capa[..., None]
    return (g(2.0, 0.95) * (1 - a) + g(1.15, 0.97) * a + 0.5).astype(np.uint8)

def caja_suave(n):
    """Caja de la cara del crudo: mediana de los 7 cuadros alrededor (3 y 3) sin cruzar un corte."""
    ks = [n]
    for paso in (-1, 1):
        k = n
        for _ in range(3):
            sig = k + paso
            if not (0 <= sig < N) or (paso > 0 and sig in CORTES) or (paso < 0 and k in CORTES): break
            k = sig; ks.append(k)
    v = [CN[f"{k + 1:04d}"] for k in ks if f"{k + 1:04d}" in CN]
    return np.median(np.array(v, np.float64), 0) if v else [0, 0, 1, 1]

tramo_actual = ["A"]
def tono_piel_ia(t):
    """Color (cromaticidad en lineal) de la piel de la cara que dibujó la IA en el tramo: el tono de la oficina."""
    if ("tono", t) not in FONDOS:
        cs = []
        for n in list(TRAMOS[t])[::10]:
            k = f"{n + 1:04d}"
            if k not in CI: continue
            ia = leer(IA / f"{k}.jpg"); li = lin(ia); Yi = li @ np.float32([0.0722, 0.7152, 0.2126])
            m = piel(CI[k]) & piel_ycc(ia) & (Yi > 0.05)
            cs.append(li[m] / np.maximum(Yi[m][:, None], 1e-4))
        FONDOS[("tono", t)] = np.median(np.concatenate(cs), 0).astype(np.float32)
    return FONDOS[("tono", t)]

def relleno(persona, real, a_real, caja):
    """Luz de relleno: baja al 35 % la diferencia de luz de baja frecuencia en la cabeza y el cuello. La sombra se mide
    solo en la piel (normalizada, sin pelo ni barba) y se extiende; la ganancia es suave y no cambia los rasgos."""
    x, y, w, h = OX + S * caja[0], OY + S * caja[1], S * caja[2], S * caja[3]
    Y = persona @ np.float32([0.0722, 0.7152, 0.2126])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    elip = np.clip(1 - (((xx - (x + w / 2)) / (w * 0.72)) ** 2 + ((yy - (y + h * 0.52)) / (h * 0.78)) ** 2), 0, 1)
    region = cv2.GaussianBlur((elip > 0).astype(np.float32), (0, 0), 0.08 * w) * np.clip(a_real, 0, 1)
    piel = (piel_ycc(real) & (a_real > 0.9) & (elip > 0)).astype(np.float32)
    # sin boca ni ojos: si la sombra se midiera ahí, el relleno subiría y bajaría al abrir la boca o parpadear
    piel[int(y + 0.58 * h):int(y + 0.98 * h), int(x + 0.18 * w):int(x + 0.82 * w)] = 0
    piel[int(y + 0.22 * h):int(y + 0.50 * h), int(x + 0.05 * w):int(x + 0.95 * w)] = 0
    if piel.sum() < 2000: return persona
    sg = 0.11 * w
    logY = np.log(Y + 1e-3)
    num = cv2.GaussianBlur(logY * piel, (0, 0), sg); den = cv2.GaussianBlur(piel, (0, 0), sg)
    lejos = cv2.GaussianBlur(logY * piel, (0, 0), sg * 3) / np.maximum(cv2.GaussianBlur(piel, (0, 0), sg * 3), 1e-4)
    peso = np.clip(den / 0.2, 0, 1)
    logS = peso * num / np.maximum(den, 1e-4) + (1 - peso) * lejos
    nucleo = (elip > 0.3) & (piel > 0)
    m = float(np.median(logS[nucleo])) if nucleo.sum() > 500 else float(np.median(logS[piel > 0]))
    objetivo = m + 0.30 * (logS - m)
    gan = np.exp(np.clip(objetivo - logS, np.log(0.75), np.log(3.0)))
    G = 1 + (gan - 1) * region
    # lo que se aclara toma el color de la piel iluminada (las sombras del crudo traen el azul del cuarto: verdoso)
    cr = persona / np.maximum(Y[..., None], 1e-4)
    ref = tono_piel_ia(tramo_actual[0])
    k = (np.clip((G - 1) / 0.8, 0, 1) * 0.8)[..., None]
    cr = cr + (ref[None, None, :] - cr) * k
    return hombro((Y * G)[..., None] * cr)

def claros(n):
    """Pedazos claros del crudo debajo del mentón (manos que la piel no detecta: movidas, cortadas por el borde)."""
    k = f"{n + 1:04d}"
    nat = leer(NAT / f"{k}.jpg")
    real = np.zeros((H, W, 3), np.uint8); real[OY:OY + RH, OX:OX + RW] = cv2.resize(nat, (RW, RH), interpolation=cv2.INTER_AREA)
    Y = cv2.GaussianBlur(lin(real) @ np.float32([0.0722, 0.7152, 0.2126]), (0, 0), 1.5)
    x, y, w, h = caja_suave(n)
    X, Yc, Wc, Hc = OX + S * x, OY + S * y, S * w, S * h
    m = (Y > 0.05) & (alfa_real(n) > 0.3) & (alfa_mic() < 0.3)
    m[:int(Yc + 1.1 * Hc)] = False
    m[:int(Yc + 1.45 * Hc), max(0, int(X - 0.1 * Wc)):int(X + 1.1 * Wc)] = False      # el cuello y el escote
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25))).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), 2)

def costura(n, persona, a_real, ia_lin):
    """Color de la remera real igualado al de la IA cerca de los costados del crudo: el cociente de colores de baja
    frecuencia (remera IA / remera real) se aplica entero en la costura y se apaga hacia el centro (a 220 px)."""
    Yv = np.float32([0.0722, 0.7152, 0.2126])
    x, y, w, h = caja_suave(n)
    menton = int(OY + S * (y + 1.2 * h))
    yr = persona @ Yv; yi = ia_lin @ Yv
    m_ia = leer(MAS_IA / f"{n + 1:04d}.png", True) > 200
    rr = ((a_real > 0.9) & (yr < 0.10) & (alfa_mic() < 0.1)).astype(np.float32); rr[:menton] = 0
    ri = (m_ia & (yi < 0.25) & ~piel_ycc(srgb(ia_lin)) & (alfa_mic() < 0.1)).astype(np.float32); ri[:menton] = 0
    sg = 40
    def media(img, m):
        num = cv2.GaussianBlur(img * m[..., None], (0, 0), sg); den = cv2.GaussianBlur(m, (0, 0), sg)
        return num / np.maximum(den[..., None], 1e-4), den
    mr_, dr = media(persona, rr); mi_, di = media(ia_lin, ri)
    ok = np.clip(np.minimum(dr, di) / 0.15, 0, 1)
    ratio = np.clip(mi_ / np.maximum(mr_, 1e-4), 0.5, 3.0)
    xs = np.arange(W, dtype=np.float32)
    cerca = np.clip(1 - np.minimum(np.abs(xs - OX), np.abs(xs - (OX + RW))) / 220, 0, 1)[None, :]
    peso = ok * cerca * np.clip((0.12 - yr) / 0.05, 0, 1)      # solo lo oscuro (remera), no piel ni micrófono
    peso[:menton] = 0
    return persona * (1 + (ratio - 1) * peso[..., None])

def alfa_mic():
    if "mic" not in FONDOS:
        o = np.zeros((H, W), np.float32); o[OY:OY + RH, OX:OX + RW] = cv2.resize(MIC, (RW, RH), interpolation=cv2.INTER_AREA)
        FONDOS["mic"] = o
    return FONDOS["mic"]

def todo(lista, procesos=1):
    OUT.mkdir(exist_ok=True); CAPA.mkdir(exist_ok=True)
    if procesos > 1:
        from multiprocessing import Pool
        orden = sorted(lista)   # tramos seguidos por proceso: así cada uno reusa las manos de sus vecinos
        partes = [list(x) for x in np.array_split(orden, procesos)]
        with Pool(procesos) as p:
            p.map(todo, partes)
        return
    for n in sorted(lista):
        img, a = componer(n)
        cv2.imwrite(str(OUT / f"{n + 1:04d}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
        rgba = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA); rgba[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
        cv2.imwrite(str(CAPA / f"{n + 1:04d}.webp"), rgba, [cv2.IMWRITE_WEBP_QUALITY, 88])
        if n % 50 == 0: print("cuadro", n, flush=True)
    return len(lista)

if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "todo"
    if arg == "fondo":
        for t in TRAMOS: fondo(t)
    elif arg == "curvas":
        for t in TRAMOS: curvas(t)
    elif arg == "curvas6":
        for t in TRAMOS: curvas6(t)
    elif arg == "todo":
        todo(set(range(N)), 4)
    else:
        todo({int(x) for x in arg.split(",")})
