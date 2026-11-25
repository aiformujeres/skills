# Brief: construir un tramo de la v2 (06 del cliente en el estilo de Tiago Lemos)

Escribí todo en castellano. Leé este brief entero antes de empezar.

## Por qué
La v1 pasó todos los chequeos y Leandro le puso **un 1 de 10**: "nada que ver al original... te faltó los efectos en
3D, las animaciones, los detalles". La meta es un **10 en nivel de edición** contra los anuncios de Tiago. Nada se mide
en px para pasar un validador: se mide cómo se ve y cómo se mueve. Nunca se saca un recurso para pasar un chequeo sin
poner otro del mismo nivel.

## Rutas
- R = `/Users/lean/Claude-bases/2026-10-03 analisis edicion Tiago Lemos anuncios`; proyecto Remotion = `$R/prueba`.
- **Tu tramo, escena por escena** (qué aparece, px, cuadros, sonido): `$R/prueba/control/GUION VISUAL v2.md` (tabla
  "Guion frase por frase") y `GUION VISUAL v2.json`. Los cuadros del guion son **globales** (base 24 cps, desde 0).
- **Piezas comunes ya hechas** (look, cámara, vidrio, tilde, subtítulo, título, gigante, caja que cuenta, láminas,
  cursor, wordmark 3D, placa final): `$R/prueba/src/v2/comunes/LEEME.md`. Usalas; no las copies ni las edites. Si a
  una le falta algo, hacé una variante dentro de tu carpeta y anotalo en tu LEEME.
- Ejemplos terminados: `src/v2/Tecnica5sV3.tsx` + `src/v2/tecnica5s_v3.tramo.json` (técnica de 5 s, nota 8, ya con las piezas comunes) y `src/v2/panel/` (T2). Recetas con números de Tiago:
  `control/RECETAS_nivel10.md`. Qué le faltaba a la v1: `control/v1_comparacion/a.md` y `b.md`.
- Cuadros del cliente: `public/base24/` (ver su LEEME); con el look, en `public/v2/` (abajo).
- Anuncios reales de la agencia (540x960, 24 cps, sin audio): `public/trabajo/01.mp4`, `02`, `04`, `06`, `10`.
  Elegí tramos sin números en pantalla (solo valen los números que dice el cliente).
- Videos de Tiago: `$R/videos/*.mp4`; su análisis por video con segundos: `$R/_analisis/por_video/<video>.md`.
- Kit: `P=~/.local/share/demucs-venv/bin/python; K=~/.claude/skills/analizar-edicion/kit`.
  `$P $K/tira.py <video> <t0> <t1> <salida.jpg> [cada_n] [ancho] [recorte x,y,w,h]` y
  `$P $K/vistazo.py <video> <salida.jpg> <cada_s> <ancho> <columnas>`. Nada de cuadros sueltos salvo un detalle recortado.

## Cómo se arma (para que 4 tramos se construyan a la vez sin pisarse)
- Todo lo tuyo en `src/v2/tramos/<Tn>/`. **No toques** `src/Root.tsx`, `src/v2/comunes/`, `src/v2/panel/` ni otros
  tramos. Entrada propia como el panel: `src/v2/tramos/<Tn>/index.ts` (registerRoot) + `Raiz.tsx` con la composición
  `<Tn>` (1080x1920, 24 cps, duración = cuadros del tramo).
- El componente del tramo se exporta como `export const <Tn>: React.FC` y trabaja en cuadro global:
  `const g = useCurrentFrame() + INICIO`. Exportá también `INICIO` y `DUR`. El ensamble lo pone en
  `<Sequence from={INICIO} durationInFrames={DUR}>`.
- Sonido: el `.tramo.json` de las piezas comunes es la fuente única (ver "Sonido atado al cuadro" en el LEEME de
  comunes): `src/v2/tramos/<Tn>/<Tn>.tramo.json` con `"global": true`, `"f0": INICIO`, `"dur": DUR`, tiempos `t` en
  cuadros globales y `efectos` atados a esos tiempos (efectos de `public/sfx`; picos -6 a -14 dB; nada sin evento).
  **Tope de efectos (regla de Leandro + Tiago):** el video entero lleva 27-33 efectos en 50 s (Tiago: 11 por minuto,
  su 05b 13 en 33 s; Leandro: con 72-88 "se repiten demasiado"). Tu tramo: **6-7 efectos como máximo**, en lo que más
  pesa (gigante o título, golpe de zoom, la entrada principal, el remate). Cada sonido como mucho 1 vez en tu tramo,
  nunca dos iguales seguidos. Golpes 8 dB bajo la voz, whoosh 10 dB bajo la voz. El guion marca más sonidos de los que
  van: elegí. Lo que no suena se sostiene con imagen. En Studio suena con `<SonidoTramo>`.
  Mezcla: `$P scripts/v2_mezcla_tramo.py <mudo.mp4> src/v2/tramos/<Tn>/<Tn>.tramo.json <salida.mp4>` (respeta el
  gancho sin música hasta f137; para los demás tramos da lo mismo que `v2_mezcla.py`).
- Render: `zsh $K/turno.sh ./node_modules/.bin/remotion render src/v2/tramos/<Tn>/index.ts <Tn> prueba/v2_<Tn>_mudo.mp4 --muted --gl=angle --log=error`
  (h264, bt709 y jpeg 95 salen de remotion.config.ts) y después la mezcla a `prueba/v2_<Tn>.mp4`. Antes del render,
  `npx tsc --noEmit > control/v2_<Tn>/tsc.txt` (los errores de otras carpetas no son tuyos).
- Cuadros con el look **ya preparados** para todos los tramos: `public/v2/cuadro/`, `public/v2/cris/` y
  `public/v2/fondo_<F0>_<F1>.jpg` con los rangos 0_204, 205_354, 464_669, 669_924 y 924_1204 (el último cuadro real
  es el 1204; 1205-1209 repiten el 1204 quieto bajo la placa). No vuelvas a correr `v2_prep.py` salvo que falte un archivo.
- Prueba técnica primero (como enseña Tiago): renderizá 1-2 s de la escena más difícil de tu tramo
  (`--frames=a-b`), mirala en una tira y recién después el tramo entero.

## Lo que manda (preferencias de Leandro, lo único que frena)
Zona segura x 65-1015, y 270-1248 (lo de abajo del encuadre abierto, y > 1826, es relleno del cuarto); subtítulo de
46 px en y 1196-1240; nada tapa boca ni ojos; gancho sin música hasta f137; brillo nunca negro (≥ 0,05); solo los
números que dice el cliente (más de 50 negocios, 200 mil dólares al mes, más de 10 negocios, 14 días, 100 %); nada de
paneles de Meta con números inventados. Wordmark de la agencia: **AGENCIA** provisorio (no hay logo todavía).
Si otra regla del kit choca con lo que hace Tiago, gana Tiago.

## Decisiones ya tomadas (no las vuelvas a abrir)
- Subtítulo: el `Subtitulos` de comunes tal cual (58 px, top 1160) en todos los tramos, para que sea uno solo en
  todo el video; se apaga (envolvelo en opacidad) solo cuando otra cosa dice la misma palabra (gigante, título sobre el pecho, píldora, placa
  final), como dice el guion. En el panel de T2 queda abajo.
- Placa final (T5): pisa "nos estamos viendo"; el video se alarga 5 cuadros (total 1210, 50,42 s) con la imagen quieta
  bajo el desenfoque.
- three.js solo para el wordmark AGENCIA (pieza común); el resto en CSS 3D. Render con `--gl=angle`.
- Desenfoque de movimiento: el propio de 8 muestras de la técnica (HtmlInCanvasMotionBlur pierde imágenes en el render).

## Qué es un 10 (el crítico te va a medir con esto, ≥ 8 en cada área o no se muestra)
- **Look (corregido 03/10 22:30, Leandro le puso 6 al avance por "la piel y la iluminación no se ven naturales"):**
  el cliente a pantalla completa mientras habla, con el color aprobado (`base.cube` + `look_tiago.cube`, ya aplicado en
  `public/v2/`). Piel natural. Cuarto real moviéndose con el cliente. **Prohibido:** pintar luz de borde o brillos sobre la
  piel, bokeh o `Luces` de fondo, grano, paralaje entre el cuarto y el cliente, cuarto rellenado. Recorte del cliente solo
  para poner algo detrás del pelo, alineado al píxel. La luz va **local**: el brillo y el halo en el gráfico que
  entra, nunca parejo sobre toda la imagen (lección de Gael).
- **Títulos:** 2 líneas (blanco + violeta con degradé y brillo) con rótulo mono espaciado; gigantes condensados detrás
  de la cabeza al 95-99 % del ancho con el cliente recortada encima; entran con máscara en 4 cuadros + empujón +4 % + golpe
  de sonido; salen con desenfoque.
- **3D y maquetas que actúan:** cada frase con su objeto que hace algo (se escribe, se tilda, se llena, cuenta, gira),
  vidrio con bisel, brillo, halo y sombra de contacto; nada plano.
- **Animación:** máscara, desenfoque de movimiento, escalonado, pasada de escala que asienta; nada aparece en 1 cuadro
  sin entrada.
- **Transiciones:** cada corte tapado por un movimiento (golpe de zoom de 1 cuadro que asienta, achique, barrido).
- **Ritmo y sonido:** algo nuevo cada ~0,9 s (hueco máximo 1,3 s); efectos en lo que pesa, 6-7 por tramo. Además
  (Gael E5, "increíble"): un sonido chico por acción (clic, tilde, tecleo, pop), ~16 dB bajo la voz, variando tono y
  volumen; esos no cuentan en el tope de 6-7 pero tampoco se repiten iguales seguidos.
- **Detalle:** rótulos mono, bordes con brillo, partículas en los gráficos; que se vea caro. Nada de grano sobre el cliente.
- **Fluidez (Leandro 03/10: "mejoraste mucho, me gustaría que algunas cosas sean más fluidas"; medido contra Tiago en
  `control/fluidez/FLUIDEZ.md`):** cambios de escena en 8 cuadros con curva suave en las dos puntas (in-out),
  arrancando y terminando a ~45 % de la velocidad máxima; entradas de gráficos en 5-6 cuadros (gigantes 4-5), siempre
  con movimiento, nunca solo transparencia; 3 cuadros entre una pieza y la siguiente; nada aparece ni desaparece en
  1-2 cuadros; ningún movimiento frena en seco: termina en la deriva de cámara; el zoom no cambia más de 1 % por
  cuadro; desenfoque solo si algo se mueve más de 40 px por cuadro (ya hay de sobra: no sumar más). El video final
  sale a 48 cps con el envoltorio de `src/v2/fluidez/` (los tramos siguen contando en cuadros de 24).

## Cómo trabajás
1. Leé tus escenas en el guion, el LEEME de comunes y el panel o la técnica como ejemplo. Mirá en hojas (tira.py) los
   momentos de Tiago que cita cada escena ("06 2,93-4,77", etc.): copiá cómo se ve y cómo se mueve.
2. Prueba técnica de 1-2 s de lo más difícil, después el tramo entero.
3. Autocrítica antes de cerrar: hoja de pares de tu tramo contra los momentos de Tiago que cita el guion
   (`control/v2_<Tn>/pares_<Tn>.jpg`, 4-6 pares) y tiras de cada entrada. Nota propia de 1 a 10 por área de la lista de
   arriba; si un área queda bajo 8, otra vuelta (máximo 3).
4. Anotá avance en `$R/prueba/ESTADO_v2.md`, sección `## <Tn>` (una línea por paso: qué hiciste, qué salió, qué
   falta). Si llegás a ~130 mil tokens, cerrá con lo que tengas y anotá exactamente qué falta.
5. No toques nada fuera de `src/v2/tramos/<Tn>/`, `prueba/v2_<Tn>*` y
   `control/v2_<Tn>/`. No toques `public/v2/` (ya está preparado). Salidas largas de comandos, a un archivo.

Respuesta final en 5 líneas: ruta del render, nota por área, qué falta para 10, y si algo de comunes te faltó.
