# Lo que muestra el editor en el Loom (valores leídos del panel de Premiere)

> Ojo: los 4 reels no siguen todo esto. El interletrado real va de -30 a -90 (la skill usa -0,05 em) y el desenfoque 20
> solo se ve en el CTA; el resto del texto entra con un fundido de 5 a 15 cuadros. Manda `estilo.md`.

Fuente: `loom/Edición Manu 1` (5:00) y `Edición Manu 2` (3:22), cuadros a 1 por segundo leídos con OCR y mirados
a resolución completa (`loom/cuadros/`). Secuencia "manu 9", 1080x1920, timecode con punto y coma (29,97 cps).

## Texto (Gráficos esenciales)

| Capa | Letra | Tamaño | Interletrado | Interlineado | Alineación | Posición del clip |
|---|---|---|---|---|---|---|
| Línea chica ("Imagínate que") | Sequel Sans **Light Head** | **85** | **-60** | 0 | centrada | Y 960 |
| Línea grande ("te invitan") | Sequel Sans **Semi Bold Head** | **169** | (-60, lo dice él) | 0 | centrada | Y 1065 |
| Cursiva ("a dar una charla") | SignPainter **HouseScript** | **129** | -13 | 0 | centrada | Y 1170 |

- Relleno blanco. En el proyecto de ejemplo está prendido un **trazo de 4 px exterior** en una capa, pero él dice que
  no usa sombra salvo que el texto se pierda.
- **Sombra cuando hace falta:** negra, opacidad 100, ángulo 135°, distancia 3, tamaño 6, **desenfoque 205** (muy
  difuminada, "bien chill").
- Cada línea es un clip de texto aparte en su propia pista (V4, V5, V6): entran en momentos distintos.
- Las posiciones son del clip de gráfico (el punto de anclaje de la capa está en 540, 960): el alto real en pantalla
  hay que medirlo en los reels.

## Entrada "dese opa" (preset propio)

- **Desenfoque gaussiano** en la capa de texto: **20,0 → 0** con dos fotogramas clave separados ~12 cuadros
  (~0,4 s), "Horizontal y vertical", "Repetir píxeles del borde" prendido.
- **Opacidad** 0 → 100 en el mismo tramo ("de 0 a 100 los dos").
- Se ve como el texto que aparece "despacito" y se enfoca.

## Presets de Kyle Pritchard que usa (gratis)

- FADE IN / FADE OUT (opacidad de entrada y salida), **FLICKER** (destello: titila al entrar).
- SLIDE DOWN / LEFT / RIGHT: "no los uso mucho, prefiero jugar con los zooms".
- **SLOW ZOOM IN / OUT** y SMOOTH ZOOM IN / OUT: los aplica sobre una **secuencia anidada** (texto + video juntos).
- **ROUND EDGES**: es el efecto "Bordes rugosos" con Tipo *Rugoso*, **Borde 225**, Intensidad 10, Influencia
  fractal 0, Escala 100, Complejidad 2. Da esquinas redondeadas con el borde difuminado. En el ejemplo va sobre un
  clip 4K a escala 25 %, o sea ~56 px de borde en la salida.

## Otros

- b-roll horizontal dentro de la pantalla: secuencia anidada con el video a escala 25 % (4K) y ROUND EDGES; el texto
  "adentro" con el mismo desenfoque de entrada.
- Pantalla con el b-roll arriba: secuencia anidada en posición Y **287** (la tarjeta arriba y él abajo).
- Color de Lumetri aplicado a los clips de cámara.
- Fondo de color: con el cuentagotas sobre el propio video.
- Fondo blanco con letra negra para dar énfasis.
- La música: "juego con la música" (no muestra niveles).
