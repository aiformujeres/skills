# Comunes v2 (estilo Tiago Lemos), para armar los tramos del 06

Todo se anima por cuadro (nada de CSS animations ni `useFrame`). Cada pieza recibe `f` (el cuadro) por props, así
funciona dentro de `<Desenfoque>`, que la dibuja con cuadros con decimales.

## Reloj: local o global

- **Global** (lo que piden los tramos): `const g = useCurrentFrame() + INICIO;` y a las piezas que leen cuadros del crudo
  se les pasa `f0={0}` (`n4(0, g)` = archivo `g + 1`, como base24). Los tiempos (`entra`, `sale`, `t`) van en cuadros
  globales de la base 24 (24 cps).
- **Local** (la técnica): `f = useCurrentFrame()` y `f0 = TRAMO.f0`.
- Tiempo de palabra: `segundos * 24`. Las palabras están en `src/palabras.json` (las lee `Subtitulos`).

```tsx
import {AbsoluteFill, useCurrentFrame} from "remotion";
import {Desenfoque, Look, PlanoAbierto, PlanoCompleto, TituloGigante, empujon, Subtitulos, SonidoTramo, Tramo} from "./comunes";
import TRAMO_JSON from "./mitramo.tramo.json";
const TRAMO = TRAMO_JSON as Tramo;          // {"f0": 464, "dur": 205, "global": true, "t": {...}, "efectos": [...]}
const INICIO = TRAMO.f0;
const T = TRAMO_JSON.t;                     // tiempos globales

const Escena: React.FC<{g: number}> = ({g}) => (
  <PlanoAbierto f={g} f0={0} empuje={empujon(g, T.titulo, {derivaDesde: INICIO})}
    detras={<TituloGigante f={g} entra={T.titulo} sale={T.corte - 3} rotulo="LO QUE" lineas={["CAMBIA", "TODO"]} />} />
);
export const MiTramo: React.FC = () => {
  const g = useCurrentFrame() + INICIO;
  return (
    <AbsoluteFill>
      <Look f={g}>
        <Desenfoque f={g} rapido={[[T.titulo - 1, T.titulo + 9]]}>{(x) => <Escena g={x} />}</Desenfoque>
      </Look>
      <Subtitulos f={g} f0={0} dur={1205} clave={["cambia"]} />
      <SonidoTramo tramo={TRAMO} />
    </AbsoluteFill>
  );
};
```

Ejemplo completo armado con todo: `src/v2/Tecnica5sV3.tsx` (reloj local) y su `tecnica5s_v3.tramo.json`.

## Piezas

Import general: `import {...} from "./comunes";` (desde `src/v2/`). `Heroe3D` va aparte: `import {Heroe3D} from "./comunes/Heroe3D";`.

### Look natural (03/10): `Look.tsx` + `Plano.tsx`
Leandro (v2, nota 6): "la piel y la iluminación no se ve natural". Desde el 03/10:
- **Color**: horneado en `public/v2/cuadro/` y `cris/` por `scripts/v2_prep.py` = base24/cuadros + `base.cube` +
  `look_tiago.cube` (sistema aprobado, `base24/color/aplicar.md`) + levante chico de luma (no cambia tono ni saturación).
  Sin curva propia, sin pared violeta, sin luz de borde. No graduar nada sobre el cliente en Remotion.
- `<Look f vineta grano>`: no suma nada (viñeta y grano apagados; los props quedan para no romper). `Vineta`/`Grano` sueltos
  existen, neutros, pero no usarlos sobre el cliente.
- `<Luces>` y el prop `luces`: apagados (no dibujan nada).
- `<PlanoAbierto f f0 empuje escala=1.07 top=180 ojo={{x:540,y:840}} paralaje={{detras:.6}} detras delante />`: el
  **cuadro real** entero más chico (`cajaAbierta(escala, top)`: centrado y apoyado abajo; 1,07 -> borde de arriba en 187,
  ojos en y ~845). La franja de arriba = las primeras filas del mismo cuadro estiradas y desenfocadas. `empuje` mueve
  cuarto y el cliente JUNTOS (una sola cámara). Con `detras`: el gigante va sobre el cuadro y el cliente recortada (`cris/`) encima,
  con la MISMA caja y zoom (alineada al píxel); `paralaje.detras` = cuánto sigue el gráfico al empujón. `fondo` y
  `paralaje.fondo` ya no hacen nada (no hay cuarto rellenado). Con escala SN y top 0 = pantalla completa.
- `<PlanoCompleto f f0 zoom origen delante />`: el cuadro a pantalla completa con zoom.
- **Deriva de cámara (03/10, fluidez):** `PlanoAbierto` y `PlanoCompleto` acercan cuadro + el cliente 1,5 %/s solos
  (`derivaCamara(f0 + f)`, cuadro GLOBAL), alrededor de los ojos de la IMAGEN (`PUNTO_DERIVA`), así dos planos que muestran el
  mismo cuadro siguen al píxel (empalmes 356|357, 668|669, 923|924). Vuelve a 0 en `VUELTAS_DERIVA` ([a, b]: con curva INOUT
  sobre un movimiento del tramo; a = b, de golpe, solo donde cambia el encuadre); nunca de golpe en un empalme. No mueve
  `detras` ni `delante`; antes de 204 (T1) vale 0. `deriva={false}` la apaga. Si un tramo cambia sus tiempos, ajustar ahí.
- Para algo detrás del cliente a pantalla completa: cuadro + gráfico + `cris/NNNN.webp` con la misma caja
  (`{...CAJA, height: 1780 * SN}`) y el mismo zoom (ver `tramos/T5/Piezas.tsx` PlanoCompletoDetras).

### TituloGigante + empujon (`Titulo.tsx`)
- `<TituloGigante f entra sale? rotulo? lineas={["UNA","DOS"]} top=340 tamano? ancho=0.95 espaciado=4 rotuloFuente="mono" degrade? />`
  Anton en degradé blanco a lavanda con halo violeta; rótulo arriba en JetBrains Mono (`"poppins"` = el de la v2).
  - Entra: cada línea sube en su máscara en **4 cuadros** (desenfoque 10 → 0; la 2.ª, 2 cuadros después); el rótulo
    aparece de `entra+2` a `entra+6`.
  - Sale (si hay `sale`): se disuelve letra por letra de los bordes al centro, con desenfoque de 22 px, sube y se
    agranda, en **7 cuadros**. Para tapar un corte: `sale = corte - 3`.
  - Ancho: sin `tamano`, la línea más larga ocupa `ancho` × 1080 a escala 1 (con `anchos.json`). Detrás de la cabeza
    se agranda 1 + 0,6 × empuje: con 0,92 llega a ~95 %.
- `empujon(f, entra, {golpe=0.045, deriva=0.025, derivaDesde=0, derivaDur=46})`: golpe de cámara de 8 cuadros desde
  `entra` + deriva lenta. Se pasa como `empuje` del plano. En reloj global: `derivaDesde: INICIO`.
- `anchoAnton(texto, tamano, espaciado)`: ancho en px.

### Tarjeta3D (`Tarjeta3D.tsx`)
- `<Tarjeta3D f t={{achica, gira, giraFin, vuelve, vuelveFin, pausa?: [a, b]}} frente={(x) => ...} dorso={(x) => ...} rotulo achique=0.34 rotuloFuente />`
  La imagen se achica a tarjeta (7 cuadros, queda al 66 %, borde violeta, grosor de 7 capas, charco de luz abajo),
  gira 360° y vuelve a pantalla completa (`vuelve` → `vuelveFin`). Detrás, fondo violeta con partículas y `rotulo`.
  `pausa`: frena con el dorso de frente (172° → 188°) para leerlo.
- `mitadGiro(t)`: cuadro en que el dorso da a cámara. Cambiá el plano del frente ahí (no se ve el cambio):
  `frente={(x) => x < mitadGiro(t) ? <PlanoAbierto .../> : <PlanoCompleto .../>}`. `angulo(f, t)` da el ángulo.
- En el desenfoque, marcá `[achica, achica+8]`, `[gira, giraFin+1]`, `[vuelve, vuelveFin+1]` como rápidos.

### Vidrio / IconoEnPalabra / Glifo (`Vidrio.tsx`)
- `<Vidrio lado={240} glifo="maletin" />`: cuadrado de vidrio violeta con brillo y halo, glifo blanco plano en SVG.
  Glifos: maletin, diana, foco, crecimiento, trofeo, usuarios, cohete, check, reloj, dinero, chat, mundo (sumar en `GLIFOS`,
  trazos de 24×24). `icono="campana"` = PNG duotono de la v2 (se empasta, no usar).
- `<IconoEnPalabra f entra sale x y lado gy glifo texto i />`: entra en su palabra (`entra` = inicio de la palabra × 24)
  en 5 cuadros (escala 0,35 → 1, gira, sube, desenfoque 8 → 0), flota, se abre en arco a su lado y sale en 4 cuadros.
  Marcá `[entra, entra+6]` y `[sale, sale+5]` como rápidos. Tamaños que funcionan: 210-240 px.

### Desenfoque (`Desenfoque.tsx`)
- `<Desenfoque f rapido={[[a, b], ...]} muestras={8} obturador={0.5}>{(x) => <Escena g={x} />}</Desenfoque>`
  8 muestras con obturador de 180° solo en los cuadros de `rapido`. Todo lo de adentro usa `x`, no `useCurrentFrame`.
  (`@remotion/motion-blur` pierde en el render las imágenes grandes, los degradés y el CSS 3D: no usarlo.)

### Sonido atado al cuadro (`Sonido.tsx` + `scripts/v2_mezcla.py`)
- El `.tramo.json` es la fuente única: `{"f0", "dur", "global"?, "t": {...}, "efectos": [{"en": "titulo" | "ic.1" | 40, "mas": 0, "sfx": "nota_do5", "db": -6}]}`.
  El pico del efecto (medido en `src/sonido_medidas.json`) cae en ese cuadro; `db` = nivel del pico. Si movés un
  tiempo de `t`, se mueven juntos la animación y el sonido.
- `<SonidoTramo tramo={TRAMO} />`: suena solo en Studio (voz + efectos) para revisar. `efectosDelTramo(TRAMO)` da la lista.
- Mezcla final (voz + música v1 a -13,5 dB bajo la voz + efectos, -14 LUFS / -1 dBTP):
  `~/.local/share/demucs-venv/bin/python scripts/v2_mezcla.py src/v2/<tramo>.tramo.json <mudo.mp4> <salida.mp4>`
- Efectos (`public/sfx`): brillo, brillo_whoosh, clic_burbuja, clic_check, clic_select, ding_atencion, ding_logro,
  ding_servicio, impacto_grave, impacto_intro, impacto_whoosh, impacto_zoom, nota_do, nota_do5, nota_mi, nota_sol,
  pop_burbuja, pop_duro, riser_reverso, tecleo_celular, whoosh_aire, whoosh_barrido, whoosh_rapido.
  Niveles que funcionaron: título -6 (nota) y -12 (impacto), whoosh -10 a -14, notas de íconos -8.

### Subtitulos (`Subtitulos.tsx`)
- `<Subtitulos f={g} f0={0} dur={1205} clave={["escalar"]} top={1160} />`: bloques de hasta 3 palabras, la palabra entra
  en 2 cuadros, clave en lavanda. Fuera del `<Desenfoque>` y del `<Look>`.

### Heroe3D (`Heroe3D.tsx`, three con luz real)
- `<Heroe3D texto="+50" ancho={600} alto={420} giroY giroX barrido entrada ocupa=0.8 profundidad=0.32 cara="#F4EEFF" lado="#7B4DFF" />`
  Texto en Anton extruido con bisel: cara clara con clearcoat, lados violeta metalizado, luz blanca que barre
  (`barrido` 0 → 1 = el brillo cruza de izquierda a derecha), contraluz magenta y violeta, reflejos de RoomEnvironment.
  Fondo transparente. Letras: A-Z, ÁÉÍÓÚÑ, 0-9, `+ - % $ . , : ! ? # / &`.
- Reglas: `ThreeCanvas` con width/height, todo por props que salen del cuadro (nada de `useFrame`). Render con
  `--gl=angle`. Dentro de `<Desenfoque>` cada muestra abre un contexto WebGL: montarlo solo cuando se ve.

## Preparar los cuadros de otro tramo (`scripts/v2_prep.py`)

`zsh ~/.claude/skills/analizar-edicion/kit/turno.sh ~/.local/share/demucs-venv/bin/python scripts/v2_prep.py F0 F1`
(cuadros de Remotion, F1 incluido; ~35 s cada 120 cuadros). Deja en `public/v2/`:
- `cuadro/NNNN.jpg`: el cuadro entero con el color aprobado (NNNN = cuadro + 1).
- `cris/NNNN.webp`: el mismo cuadro con alfa de `base24/mascaras` (borde suave, sin halo), 1080x1780 (las 160 filas de
  abajo repiten la última, por compatibilidad; en el plano nuevo quedan fuera de cuadro).
- `fondo_<F0>_<F1>.jpg`: el cuarto sin el cliente con el mismo color (el plano nuevo no lo usa).
- Imprime brillo, contraste y piel (tono, sat, Y) del crudo y graduado.

Ya hechos todos los tramos (0-204, 205-354, 354-474, 464-669, 669-924, 924-1204) el 03/10 con el look natural.

## Render

`./node_modules/.bin/remotion render src/index.ts <Composicion> salida_muda.mp4 --muted --gl=angle --log=error`
(remotion.config.ts ya pone h264, bt709, jpeg 95, 8M), después `v2_mezcla.py` con el `.tramo.json`. Por el turnero
(`turno.sh`). Composiciones registradas en `src/Root.tsx`.
