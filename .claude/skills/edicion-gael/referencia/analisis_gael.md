# Cómo edita Gael Troncoso (1 reel elegido: DeCbTEyBBTU, 03/10/26)

Reel: https://www.instagram.com/reel/DeCbTEyBBTU/ · @gaeltroncoso_ · 95,6 s · español · 156 likes, 9 comentarios al bajarlo.
Caption: "Sin tocar una linea de tiempo, Claude no frena y es una LOCURA".
Pedido de Leandro: "por qué el chabón tiene este nivel de edición y nosotros, con todo lo que estamos haciendo, no lo
estamos consiguiendo".

## En 5 líneas
1. **No es una edición de una persona.** Es una animación hecha entera con código (Claude escribe `render(t)`), sin
   crudo, filmada con el celular desde la pantalla de la compu. 6 cortes de cámara en 95,6 s (plano más largo 41,9 s).
2. **Un solo sistema visual, cerrado**: fondo casi negro con grilla fina, un solo color de acento (naranja #F86015 con
   brillo), blanco, y tres letras con un rol cada una (grotesca pesada para títulos, monoespaciada para prompt y código,
   serif para la definición). Nada se sale de eso en 95 s.
3. **Cada frase es un objeto o un diagrama que muestra lo que dice**, en la palabra: "cuadro por cuadro" es una tira
   de cuadros, "cientos de keyframes" son 960 puntos que caen a 0, "¿acaso reemplaza After Effects?" es un formulario
   con la casilla "EN REALIDAD NO". Unas 17 escenas en 95 s (una cada ~5,6 s), y adentro de cada una algo se arma sin parar.
4. **Una cámara que viaja por un espacio**, no cortes: entre escenas la cámara se mueve (empuje, paneo, inclinación
   sobre un piso de grilla en perspectiva) con desenfoque de movimiento. Dos cambios de mundo para cortar la monotonía:
   pantalla naranja con letras negras gigantes ("Y AQUÍ ES DONDE SE PONE LOCO", 31-33 s) y papel blanco tipo
   formulario (55-64 s y 82-88 s).
5. **Habla lento: 2,58 palabras por segundo** (el banco va de 2,8 a 4,5 sin contar a Sam Lee, que es mudo; el 06 del cliente, 3,57). Cada gráfico tiene
   tiempo de armarse y de leerse.

## 1. Por qué él llega a este nivel y nosotros no (la respuesta al pedido)
| | Gael | Nosotros (tanda de 11 estilos del 03/10, notas 4,5 a 7) |
|---|---|---|
| Material | Nada filmado: cada píxel lo diseña él | El crudo del 06 del cliente: cuarto oscuro (brillo 0,17), cara al 26-30 % del alto, 1 de cada 5 cuadros repetido. Todo lo que se pone arriba hereda ese techo (Sam Lee, Julia, Slider, MotionDeen lo anotaron como "techo") |
| Estilo | Uno, el suyo, afinado en muchos videos | 11 estilos distintos en un día, cada uno copiado de 1 video y con 5 vueltas como tope |
| Guion | Escrito para las imágenes: cada frase tiene su dibujo | Escrito para hablar a cámara; los gráficos decoran después |
| Transiciones | Cámara continua en un espacio 3D, con desenfoque de movimiento | Cortes de cámara del crudo (23 piezas en 50 s) con gráficos encima |
| Velocidad de la voz | 2,58 palabras/s | 3,57 palabras/s: 38 % más rápido, menos tiempo para que el gráfico se lea |
| Herramienta | Claude + código por cuadro | Claude + Remotion: **la misma** |

La herramienta no es la diferencia. La diferencia es que él diseña un mundo y nosotros decoramos una persona.

## 2. El sistema visual, medido
- **Fondo:** #12131C (casi negro azulado, 51-82 % del cuadro según la escena), grilla de líneas finas grises, piso de
  grilla en perspectiva en las escenas de prompt (20-30 s). Colores medidos sobre la filmación de la pantalla:
  aproximados (la cámara del celular los corre).
- **Acento único:** naranja #F86015 (#F94B01 en la pantalla llena), 0,3-2,1 % del cuadro en las escenas oscuras.
  Siempre con brillo (bloom). Es el único color además de blanco y gris.
- **Letras:** grotesca pesada blanca para la frase (tipo Inter/Archivo Black), monoespaciada para prompt, código y
  rótulos (tipo JetBrains/IBM Plex Mono), serif para "pro·ce·dur·al" (66 s), máquina de escribir en el papel.
- **Texto palabra por palabra con la voz:** lo ya dicho en blanco, la palabra que está diciendo en naranja, lo que
  viene en gris apagado ("Y no, mejor", 6-7 s; "Claude no realidad genera", 34 s).
- **Detalle de interfaz técnica (HUD)** en cada escena: "fig.", coordenadas ((330, 342), (640, 300)), un reloj τ = 1,95 s,
  "keyframes por mover a mano: 960" que baja a 0, la barra de autocompletado con probabilidades (p(next | context)),
  esquinas de marco, rayitas de escala. Rótulos de 7-12 px que no se leen en el celular pero dan "precisión".
- **Kit:** 12,7 textos a la vez (el banco: 0,7 a 6,1), letra máxima 224 px, contraste 77,2 (el más alto del banco:
  37 a 74), música 12,1 LU bajo la voz, mezcla -14,5 LUFS. Las medidas de cara y subtítulo no aplican (no hay cara).

## 3. Escenas, segundo a segundo (hojas en `_analisis/hojas/`, 1 cuadro por segundo)
| s | Escena | Qué muestra de la frase |
|---|---|---|
| 0-1 | "¿Qué tal si te dijera" se escribe con trazo naranja | gancho |
| 2-3 | MOTION GRAPHICS gigante con guías y escala | lo que promete |
| 4-5 | Línea de tiempo de After Effects y una X naranja la tacha | "sin siquiera abrir After Effects" |
| 6-9 | Diagrama CLAUDE → MCP SERVER → AFTER EFFECTS, se corta | "no hablo de ningún MCP" |
| 10-12 | "Esto es CLAUDE OPUS 5.5" con ficha técnica | quién lo hace |
| 13-15 | Editor de curvas con un cursor que la arrastra | "en vez de controlar After Effects" |
| 16-18 | Caja de prompt: "cómo quieres que se vea tu animación" | lo que haces vos |
| 19-30 | El prompt se escribe en mono, la cámara viaja sobre un piso de grilla | el ejemplo |
| 31-33 | Pantalla naranja, letras negras gigantes de a una: Y · PONE · LOCO | cambio de ritmo |
| 33-36 | CLAUDE → output.mp4 tachado → { code } | "no genera un MP4" |
| 37-50 | Código a la izquierda, la escena que dibuja a la derecha, se suman texto, formas, posiciones, easing, partículas; fórmula x(t) | "escribe la animación como código" |
| 51-54 | Tira de cuadros que pasa → botón de play | "cuadro por cuadro... un video" |
| 55-64 | Papel blanco FORM 2-B: After Effects → capas → keyframes → editor → render, tachado; Prompt → código → render → video, sello SIN KEYFRAMES | antes y después |
| 65-66 | Definición de diccionario "pro·ce·dur·al" en serif | la palabra técnica |
| 67-78 | Chat con 4 pedidos y su cambio en el código (morph, color, velocidad, loop) al lado del cuadrado/círculo que cambia | "le puedes decir..." |
| 79-81 | 960 keyframes en una grilla que caen a 0 | "cientos de keyframes a mano" |
| 82-88 | Papel FORM 9: ¿Acaso reemplaza After Effects? □ sí □ no ☒ en realidad no; lista de excepciones con tildes | el matiz |
| 89-94 | Arco de "idea" a "animación funcionando" sobre una línea de tiempo intacta | cierre |
| 95 | Pantalla apagada, se ve su reflejo | fin |

## 4. Separado por origen
- **Edición/diseño (sale sin filmar nada):** el sistema visual, el texto palabra por palabra, los diagramas, la cámara
  continua, los dos cambios de mundo.
- **Guion:** cada frase pensada como un dibujo, y la promesa del video es el propio video (lo que ves es la prueba).
  Esto va a `guiones-ads` si se quiere escribir así.
- **Rodaje:** filmar la pantalla con el celular (reflejo, teclado, brillo de la pantalla). Lo puede hacer Leandro en
  30 s con el render en la Mac. Sirve de prueba ("es real") y esconde defectos finos.
- **IA:** ninguna generativa de imagen. Todo es código.

## 5. Cruce con lo que ya sabíamos
- Confirma "lo que dice, se ve, en la misma palabra" (Devin, Heras y Mateo medidos; Gael mirado a 1 cuadro por segundo, sin medir el desfase fino).
- Confirma "algo nuevo cada menos de 3 s" sin cortes de cámara, como Devin con pantalla dividida: lo nuevo es un
  estado de la misma escena.
- Contradice "pausas largas: 0 en anuncios": él deja 8,8 pausas de 350 ms o más por minuto y habla a 2,58 palabras/s.
  En orgánico explicativo funciona; en anuncio manda la preferencia, pero vale probar un tramo más lento.
- Lo más cercano que ya probamos: MotionDeen (motion sin cara, nota 6,5). Su techo anotado: "el cliente oscura sobre crema;
  el reel no tiene cara". Acá pasa lo mismo: copiarlo con la cara del cliente encima vuelve al mismo techo.

## 6. Qué usaría en el anuncio 06 del cliente
- **Formato:** la voz del cliente (v4 aprobada) sobre animación 100 % de código, sin la cara, o con la cara solo en una
  ventana de "monitor" dentro del mundo en 1 o 2 escenas. Sin crudo de fondo: se saca el techo.
- **Antes de animar:** el sistema escrito (fondo, acento, 3 letras, reglas de HUD, cómo entra cada palabra, cómo se
  mueve la cámara) y una escena por frase con qué dibujo muestra esa frase.
- **Zona segura y letra de 40 px o más** para lo que hay que leer; el HUD chico queda como decorado.
- **Un cambio de mundo** (pantalla de color con letras gigantes) en el remate, como el 31-33.
- **Opcional:** filmar el render desde la pantalla de la Mac con el celular, como él.

## 7. No aplica a anuncios
- El final en pantalla apagada y el reflejo.
- Los íconos de After Effects y Claude arriba fijos todo el video (en anuncio van bajo la zona de la interfaz de Meta;
  si se usa algo así, dentro de la zona segura).

## Notas del método
- Groq llegó al tope de gasto (spend_limit_reached, 03/10 18:00): transcripción local (`palabras.py --local`).
  `medir_todo.sh` llama a Groq siempre y, si falla, `medidas_nuevas.py` corta sin el JSON de palabras: correr local
  primero y después `medir.py` + `medidas_nuevas.py` a mano.
- El kit no mide lo que hace a este video: coherencia del sistema visual (colores, letras), si cada frase tiene su
  dibujo, movimiento de la cámara virtual. Medidas que faltan.
- Un solo video: lo de estilo fijo es pista, no regla, hasta ver más reels del perfil.
