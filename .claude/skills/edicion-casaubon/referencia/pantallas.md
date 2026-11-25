# Cómo escribir el plan.py de un video (qué frase va en qué pantalla)

Variables: `S=~/.claude/skills/edicion-casaubon/scripts; PY=~/.local/share/demucs-venv/bin/python`.

El plan es lo único que se escribe a mano por video. Modelo: `scripts/plan_ejemplo_06.py` (aprobado). Las funciones
están en `scripts/casaubon.py`.

## 1. Leer antes

- `palabras.txt` entero (índice, segundo, palabra) y marcar las secciones: hook (primeros 2,5-3,5 s), cada idea, cada
  dato o prueba, el CTA.
- `palabras_revisar.txt`: si una palabra de ahí abre una línea de texto, mirar la energía
  (`$PY $S/casaubon.py energia "$T" t0 t1`) y anotar el arranque real (justo después del valle) en
  `casaubon/palabras_ajustes.json` (`[{"w": "editas", "cerca": 4.58, "t": 4.26}]`, lo vuelve a aplicar `base.py` cada vez
  que corre). Para no volver a correr `base.py`, corregir también el `t` en `palabras.json` a mano. Ante la duda, el tiempo más tarde: un texto antes de que lo diga es el peor error.
- `encuadre.json`: dónde quedó la cara (el subtítulo tiene que caer debajo de la barbilla).
- `$PY $S/casaubon.py paleta "$T"`: el color del fondo del video y los dos tonos sugeridos.

## 2. Decidir la pantalla de cada tramo

| Qué dice | Pantalla | Cómo |
|---|---|---|
| Hook (primeros 2,5-3,5 s) | `split` | Arriba un b-roll de lo que nombra (la situación del avatar, la persona, el problema); la frase en la franja con la grande a 140 |
| Un dato, un caso, un número, un lugar, una herramienta: algo que se puede mostrar | `color` | Título arriba con la frase apilada; la tarjeta con la imagen de eso. Si nombra varias cosas seguidas, la tarjeta cambia por corte en cada una y el título se apila o cambia |
| Una enumeración de 2 a 4 cosas | `lista` | Un ítem por cosa: número, frase (chica + grande), tarjeta |
| Un contraste o una frase que se parte en dos ("tú… / yo…", "fácil / difícil"), un remate corto, un número grande | `palabra` | En pares que invierten colores: crema con letra del tono medio, después tono medio con letra crema. 0,5-1,5 s cada una |
| Una acción que tiene imagen propia ("escalar tus anuncios") — **nunca con una captura o foto horizontal agrandada** (se recorta y quedan letras sueltas, pasó 5 de 6 veces en las pruebas del 10/10/26): solo clip o foto vertical; si no hay, sin b-roll y se dice en PLAN.md | `broll` | A pantalla completa, en blanco y negro con la palabra en lima arriba (`bn=True`, zona `arriba`). Uno por video, de 3 s o más (o 4 % del largo) |
| Todo lo demás | `camara` | Bloques de subtítulo. `zoom="aleja"` después de un destello, `"empuje"` si viene de otra cámara o de una palabra sola, `"cta"` en el cierre |
| El CTA | `camara` | La palabra de la oferta entre comillas en mayúsculas, fija ≥ 5-6 s (`cta=`), con las líneas chicas que cambian arriba (`cta="sigue"`); al final, "haz clic acá abajo" en grande. Si la palabra de la oferta se dice a menos de 5 s del final ("reunión" en el 07), usar la que abre el cierre, y que el bloque que la presenta se lea bien antes de ella ("100%" / "GRATUITA" en el 06). Las chicas van ARRIBA de la palabra: leer las dos en orden y que tengan sentido ("esta operación / DELEGAR" se leía al revés) |

Reparto: la columna "aceptado" de `control.md` (la imprime `finalizar`): cámara 27-54 % (apuntar a ~45-50), color
18-32 %, palabra 4-12 %, lista 0-11 %, b-roll 3-31 %, hook 4-9 %; 13-20 cambios por minuto; ninguna cámara de más de
11,8 s. `finalizar(SFX, largos=[...])`: los segundos donde abre una sección (en el 06, el CTA en 38,56) llevan un
destello de 6 cuadros en vez de 4. Nunca la misma pantalla gráfica
dos veces seguidas salvo el par de palabras solas, y tampoco dos cámaras seguidas (una sola con varios bloques).

**Criterio, no receta** (memoria `criterio-propio-medir-contra-referencia`): no poner el mismo recurso en cada frase.
En la prueba Barsol el texto alrededor de la cabeza salió 20 veces y Leandro lo marcó; Manuel rota. Si un recurso aparece
más de 2-3 veces en 50 s, cambiar alguno por cámara.

## 3. Bloques de texto

- Dos líneas: la **chica** (Light) arranca la frase, la **grande** (SemiBold) lleva la palabra que la carga: 2-3
  palabras (en el hook, una o dos). Si `finalizar` avisa que una se achicó, partirla. Una línea sola grande cuando la
  frase es corta ("en tu negocio"). Tres líneas solo si la tercera es un número o un dato, o en el CTA (la grande es la
  palabra fija).
- Cada línea entra con su primera palabra (`ch("texto", w("palabra", desde))`); puede contener palabras que todavía no
  dijo. Los conectores ("y", "de", "que") pueden quedar en la chica aunque se hayan dicho un poco antes.
- **Cada línea se tiene que ver 0,4 s o más.** Dentro de un bloque, dos líneas no entran a menos de 0,15 s (Manuel
  entra cada una con su palabra). Entre tarjetas, ítems o pantallas, mínimo 0,3 s (memoria texto-a-destiempo; Leandro
  lo notó en John: "una la ponen muy rápido"). Si `finalizar` avisa, juntar.
- Un bloque dura ~1-1,8 s; el siguiente arranca en su primera palabra.
- Tamaños: chica 74, grande 104, números y énfasis 140-170 (`px=`); en `palabra` la grande a 124 y la chica con
  `chs()` (SemiBold 66: la Light se perdía sobre color). `linea()` achica sola lo que no entra en 880 px.
- `w("palabra", desde)` busca la palabra exacta (sin puntuación) desde un segundo. Para palabras cortas repetidas
  ("y", "a", "si") pasar siempre `desde` unos 0,3 s ANTES de donde la dice.

## 4. Tarjetas y material

- Una imagen por dato, **que muestre lo que dice en ese momento**. Si no hay imagen de eso, va cámara (o una palabra
  sola), nunca un b-roll de relleno: en el 07 el mapa salió en "comunicamos los ángulos que realmente vendían" porque
  faltaba material, no mostraba nada de eso y repetía el del 06 (Leandro: "capaz que queda muy parecido todo").
  Manuel nunca repite material entre videos. Antes de escribir el plan, listar qué imagen va en cada una y de dónde sale. Si falta algo,
  preguntar antes de editar (no a mitad del render).
- Fuentes: la carpeta del cliente (el cliente: `~/Claude-bases/el cliente - recursos de casos 2026-09-29/_para_videos/` y
  `PRUEBA SOCIAL/`), b-roll ya hecho (lápiz, línea de tiempo, publicar, mapa:
  `~/Claude-bases/Prueba estilo Casaubon comunicadores - anuncio 06 2026-09-30/remotion/public/media/`: **`lapiz.mp4` dice
  "GUION 06" a mano y se lee: solo para el 06; para otros videos, `lapiz_sin_texto.mp4`, el mismo con la hoja
  borroneada**), capturas del cliente. Ningún clip más de 2 veces por video; si el
  material no alcanza para dos enumeraciones, una va a lista y la otra a cámara o a color con fotos del caso. Imágenes o clips con IA solo con OK (gastan créditos). Videos .mp4, .mov o .webm; fotos .jpg o .png.
- Prueba social (memoria `prueba-social-que-si-y-que-no`): fotos reales de la persona (eventos, trofeo, escenario,
  prensa, retratos, captura del perfil de Instagram con tilde y seguidores, el auto solo si la persona está). Nada de
  capturas web o de Skool, mensajes de clientes o de WhatsApp, placas de premio de cerca, historias promocionales,
  afiches, miniaturas de YouTube ni la tarjeta de Twitter de las fotos de Hormozi (recortarla). Alex Hormozi no es
  cliente: nunca solo, solo en la foto con el cliente.
- Todo va en `casaubon/remotion/public/media/` y en el plan como `"media/<archivo>"`. La tarjeta mide 880x620 (1,42) y
  recorta al centro: `tarjeta(t0, src)` para fotos horizontales y b-roll; `tarjeta(t0, src, encaje="contain")` para
  capturas de perfil (2,7-3,8 de ancho) o lo que no se puede cortar; `pos="50% 20%"` para fotos verticales de personas
  (no cortar la cabeza). En la lista, las mismas claves en el ítem.

## 5. Colores

- `oscuro` de `paleta` para las pantallas con tarjeta (con viñeta, como el bordó de Rolón); `medio` para las palabras
  solas; `CREMA` de pareja; `BLANCO` para la lista; `LIMA` para el b-roll en blanco y negro.
- Nada de texto de un color sobre un fondo del mismo tono (memoria `rojo-sobre-rojo-medir-contraste`): `control.py`
  mide el contraste de cada bloque.

## 6. Efectos de sonido

5 a 10 en todo el video, de `~/.claude/skills/edicion-heras/sfx/`: `clic_*` en el corte a cada palabra sola,
`impacto_grave` donde entra o vuelve la música, `riser_reverso` antes de una pantalla de color que abre sección (con
`"fin"`), `brillo` cuando entra la palabra del CTA. Ninguno más de 3 veces ni dos iguales seguidos; -14 a -20 dB.
