# Estilo Mitxel Gonzalez (reel De4FxgKubnm): lo medido y por qué la skill usa cada valor

Fuente: `~/Claude-bases/2026-10-31 analisis edicion Mitxel Gonzalez/` (`ANALISIS - como edita Mitxel Gonzalez.md`,
`_analisis/imagen/IMAGEN.md`, `_analisis/musica/MUSICA.md`). Referencia: `videos/20261024_De4FxgKubnm.mp4`
(57,4 s, 4:3, 30 fps). Es un estilo de UN solo reel (colab Mitxel + Valhalla): nadie más lo repite.

## Formato
| Medido en De4F | Valor de la skill | Por qué |
|---|---|---|
| Video 4:3 (1440x1080) que en el celular queda con negro arriba y abajo | Salida 1080x1920 a 30 fps; la charla en un 4:3 de 1080x810, y 555-1365 | Es como se ve De4F en Instagram. El negro de las franjas se funde con la charla oscura. |
| Cámara fija: escala 1,000 en todos los planos del set, 0 % de punch-ins | `camara.py`: una sola escala para todo el video | El cambio de tamaño en De4F es otra cámara, no zoom. |
| Cara de Mitxel (Haar): x 47,6 %, y 28,7 %, alto 30,4 % del 4:3 | Cada pieza se corre para que la cara caiga ahí | Misma cara, mismo lugar. Si el crudo trae la cara más grande, la escala queda < 1 y los costados negros los tapa la viñeta. |
| Cierre de 13 s en primer plano cálido, deriva lenta de 60-90 px | Deriva lenta (escala 1,06) en la charla; cierre a 1,25 y sepia desde el fin de la última ráfaga | Arreglo v4: la charla quieta del todo se sentía muerta. |

## Color de la charla
| | Luma | p5 / p95 | Sat. | R-B | Casi negro |
|---|---|---|---|---|---|
| De4F, set | 22,8 | 4,9 / 80 | 80 | +3,7 | 66-69 % |
| v4 (camara.mp4) | 20,1 | 3,6 / 87 | 90 | +2,6 | 65 % |

Cómo se llega: fondo oscurecido con la máscara de persona de Vision (`recorte_lote`), foco elíptico en la cara,
negros aplastados, saturación baja, tono neutro-frío y grano fino. El crudo sin grado daba luma 68 y R-B +28.

## Ráfagas de archivo
| Medido en De4F | Valor de la skill | Por qué |
|---|---|---|
| 3 ráfagas, a los 4,2 / 20,9 / 37,3 s: una cada 16,5 s | `proponer_rafagas.py`: primera a los 4-6,5 s, después cada ~16,5 s, al menos 5 s de charla entre una y otra | Muy regular en De4F. Con 68 s entran 4 (v4: 5,91 / 20,02 / 38,38 / 51,09). |
| Duran 5,0 / 6,0 / 6,9 s | 4,5 a 7 s, ideal 5,5 | |
| Últimos 13 s sin imágenes | Nada en los últimos ~12 s | La conclusión va a cara limpia. |
| ~90 imágenes; mediana 4 cuadros (0,12 s); 75 % de 0,23 s o menos | Rellenos de 3 a 5 cuadros (los nuevos de 3, a pantalla llena) | Es lo que da la sensación de ráfaga. |
| La imagen de la clave dura 0,3-1,1 s y cambia en el cuadro de la palabra (±2) | Clave arranca 0-1 cuadro después de su palabra; dura hasta `clave_max` = 11 cuadros | En la v1-v2 duraban 15-33 y el juez las vio lentas (nota 5). Con 11 subió a 7,5. |
| Un mundo por ráfaga: ciencia, arte clásico, espiritualidad | `mundo` y `busquedas` por ráfaga en `plan.json` | Fuentes gratis por API: Wikimedia, Met, NASA. |
| Destello blanco al entrar, negativo y teñido de 1-2 cuadros, estrobo crema/negro cada 2 cuadros, espiral áurea fija, objetos de catálogo sobre crema, corte a negro, doble exposición al volver | Tipos `blanco`, `neg`, `ten`, `crema`, `negro`, `esp`, `cat`, `estela`; parpadeo crema/negro de 1 cuadro (2 de cada 3 rellenos); 4 cuadros de doble exposición al volver (screen 0,72 a 0,17) | Los recursos firma. Sin ellos las ráfagas se ven parejas. |
| Luma de las ráfagas: R1 86, R2 133, R3 108; R-B +5 a +22 | Tratamiento en `tratar.py`: color apagado, sepia, negros levantados, halo, viñeta, grano; crema #E9E2D0 | En la v4 dio 94-140 y R-B +20 a +27: un poco más cálido. |
| Sin zoom digital en las imágenes | v4 suma zoom lento 1 a 1,08 en la clave | Arreglo propio de la v4 para que la clave no quede muerta. |

## Subtítulo
| Medido en De4F | Valor de la skill | Por qué |
|---|---|---|
| Title Case, 1-4 palabras, una línea | 86 bloques de 1-4 palabras en la v4 | |
| Chica 46-52 px de mayúscula sobre 1080 (32-39 px a la escala del 4:3) | Inter 400 a 66 px de cuerpo: 49-50 px de mayúscula | ~1,3x más grande que De4F, a pedido, para que se lea en el celular (regla de 40 px o más). |
| Clave en negrita cursiva al doble (83-105 px), cierra el grupo | Inter Bold Italic 700 a 129 px (94 px de mayúscula); se achica si no entra en 940 px | Lo más reconocible del subtítulo. |
| Una clave cada 1,3 s (sustantivos y verbos de concepto) | `claves` del plan: v4 49 en 68,6 s (una cada 1,4 s) | |
| Entrada: chica en 2-3 cuadros; clave de gris a blanco en 6-8 | Chica 3 cuadros; clave de gris 0,28 a blanco en 7 | |
| Centro del texto al 58-62 % del alto (a la altura del pecho) | Centro de las chicas al 60,5 % del 4:3, línea de base y 1069 | Medido dentro del 4:3. Ponerlo al 58-62 % del alto total cae muy abajo. |
| Fusión "Diferencia": sobre crema se vuelve azul marino | `difference` (con `--normal`, blanco liso) | Se lee sobre claro y oscuro sin caja. |

## Música (lo que más le gustó a Leandro)
No es una canción: colchón de diseño sonoro en Re, sin melodía. La skill la compone con código (`componer.py`, gratis,
sin samples ni registro de licencias).

| Medido en De4F | v4 | Por qué |
|---|---|---|
| Latido doble ("bum-bum", 0,31 s) cada 1,26 s, primer golpe a 0,04 s | Igual (desvío 0,07 ms) | Es el pulso del estilo. |
| Dron Re1 36,7 Hz + 73/110/147; pad Re3-Re6 | Igual, dron saturado para que se oiga en el celular | El sub solo no se oye en un parlante chico. |
| 94,3 % de la energía abajo de 250 Hz; centroide 138 Hz | 94,3 %; 129 Hz | Deja libre el medio para la voz. |
| Total -23,9 LUFS con voz -14,9: 9 LU abajo; pad -29 | -23,6; pad -28,4 | Nivel fijo, sin ducking. |
| Ráfaga 1: estática que crece en 2 s (+12 dB de agudos) y pitidos de 6 y 12,5 kHz | Sonido `estatica` (+13,4 dB) | Cada ráfaga suena distinto. |
| Ráfaga 2: ruido + sub drop de 150 a 30 Hz en ~2 s; el pico (música a 6 LU de la voz) | Sonido `pico` (6,3 LU) y la música baja 2 dB ahí (`pico_baja_db`) | Con la voz de Leandro, más baja en ese tramo, tapaba. |
| Quiebre al 55 % del video: se van los graves, pad 5 LU más bajo, ~7 s | `quiebre` [a, entrada de la 3.a]; v4 31,0-38,38 (5,0 LU menos) | Hace que la ráfaga siguiente pegue más. |
| Ráfaga 3: bloques de dron de ~1,1 s cortados en seco con el plano | Sonido `bloques` (0-1,1 / 2,0-3,1 / 4,0-4,3 / 4,9-5,3 s desde la entrada) | Si los cortes de plano caen en esos bordes, pega mejor. |
| Último tramo: pad solo, lo más bajo; sube ~12 dB en la última frase y corta en seco | `final` = inicio de la última frase; +11,4 LU en la v4 | Corte seco con rampas de 3 ms (sin click). |

## Mezcla de la v4 (lo que tiene que dar)
Voz -14,5 LUFS (medida en estéreo), música -23,9 (9,4 LU abajo), mezcla -14,4, pico -0,7 dBTP, último cuadro con
brillo 0,104 (mínimo 0,05), 2057 cuadros.
