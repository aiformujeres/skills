#!/usr/bin/env python3
"""Cámara estilo Mitxel Gonzalez (De4FxgKubnm), 31/10/26. Sale de camara.py de Matt D'Avella (mismo mapa de cuadros
que la voz: tmp/piezas.json) con estos cambios:
- Salida 1080x810 a 30 cps: el 4:3 de la charla que Remotion pone centrado en el 1080x1920.
- Plano fijo: UNA escala para todo el video (sin zoom ni punch-ins). La escala hace que la cara mida lo mismo que la
  de Mitxel en De4F (Haar: 30,4 % del alto del 4:3) y cada pieza se corre para que el centro de la cara quede donde el
  de Mitxel (x 47,6 %, y 28,7 % del 4:3). Como la cara del crudo es más grande, la escala es < 1: el crudo vertical no
  llena el ancho y los costados quedan negros, tapados por la viñeta (en De4F el 66 % del cuadro ya es casi negro).
- Cuadros por TIEMPO real (pts del crudo, tmp/pts_crudo.txt), no por índice x 29,97: el crudo va a 30 cps con
  algunos cuadros de 35 ms y el índice se corría hasta 0,11 s (3 cuadros de desfase con la voz).
- Cuadros repetidos del crudo (kit crudo.py: 237, 2,6 %; 3 caen en las piezas, 6749-6751): se reemplazan por la
  mezcla del cuadro real anterior y el siguiente (interpolado), así no se ve el congelado.
- Color De4F: fondo oscurecido con la máscara de persona de Vision (recorte_lote del kit, local), foco elíptico en la
  cara, negros aplastados, saturación baja y tono neutro-frío, grano fino. Medido con medir_color.py (ver ESTADO.md).
Generalizado para la skill edicion-mitxel (02/11/26): lee el crudo de plan.json (o tmp/crudo_sdr.mov si era HDR) y
necesita lo que deja crudo.py: tmp/caras.json, tmp/pts_crudo.txt y tmp/repetidos.json (más tmp/piezas.json de corte.py).
uso: ~/.local/share/demucs-venv/bin/python camara.py <proyecto> [--prueba t1,t2,...]   (--prueba: esos tiempos a png)"""
import json, shutil, subprocess, sys
from pathlib import Path
import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan as PL  # noqa: E402

PROY = PL.proyecto()
PLN = PL.cargar(PROY)
TMP = PROY / "tmp"
CRUDO = PL.crudo_video(PLN)
for _f in ("piezas.json", "caras.json", "pts_crudo.txt"):
    if not (TMP / _f).exists():
        sys.exit(f"falta tmp/{_f}: correr corte.py y crudo.py antes")
_hdr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                       "-of", "csv=p=0", str(CRUDO)], capture_output=True, text=True).stdout.strip()
if _hdr in ("arib-std-b67", "smpte2084"):
    sys.exit(f"el crudo es HDR ({_hdr}) y no está tmp/crudo_sdr.mov: correr crudo.py antes")
_tam = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation",
                       "-of", "json", str(CRUDO)], capture_output=True, text=True).stdout
_d = json.loads(_tam)["streams"][0]
_rot = abs(int(float(next((sd.get("rotation", 0) for sd in _d.get("side_data_list", []) if "rotation" in sd), 0))))
_wh = (_d["height"], _d["width"]) if _rot in (90, 270) else (_d["width"], _d["height"])
ESCALAR = _wh != (1080, 1920)  # crudo que no es 1080x1920 (4K, etc.): se lleva a 1080x1920 al decodificar
SEG = Path.home() / ".claude/skills/analizar-edicion/kit/recorte_lote"
FPS = 30
CW, CH = 1080, 1920            # crudo vertical (rotación aplicada)
W, H = 1080, 810               # el 4:3 de De4F
CARA_X, CARA_Y, CARA_H = 0.476 * W, 0.287 * H, 0.304 * H     # Mitxel en De4F (Haar, mediana de 13 cuadros del set)
SX, SY = 540, 960              # tamaño para la segmentación

# ---- color (afinado contra De4F con medir_color.py: luma 22,8 · p5 4,9 · p95 80 · sat 80 · R-B +3,7 · 66 % < 16)
FONDO = 0.13                   # cuánto queda del fondo (pared crema) fuera de la máscara de persona
FOCO_RX, FOCO_RY = 0.40, 0.62  # semiejes del foco elíptico (fracción de W y de H), centrado un poco bajo la cara
FOCO_MIN = 0.10                # luz que queda en las esquinas del foco
EXPO = 2.55                    # ganancia general antes de la curva
TOPE = 0.50                    # hombro suave: las altas no pasan de ~TOPE (De4F: p95 80/255, cara apagada)
GAMMA = 1.35                   # >1 oscurece medios
SAT = 1.00                     # saturación
FRIO = (1.035, 1.0, 0.955)     # B, G, R
PISO = (8.5, 6.5, 5.0)         # negro levantado (BGR /255): De4F p5 4,9, negros lechosos; el h264 baja ~2 los negros
GRANO = 2.2 / 255
import os
for _k, _v in json.loads(os.environ.get("CAMARA_PARAMS", "{}")).items():   # para afinar sin editar
    globals()[_k] = tuple(_v) if isinstance(_v, list) else _v

piezas = json.loads((TMP / "piezas.json").read_text())
caras = json.loads((TMP / "caras.json").read_text())
caras = [c for c in caras if c.get("h")] or sys.exit("caras.json sin ninguna cara detectada")
repetidos = set(json.loads((TMP / "repetidos.json").read_text())) if (TMP / "repetidos.json").exists() else set()
pts = np.sort(np.loadtxt(TMP / "pts_crudo.txt"))
tot = piezas[-1][0] + piezas[-1][2] - piezas[-1][1]
N = round(tot * FPS)
ZOOM = CARA_H / float(np.median([c["h"] for c in caras if c["h"]]))
reales = np.array([k for k in range(len(pts)) if k not in repetidos])


def pieza_de(t):
    return max(range(len(piezas)), key=lambda i: piezas[i][0] if piezas[i][0] <= t + 1e-9 else -1)


def ventana(tc):
    """origen (x0, y0) en el crudo para que la cara del tramo quede en CARA_X, CARA_Y"""
    cs = [c for c in caras if c["desde"] <= tc + 1e-6]
    c = cs[-1] if cs else caras[0]
    return c["cx"] - CARA_X / ZOOM, c["cy"] - CARA_Y / ZOOM


mapa = []                      # por cuadro de salida: (k del crudo, tc)
for n in range(N):
    t = n / FPS
    lp, a, b = piezas[pieza_de(t)]
    tc = a + (t - lp)
    k = int(np.argmin(np.abs(pts - tc)))
    mapa.append((k, tc))

prueba = None
if "--prueba" in sys.argv:
    prueba = {round(float(s) * FPS): s for s in sys.argv[sys.argv.index("--prueba") + 1].split(",")}
usar = [n for n in range(N) if prueba is None or n in prueba]


def fuentes(k):
    """cuadros reales y pesos que arman el cuadro k (si k es repetido, mezcla del real anterior y el siguiente)"""
    if k not in repetidos:
        return [(k, 1.0)]
    i = int(np.searchsorted(reales, k))
    kp, kn = int(reales[i - 1]), int(reales[i])
    w = (k - kp) / (kn - kp)
    return [(kp, 1 - w), (kn, w)]


nec = sorted({kk for n in usar for kk, _ in fuentes(mapa[n][0])})
K0, K1 = nec[0], nec[-1]


def decodificar(w, h):
    """cuadros del crudo desde K0, a w x h, BGR; rinde (k, img)"""
    vf = f"scale={w}:{h}:flags=bicubic,format=bgr24" if (w, h) != (CW, CH) or ESCALAR else "format=bgr24"
    if prueba is not None:     # pocos cuadros sueltos: uno por uno con -ss (no decodificar todo el tramo)
        for k in nec:
            b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{pts[k] - 0.005:.4f}", "-i", str(CRUDO), "-vf", vf,
                                "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
            yield k, np.frombuffer(b, np.uint8).reshape(h, w, 3)
        return
    ss = pts[K0] - 0.005
    dec = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{ss:.4f}", "-i", str(CRUDO), "-vf",
                            vf,
                            "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    tam, k = w * h * 3, K0
    pend = set(nec)
    while pend and k <= K1:
        b = dec.stdout.read(tam)
        if len(b) < tam:
            break
        if k in pend:
            pend.discard(k)
            yield k, np.frombuffer(b, np.uint8).reshape(h, w, 3)
        k += 1
    dec.stdout.close(); dec.terminate()
    if pend:
        sys.exit(f"faltaron {len(pend)} cuadros del crudo")


# ---- 1) máscaras de persona (Vision, local)
seg_in, seg_out = TMP / "seg_in", TMP / "seg_out"
hechas = {int(p.stem) for p in seg_out.glob("*.png")} if seg_out.exists() else set()
falta = [k for k in nec if k not in hechas]
if falta:
    shutil.rmtree(seg_in, ignore_errors=True); seg_in.mkdir(parents=True)
    seg_out.mkdir(exist_ok=True)
    fs = set(falta)
    for k, img in decodificar(SX, SY):
        if k in fs:
            cv2.imwrite(str(seg_in / f"{k:05d}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
    subprocess.run([str(SEG), str(seg_in), str(seg_out), "equilibrado"], check=True, capture_output=True)
    shutil.rmtree(seg_in, ignore_errors=True)
    print(f"máscaras: {len(falta)}")

# ---- 2) planillas fijas del cuadro de salida
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
fx, fy = CARA_X, CARA_Y + 0.12 * H
r2 = ((xx - fx) / (FOCO_RX * W)) ** 2 + ((yy - fy) / (FOCO_RY * H)) ** 2
FOCO = (FOCO_MIN + (1 - FOCO_MIN) * np.exp(-r2 * 1.1))[..., None]
FRIO_V = np.array(FRIO, np.float32)
PISO_V = np.array(PISO, np.float32) / 255
_bordes = {}
rng = np.random.default_rng(31)


def matriz(tc):
    x0, y0 = ventana(tc)
    return np.float32([[ZOOM, 0, -x0 * ZOOM], [0, ZOOM, -y0 * ZOOM]])


def grado(img, masc, M):
    """img: crudo BGR uint8 1080x1920; masc: persona 0-1 float del tamaño del crudo"""
    im = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA if ZOOM < 1 else cv2.INTER_LANCZOS4,
                        borderMode=cv2.BORDER_CONSTANT, borderValue=0).astype(np.float32) / 255
    m = cv2.warpAffine(masc, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    clave = tuple(np.round(M.ravel(), 2))
    if clave not in _bordes:
        b = cv2.warpAffine(np.ones((CH, CW), np.float32), M, (W, H), flags=cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_CONSTANT, borderValue=0)
        _bordes[clave] = cv2.GaussianBlur(b, (0, 0), 28)[..., None]   # el canto del crudo se funde en el negro
    luz = (FONDO + (1 - FONDO) * m)[..., None] * FOCO * _bordes[clave] * EXPO
    y = im * luz
    y = TOPE * (1 - np.exp(-y / TOPE))                            # hombro: comprime las altas
    if GAMMA != 1.0:
        y = (y / TOPE) ** GAMMA * TOPE
    lum = (y @ np.array([0.114, 0.587, 0.299], np.float32))[..., None]
    y = lum + (y - lum) * SAT
    y = y * FRIO_V
    y = PISO_V + y * (1 - PISO_V)
    y = y + rng.normal(0, GRANO, (H, W, 1)).astype(np.float32) * (0.5 + 0.5 * np.sqrt(np.clip(y.mean(-1, keepdims=True) * 4, 0, 1)))
    return (np.clip(y, 0, 1) * 255 + 0.5).astype(np.uint8)


def mascara(k):
    g = cv2.imread(str(seg_out / f"{k:05d}.png"), cv2.IMREAD_GRAYSCALE)
    g = cv2.erode(g, np.ones((7, 7), np.uint8))                    # sin halo: la pared crema no entra en el borde
    g = cv2.resize(g, (CW, CH), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    return cv2.GaussianBlur(g, (0, 0), 3)


# ---- 3) render
out = TMP / "camara.mp4"
enc = None
if prueba is None:
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "h264_videotoolbox", "-q:v", "90",
                            "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                            "-g", "30", str(out)], stdin=subprocess.PIPE)
cache = {}                     # cuadros del crudo que todavía hacen falta
quien = {}                     # k real -> salidas que lo usan
for n in usar:
    for kk, _ in fuentes(mapa[n][0]):
        quien.setdefault(kk, set()).add(n)
sig = 0                        # próximo índice de `usar` a emitir
esc = 0
for k, img in decodificar(CW, CH):
    cache[k] = (img, mascara(k))
    while sig < len(usar):
        n = usar[sig]
        fs = fuentes(mapa[n][0])
        if not all(kk in cache for kk, _ in fs):
            break
        if len(fs) == 1:
            im, ma = cache[fs[0][0]]
        else:
            im = sum(cache[kk][0].astype(np.float32) * w for kk, w in fs).astype(np.uint8)
            ma = sum(cache[kk][1] * w for kk, w in fs)
        fr = grado(im, ma, matriz(mapa[n][1]))
        if enc:
            enc.stdin.write(fr.tobytes())
        else:
            cv2.imwrite(str(TMP / f"prueba_{prueba[n]}.png"), fr)
        esc += 1
        for kk, _ in fs:
            quien[kk].discard(n)
            if not quien[kk]:
                cache.pop(kk, None)
        sig += 1
if enc:
    enc.stdin.close(); enc.wait()
    print(f"camara.mp4: {esc} de {N} cuadros ({tot:.3f} s), zoom {ZOOM:.3f}")
    if esc < N:
        sys.exit("Faltaron cuadros")
else:
    print(f"pruebas: {esc}, zoom {ZOOM:.3f}")
