# Estilo Gabriel Álvarez: medidas (13 reels, 17/10/26) y lo aprendido en "Recaída y acción" (v1-v6)

Fuente: `~/Claude-bases/2026-10-17 analisis edicion Gabriel Alvarez/ANALISIS - como edita Gabriel Alvarez.md`.

## Medidas de Gabriel
| Qué | Gabriel | Skill (render.py / plan.py) |
|---|---|---|
| Actos | historia partida -> destello -> moral completa | igual |
| Historia | 32-80 % (mediana 57; los que pegan 70-75) | `DESTELLO_PALABRA` ~70 %; `render.py linea` avisa fuera de 63-75 % |
| Moral | 10-22 s, él a pantalla completa, sin imágenes | `ZOOM_MORAL` por pieza (1,00/1,04 solo en cambio de toma) |
| Costura | y 800-850 de 1920 (DX5: 728) | `LINEA` 830 |
| Persona abajo | cabeza y torso, cara ~13 % del alto | `VENTANA_Y` 330 (pelo ~70 px bajo la línea) |
| Imágenes | IA B/N, una cada ~2,3 s (1,4-4,0), 9-16 por historia, corte seco, casi quietas | `IMAGENES`; degradé oscuro abajo (`DEG_Y0` LINEA-400, `DEG_MAX` 0,50) |
| Destello | 0,2-0,4 s, pico 0,97-0,99 | 12 cuadros: fuga naranja -> blanco -> cola rosa/roja (screen) |
| Subtítulo | sans geométrica bold, 3-7 palabras, 1-2 líneas, clave 2-2,5x | Poppins Bold `CHICA` 74, `CLAVE` 140 (1,9x), `MAX_ANCHO` 940 |
| Dónde | historia: sobre la costura (y 600-830); moral: pecho (y 850-1050) | `BASE_HISTORIA` LINEA-30; `CENTRO_MORAL` 1190 (por la mano/micrófono de Leandro) |
| Entrada de palabra | fundido 0,1-0,2 s, gris -> blanco, desenfocada -> nítida | `FUNDIDO` 0,13 (4 cuadros), `ENTRADA_RADIO` 5 |
| Brillo de letra | halo blanco Gaussiano ~16 px, opacidad ~0,34; sobre todo en la clave; sin sombra oscura | `BRILLO_RADIO` 16, clave 0,40, resto 0,25; `SOMBRA` fina 0,22/0,12 |
| Voz | 4,15 pal/s (3,4-4,7), 0 pausas >= 350 ms | `VEL` 1,08 + `pausas.py` (> 0,25 s a ~85 ms) |
| Cortes | 21,5 cambios/min | Leandro v6: 34/min (muchas trabas: grabar tomas largas) |
| Música | piano/ambiente en La menor, sin batería ni voz, 6 LU bajo la voz | 9 LU (decidir con Leandro), bajón en el destello |
| Total | -14,3 LUFS, 59 s mediana | -14 LUFS, pico <= -1 dBTP |
| Cierre | "Yo soy ... y si conectaste con este mensaje, no te olvides de seguirme" | guion |

## Color de la persona (v6)
- Brillo de cara (Y media del centro de la cara, 0-255): Gabriel 43-95 (mediana ~64), crudo de Leandro 79,
  v4 68 ("me veo muy oscuro"), **v6 88** (bien). Gamma 0,80 daba 97 (lavado).
- `COLOR` por defecto (v6): balance 0,96/1,00/1,05, sat 0,92, niveles 0,015-0,97, gamma 0,86, curva S 18 %, viñeta 0,18
  desde r 0,45. Piel R-B 54-58.

## Variante DX5 (video arriba, v5 = 8/10)
`plan.TOMAS` = cámara que se mueve por toma (acercar, alejar, paneo; 70 % seno + 30 % lineal, recorrido 15-25 %),
2 encuadres por imagen, luz que respira (`LUZ` 0,07) y grano en movimiento (`GRANO` 0,035). Sube el puntaje; lo que
lleva al 9 es video IA real de un solo personaje (Kling, Runway, Veo, Hailuo: 15-20 clips de 2-3 s, pago).

## Versiones de Leandro (puntajes en el proyecto, `control/vN_puntaje.md`)
| v | Puntaje | Qué cambió | Aprendizaje |
|---|---|---|---|
| v1 | 5 | grabados mezclados, quietos, 3,3 pal/s | imágenes poco literales, ritmo lento |
| v2 | 6,5 | corte sin pausas, 1,05x, letra más grande | el ritmo pesa mucho |
| v3 | 7 | degradé bajo el texto, extintor tapado, 1,08x | `TAPAR` para objetos del fondo |
| v4 | 7,5 | todo Doré (un estilo) | un solo estilo ayuda; noches casi negras no se leen |
| v5 | 8 | video arriba hecho con código | movimiento arriba = DX5 |
| v6 | - | más claro (cara 88), letras con brillo | Leandro: grabados "no tienen nada que ver… muy sobrecargada" -> IA literal, blanco sobre negro |

## Qué falta para 10 (lo que dio el puntaje)
1. Pago: video IA de un solo personaje animado (~9).
2. Guion: fábula en tercera persona de 25-40 s y después la moral.
3. Grabación: fondo con profundidad y luz fría de costado; tomas largas sin trabas.
4. Gratis (~+0,25): cortes de arriba con los de abajo; placa tipo tapa de libro en el cambio a la moral; serif con la clave en cursiva.
