"""Plan de "Recaída y acción" (Leandro, 17/10/26) pasado al formato de la skill: la v6 (color claro, letras con brillo)
con las imágenes IA de imagenes_ia/ (literales, mismo personaje). Índices = palabras del corte v3 (200 palabras, 1,08x).
Modelo, no se reusa. Frases y escenas: frases.tsv; prompts y licencia: prompts.tsv."""

LINEA = 830
VENTANA_Y = 330
CENTRO_MORAL = 1190
DESTELLO_PALABRA = 152      # "Yo voy a estar compartiendo..." -> 41,09 s = 74 %
ZOOM_MORAL = {26: 1.0, 27: 1.0, 28: 1.04, 29: 1.04, 30: 1.0, 31: 1.0, 32: 1.04}

PERSONAJE = "a slim young man in his twenties with short dark wavy hair, wearing a plain black t-shirt"
CARPETA_IMAGENES = "imagenes_ia/listas"
IMAGENES = [
    {"id": "ia01", "palabra": 0, "n": 1, "semilla": 11},
    {"id": "ia02", "palabra": 9, "n": 2, "semilla": 11, "recorte": {'fx': 0.3, 'fy': 0.3, 'zoom': 1.06}},
    {"id": "ia03", "palabra": 18, "n": 3, "semilla": 11},
    {"id": "ia04", "palabra": 33, "n": 4, "semilla": 11},
    {"id": "ia05", "palabra": 40, "n": 5, "semilla": 11},
    {"id": "ia06", "palabra": 46, "n": 6, "semilla": 11},
    {"id": "ia07", "palabra": 55, "n": 7, "semilla": 11},
    {"id": "ia08", "palabra": 59, "n": 8, "semilla": 11},
    {"id": "ia09", "palabra": 67, "n": 9, "semilla": 11},
    {"id": "ia10", "palabra": 78, "n": 10, "semilla": 11},
    {"id": "ia11", "palabra": 87, "n": 11, "semilla": 11},
    {"id": "ia12", "palabra": 98, "n": 12, "semilla": 11},
    {"id": "ia13", "palabra": 109, "n": 13, "semilla": 11},
    {"id": "ia14", "palabra": 114, "n": 14, "semilla": 11},
    {"id": "ia15", "palabra": 123, "n": 15, "semilla": 11},
    {"id": "ia16", "palabra": 130, "n": 16, "semilla": 11},
    {"id": "ia17", "palabra": 136, "n": 17, "semilla": 11},
    {"id": "ia18", "palabra": 142, "n": 18, "semilla": 11},
]
TOMAS = {}

BLOQUES = [
    (0, 4, 4), (5, 8, 8), (9, 12, 12), (13, 17, 17), (18, 22, 22), (23, 28, 27), (29, 32, 32), (33, 39, 35),
    (40, 45, 43), (46, 51, 51), (52, 54, 54), (55, 58, 58), (59, 65, 62), (66, 71, 71), (72, 76, 76), (77, 80, 80),
    (81, 85, 83), (86, 91, 91), (92, 94, 94), (95, 97, 95), (98, 103, 103), (104, 107, 107), (108, 113, 110), (114, 117, 117),
    (118, 122, 120), (123, 129, 129), (130, 135, 135), (136, 139, 139), (140, 143, 141), (144, 146, 146), (147, 151, 149), (152, 156, 156),
    (157, 161, 161), (162, 164, 164), (165, 169, 169), (170, 173, 173), (174, 178, 178), (179, 183, 183), (184, 189, 185), (190, 193, 193),
    (194, 199, 194),
]

# extintor rojo del fondo (x 785-980, y 0-260 + sombra): se tapa con la pared de los costados
TAPAR = [{"caja": (762, 0, 998, 318), "izq": (728, 752), "der": (1008, 1035), "suave": 12}]
COLOR = {}                  # el de render.py = el de la v6 (cara 88)
