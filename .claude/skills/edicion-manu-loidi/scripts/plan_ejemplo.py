# Plan de UN video (copiarlo a la carpeta del video como plan.py y reescribirlo para cada tramo).
# Este es el de la v3 (2026-10-19, juez 7,5): tramo de la charla UTN + celulares IMG_1581 e IMG_1582 de Blacki.
# Lo leen caras.py, base.py, datos.py, mezcla.py y revisar.py. Tiempos en segundos del VIDEO CORTADO (salen de
# trabajo/palabras_video.json, que imprime linea.py), salvo CAMS (desfase en segundos del CRUDO).

TOMAS = [  # (desde, hasta, qué): una cámara de CAMS o el nombre de una imagen (ia/<nombre>.png)
    (0.00, 3.20, 'c1582'),      # gancho a cámara: "No es hablar perfecto, sáquense eso de la cabeza."
    (3.20, 5.30, 'miedo'),      # "Muchas veces nos cuesta hablar en público..."
    (5.30, 7.56, 'perfecto2'),  # "pensamos que tenemos que ser perfectos" (ninguna imagen más de ~3 s)
    (7.56, 10.68, 'escenario'), # "si veo a un speaker... No, yo estoy muy lejos."
    (10.68, 17.10, 'c1581'),    # "Todos nosotros... algo para decir,"
    (17.10, 19.92, 'trabado'),  # "pero no encuentro la forma de articular las ideas. Me pongo nervioso,"
    (19.92, 22.00, 'c1581'),    # "me trabo. No, la próxima lo voy a hacer mejor."
    (22.00, 24.42, 'nunca'),    # "Y la próxima nunca llega. Y de repente, bueno, nada."
    (24.42, 27.79, 'c1582'),    # primer plano: "No hay que hablar perfecto... y punto."
    (27.79, 30.70, 'conferencia'),  # entra ANTES de la unión de 27,92 (cambio de celular): el cambio queda tapado
    (30.70, 35.04, 'c1581'),    # "Significa yo sé expresarme... No significa ser elocuente."
    (35.04, 36.87, 'politico'), # "Elocuentes son esos, los políticos..."
    (36.87, 39.07, 'nada'),     # "que te pueden decir nada diciéndolo muy lindo": caja de regalo vacía
    (39.07, 40.37, 'c1581'),    # "Significa saber articular mis ideas,"
    (40.37, 43.25, 'publico'),  # entra antes de la unión de 40,50  "saber transmitir autoridad..."
    (43.25, 99.0, 'c1582'),     # cierre a cámara (99: hasta el final)
]
CAMS = {  # nombre: (clip en material/, como lo enlaza preparar.sh; desfase de trabajo/sincro.txt)
          # -> segundo del clip = segundo del crudo - desfase
    'c1581': ('material/IMG_1581.MOV', 4.212),
    'c1582': ('material/IMG_1582.MOV', 89.749),
    'charla': ('material/charla manuca utn 2026.mp4', -425.0),   # solo respaldo: ninguna toma la usa a propósito
}
CARA_ALTO = {'c1581': 0.100, 'c1582': 0.105}   # alto de la cara en la salida (escala fija por toma, tope 1,5)

# Imágenes: punto hacia el que empuja (x, y) y luz extra si salió oscura
IMG = {'miedo': (0.5, 0.45), 'escenario': (0.5, 0.28), 'trabado': (0.55, 0.3), 'conferencia': (0.5, 0.55),
       'politico': (0.6, 0.35), 'publico': (0.5, 0.6), 'nunca': (0.5, 0.4), 'perfecto2': (0.5, 0.4), 'nada': (0.5, 0.55)}
LUZ = {'publico': 1.35}   # el aula desde atrás salió oscura (juez v3b, 41 s)

# Textos especiales (None para no usarlos). Lo que cae dentro no lleva subtítulo.
TIPEO = (0.0, 1.96, 'NO ES HABLAR PERFECTO')                       # Oswald con cursor, sobre el gancho
GRANDE = (26.96, 27.92, 'Y PUNTO.')                                # palabra remate grande + impacto grave
ENF = (48.11, 49.33, [['VAN', 'A', 'VER', 'UN'], ['GRAN', 'CAMBIO.']])  # énfasis final, palabra por palabra con la voz

# Sonido
HOOK_FIN = 3.20                                  # fin del gancho: hasta acá la música va 5 dB más baja
MUSICA = ('mixkit-beautiful-dream-493', 2.0)     # tema de ~/Claude-bases/musica-sin-copyright (musica.py elegir) y desde qué segundo
