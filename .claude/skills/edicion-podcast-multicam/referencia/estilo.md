# Podcast multicámara (Darle Forma, Tengo un Plan): lo medido y en qué se aparta de la base

Sale de `analizar-edicion` (`~/Claude-bases/2026-10-19 analisis edicion formatos IG Manu/_analisis/por_video/`:
`20261004_DeFVe4nzRFL.md` = Darle Forma (DF), `20261019_DeqMEo6sKtS.md` = Tengo un Plan (TuP)). Videos en `../videos/`.
"Base" = valor de `estilo.json` sin tocar. Prueba = clip 02 de Manu "Si te interrumpe, decirle pará" (19/10/26),
`Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-19 formatos IG/A podcast multicam - 02 si te interrumpe/`.

## Qué lo hace reconocible (3 líneas)
- Podcast de 2-3 personas en sillón: la cámara corta en quien habla (3-8 cuadros antes de su voz) y mete planos de
  escucha de ~1,5 s del que no habla; el plano de una persona no pasa de 8-11 s.
- Subtítulo chico, blanco, sin caja ni animación, 3-4 palabras justo bajo el mentón: lo que sostiene el ritmo es la
  charla, no la edición (1 solo efecto en todo el video).
- Arranque con la frase fuerte sin música (la música entra con el primer corte) y cierre con destello + placa.

## Recursos firma (los que están en la mayoría de sus videos)
| Recurso | En cuántos videos | Cada cuánto | Cómo entra y sale | Componente en Estilo.tsx |
|---|---|---|---|---|
| Corte en quien habla + plano de escucha | 2 de 2 | 10-12 cambios/min; escucha 1,4-1,7 s cada 8-17 s | corte seco de 1 cuadro, la voz nunca se corta | cámara (`multicam.py camara` + `planos.json`) |
| Título de tesis 2 líneas justificadas (blanco chico + palabra fuerte grande de color) | 1 de 2 (TuP) | 0-4 s | aparece en el cuadro 0, sale con fundido de 8 cuadros | `Titulo` |
| Destello al cierre + whoosh/golpe | 2 de 2 | 1 por video | DF: flash rojo de 14 cuadros (película quemada); se usa golpe coral de 2 cuadros (0,8 y 0,45, mezcla normal, brillo medio 0,35) en el corte. El de 8 cuadros cálido con "screen" + eco se leyó como "fundido a blanco lavado" (juez prueba 02) | `Destello` |
| Palabra gigante de énfasis | 1 de 2 (DF "NATY" 61,87) | 1-2 por video, en la frase clave | Poppins Black, mayúscula ~95 px, blanca, resplandor suave; entra en 7 cuadros (espaciado + foco + opacidad, sin rebote), sale en 6; bajo el mentón (y 783-877 de DF tapa la boca en planos de Manu: barbillas 791-942); x 65-878 por los botones. Prueba 02: AUTORIDAD 32,1-33,7 y SILENCIO 52,4-53,7 | `Enfasis` (`ENFASIS` en plan.py) |
| Placa final (nombre + tesis sobre cuadro quieto) | 1 de 2 (TuP 3,8 s con miniatura) | final | después del destello | `Placa` |
| Marca del programa arriba | 2 de 2 (logo) | todo el video | fija, ~50 % de opacidad | `Marca` (texto: Manu no tiene logo) |

## Números: referencia contra prueba
| Medida | DF | TuP | Base | Prueba (se usa) | Por qué |
|---|---|---|---|---|---|
| Cambios de plano por minuto | 12,1 | 10,4 (12,4 con título y placa) | - | ~24 (23 planos en 55,4 s) | Las referencias conservan las pausas y tapan pocas uniones; la prueba usa el corte apretado de Leandro (13 uniones en 55 s) y cada unión necesita cambio de plano o es un salto. Con un corte sin apretar bajaría a ~12. |
| Plano más largo | 9,9 s (entrevista) | 11,0 s | - | 5,7 s (los dos conductores); Manu 5,2 s (tope 11) | Por lo mismo: las uniones parten los planos largos. |
| Pausas >= 350 ms por minuto | 15,5 | 13,3 | 3,6 (mediana) | ~0 (1 de 0,41 s y 1 de 0,32 s) | Para anuncio manda la regla de Leandro: fluido, sin pausas de 350-600 ms. La de 0,41 s es cambio de turno ("¿Sí?" / "Sí, pero..."). |
| Planos de escucha | 4 de 1,4-1,7 s | 1 de 1,5 s | - | 3 (1,6 s y el silencio del chiste 2,1 s) | Regla 2 de DF: el silencio que vale se tapa con quien escucha. |
| Cara (centro y) | 32-35 % del alto en los planos cerrados (~29 % de mediana) | ~28 % | 0,30 | 35 % del alto del recorte | Recorte del 4K por plano: general 2160, medio 1620, cerrado 1440, primer 1080 (techo 1,78x). |
| Música bajo la voz | 24,9 LU | 17,8 LU | 15,5 LU | 17,0 LU | Las dos más bajas que la base; 17 queda en el rango de control 14-18. |
| Música en el hook | entra a 2,9 s (primer corte) | entra a 0,29 s (primer corte) | después de la 1ª frase | entra a 1,75 s (primer corte) | Igual: con el primer cambio de plano. |
| Voz | -14,4 LUFS | -14,2 LUFS | -14 | -14,0 LUFS, pico -1,9 | Igual. |
| Subtítulo | 3 palabras, cambia cada 0,83 s, y 984, caja 43 px | 4 palabras, cada 1,08 s, y 960, caja 28 px | Poppins 700 58 px, 3 palabras | Poppins 600 56 px, hasta 4 palabras/24 letras, bajo el mentón de cada plano | Lo común de las dos (chico, blanco, sin caja ni animación); 56 px por el mínimo de 40 de Leandro. |
| Efectos | 1 | 1 | hasta 5 | 1 (whoosh + golpe en el destello) | Las dos: un solo efecto confirmado con espectro, en el paso al cierre. |
| Título de tesis | no | sí (60 px blanco / 148 px rojo #EF0000, 0-3,96 s) | - | sí ("SI TE INTERRUMPE:" 80 px / "PARÁ" 262 px #FF5A4E, 0-2,32 s) | En anuncio sin sonido es lo que retiene. Coral de los carruseles de Manu. |
| Placa final | no (cierre con palabra clave) | 3,8 s con miniatura | - | 2,5 s (cuadro quieto desenfocado + nombre + tesis) | Sin miniatura de YouTube, 2,5 s alcanzan. |
| Cuadros por segundo | 60 | 23,976 | - | 23,976 | Los del crudo (control.md §9: otro valor da tirones). |
| Color: contraste (desv. Y) | 0,16 | 0,22 | - | 0,17 -> 0,23 | Juez prueba 02: "gris y lechoso". `color.look` de estilo.json (curva S suave). |
| Color: negros p5 / altas p95 | 0,08 / 0,61 | 0,04 / 0,69 | - | 0,09 / 0,56 -> 0,04 / 0,66 | Curva: negros a 0,04, altas a 0,93. |
| Color: saturación del cuadro | 0,49 | 0,35 | - | 0,23 -> 0,38 | sat x1,2 (x1,3 ya pone la piel naranja). |
| Piel (dentro de la cara): R/B · G/R · sat | 2,60 · 0,59 · 0,63 | 1,95 · 0,55 · 0,52 | - | 1,57 · 0,72 · 0,36 -> 2,07 · 0,57 · 0,52 | Piel verdosa y apagada -> cálida natural. R/B > 2,5 = naranja. Medido con `scripts/medir_piel.py`. Piel Y 0,28 (ref 0,37-0,48): Manu de perfil con luz lateral, no se sube más sin lavar la pared. |
| Cámaras del 4K | - | - | - | 3 cámaras igualadas (`color.json`) | Hombro de Manu (sat 0,47 contra 0,26, piel amarilla 35°) y conductores cerrados (amarilla) contra la general. Igualar con la misma persona en las dos cámaras. |
