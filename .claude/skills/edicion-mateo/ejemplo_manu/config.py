"""EJEMPLO (Manu v4, 08/10/26: así quedaría su config.py con la skill; la música v3/v4 se registró antes por ruta de archivo).
Datos de ESTE video (estilo Mateo). Lo escribe nuevo.py en <proyecto>/trabajo/config.py; se edita a mano.
Rutas relativas = relativas a trabajo/. Lo derivado (fps en texto, nombres de salida, rutas absolutas) está en comun.py."""

CLIENTE = "Manu"            # va en los nombres: "AAAA-MM-DD <CLIENTE> <TEMA> estilo Mateo vN <cambio>.mp4"
TEMA = "La guerra del arte"
FECHA = "2026-10-08"                # fecha de la entrega (AAAA-MM-DD); cambiarla al entregar otro día
VERSION = "v4"                   # subir en cada entrega (v2, v3...)
CAMBIO = "cortes"                   # qué cambió en esta versión (va al final del nombre; vacío en la v1)

CRUDO = "../crudo/2. La guerra del arte.MP4"                # video de cámara (vertical nativo 1080x1920)
VOZ = "voz.m4a"                    # audio aparte (enlace voz.m4a) o el mismo crudo si no hay audio aparte
DESFASE = 6.6445              # s: tiempo de VOZ = tiempo de cámara + DESFASE (nuevo.py lo mide por correlación; 0 si VOZ = CRUDO)
FPS_NUM, FPS_DEN = 30000, 1001   # cuadros por segundo del crudo (30000/1001 = 29,97)
W, H = 1080, 1920

# b-roll del cliente (imágenes "f:n", "v:n:x", "c:n:x" del plan; n = fila de _indice.csv, columnas Carpeta, Archivo,
# Duración (s)). None si el video va solo con fotos de Pinterest ("p:ruta").
BROLL_RAIZ = '/Volumes/KINGSTON/Entrevista/B-Roll Manu'
BROLL_INDICE = "_indice.csv"

# música (id del catálogo de ~/Claude-bases/musica-sin-copyright, elegida con `musica.py elegir`); desde qué segundo
MUSICA = "mixkit-classical-vibes-2-682"
MUSICA_DESDE = 8.0
