#!/usr/bin/env python3
"""Plan de ESTE video en estilo Mateo (lo leen render.py, imagenes.py y armar_xml.py). Uno real: ejemplo_manu/plan.py.

JUEGOS: (frase, forma, [(palabra que la dispara, lugar, imagen)]). Las frases, en orden, tienen que dar EXACTAMENTE el
texto de tmp/palabras_linea.json (render.py lo comprueba palabra por palabra, sin puntuación ni mayúsculas).
La primera imagen entra con la frase; las demás en el bloque de subtítulo de su palabra; al empezar la frase siguiente
se va todo en un cuadro. Formas (nunca dos iguales seguidas): clip + costados, par, clip + abajo, racimo, chica, trío,
solo clip, chica + abajo, cuatro, una (sobre el cuerpo), ráfaga, vacío (frases personales y remates, 0,5-2,6 s).
Imagen: "p:ruta" foto local relativa a trabajo/ (Pinterest, ~80 %) · "f:n" foto del b-roll · "v:n:x" cuadro del video n
al x (0-1) de su duración · "c:n:x" clip de 8 s que se mueve desde x (n = fila de _indice.csv del b-roll, config.py).
Lugares: clip (detrás de la cabeza), A / C / B / D (cascada: izquierda desde el mentón, derecha más abajo, centro la más
baja, cuarta), izq / der (costados), cuerpo, chica (arriba al costado), r0-r2 (racimo arriba), rafaga (lista de imágenes
que entran de a una cada 3 cuadros). Arriba (clip, chica, r0-r2) va DETRÁS de la persona (necesita tmp/mascaras)."""

JUEGOS = [
    ("Primera frase del video tal cual se dice.", "clip + abajo",
     [("Primera", "clip", "c:1:0.2"), ("del", "A", "p:pinterest/00-tema/a/foto1.jpg")]),
    ("Frase personal.", "vacío", []),
]

# videos del b-roll grabados de costado: n -> transpose de ffmpeg (2 = 90° antihorario, 1 = horario)
GIRAR = {}

# lugares base (x0, y0, x1, y1) en 1080x1920; las frases impares van espejadas y todo se corre ±20 px.
# Medidos para Manu (sentado, primer plano medio, gorra desde y ~380, mentón ~y 900): AJUSTAR a dónde cae la cabeza
# y el mentón de esta persona (clip arriba sin pasar la frente; fotos de abajo desde el mentón; subtítulo bajo el mentón).
LUGARES = {
    "clip": (90, 110, 990, 616),        # 900x506 detrás de la cabeza
    "A": (50, 965, 470, 1445),          # 420x480, izquierda desde el mentón
    "C": (650, 1075, 1010, 1475),       # 360x400, derecha, más abajo
    "B": (330, 1215, 720, 1665),        # 390x450, centro, la más baja
    "D": (110, 1300, 450, 1690),        # 340x390, cuarta
    "izq": (40, 985, 370, 1385),        # costados
    "der": (725, 1045, 1040, 1445),
    "cuerpo": (300, 1010, 780, 1570),   # una sola, mediana, sobre el pecho
    "chica": (700, 170, 990, 500),      # arriba al costado de la cabeza
    "r0": (70, 160, 370, 490), "r1": (320, 110, 620, 440), "r2": (580, 170, 880, 490),
    "rafaga": (150, 1010, 520, 1430),   # cada una +80 x, +10 y sobre la anterior
}
# subtítulo: centro x, base y (bajo el mentón), altura de mayúscula en px, ancho máximo (achica la letra si no entra)
SUB = {"x": 540, "base": 925, "cap": 33, "ancho": 860}

# CTA (opcional, solo la ÚLTIMA frase): cómo se muestra la palabra a comentar y dónde arrancan bloques nuevos
RESALTAR = {}          # ej. {"resistencia": "«RESISTENCIA»"}
CORTAR_ANTES = set()   # ej. {"resistencia", "y"}
