#!/usr/bin/env python3
"""Plan del anuncio 06 de Persona ("Dedícate a tus clientes", 50,2 s) en estilo Casaubon: el modelo para escribir el de
cada video. Visto y aprobado por Leandro ("está increíble", 30/09/26).

Se copia a <T>/casaubon/plan.py y se reescribe entero para el video nuevo: los segundos de cada pantalla, los textos
y las imágenes salen de SU guion (palabras.txt). Lo que se copia es la forma: el orden de decisiones, el reparto y las
reglas de `referencia/pantallas.md`.
"""
import sys
sys.path.insert(0, "/Users/lean/.claude/skills/edicion-casaubon/scripts")
from casaubon import *  # noqa: E402,F403

iniciar(__file__)
D = dur()
w = buscar   # w("palabra", desde_segundo) -> índice de la palabra (ver palabras.txt)

# paleta: el azul de la pared del estudio de Persona (medido #131f37-#1f2e48), levantado; su pareja media y la crema
AZUL_OSC = "#1a3478"
AZUL_MED = "#24428f"

# 1. hook partido (4 de 4 reels): arriba un b-roll de lo que nombra, franja negra con el texto, él abajo
pant("split", 0, 3.40, arriba="media/timeline.mp4", bloques=[
    bloque(0, [ch("Coach, consultor,", w("coach")), gr("infoproductor", w("infoproductor"), px=140)], "franja"),
    bloque(t(w("si")), [ch("si hoy estás haciendo", w("si")), gr("tus anuncios", w("tus", 2.5), px=140)], "franja"),
])
# 2. color: cada verbo con su imagen (la tarjeta cambia por corte, el título se apila)
pant("color", 3.40, 5.62, fondo=AZUL_OSC, tarjetas=[
    tarjeta(3.40, "media/lapiz.mp4"), tarjeta(4.20, "media/timeline.mp4"), tarjeta(4.70, "media/publicar.mp4"),
], bloques=[
    bloque(3.40, [ch("escribes,", w("escribes")), ch("editas", w("editas")), gr("y los lanzas tú", w("y", 4.5))], "titulo"),
])
pant("camara", 5.62, 7.02, zoom="aleja", bloques=[
    bloque(5.62, [ch("déjame hacerlos", w("déjame")), gr("yo por ti", w("yo", 6))], "cam"),
])
# 3. par de palabras solas que invierten colores (tú / yo)
pant("palabra", 7.02, 8.52, fondo=CREMA, texto=AZUL_MED, bloques=[
    bloque(7.02, [chs("tú dedícate", w("tú", 7)), gr("a tus clientes", w("a", 7.5), px=124)], "centro"),
])
pant("palabra", 8.52, 9.56, fondo=AZUL_MED, texto=CREMA, bloques=[
    bloque(8.52, [chs("y yo me voy", w("yo", 8.3)), gr("a dedicar", w("a", 8.9), px=124)], "centro"),
])
# 4. lista 1/2/3 con tarjeta
pant("lista", 9.56, 13.42, fondo=BLANCO, texto="#101010", items=[
    {"t0": 9.56, "num": "1.", "src": "media/lapiz.mp4", "lineas": [ch("poder hacer", w("poder", 9.5)), gr("tus guiones", w("tus", 10))]},
    {"t0": 11.12, "num": "2.", "src": "media/timeline.mp4", "lineas": [ch("editar", w("editar")), gr("tus videos", w("tus", 11.3))]},
    {"t0": 12.26, "num": "3.", "src": "media/publicar.mp4", "lineas": [ch("configurar", w("configurar")), gr("tus campañas", w("tus", 12.5))]},
])
pant("camara", 13.42, 15.86, zoom="empuje", bloques=[
    bloque(13.42, [linea("e implementar", 13.36),   # entra con el corte (Groq no transcribe la "e")
                    gr("una estrategia", w("una", 13.9))], "cam"),
    bloque(t(w("me", 14.5)), [ch("que me ha permitido", w("me", 14.5)), gr("escalar", w("escalar"))], "cam"),
])
# 5. color: la prueba (casos reales en tarjeta) y el mapa
pant("color", 15.86, 21.36, fondo=AZUL_OSC, tarjetas=[
    tarjeta(15.86, "media/prueba/ben_escenario.jpg"), tarjeta(17.12, "media/prueba/diego_escenario.jpg"),
    tarjeta(18.45, "media/prueba/tom_clase.jpg"), tarjeta(19.48, "media/mapa.mp4"),
], bloques=[
    bloque(15.86, [linea("a más de", 15.84), gr("50 negocios", w("50"), px=140)], "titulo"),
    bloque(t(w("servicios")) - 0.1, [linea("de servicios, coaching", t(w("servicios")) - 0.1), gr("y consultoría", w("y", 18))], "titulo"),
    bloque(19.48, [ch("en Latinoamérica, Europa", w("latinoamérica")), gr("y Estados Unidos", w("y", 20.4))], "titulo"),
])
# 6. cámara (hueco de música: el remate "14 días" sin colchón)
pant("camara", 21.36, 26.44, zoom="empuje", bloques=[
    bloque(21.36, [ch("Y en menos de", w("y", 21.3)), gr("14 días", w("14"), px=150)], "cam"),
    bloque(t(w("vamos", 22)), [ch("vamos a poder implementar", w("vamos", 22)), gr("esta estrategia", w("esta", 23))], "cam"),
    bloque(t(w("en", 24)), [gr("en tu negocio", w("en", 24))], "cam"),
    bloque(t(w("porque")), [ch("Porque delegar", w("porque")), gr("la operación", w("la", 25.5))], "cam"),
])
pant("palabra", 26.44, 27.92, fondo=CREMA, texto=AZUL_MED, bloques=[
    bloque(26.44, [chs("a un equipo", w("a", 26.4)), gr("de expertos", w("de", 26.9), px=124)], "centro"),
])
pant("camara", 27.92, 29.66, zoom="aleja", bloques=[
    bloque(27.92, [ch("es lo que te va a permitir", w("es", 27.5)), gr("poder escalar", w("poder", 28.6))], "cam"),
])
# 7. palabra sola: el número grande
pant("palabra", 29.66, 31.16, fondo=AZUL_MED, texto=CREMA, bloques=[
    bloque(29.66, [chs("a más de", w("a", 29.4)), gr("200 mil", w("200"), px=160), chs("dólares al mes", w("dólares"))], "centro"),
])
pant("color", 31.16, 33.46, fondo=AZUL_OSC, tarjetas=[
    tarjeta(31.16, "media/prueba/ben_trofeo.jpg"), tarjeta(32.02, "media/prueba/tom_skool.jpg"),
    tarjeta(32.72, "media/prueba/leandro_corvette.jpg"),
], bloques=[
    bloque(31.16, [ch("como lo hemos hecho", w("como", 31))], "titulo"),
    bloque(t(w("con", 31.9)), [ch("con más de", w("con", 31.9)), gr("10 negocios", w("10"), px=140)], "titulo"),
])
pant("camara", 33.46, 36.86, zoom="aleja", bloques=[
    bloque(33.46, [ch("Y si tú también", w("y", 33.4)), gr("quieres escalar", w("quieres", 33.9))], "cam"),
    bloque(t(w("una", 34.8)), [ch("con una agencia", w("una", 34.8)), gr("que se dedique", w("que", 35.3)),
                               gr("100%", w("100", 35.9), px=150)], "cam"),
])
# 8. b-roll en blanco y negro con la palabra en lima arriba (Nico)
pant("broll", 36.86, 38.56, src="media/publicar.mp4", bn=True, bloques=[
    bloque(36.86, [gr("a escalar", w("a", 36.8), px=150, color=LIMA),
                   linea("tus anuncios", t(w("tus", 37.4)), {**CHICA, "peso": "semi"}, px=84, color=LIMA)], "arriba"),
])
# 9. CTA: la palabra fija entre comillas mientras cambian las líneas chicas (Paren la Mano, "AUTÉNTICO")
pant("camara", 38.56, D, zoom="cta", bloques=[
    bloque(38.56, [ch("haz clic acá abajo", w("haz", 38.5)), gr("y agenda", w("y", 39.2))], "cam"),
    bloque(t(w("100", 40.3)), [linea("una asesoría 100%", t(w("100", 40.3)))], "cam",
           cta={"txt": "“GRATUITA”", "t": q(t(w("gratuita")) + 2 / FPS), "px": 118}),
    bloque(t(w("en", 41.3)), [ch("en donde te vamos a decir", w("en", 41.3))], "cam", cta="sigue"),
    bloque(t(w("si", 42.0)), [ch("si podemos trabajar juntos", w("si", 42.0))], "cam", cta="sigue"),
    bloque(t(w("y", 44)), [ch("y qué es lo que más", w("y", 44)), ch("te conviene", w("te", 45.2)),
                           ch("para tus campañas", w("para", 45.6))], "cam", cta="sigue"),
    bloque(t(w("así")), [ch("así que si quieres saber,", w("así")), gr("haz clic acá abajo", w("haz", 48))], "cam"),
    bloque(t(w("y", 49)), [ch("y nos", w("y", 49)), gr("estamos viendo", w("estamos", 49.3))], "cam"),
])

# efectos: pocos, como Manuel (clicks en las palabras solas, golpe donde entra la música, un riser, brillo en el CTA)
SFX = [
    {"t": 7.02, "f": "impacto_grave.mp3", "db": -14},
    {"t": 7.02, "f": "clic_select.mp3", "db": -16},
    {"t": 8.52, "f": "clic_check.mp3", "db": -17},
    {"t": 15.40, "f": "riser_reverso.mp3", "db": -20, "fin": 15.86},
    {"t": 26.44, "f": "clic_burbuja.mp3", "db": -17},
    {"t": 29.66, "f": "clic_select.mp3", "db": -15},
    {"t": 29.66, "f": "impacto_grave.mp3", "db": -17},
    {"t": q(t(w("gratuita"))), "f": "brillo.mp3", "db": -20},
]
finalizar(SFX, largos=[38.56])   # destello de 6 cuadros donde abre el CTA
