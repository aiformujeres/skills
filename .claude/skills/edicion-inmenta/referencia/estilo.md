# Estilo inmenta para anuncios: qué va en cada frase

Análisis completo: `~/Claude-bases/Inmenta Digital - analisis edicion 2026-09-30/ANALISIS - como hace los videos
inmenta.md` (10 reels más vistos, medidos cuadro por cuadro; capturas en `recursos/capturas/`). El formato que copiamos
es el **consejo a cámara** (01, 04, 08, 09): ella habla en una toma y la pantalla pinta lo que dice.

## Las 5 reglas
1. **El texto vive en la escena:** detrás de la cabeza, saliendo de la mano, recortado. Nunca flota en un lugar neutro.
2. **La clave grande, los conectores chicos:** grotesca negra ancha para la clave, serif cursiva fina para el resto,
   manuscrita gigante solo para una palabra emocional.
3. **Las palabras entran por corte cuando se dicen**, sin animación. Solo se mueve lo que nace de un gesto (la mano).
4. **Un tratamiento distinto por frase** y un plano nuevo en cada corte.
5. **Sonido mínimo:** efecto solo en lo que aterriza o se dispara; música 12-17 LU bajo la voz.

## Qué técnica va en qué frase (el 06 como modelo, `scripts/plan_ejemplo_06.py`)
| Tipo de frase | Bloque | Cómo | De qué video de inmenta |
|---|---|---|---|
| Hook (1-2 s, quién es el público) | `libre(..., detras=True)` | La frase entera desde el cuadro 0, detrás de la cabeza, tamaños que bajan (cap 120 / 88 / 66); la cámara se acerca 6 % y la cabeza entra en la última línea | 01, toma 1 |
| Frase con una palabra clave al final ("si hoy estás haciendo tus ANUNCIOS") | `titulo` | Complemento en serif arriba palabra por palabra, clave en grotesca abajo; cap 64-100, más chico cuanto más larga la clave | 08 |
| Enumeración de 3-4 acciones cortas ("escribes, editas, lanzas tú") | `mano` | Cada palabra sale de un dedo de la mano de la IA y sube a su lugar en 4 cuadros, con desenfoque; pop al aterrizar | 09 (palabras desde la sien) |
| Frase emocional corta ("déjame hacerlos yo por ti") | `libre` (escalera) | Diagonal con cuatro tamaños: serif chica, grotesca, serif media, manuscrita gigante en la clave | 01, toma 3 |
| Imperativo o cambio de tema ("dedícate a tus CLIENTES") | `recortado` | La serif muerde la clave con un contorno de 15 px y deja ver la escena | 10 |
| Serie paralela ("hacer tus guiones / editar tus vídeos / configurar tus campañas") | `titulo` uno por frase | En el medio, un golpe: acercamiento en 3 cuadros + blanco y negro con el texto en negro; vuelve el color en una palabra (clic) | 09, hook 5 |
| Cifra ("más de 50 negocios") | `libre` detrás + `libre` delante | El número gigante (cap 230) partido por la cabeza a la altura de la cara, el complemento en serif alrededor | 01 + 06 |
| Lista de lugares o ítems | `libre` | Serif con la palabra clave en grotesca en el medio | 04, 08 |

## Medidas fijas
- **Letras:** Archivo Black (grotesca), Instrument Serif Italic, Sacramento (manuscrita), las tres de Google.
- **Color:** rojo #b30d14 sobre la pared clara de la IA (el amarillo #fce877 del 01 da contraste 1,0-1,8); negro
  #141414 en el blanco y negro.
- **Dónde:** títulos arriba de la cabeza (techo y 420-440); todo en y 270-1248, x 65-1015; nada sobre la cara.
  Ojo con la columna derecha desde x 888 a partir de y 845 (botones de Reels).
- **Tiempos:** cada frase completa 0,7 s o más en pantalla; nunca más de 1,7 s sin texto.
- **Cámara:** un plano por corte del crudo, alternando abierto (1,0) y cerrado (×1,3), ancla arriba de la frente,
  deriva 3,5 %/s (1,5 %/s en planos de más de 4 s).
- **Luz (persona_real.py GRADE7):** fondo a media luz (Y' = 0,95·Y^2,0), cara clara (Y' = 0,97·Y^1,15).
- **Sonido:** voz -14 LUFS, música ~13,5 LU bajo la voz (la v4 aprobada), hook casi sin música. En el 06, 6 efectos en
  21 s: pop en cada palabra que sale de la mano, whoosh en el golpe, clic cuando vuelve el color.

## Rangos de inmenta (tarjeta de control, videos 01, 04, 08 y 09)
| medida | inmenta | 06 v7/v8 |
|---|---|---|
| cortes/min | 10,8-32,1 | 30,8 |
| segundos sin corte | 1,47-3,95 | 1,48 |
| plano más largo s | 3,5-9,1 | 4,6 |
| zoom %/s | 0,48-7,2 | 3,23 |
| brillo | 0,40-0,48 | 0,45 |
| contraste | 56,1-63,3 | 61,3 |
| cara % del alto / y % | 13-19 / 41-51 | 18 / 51 |
| texto sobre la cara % | 0-12 | 0 |

Fuera a propósito en el 06: efectos por minuto (47,7 contra 123-194) y música en el hook (casi sin música).

## Lo que no se parece (rodaje)
Inmenta graba en plano medio, de día y con gestos que disparan efectos (chasquido, palma en la lente). Con un crudo de
primer plano en un cuarto oscuro, la oficina la pone la IA y el blanco y negro vuelve con un clic, no con un gesto.
Para un rodaje nuevo, la lista de tomas de la sección 6 del análisis habilita el resto (texto en perspectiva, palma,
celular que revela).
