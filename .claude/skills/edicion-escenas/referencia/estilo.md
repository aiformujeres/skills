# Loidi con escenas (formato B de Manu): lo medido y en qué se aparta de la base

Sale de `analizar-edicion` (`~/Claude-bases/2026-10-19 analisis edicion formatos IG Manu/`, sección 3). Referencias:
`20261015_DehFC9VRxyr` (podcast + escenas de película) y `20250930_DPOhO1Kjc5b` (Loidi, fotos IA con paneo).
Prueba: clip 10 "Mi miedo era que las chicas no me den bola" (19/10/26, `~/Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-19 formatos IG/B escenas - 10 mi miedo era que las chicas/`).

## Qué lo hace reconocible (3 líneas)
- La cara del que habla y, cuando la frase nombra algo mostrable (literal o metáfora), una escena de ~2 s que lo muestra.
- La escena va a lo ancho con franjas negras (se nota que es un inserto) y el subtítulo sigue encima, en el mismo lugar.
- Ritmo de 8-10 escenas por minuto, cargado al principio; el cierre, solo cara.

## Recursos firma
| Recurso | En cuántos videos | Cada cuánto | Cómo entra y sale | Componente en Estilo.tsx |
|---|---|---|---|---|
| Escena a lo ancho con franjas | Deh 13 de 13 escenas | 10,1 por min (Deh) | Deh: corte seco con la 1ª palabra (+2 cuadros); skill: corte seco (fundido 6 cuadros solo como opción) | `Escena` |
| Foto con paneo lineal | Loidi 6 de 8 (IA, a pantalla completa) | 3,6 por min | corte seco, 1-4 cuadros tras la palabra | `Escena` con `foto=True, pan` (solo foto real) |
| Título en 2 líneas | Loidi (en cajas) | 0,3-4,3 s | aparece y se va; acá sin caja, blanco con sombra como el subtítulo de Deh (juez1) | `Titulo` |
| Frase clave tipeada en mayúscula | Loidi (6 frases, 3 tipeadas) | 2-3 por video | tipeo + clic | `Tipeo` |

## Referencia contra prueba
| Medida | Deh (DehFC9VRxyr) | Loidi (DPOhO1Kjc5b) | Prueba (clip 10) | Por qué |
|---|---|---|---|---|
| Escenas | 13 en 77,5 s | 8 en 133 s | 9 en 55,4 s (1ª vuelta 8) | |
| Escenas por minuto | 10,1 | 3,6 | 9,7 | regla 8-10 |
| Tiempo con escena | 32,3 % | 14,2 % | 34,5 % | tope de Manu 45 % |
| Tramo de 30 s más cargado | 44,1 % (0-30 s) | 23,3 % (0-30 s) | 43,1 % | tope 45 % también por tramo |
| Duración de escena | 1,23-2,50 s (med. 2,13) | 1,9-3 s (med. 2,35) | 1,2-3 s | |
| Cierre sin escenas | últimos 13 s | 120-133 s | últimos 14,2 s | |
| Entrada / salida | corte seco 13 de 13 | corte seco 8 de 8 | corte seco (variante "con fundido" de 6 cuadros, pedido de Manu) | el fundido dio doble imagen (juez1 7,5) y choca con la regla de 1-2 cuadros |
| Tamaño | a lo ancho, franjas 98-191 px arriba, 102-353 abajo | pantalla completa | a lo ancho, franjas de 130 px (1080x1660) | como Deh |
| Origen | películas (derechos: no va a anuncios) | fotos IA quietas | b-roll de Manu + Mixkit videoFree | gratis y con licencia; nada de IA |
| Cara (alto / centro y) | ~0,20 / 0,29 | 0,17 / 0,28 | 0,21 / 0,29 (barbilla 758) | menos aumento sobre el 4K de 3/4 |
| Subtítulo | Montserrat bold #F8F7F3 ~41 px, y 1005, 3 palabras, bloque entero de una, todo blanco | Montserrat Light, y 817, 2 palabras | Poppins 56 px #F8F7F3, centro y ~1005, bloque entero, sin color clave | mismo lugar y modo que Deh, letra de la base |
| Música bajo la voz | 14,5 LU (capa suave desde el inicio) | | 15,8 LU, entra con la 1ª escena, calla antes del remate | a 15,5 el peor 10 % daba < 10 |
| Cuadros por segundo | | | 30 (crudo 23,976) | error conocido de la base |
| Cámara | | | crudo SDR bt709; contraste 1,08 | juez1: plano chato y verdoso contra los originales |
