"""EJEMPLO (Manu, "La guerra del arte", v4c, 08/10/26): las tomas y bordes a mano de ese video, tal cual se entregó.
Va en <proyecto>/trabajo/tomas.py. Índices = posiciones en palabras/voz_large.json de ESE audio (no sirven para otro).
Tiempos de INICIO/FIN/SACAR en tiempo de CÁMARA (DESFASE de Manu: 6,6445 s). Los comentarios cuentan por qué se movió
cada borde: son los casos típicos (reinicio "No. Lo cambies" -> otra toma; "charlar" sin silencio limpio -> fuera;
duda natural < 0,35 s con MAX_PAUSA; "tss" de la "-l" final que es como habla la persona)."""

# rangos de palabras (índices de voz_large.json), en el orden en que se escuchan
TOMAS = [(4, 18), (19, 26), (27, 34), (35, 48), (49, 55), (56, 72),            # hook y presentación
         (73, 81), (82, 88), (89, 105), (122, 136), (137, 152), (153, 166),     # lección 1 (toma 2 de "es el famoso")
         (167, 189),                                                            # lección 2, primera toma
         (212, 261),                                                            # amateur / profesional, con "bueno" (dicho de corrido: sin él quedaba "que" cortado)
         (262, 298),                                                            # lección 3
         (299, 313), (320, 327), (355, 361), (378, 400),                        # lección 4 (v4, 08/10/26): "No lo cambies por algo
                                                                                # del trabajo" de la toma 355 (la 363 era un reinicio: "No. Lo
                                                                                # cambies"); "...porque alguien te pidió charlar" fuera (sin corte limpio)
         (401, 435),                                                            # lección 5 ("bueno" es "no")
         (437, 476)]                                                            # CTA "Comentá resistencia"
# bordes medidos a mano sobre la energía (tiempo de CÁMARA): "o sea" antes de "El mes", "bueno", "porque" antes de "No"
# 08/10/26 (auditoría de cortes): "jueves" con su "s", "No negocies" sin la cola de "que...", "No lo cambies" en silencio,
# "resistencia" entera, "Punto." con su "-to" (170,215 lo cortaba: Whisper oía "pum"), "Este" desde su arranque
# v4: 355 desde 145,72 (silencio -53 dB; voz desde 145,80); 361 hasta 147,05 (cola de "trabajo" en -40 dB, antes del "No..." falso)
# v4b: 378 desde 151,54 (silencio de sala -50..-60 dB hasta la "P" en 151,655): pausa "trabajo. | Porque" ~120 ms
INICIO = {137: 68.74, 320: 135.39, 355: 145.72, 378: 151.54, 437: 175.00}
FIN = {313: 132.83, 361: 147.05, 400: 157.87, 435: 170.32}
# v4: pausa máxima por toma (índice de su primera palabra). 378: la duda de 0,32 s en "cambiás tu | horario" queda entera
# (sacarla dejaba "tuuu-horario" con salto de tono 223 -> 104 Hz); la pausa de 0,52 antes de "es porque" se sigue sacando
MAX_PAUSA = {378: 0.36}
# v4: tramos que se sacan (tiempo de CÁMARA): después de "personal," (voz hasta ~155,56) un ruido de aire/murmullo
# (155,65-155,95, -20..-28 dB, sin palabra del guion) antes del corte; la pieza termina en el mínimo de 155,64
# v4b: corta en 155,60: saca la mitad final del "tss" agudo (>4 kHz sube desde 155,575; fuerte 155,585-155,625) que quedaba
# pegado a "personal,". En 155,573 se comía la cola de la "l" (graves -37..-41 dB hasta 155,62): Whisper no oía "personal"
# (0 de 7 pruebas); en 155,60 la oye 5 de 7, igual que la v4 (155,64). B arranca en 156,37 (silencio de sala)
# v4c: vuelve a 155,64 ("personal," entera). El "tss" de 155,575-155,625 es como Manu suelta la "l" final: está en sus
# otras "-l" antes de pausa o de corrido (8,15 / 15,61 / 106,53 / 118,14; fuente >4 kHz -26..-38 dB, el de acá -38..-42,
# el más suave) y en la mezcla los demás quedan a -14..-25 dB (el del corte 3, "personal, | para mí", que pasa: -21)
SACAR = [(155.64, 156.37)]
CORREGIR = {5: "Pressfield", 18: "existe.", 212: "Pressfield", 235: "que,", 236: "bueno,", 262: "Lección", 263: None,
            380: "cambiás", 415: "No"}   # 263 "acción" -> se une
