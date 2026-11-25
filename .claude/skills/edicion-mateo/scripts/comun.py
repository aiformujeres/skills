"""Lo derivado de config.py (no se edita). Lo importan todos los scripts de trabajo/."""
from pathlib import Path

import config as C

AQUI = Path(__file__).resolve().parent          # <proyecto>/trabajo
PROYECTO = AQUI.parent                          # <proyecto>: crudo/ trabajo/ control/ salida/ premiere/


def _ruta(p):
    p = Path(p).expanduser()
    return p if p.is_absolute() else AQUI / p


CRUDO = _ruta(C.CRUDO)
VOZ = _ruta(C.VOZ)
DESFASE = float(C.DESFASE)
FPS = C.FPS_NUM / C.FPS_DEN
FPS_STR = f"{C.FPS_NUM}/{C.FPS_DEN}"
W, H = C.W, C.H
BROLL_RAIZ = Path(C.BROLL_RAIZ).expanduser() if C.BROLL_RAIZ else None
BROLL_INDICE = BROLL_RAIZ / C.BROLL_INDICE if BROLL_RAIZ else None
MUSICA, MUSICA_DESDE = C.MUSICA, float(C.MUSICA_DESDE)
TMP = AQUI / "tmp"
TMP.mkdir(exist_ok=True)

BASE = f"{C.FECHA} {C.CLIENTE} {C.TEMA}"                                   # "2026-10-08 Manu La guerra del arte"
VIDEO = f"{BASE} estilo Mateo {C.VERSION}" + (f" {C.CAMBIO}" if C.CAMBIO else "")
SALIDA = PROYECTO / "salida" / f"{VIDEO}.mp4"                              # mezcla.py
LIVIANO = PROYECTO / "salida" / f"{VIDEO} liviano.mp4"                     # liviano.sh
PREMIERE = PROYECTO / "premiere"
PAQUETE = PREMIERE / f"{BASE} {C.VERSION} - paquete Premiere"             # armar_xml.py / completar_paquete.py
SECUENCIA = f"{BASE} {C.VERSION}"                                          # nombre del .xml / .srt y de la secuencia


def rate_xml():
    """<rate> de FCP7: 29,97 -> timebase 30 ntsc TRUE; 25 -> 25 FALSE."""
    ntsc = C.FPS_DEN == 1001
    base = round(C.FPS_NUM / 1000) if ntsc else round(FPS)
    return f"<rate><timebase>{base}</timebase><ntsc>{'TRUE' if ntsc else 'FALSE'}</ntsc></rate>", base
