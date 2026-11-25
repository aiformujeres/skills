# Lo que comparten caras.py, base.py, datos.py, mezcla.py y revisar.py: el plan del video, las piezas del motor de Heras
# y qué cámara se ve en cada tramo. Todo se corre con la carpeta del video como directorio actual.
import json, os, subprocess, importlib.util

FPS = 60


def cargar_plan(carpeta='.'):
    """plan.py del video: <carpeta>/plan.py o, en proyectos viejos (v3), <carpeta>/scripts/plan.py."""
    for p in ('plan.py', 'scripts/plan.py'):
        f = os.path.join(carpeta, p)
        if os.path.exists(f):
            spec = importlib.util.spec_from_file_location('plan_video', f)
            m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
            return m
    raise SystemExit(f'falta plan.py en {os.path.abspath(carpeta)} (copiar scripts/plan_ejemplo.py)')


PLAN = cargar_plan()
TOMAS, CAMS = PLAN.TOMAS, PLAN.CAMS
CAMARAS = [c for c in CAMS if c != 'charla']      # 'charla' es solo respaldo: no se usa a propósito (juez v3: destello)


def piezas(carpeta='.'):
    return json.load(open(os.path.join(carpeta, 'trabajo/heras/tmp/piezas.json')))  # [t_video, ini_crudo, fin_crudo]


def duracion(pz):
    return pz[-1][0] + pz[-1][2] - pz[-1][1]


def cam_de(t):
    for a, b, q in TOMAS:
        if a - 0.01 <= t < b - 0.01: return q  # tolerancia: el cuadro redondeado cae antes del inicio (error v3: toma salteada)
    return TOMAS[-1][2]


def _dur_fuente(src):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src]))


COBERTURA = getattr(PLAN, 'COBERTURA', None)
if COBERTURA is None:  # qué tramo del crudo cubre cada celular: desde el desfase hasta el final del clip (-0,1 s)
    COBERTURA = {c: (CAMS[c][1], CAMS[c][1] + _dur_fuente(CAMS[c][0]) - 0.1) for c in CAMARAS}


def cam_que_cubre(crudo, pref):
    """Debajo de una imagen no hay toma de cámara: sigue el celular que grabó ese momento del crudo."""
    if pref in CAMS: return pref
    for c in CAMARAS:
        a, b = COBERTURA[c]
        if a <= crudo <= b: return c
    return 'charla'


def tramos(pz, fps=FPS):
    """Cada pieza del corte partida por las tomas -> [k0, k1, cámara, crudo en k0] (k en cuadros del video)."""
    N = round(duracion(pz) * fps)
    out = []
    for tv, ini, fin in pz:
        k0, k1 = round(tv * fps), round((tv + fin - ini) * fps)
        cortes = sorted({k0, k1} | {round(a * fps) for a, b, q in TOMAS if k0 < round(a * fps) < k1})
        for x0, x1 in zip(cortes, cortes[1:]):
            cr = ini + (x0 - k0) / fps
            out.append([x0, x1, cam_que_cubre(cr, cam_de(x0 / fps + 1e-3)), cr])
    out[-1][1] = N
    return out
