# Laura Sofía Aristizábal: lo medido y en qué se aparta de la base

Sale de `analizar-edicion` (`~/Claude-bases/2026-10-19 analisis edicion Laura Sofia/`, 10 reels del formato A
"voz en off + persona + imágenes"). "Base" = valor de la base común.

## Qué la hace reconocible (3 líneas)
- Ella a cámara solo el 38 % del tiempo: su voz sigue sobre b-roll cinematográfico a pantalla llena, cortes secos.
- Algo nuevo todo el tiempo (137 cortes por minuto) y ráfagas de fotos: una distinta cada 2 cuadros, 0,5-1,5 s.
- Placas de color con texto grande que se arma palabra por palabra en 3 tamaños, y subtítulo de una sola palabra.

## Recursos firma
| Recurso | En cuántos videos | Cada cuánto | Cómo entra y sale | Componente en Estilo.tsx |
|---|---|---|---|---|
| B-roll a pantalla llena | 10 de 10 | cada 2-5 s | corte seco, empuje leve 1,00 a 1,04 | `Broll` |
| Ráfaga de fotos | 7 de 10 | 1-3 por minuto, muchas en el hook | foto nueva cada 2 cuadros | `Rafaga` |
| Placa de texto | 9 de 10 | 3-5 por minuto | cada palabra entra en 3 cuadros; g 132 / m 92 / c 50 px | `Placa` |
| Logo de app / gráfico simple | 6 de 10 | cuando nombra una app | sobre fondo claro, sin subtítulo | `Logo`, `Chat`, `Herramientas`, `Flujo` |

## Números contra la base
| Medida | Laura | Base | Se usa | Por qué |
|---|---|---|---|---|
| Cortes por minuto | 136,9 (mediana entre cortes 0,25 s) | - | ~130 con ráfagas | es el estilo |
| Plano más largo | 3,75 s | - | 2,0-3,7 s | |
| Persona en cuadro | 38 % | - | 37 % | |
| Cara (alto) | 18 % | 25 % | lo que dé el crudo | set abierto con micrófono = rodaje |
| Música bajo la voz | 13,2 LU, hook 27 LU | 15,5 LU | 15,5, hook mudo | preferencia de Leandro |
| Subtítulo | 1 palabra, Helvetica Neue Bold 62 px (56-71), 52-56 % del alto | Poppins 58, 3 palabras | igual que Laura | medido |
| Efectos por minuto | 95,9 | - | ~15-20 | pop/whoosh en cada placa, logo y ráfaga |
| Voz | -14,5 LUFS, 3,25 palabras/s | -14 | -14 | |
