# Dollar Dorado: lo medido y en qué se aparta de la base

Sale de `analizar-edicion` (`~/Claude-bases/2026-10-25 analisis edicion Dollar Dorado/`, 6 reels H2 de octubre 2026:
Der-Ff8toxo, DeuMKfvt9en, Dew0A6yNhQk, Dezw1owt8X8, De2JWLSt5Nw, De7XPTXtxhG). "Base" = `estilo.json` de LISTA_COMUN.

## Qué lo hace reconocible (3 líneas)
- 16:9 dentro del vertical (negro arriba y abajo) con texto chico sans palabra por palabra al costado opuesto de la cara,
  una palabra grande Bold 2,3x por bloque y 2-3 remates en serif cursiva Didone con punto.
- Cine cálido que cambia cada 2 a 5 s: b-roll propio (jet, auto, gimnasio), pantallas rehechas tipo Google, punch-ins
  de 20-30 % sobre la cara. 43 bloques de texto por minuto, 28 cortes por minuto, plano máximo 4,5 s.
- Voz seca a -14 LUFS a 4,2 pal/s, cama de música desde el segundo 0 a 13 LU, 2-3 efectos por video, placa blanca final.

## Recursos firma (los que están en la mayoría de sus videos)
| Recurso | En cuántos | Cada cuánto | Cómo entra y sale | Componente en Estilo.tsx |
|---|---|---|---|---|
| Chico sans Medium ~37 px palabra por palabra | 6 de 6 | cada palabra | aparece seco con la palabra, se va con el bloque | `Bloques` (chico) |
| Grande Bold 2,3x (cifras y palabra clave) | 6 de 6 | 1 por bloque (43/min) | fade 6 cuadros, 2 cuadros después de la palabra; salida seca | `Grande` |
| Serif cursiva Didone centrada | 6 de 6 | 2-3 por video | palabra por palabra, corte seco de cámara al entrar | `Serif` |
| Punch-in seco sobre la cara | 6 de 6 | cada 2-3 s | corte seco, sin zoom dentro del plano | `Camara` (NIVELES) |
| Pantallas rehechas (Google, docs, anuncios) | 4 de 6 | 33 % del tiempo | corte seco, fondo oscuro, sin texto inventado | `Insertos` (Doc, Timeline, Ads) |
| Placa blanca #EFEDF1 | 6 de 6 | al final | corte seco al terminar la voz | `Placa` |

## Números contra la base
| Medida | Dollar Dorado | Base | Se usa | Por qué |
|---|---|---|---|---|
| Cortes de cámara por minuto | 27,9 (21-52) | - | punch-ins: 21 piezas en 51 s, máx 3,3 s | el crudo no tiene b-roll rodado |
| Plano más largo | 4,85 s (4,1-6,8) | - | 3,3 s | regla "nunca más de 3,2 s sin cambio" |
| Unión mediana | - | 0,12 s | 0,12 s | base |
| Cara (alto / centro y) | 10 % / 60 % | 0,25 / 0,30 | 0,20 / 0,52 | techo del crudo (el cliente 25-28 %) |
| Música bajo la voz | 13,2 LU desde 0 s | 15,5 LU | 14,5 LU, con música en el hook | musica.py exige 14-18; muda en el remate del hook |
| Subtítulo | chico 37 px Medium palabra por palabra | Poppins 700 58 px, 3 palabras | Montserrat Medium 48 px | regla de 40 px de Leandro |
| Palabra grande | Bold 2,3x, fade 6 cuadros | - | igual | medido en H2 |
| Efectos por minuto | 2-3 por video | - | 4 por video | whoosh, riser, impacto, whoosh rápido |
| Contraste / saturación | 46 / 41, sombras teal | - | grading contrast 1,12 saturate 1,32 brightness 1,06 | da 33 / 31 sin quemar la piel |
| Voz | 4,25 pal/s, -14,35 LUFS | -14 | la del crudo | no se toca |
| Texto que no se dice | 6 % | 0 | 0 | regla de Leandro |

## Lo que la tarjeta marca siempre y por qué (no son errores)
- `cortes_min` bajo: el detector del kit no ve los punch-ins de 6-22 %. Contar las piezas en `datos.json`.
- `con_cara_pct` 91 contra 8: a Toni el detector no le ve la cara. Toni está a cámara el 67 % del tiempo.
- `texto_sobre_cara_pct`: la caja de cara del cliente es enorme; el remate serif bajo el mentón cae adentro. Mirar la hoja.
- Letra de menos de 40 px: palabras sin astas ("en", "de") miden 33-39 con cuerpo 48. Decisión del 25/10: queda en 48.
