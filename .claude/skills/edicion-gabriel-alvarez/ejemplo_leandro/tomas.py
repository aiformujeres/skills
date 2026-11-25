"""Tomas y bordes de "Recaída y acción" (Leandro, 16/10/26). Índices = palabras/voz_large.json (Whisper large-v3 MLX
con los tiempos ajustados a la energía; el original quedó en palabras/voz_large_whisper.json). Los tiempos de Whisper
venían corridos 0,3-0,6 s (metía las pausas dentro de las palabras): TODOS los bordes van a mano, medidos sobre la
energía del crudo (5-10 ms) y verificados con Groq tramo por tramo. VOZ = crudo (DESFASE 0).

Afuera: la toma descartada (0-127 s, "voy de vuelta, lo anterior no lo pongas"), los intentos "Hace dos semanas..." y
"Hace..." (127-134,4), "Es muy loco porque... Porque" (reinicio), "Y..." suelto (155,8), "y como que a la vez, en
cierto momento, vivo y me digo, es como... como que no puedo estar mal" (muletillas sin silencio para cortarlas: "que no"
y "que a la vez" van pegados), el "sí" de 178,0, "está hecho" (arranque en falso de "se está editando"), el "Sí" de
230,6, "este video está hecho de con IA" (queda la segunda), "avancemos... no la pongas" (indicación), "si querés
aprender más sobre esto, si" (trabado) y la primera versión "que hoy en día levantar un negocio... mejor dicho, lo
anterior no". La unión final: "...voy a seguir mostrando | que hoy en día construir un negocio..." (corte en el cierre
de la "q" de "que", 276,28-276,30 a -67 dB; B arranca en el silencio de 290,73-291,08)."""

TOMAS = [(68, 76),     # Hace tres semanas mi psiquiatra me dio el alta.        (la "Hace" real está en 136,06)
         (77, 85),     # Y nada, hoy siento que estoy teniendo una recaída.
         (91, 105),    # Yo ahora estoy muy metido en esto de la inteligencia artificial. Es más, este video
         (106, 112),   # se está editando totalmente con inteligencia artificial.
         (114, 119),   # Me sorprende cómo avanza todo y
         (139, 147),   # obvio que me di mi espacio para estar mal,
         (148, 151),   # pero hay que seguir.
         (152, 190),   # Se viene un cambio de era... Ojalá que sí.
         (191, 206),   # Sé que lo que me sacó anteriormente de mi depresión fue el accionar y el hacer.
         (207, 215),   # Y hoy el hacer es más fácil que nunca.
         (216, 228),   # No te digo que no estés mal, no te digo que estés bien.
         (229, 244),   # Solo digo que hagas, que avances, que aproveches todas las herramientas que hay hoy en día.
         (246, 258),   # Yo voy a estar compartiendo todo lo que vaya aprendiendo acerca de esto.
         (259, 261),   # Como te digo,
         (269, 274),   # este video está editado por IA.
         (275, 289),   # Y esto es solo un 1 % de lo que puede hacer la inteligencia artificial.
         (307, 320),   # Yo, esté bien o mal, voy a seguir accionando y voy a seguir mostrando
         (349, 369)]   # que hoy en día construir un negocio es mucho más fácil de lo que pensás. Seguime y no te pierdas esto.
INICIO = {68: 135.99, 77: 140.01, 91: 147.67, 106: 152.42, 114: 157.47, 139: 173.98, 148: 180.05, 152: 182.10,
          191: 203.21, 207: 209.83, 216: 215.49, 229: 219.76, 246: 231.73, 259: 236.91, 269: 239.57, 275: 243.98,
          307: 271.10, 349: 291.03}
FIN = {76: 138.93, 85: 143.62, 105: 151.415, 112: 154.81, 119: 159.552, 147: 177.32, 151: 180.86, 190: 197.32,
       206: 208.76, 215: 213.45, 228: 218.30, 244: 230.13, 258: 235.88, 261: 237.57, 274: 241.24, 289: 249.25,
       320: 276.295, 369: 299.167}   # v3: 369 era 298.80; ahora sigue hasta que la mano tapa la cámara (cuadro 8964, 299,10; corta tras el 8965)
MAX_PAUSA = {}
SACAR = [(210.81, 212.24), (295.66, 296.90)]   # "es | más fácil": 1,4 s de silencio con un chasquido de 5 ms en 211,97 (quedaba una pieza muda de 0,13 s)
# v2: (295.66, 296.90) = cola de "pensás.": chasquido de 10 ms a -36 dB en 295,80 y unión de 0,36 s con "Seguime"
CORREGIR = {68: "Hace", 75: "el", 97: "esto", 118: "todo", 77: "Y", 78: "nada,", 85: "recaída.", 91: "Yo", 101: "artificial.", 103: "más,",
            106: "se", 114: "Me", 119: "y", 139: "obvio", 147: "mal,", 148: "pero", 151: "seguir.", 152: "Se",
            158: "que...", 169: "viviendo", 178: "día,", 179: "no", 187: "existir.", 190: "sí.", 191: "Sé",
            206: "hacer.", 207: "Y", 215: "nunca.", 216: "No", 222: "mal,", 228: "bien.", 229: "Solo", 231: "que",
            232: "hagas,", 234: "avances,", 244: "día.", 246: "Yo", 247: "voy", 258: "esto.", 259: "Como", 261: "digo,",
            263: "video", 270: "video", 274: "IA.", 275: "Y", 278: "solo", 280: "1 %", 281: None, 289: "artificial.",
            307: "Yo,", 311: "mal,", 349: "que", 363: "pensás.", 364: "Seguime"}
