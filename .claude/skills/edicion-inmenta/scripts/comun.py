"""Lo común a los scripts de edicion-inmenta. Antes de cada script: source "$T/config.sh" (lo escribe mapa.py) y las
variables quedan en el entorno: T (carpeta del video), N (cuadros), NH (alto del crudo a 1080 de ancho), GIRO, CRUDO,
MAPA y, después del paso de la IA, CORTES_IA (primer cuadro de cada tramo después del primero) y MESA."""
import json, os, sys
from pathlib import Path

E = os.environ.get
if not E("T"):
    sys.exit('Falta la carpeta del video: correr antes  source "<T>/config.sh"')
T = Path(E("T")).resolve()
N, NH, GIRO, CRUDO = int(E("N")), int(E("NH", "1620")), E("GIRO", ""), E("CRUDO", "")
MAPA = Path(E("MAPA", str(T / "trabajo/mapa_cuadros.json")))
FPS, W, H = 30, 1080, 1920
# la persona va al 60 % centrada y SUBIR px arriba del borde de abajo (igual en tramos.py y persona_real.py)
S, SUBIR = 0.6, int(E("SUBIR", "420"))
RW, RH = int(W * S), int(NH * S)
OX, OY = (W - RW) // 2, H - RH - SUBIR
INI = [0] + [int(x) for x in E("CORTES_IA", "").split(",") if x]
TRAMOS = {chr(65 + i): (a, b) for i, (a, b) in enumerate(zip(INI, INI[1:] + [N]))}   # A: (0, 336), B: (336, 642)
PUBLIC = T / "remotion/public"

def mapa():
    return json.load(open(MAPA))
