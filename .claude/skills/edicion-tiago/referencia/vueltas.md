# Cómo se llegó al "está perfecto" (06 del cliente, 03 y 04/10/26)

Historia completa en `$R/ESTADO.md` y `$R/prueba/ESTADO_v2.md` (R = `~/Claude-bases/2026-10-03 analisis edicion Tiago
Lemos anuncios`). Críticas en `$R/prueba/control/critica_*`; hojas de control de cada vuelta en
`$R/prueba/control/v2_ensamble/`.

## Notas de Leandro y del crítico, en orden

| Versión | Nota | Qué dijo o qué faltaba | Qué la arregló |
|---|---|---|---|
| v1 (plantilla del kit, pasó todos los chequeos) | **1** (Leandro) | "nada que ver al original... te faltó los efectos en 3D, las animaciones, los detalles" | Rehacer de cero: comparación cuadro por cuadro contra Tiago, recetas del curso de Tiago, 3D por código, guion visual frase por frase, crítico aparte |
| v2 avance 11 s | **6** (Leandro) | "la piel y la iluminación está mal, no se ve natural" | Sacar luz de borde, bokeh, grano y cuarto rellenado. Color aprobado (`base.cube` + `look_tiago.cube`), cuarto real moviéndose con el cliente, luz solo en los gráficos |
| v2 avance 19 s | "mejoraste mucho" | "me gustaría que algunas cosas sean más fluidas" | Medir fluidez contra Tiago (`fluidez.md`): cambios de 8 cuadros INOUT, deriva de cámara, 48 cps |
| v2 entera a 48 cps | 7 (crítico) | fluidez 6,5 | Vuelta 5: panel, técnica, T3, T4, T5 |
| vuelta 5 | 7,5 | placa final, íconos | Vuelta 6: T5 con boom en el aterrizaje, alejamiento desde 461 |
| vuelta 6 | 8 | escalón de deriva en 1131; T3 frenaba en 471 | Vuelta 7: un solo alejamiento INOUT 461-477; sacar el escalón -4,9 % de la deriva; boom + sub final |
| vuelta 7 | 8 (sonido 7) | 119 efectos, 142 por minuto (Tiago ~12) | Vuelta 8: 34 efectos con jerarquía contra la voz |
| vuelta 8 | 8 | cierre apurado | Vuelta 9: cierre después de "viendo" (+25 cuadros), jerarquía de Tiago, 39 efectos |
| vuelta 9 | 8,2 | look, títulos, animación | Vuelta 10: panel lleno sin tapar al cliente, +50 con canto, 14 DÍAS más grande, tecleo por inicio |
| vuelta 10 | 8,5 | golpe, achique, subtítulos, piel | Vuelta 11: golpe f137 +4,55 % en pared, achique en 0,167 s sin rebote, un solo subtítulo, giro +50 con preludio, medios de la piel |
| **vuelta 11** | **"está perfecto"** (Leandro, 04/10) | | `$R/prueba/prueba/v2_48_vuelta11.mp4` |

## Lo que el crítico marcó y era falso (verificar SIEMPRE con pares antes de tocar)

- "El video va a 24 cps": era el cliente, filmada a 24, que repite cuadro a 48. La cámara medida solo en la pared
  (`scripts/medir/escala48_pared.py`) se mueve en todos los cuadros. Lo real era el escalón de 1131 y el frenazo de 471.
- "El look está 3 veces más oscuro que Tiago": mal medido (comparaba cuadros distintos). Look sin cambios en la vuelta 10.
- "GRATUITA ocupa el 92 % del ancho": medía con el halo. Real: 57 %, dentro del 45-56 % de Tiago más el pelo.
- "Las tarjetas se mueven ±320 px": eran ±60; Tiago hace lo mismo.
- "El achique dura 0,07 s": duraba 0,167 s; lo que había era un rebote, y se sacó.

Regla: cada propuesta del crítico pasa por una hoja de pares (nuestro | Tiago, mismo momento) o una medida re-hecha, y
queda como real / a medias / cae. Solo las reales se implementan.

## Lo que más subió la nota (en orden de impacto)

1. Look natural en vez de pintado (de 6 a "mejoraste mucho").
2. Fluidez: 8 cuadros INOUT en los cambios, nada frena en seco, deriva de cámara 1,5 %/s, 48 cps con envoltorio.
3. Sonido: de 119 efectos a 39 con jerarquía contra la voz y mezcla con ganancia fija + limitador.
4. Cierre con aire: el boom cae después de la última palabra, no encima.
5. Un solo subtítulo en pantalla (nunca la miniatura del panel duplicando).
