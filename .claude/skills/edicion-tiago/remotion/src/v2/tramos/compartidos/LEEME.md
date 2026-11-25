# Compartidos v2 (piezas que usan varios tramos)

Import desde un tramo: `import {Cursor} from "../compartidos/Cursor";`. Todo por cuadro (`f` con decimales): sirve
dentro de `<Desenfoque>`. Coordenadas en px de pantalla (1080x1920). Estado: Cursor y Laminas probadas en render en T1 (03/10, `prueba/v2_T1.mp4`): andan sin cambios de props.

## Cursor (`Cursor.tsx`) · C8, lo usan T1 (E03-E04), T4 (E19) y T5 (E21)

Flecha de 56 px + píldora mono 26 px ("TÚ" gris en B/N, "TÚ" violeta, "AGENCIA" violeta con halo). Vuela con estela,
hace clic (0,9 en 2 cuadros + onda lila), lleva un objeto pegado a la punta, la etiqueta se da vuelta (rotateX 4 cuadros).

Props: `f`, `paradas: {t, x, y, viaje?=4, arco?}[]` (llega a x,y en t; sale `viaje` cuadros antes), `etiquetas:
{desde, texto, tono?: "gris" | "violeta"}[]`, `clics?: number[]`, `entra?`, `sale?` (3 cuadros cada uno), `realce?:
{desde, hasta, escala?=1.4}[]`, `lleva?: {desde, hasta, dx?, dy?, nodo: (f) => ReactNode}`, `estela?=4`, `tam?=56`.
`posCursor(f, paradas)` da `{x, y, vel}`.

```tsx
<Cursor f={g} entra={86} sale={168}
  paradas={[{t: 86, x: 1150, y: 1000}, {t: 90, x: 250, y: 690}, {t: 103, x: 840, y: 650}, {t: 114, x: 900, y: 690, viaje: 9}]}
  etiquetas={[{desde: 0, texto: "TÚ", tono: "gris"}, {desde: 156, texto: "AGENCIA", tono: "violeta"}]}
  clics={[105, 123]} realce={[{desde: 129, hasta: 156, escala: 1.4}]}
  lleva={{desde: 105, hasta: 114, dx: -30, dy: -20, nodo: () => <div className="clip" />}} />
```
Marcá como rápidos del `<Desenfoque>` los viajes (`[t - viaje, t]`).

## Láminas (`Laminas.tsx`) · C7, lo usa T1 (E01)

La escena separada en capas (de atrás hacia adelante) sobre láminas de vidrio en translateZ dentro de un contenedor
girado (22° Y, 6° X), rótulo mono 20 px "CAPA 0X · NOMBRE", borde lila 2 px con brillo, vidrio #19103E al 35 % en los
bordes, brillo que cruza. Abiertas derivan con paralaje; se cierran en `cierra` (10 cuadros) hasta el cuadro plano.

Props: `f`, `capas: {rotulo, contenido, paralaje?=1, vidrio?}[]` (contenido en coordenadas de pantalla), `marco?=
{x:65, y:300, w:950, h:940, radio:36}`, `abre?: [a, b]`, `cierra?: [a, b]`, `giro?={y:22, x:6}`, `separacion?=150`,
`escalaAbierta?=0.9`, `centro?`, `perspectiva?=2300`, `deriva?=1`, `fondo?` (por defecto `<FondoLaminas f />`: negro
violeta con puntos y partículas), `pasada?: {pico, asienta, dur?}` (el cuadro crece al cerrarse y asienta).
`laminasAbiertas(f, abre, cierra)` = 0-1.

```tsx
<Laminas f={g} abre={[-8, 10]} cierra={[30, 39]} capas={[
  {rotulo: "SET", contenido: <Set g={g} />, vidrio: 0},
  {rotulo: "CRIS", contenido: <el cliente g={g} />, paralaje: 1.2},
  {rotulo: "ÍCONOS", contenido: <Iconos g={g} />, paralaje: 1.6},
  {rotulo: "TEXTO", contenido: <Subtitulo g={g} />, paralaje: 1.35}]} />
```
Marcá `[cierra[0] - 1, cierra[1] + 1]` como rápido. Cerradas (u = 0) dibuja las capas planas: se puede dejar montado.

## Titulo2 (`Titulo2.tsx`, de T3; lo usa T5)

Título de 2 líneas de Tiago (03 1,63-4,30; 05 0,0-3,23; 06 0,96; 05b 29,5-33,3 sobre el pecho).
`import {Titulo2} from "../compartidos/Titulo2";`
- `<Titulo2 f={g} modo="pecho" rotulo="EN MENOS DE" l1="14" l2="DÍAS" entraRotulo={517} entra1={524} entra2={536} sale={548} />`
- `<Titulo2 f={g} modo="pelo" rotulo="UNA LLAMADA" l1="100 %" l2="GRATUITA" entra1={980} entra2={992} sale={1030} />`
- Rótulo mono 24 px espaciado 0,3 em (entra 4 cuadros); línea 1 blanca a lavanda; línea 2 violeta #9171E5 a #6B53BA con
  brillo que la recorre (12 cuadros, se repite cada `brilloCada`=44). Cada línea sube en su máscara recta en 4 cuadros (la
  2.ª en su palabra), el título asienta 1,05 a 1 en 8 cuadros, sale con fundido + desenfoque en 5 cuadros desde `sale`.
- `modo="pecho"`: un renglón, 124 px, rótulo en y 1088 (letras ~1153-1240; con 96 px quedaba chico), va DELANTE del cliente; apagar el subtítulo de
  `entraRotulo-1` a `sale+5`. Dejar el mentón arriba de y ~1110 con la cámara (plano completo con origen abajo, ver T3).
- `modo="pelo"`: apilado, 118 px, rótulo en y 292 (líneas ~330-470); como Tiago va en `detras` del PlanoAbierto (el pelo
  tapa la base de la 2.ª línea), o en `delante` si no debe tocar el pelo.
- Props: `x`, `y`, `tamano`, `enLinea`, `degrade1`, `degrade2`. En `<Desenfoque>` marcar [entra1-1, entra1+5],
  [entra2-1, entra2+5] y [sale, sale+6]. Fuente Poppins 700 (Plus Jakarta no está en public/fuentes).
- Sonido sugerido: nota en entra1 (-6) + impacto_grave (-15), nota en entra2 (-9), whoosh_aire en sale (-16).
- Probado en render (T3, 2026-10-03): el degradé va en `backgroundImage` (con el atajo `background` salía un bloque blanco). Props sin cambios.

## Logola agencia (`Logola agencia.tsx`, de T5; lo usan T4 E20 y T5 E21/E25/E26)

Wordmark **AGENCIA provisorio** en 3D (`Heroe3D` de comunes: Anton extruido, cara clara, lados violeta metal, luz real
que lo cruza), halo violeta y bajada mono "AGENCIA DE ANUNCIOS". Como el logo de Tiago (02 30,40; 08 28,2-30,13).
`import {Logola agencia, LOGO_POS, PROPORCION} from "../compartidos/Logola agencia";`
- `<Logola agencia f={g} entra={845} brillo={851} />` (T4 E20; T5 lo saca con `sale={973}`).
- `<Logola agencia f={g} entra={1131} durEntra={5} giroDesde={-20} brillo={1149} escala={1 + 0.6 * empuje} origen={{x: 540, y: 840}} />`
- Entra en `durEntra` (6): desenfoque 8 -> 0, rotateY `giroDesde` (25°) -> 0, fundido; brillo que cruza en `brilloDur`
  (10) desde `brillo` (se repite cada `brilloCada`); flota (vaivén lento); sale en 4 cuadros desde `sale`.
- Posición por defecto `LOGO_POS` = x 540, y 372, ancho 580. **Medido en render**: las letras miden ~1,08 × ancho de
  largo y `PROPORCION` = 0,32 × ancho de alto (x ~227-853, y ~279-465; bajada ~475-495, sobre la coronilla). Antes era
  y 352 / ancho 620 y las letras subían a y 236 (fuera de la zona segura) y tapaban la bajada.
- Va **fuera** del `<Desenfoque>` (cada muestra abriría un WebGL) y encima del cliente; montarlo solo cuando se ve. Para
  que siga al golpe de cámara, `escala = 1 + 0,6 × empuje` con `origen` = ojo del plano abierto. `--gl=angle`.

## Pildora (`Pildora.tsx`, de T5)

Píldora CTA violeta de Tiago ("Toque em Saiba mais ↓", 02 36,53; 08 26,5-30,13): "HAZ CLIC ACÁ ABAJO" + flecha que
late. `<Pildora f={g} entra={924} sale={946} />`. Por defecto x 260-820, y 1150-1238 (en lugar del subtítulo: apagalo
mientras está). Entra en 2 (fundido + escala 0,9 -> 1 + destello), brillo que cruza cada 40, sale en 3 (desenfoque).
Fuera del `<Desenfoque>`. Poppins 700 (no hay 800). Props: `texto`, `x`, `y`, `ancho`, `alto`, `tamano`, `lateCada`.

## PlacaFinal (`PlacaFinal.tsx`, de T5)

La placa final de Tiago (02 40,93-42,16; 08 30,13-31,7): su propia imagen desenfocada (0 -> 24 px) y teñida de violeta
oscuro en 6 cuadros, el logo viaja de arriba de la cabeza (`logoDesde`, por defecto `LOGO_POS`) al centro (`logoA` =
540, 790, ancho 700) en 8 cuadros, lema de 2 renglones en `lemaEn` y rótulo mono + flecha en `rotuloEn`.
`<PlacaFinal f={g} entra={1182} escena={<>{look y desenfoque}{logo de antes}{píldora}</>} logo={{entra: 1131, durEntra: 5, giroDesde: -20}} logoDesde={...} />`
- La `escena` va adentro (se desenfoca acá). El logo de antes de `entra` lo dibuja el tramo; desde `entra`, la placa.
  Si el logo de antes estaba escalado por el golpe, pasá `logoDesde` con esa posición (ver T5.tsx, `LOGO_DESDE`).
- Probado en render (T5): brillo medio 0,145-0,15 (nunca negro); lema debajo del alto real del logo (`PROPORCION`).
