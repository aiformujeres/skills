"""Plan de ESTE video (estilo Gabriel Álvarez). Lo copia nuevo.py a trabajo/plan.py; se edita a mano.
Lo leen render.py, generar_ia.py y procesar_ia.py. Índices de palabras = tmp/palabras_g.txt (sale de pausas.py).
Modelo lleno: ~/.claude/skills/edicion-gabriel-alvarez/ejemplo_leandro/plan.py.
Cualquier constante de estilo de render.py (CHICA, CLAVE, BRILLO_*, DEG_*, MOV...) se puede pisar acá con el mismo nombre."""

# ---------- armado ----------
LINEA = 830                # costura de la pantalla partida (Gabriel 800-850 de 1920)
VENTANA_Y = 330            # abajo se ve el crudo desde esta fila (que el pelo quede ~70 px bajo la línea)
CENTRO_MORAL = 1190        # centro del subtítulo en la moral: sobre el pecho, sin tapar manos ni micrófono
DESTELLO_PALABRA = 0       # índice de la PRIMERA palabra de la moral (el destello cae en el corte justo antes; ~70 %)
ZOOM_MORAL = {}            # {pieza: escala} en la moral, p. ej. {28: 1.04} (cambiar solo en cambio de toma)

# ---------- imágenes de arriba (una cada ~2,3 s, corte seco) ----------
# Personaje fijo de TODAS las imágenes (la persona del video), en inglés: reemplaza {EL} en frases.tsv.
PERSONAJE = "a slim young man in his twenties with short dark wavy hair, wearing a plain black t-shirt"
CARPETA_IMAGENES = "imagenes_ia/listas"   # <id>.png (procesar_ia.py) o "archivo": ruta en el item
# Un item por imagen, en orden; la 1ª entra en 0. Claves:
#   id        nombre del archivo en CARPETA_IMAGENES (procesar_ia.py lo escribe como <id>.png)
#   palabra   índice de palabra donde entra (cae en el corte de pieza de hasta 0,35 s antes); o "pieza": n
#   n         fila de imagenes_ia/frases.tsv que la genera; semilla = la elegida (crudas/<n>_s<semilla>.png)
#   recorte   {"fx", "fy", "zoom"} para procesar_ia.py (zoom 1,06 saca marcas o letras de una esquina)
#   foco      (fx, fy) 0-1: qué parte queda si la imagen no es 1080x830 (render.py)
IMAGENES = [
    {"id": "ia01", "palabra": 0, "n": 1, "semilla": 11},
]

# Opcional, video arriba (variante DX5): {id: [((cx, cy, zoom) inicio, (cx, cy, zoom) fin), ...]} una toma por tramo.
TOMAS = {}

# ---------- subtítulos ----------
# (primera, última, clave) en índices de palabras; 3-7 palabras, cortar en la puntuación; la clave va 1,9x.
# Seguidos (cada bloque empieza donde terminó el anterior +1) para que no queden palabras sin subtítulo.
BLOQUES = [
    (0, 3, 3),
]

# ---------- crudo ----------
# Máscaras fijas para objetos del fondo (cámara quieta), en px del crudo 1080x1920:
# {"caja": (x0, y0, x1, y1), "izq": (xa, xb), "der": (xc, xd), "suave": 12} (izq/der = columnas de pared de referencia)
TAPAR = []
# Color (se suma al de render.py): bal, sat, negro, blanco, gamma, s, vineta, vineta_desde. NO oscurecer: cara ~85-90.
COLOR = {}
