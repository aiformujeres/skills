"""Lo derivado de config.py (no se edita). Lo importan todos los scripts de trabajo/ (y los de edicion-mateo que se
reusan: transcribir.py, cortar.py, auditar/oido.py: por eso tiene los mismos nombres que el comun.py de Mateo)."""
from pathlib import Path

import config as C

AQUI = Path(__file__).resolve().parent          # <proyecto>/trabajo
PROYECTO = AQUI.parent                          # <proyecto>: crudo/ trabajo/ control/ salida/


def _ruta(p):
    p = Path(p).expanduser()
    return p if p.is_absolute() else AQUI / p


CRUDO = _ruta(C.CRUDO)
VOZ = _ruta(C.VOZ)
DESFASE = float(C.DESFASE)
FPS = C.FPS_NUM / C.FPS_DEN
FPS_STR = f"{C.FPS_NUM}/{C.FPS_DEN}"
W, H = C.W, C.H
HDR = getattr(C, "HDR", False)                  # crudo HLG/PQ del iPhone -> pasar a SDR con VideoToolbox
ROTACION = getattr(C, "ROTACION", 0)            # rotación del crudo (con VideoToolbox no endereza solo)
VEL = float(getattr(C, "VEL", 1.0))
MUSICA, MUSICA_DESDE = C.MUSICA, float(C.MUSICA_DESDE)
TMP = AQUI / "tmp"
TMP.mkdir(exist_ok=True)
CONTROL = PROYECTO / "control" / C.VERSION      # hojas, medidas y Groq de esta versión

BASE = f"{C.FECHA} {C.CLIENTE} {C.TEMA}"
VIDEO = f"{BASE} estilo Gabriel {C.VERSION}" + (f" {C.CAMBIO}" if C.CAMBIO else "")
SALIDA = PROYECTO / "salida" / f"{VIDEO}.mp4"                              # mezcla.py
CELULAR = PROYECTO / "salida" / f"{VIDEO} celular.mp4"                     # celular.sh (< 30 MB, para mandar)
LIVIANO = CELULAR                                                          # nombre de Mateo (lo usan sus scripts)

# archivos del corte (pausas.py)
PIEZAS = TMP / "piezas_g.json"          # [inicio en la línea SIN acelerar, desde, hasta] en tiempo de cámara
PIEZAS_FINAL = TMP / "piezas_final.json"  # [inicio en el video final (acelerado), desde, hasta]: para chequear_cortes.py
PALABRAS = TMP / "palabras_g.json"      # [{i, w, t, f}] tiempos FINALES (ya acelerados); índice = posición en la lista
VOZ_CORTADA = TMP / "voz_g.wav"         # voz cortada, sin pausas largas, con atempo VEL (48 kHz)
VIDEO_RENDER = TMP / "video.mp4"        # render.py (sin audio)
VIDEO_PRUEBA = TMP / "video_prueba.mp4"  # render.py <desde> <hasta>
