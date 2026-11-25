# Manu Casaubon (entrevistas): lo medido y en qué se aparta de la base

Sale de `analizar-edicion` (`~/Claude-bases/2026-10-19 analisis edicion formatos YouTube Manu/entrevista/`):
6 videos de 2022 ("Qué hace un X, cuánto gana"), ref OGgqkJpjoFI. El diseño nuevo es el "A · Grafito" de
`rediseno/REDISENO.md` (pedido de Manu: más clean). "Base" = valor de la plantilla 16:9 sin tocar.

## Qué lo hace reconocible (3 líneas)
- Intro de Manu solo a cámara (~76 s) y después la llamada: las dos cámaras lado a lado, Manu a la izquierda.
- El tema siempre arriba al centro y las preguntas de Manu en placa a pantalla completa (~1 por minuto).
- Corte seco entre doble, solo y placa, ~4,8 cambios por minuto, sin zoom ni subtítulos.

## Recursos firma (los que están en la mayoría de sus videos)
| Recurso | En cuántos videos | Cada cuánto | Cómo entra y sale | Componente en Estilo.tsx |
|---|---|---|---|---|
| Doble (2 tarjetas lado a lado) | 6 de 6 | 49 % del tiempo después del intro; tramo 13,8 s (7-25) | Corte seco; la primera vez, entrada a la llamada (suben 24 px, 0,96 a 1, 14 cuadros) | `doble` |
| Solo (tarjeta centrada del que habla) | 6 de 6 | ~21 %; tramo 15,4 s (5-20,5) | Corte seco | `solo` |
| Placa con la pregunta | 6 de 6 | 1,03 por minuto (0,73-1,58), 6,5 s (4,5-10) | Por corte; la pregunta entra por palabra, sale con fundido 0,25 s | `placa` |
| Tema fijo arriba | 6 de 6 | Siempre en doble, solo y placa | Fijo; fundido 0,2 s si cambia | pastilla del tema |
| Rótulo nombre + rol | 6 de 6 | Una vez por persona | 0,5 s después del primer plano, sube 12 px en 0,3 s | rótulo |
| B-roll (stock o captura) | 6 de 6 | 0,93 por minuto, 7,2 s (4,5-11,5) | Corte seco, pantalla completa | `broll` |
| Intro de Manu a cámara | 6 de 6 | Al principio, 64-98 s | Corte seco | `intro` |

## Números contra la base
| Medida | Manu Casaubon (entrevistas) | Base | Se usa | Por qué |
|---|---|---|---|---|
| Cambios de plano por minuto | 4,8 (3,8-6,9) | - | 3,8-6,9 (aviso en planos.py) | Medido en la llamada (el kit da 7,95 pero cuenta el stock del intro) |
| Plano más largo | doble 25 s, solo 20,5 s | - | aviso si pasa | Medido |
| Unión mediana | se recorta por respuestas, sin jump cuts | 0,12 s | respiro 0,3 s (corte de YouTube) | No hay cortes dentro de una respuesta a la vista |
| Cara (alto, en 1080) | doble ~20 %, solo ~30 % | la del crudo | tarjetas 840x735 y 1188x760 (más cara que el original) | Diseño A: sin barra de Mac, más alto útil |
| Música bajo la voz | 13,9 LU (9,3-16,5); casi nada en el hook | 15,5 LU | 14,5 LU | Cerca de lo medido y dentro del rango 14-18 de musica.py |
| Subtítulo | no tiene (6 de 6) | Poppins 700 54 px | sin subtítulo | Medido |
| Punch-in | ninguno (armado fijo) | 1,08 en cortes | sin zoom | Medido |
| Efectos por minuto | casi ninguno (el kit no los separa de la voz) | - | ninguno salvo pedido | No validado a oído |
| Letra | condensada tipo Bebas + Helvetica + sans | Poppins | Inter 400/500/650/700 | Diseño A: una sola familia |
| Placa | mayúsculas condensadas 138 px con contorno, sobre stock | - | Inter 700 112 px, clave en #7DE6DB, fondo liso (sin stock) | Diseño A: se lee mejor |
| Sonoridad | -18,4 LUFS | -14 | -14 | YouTube |

## Lo que es de rodaje
Zoom con la webcam de cada uno; Manu con auriculares; intro en su cuarto con luz cálida y cámara buena. Para el
diseño nuevo conviene cada cámara por separado (ver "Qué pedirle a Manu que grabe" en `SKILL.md`).
