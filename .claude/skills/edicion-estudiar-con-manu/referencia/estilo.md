# Manu Casaubon (Estudiar con Manu): lo medido y en qué se aparta de la base

Sale de `analizar-edicion` (`~/Claude-bases/2026-10-19 analisis edicion formatos YouTube Manu/estudiar/`: `spec.json`,
`ANALISIS.md`, `hoja_resumen.jpg`). 6 videos, primeros 240 s medidos. Manda el armado 2026 (Vyaw2i57Knc); lo de 2023
(_CO55yQJYWc, KQh72MsfBG4) entra como recursos opcionales. "Base" = valor de la plantilla 16:9 sin tocar.

## Qué lo hace reconocible (3 líneas)
- Hook de ~30 s armado como montaje: stock a pantalla completa con una pregunta en pantalla por plano (1 a 3 s en Vyaw), corte seco.
  En la skill, más rápido (Leandro 19/10/26): cada texto 1,5 s como mucho, pregunta larga partida sobre planos de ~1-1,5 s.
- Texto grande blanco con una palabra gigante en color (celeste #A0FFF6 en degradé a blanco, amarillo #F6D408/#FFCC00, rojo #9F0000).
- Ritmo rápido (14,5 cortes/min) y la mitad del tiempo sin su cara; subtítulo MAYÚS blanco de 3 palabras, sin animación.

## Recursos firma
| Recurso | En cuántos videos | Cada cuánto | Cómo entra y sale | Componente en Estilo.tsx |
|---|---|---|---|---|
| Stock a pantalla completa con título: línea chica blanca (83 px) + palabra gigante (175 px, celeste en degradé, amarillo o rojo) + remate amarillo (80 px) | 4 de 6 en el hook; Vyaw todo el video | hook: uno cada 2-3 s; cuerpo: uno cada 10-20 s | corte seco; las palabras aparecen con la voz | `broll` con `titulo` |
| Frase de 2 líneas blanca (100 px) sobre stock | Vyaw | cuando la frase es la idea | corte seco, línea por línea con la voz | `broll` con `frase` |
| Stock sin texto (sigue el subtítulo) | 6 de 6 | relleno para sacarlo de cámara | corte seco | `broll` solo |
| Palabra gigante en color sobre el set, debajo del mentón (amarilla #FFCC00; la roja #9F0000 con borde solo sobre stock) | 5 de 6 | ~1 cada 20-30 s | corte seco, con la palabra dicha | `palabra` |
| Texto gigante apilado 2023: 2-3 líneas blancas (hasta 180 px), la última en celeste #41DCDD; acá debajo del mentón, interlineado 1,08 | CO55 (~5/min) | opcional, para remates | corte seco, línea por línea | `apilado` |
| Subtítulo MAYÚS blanco, Montserrat Black 70 px, 3 palabras, centro en y 904, sombra sin borde | Vyaw (en 2024-25 solo el hook) | siempre; se esconde con título o apilado | corte seco entre bloques | `Subtitulos.tsx` |

No están en la skill (opcionales, se suman como `case` si el guion los pide): número gigante que se escribe dígito a
dígito con billete (serie "Cuánto cuesta"), captura en tarjeta redondeada sobre gris #E6E6E6 (radio 24), logos sobre
blanco, tarjeta de Instagram al cierre, notificación falsa "Manuca: suscribite", sticker recortado, lista celeste con guion.

## Números contra la base
| Medida | Manu (Vyaw 2026) | Base | Se usa | Por qué |
|---|---|---|---|---|
| Cortes por minuto (incluye b-roll y textos) | 14,5 (12,7 a 16,5 en 6 videos) | - | 14 a 17; el hook más denso | firma del formato |
| Plano sin corte (mediana / máx.) | 2,9 s / 19,6 s | - | igual | |
| Tiempo sin la cara | 52 % | - | 45 a 55 % | stock + textos |
| Pausas de 350 ms o más | 3,5 por minuto | pausa 0,5 / respiro 0,3 | base | cortar.py ya las deja así |
| Cara (alto) | 11-14 % | la del crudo | la del crudo | rodaje |
| Música bajo la voz | 8,6 LU (6,8 a 18,9) | 15,5 LU | base 15,5 | dentro del rango medido; más alta tapa la voz en el celular |
| Subtítulo | Montserrat Black 70 px, MAYÚS, 3 palabras, y 904, sin animación | Poppins 700 54 px, 5 palabras | el de Manu | firma |
| Punch-in | salto 1,30 (con b-roll) | 1,08 | 1,0 / 1,2 alternado | spec corte.punch_in_set |
| Efectos por minuto | ~11 (click 6,5, golpe 3,3, pop 1,5) | - | 11 a 14 | pegados a cortes y textos |
| Cuadros por segundo | referencias a 30; crudo a 23,976 | 30 | la del crudo (23,976) | Leandro 19/10/26: 24->30 da tirones |
| Look | set oscuro y cálido (rodaje) | sin look | contraste y saturación +5 %, sepia 0,06, solo cámara | spec color.ajuste_crudo, aplicado tras el juez 19/10/26 |

## Letra y colores
- Montserrat Black (900) y ExtraBold (800). Gratis (Google Fonts, OFL). Copia en `remotion/public/fuentes/` (sale de
  `~/Trabajo/2 Recursos/Material de edición/Recursos edicion/FUENTES SUBTÍTULOS/MONTSERRAT (Principal)/`).
- Amarillo #F6D408 (títulos, remates, resaltado) y #FFCC00 (palabra sobre el set); celeste #A0FFF6 (2026, en degradé a
  blanco) y #41DCDD (2023, apilados); rojo #9F0000 con borde oscuro; lima #D9F655 (resaltado raro).

## Muestra (19/10/26)
`~/Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-19 formatos YouTube/estudiar/` (hook 6-21 s + cuerpo 83-160 s
del crudo, 88 s). Su `plan.py` es el `scripts/plan_ejemplo.py` de la skill.

## Hook rápido (Leandro 19/10/26)
Sobre la muestra v2: "se queda demasiado tiempo el tema de las preguntas; tiene que ser más dinámico" (había preguntas
de 2,4 a 4,2 s sobre un mismo plano). Regla de la skill, más rápida que Vyaw (11 cambios en 30 s):
- Cada texto del hook, 1,5 s como mucho desde su primera palabra (`TOPE_PREGUNTA`). Sale seco apenas termina la voz.
- Pregunta larga: en pedazos de 2 a 5 palabras, cada uno sobre otro plano (stock o set con punch-in), ~1-1,5 s cada uno.
- Entrada palabra por palabra con la voz; la palabra gigante con un pop de 3 cuadros (1,12 a 1,0). Sin fundidos.
- Ningún plano del hook quieto más de 2 s (`TOPE_PLANO_HOOK`). Muestra v3: 17 cambios en 22,8 s (45/min), el más largo 1,85 s.
