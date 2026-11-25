"""Datos de ESTE video (estilo Gabriel Álvarez). Lo escribe nuevo.py en <proyecto>/trabajo/config.py; se edita a mano.
Rutas relativas = relativas a trabajo/. Lo derivado (nombres de salida, rutas absolutas) está en comun.py.
Lo de estilo (línea, imágenes, subtítulos, color, destello) está en plan.py."""

CLIENTE = "{CLIENTE}"            # va en los nombres: "AAAA-MM-DD <CLIENTE> <TEMA> estilo Gabriel vN <cambio>.mp4"
TEMA = "{TEMA}"
FECHA = "{FECHA}"                # fecha de la entrega (AAAA-MM-DD); cambiarla al entregar otro día
VERSION = "v1"                   # subir en cada entrega (v2, v3...)
CAMBIO = ""                      # qué cambió en esta versión (va al final del nombre)

CRUDO = "{CRUDO}"                # video de cámara (vertical 1080x1920; si es otro tamaño el render lo escala)
VOZ = "{VOZ}"                    # audio aparte (voz.m4a) o el mismo crudo
DESFASE = {DESFASE}              # s: tiempo de VOZ = tiempo de cámara + DESFASE (0 si VOZ = CRUDO)
FPS_NUM, FPS_DEN = {FPS_NUM}, {FPS_DEN}
W, H = 1080, 1920
HDR = {HDR}                      # True si el crudo es HLG (arib-std-b67) o PQ (smpte2084): el render lo pasa a SDR
ROTACION = {ROTACION}            # rotación del crudo (ffprobe); solo se usa con HDR (VideoToolbox no endereza solo)

VEL = 1.08                       # velocidad de la voz (atempo; Gabriel 4,15 pal/s). 1,05-1,08 sin que suene apurado

# música (id del catálogo de ~/Claude-bases/musica-sin-copyright): piano o ambiente sin batería ni voces.
# MUSICA_DESDE: que el bajón de la música caiga en el destello (`mezcla.py --sugerir` lo busca).
MUSICA = "{MUSICA}"
MUSICA_DESDE = {MUSICA_DESDE}
