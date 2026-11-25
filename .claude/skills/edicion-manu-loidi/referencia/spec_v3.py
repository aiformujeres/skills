"""Plan de edicion estilo Heras v2: todo dentro de la zona segura de Reels (y 270-1248, x 65-1015),
con imagenes y clips generados en Higgsfield y dos versiones de musica (MUSICA=A beats, MUSICA=B corporativo)."""
import os

CRUDO = "crudo/crudo.mov"
PALABRAS = "palabras/crudo.json"
# crudo ya girado (ancho, alto) y filtro ffmpeg para girarlo: este se grabo de costado ("null" si ya viene vertical)
SRC = (1920, 1080)
GIRO = "null"
# segundos de entrada con IA antes del video (intro.py); 0 si no hay
INTRO_S = 0

UMBRAL_DB = -48.0
HUECO = 0.22
PRE, POST = 0.05, 0.09

# Fluidez y musica (aprobado 30/09/26 con el 06 de Persona: "quedo excelente"). Ver SKILL.md seccion G.
COLA_LIBRE = True           # la ultima pieza de cada bloque termina donde termina de verdad la palabra (tope 120 ms)
PAUSA_FIN_FRASE = 0.24      # aire al cerrar una idea (solo donde suena musica debajo: el motor lo decide solo)
PAUSA_FIN_COMA = 0.0
ZOOM_POR_FRASE = True       # en cara, el zoom cambia al empezar una frase, no en cada pieza
MUSICA_EXTRA_DB = 2.0       # musica ~13,5 dB debajo de la voz mientras habla
MUSICA_DUCKING_DB = 4.0     # baja cuando el habla y vuelve en las pausas
MUSICA_EQ_MEDIOS_DB = -3.0  # recorte de 2,5 kHz en la musica
UNIONES_PAREJAS = True      # 01/10/26: tope al silencio real de cada union (0,16 s en frase, 0,30 al cerrar idea con
                            # musica, PAUSA_REMATE antes del remate). Sin esto el 07 de Persona quedo con uniones de 0,4 s
TRANSICION = 0.32

# camara a pantalla completa: ojos del crudo girado (y=617) quedan en y=589 de salida
CARA = (530, 617)
OJOS_SRC, OJOS_OUT = 617, 589
ZOOM_A, ZOOM_B = 1.12, 1.24

# hablante en circulo (modo "panel"): abajo a la izquierda, dentro de la zona segura
# recuadro grande como la v1 (pedido 28/09): ancho completo, cara y subtitulo dentro de la zona segura;
# la parte de abajo del recuadro (pecho) puede quedar bajo la interfaz de Meta
PIP_RECT = (120, 690, 840, 840)      # cuadrado grande como la v1 (pedido 28/09), subido a la zona segura
PIP_VENT = (0, 300, 1080, 1080)
PIP_RADIO = 56
PIP_ANILLO = False

SUB_TAM, SUB_Y_CARA = 62, 1130          # bajo el menton, por encima de 1248
SUB_TAM_PIP, SUB_X_PIP, SUB_Y_PIP, SUB_W_PIP = 58, 540, 1216, 780
GIG_Y_CARA, GIG_TAM_CARA = 1150, 175
GIG_Y_PANEL = 440

# look premium (29/09): su video desenfocado de fondo, tarjetas de vidrio, serif en etiquetas, entradas suaves
FONDO_VIDEO = True
VIDRIO = True
SERIF_ETIQUETAS = True
ENTRADA_DESENFOQUE = True
POP_GIGANTE = 1.04
PIP_BORDE_FINO = True
SERIF = "InstrumentSerif-Regular.ttf"
SERIF_I = "InstrumentSerif-Italic.ttf"
BLANCO = (255, 255, 255, 255)

# Manu Casaubon, clase de oratoria UTN 2026. crudo = charla 425-557 s (crudo.mov t=0 <-> charla 425,0).
# Solo se usa para el corte y la voz (--solo-audio); la imagen la arma Remotion (estilo Loidi v3).
BLOQUES = [
    {"id": "B01", "ini": 89.56, "fin": 100.36, "texto": "No es hablar perfecto, sáquense eso de la cabeza. Muchas veces nos cuesta hablar en público porque pensamos que tenemos que ser perfectos, porque si veo a un speaker digo no, mirá cómo habla ese tipo. No, yo estoy muy lejos."},
    {"id": "B02", "ini": 9.80, "fin": 11.95, "texto": "Todos nosotros nos pasa un poco esto de"},
    {"id": "B03", "ini": 12.90, "fin": 25.06, "texto": "yo sé que tengo valor, pero me cuesta comunicarlo. Yo sé que tengo algo para decir, pero no encuentro la forma de articular las ideas. Me pongo nervioso, me trabo. No, la próxima lo voy a hacer mejor. Y la próxima nunca llega. Y de repente, bueno, nada."},
    {"id": "B04", "ini": 100.70, "fin": 104.32, "texto": "No hay que hablar perfecto, hay que saber comunicarnos y punto."},
    {"id": "B05", "ini": 30.50, "fin": 42.22, "texto": "Y ser comunicador no significa ser speaker, conferencista o algo del estilo. Significa yo sé expresarme a mi manera, pero bien. No significa ser elocuente. Elocuentes son esos, los políticos, por ejemplo, que te pueden decir nada diciéndolo muy lindo."},
    {"id": "B06", "ini": 43.95, "fin": 45.36, "texto": "Significa saber articular mis ideas,"},
    {"id": "B07", "ini": 105.82, "fin": 110.47, "texto": "saber transmitir autoridad y hacer que la gente nos recuerde. Y eso se puede aprender, créanme."},
    {"id": "B08", "ini": 115.70, "fin": 121.34, "texto": "Si aplican esto en su día a día, porque de verdad en el día a día lo pueden aplicar, van a ver un gran cambio en su manera de comunicar."},
]

AJUSTE_EFECTOS = {"whoosh": -10, "riser": -10, "impacto": -8, "resto": -4}
MUSICAS = {"A": [("audio_lib/pixabay/melodigne-structure-286462.mp3", 28.0)]}


def plan(at, fin_bloque, dur):
    # sin graficos del motor: solo la musica (para que el motor sepa donde hay musica debajo y deje el aire de cierre)
    pistas = MUSICAS["A"]
    musica = [{"archivo": pistas[0][0], "desde_pista": pistas[0][1], "ini": 0.0, "fin": dur, "debajo_db": 10,
               "fade_out": 0.4}]
    return {"modos": [{"t": 0.0, "modo": "cara", "zoom": 1.0, "fijo": True}], "eventos": [], "gigantes": [],
            "sonido": {"musica": musica, "efectos": []}, "ocultar_sub": []}
