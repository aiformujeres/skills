# Fluidez de la v2 (avance4, primeros 19 s) contra Tiago Lemos

03/10/26. Medido sobre `control/v2_avance2/avance4.mp4` (24 cps, cuadros 0-463) y Tiago 05b, 08 y 02 (30 cps).
Para comparar 24 con 30, todo va en px/s y %/s (escala 1080 de ancho).

## Lo importante

1. **Lo menos fluido no es la cantidad de cuadros: son transiciones de 2-5 cuadros que arrancan a toda velocidad y
   frenan en seco, y la cámara que se queda quieta justo después.** Tiago hace lo mismo en 8 cuadros (7-23) con curva.
2. La v2 no tiene cortes secos: todas las uniones están tapadas con zoom o desenfoque. Eso está bien.
3. El desenfoque tampoco es el problema: la v2 desenfoca el 43 % de lo rápido; Tiago, entre el 21 y el 36 %.
4. 48 cps funciona y no rompe nada, pero ayuda menos que alargar las entradas (ver parte 2).

## Números contra Tiago

| | v2 | Tiago 05b | Tiago 08 | Tiago 02 |
|---|---|---|---|---|
| Golpes de zoom (> 24 %/s): duración mediana | **1 cuadro (0,04 s)** | 8 cuadros (0,28 s) | 2 (0,07 s) | 1 (0,03 s) |
| Golpes grandes (> 200 %/s): duración | **2-5 cuadros (0,08-0,21 s)** | 7-8 (0,23-0,27 s) | — | 6-15 (0,2-0,5 s) |
| Velocidad del 1.er y último cuadro del golpe / pico | **1,00 / 1,00 (seco)** | 0,48 / 0,44 (con curva) | 1,00 / 1,00 | 1,00 / 1,00 |
| Cámara quieta (% de cuadros) | **26 %** | 4 % | 20 % | 15 % |
| Racha quieta más larga | **0,75 s (panel)** | 0,43 s | 2,40 s | 0,87 s |
| Deriva de zoom (mediana) | **0,74 %/s** | 1,74 %/s | 1,62 %/s | 1,32 %/s |
| Aceleración de zoom p95 / p99 | **786 / 1953 %/s²** | 284 / 916 | 197 / 761 | 245 / 1585 |
| Cosas que aparecen o desaparecen en 1-2 cuadros | **215/min** | 170/min | 89/min | 114/min |
| Arranques secos de gráficos (> 600 px/s desde quieto) | **9,3/min** | 1,5/min | 0 | 4,3/min |
| Lo rápido (> 40 px/cuadro) con desenfoque | 43 % | 21 % | 32 % | 36 % |

Los golpes de 1 cuadro también existen en Tiago (02 y 08: "punch" de zoom). La diferencia es que los grandes, los que
cambian de escena, en Tiago duran 7-15 cuadros con curva, y en la v2, 2-5 y secos.

## Los momentos menos fluidos (de peor a menos malo)

Tiras cada 1 cuadro en `tiras/` (v2_fNNN = desde el cuadro global NNN; t02_/t05b_ = Tiago).

| # | Cuadros (s) | Tramo | Qué se ve | Cómo lo hace Tiago | Arreglo |
|---|---|---|---|---|---|
| 1 | 204-213 (8,5-8,9) | gancho → panel | La transición entra y termina en 3 cuadros (205-207, pico 376 %/s). El panel cae entero en 208 y se queda **quieto**. En 211 da un tirón de zoom de 1 cuadro (-5,8 %) y vuelve a quedar quieto. `v2_f201.jpg` | t02 845-853: el plano pasa de tarjeta a pantalla completa en 8 cuadros, despacio al empezar y al terminar, y la cámara sigue moviéndose. `t02_f845.jpg` | Transición de **8 cuadros** con `INOUT` (bezier 0.65,0,0.35,1). Que termine en una deriva de 1,5 %/s que sigue sobre el panel. Sacar el tirón de 211 o pasarlo a 6 cuadros con `OUT`. |
| 2 | 385-391 (16,0-16,3) | técnica: ESCALAR → tarjeta | El plano se achica a tarjeta en 2 cuadros (386-387, -10 %/cuadro): arranca de golpe y frena seco. La tarjeta se queda **clavada 5 cuadros** (387-391) y recién ahí gira. El subtítulo "más de 50" salta de altura en 1 cuadro. `v2_f381.jpg` | t02 555-567: el achique dura más de 8 cuadros y acelera de a poco. La cámara ya venía empujando. `t02_f555.jpg` | Achicar en **8 cuadros** con `INOUT`. Mientras espera el giro, la tarjeta deriva (+2 %/s y 1-2° de giro). El subtítulo baja con la misma curva y duración que la tarjeta. |
| 3 | 407-416 (17,0-17,3) | técnica: tarjeta → el cliente + íconos | Gira en 3 cuadros. Crece a pantalla completa en 4 cuadros (410-414, pico 324 %/s) y frena seco. El ícono SERVICIOS aparece **entero en 1 cuadro** (416). El subtítulo sube a saltos (412-415). `v2_f407.jpg` | t02 845-853: crece en 8 cuadros, se pasa apenas de largo y sigue la deriva. | Crecer en **8 cuadros** con `INOUT`. Ícono en **6 cuadros**: escala 0,6 → 1 con `OUT`, opacidad 0 → 1 en los 3 primeros, subida de 40 px. |
| 4 | 29-36 (1,2-1,5) | gancho: capas de vidrio → el cliente | El fundido con zoom dura 3 cuadros (33-35, 136 %/s) y frena seco en 35 (la velocidad baja al 21 % en 1 cuadro). Después la cámara queda casi quieta. `v2_f29.jpg` | Igual que el 1. | Fundido de 8 cuadros con `OUT`, que termine en la deriva sin parar. |
| 5 | 351-357 (14,6-14,9) | panel → técnica | El barrido con desenfoque de 4 cuadros (351-354) está bien. Pero aterriza seco: 355 viene a +4 %/cuadro y 31 px, y en 357 la cámara está quieta. `v2_f349.jpg` | La velocidad del último cuadro es el 44 % del pico, y después sigue la deriva. | Agregar 5-6 cuadros de salida con `OUT` que bajen de 4 %/cuadro a la deriva (0,06 %/cuadro), no a 0. |
| 6 | 189-191 y 370-372 (7,9 y 15,4) | gancho y técnica: CLIENTES / ESCALAR | El título gigante entra en 2 cuadros (bloque borroso, mitad, entero). En el mismo cuadro hay un golpe de zoom de 1 cuadro (+2,3 y +2,8 %) con la cámara quieta antes y después. `v2_f184.jpg`, `v2_f365.jpg` | Tiago también da golpes de 1 cuadro (02: 141-199 %/s), pero con la cámara ya en movimiento: está quieta solo el 4-20 % del tiempo. | Título en **4-5 cuadros** con `OUT` y desenfoque. El golpe de cámara, como empujón de 4 cuadros con `OUT` que termina en deriva, no en 0. |
| 7 | 288-297 (12,0-12,4) | panel | Barrido de 4 cuadros con desenfoque (bien). El panel aterriza quieto. La tarjeta "Campaña" aparece por fundido en 2 cuadros, sin moverse, a la vez que cambia el subtítulo. `v2_f285.jpg` | Las tarjetas de Tiago entran con movimiento, nunca solo con opacidad. | Tarjetas del panel en **6-8 cuadros**: opacidad en 4, subida de 30-40 px y escala 0,96 → 1 con `OUT`. Panel con deriva de 1,5 %/s. |
| 8 | 325-331 (13,5-13,8) | panel | La tarjeta "Estrategia" aparece en 2 cuadros. Sus 3 íconos aparecen **de a uno, cada uno en 1 cuadro** (328-331). Antes, el panel estuvo quieto 0,75 s (304-321). `v2_f320.jpg` | Igual que el 7. | Igual que el 7, más 3 cuadros de escalonado entre íconos (cada uno entra en 5 cuadros con `OUT`). Romper la quietud con deriva. |

Rachas de cámara quieta de 0,5 s o más (todas en el panel): 223-239, 250-261 y 304-321.
el cliente moviendo las manos da "rápido sin desenfoque" en el gancho (35-48). Son 24 cuadros reales del cliente y no se
pueden arreglar: ni 48 cps los cambia.

## Reglas de fluidez (para todos los tramos, a 24 cps)

1. **Cambios de escena (zoom a tarjeta, tarjeta a pantalla, barridos): 8 cuadros (0,33 s), con `INOUT`.** El primer y el último
   cuadro van a ~45 % de la velocidad pico (Tiago 0,48 / 0,44; la v2, 1,00 / 1,00). Nunca menos de 6.
2. **Entradas y salidas de gráficos: 5-6 cuadros con `OUT`, y siempre con movimiento.** Opacidad 0 → 1 en los 3 primeros, más
   un recorrido de 30-60 px o una escala de 0,6-0,96 → 1. Nada aparece entero en 1-2 cuadros solo por opacidad (la v2 hace 215
   por minuto; Tiago, 89-170). Títulos gigantes: 4-5 cuadros con desenfoque. Escalonado entre piezas: 3 cuadros.
3. **La cámara nunca está quieta: deriva constante de 1,5 %/s de zoom (0,06 %/cuadro).** Quieta como mucho el 10 % de
   los cuadros, y nunca más de 0,4 s seguidos (Tiago 05b: 4 % y 0,43 s; v2: 26 % y 0,75 s). También sobre el panel
   y sobre las tarjetas mientras esperan.
4. **Ningún movimiento termina en 0: termina en la deriva.** El zoom no cambia más de **1 %/cuadro de un cuadro al
   siguiente** (576 %/s²; es el p95-p99 de Tiago). Los golpes de 1 cuadro se permiten solo si la cámara ya se mueve antes y
   después.
5. **Desenfoque de movimiento si algo se mueve más de 40 px/cuadro** (960 px/s): obturador de 0,5 cuadro, como hoy
   `Desenfoque`. Ya se cumple bastante; aplicarlo también a lo nuevo.
6. **El subtítulo acompaña al plano.** Cuando el plano cambia de tamaño, el subtítulo se mueve con la misma curva y duración
   (o queda fijo). Nunca salta de altura en 1 cuadro, como pasa en 385-387 y 410-415.

## Parte 2: prueba de 48 cps

**Funciona sin tocar tramos ni comunes.** El envoltorio es `src/v2/fluidez/A48.tsx`. Hay una composición a 48 cps, y todo lo
que va adentro ve un reloj de 24: `useCurrentFrame()` = cuadro48/2 − 0,25, y `useVideoConfig().fps` = 24 con la duración a
la mitad. Lo hace volviendo a proveer `Internals.TimelineContext` (cuadro fraccionario) e `Internals.CompositionManager`
(`currentCompositionMetadata` con fps 24). Esa es la vía que leen `useCurrentFrame`/`useVideoConfig` en Remotion 4.0.530.
Los `<Sequence from>` ya aceptan cuadros fraccionarios: el rango se calcula con `frameInParent` sin redondear.

- **Por qué el −0,25:** `n4()` de comunes elige `cuadro/NNNN.jpg` con `Math.round`, y el grano también. Con cuadro/2 exacto,
  el .5 redondea hacia arriba, y las muestras del `Desenfoque` (f ± 0,22) cruzarían el .5 y mezclarían dos cuadros del cliente
  (imagen doble). Con −0,25, todo `Math.round` da floor(cuadro48/2), y las muestras nunca cruzan. Ningún componente de comunes
  tuvo que cambiar: ya reciben `f` con decimales por el `Desenfoque`. El costo es un desfase de 10 ms, que no se nota.
- **Verificado:** en la boca del cliente (t48), la diferencia entre cuadros alterna 12,3 (cambia el cuadro real) y 0,3 (repite).
  Los cambios son idénticos a los de t24 (17,9 / 17,2 / 14,4…). el cliente va a sus 24 reales, parejo, sin tirones ni imagen doble.
- **Cuánto se nota:** en la técnica, el paso máximo de zoom baja de 13,8 a 7,7 %/cuadro. El paso de los objetos baja de 146
  a 101 px/cuadro (p90). Los cuadros con cosas que aparecen de golpe bajan del 25 al 11 %. En las hojas
  (`comparar_achica.jpg`, `comparar_titulo.jpg`; arriba 24 con cada cuadro repetido, abajo 48) se ve un paso intermedio en
  cada movimiento: ESCALAR entra en 3 estados en vez de 2, y la tarjeta se achica y gira con el doble de posiciones. **Se nota
  en los movimientos rápidos de gráficos. No arregla lo principal:** una entrada de 2 cuadros sigue durando 2 cuadros (ahora 4
  medios), la frenada sigue seca y la cámara quieta sigue quieta. Las reglas 1-4 importan más; 48 cps es un plus encima.
- **Costo:**
  - Render: la técnica entera tardó 12 s a 24 y 15 s a 48; las 2,5 s de prueba, 8 s y 9 s. Casi todo es armar el paquete;
    por cuadro, entre 1,4 y 2 veces más. El archivo pesa 8 % más.
  - Código: cero cambios en tramos y comunes. Para el ensamble entero alcanza con envolver `V2` en `<A48>` y registrarlo a
    48 cps con `durationInFrames` × 2.
  - Puntos a revisar al hacerlo (no probados):
    - Los `OffthreadVideo` del panel, T4 y T5 (`trabajo/0N.mp4`) piden tiempos fraccionarios. Muestran el cuadro más cercano
      del clip; como esos clips no son el cliente, no molesta y hasta suma cuadros.
    - El `Audio` de `SonidoTramo`: el render es `--muted` y la mezcla va por `scripts/v2_mezcla.py`, así que no cambia.
    - El dependiente de Internals: si se actualiza Remotion, volver a probar.
  - Entrega: a 48 cps. Si la plataforma la baja a 30, se pierde parte de lo ganado (hay que probar la entrega final).

## Cómo se midió (y qué no)

- `saltos.py` lo hice para este paso. Por cada par de cuadros mide:
  - la cámara, con flujo óptico + semejanza RANSAC;
  - el movimiento propio después de sacar la cámara;
  - lo que el flujo no explica (aparece o desaparece);
  - el desenfoque (gradiente a lo largo y a lo ancho del movimiento);
  - la zona (violeta o blanco = gráfico).

  `resumen.py` saca los números y la lista de saltos con umbrales del p99 de Tiago. `ranking.txt` ordena los momentos;
  `movidas_camara.txt` tiene la duración y la curva de cada golpe de zoom.
- Los controles del kit (`fluidez.py`, `quietud_y_grano.py`, `camara_mov.py`) tienen escritas las rutas y los videos de John.
  No los corrí tal cual: sus medidas (zoom y paneo por Farneback, vueltas de sentido, % de cuadros quietos) están rehechas
  dentro de `saltos.py`/`resumen.py` (vueltas de zoom: v2 1,14/s; Tiago 1,66-2,06/s) y en `quietud.txt`.
- `letras_movimiento.py` no se corrió: necesita OCR de cada cuadro (`ocr_cada_cuadro.swift`) de cada video, y no entraba
  en el presupuesto.
- Validación:
  - A 48 cps, el medidor de zoom da la mitad del paso (13,8 → 7,7 %/cuadro), como debe.
  - Los cortes de Tiago 05b no coinciden con el kit (el mío marca 33,3 s; el kit, 37,5 s con puntaje bajo). Tiago casi
    no corta, así que las reglas no usan cortes.
  - El "% con desenfoque" es aproximado (los bordes del texto engañan): sirve para comparar, no como número exacto.

Archivos: `saltos.py`, `resumen.py`, `comparar.py`, `*_cuadros.csv`, `resumen.txt`, `ranking.txt`, `movidas_camara.txt`,
`quietud.txt`, `tiras/`, `t24.mp4`, `t48.mp4`, `comparar_*.jpg`. Código de la prueba: `src/v2/fluidez/` (`A48.tsx`, `Raiz.tsx`,
`index.ts`). Render:
`zsh $K/turno.sh ./node_modules/.bin/remotion render src/v2/fluidez/index.ts Tecnica48 control/fluidez/t48.mp4 --frames=28-147 --muted --gl=angle --log=error`.
