# Llamada partida (Naza Gamero): lo medido y en qué se aparta de la base

Sale de `analizar-edicion` (`~/Claude-bases/2026-10-19 analisis edicion formatos IG Manu/_analisis/por_video/20261010_DeVJG3uPDch.md`,
capturas en `recursos/capturas/20261010_DeVJG3uPDch_*.jpg`). Un solo video de referencia (1916x1080, 60 cps, 85,6 s).
"Base" = valor de la base común (LISTA_COMUN) sin tocar.

## Qué lo hace reconocible (3 líneas)
- Una videollamada partida en dos ventanas sobre fondo plano casi negro (#141215), sin zoom ni movimiento nunca.
- Cada 6-17 s de llamada, una pantalla de interfaz oscura con tarjetas y acento naranja (#EB651E) entra por corte seco y
  arma la idea elemento por elemento con la voz (5-7 s).
- Subtítulo de app: mayúscula regular blanca, sin sombra, 2 palabras, entre las ventanas; se apaga en las pantallas.
  Cold open con la frase de pago sobre negro + título tipo pregunta.

## Recursos firma
| Recurso | En el video | Cada cuánto | Cómo entra y sale | Componente en Estilo.tsx |
|---|---|---|---|---|
| Dos ventanas de llamada | 67 % del tiempo | todo menos pantallas | fijas; el fondo pasa de #010002 (hook) a #141215 por corte | `Ventana` (+ `Indicador` de voz azul) |
| Pantalla de interfaz | 4 (28,5 %), de 5,4 / 7,2 / 6,3 / 5,4 s | una cada 6-17 s de llamada | corte seco; adentro cada elemento con blur y escala, 7-16 cuadros antes de la voz | `Pantalla` + `FondoUI` (filas, tarjetas, cadena, píldoras) |
| Título del hook | 0,15-4,15 s | 1 | fundido de 9 cuadros, sale por corte | título en `Estilo` |
| Pantalla compartida con caja naranja | 3,9 s | 1 | layout de la app | no armado (no hay material de Manu para compartir) |

## Números contra la base
| Medida | Naza (horizontal) | Base | Se usa (vertical) | Por qué |
|---|---|---|---|---|
| Ventanas | 846x470 y 835x470, y 282-751, separación 23, radio ~5 | - | 950x370 apiladas, y 400 y 850, radio 12 | propuesta vertical del análisis |
| Cara en la ventana | 244 px de 470 (52 %) | 0,25 del alto | cabeza ~75 % del alto (recorte fijo) | la caja de 274 px de la propuesta cortaba pelo y mentón |
| Fondo | #141215 / hook #010002 | negro | igual | - |
| Pantallas | 28,5 % del tiempo, 4 | - | 4, 38,2 % (prueba) | clip más corto (62 s) y 4 letras que mostrar |
| Fondo de pantallas | #0B090C, viñeta #030104, luz #1F1D20, brillo #1E120D, grano | - | igual | - |
| Entrada de elementos | blur + escala con rebote (1,05-1,15) | - | blur + escala 0,82 a 1, sin pasarse, 0,25 s | control.md §10 |
| Subtítulo | Helvetica/Arial regular, mayúscula 44 px, #FEFCFF, 2 palabras, 0,6 s, y 882 | Poppins 700 58 px, 3 palabras | Arial 400 44 px, mayúscula, 2-3 palabras (corta en 22 letras y en puntuación), centro y 810 | marca del formato |
| Título del hook | 63 px regular, 63 % del ancho, fundido 9 cuadros | - | 56 px, 2 líneas, y 285-395, fundido 0,15 s | propuesta vertical |
| Cortes de cámara | 24 planos, mediana 3,7 s, máx 8,8 s; 13 saltos de pausa sin tapar | - | 16 piezas (saltos sin tapar) | igual que Naza |
| Unión mediana / pausa máxima | pausa máx 290 ms | 0,12 s | motor de Heras, fluidez v4 | base |
| Voz | -14,3 LUFS, 4,15 palabras/s | -14 | -14 | base |
| Música bajo la voz | 16,1 LU, cama suave ~84,5 bpm, sin batería | 15,5 LU | 15,5 LU (mixkit smooth like jazz 24, 80 bpm) | aviso del coordinador |
| Música en el hook | sí (baja) | no | no | base (hook mudo) |
| Efectos de sonido | ninguno | banco de Tiago | ninguno | Naza no usa |
| Cambios visuales por minuto | 40,7 (mediana 0,74 s) | - | pantallas densas: un elemento cada 0,6-1,6 s | - |
| Cuadros por segundo | 60 | 30 | 48 | LISTA_COMUN a10 (crudo de 24) |

## Referencia contra la prueba (19/10/26, Manu clip 01 metodología AREI, render 3)
Prueba: `~/Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-19 formatos IG/C llamada - 01 metodologia AREI/llamada/salida/`.
Hoja lado a lado: `control/comparar.jpg` de esa carpeta.

| Medida | Naza (DeVJG3uPDch) | Prueba Manu | Igual / distinto |
|---|---|---|---|
| Formato | 1916x1080, 60 cps, 85,6 s | 1080x1920, 48 cps, 63,7 s | distinto a propósito (vertical para IG) |
| Ventanas | 2 lado a lado, misma altura | 2 apiladas 950x370, y 400 y 850 | distinto (vertical); abajo quedan ~700 px vacíos |
| Mirada en las ventanas | los dos a la webcam | Manu en 3/4, conductor de perfil (reacción no simultánea) | distinto: el material es un podcast, no una llamada |
| Fondo | #141215, hook #010002 | igual | igual |
| Cold open | frase de pago + título pregunta | frase de pago 3,4 s + "UNA FORMA MUY FÁCIL DE EXPLICAR UNA IDEA" | igual |
| Pantallas de interfaz | 4, 28,5 %, de 5,4-7,2 s | 4, 38,2 %, de 5,5-6,5 s (24,4 s) | igual en cantidad y largo; más % (clip más corto) |
| Ocupación de las pantallas | contenido centrado, llena el cuadro | tarjetas arriba (tercio superior), resto fondo | distinto: se ven más vacías |
| Acento | naranja #EB651E | igual | igual |
| Subtítulo | mayúscula regular blanca, 2 palabras, sin sombra, entre ventanas | igual (Arial 400 44 px, 2-3 palabras, y 810), se apaga en pantallas | igual |
| Piezas de corte | 24 planos, mediana 3,7 s | 12 piezas, mediana 4,1 s (máx 15,3 s, tapada por la pantalla E) | parecido |
| Pausa máxima | 290 ms | ~300 ms (expresarse. / Impacto.) | igual |
| Palabras por segundo | 4,15 | 3,5 | Manu habla más lento |
| Voz | -14,3 LUFS | -14,0 LUFS, pico -2,0 dBTP | igual |
| Música bajo la voz | 16,1 LU, cama suave 84,5 bpm | 15,5 LU, smooth like jazz 24 (80 bpm), hook mudo | igual (hook distinto: base) |
| Efectos de sonido | ninguno | ninguno | igual |
| Entradas | blur + escala con rebote | blur + escala sin pasarse de 1 | distinto a propósito (control.md §10) |
| Control | - | CONTROL.md todo ✅ (kit-cortes ✅7 🟡4 ❌0) | - |


## Vuelta 2 de la prueba AREI (juez 1 = 6,5, 19/10/26)
- Ventanas 950x630 (y 150-780 y 800-1430): las caras quedan dentro de y 270-1248 y no sobra el 40 % de abajo. El conductor no
  se puede alejar (el de azul entra en cuadro), por eso las ventanas no van más abajo. Recortes con "tam" en VENTANAS.
- Subtítulo en caja oscura sobre la parte baja de la ventana de arriba (y 705). Hook: solo la ventana de arriba y el título en y 1024.
- Placas que actúan la idea (como Naza): figuras con halo naranja (persona, cámara, globos, gráfico que sube, documento,
  lamparita), flechas que se dibujan, un armado distinto por placa (tipos lista / cadena / evidencia / cierre en Estilo.tsx).
- Movimiento continuo: entrada escalonada con blur, deriva y zoom de 3,5 % por placa, halos que respiran, punto que recorre
  las flechas. Sin rebote. Título y primer elemento entran juntos en el corte (nada de un segundo vacío con tipeo).
- Cierre: terminar en una frase completa o en la placa final, nunca en una frase cortada. Si se corta el último bloque,
  `scripts/cola_placa.py <T> <pista> 0.75 <offset>` agrega 0,75 s de placa sola con la música en fundido.
