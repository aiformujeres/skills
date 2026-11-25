# Reglas propuestas

Se repiten en 2 analisis distintos o 3 veces. Entran al SKILL.md solo con el OK de Leandro; despues:
`python3 aprender.py regla <tipo>`.

## correccion (23 veces: cachetada, create content club, daniel do, dollar dorado, mateo di benedetto, motiondeen, tengo un plan, tiago lemos, zache seno)
- 2026-10-03 MotionDeen: Crítico v2: sacar a la persona sin poner nada en su lugar bajó el movimiento de 0,53 a 0,21 y subió el vacío. Al quitar cara en un estilo sin cara, reemplazar con algo que se mueva (gigante que cambia con la voz, objeto que gira, contador)
- 2026-10-03 MotionDeen: Estilo motion design sin cara (MotionDeen): la palabra gigante tiene que ser alta (27-48 % del alto) y pasar detrás de la cabeza tapando 20-30 %; arriba de la cabeza y chica no se parece. Con la fuente condensada, scaleY 1,3-1,8 desde arriba da el alto sin salirse de la zona
- 2026-10-03 MotionDeen: Crítica v5: una barra sola para tapar el borde recto del crudo se lee como parche (sola, nace en el aire, crece con el empujón). Si se tapa un borde con decorado, que sea parte de un sistema (de a dos, desde el borde del cuadro, fuera del empujón)
- 2026-10-03 Daniel Do: Con la zona segura de Reels (y hasta 1248) la palabra roja no puede llegar a la x-height de Daniel (0,46-0,60 caras) con la cara al 17-26 %: bajo el mentón quedan ~200 px. Se llega a ~0,26-0,38 en planos abiertos; en cerrados va al costado, partida por sílaba.
- 2026-10-03 Daniel Do: Prueba de estilo con texto alrededor de la cabeza: el techo de letra en anuncios lo pone la zona segura (y 1248) y el crudo de frente; en busto B (cara 26 %) la roja no pasa de x-height 0,17 de cara. Decirlo en el plan, no prometer la escala del orgánico
- 2026-10-03 Tiago Lemos: La meta es un 10 en nivel de edición: la nota se pone mirando la calidad de la edición contra el original (efectos, 3D, animaciones, detalles), no las medidas ni los chequeos. Una prueba que pasa la tarjeta y el chequeo puede ser un 1 (Tiago v1, 03/10). 'Fijate cómo llevar esta edición a que sea un 10... anotate eso'.
- 2026-10-03 Tiago Lemos: El look se copia sin perder la piel natural: subir contraste a lo del creador no puede pintar luces ni cambiar el tono de piel. La luz de borde agregada por código y el bokeh pegado detrás se leen falsos ('no se ve natural', Tiago v2, 03/10). Partir de la gradación ya aprobada de ese crudo y medir la piel (tono, saturación) contra el creador antes de mostrar.
- 2026-10-04 Zache Seno: Al bajar la cara (más abierto) el constructor achicó subtítulos de 80 a 60: perdía la firma 10/10 (palabra sola grande) por 3 puntos de cara. Volvió a 88. La firma pesa más que la escala cuando la escala es techo del crudo.

## error-kit (14 veces: ai for mujeres, casaubon, create content club, daniel do, dollar dorado, motiondeen, tanda 11 estilos, tiago lemos, zache seno)
- 2026-10-03 MotionDeen: Recorte de Apple (recorte_lote) deja el micrófono transparente: rellenar cada fila de la parte de abajo entre el primer y el último punto de la persona (no forzar opaco todo el ancho: pega el rectángulo del fondo). Erosión 5x5 saca el halo del pelo
- 2026-10-03 Daniel Do: Caja del crudo achicado: un fondo con el mismo video extendido (fillborders=smear 300 px + gblur 26, media resolución) puesto con la misma transformación que la cámara la borra; un fondo de pantalla completa sin alinear no (Daniel v3, 7 de 7 planos A)
- 2026-10-04 Zache Seno: medir_entrega.sh (copia de Julia) reusa control/<V> si ya existe: mide el render viejo. Renombrar o borrar la carpeta antes de volver a medir.
- 2026-10-04 Zache Seno: numeros.py letra_max_px no ve cifras sueltas (OCR no lee '50', '14'): la tarjeta dio 129 con un 50 de 416 px. Medir a mano o sumar detector de cifras.
- 2026-10-04 Zache Seno: chequeo.py 'clave entera antes de salir' suma entra_cuadros=8 fijo aunque el plan trae 'entrada' (golpe=2); validar ya la usa. Daba FALLA falsa en 4 claves que cortan con el plano. Parche en la copia de Zache: e.get('entrada', U['entra_cuadros']) (_kit_extra/chequeo_tapa/chequeo.py, respaldo .antes-entrada).
- 2026-10-04 Create Content Club: chequeo.py (efectos a tiempo) no contaba la salida de un gráfico como evento: el glitch_ruido de la salida del título (CCC lo hace, -17 a -23 dB) daba FALLA. Ahora cuenta f1 de los elementos con "sale" (ej. "glitch"); exportar.ts del proyecto CCC lo marca en el título. Copia vieja: chequeo.py.antes-sale.
- 2026-10-04 Create Content Club: Un efecto atado a una animación interna de una tarjeta (cascada de tildes) da FALLA si esa animación no va al plan: exportar el primer objeto de la cascada como imagen propia (caja separada de las otras, si no da 'textos que se cruzan').
- 2026-10-04 Tanda 11 estilos: Tanda de 11 estilos 03/10: el kit inventó cuadros en 10 de 11 chats (MotionDeen 1455 de 1506) y el color del cliente salió mal en los 11; la crítica vio los cuadros inventados solo en 2. Sin arreglar eso ningún estilo se parece por más vueltas

## arreglo (8 veces: jonatan loidi)
- 2026-10-15 Jonatan Loidi: Uniones entre tramos de 380-460 ms: recortar el silencio de cada punta del tramo a 0,07 s antes de comprimir pausas (plan_voz BORDE). Quedan ~0,14 s
- 2026-10-15 Jonatan Loidi: musica_bajo_voz no baja al subir la pista si el tope de crestas (PISO_LU) recorta: bajar MUS_LU y PISO_LU juntos. La mezcla dice 13,1 y la tarjeta 15,2 (unos 2 LU de diferencia)
- 2026-10-15 Jonatan Loidi: Temperatura y brillo fuera con el crudo de aula blanca: colortemperature=7000 + curves 0.5/0.47 sobre el render entero da brillo 0,23, temp -2,3, sat 27,6 sin subir la saturación (colorbalance la subía 6-15 puntos)
- 2026-10-15 Jonatan Loidi: seg_sin_corte alto con crudo de trípode: corte con zoom x1,1 en el arranque de subtítulo más cerca del medio de cada plano de más de 2 s (1,45 a 1,13). El mínimo de lectura de 0,45 s no debe pisar un tipeo
- 2026-10-15 Jonatan Loidi: Imágenes de IA gratis con ChatGPT Plus vía Codex CLI (codex exec '$imagegen ...' < /dev/null, ~1 min, 1024x1536). Tapan los tramos donde la cámara del crudo se va o queda de espaldas
- 2026-10-15 Jonatan Loidi: Manu estilo Loidi v5: el amarillo de Loidi es solo para palabras citadas en un diálogo actuado (Dac3cisRJ2X), no para el hook ni la cita final; los efectos de la v4 salían de 1-2 reels. v5 suma lo que se repite en los 4: doble click antes del b-roll, empuje espejado con desenfoque y whoosh entre secciones, palabra grande con golpe, énfasis palabra por palabra en 2 renglones, salto de recorte al entrar cada tipeo. Antes de cada versión, armar la tabla recurso por reel.
- 2026-10-15 Jonatan Loidi: Voz de micrófono de cámara (Manu en aula): medir el balance de bandas contra los stems vocals.wav de la referencia (_analisis/medidas/*/stems). Manu: graves 60-250 Hz unos 10-15 dB de más, 1-4 kHz 5 dB de menos, habla-pausa 10 dB (Loidi 13-27, mediana ~17). Demucs no separa nada (es eco de sala, no ruido). Arreglo con filtros: highpass 120+90, afftdn, expansor agate threshold 0.012 range 0.3 (eco entre palabras), EQ -5 dB a 160, +5 a 1500, +4 a 3000, de-esser, compresor. Queda dentro del rango de Loidi. Script: scripts/limpiar_voz.py de la prueba.
- 2026-10-15 Jonatan Loidi: Manu v6: al bajar el texto 80 px (pedido del cliente) tapaba los libros que muestra en mano. Al mover la altura del texto, mirar cuadro por cuadro los tramos con objetos en mano y dejarles su propia altura (Sub/Tipeo con y propio).

## medicion-sfx-falsos (6 veces: bradford marais, sankalp pandey, tengo un plan, tiago lemos, valentina covarrubias, zache seno)
- 2026-10-03 Bradford Marais: Bradford: el kit dio 19 efectos/min (16 en 50 s) y con espectro solo 2 son reales (whoosh 3,24 s y ding 35,24 s); el resto es fuga de voz o música. Confirmar cada efecto con espectro.py antes de copiar la densidad.
- 2026-10-03 Zache Seno: En Zache el kit cuenta ~59 efectos en 37 s, pero los reales a oído y onda son 12-15 (tics y un whoosh): el resto son golpes de la música a 113 bpm. Con música desde el s 0, el número de sfx del kit no sirve para comparar.
- 2026-10-03 Sankalp Pandey: sfx_min dio 113,5 en nuestro v1 con solo 10 efectos reales (cuenta golpes de la música). Los efectos se cuentan en la lista EF de mezcla.py.
- 2026-10-03 Valentina Covarrubias: Valentina: el kit marcó 13 efectos en 14 s; con espectro.py solo 2 reales (whoosh 1,60 y brillo 13,55), el resto son las campanitas del pad de música.
- 2026-10-03 Tiago Lemos: Tiago (03/10): linea_fondo.txt marco 31-41 golpes de musica a ~110 bpm en los 11 videos, que no tienen musica (canal sin voz 42-46 dB bajo la voz): eran eses de la voz y efectos, y por eso descartaba efectos reales. musica_bajo_voz_lu (15,8) medía los efectos. El detector de sfx vio 5 de 11 y el de cortes 2 de 7 (cambios de placa y titulos no contados).
- 2026-10-20 Tengo un Plan: Sonido contra las referencias de Tengo un Plan: 1 whoosh por video y un click (~4 kHz) o pop (~2 kHz) muy corto 12-16 dB bajo la voz en ~12 cortes por minuto. Nosotros: whoosh tan fuerte como la voz en cada b-roll. Arreglo en compleja2: click y pop alternados en 1 de cada 2 entradas, golpe grave solo en el primerísimo.

## control-cara-visible-mientras-habla (6 veces: casaubon comunicadores, clinica milos, john bucog, mateo di benedetto, tiago lemos, vlog chisme)
- 2026-10-03 John Bucog: John v5 (03/10): 'en el segundo 34 se ve medio raro'. Se paso el plano 'y si tu tambien quieres escalar' a contraluz (cara negra con un aro de luz azul alrededor, recomendado por 2 de 7 analistas) y la cara deja de verse mientras habla; ademas 'escalar' se desvanece. En la v4 aprobada el foco le iluminaba la cara. Regla: mientras habla a camara la cara se ve; silueta solo en planos sin voz o de 1-2 cuadros.
- 2026-10-09 Mateo Di Benedetto: Manu v4 (08/10) 1:06-1:07: la foto de arriba le tapó los ojos porque los cuadros nuevos de la v4 no tenían el recorte de la persona. Al cambiar tomas, regenerar el recorte y revisar cuadro por cuadro
- 2026-10-12 Casaubon comunicadores: Taller grabado con público (Joaquín Comar Y6/Y8, 11/10): cabezas del público tapan al orador o la cámara lo deja en el borde; se tapó con pizarra o con la diapositiva de la misma frase.
- 2026-10-27 Vlog chisme: Vlog chisme (27/10): el subtítulo tapaba la cara en 7 de 11 clips y el acento del título tocaba la línea de arriba; en Brasil 1 el título tapaba la boca. Se rehicieron todos; chequear cara y acentos en cada clip de la tanda, no en uno.

## prueba-sacar-errores-y-retomas (6 veces: casaubon, casaubon comunicadores, create content club, mateo di benedetto, motorrader, tiago lemos)
- 2026-10-09 Mateo Di Benedetto: Manu v3 (08/10) 1:05: se usó una toma con arranque en falso ('No... lo cambies') que dice lo contrario; había otra toma de corrido. También 1:09 'tu' arrastrado y 1:12 inspiración fuerte. Leandro: 'los cortes tienen que ser perfectos; si queda mal, no lo pongas'
- 2026-10-11 Casaubon: Tanda bootcamp (10/10, clip de Mara): sacar los tartamudeos 'en en' y 'de de de' dejó uniones sin aire (❌ en el control); se volvió al corte limpio y quedó anotado como duda. Límite de la regla: si la muletilla o el tartamudeo está pegado a la palabra, se deja antes que un corte feo (igual en otro clip: 6 muletillas movidas a silencios reales, 2 dejadas).
- 2026-10-12 Casaubon comunicadores: Clips taller Joaquín Comar (11/10): 'más dinámicos, el principio y los cortes; hay muchos E que no quiero'. Groq borra los 'eh/em/este' del texto, así que cortar por transcripción no los ve: buscarlos en el audio (Y1 tenía 28). Pausas mucho más cortas.

## veredicto (6 veces: dollar dorado, jonatan loidi, tengo un plan compleja)
- 2026-10-15 Jonatan Loidi: v4 Manu el mensajero: 'hay que mejorar un montón los efectos, todo'; el amarillo Loidi lo usa en una circunstancia especial, no todo el tiempo; revisar que se compare contra los 4 reels y no uno solo
- 2026-10-15 Jonatan Loidi: v5 Manu el mensajero: a Manu le encantó y lo sube hoy; le gustó cómo se usaron las imágenes. Correcciones: sacar todo el amarillo (solo letras blancas), música un poquito más baja, color más natural con mejor exposición y menos filtro (el gris oscuro estilo Loidi no le gusta en su cara), voz más linda (grabada con el micrófono de la cámara en un aula), texto un poco más abajo. Lo que pide el cliente manda sobre copiar al creador.
- 2026-10-16 Jonatan Loidi: Manu v6: Leandro 'se escucha peor que antes el audio'. La voz limpiada para igualar el espectro de los stems de Loidi (afftdn + compuerta/expansor + EQ +5 dB + loudnorm) suena peor que la voz cruda. Igualar números contra stems de Demucs no sirve para la voz: con micrófono de cámara, solo retoques suaves (highpass 80, -3 dB en 220, +2 en 2,8k, compresión 2:1) o una herramienta de mejora de voz con IA; nunca reducción de ruido + compuerta a ciegas.
- 2026-10-16 Jonatan Loidi: Manu v6b: Leandro la elige sobre la v5 (voz cruda). Voz de micrófono de cámara: retoque suave (highpass 80, -3 dB en 220 Hz, +2 en 2,8 kHz, compresión 2:1) gana a la cruda; la limpieza fuerte (v6) perdía contra las dos.
- 2026-10-19 Tengo un Plan compleja: Tengo un Plan compleja v1 (08 Manu, 19/10): 1 de 10, 'es un asco'. Hecha con PIL desde un solo plan de eventos, b-roll de stock genérico de Mixkit, tarjeta chica sobre negro, mucho podcast solo con zoom. Rehacer comparando cuadro a cuadro contra las 3 referencias antes de mostrar.
- 2026-10-25 Dollar Dorado: Leandro sobre la prueba horizontal Dollar Dorado (clip 01 de Pri) y la v2 del 06: 'falta mucho contenido en stock' (b-roll) y 'las animaciones no sé si las tenía hechas'. Sin stock del cliente hay que usar b-roll de internet. Coincide con el juez (4 y 5,5): lo que falta es cambio de plano

## control-corte-palabra-entera (5 veces: casaubon, casaubon comunicadores, mateo di benedetto, vlog chisme)
- 2026-10-09 Mateo Di Benedetto: El control de cortes solo medía silencio en el corte, no si la palabra arranca y termina entera ni si suena natural: dio por bueno 1:05 de Manu. Detector nuevo (kit cortes 08/10) halló 9 de 9 malos en Manu v2 y 20 de 32 cortes que comen el final de palabra en el anuncio Heras del 28/09. Sin corte limpio no se entrega
- 2026-10-11 Casaubon: M3-01 Malú (10/10): el detector (cortes/chequear_cortes.py) marcaba ❌ en 'tienda.' y era falsa alarma: con el prompt fijo que le pasaba al transcriptor, no transcribía nada de una voz clara y lo leía como silencio. Arreglado; calibrado contra los 30 cortes de Manu: mismos 30 veredictos, sigue atrapando los 8 malos. Además control temprano apenas sale el audio (17 s) encuentra el ❌ unos 25 min antes que el control final.
- 2026-10-12 Casaubon comunicadores: Joaquín Comar (11/10): muletillas pegadas a la palabra siguiente ('O sea,', 'Ejemplo,') no se cortan sin comerse el principio de esa palabra; quedaron 2-5 por video y se avisaron.
- 2026-10-16 Casaubon: AI for Mujeres 15/10: al afinar los cortes a 0,08 s se comieron finales de palabra ('Flow.', 'Granola.', 'dictar,'). Afinar pausas pide volver a chequear que cada palabra termine entera.
- 2026-10-27 Vlog chisme: Vlog chisme Brasil (27/10): con ruido de boliche los cortes se comían el principio de palabras. Con fondo ruidoso, afinar cortes por audio y revisar cada arranque.

## error (5 veces: jonatan loidi, mitxel gonzalez, tengo un plan)
- 2026-10-15 Jonatan Loidi: Groq puede marcar una pausa de 430 ms que no existe (Y | esto) al cambiar solo la música: ante un pausas350 que sube sin tocar la voz, medir la energía de voz_corte.wav antes de corregir
- 2026-10-20 Tengo un Plan: El AAC sube el pico ~0,3 dB sobre lo nivelado: el wav dio -1,2 dBTP y el mp4 -0,9 (09 Manu, 20/10). Arreglo sin re-render: volume +0,5 dB y alimiter 0.76 sobre el mp4 final con -c:v copy (copia celular 128k: +1,1 dB y 0.72). En zsh, ${L} entre llaves antes de ':' o se come el modificador.
- 2026-10-20 Tengo un Plan: Texto de b-roll encima de la cara (09 aeropuerto, texto_y 420). compleja2.py ahora detecta caras (Haar) en el primer cuadro y pasa el texto a la otra mitad.
- 2026-10-20 Tengo un Plan: Whisper fusiona muletillas con la palabra de al lado ('me' 2679,08-2680,50 tapaba un 'no'; 'Que' tapaba un 'eeee' de 0,5 s): el control de muletillas no las oye. Medir energía a 50 ms en las uniones y arreglar los tiempos en una copia de la transcripción. El verificador además cortó 'mucho más que' (salida forzada con 'salida').
- 2026-10-31 Mitxel Gonzalez: Mitxel 31/10: la voz se midió en mono y la música salió 12 LU abajo en vez de 9. Pasar la voz a estéreo antes de medir y mezclar.

## medicion-reacomodo-como-corte (4 veces: bradford marais, sam lee, sankalp pandey, vlog chisme)
- 2026-10-03 Bradford Marais: Bradford: el kit contó como corte un reacomodo (el gráfico se achica a 0,58 y sube en 13 cuadros); cortes reales 13 (15,5/min) contra 16,7 del kit. Contar cortes de escena a mano en la tira.
- 2026-10-03 Sankalp Pandey: El kit cuenta doble cada barrido lateral de 6 cuadros (1,70/1,77 y 5,77/5,83): cortes_min da 21,5 cuando los reales son ~19, y al reel de Sankalp le da 37,8 por ~30 reales. Contar cortes a mano en los tramos con barridos.
- 2026-10-03 Sam Lee: Sam Lee v4: el constructor dio plano máximo 3,83 s contando como cambio un empuje x1,08 que no se ve; el kit midió 5,6 s. Un cambio de encuadre cuenta como corte solo si es ≥x1,2 o de lado.

## prueba-cuadros-sueltos-en-cortes (4 veces: casaubon, gael troncoso, valentina covarrubias, vlog chisme)
- 2026-10-03 Valentina Covarrubias: Valentina v1-v2: tiempos de recursos redondeados (13,47, 19,37, 48,27) dejaban 4 cuadros sueltos de 1 cuadro. Pegar inicio y fin de cada recurso al cuadro exacto del corte (c / FPS), pasar de tiempo a cuadro con round() y no int() (1003/30 daba 1002), y recorrer los N cuadros buscando tramos de 1 antes de renderear.
- 2026-10-05 Gael Troncoso: Gael v4: en cada corte quedaban 3-4 cuadros casi negros porque la salida terminaba antes de que entrara lo nuevo. Arreglo en la pieza comun de entradas/salidas: solapar salida y entrada. Revisar el cuadro de cada corte antes de mandar.
- 2026-10-16 Casaubon: AI for Mujeres 15/10: al recortar más fino, un corte nuevo dejó un parpadeo de cámara de 0,15 s (09) y de un cuadro (08); también aparecieron en 13, 14 y 07. Tras recortar, buscar tramos de cámara más cortos que unos cuadros.
- 2026-10-27 Vlog chisme: Vlog chisme (26/10): quedó un cuadro suelto de otra toma en el s 44 y dos saltos seguidos en el s 20; el primer arreglo no tocaba el salto. Revisar cuadro por cuadro cada corte después de arreglar.

## prueba-arreglo-que-rompe-otra-cosa (3 veces: ramiro cubria, sankalp pandey, valentina covarrubias)
- 2026-10-03 Sankalp Pandey: El empuje de página (zoom de 1,0 a 1,08) se aplicó al cuadro con el texto incluido y sacó 4 textos de la zona segura. El empuje va a la hoja y los recortes, no a la capa de texto.
- 2026-10-03 Valentina Covarrubias: Valentina v2-v4: levantar sombras hacia violeta subió también el negro (43 contra 4-6 de ella, contraste 31,7); la máscara de 'lo azul' para aclarar el fondo tiñó la remera azul marino (b* -13 a -36). Arreglo: piso de luminancia en la máscara (lum > 0,06), punto negro al final y la subida solo arriba del mentón según el encuadre.
- 2026-10-07 Ramiro Cubria: Ramiro Cubria (07/10): la v2 del Wan local con lo aprendido de Seedance mejoró la boca pero aparecieron ojos de dibujito y labios rojos: quedó peor que la v1. Por eso cada mejora en su carpeta y la original congelada para volver atrás (pedido de Leandro).

## anuncio-musica-distinta-sin-derechos (3 veces: casaubon, create content club, mateo di benedetto)
- 2026-10-09 Mateo Di Benedetto: 08/10 Leandro lo repite para todas las skills (Mateo, franja, comunicadores): música distinta por video, sin copyright, que encaje, y volumen que se oiga sin tapar la voz
- 2026-10-11 Casaubon: M3-01 Malú (10/10): la música del clip era la misma del CTA que va pegado al final; se cambió y la pista elegida quedó anotada en la tanda para que los otros 7 chats no la repitan (una pista distinta por clip, sin derechos, p. ej. mixkit).

## prueba-crudo-hdr (3 veces: ai for mujeres, motorrader)
- 2026-10-17 AI for Mujeres: AI for Mujeres 06-22 (16-17/10): crudos del iPhone en HDR (HLG) salian lavados y la piel palida porque se pasaban a SDR sin convertir color. Leandro: 'siempre a la hora de editar fijate primero en que formato esta el video'. Arreglo: ffprobe color_transfer; si es arib-std-b67/smpte2084, VideoToolbox a bt709 (p010le si es de 10 bits, la version de 10 bits fallo el primer intento con el 07).
- 2026-10-18 AI for Mujeres: AI for Mujeres (17/10), tras ver el 06 corregido: 'siempre a la hora de editar te fijes primero en que formato esta el video, porque si lo graban en HDR sin querer...'. Pidio corregir el color de los 17 (06-22) y resubir. Chequear HDR antes de editar, siempre.

## prueba (3 veces: dollar dorado)
- 2026-10-25 Dollar Dorado: El juez contra 10 originales baja la nota respecto de contra 1 (5,0 a 4): con un solo original el parecido de texto pesa de más; contra 10 se ve lo que falta de verdad (ritmo de planos). Juzgar siempre contra 6-10
- 2026-10-25 Dollar Dorado: Crudo horizontal 16:9 en la franja de Toni (1080x608): entero a escala 1,0 deja 225 px de aire al lado de la cara y no entra ninguna palabra larga a 40 px. Reencuadrar adentro de la franja (escala 1,3-1,5 anclada al borde opuesto a la persona) y medir antes dónde cae el pelo y qué hay del otro lado (un iPad blanco con texto veda ese lado)
- 2026-10-25 Dollar Dorado: Franja de 608 px: serif 84 no entra (72), chico 44, los grandes se miden con el ancho real de la fuente (PIL), no con 0,6·len. Los cortes de toma del crudo tienen que coincidir con un cambio de nivel de punch-in o se leen como salto

## aprendizaje (3 veces: dollar dorado)
- 2026-10-25 Dollar Dorado: B-roll gratis sin cuenta: mixkit.co (licencia libre, sin atribución). Las páginas de tag dan 429 si se piden seguido (esperar 15-20 s entre páginas, cachearlas en broll-sin-copyright/paginas/); los mp4 de assets.mixkit.co bajan sin límite (1080p ~35 MB). No hay búsqueda por palabra: solo 91 tags. Firecrawl sin créditos, no contar con él.
- 2026-10-25 Dollar Dorado: B-roll de stock para copiar a un creador: elegir clips que muestren la frase y parezcan la vida de alguien (ventanilla, agenda, depto, auto, pantalla), nunca 'clima' (atardeceres, siluetas, cielo) salvo uno; y desaturarlos a lo del creador antes de medir. Mixkit tiene mucho atardecer y poco 'vida real'.
- 2026-10-25 Dollar Dorado: Grade con stock de internet: unificar no es desaturar todo. El stock gris se ve de banco; va a sat 35-45 con teal y naranja suave y brillo 0,20-0,25. Para que la camara no salte contra el stock, bajar luces del fondo de la persona (pared, ventana) con curva, no subir el stock hasta quemar.

## control-verificar-lo-que-importa (2 veces: john bucog, julia)
- 2026-10-01 John Bucog: Verificar con agentes solo las correcciones de más impacto: en John v3 se verificaron 6 de 46 y se quejó de lo lento.
- 2026-10-03 Julia: ERROR MÍO: al parchar la copia del chequeo metí un método en medio de PlanX.__init__ y 19 chequeos del plan salieron 'no medido' (boca, cara, voz sin texto, tiempos). Dije '0 FALLA' sin mirar esa columna. Regla: después de tocar el chequeo, el número de 'no medido' tiene que ser el mismo que el del original; si sube, no vale.

## ia-parpadeo-medido-y-suavizado (2 veces: inmenta, ramiro cubria)
- 2026-10-02 inmenta: Inmenta v4 'tiene un parpadeo': medir |f(n)-(f(n-1)+f(n+1))/2| por zona en % del brillo contra el crudo; arreglo: máscara promediada en el tiempo pesada por parecido, IA 24->30 cps con flujo óptico, objetos fijos con alfa duro. Contorno 7,1 -> 2,9 % (crudo 2,7).
- 2026-10-08 Ramiro Cubria: Video YouTube IA v2 (08/10): 'son unos parpadeos que tienen' en la animación voxel por código; se arregla sobre la v2 para la v3

## control-ritmo-cortes-y-plano-maximo (2 veces: inmenta, sam lee)
- 2026-10-03 Inmenta: Inmenta v7: un corte extra para acortar el plano largo dejo 33,6 cortes/min y plano maximo 2,7 s, fuera de rango por los dos lados. Mirar las dos medidas juntas antes de sumar cortes.
- 2026-10-03 Sam Lee: Con un solo ángulo y 3 piezas por plano como mínimo, el plano más largo del 06 no baja de 9,4 s (la pieza 14 sola dura 5,5 s): plano_max_s y planos_8s_pct contra un creador de muchas tomas (Sam 3,6-9,2 s) son techo del crudo. Repartir los reencuadres más parejo baja el máximo (12,9 a 10,4) pero sube seg_sin_corte (5,4 a 6,7): la tarjeta lo marca como empeorado.

## prueba-efecto-sin-mirar-el-archivo (2 veces: create content club, sankalp pandey)
- 2026-10-03 Sankalp Pandey: Coloqué riser_reverso (10,1 s, pico al principio) y tecleo_celular (pico a los 3,6 s) por su pico sin recortarlos: el riser sonó 10 s bajo la voz y el tecleo 3,6 s antes de su rótulo. Antes de usar un efecto, mirar su largo y su pico; mezcla.py ahora acepta desde/dur/alinear.

## prueba-tarjeta-crece-con-filas (2 veces: bradford marais, tiago lemos)
- 2026-10-03 Bradford Marais: Bradford v4: una tarjeta de 3 filas que nace con su alto final queda 2/3 vacía casi 1 s. Que crezca hacia abajo con cada fila (borde de arriba fijo), como las filas de Bradford.

## prueba-pieza-sola-en-panel (2 veces: bradford marais, formatos ig manu)
- 2026-10-03 Bradford Marais: Bradford v4: una partida con un rombo solo 1,2 s ya se ve quieta. Ninguna pieza sola más de 0,6 s: barras que suben, tilde, fila de puntos (gráfico genérico, sin texto inventado).
- 2026-10-19 Formatos IG Manu: 19/10 formatos IG Manu (C y D): el juez marcó paneles que entran vacíos o con título solo esperando (tipeo en negro 1 s, renglones vacíos). Arreglo: el título y el primer elemento entran con el corte; C subió de 6,5 a 7,5 y D de 7,5 a 8 con esto y otros cambios.

## prueba-constructor-nuevo-por-vuelta (2 veces: formatos ig manu, julia)
- 2026-10-03 Julia: Reusar con SendMessage al constructor de la v3 para la v4 lo dejó sin contexto antes de editar (161 mil tokens). Cada vuelta, constructor nuevo con un estado escrito; leer solo las partes del código que se tocan.
- 2026-10-19 Formatos IG Manu: 19/10 formatos IG Manu: los 4 constructores se cortaron a ~151 mil tokens antes de terminar (A 3 veces). Lo que funcionó: un agente nuevo que retoma desde ESTADO.md, con disciplina de contexto (grep/sed, salidas a archivo, cuadros en hojas) y una lista corta de lo que falta. Mejor: un agente por etapa (corte, render, control) desde el arranque.

## alcance-rutina-no-lanza-chats (2 veces: julia, sam lee)
- 2026-10-03 Julia: Un chat arrancado por una rutina no puede correr run_scheduled_task (el hook lo bloquea en sesiones desatendidas): la tarea del chat siguiente queda creada y Leandro tiene que apretar Ejecutar ahora. Anotarlo en TANDA.md y avisarle en la entrega.
- 2026-10-03 Sam Lee: Tanda rehacer estilos (03/10 21:37): el chat 05, que corre como rutina, tampoco pudo arrancar el chat 10 (run_scheduled_task: 'unavailable in unattended sessions'). El paso 6 de la orden (lanzar el siguiente de la cola) solo anda desde un chat abierto a mano; si no, Leandro aprieta 'Ejecutar ahora'.

## medicion-haar-no-ve-caras-voxel (2 veces: ramiro cubria, sam lee)
- 2026-10-03 Sam Lee: Las caras con Haar no sirven en los 16:9 de Sam Lee (falsos positivos en planos generales): con_cara_pct y cara_pct de sus videos se revisaron en las hojas. Usar Apple Vision o mirar la hoja.
- 2026-10-07 Ramiro Cubria: El detector Haar del kit no ve caras voxel ni de personajes animados (cara 9-11 % cuando el personaje ocupa mucho mas). Con personajes generados, la cara se mide en las hojas de cuadros o recortando con PIL, y cara_pct del banco no sirve para comparar

## alcance-menos-versiones-por-cta (2 veces: create content club, tiago lemos)

## prueba-sin-cuadro-congelado (2 veces: create content club, vlog chisme)
- 2026-10-27 Vlog chisme: Vlog chisme (27/10): el congelado en blanco y negro del remate 'queda horrible' y se sacó de los 16 clips. Segundo caso tras CCC: a Leandro no le gustan los cuadros congelados como recurso.

## prueba-fotos-estilo-pinterest (2 veces: casaubon comunicadores, mateo di benedetto)
- 2026-10-09 Mateo Di Benedetto: Manu estilo Mateo (08/10): el cliente aprueba la edición pero no las fotos (solo 20 % le sirven); pide fotos estilo Pinterest, buscadas por nosotros, en vez de imágenes de arte genéricas. Elegir material con la estética del cliente, no solo la forma del creador

## prueba-captura-horizontal-sin-agrandar (2 veces: casaubon, casaubon comunicadores)
- 2026-10-11 Casaubon: AI for Mujeres M3-01 (10/10), Leandro: 'si extendés mucho las imágenes se va a ver mal el video. Se tiene que ver con la misma calidad, con la mejor calidad posible. Y entender perfectamente todo'. En 10 pruebas de plan, 5 de 6 agentes agrandaron una captura horizontal (diapositiva/Zoom) como b-roll y queda mal: la receta corta de casaubon ahora lo prohíbe; las diapositivas van en contain, no cover, y sin b-roll si no hay material vertical.

## control-bordes-del-clip-fuente (2 veces: casaubon, formatos ig manu)
- 2026-10-11 Casaubon: Tanda bootcamp AI for Mujeres (10/10): unos 10 de 25 clips llegaron de clipear-podcast con palabras comidas en los bordes ('le me-tí', 'creo', 'tiem-', 'plo, el ADN', 'plataformas', 'Por', 'exacto', 'voz', 'manejo de cuenta', 'report'). Cada chat tuvo que rehacer el clip desde la grabación de la clase (con copia del anterior en _antes-bordes). Chequear los bordes del clip fuente al recibirlo y al cortarlo en clipear-podcast, con el mismo detector de cortes.
- 2026-10-19 Formatos IG Manu: 19/10 formatos IG Manu: el 4K del Podcast 28 ya viene editado (multicámara con cortes), no es una cámara fija; leerlo entero tarda mucho: sacar solo los tramos con -ss antes de -i. Quién habla: por f0 (Manu 97-110 Hz), los canales L y R son iguales y la boca de perfil no sirve.

## prueba-color-no-oscurecer (2 veces: formatos ig manu, gabriel álvarez)
- 2026-10-18 Gabriel Álvarez: Gabriel Alvarez (17/10): 'le cambiaste demasiado la tonalidad... me veo muy oscuro'. Al igualar el color a la referencia no bajar el brillo de la persona; pidio la v4 'un poquito mas claro'.
- 2026-10-19 Formatos IG Manu: 19/10 formatos IG Manu (A y D): crudos SDR del podcast y del aula salían grises o verdosos al lado de la referencia. Igualar las cámaras entre sí, curva S suave y sacar el verde de la piel, midiendo R/B y G/R en la cara contra la referencia; con más fuerza la piel se pone naranja. Nunca viñeta.

## control-musica-pulso (2 veces: tengo un plan, whitepaper)
- 2026-10-20 Tengo un Plan: Elegir música solo por menos golpes agudos dio sci-fi-score: 89 BPM, casi sin ritmo. Las referencias de Tengo un Plan tienen batería a 122-143 BPM, oscura. Regla en compleja2: tema tenso con pulso >= 0,4 y 115-150 BPM, más el filtro de agudos de -6 dB desde 3,5 kHz. Con la música al máximo que permite el peor 10 % >= 10 LU, el kit da 14-15 LU bajo la voz (referencias 11,1).
- 2026-10-24 Whitepaper: Whitepaper 23/10: la música se eligió solo por mediciones (BPM, estilo, LU), sin oírla; Leandro preguntó si se parecía y no supimos decir. Antes de entregar música elegida por números, armar un audio de 1 min para comparar de oído (12 s de 3 referencias + 12 s de 3 nuestros).

