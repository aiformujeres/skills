# T3 · cuadros globales 464-668 (E14-E16), composición `T3`

Render: `zsh $K/turno.sh ./node_modules/.bin/remotion render src/v2/tramos/T3/index.ts T3 prueba/v2_T3_mudo.mp4 --muted --gl=angle --log=error`
y `$P scripts/v2_mezcla_tramo.py prueba/v2_T3_mudo.mp4 src/v2/tramos/T3/T3.tramo.json prueba/v2_T3.mp4`.
Ensamble: `<Sequence from={INICIO} durationInFrames={DUR}><T3 /></Sequence>` (`import {T3, INICIO, DUR} from "./tramos/T3/T3"`).

## Archivos
- `T3.tsx`: E14 (464-511) plano abierto + mapa; E15 (512-602) pantalla completa con origen (900,1900) y zoom 1,14 x golpe
  x empuje, calendario a la derecha del mentón, `Titulo2` pecho "EN MENOS DE / 14 / DÍAS"; E16 (603-668) plano abierto,
  gigante DELEGAR, baldosas de tareas, chips del equipo, arco. 660-668: el cliente crece de escala 1,07/top 180 a 1280/1080/top 0
  (el encuadre exacto de PlanoCompleto zoom 1, donde arranca T4) con el cuarto quieto.
  La escena se elige por `Math.round(g)`: las muestras del desenfoque no mezclan dos planos en los cortes.
- `T3.tramo.json`: tiempos globales y 7 efectos (whoosh_aire, nota_do, impacto_zoom, nota_mi, ding_logro, impacto_grave, nota_sol).
- `Mapa.tsx`, `Calendario.tsx` (vuelta 2: 2x7 vertical con etapas por fila), `Equipo.tsx` (Baldosas con rótulo, Chips en arco alrededor de la coronilla, Arco).
- Vuelta 2: E15 origen (1500,1900), el cliente en x ~380, calendario x 655-1010; copias de la vuelta 1 en `*.vuelta1`.

## Variantes locales de comunes (`PlanoCapas.tsx`)
- `PlanoCompletoCapas`: PlanoCompleto con capa `detras` entre el cuarto y el cliente recortada, con paralaje propio.
- `Particulas` (vuelta 2: solo dentro de `zona` {x,y,w,h}, más densas al centro; nada parejo sobre el cuarto), `vidrioOscuro()`, `Reflejo`, `GlifoTarea` (glifos de guion, edición, campaña, estrategia del panel de T2).

## Supuestos
- T2 sale con barrido lateral hacia la izquierda: T3 llega desde la derecha (50 px + escala, 6 cuadros).
- Subtítulo de comunes tal cual, apagado 514-555 (título del pecho) y 612-640 (gigante DELEGAR).

## Vuelta 3 (fluidez)
- `Titulo2T3.tsx`: variante local de compartidos/Titulo2 (líneas y rótulo en 6 cuadros con freno suave, opacidad en 3).
- `PlanoCompletoCapas` acepta `deriva` (valor de `derivaCamara`, escala alrededor de los ojos de la imagen en cuadro y el cliente).
- T3.tsx: `CURVA` (velocidad 0,38 -> pico -> 0,12) para el acercamiento 508-517 y los empujones; `AS` para asentar tras un corte.
  E14 -> E15 sin corte: punto fijo `PZ` y factor `RZ` calculados del plano abierto en 511 y el completo en 512.
