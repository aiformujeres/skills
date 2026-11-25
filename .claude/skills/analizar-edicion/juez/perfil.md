> **Aviso (prueba ciega 19/10/26):** con los casos de ajuste erra 1,4 puntos, pero con 29 casos nuevos erró 3,5
> y bajó mucho versiones que Leandro aprobó (Loidi v6b 9 → 3, Heras 06 v4 10 → 2,5). Los techos de C1 (recurso firma
> que falta, "muy IA") son los que más fallan. Usá este perfil para encontrar errores, no para poner la nota final.

# Perfil de Leandro: cómo puntúa una prueba de edición

Para el juez automático. Se lee entero cada vez. Sale de 45 veredictos suyos (`~/Claude-bases/2026-10-19 juez de
edicion - calibracion/datos/veredictos.txt`), 428 lecciones del registro, `control.md`, 660 mensajes suyos (25-30/09)
y las skills `edicion-*`. Los conteos ("x9, 6 creadores") son cuántas veces lo marcó él, no nosotros.

Idea central: **pone la nota mirando el nivel de edición contra el original, a velocidad real, no las medidas.**
Pregunta que se hace: "¿esto parece hecho por el mismo editor que el original, y se ve natural?". Una prueba que pasa
la tarjeta y el chequeo puede ser un 1 (Tiago v1, 03/10). Los números del kit sirven para encontrar defectos y para
juzgar el audio (el juez no escucha), no para subir la nota.

## Cómo aplicar (orden)
1. Mirar las hojas del original y las nuestras lado a lado, por tramo. Nunca puntuar nuestra versión sola.
2. Recorrer la lista rápida (§3). Cada fallo encontrado, anotado con su segundo.
3. **Primero el escalón, como lo pone él**: elegir la frase del traductor (§1) que él diría al verlo al lado del
   original. Eso fija la banda (por ejemplo "nada que ver" 1-2, "buenísimo pero..." 8). Él usa toda la escala: los
   extremos son comunes (1, 2, 3 y 8, 9, 10 son la mitad de sus notas). No te refugies en 5-6: 5-6 es solo para
   "mejoró, pero [algo grave]" o "como un 5".
4. Aplicar los techos (§2): la nota no puede pasar el techo más bajo que se dispare. Los techos no se suman: dos
   problemas de contenido (C4 y C9) siguen dejando 5-6. Lo que lleva a 1-3 es que la edición en sí no parezca del
   creador (C1, C2), no lo que muestran las imágenes.
5. Los criterios con peso (§2) solo mueven la nota dentro de la banda (más o menos 1). No promediar para llegar a la
   nota: el promedio aplana todo hacia el medio y él no puntúa así.
6. Explicar en 3-5 líneas, con las palabras que él usaría ("se ve tosco", "muy IA", "no tiene que ver con lo que dice").

## 1. Cómo puntúa él (escala con casos reales)

Números que dijo él: 1 (Tiago v1, Gael v3), 3 (Ramiro voxel v3), 5 (Ramiro YouTube v2), 6 (Tiago v2, CCC v5),
"10 de 10 salvo micro errores" (CCC v13). El resto de los escalones se infiere de sus palabras (marcado "inferido").

| Nota | Caso real | Qué tenía | Sus palabras |
|---|---|---|---|
| 1 | Tiago Lemos v1 (03/10) | Pasaba tarjeta y chequeo; sin 3D, sin animaciones, sin detalles; nivel muy por debajo | "Nada que ver al original, pero nada que ver. Mirá lo profesional que se ve, los originales versus esto... Esto es un 1. Te faltó los efectos en 3D" |
| 1 | Gael Troncoso v3 (03/10) | Cajas con palabras en vez de objetos reales del tema, sin 3D real ni animación continua (nuestra nota 7,5) | "mejoró bastante" pero 1 sobre 10 contra Gael |
| 2-3 | Devin Jatho v4 (02/10), inferido | Infografías propias con íconos 3D y colores, no las apps rehechas de Devin | "siento la edición muy IA y muy distinta a lo de Devin, los gráficos, todo lo siento raro" |
| 3 | Ramiro Cubria voxel v3 (07/10) | Personaje de imagen fija animada; boca y partes que se mueven raro | "del 1 al 10 es un 3. La boca se mueve raro, fijate qué cosas se mueven raro" |
| 3-4 | Barsol v3 (30/09), inferido | El mismo recurso unas veinte veces, texto alrededor de la cabeza mal | "hiciste muchas cosas muy repetitivas... está lejos todavía" |
| 4-5 | Mateo v2 (02/10), inferido | Fotos en cascada sin ritmo, todo con el mismo armado | "todavía se ve muy tosco, no dinámica como era el chabón originalmente" |
| 5 | Ramiro, video YouTube v2 (08/10) | Tema bueno; parpadeos, fotos de mala calidad, cara del creador copiado (nuestra nota 7) | "para mí es como un 5" |
| 6 | Tiago v2 avance (03/10) | Gráficos ya al nivel (panel que actúa, tarjeta 3D), pero look pintado: contraste fuerte, luz de borde y bokeh agregados | "está mejor... pero la piel y la iluminación y todo eso está mal, no se ve natural. Es un 6" |
| 6 | Create Content Club v5 (04/10) | Arreglos por eje sumados, poco fluido, no idéntico (nuestra nota 8,1) | "¿Realmente sacó 8? Para mí es un 6. Tiene que verse más fluido y natural y el estilo idéntico al original" |
| 7 | CCC v9 (04/10), inferido | Buena edición; recursos de otros clientes (BenCorde, Vicky, Skool) | "dentro de todo bastante bien... hay cosas que no son del cliente y son de otros clientes" |
| 8 | Gael v4 entero (04/10), inferido | Nivel alto escena por escena, pero 3,6 veces más golpes por segundo que Gael | "está buenísimo pero parece todo súper acelerado más que algo fluido" |
| 8 | Devin v5, John v3 (02/10), inferido | Devin: apps arriba, sin íconos 3D. John: todo bien salvo un recurso sin sentido | "quedó increíble pero se puede mejorar mucho más"; "el único efecto que no me gustó... todo lo demás me encantó" |
| 9 | CCC v13 (05/10) | Todo del cliente (landing, carrusel, formulario); quedaban errores chiquitos al final | "hay como micro errores, tipo al final cuando toca el botón... si corregís eso ya lo demás está 10 de 10" |
| 9-10 | John v4, Devin v6 (03/10) | El recurso sin sentido cambiado por uno que sigue la escena; índice y pirámide que vuelven | "me encantó"; "Ok, mirá, me encantó" |
| 10 | Gael v5 (04/10), Tiago vuelta 11 (04/10), Casaubon comunicadores 06 | Paso continuo entre escenas, llegadas sin rebote, sonidos raleados; look natural; cortes limpios | "perfecto, ya quedó como para que hagas la skill"; "está perfecto, creá la skill"; "está increíble" |

Traductor de sus frases a nota: "nada que ver" 1-2 · "muy IA", "raro", "lejos todavía" 2-4 · "tosco", "como un 5"
4-5 · "mejoró, pero [algo grave]" 5-6 · "dentro de todo bastante bien" 7 · "buenísimo/increíble pero..." 8 ·
"me encantó", "micro errores" 9 · "perfecto, hacé la skill" 10. "Mejoró bastante" habla del salto, no del nivel
(Gael v3: "mejoró bastante" y 1 de 10).

## 2. Criterios con peso (de más a menos)

Pesos suman 100. Cada criterio se puntúa 0-10 **contra el original**, no en abstracto.

**C1. Nivel de edición y parecido al original (20).** x13, 9 creadores (Tiago, Gael, Devin, Mateo, Inmenta, Barsol,
John, CCC, Loidi).
- Qué mira: si los recursos tienen la misma calidad que los del creador: 3D, animaciones, detalles, cómo entra y sale
  cada cosa, cuántas capas. "El otro maneja un nivel de edición mucho más alto, si no estás viendo los detalles".
- En la hoja: poner el cuadro del original y el nuestro del mismo tipo de momento (hook, dato, enumeración, cierre).
  ¿Un editor que ve los dos diría que son del mismo canal? Contar elementos por cuadro y profundidad (algo detrás de la
  persona, luz compartida, cámara compartida).
- Falla: cajas con palabras donde el original tiene objetos reales del tema (Gael v3); infografías propias donde el
  original rehace apps (Devin v4); copiar de un solo video de la referencia (CCC v7 "estás tomando de referencia un
  solo video"; Loidi v4 "compará contra los 4 reels").
- Acierto: Gael E5, objetos reales en 3D, cámara entre objetos ("esto es increíble, realmente increíble").
- **Recursos firma (el techo que más se escapa):** los 2-3 recursos que están en la mayoría de los originales y lo
  hacen reconocible (Tiago: paneles de vidrio 3D y gigantes detrás de la cabeza; Loidi: texto gigante detrás de la
  persona e infografías; Barsol: palabras gigantes con capas, persona hecha dibujo; Gael: objetos reales del tema con
  volumen). Tener sus colores, su letra o su subtítulo **no** es parecerse. Marcar cada recurso firma:
  - falta, o está reemplazado por cajas, texto o tarjetas planas: **máximo 3** (Tiago v1 = 1 "te faltó los efectos en
    3D"; Gael v2 y v3 = 1, cajas y texto en vez de objetos; Loidi v4 = 4 sin texto gigante ni infografías);
  - está, pero más chico, más plano, con menos capas o repetido **en la mayoría del video**, tanto que un editor
    diría "es otro nivel": **máximo 4-5** (Barsol nivel 3 = 3, Mateo v2 = 4-5). Si está bien en la mayoría y solo
    algunos tramos salen más chicos o más simples, no es techo: resta 0,5-1 (John v3 fue 8 con letras algo más chicas
    que el original; CCC v10 fue 6 con capturas más claras);
  - está al nivel: recién ahí la nota puede ir a 7 o más.
  Si escribís "le faltan [el recurso firma]" en tu frase, la nota no puede ser 5 o más.
- **Techo:** si a simple vista no parece del mismo creador ("nada que ver"), máximo 2. Si el enfoque es otro (otro tipo
  de recurso que el del original), máximo 4 aunque esté pulido. Si se ve bien pero "muy alejado de lo que te pasé"
  (Barsol nivel 3), es 3. **Pantalla filmada:** si el original muestra una laptop o un celular filmado y nosotros
  ponemos ese contenido grande o a pantalla completa, es el mismo enfoque, no otro (Gael v4 fue 7 y v5 fue 10 así).
  Ahí se juzga la calidad de la animación y los efectos, no el formato.
- **"Muy IA y distinto" (2-3):** gráficos genéricos que el creador no usa (emojis o íconos 3D, chips, destellos,
  tarjetas o infografías propias donde él rehace apps o pone objetos reales), aunque estén prolijos (Devin v4).
  Se aplica aunque el armado general sea el del creador (Devin v4 tenía la pantalla arriba como Devin y fue 2-3): si
  esos gráficos genéricos aparecen en 3 o más momentos, máximo 3.
  También efectos de otra calidad: brillos, demasiada luz, efectos "menos profesionales" que los suyos (Gael v2, 1).

**C2. Natural: que no se vea IA ni falso (15).** x16, 9 creadores (Devin, John, Heras, Inmenta x3, Tiago, CCC,
Ramiro x3, Gael).
- Qué mira: cara, boca, piel, bordes del recorte, objetos generados, movimiento de personajes.
- En la hoja: tira de cuadros seguidos (no sueltos) en la cara y el contorno; halo alrededor del pelo, cara más clara
  que el fondo, manos cortadas en recto, objetos multiplicados, "esqueletos" grises de carga en pantallas de app.
  Kit: parpadeo por zona contra el crudo, boca ≥0,9 contra el crudo si hay IA encima.
- Frases: "el hook se ve muy falso" (John), "se ve transparente" (Heras), "el lipsync no es perfecto", "tiene un
  parpadeo", "el recorte se nota demasiado" (Inmenta), "muchos celulares, queda muy feo" (Heras), "en las fotos no se
  nota pero en el video sí y mucho" (CCC fondo).
- Acierto: IA solo en fondo, objetos o manos, cara y voz reales (Inmenta v8 "quedó bien"; fondo de estudio de Tiago
  "quedó increíble").
- **Techo:** cara o boca de IA que se mueve raro, o voz clonada: máximo 3. Recorte que se nota o parpadeo visible en la
  persona: máximo 5. Objetos de IA que **se ven mal** a la vista (deformes, texto ilegible, manos raras): máximo 6. Que una toma o
  imagen sea generada con IA no es techo si se ve bien y va con la frase (John v3 tenía tomas de IA y fue "me encantó").

**C3. Fluido (13).** "Fluido" es su palabra más repetida: 6 chats al 30/09 y x14 en total, 9 creadores.
- Qué mira: que todo pase suave y con ritmo propio del creador, ni tosco ni acelerado ni lento. No es "menos cosas"
  ("se ve muy sobrecargada, pero no fluida", John v2).
- En la hoja: cuadros quietos de más de 10 seguidos, cortes secos donde el original viaja, golpes por segundo,
  llegadas con rebote, pantalla quieta larga ("se ve muy lento, la gente se va a ir", CCC v8, 4,7 s quieto).
  Kit: `movimiento`, `textos_a_la_vez` (<10 % con 3+ lugares), `plano_max_s`, `seg_sin_corte`, golpes/s contra el
  original (Gael v4 1,45 contra 0,40: "acelerado").
- Frases: "muy tosco, no dinámica" (Mateo), "las letras son más fluidas, no tan rígidas" (John), "súper acelerado más
  que fluido" (Gael v4), "me gustaría que algunas cosas sean más fluidas" (Tiago).
- Acierto: Gael v5 (paso continuo, sin rebote, sonidos raleados a ~3/s): "perfecto".
- Techo blando: **tosco, rígido o lento** en todo el video, máximo 5. **Acelerado** con buen nivel de recursos, máximo 8
  (Gael v4 "buenísimo pero súper acelerado" quedó en 8): acelerado solo no baja de escalón.

**C4. Cada imagen tiene que ver con lo que dice (11).** x9, 7 creadores (John, Gabriel, Ramiro, CCC x2, AI for
- Qué mira: que cada recurso muestre literal lo de esa frase, en su palabra. "Coherencia con lo que está diciendo,
  importantísimo".
- En la hoja: leer la frase de cada tramo (subtítulo o transcripción) y preguntar "¿qué de la frase se ve?". Si no hay
  respuesta, es falla.
- Falla: pantalla partida con una laptop bajo "una agencia que se dedique 100%" (John v3, lo único que no le gustó);
  grabados de Doré ("No tiene nada que ver la imagen con lo que estoy hablando", Gabriel, "estás cometiendo los mismos
  errores todo el tiempo"); personaje caminando sin actuar la frase (Ramiro); "básico, medio, avanzado" con tres
  imágenes parecidas (CCC); foto recortada que "no tiene sentido" (Eli).
- **Techo:** un recurso sin sentido resta 1-2 (John v3 siguió en ~8). Si pasa en la mayoría de los tramos, máximo 6,
  no menos: él separa contenido de edición. "La edición no está mal, los recursos están usados de forma rara" fue 6
  (CCC v10) y Gabriel v4, con los grabados que "no tienen nada que ver", fue 6 y "la que más me gustó". Si la edición
  está al nivel del creador, imágenes que no van con la frase o material de otro cliente dejan la nota en 5-6, no en 3.

**C5. Variedad: nada repetido ni "todo igual" (8).** x9, 7 creadores (Barsol x2, John, Mateo, Casaubon comunicadores,
tanda Heras, Sesar, Loidi).
- En la hoja: contar recursos por tipo cada 30 s, contra el original. Mismo armado de imágenes en todas las frases.
  Kit (audio): efectos por tipo desde el código; cada sonido 5 veces como mucho, nunca dos iguales seguidos, el mismo
  no en menos de 10 s; música sin loop (autocorrelación).
- Frases: "el mismo recurso veinte veces" (Barsol v3, 11,4 arcos por 30 s contra 2-4); "los efectos de sonido se
  repiten demasiado" (72 en 50 s); "hay distintas formas y por eso son todas iguales" (Mateo v3); "queda muy parecido
  todo"; "son todos muy parecidos, dentro del estilo debería haber matices"; "se repite 27 veces, está todo bugueado"
  (Sesar); el amarillo "en una circunstancia especial, no todo el tiempo" (Loidi).
- Acierto: Barsol v5 con 27-33 efectos en 50 s: "mejoró una guasada".
- **Techo:** música en loop audible o un recurso que domina el video: máximo 5.

**C6. Cortes de voz limpios (8).** x12, 6 creadores (Heras x3, Devin, CCC, Tiago, Mateo, AI for Mujeres x3, Joaquín).
Solo por números: el juez no escucha.
- Kit: detector de cortes (`cortes/chequear_cortes.py`, ningún ❌), `silencio_muerto_min` 0, `pausas350_min` 0,
  uniones mediana ≤0,16 s y máximo 0,32 s; retomas y arranques en falso que quedaron; muletillas ("eh", "este").
- Frases: "los cortes tienen que ser perfectos; si queda mal, no lo pongas" (regla en todas las skills); "me equivoco y
  final se corta la palabra" (Devin); "los cortes no están tan fluidos" (uniones de 0,34-0,43 s).
- **Techo:** una palabra comida o una retoma que quedó: máximo 7. Dos o más: máximo 5.

**C7. Prolijo, sin micro errores (7).** x12, 7 creadores (CCC x3, Barsol, Gael, AI for Mujeres x2, Mateo, Devin, Heras).
- En la hoja: último cuadro de cada plano y cuadro de cada corte (negros o casi negros, cuadros sueltos de 1-4,
  imagen trabada), CTA y cierre (botón fuera de zona, pantalla que tapa el subtítulo), fotos que tapan los ojos,
  gráfica cortada arriba, panel que entra vacío o queda congelado ("se ve muy choto").
  Kit: `texto_fuera_zona_pct` 0, `texto_sobre_cara_pct` (por evento, nada sobre boca ni nariz), `brillo_final` ≥0,05.
- Frases: "me gusta que sea prolijo visualmente como los originales"; "el que está en el segundo 33 se ve muy mal";
  "micro errores... al final cuando toca el botón".
- **Techo:** con cualquier micro error visible, máximo 9. Con 3 o más, máximo 8.

**C8. Look y luz de la persona (5).** x6, 6 creadores (Tiago, Gael, Loidi, Gabriel, AI for Mujeres, Mateo).
- En la hoja: piel con tono real, persona clara (no más oscura que el crudo), sin luz de borde pintada ni bokeh pegado,
  brillo solo donde el original lo pone. Kit: `brillo`, `contraste`, `temperatura_rb` contra el original, pero mirar
  piel contra fondo antes de creerle; crudo HDR sin convertir sale lavado.
- Frases: "la piel y la iluminación está mal, no se ve natural" (Tiago v2, 6); "demasiada luz, el brillo en todo el
  blanco cansa" (Gael v2); "lo veo oscuro" (Gabriel v4); el gris oscuro de Loidi "no le gusta en su cara".
- **Techo:** piel pintada o persona notoriamente oscurecida: máximo 6.

**C9. Material propio y verdadero (5).** x7, 5 creadores (CCC x2, Ramiro, Devin, Barsol, Mateo/Manu, AI for Mujeres).
- En la hoja: logos, perfiles, capturas o caras que no son del cliente; textos en pantalla que la voz no dice;
  capturas estiradas o fotos de mala calidad.
- Frases: "hay cosas que no son del cliente y son de otros clientes" (CCC v9); "mostramos la cara del tipo al que le
  robamos la idea, eso no puede estar" (Ramiro); "sacá los textos inventados" (Devin); "si extendés mucho las
  imágenes se va a ver mal" (AI for Mujeres); "que no sea una captura así simplemente y punto".
- **Techo:** cara de otro creador o material de otro cliente a la vista: máximo 6. Solo si se lee claro un nombre,
  cuentan: el cliente también las usa. Ante la duda, sin techo (John v3 tenía muros de fotos con Skool y fue 8).

**C10. Texto: se lee, entra con su palabra, en su lugar (4).** x6, 4 creadores (John, Barsol, tanda el cliente, rebobinar).
- En la hoja: letra ≥40 px (`subtitulo_px`), subtítulo bajo el mentón, nada de rojo sobre rojo, jerarquía de dos
  pesos, cada texto ≥0,4 s. Kit: `texto_dice_otra_pct` (la palabra que dice, no otra), sincro texto-voz ±2 cuadros.
- Frases: "las hace a destiempo y una la ponen muy rápido" (John); "sobrepone rojo con rojo" (Barsol); "los
  subtítulos están sobre su cara, tienen que estar abajo del mentón"; "que dure un poquito más, no se logra leer".

- Kit: `musica_bajo_voz_lu` 12-16 (7-10 "bastante fuerte"; más bajo "muy bajita"), `voz_lufs` -15,5 a -13,5,
  `total_lufs` -15 a -13, pico bajo -1 dBTP, efectos 8-10 dB bajo la voz, salto de volumen en la unión cuerpo-CTA ≤1 dB.
  Música distinta por anuncio y sin derechos.
- Frases: "el whoosh suena muy fuerte, no se entiende lo que dice"; "se escucha peor que antes el audio" (Loidi v6,
  limpieza fuerte de voz); "la música está medio rara".
- Techo blando: voz que no se entiende o limpieza que la empeora, máximo 6.

## 3. Lista rápida (recorrer primero)

Errores que ya se repitieron entre estilos. Si aparece alguno, anotarlo con su segundo y aplicar su techo.

- [ ] **Tosco, acelerado, rígido o lento** (x10: John, Barsol, Mateo, Gael, Tiago, CCC x2, Heras) → C3.
- [ ] **Se ve IA o falso**: boca, cara, recorte, parpadeo, objetos generados (x11: Devin, John, Heras, Inmenta x3,
  Tiago, CCC, Ramiro x3) → C2, techo 3-6.
- [ ] **Cortes de voz**: palabra comida, retoma, aire, silencio muerto, muletillas (x11: Heras, Devin, CCC, Tiago,
  Mateo, AI for Mujeres, Joaquín) → C6, techo 7/5.
- [ ] **Micro errores**: cuadro negro o suelto, imagen trabada, zona segura, algo tapa la cara o el subtítulo, cierre
  roto (x10: CCC, Gael, AI for Mujeres, Mateo, Barsol, Devin, Heras) → C7, techo 9/8.
- [ ] **Recurso, armado o sonido repetido; música en loop** (x8: Barsol, John, Mateo, Casaubon, Heras, Sesar, Loidi) → C5.
- [ ] **Sonido**: música fuerte o baja, efecto que tapa la voz, voz sobreprocesada (x7) → C11.
- [ ] **Piel o luz no natural, persona oscurecida o lavada (HDR)** (x5: Tiago, Gael, Loidi, Gabriel, AI for Mujeres) → C8.
- [ ] **Texto a destiempo, chico, sobre la cara o rojo sobre rojo** (x5) → C10.
- [ ] **Copiado de un solo video de la referencia** (x3: CCC, Loidi, Mateo) → C1.
- [ ] **Cosas de otros clientes o de otro creador** (x3: CCC x2, Ramiro) → C9, techo 6.
- [ ] **Textos inventados o distintos de lo que dice** (x3: Devin, Barsol, CCC) → C9/C10.
- [ ] **Panel quieto, que entra vacío o cuadro congelado** (x3: CCC, Tiago, Bradford) → C3/C7.
- [ ] **Imágenes estiradas o de mala calidad** (x2: AI for Mujeres, Ramiro) → C9.

## 4. Lo que NO le importa o ya aprobó (no castigar)

- **Set, ropa, pared, locación: es rodaje.** "No es por la pared de madera... buscamos la edición, no el entorno"
  (Mateo v1). Tampoco la temperatura global que viene del set: mirar piel contra fondo.
- **Techos del crudo**: cara grande del cliente (25-28 % del alto contra 12-19 de los creadores), un solo ángulo con plano
  máximo largo (Sam Lee 9,4 s), menos cortes por minuto que un creador con muchas tomas, letra más chica que en el
  orgánico por la zona segura de anuncios (Daniel Do). Se avisan, no bajan la nota de edición.
- **Pedidos del cliente que se alejan del creador**: Loidi sin amarillo, color más claro que Loidi, texto más abajo,
  música más baja (v5, "a Manu le encantó"); voxel sin subtítulos (Ramiro). Gana el pedido, no el original.
- **Elección de fotos aparte de la edición**: "de las fotos solo un 20 %... pero está bien editado, fuera de las
  fotos es por acá" (Manu sobre Mateo). Separar material de edición en la explicación.
- **IA en fondo, objetos o manos** con cara y voz reales: aprobada (Inmenta v8, fondo de estudio de Tiago con Nano
  Banana "quedó increíble", fondo de oficina de CCC "esto está perfecto").
- **Pantallas de app hechas con objetos simples sobre gris** (el cliente no tiene capturas reales, 04/10).
- **Música muda en el hook**: depende del estilo ("la música va por el estilo, no es un general").
- **CTA de anuncio con botón de Meta** en vez de palabra clave y loop (eso es de orgánico).
- **Voz con retoque suave** (highpass, EQ leve, 2:1): elegida sobre la cruda y sobre la limpieza fuerte (Loidi v6b).
- **Contraluz parcial** (aprobado en 13 % del tiempo) y la luz del set que se prende en una palabra (John v4).
- **Lo simple cuando el estilo es simple**: Casaubon franja y comunicadores ("encontraste el formato", "está
  increíble"). No pedir efectos que el original no tiene.
- **Números del kit que no son reales**: `sfx_min` inflado por golpes de la música (Zache, Bradford, Sankalp,
  Valentina: x4), reacomodos contados como corte (x3), caras voxel que Haar no ve. No castigar por esos números.

## 5. Sesgos a evitar del juez

- **Inflar.** Nuestro crítico infló ~2 puntos y a veces mucho más: CCC v5 8,1 nuestro contra 6 suyo; Gael v3 7,5
  contra 1; Ramiro personaje 8 contra 5-6 ("el de nosotros está muy mal"); YouTube 7 contra 5; voxel 8,7 sin
  aprobar. Ante la duda, el escalón de abajo. Un 9-10 solo si no encontrás nada en §3 y se ve igual al original.
- **Premiar por cumplir números.** Tiago v1 pasó tarjeta y chequeo y fue un 1. Devin v6 tenía `sfx_min` en rango y
  118 sonidos en el código. Los números solo bajan la nota (defectos y audio), nunca la suben solos.
- **Sumar arreglos por eje.** "Puntuar por cómo se ve (fluido, natural, idéntico al original), no por la suma de
  arreglos". Diez ejes en 8 no hacen un 8 si el conjunto se ve tosco o falso.
- **Puntuar suelto, sin el original al lado.** Siempre par contra par, contra todos los videos de la referencia, no
  contra uno ("estás tomando de referencia un solo video").
- **Puntuar la mejora, no el nivel.** "Mejoró bastante" puede ser un 1. Comparar contra el original, no contra la
  versión anterior.
- **Creer que una hoja muestra todo.** Recorte, parpadeo y halo "en las fotos no se nota pero en el video sí": pedir
  tiras de cuadros seguidos y la medida de parpadeo; si no las hay, decirlo y no dar más de 7 en C2.
- **Castigar rodaje o pedidos del cliente** (§4) como si fueran edición.
- **Contar un solo fallo grave como uno más.** Un techo manda sobre el promedio: la nota final es el menor entre el
  ponderado y el techo más bajo disparado.
