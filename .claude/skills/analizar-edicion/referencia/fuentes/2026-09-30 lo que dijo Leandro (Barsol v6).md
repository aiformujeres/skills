# Lo que dijo Leandro de la edición (25 al 30/09) contra la v6

Fuente: los mensajes de usuario de los 53 chats tocados desde el 25/09 (660 mensajes, sacados con python de
`~/.claude/projects/-Users-lean-Desktop-el cliente/*.jsonl`), el índice de memoria y las memorias de edición. Horas en hora
de Argentina. Todo lo medido sale de `08 - v6 - segunda vuelta.mp4` (cuadros con ffmpeg, sin renders) y de
`v6/trabajo/plan.json`, `voz.wav` y `palabras_local/voz.json` (solo lectura). Láminas, datos y scripts en
`chats-leandro/` al lado de este archivo.

Cómo medí: cuadros cada 0,5 s (101) con máscara de persona y OCR de Vision (`_kit` de Barsol); cada 2 cuadros los planos
8, 13, 17, 20, 26, 32 y 34; cámara con flujo óptico en el 60 % de arriba, mismo método que `_comparacion/mov_arriba.py`
(sobre la v5 da 0,27 %/c, 0,85 px/c y 45 % quietos, igual que la CRITICA de la v5); audio: la mezcla menos `voz.wav`
(desfase 0,0 ms, ganancia 1,177) deja música + efectos.

## 1. Lo que dijo, con sus palabras

| Fecha y hora | Chat | Qué dijo | Tipo |
|---|---|---|---|
| 30/09 19:28 | 803c58f8 Barsol (sobre la v6) | "volvé a cruzar este video frente a cada uno de los originales ... sumá todo lo que aprendimos de otros análisis" | pedido |
| 30/09 17:31 | 803c58f8 Barsol (v5) | "mejoró una guasada ... volvería a hacer el mismo análisis ... está muy bueno" | le gustó |
| 30/09 16:20 | 803c58f8 Barsol (v4) | "los efectos de sonido se repiten demasiado"; el texto alrededor de la cabeza, si no sigue el movimiento de la cabeza, "no queda bien"; "el que está en el segundo 33 se ve muy mal"; "me gusta que sea prolijo visualmente como los originales"; "sacar los frames y comparar frames con frames" | repetitivo, poco prolijo |
| 30/09 13:52 | 803c58f8 Barsol (v3) | "hiciste muchas cosas muy repetitivas ... el mismo recurso veinte veces ... el texto rodeando la cabeza y en algunas lo hiciste mal ... está lejos todavía" | repetitivo |
| 30/09 13:03 | 803c58f8 Barsol (v2) | "no se ve muy fluido: hay partes donde él habla y se escucha más tarde"; "sobrepone rojo con rojo y no se distingue. No lo hace así el original" | poco fluido |
| 30/09 07:32 | 31659fee Barsol (nivel 3) | "los textos siguen de una forma más orgánica"; comparar las láminas lado a lado | rígido |
| 30/09 07:24 | 31659fee Barsol (nivel 3) | "viste muy bien pero estás muy alejado a lo que te pasé ... cómo podríamos hacer que sea más fluido" | lejos de la referencia |
| 30/09 16:36 | 77b87c0d John (video entero) | "esta versión es la mejor ... que se vea más fluido, que no se repitan tanto los sonidos, la música está medio rara, algunos efectos medio raros, comparar cuadro por cuadro" | repetitivo |
| 30/09 14:20 | 2ca982c1 John (v3) | "me encantó"; "cuando dice yo me voy a dedicar ... las hace como a destiempo y una la ponen muy rápido" | destiempo |
| 30/09 13:00 | 2ca982c1 John | "en el original las letras son más fluidas, no tan rígidas" | rígido |
| 30/09 12:52 | f6ba5b0f John (v2) | "no se ve fluida la edición ... se ve muy sobrecargada, pero no fluida" | sobrecargado |
| 30/09 11:13 | f6ba5b0f John | "el hook se ve muy falso y no se ve como el original" | falso |
| 30/09 10:47 | f6ba5b0f John | "la música como lo hicimos para Heras ... lo siento medio flojo" | flojo |
| 30/09 08:00 | c4c8b375 escena en capas | "él se ve transparente ... raro adentro del cuadrado ... ya se ve demasiado chico ... descartarlo" | falso, chico |
| 30/09 07:56 y 10:45 | 00c5fb3a variantes | si el video arranca con el efecto "perdemos a la persona, le sacamos el efecto wow"; "tarda tanto en aparecer que parece que se trabó, se tiene que ver más natural" | falso |
| 30/09 06:33 | 0805d25a 06 del cliente | "quedó excelente" (v4 del 06: el corte y la música que usa la v6) | le gustó |
| 29/09 22:30 | 0805d25a | "cuando dice 10 negocios se queda medio callado ... pasa en varias partes" | callado |
| 29/09 22:21 | 0805d25a | "se queda muy callado en partes, hay que buscar un intermedio ... más criterio propio" | callado |
| 29/09 22:10 | 0805d25a | "cuando dice implementar ... se traba y se superpone con otro implementar" | tropiezo |
| 29/09 21:50 | 0805d25a | "no se ve tan fluido cómo habla ... la música está bastante fuerte ... son todos muy parecidos, dentro del estilo deberían haber matices" | poco fluido, repetitivo |
| 29/09 15:56 | a25f2da1 Premiere | bajó el texto bajo el mentón pero "me subió la imagen y se le cortó la cabeza"; quiere el encuadre original con el texto bajo el mentón | prolijo |
| 29/09 14:08 | 1ae4e56e tanda el cliente | "los subtítulos ... están sobre su cara, tienen que estar abajo de su mentón" | prolijo |
| 29/09 10:55 | 1ae4e56e | "se equivoca en una palabra y la vuelve a repetir ... estás poniendo el error" | tropiezo |
| 29/09 07:55 | 2d15b780 Premiere | "el efecto whoosh suena muy fuerte, que no se entiende lo que dice la persona" | sonido |
| 29/09 06:30 | 2d15b780 | "estaría bueno que dure más la de otras agencias en rojo ... y la verde también" | lectura |
| 29/09 05:12 | 9e9e7fe1 Heras | "no se ve premium, tipo algunas tipografías" | premium |
| 28/09 08:36 | 9e9e7fe1 Heras | "en el segundo 44 ... muchos celulares, eso queda muy feo"; "la versión 1 fue la mejor" | falso |
| 28/09 08:22 y 07:41 | 9e9e7fe1 | recuadro cuadrado grande, "no el que es súper chiquito"; el cuadrado "mucho más estético" que el círculo | chico |
| 28/09 06:50 | 9e9e7fe1 | "la música no sé si me convence"; "ver si no estás tapando algo con los márgenes de seguridad" | zona segura |
| 28/09 07:09 | d23fa5b0 Devin | "mucho aire entre que no dice algo y vuelve a hablar ... mira abajo el guion ... recortarlo mejor así queda más fluido ... al final se corta la palabra" | cortes |
| 28/09 06:47 | d23fa5b0 | "los cortes no están tan pulidos ... donde él tiene un error se nota mucho"; "cuidá los marcos ... márgenes de seguridad" | cortes, zona segura |
| 27/09 16:41 | 47947293 | "faltaría resaltar las palabras"; la música "muy bajita, no se escucha"; reducir el ruido de fondo | música |
| 27/09 15:30 | 979467b6 rebobinar | "que dure un poquito más porque no se logra leer" | lectura |
| 25/09 14:56 | 48ffccc1 hooks IA | "no se logra entender bien ... que se entienda perfecto lo que habla" | voz |
| 30/09 12:57, 16:40 y 19:41 | 923bd671 y 725e98c9 Casaubon | "edición sumamente sencilla" (audio, volumen, encuadres, títulos, subtítulos); "quedó espectacular"; "está increíble" (salió a la primera con spec, pares y tarjeta de control) | le gustó |

La palabra que más repite: **fluido**, en 6 chats distintos (0805d25a, 31659fee, 803c58f8, f6ba5b0f, 2ca982c1, 77b87c0d).

## 2. Reglas y si la v6 las cumple

| # | Regla | Origen | v6 | Medido en la v6 |
|---|---|---|---|---|
| 1 | Siempre algo nuevo; ningún plano vacío mientras habla | 803c58f8 30/09 16:20 + fluidez | no | Plano 34 (44,04-45,74 s): 1,70 s (51 cuadros) sin ningún texto. El arco "y qué es lo que más CONVIENE" no se dibuja (OCR vacío en 44,5, 45,0, 45,5; 14 cuadros de 45,30 a 45,73 sin letra) |
| 2 | La palabra clave se lee antes de irse | 979467b6 27/09, 2ca982c1 30/09 14:20, 2d15b780 29/09 | no | Roja completa antes de la salida: ESCALAR plano 13 entera en 15,53 y sale en 15,67 (4 cuadros); ESCALAR plano 26 entera en 34,53, sale en 34,67 (4); DECIR plano 32 entera ~42,53 y el zoom de salida (8 cuadros) arranca antes; TI plano 6, 8 cuadros de la voz al corte |
| 3 | Zona segura en cada cuadro (x 65-1015, y 270-1248) | d23fa5b0 y 9e9e7fe1 28/09 | no | 29 de 101 cuadros con texto afuera (caja OCR, 4 px de tolerancia). Peores: "implementar una" x -11, y 92 y ESTRATEGIA cortada por el borde (14,5 s); "déjame hacerlos" x 11, y 163 (7,0); "escalar a más de" y 159-209 (29,5-31,0); botón "HAZ CLIC ACÁ ABAJO" x 0-1063 (48,5-49,0) y 75-1063 (39,0); "como lo hemos hecho" hasta x 1081 (32-33) |
| 4 | El texto entra con su palabra, nunca antes | 2ca982c1 30/09 14:20 | en parte | Las 91 palabras sueltas: diferencia con la voz 0,00 s. Pero 9 bloques de imprenta de varias palabras entran enteros antes de la última: "escalar a más de" 0,72 s (29,14), "configurar tus" 0,42 (12,32), "dólares al mes" 0,40 (30,60), "con una" 0,36 (34,68), "un equipo de" 0,28 (26,66), "que se dedique" 0,26 (35,48), "te va a" 0,22 (28,24), "a más de" 0,20 (15,66) y los botones 0,46-0,50. Las manuscritas se escriben de a letra y van bien |
| 5 | Texto alrededor de la cabeza: que siga la cabeza y no la toque | 803c58f8 30/09 13:52 y 16:20 | en parte | Distancia letra-silueta (p5): plano 8 54-65 px, 13 57-68, 32 49-70 (bien). Plano 20 "estrategia en tu NEGOCIO" 2,8-9,8 px en 18 de 18 cuadros y hasta 27 % de las letras sobre el pelo (24,83-24,97). Plano 17 "y en menos de" 100 % escrita sobre el pelo. Plano 26 (el del segundo 33) ya sigue la cabeza, pero termina a 10,6-18,2 px. Plano 27 "que se dedique" cruza la línea del split y pisa el pelo (34-35 % de la caja) |
| 6 | Que fluya: la imagen se mueve dentro del plano | 6 chats (ver arriba) + memoria fluidez-no-es-densidad | no | 37 % de cuadros quietos (v5 45 %, Barsol 8-35 %); zoom 0,25 %/c (Barsol 0,61-0,78); paneo 1,26 px/c (Barsol 2,96-4,31). Planos más quietos: 7 (91 %, 17 cuadros seguidos), 33 (85 %, 15), 30 (76 %, 13), 26 (71 %), 11 (70 %), 10 (67 %), 8 (63 %, 13) |
| 7 | No repetir el mismo recurso | 803c58f8 30/09 13:52 | en parte | Arcos y espirales 6 (3,6 cada 30 s, dentro de Barsol 2-4). Pero whip en 12 de 36 transiciones (7,2 cada 30 s) y gigantes en 9 planos (5,4 cada 30 s, Barsol 2,2-4,2); 7 planos "pecho" iguales (2, 9, 14, 19, 25, 30, 33) |
| 8 | Efectos de sonido que no se repitan | 803c58f8 30/09 16:20, 77b87c0d | sí | 29 efectos, 11 sonidos, ninguno más de 4 veces, 0 iguales seguidos. Ojo: impacto_grave 3 veces en 9 s (27,10 / 30,00 / 36,06) |
| 9 | Efectos debajo de la voz (que se entienda lo que dice) | 2d15b780 29/09 07:55, 48ffccc1 25/09 | en parte | Mediana -11,7 dB contra la voz; 6 de 29 entre -6,2 y -7,2 dB con él hablando: pop_duro 17,16; impacto_grave 30,00 y 36,06; impacto_whoosh 37,08 y 42,76; brillo_whoosh 47,08 |
| 10 | Música audible pero 13,5 dB bajo la voz | 0805d25a 29/09 21:50 y 30/09 06:33; 47947293 27/09 | sí | 15,8 dB bajo la voz (3,7-21,3 s), 14,1 (22-47), 15,3 en el pedido final y 15,3 en las pausas |
| 11 | No quedarse callado: la voz para solo con música debajo | 0805d25a 29/09 22:21 y 22:30 | sí | 0 tramos mudos de 150 ms o más. Única pausa sin música: 3,45-3,65 s (21,8 dB bajo la voz), en el hook sin música, igual que la v4 aprobada. El hueco de música 21,40-21,82 cae con él hablando |
| 12 | Cortes sin tropiezos, sin aire y sin cortar la última palabra | d23fa5b0 28/09, 1ae4e56e 29/09, 0805d25a 29/09 22:10 | sí | Base: corte v4 aprobado ("quedó excelente"). La última palabra termina en 49,98 y el video en 50,19; sin negro al final (brillo del último cuadro 0,25) |
| 13 | Voz y boca juntas | 803c58f8 30/09 13:03 | sí (audio) | Voz de la mezcla contra `voz.wav`: 0,0 ms; el mapa de cuadros trae el arranque del audio (38,6 ms). La boca no la medí |
| 14 | Nada rojo sobre rojo | 803c58f8 30/09 13:03 | en parte | 103 cuadros con letra roja: rojo real perdido solo LANZAS (5,0-5,5 s, ΔE 22-37 contra el brillo rojo del botón). Aparte, "dólares al mes" blanca sobre los billetes: 1,72:1 (letra Y 229, fondo Y 159), 30,6-31,3 s |
| 15 | Que se lea: letra que no sea chica | 979467b6 27/09 + "comparar con los originales" | no | Arcos: blanca 28-40 px de glifo, roja 35-60. Plano 32 "te vamos a DECIR": blanca 28, roja 35 |
| 16 | No sobrecargar (un solo lugar donde mirar) | f6ba5b0f 30/09 12:52 | sí | Texto en 3 o más lugares: 2 de 101 cuadros (solo la escena de $200.000; John 9 %); 22 % de cuadros sin texto |
| 17 | Texto bajo el mentón sin subir la cámara ni cortarle la cabeza | 1ae4e56e y a25f2da1 29/09 | sí | Palabras del pecho en y 1052-1258; la cara arranca en y 334 o más; ningún cuadro con la cabeza contra el borde de arriba. PERMITIR baja hasta 1255-1258 (7-10 px fuera) |
| 18 | No arrancar con un efecto que esconda a la persona; nada de IA en su cara | 00c5fb3a 30/09, f6ba5b0f 30/09 11:13, 9e9e7fe1 28/09 08:36 | sí | Cuadro 0: él a la vista (cara 17,2 %) con COACH detrás; las escenas IA son objetos, su cara es el crudo |
| 19 | Que no se vea chico ni transparente | c4c8b375 30/09 08:00, 9e9e7fe1 28/09 | sí | Cara (caja de Vision) p10 17,5 %, mediana 21,4 %, plano más chico con él 17,0 % (mapa). Halo rojo al borde: mediana 0,15, p90 1,7 |
| 20 | Imagen coherente con lo que dice | 47947293 27/09 | sí | Cada escena entra con su palabra (ESCRIBES 3,63 / dice 3,68; EDITAS 4,25 / 4,30; calendario en "14 días"; equipo en "equipo"; billetes en "200.000") |
| 21 | En pantalla, la palabra que dice | memoria copy-con-las-palabras-del-guion | no | "100% GRATIS" (40,42-41,52) y él dice "100% gratuita" (41,00) |

## 3. Correcciones para la v7 (de más a menos impacto)

| # | Qué cambiar | Dónde en la v6 | Valor | Hoy | Referencia | Láminas |
|---|---|---|---|---|---|---|
| 1 | Volver a poner el arco del plano 34 y darle otro tamaño al corte seco | plano 34, 44,04-45,74 s | primera palabra a 9 cuadros o menos del corte; cara x1,3 o más contra el plano 33 (0,6 → 1,0 o 0,55) | 51 cuadros sin texto; el corte seco de 44,04 cambia la cara x1,18 (19,7 → 23,3 %) | Barsol: 0,75 s como máximo sin nada nuevo (v5 20260902, nueva 6) | `plano34_sin_texto.jpg`, `plano34_sin_texto_45s.jpg` |
| 2 | 13 cuadros con la palabra roja entera antes del primer cuadro de salida: roja entera en 3 cuadros y correr el corte | planos 13, 26, 32, 34, 6 | cortes a 15,93 (hoy 15,66), 34,97 (34,68), 43,13 (42,76), 46,03 (45,74), 7,37 (7,09); el texto del plano siguiente entra al cortar | ESCALAR 4 cuadros (planos 13 y 26), DECIR ~0, TI 8 | Barsol: 8 de 9 claves con 13 cuadros o más, mediana 16-24 (v4 20260807 y 20260814) | `segundo33_plano26.jpg`, `arco_plano13.jpg`, `espiral_plano32.jpg` |
| 3 | Texto dentro de la zona segura en todos los cuadros, también durante el empuje y el zoom de salida (escalar solo la imagen o recortar el texto a la zona) | planos 6, 9, 12, 14, 22, 24, 25, 30, 36 (7,0 / 10-11 / 14,5 / 16-16,5 / 27-27,5 / 29,5-31 / 32-33 / 39 / 48,5-49 s) | x 65-1015, y 270-1248; botón de 900 px de ancho como máximo (x 90-990) | 29 de 101 cuadros afuera; "implementar una" en x -11, y 92; ESTRATEGIA cortada; botón x 0-1063 | Meta Reels: libres 270 px arriba, 672 abajo y 65 a los lados (memoria zonas-seguras-meta-reels) | `zona_segura_v6.jpg` |
| 4 | Partir los bloques de imprenta en palabras, cada una con su t de `voz.json` | planos 11, 14, 22, 23, 24, 27, 30, 36 | ±2 cuadros (0,067 s) de la voz | entran 0,20-0,72 s antes ("escalar a más de" 0,72; "configurar tus" 0,42; "dólares al mes" 0,40; "con una" 0,36) | Barsol pone cada palabra en el cuadro en que la dice, 0-4 cuadros (v5 20260822, nueva 1) | `texto_antes_de_decirlo.jpg` |
| 5 | Nada de letra sobre el pelo: arcos a 40 px o más de la silueta; la manuscrita del plano cerca y "que se dedique" de un solo lado | planos 20 (23,56-25,15), 17 (21,35-21,82), 27 (34,68-36,06), 26 (final) | p5 letra-silueta 40 px o más; 0 % de letra sobre la persona; texto a 24 px o más de la línea del split | plano 20: 2,8-9,8 px y hasta 27 % sobre el pelo; plano 17: 100 % sobre el pelo; plano 26: 10,6-18,2 px al final | Barsol: p5 22-73 px y 0 px de letra quieta sobre el pelo (v4 20260822 par 05, v5 20260902 nueva 4) | `arco_plano20.jpg`, `manuscrita_plano17.jpg`, `segundo33_plano26.jpg` |
| 6 | Cámara que se mueve todo el plano (deriva continua, sentido alternado) | planos 7, 33, 30, 26, 11, 10, 8, 2, 32, 25, 20, 19, 15, 35 | 0,3-0,5 %/c de zoom o 2-3 px/c de paneo de punta a punta; nada quieto más de 10 cuadros; promedio del video 0,6 %/c | 37 % de cuadros quietos; zoom 0,25 %/c; paneo 1,26 px/c; plano 7 quieto 17 cuadros seguidos, 33 15, 8 y 30 13 | Barsol 8-35 % quietos, 0,61-0,78 %/c, 2,96-4,31 px/c (v5 20260822 y 20260824) | `mov2_planos.txt` |
| 7 | Menos whips y menos gigantes | whips de 1,79 / 4,25 / 7,09 / 8,38 / 12,27 / 16,96 / 23,56 / 27,80 / 34,68 / 38,51 / 41,52 / 45,74; gigantes de los planos 0, 3, 6, 12, 18, 22, 24, 28, 31 | whips 4 como máximo (2,4 cada 30 s), el resto corte seco con la cara x1,3 o más; gigantes 7 planos como máximo (sacar "100%" del 28, que repite el "100% GRATIS" del 31) | 12 whips (7,2 cada 30 s); 9 planos con gigante (5,4 cada 30 s) | Barsol 20260807: 3 whips en 28,6 s; gigantes 2,2-4,2 cada 30 s (memoria copiar-estilo-no-repetir-recursos) | `../../trabajo/plan.json` (lectura) |
| 8 | Letra de los arcos más grande; si no entra, cambiar de recurso (gigante detrás o palabra al pecho) | planos 8, 13, 20, 26, 32 | blanca 60 px de glifo o más, roja 90 o más | blanca 28-40, roja 35-60; plano 32: 28 y 35 | Barsol: arcos blancos 74-89 px (v5 20260814); "Hello" 90 px = 0,26 de la cara (v4 20260902) | `espiral_plano32.jpg`, `arco_plano20.jpg` |
| 9 | Contraste: "dólares al mes" fuera de los billetes y LANZAS fuera del brillo rojo | plano 24 (30,60-31,29), plano 5 (4,96-5,75) | blanca 4,5:1 o más (sobre el papel rojo liso, y 380 o menos); roja con ΔE 50 o más contra lo que la rodea | 1,72:1 (letra Y 229, fondo Y 159); LANZAS ΔE 22-37 | Barsol: "ten grand" blanca sobre rojo 9,5:1 (v4 20260824 par 06); la roja va sobre casi negro o claro (memoria rojo-sobre-rojo) | `contraste_peores.jpg` |
| 10 | Bajar los 6 efectos que pasan la regla y separar los impacto_grave | 17,16; 30,00; 36,06; 37,08; 42,76; 47,08 s | golpes -8 dB o menos contra la voz, whoosh -10; el mismo sonido no se repite en menos de 10 s | -6,2 a -7,2 dB; impacto_grave en 27,10, 30,00 y 36,06 | Premiere del 29/09: whoosh -10 dB, golpes -8 dB (memoria herasmedia-analisis-edicion) | `audio.py` (resultados arriba) |

Todas son de edición. Lo de rodaje sigue igual (primer plano fijo, cara ~23 %, ojos cerrados en los primeros 0,7 s).

Aparte, de menos impacto: "100% GRATIS" contra "100% gratuita" que dice él (40,42-41,52 s); PERMITIR 7-10 px debajo de y 1248 (28,5-29,0 s).

## 4. Archivos

En `chats-leandro/`: láminas `segundo33_plano26.jpg`, `arco_plano13.jpg`, `arco_plano20.jpg`, `espiral_plano32.jpg`,
`manuscrita_plano17.jpg`, `plano34_sin_texto.jpg`, `plano34_sin_texto_45s.jpg`, `texto_antes_de_decirlo.jpg`,
`zona_segura_v6.jpg` (rectángulo verde = zona segura), `contraste_peores.jpg`; datos `c2_medidas.json` (cara, cabeza y OCR
cada 0,5 s), `sincro.json` (texto contra voz), `rojo.json` (ΔE de cada letra roja), `mov2_planos.txt` (cámara por plano);
scripts `audio.py`, `mov2.py`, `caras_ocr.py`, `arcos_dist.py`, `letras.py`, `rojo.py`, `sincro.py` (corren sobre los
cuadros del scratchpad de esta sesión; para repetirlos, sacar cuadros del video con ffmpeg a `c2/` y `arcos/`).
