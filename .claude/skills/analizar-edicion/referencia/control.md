# Lo que mira Leandro (checklist de la prueba y de la tarjeta de control)

Sale de lo que dijo en 53 chats (660 mensajes, 25 al 30/09), de las pruebas John, Barsol, Casaubon, Inmenta, Mateo y
capas, y de las memorias. Fuentes enteras en `fuentes/`. La palabra que más repite: **fluido** (6 chats).
Cada regla: qué · número · cómo se mide (columna de `numeros.py`, script o a ojo con la lámina) · de dónde salió.
Antes de mostrar una prueba, repasar **todas**; la tarjeta mide lo que él ya marcó (Barsol v6: `revisar.sh` no vio el
plano vacío ni el botón que se salía). La tarjeta se corre sobre el **archivo que se entrega**, y sus promedios no ven
los defectos puntuales que él sí ve (un texto, un sonido, un segundo): eso va en el §12, por evento.

## 1. Escala y encuadre (primero esto, después los recursos)
- **Escala antes que recursos**: cara, texto y luz en el rango de la referencia. John v1 tenía los recursos con la cara al
  99,6 % del tiempo y 518 px (John 13 %, 70-280 px) · `cara_pct`, `con_cara_pct`, `texto_area_pct` · John 30/09.
- **Ni chico ni transparente**: con el recuadro a 620 de alto, "demasiado chico"; a 60 % el busto flotaba. Piso
  práctico ~75 % y cara de 17 % del alto o más · `cara_pct` · capas 30/09, Mateo v2 02/10.
- **Se mueve el texto, nunca a él**: no subir ni cortar la cabeza para hacer lugar · a ojo, cabeza entera bajo y 270 ·
  Premiere 29/09.
- **Cada corte cambia el tamaño x1,3 o más** (x1,16 se lee como salto; 0,6 contra 0,74 se ven iguales) · encuadre por
  plano · Barsol v5-v6.
- **Techo del crudo**: agrandar al cliente por encima de ~0,9 lo ablanda. Con primer plano fijo, avisar antes: "cabeza
  parlante muy bien editada". Se mide antes de editar: cuadros repetidos, cuadros reales por segundo, cara en % del
  alto y brillo · `kit/crudo.py` · regla del 03/10 (el crudo del cliente repite 1 de cada 5 cuadros: se descubrió 3 veces).

## 2. Fluido (no es "menos cosas")
- **La imagen se mueve dentro del plano**: John 10-43 % de cuadros con movimiento real, nuestra v2 9 %; ningún tramo
  quieto de más de 10 cuadros; deriva de 0,3-0,5 %/cuadro de zoom o 2-3 px/cuadro de paneo · `movimiento`, a ojo en
  tiras · memoria `fluidez-no-es-densidad`.
- **Un solo foco**: texto en 3 lugares o más en menos del 10 % de los cuadros (John ~9 %, nuestra v2 30 %) ·
  `textos_a_la_vez`.
- **Palabras por corte, solo la clave animada** (la v2 de John animaba 42 de 45) y **la palabra sigue moviéndose** al
  entrar (John 42-85 % del tiempo, nosotros 17 %).
- **Nunca voz sin texto más de 0,6-1,1 s** (plano 34 de Barsol v6: 1,70 s vacío porque un arco no entró y no se
  dibujó: si un recurso no entra, hace falta uno de respaldo).
- **Uniones parejas**: mediana ≤0,16 s, máximo 0,32 s; "los cortes no están tan fluidos" a 0,34-0,43 s · memoria
  `cortes-fluidos-uniones-parejas`.
- **Fotos de IA con zoom son una presentación**: 87 % del fondo quieto. Separar capas con paralaje.

## 3. Texto: tamaño, lugar y tiempo
- **Letra de 40 px o más en todo** (no solo el subtítulo; arcos de Barsol v6 de 28-40 px). Si no entra, se cambia de
  recurso · `subtitulo_px`, `letra_min` a ojo · edicion-heras.
- **Subtítulo bajo el mentón, nada sobre boca ni cara**: texto de adelante a 30-40 px de la caja de la cara · OCR contra
  cara (`vs_cara` en `textos.json`) · tanda el cliente 29/09.
- **Zona segura en todos los cuadros**, también durante el empuje y el zoom de salida, y tarjetas, flechas y botones
  (Barsol v6: 29 de 101 cuadros afuera) · `texto_fuera_zona_pct` (el OCR no ve tarjetas ni texto curvo: lámina con el
  rectángulo pintado).
- **El texto entra con la palabra, nunca antes**: ±2 cuadros; un bloque de varias palabras se arma de a una (9 bloques
  de Barsol v6 entraban 0,2-0,72 s antes) · `sincro` texto contra voz · John 30/09 "a destiempo".
- **Tiempo de lectura**: cada texto 0,4 s o más; la clave entera 13 cuadros antes del primer cuadro de salida; dos cosas
  a menos de 0,3 s se leen "muy rápido" · OCR t_in/t_out · rebobinar 27/09, John 30/09.
- **En pantalla, la palabra que dice** ("100% GRATIS" contra "gratuita") · memoria `copy-con-las-palabras-del-guion`.
- **No inventar textos que el crudo no dice** (Devin 02/10: "sacá los textos inventados": notificaciones, "TU AGENDA").
- **Nada de casilleros fijos** (19 de 24 rojas en 3 lugares) ni texto girado 90° ("lomo de libro").
- **Jerarquía**: la clave 1,6-2,8 veces el conector; dos pesos.

## 4. Texto y cabeza
- **Lo que rodea la cabeza la sigue cuadro a cuadro** y no la toca: letra a 40 px o más de la silueta, 0 % sobre el pelo
  ("el del segundo 33 se ve muy mal", "los textos siguen de forma más orgánica") · Barsol 30/09.
- **Detrás de la cabeza** tapa 10-25 % de las letras (máximo 40 %), solo palabras de 6 letras o más, nunca números (el
  "+50" no se leyó), a la altura de la frente.

## 5. Color y contraste
- **Ninguna letra se pierde**: roja con ΔE ≥50 contra el fondo; blanca 4,5:1 · memoria `rojo-sobre-rojo-medir-contraste`
  ("sobrepone rojo con rojo"). Manda el ΔE, no la luminancia: el naranja de John v2 dio ΔE 31 y 1,85:1 y se rechazó; el
  azul del set de John da ΔE 99 y solo 2,0:1, y DELEGAR y CONVIENE en rojo pasaron en la v3 ("todo lo demás me
  encantó", 02/10). Con ΔE 30 de umbral el naranja pasaba.
- **Sin halo de color** alrededor de él (delata el recorte) y **cara no mucho más clara que el fondo**.
- **Color de la referencia**: brillo, contraste, saturación y temperatura en rango · columnas de color. Ojo: la
  temperatura global mezcla set y gradación; si queda FUERA, mirar piel contra fondo antes de corregir ("no es por la
  pared").

## 6. Transiciones y repetición
- **Transición de 1-2 cuadros** y el plano que sale ya se mueve antes del corte.
- **Destellos**: tope de brillo 0,6; un solo cuadro >0,8 en todo el video.
- **Contar recursos cada 30 s contra la referencia** y repartir como ella ("el mismo recurso veinte veces"; whips 12 en
  50 s contra 3 en un video entero de Barsol) · memoria `copiar-estilo-no-repetir-recursos`.
- **Entre anuncios de una tanda**: arranques distintos, música distinta, un recurso estrella por anuncio ("son todos muy
  parecidos, dentro del estilo deberían haber matices").
- **Revisar el último cuadro de cada plano**, con y sin texto, no solo el de la palabra.

## 7. Sonido
- **Música 12-16 LU bajo la voz**, un solo rango: el de `preferencias.json`, medido con el kit sobre música + efectos ·
  `musica_bajo_voz_lu`. La v4 aprobada da 15,5 (con tope 15 daba FUERA); los 13,5 aprobados el 30/09 eran la música
  sola mientras habla. A 7-10 "bastante fuerte", más baja "muy bajita". La misma mezcla dio 11,8 LU con la música sola
  y 8,0 con los efectos. Apuntar al medio (13-14): pedida a 16, el kit midió 16,8.
- **Hook sin música** (Heras: 7 de los 8 más vistos) pero con sonido en cada gigante.
- **No quedarse callado**: la voz solo hace pausa con música debajo; 0 silencios muertos de 150 ms o más ("cuando dice
  10 negocios se queda medio callado") · `silencio_muerto`.
- **Efectos debajo de la voz**: golpes 8 dB abajo, whoosh 10 ("el whoosh suena muy fuerte, no se entiende lo que
  dice"). Cada efecto colocado por su pico, no por su comienzo (25 de 58 sonaban tarde).
- **Efectos que no se repiten**: cada sonido 5 veces como máximo, nunca dos iguales seguidos, el mismo no en menos de
  10 s; 27-33 en 50 s "mejoró una guasada", 72-88 "se repiten demasiado" (Barsol y John).
- **Una sola música** desde el golpe del hook, con huecos antes de los remates; distinta por anuncio; sin derechos
  (Pixabay, Mixkit, biblioteca de YouTube).
- **Mezcla a -14 LUFS, pico bajo -1 dBTP, sin negro al final** (el negro parpadea cuando Reels repite).

## 8. IA
- **La IA pone fondo, objetos o manos; la cara y la voz son las reales** ("el hook se ve muy falso", John 30/09 e
  Inmenta 01/10). Si hay IA sobre él, medir **la boca** contra el crudo (≥0,9), no la cabeza · memoria
  `fondo-ia-con-cara-real`.
- **Nada de IA multiplicando objetos** ("muchos celulares, queda muy feo") ni voz clonada.
- **Parpadeo**: el borde del recorte y las capas semitransparentes no titilan (Inmenta v4 "tiene un parpadeo"). Se
  mide lo que va y vuelve, |f(n) - (f(n-1) + f(n+1))/2|, por zona y en % del brillo del lugar (si no, lo más claro
  parece parpadear más), contra el crudo: contorno, cara, remera, micrófono, manos. Arreglos: máscara de Vision
  promediada con 2 cuadros a cada lado pesando cada vecino por cuánto se parece la imagen; video de IA a 24 cps
  interpolado a 30 con flujo óptico (no repetir el cuadro cercano); objetos fijos (micrófono) con alfa duro; ganancias
  que dependan del brillo decididas sobre la imagen desenfocada (Inmenta v5: contorno 7,1 → 2,9 %, crudo 2,7).
- **Que no se note el recorte** (Inmenta v5 "el recorte se nota demasiado"): (1) la luz de la cara contra la del fondo,
  diferencia de L* entre mejillas (crudo de cuarto oscuro 51, cara de la IA 12): luz de relleno de baja frecuencia
  medida en la piel sin boca ni ojos, con el tono de piel del fondo; (2) que la persona de la IA no asome por fuera de
  la real (línea alrededor del pelo); (3) costuras de ropa real contra ropa de IA del mismo color; (4) sin pedazos de
  mano cortados en recto por el borde del crudo; (5) sombra de contacto y borde de luz apenas (4 % y 15 %: más es halo).
- **La boca, con la medida normalizada** (píxeles bajo media - 1 desvío en la zona de la boca): la de umbral fijo cae
  con cualquier cambio de luz aunque la boca sea la real; la sincronía además con desfase 0.
- **El techo lo pone el crudo**: con un primer plano de cuarto oscuro pegado sobre un fondo de IA no llega a perfecto;
  decirlo antes y proponer la grabación (lista de tomas del análisis), que es lo perfecto y lo rápido en masa.
- **Primero lo gratis**: si hay una solución sin créditos, va primero (4 veces, Inmenta y Mateo).

## 9. Coherencia y prolijidad
- **Imagen coherente con lo que dice**, en su palabra ("coherencia con lo que está diciendo, importantísimo"). Un
  recurso sin relación directa con la frase no suma (John 02/10: "el único efecto que no me gustó", la pantalla partida
  con una laptop editando bajo "con una agencia que se dedique 100%"). En el plan, cada recurso lleva escrito qué de la
  frase muestra; si no hay respuesta, va otro. Lo que funcionó para reemplazarlo: seguir el estado del plano anterior
  (John v4: el apagón de "y si tú también quieres escalar" se cierra con la luz del set que se prende en AGENCIA).
- **Prolijo como los originales**: bloques alineados a 4 px o escalonados a propósito, contadores con un número por
  cuadro, borde del crudo con rampa de 60 px.
- **Render a los cps del crudo** (a 24 con crudo de 30, tirón en las manos).

## 10. Lo que ya se probó y se descartó (no volver a proponer sin motivo)
Cabeza fuera del recuadro · cara redibujada por IA · IA sobre la persona · objetos multiplicados por IA · voz clonada ·
rojo sobre rojo o naranja · luz o halo rojo de borde · contraluz al 30 % ("contorno de figurita") · `plus-lighter` y
`CameraMotionBlur` para desenfoque · texto pegado al vidrio · rebote (`outBack`) · fotos de IA quietas con zoom lento ·
busto en degradé que flota · rojas giradas 90° · anillo chato · casilleros fijos · destellos que queman a blanco ·
barridos iguales que pasan por negro · tres cortes en 0,7 s en el hook · música a 3-10 LU · tres canciones · efecto que
se repite 20 veces · bajar la música para tapar efectos fuertes · subir la cámara para hacer lugar · pausa larga pareja
· corte apretado de 50 ms · sacar frases enteras · números detrás de la cabeza · viñeta y grano por defecto · botón de
CTA propio · terminar en negro · reflejar arriba y abajo ("se ven como barras") · pantalla partida con algo que la
frase no nombra (John 02/10). Detalle y fuente de cada uno en
`fuentes/2026-10-01 aprendizajes replicar y generar (Inmenta).md` §3.

## 11. Si dice que "no se ve premium" o "le falta el wow"
Puntuar de 0 a 2, contra la referencia, seis ejes; la prueba no puede quedar debajo en ninguno (investigación "edición
wow", 30/09; sube el look, no el rendimiento):
profundidad (algo detrás de la persona: Barsol 23-35 % del tiempo, 3 a 7 veces) · cámara compartida (el gráfico va
pegado a la escena, no al vidrio) · luz compartida (la palabra ilumina el pelo; contraluz aprobado 13 %) · golpes
reservados (2 a 4 por video, no en cada frase) · transición propia (una, la del creador) · sonido en capas (efectos,
ambiente y música, cada uno con su nivel).
Barato contra premium: palabras de color en el subtítulo, emojis, efecto en cada frase, 2-3 líneas, rebote, bitrate bajo
se leen baratos; 2 familias de letra, blanco con sombra sutil y 3-4 palabras por bloque se leen premium (Heras: 0 de 31
con color en el subtítulo).

## 12. Lo que el promedio no ve (por evento)
Regla del 03/10/26 (informe de errores frecuentes). Lo que Leandro marca es un texto, un sonido o un segundo, y un
porcentaje lo diluye: "NADIE" tapó nariz y boca 1,5 s en Devin v6 y `texto_sobre_cara_pct` daba 1 %. El bloque POR
EVENTO de `numeros.py --comparar` lista cada caso con su segundo. Cada línea se corrige o se explica en CONTROL.md:
- **Texto sobre la cara**, con su duración. Ninguno tapa boca ni nariz. El OCR va a 3 cps: puede durar 0,33 s más.
- **Letra de menos de 40 px**, por tramo. Si se tiene que leer, se agranda; si es una captura de fondo, no compite.
- **Subtítulos de un instante.** El OCR no ve los de menos de 0,25 s: revisar la duración en el código de los
  subtítulos (mínimo 0,27 s en Manu 03/10) o con `kit/control-pruebas/ocr_cada_cuadro.swift`.
- **Música muda al arrancar.** Valentina v1: la pista arrancaba a 42,7 LU bajo la voz. Leer la pista desde donde ya
  suena.
- **Efectos**, desde el código (`--efectos`): cuántos de cada tipo, dos iguales seguidos, el mismo en menos de 10 s y
  los que no tienen corte a 0,3 s o menos. Devin v6: un efecto quedó en 40,89 s sin cambio de pantalla, atado a un
  tiempo de la v1.
- **Textos del fondo** (tapa de libro, cuadro): con `control/crudo.json` salen de la tarjeta. Si no, inflan la letra
  y el fuera de zona (Manu 03/10: 322 px y 43 %).

