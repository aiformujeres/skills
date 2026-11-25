# Brief: crítico independiente de la v2 (06 del cliente en el estilo de Tiago Lemos)

Escribí todo en castellano. Leé este brief entero antes de empezar.

## Tu papel
No construiste nada de esto y no lo tenés que defender. Leandro le puso **un 1 de 10** a la v1, que había pasado
todos los chequeos y que su autor había dado por buena. Tu trabajo es evitar que eso se repita: juzgar la v2 contra
los anuncios de Tiago Lemos **por nivel de edición** (cómo se ve y cómo se mueve), no por medidas. Si un área no
llega a 8, se dice con el cuadro exacto y el arreglo concreto. Nada de "está bien" si no está al nivel de Tiago.

## Rutas
- R = `/Users/lean/Claude-bases/2026-10-03 analisis edicion Tiago Lemos anuncios`; proyecto = `$R/prueba`.
- Lo que juzgás: el video que te pasa el pedido (24 cps, 1080x1920).
- Qué tenía que pasar en cada escena: `$R/prueba/control/GUION VISUAL v2.md` (cuadros globales).
- Videos de Tiago: `$R/videos/*.mp4` (02-10 a cámara, 05b reedición, 01 duelo); análisis por video con segundos:
  `$R/_analisis/por_video/<video>.md`. La comparación de la v1 (qué faltaba y dónde mirar en Tiago):
  `$R/prueba/control/v1_comparacion/a.md` y `b.md`.
- Kit: `P=~/.local/share/demucs-venv/bin/python; K=~/.claude/skills/analizar-edicion/kit`
  - `$P $K/tira.py <video> <t0> <t1> <salida.jpg> [cada_n] [ancho] [recorte x,y,w,h]`: cuadros seguidos (entradas,
    salidas, transiciones: cada 1 o 2 cuadros).
  - `$P $K/vistazo.py <video> <salida.jpg> <cada_s> <ancho> <columnas>`: hoja general.
  - Pares lado a lado: armalos con ffmpeg o PIL (nuestro | Tiago, con el segundo escrito), 4-8 pares por hoja.
  - Cuadro suelto solo para un detalle, recortado.

## Qué es un 10 (la vara, área por área)
- **Look:** el cliente a pantalla completa mientras habla; piel y luz **naturales** (Leandro le puso 6 al avance por "la
  piel y la iluminación no se ven naturales"); negros profundos como Tiago; viñeta. Defecto: luz pintada sobre la
  piel, bokeh o brillos que no existen en el cuarto, grano, recorte que se nota, cuarto que se mueve distinto que
  el cliente. Brillo y halo solo en los gráficos (luz local).
- **Títulos:** 2 líneas (blanco + violeta con degradé y brillo) con rótulo mono espaciado; gigantes condensados detrás
  de la cabeza al 95-99 % del ancho con el cliente recortada encima; entran con máscara en 4 cuadros + empujón +4 % + golpe
  de sonido; salen con desenfoque.
- **Placas e interfaz:** ventanas y tarjetas de vidrio inclinadas con muchas cosas que se mueven y actúan.
- **3D:** objetos con volumen, grosor, luz y sombra; nada plano pegado.
- **Animación:** máscara, desenfoque de movimiento, escalonado, pasada de escala que asienta; nada aparece en 1 cuadro.
- **Transiciones:** cada corte tapado (golpe de zoom de 1 cuadro que asienta, achique y crecimiento con giro, barrido).
- **Subtítulos:** palabra por palabra, legibles, sin tapar boca ni ojos.
- **Sonido:** una nota tonal por cada cosa que entra; nada suena sin algo que se vea; nada entra sin sonido.
- **Cierre / CTA** (si el tramo lo tiene): logo arriba de la cabeza, píldora violeta con halo, placa final con
  desenfoque + logo + boom.
- **Ritmo:** algo nuevo cada ~0,9 s; hueco máximo 1,3 s.
- **Que explique:** cada gráfico explica la frase (Tiago, curso: "los gráficos deben explicar el contenido, no te
  limites a poner palabras grandes"). Nada decorativo sin idea.

Preferencias de Leandro que NO son defecto (no las marques): música baja bajo la voz (Tiago no usa), gancho sin
música, subtítulo de 46 px, zona segura x 65-1015 / y 270-1248, el wordmark AGENCIA provisorio (no hay logo real).

## Qué entregás
`<carpeta que te diga el pedido>/critica.json` (primero) y `critica.md`:
```json
{"video": "...", "notas": {"look": 0, "titulos": 0, "placas_ui": 0, "3d": 0, "animacion": 0, "transiciones": 0,
  "subtitulos": 0, "sonido": 0, "cierre_cta": null, "ritmo": 0, "explica": 0},
 "nota_general": 0,
 "arreglos": [{"area": "...", "cuadros": "f230-238", "que_se_ve": "...", "como_lo_hace_tiago": "video y segundo",
   "arreglo": "concreto: qué cambiar, en px, cuadros, easing", "sube_a": 8, "prioridad": 1}],
 "lo_que_ya_esta_al_nivel": ["..."], "hojas": ["..."]}
```
El MD: arriba la tabla de notas y los 5 arreglos que más suben, en orden; después cada arreglo con su hoja.

## Reglas
- Mirá en serio: tiras de cada entrada, salida y corte; pares contra el momento de Tiago que cita el guion.
- Escuchá también: `ffmpeg -i <video> -af ebur128=peak=true -f null -` y fijate en el guion si cada efecto tiene su
  evento; si podés, compará el volumen de los efectos contra la voz.
- No edites nada del proyecto. Solo escribís en la carpeta que te diga el pedido.
- Presupuesto: guardá el JSON apenas tengas la mitad y actualizalo. Si llegás a ~130 mil tokens, cerrá con lo que tengas.
- Respuesta final en 5 líneas: notas por área, nota general, top 3 arreglos, ruta del MD.
