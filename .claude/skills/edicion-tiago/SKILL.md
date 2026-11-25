---
name: edicion-tiago
description: "Edita un anuncio a cámara estilo Tiago Lemos (ME.IA) en Remotion: algo nuevo encima cada ~0,9 s, gigantes detrás de la cabeza, tarjetas de vidrio 3D, boom final. Usar con \"editá como Tiago\", \"estilo Tiago Lemos\", \"como el 06 del cliente estilo Tiago\". NO usar para videos sin persona a cámara (edicion-gael)."
---

# Edición Tiago Lemos: del crudo al anuncio con nivel 10

## Metadata
- **Dominio:** anuncios verticales de Reels (1080x1920) con persona a cámara.
- **Stack:** Remotion 4.0.530 + React 19 (CSS 3D; three.js solo para el wordmark) · render `--gl=angle --muted` ·
  Python `P=~/.local/share/demucs-venv/bin/python` (numpy, OpenCV, soundfile) · ffmpeg · whisper small local
  (`$K/palabras.py --local`: candado de la Mac y caché) · kit `K=~/.claude/skills/analizar-edicion/kit` (`tira.py`, `vistazo.py`, `turno.sh`).
  **Cero créditos de IA.**
- **Origen:** análisis de 10 anuncios de Tiago (`~/Claude-bases/2026-10-03 analisis edicion Tiago Lemos anuncios/`,
  acá `$R`) y su curso. El 06 del cliente pasó por 11 vueltas: v1 = 1 de 10, v2 = 6 por el look, después "mejoraste
  mucho", el crítico de 7 a 8,5 y la **vuelta 11: "está perfecto"** (04/10/26). El proyecto aprobado vive en
  `$R/prueba/` (no se mueve); `remotion/` de esta skill es su copia limpia.

## Qué hay en la skill

| Carpeta / archivo | Qué es |
|---|---|
| `remotion/` | Copia del proyecto aprobado sin respaldos ni cuadros del cliente: `src/`, `scripts/`, `package*.json`, `remotion.config.ts`, `public/sfx`, `public/fuentes`, `public/iconos`, `public/v2` (fuentes, íconos; sin `cuadro/`, `cris/`, `fondo_*`) |
| `remotion/src/v2/comunes/` | **Las piezas**: Look, PlanoAbierto/PlanoCompleto con deriva de cámara, TituloGigante + empujon, Tarjeta3D (achica, gira 360°, vuelve), Vidrio e IconoEnPalabra, Desenfoque propio de 8 muestras, Subtitulos, SonidoTramo, Heroe3D (three). Manual: `comunes/LEEME.md` |
| `remotion/src/v2/tramos/compartidos/` | Cursor, Laminas, Logola agencia, Pildora, PlacaFinal, Titulo2 (2 líneas blanco + violeta), VidrioCaja. Ver su `LEEME.md` |
| `remotion/src/v2/tramos/T1, T3, T4, T5`, `panel/`, `Tecnica5sV3.tsx` | Los tramos del 06 como ejemplo terminado de cada recurso (gancho, panel 3D de la agencia, técnica con tarjeta que gira, mapa y calendario, tarjetas y logo, cierre con placa y boom) |
| `remotion/src/v2/ensamble/` | `V2.tsx` (los tramos en cuadros globales) y `Raiz.tsx` (composiciones V2 y **V2-48**) |
| `remotion/src/v2/fluidez/A48.tsx` | Envoltorio a 48 cps: los tramos siguen contando en cuadros de 24 y ven un cuadro con decimales |
| `remotion/scripts/v2_prep.py` | Cuadros de la persona con el color aprobado + curva de medios, en `public/v2/cuadro/` y `cris/` (con alfa) |
| `remotion/scripts/v2_sonido_total.py` | Junta los efectos de todos los tramos y aplica la jerarquía (tipo, nivel contra la voz, lista de acentos, SACAR) |
| `remotion/scripts/v2_mezcla_tramo.py` | Voz + música + efectos: ganancia fija + limitador a -14 LUFS, gancho sin música |
| `scripts/base24/` | Del crudo a la base 24: cuadros reales, voz, máscaras (`LEEME_base24.md`). Tienen el crudo del 06 escrito arriba |
| `scripts/medir/` | `escala48_pared.py` (zoom de cámara medido solo en la pared), `escala48.py`, `saltos.py`, `zoom_horneado.py`, `comparar.py`, `resumen.py` |
| `color/` | `base.cube` (color aprobado del cliente), `look_tiago.cube`, `hacer_luts.py`, `aplicar.md` |
| `referencia/brief_tramos.md` | Brief para cada agente que construye un tramo (qué es un 10, fluidez, sonido, reglas) |
| `referencia/brief_critico.md` | Brief del crítico independiente (vara por área y formato de `critica.json`) |
| `referencia/guion_visual_06.md` | Modelo de guion visual frase por frase (qué aparece, px, cuadros, sonido) |
| `referencia/recetas_nivel10.md` | Las recetas con números de Tiago (curso + análisis) |
| `referencia/fluidez.md` | Fluidez medida contra Tiago: de dónde salen las reglas de 8 cuadros y la deriva |
| `referencia/plan_camino_al_10.md` | El plan de la v2 con su autocrítica |
| `referencia/vueltas.md` | Las 11 vueltas, qué subió la nota y **lo que el crítico marcó y era falso** |

## Preferencias acordadas (valen antes que todo lo demás)
- **Nota 10 por nivel de edición contra Tiago**, no por chequeos. La v1 pasó todos y sacó 1. Ningún validador manda sobre
  el estilo, salvo estas preferencias.
- **No esperar su OK** para agentes, renders ni vueltas sin costo ("no esperes a mi ok, me ejecuta"). OK solo para
  créditos de IA o instalar algo.
- **Look natural:** piel y luz como el cuarto real. Nada de luz pintada sobre la piel, bokeh, grano, cuarto rellenado ni
  paralaje entre cuarto y persona. Brillo y halo **solo en los gráficos** (luz local).
- Zona segura x 65-1015, y 270-1248. Nada tapa boca ni ojos. Brillo nunca negro (≥ 0,05).
- **Gancho sin música** hasta la primera frase de oferta (en el 06, f137). Música 15,5 LU bajo la voz.
- **Solo los números que dice la persona.** Nada de paneles de Meta con números inventados.
- **Un solo subtítulo** en pantalla (`Subtitulos` de comunes, 58 px, top 1160); se apaga solo cuando otra pieza dice la
  misma palabra.
- **Efectos: 30-40 en 50 s** con jerarquía. Con 72-119, "se repiten demasiado".
- A Leandro: corto, lo importante primero, 3 o 4 puntos, sin rayas (—), en castellano.

## Primero: ¿el crudo es HDR? (17/10/26)
Antes de cortar, mirar el crudo: `ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer,pix_fmt -of default=nw=1 <crudo>`.
Si `color_transfer` es `arib-std-b67` (HLG del iPhone) o `smpte2084`, es HDR: sin convertir sale lavado y con la piel pálida.
Al decodificar el crudo usar `-hwaccel videotoolbox -hwaccel_output_format videotoolbox_vld` y
`-vf "scale_vt=color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,hwdownload,format=nv12,..."`
(`format=p010le` si el pix_fmt tiene "10"). Con VideoToolbox no endereza solo: si trae `rotation=-90`, sumar `transpose=clock` después del hwdownload. Ejemplo hecho: `edicion-casaubon/scripts/base.py` (busca "crudo HDR"). Avisarle a Leandro que vino en HDR.

## Trigger Conditions
- "editá el 0X de <cliente> como Tiago", "estilo Tiago Lemos", "otro anuncio como el 06 del cliente estilo Tiago"
- "corregí / mejorá la v2 de Tiago", "que sea más fluido", "llevalo a 10" sobre un video de este estilo
- Pasa un crudo a cámara y pide efectos 3D, títulos gigantes detrás de la cabeza, placas de vidrio y boom final

## Step-by-Step Procedure

### 0. Variables y lectura (siempre)
```bash
S=~/.claude/skills/edicion-tiago; R=~/Claude-bases/"2026-10-03 analisis edicion Tiago Lemos anuncios"
P=~/.local/share/demucs-venv/bin/python; K=~/.claude/skills/analizar-edicion/kit
python3 ~/.claude/skills/analizar-edicion/aprendizaje/aprender.py arranque    # lo aprendido desde el 04/10
```
Leer `referencia/vueltas.md` y `remotion/src/v2/comunes/LEEME.md`. Del análisis, solo lo que haga falta de
`$R/ANALISIS - como edita Tiago Lemos (anuncios).md`: `grep -n '^#'` para ubicar la sección y leer ese tramo
(`sed -n` o Read con offset/limit), nunca el archivo entero. Lo pesado (transcribir, Demucs, renders) va por
`zsh $K/turno.sh <comando>` en segundo plano: hay otros chats renderizando.

### A. Video nuevo (otro anuncio u otro cliente)
1. **Carpeta** con fecha adelante: `T=~/Claude-bases/"$(date +%F) edicion Tiago - <cliente> <anuncio>"`, con su acceso en
   `~/Trabajo/1 Clientes/<cliente>/03-produccion/`. Copiar la plantilla y los node_modules por clon (gratis en APFS):
   ```bash
   mkdir -p "$T" && rsync -a $S/remotion/ "$T/" && cp -c -R "$R/prueba/node_modules" "$T/"
   ```
2. **Medir el crudo** (`$P $K/crudo.py`) y avisar el techo (cara en % del alto, luz) antes de prometer.
3. **Cortes y voz:** con el motor de `edicion-heras` (tiempos de corte fluidos, `FLUIDO=1`), como la v4 del 06. Sale
   `piezas.json` + `voz.wav`. Antes de seguir, **cortes en 0 ❌** (sección "Cortes"): con un corte malo se rehace todo lo
   que viene después.
4. **Base 24** (cuadros reales sin intermedios, voz alineada, máscaras): copiar `scripts/base24/` a
   `<T>/base24/scripts/`, cambiar `CRUDO` y `V4` arriba de `base24.py` y `verificar_audio.py`, y correr en orden
   `base24.py → verificar_audio.py → recorte_lote (kit) + primer_plano → mascaras.py → control.py` (ver
   `LEEME_base24.md`). Enlazar en `public/base24`. Si el crudo trae 30 cps con 1 de cada 5 repetido, es lo normal.
   Remotion necesita ahí `cuadros/`, `mascaras/`, `voz.wav`, `tiempos.json`, `caras.json`, `boca.json` y
   `musica/musica_v4.wav` (la mezcla la lee): sin ellos `tsc` da TS2307 (probado con la plantilla, 04/10).
5. **Color:** si es el cliente, `color/base.cube` + `look_tiago.cube` tal cual. Si es otra persona, `hacer_luts.py` (cambiar
   `CRUDO`) y comparar piel contra Tiago (Y ~0,52-0,58, tono ~23°, sat ~0,38). Copiar los cubos a
   `public/base24/color/`. Después `zsh $K/turno.sh $P scripts/v2_prep.py F0 F1` por tramo.
6. **Palabras:** whisper small local (`python3 $K/palabras.py --local <dir> <voz>`, con candado; no correr `whisper`
   suelto) pasado a `src/palabras.json` (formato del 06); revisar números y nombres a mano.
7. **Guion visual** frase por frase (un `trabajador`), con `referencia/guion_visual_06.md` de modelo: cada frase con
   su objeto que actúa, el momento de Tiago que copia (video y segundo), px, cuadros y sonido. 4-6 tramos de 8-13 s.
8. **Prueba técnica** de 1-2 s de lo más difícil antes de los tramos (como enseña Tiago).
9. **Tramos en paralelo**, como mucho 3 `trabajador` a la vez, cada uno con `referencia/brief_tramos.md` (cambiar rutas,
   tramos y números del cliente). Cada uno solo en `src/v2/tramos/<Tn>/`. Las piezas comunes no se tocan mientras haya
   agentes; si algo de comunes cambia, al final y uno solo.
10. **Ajustar a los tramos nuevos:** `ensamble/V2.tsx` (INICIO/DUR, `TOTAL`), `VUELTAS_DERIVA` y `PUNTO_DERIVA` en
    `comunes/Plano.tsx`, `FUENTES`, `DUR`, `ACENTOS`, `SACAR` y `BOOM_DESDE` en `scripts/v2_sonido_total.py`,
    `musica_desde` del gancho.
11. **Render y mezcla** (ver "Comandos"). Correr render, mezcla, `ffprobe`, medidas y armar las tiras de cada empalme
    es mecánico: si se delega, `subagent_type: mecanico` (devuelve números y rutas de las tiras). Mirar cada empalme en
    tiras a 48 (`tira.py`, cada 1 cuadro) y decidir es criterio: el chat o un `trabajador`.
12. **Crítico** independiente (`trabajador`, `referencia/brief_critico.md`, carpeta `control/critica_N/`). Cada arreglo
    propuesto se **verifica con pares contra Tiago** o re-midiendo (real / a medias / cae) antes de implementarlo.
13. **Vuelta** con los arreglos reales (3 `trabajador` por área como mucho), render, mezcla, crítico. A Leandro desde 8,5 del
    crítico y con `cortes.py` en 0 ❌ sobre ese mp4 (sección "Cortes"), con copia en `prueba/para ver en el celular/` (nombre `AAAA-MM-DD <cliente> <anuncio> estilo Tiago vN (s, 48 cps).mp4`).
14. **Veredicto:** apenas lo da, `aprender.py anotar veredicto-tiago "<sus palabras>" "Tiago Lemos" prueba` y la fila de
    Tiago en `analizar-edicion/aprendizaje/estilos.md`. Entrega final a `~/Trabajo/1 Clientes/<cliente>/03-produccion/`.

### B. Correcciones al 06 del cliente (o a un video ya hecho con la skill)
Trabajar en el proyecto del video (`$R/prueba/` para el 06), no en la skill. Tramos del 06 (cuadros globales a 24):

| Tramo | Cuadros | Archivo |
|---|---|---|
| T1 gancho (CLIENTES, golpe f137) | 0-203 | `src/v2/tramos/T1/` |
| Panel de la agencia (tildes, SUBTÍTULOS) | 204-356 | `src/v2/panel/Panel.tsx` |
| Técnica (ESCALAR, tarjeta +50 que gira, íconos) | 357-463 | `src/v2/Tecnica5sV3.tsx` |
| T3 (mapa, 14 DÍAS, DELEGAR) | 464-668 | `src/v2/tramos/T3/` |
| T4 (tarjetas, 200 MIL, +10, logo, 100 %) | 669-923 | `src/v2/tramos/T4/` |
| T5 (GRATUITA, placa, boom f1203) | 924-1234 | `src/v2/tramos/T5/` |

- Antes de tocar un archivo: copia `<archivo>.antes-vueltaN`. El render anterior queda como `v2_48_vueltaN.mp4`.
- Respaldos de `public/` **fuera** de `public/` (Remotion lo copia entero en cada render): `prueba/respaldos/`.
- Cada cambio se mira en tira a 48 antes de seguir; el sonido se re-junta (`v2_sonido_total.py`) si se movió un tiempo.

### Comandos (desde la carpeta del proyecto)
```bash
npx tsc --noEmit > control/tsc.txt
zsh $K/turno.sh ./node_modules/.bin/remotion render src/v2/ensamble/index.ts V2-48 prueba/v2_48_mudo_vN.mp4 --muted --gl=angle --log=error
$P scripts/v2_sonido_total.py                                   # -> control/v2_sonido_total.json, dice efectos/min y hueco
$P scripts/v2_mezcla_tramo.py prueba/v2_48_mudo_vN.mp4 control/v2_sonido_total.json prueba/v2_48_vueltaN.mp4
ffprobe -v error -show_entries stream=codec_type,duration,nb_frames -of compact prueba/v2_48_vueltaN.mp4
$P $S/scripts/medir/escala48_pared.py prueba/v2_48_vueltaN.mp4 C0 C1     # zoom de cámara por cuadro, solo pared
```
Un tramo suelto: `remotion render src/v2/tramos/<Tn>/index.ts <Tn> ...` y `v2_mezcla_tramo.py` con su `.tramo.json`.

### Cortes (obligatorio, 08/10/26)
Regla de Leandro: **"los cortes tienen que ser perfectos; si queda mal, no lo pongas"**. Los cortes salen del motor de
Heras, así que se auditan con su `cortes.py` (usa `~/Claude-bases/kit-cortes/chequear_cortes.py`; de su `LEEME.md`, solo la parte que haga falta, con grep -n)
con piezas, voz, palabras y el crudo como fuente. `V` = carpeta del motor de Heras del video.
```bash
$P ~/.claude/skills/edicion-heras/scripts/cortes.py --motor "$V"                                   # paso 3, solo audio
$P ~/.claude/skills/edicion-heras/scripts/cortes.py prueba/v2_48_vueltaN.mp4 --motor "$V" --salida control/cortes_vN
```
- Correr `cortes.py` es mecánico (`subagent_type: mecanico` si se delega: devuelve el código, los ❌, los 🟡 y las rutas
  de `pares_N.jpg` y `audio_N.jpg`). Decidir los 🟡 y mirar los pares es criterio: el chat o un `trabajador`.
- **Código 1 = hay ❌: no se entrega.** Mover el borde al silencio real en el spec del motor, usar otra toma o sacar esa
  parte, y rehacer desde el paso 3 (cambian base 24, máscaras y tiempos). Nunca mandar un video con un ❌.
- 🟡: escuchar el corte y mirar su `audio_N.jpg`; decidir. **Las hojas `pares_N.jpg` se miran siempre**: a 48 cps el
  cuadro repetido no es defecto, pero un salto de cara o una mano cortada en el corte sí.
- Prueba sobre el 06 aprobado (vuelta 11): ver `~/Claude-bases/kit-cortes/ESTADO.md`.

## Reglas del estilo (lo que llevó al 10)

**Look.** Persona a pantalla completa mientras habla, color aprobado horneado en los cuadros (`v2_prep.py`: cubos +
levante de luma + curva de medios `Y + 0,15·Y·(1-Y)`, negros sin tocar). Nada se gradúa sobre la persona en Remotion.
Recorte de la persona solo para poner algo detrás del pelo, con la misma caja y zoom (alineado al píxel).

**Títulos.** 2 líneas (blanca + violeta con degradé y brillo) con rótulo mono espaciado. Gigantes Anton detrás de la
cabeza al 95-99 % del ancho, la persona recortada encima: máscara en 4 cuadros + empujón +4 % + golpe de sonido; salen
con desenfoque letra por letra en 7 cuadros.

**3D y placas.** Cada frase con un objeto que hace algo (se escribe, se tilda, se llena, cuenta, gira): vidrio con
bisel, brillo, halo y sombra de contacto. Tarjeta que achica, gira 360° y vuelve. Panel de la agencia inclinado con
cámara que viaja. Placa final con desenfoque + logo + boom.

**Fluidez (medida contra Tiago).** Cambios de escena en 8 cuadros INOUT (arrancan y terminan a ~45 % de la velocidad
máxima). Entradas de gráficos en 5-6 cuadros, gigantes 4-5, siempre con movimiento. Nada aparece ni desaparece en 1-2
cuadros. Nada frena en seco: todo termina en la deriva de cámara (1,5 %/s). El zoom no cambia más de 1 % por cuadro.
Desenfoque de movimiento solo arriba de 40 px por cuadro. Salida a 48 cps con `A48`: la persona filmada a 24 repite
cuadro y **no es defecto**.

**Ritmo.** Algo nuevo cada ~0,9 s, hueco máximo 1,3 s. Cada gráfico explica la frase; nada decorativo.

**Sonido (jerarquía contra la voz, vuelta 9).** Boom final -3,8 · golpes de sección y gigantes -11 · notas -13/-15 ·
tildes -18 · whoosh ~-21 K · chicos -22. 39 efectos en 51 s (45/min). Notas en orden sin repetir dos seguidas
(do mi sol do5...). Nada suena sin algo que se vea. Mezcla -14 LUFS, pico -1,3 dBTP; ganancia fija + limitador solo en
los picos (loudnorm aplastaba los golpes). Efectos largos (tecleo) se ubican por su inicio, no por el pico. Un efecto
nuevo necesita su `.mp3` en `public/sfx` y su fila en `src/sonido_medidas.json`. La música baja 4 dB en la placa
(`musica_baja`) para que el boom se despegue. El boom cae **después** de la última palabra.

**Cierre.** El cierre necesita aire: la placa entra después de "nos estamos viendo", el boom en el aterrizaje y la
imagen queda quieta bajo el desenfoque ~1,3 s.

## Errores conocidos
- **Confiar en los chequeos:** la v1 pasó todos y sacó 1 de 10. Se juzga mirando, contra Tiago, en pares.
- **Autocalificarse sin el ojo de Leandro** (en Gael, un 7,5 propio fue un 1). El crítico es otro agente que no construyó.
- **Look pintado** (luz de borde, bokeh, grano, cuarto rellenado con paralaje): 6, "no se ve natural".
- **Creerle al crítico sin verificar:** 5 de sus arreglos eran falsos (24 cps, look 3 veces, GRATUITA 92 %, tarjetas
  ±320 px, achique 0,07 s). Ver `referencia/vueltas.md`.
- **Medir la cámara con el cuadro entero:** la persona y el subtítulo fijo engañan a RANSAC. Solo pared
  (`escala48_pared.py`).
- **Escalones en la deriva:** volver la deriva a 0 de golpe dio un salto de -4,9 % en 1131. `VUELTAS_DERIVA` solo con
  curva INOUT sobre un movimiento; de golpe solo donde cambia el encuadre.
- **Demasiados efectos:** 119 (142/min) sonaba a repetido. Tope por tipo en `v2_sonido_total.py`, lo demás se borra.
- **Duplicar el subtítulo** (miniatura en el panel): uno solo. Si una caja enmarcaba el subtítulo y se saca, la caja
  necesita contenido propio (barras en esquema).
- **`@remotion/motion-blur` y HtmlInCanvasMotionBlur** pierden imágenes, degradés y CSS 3D en el render: usar
  `Desenfoque` de comunes. `Heroe3D` dentro de `Desenfoque` abre un WebGL por muestra: montarlo solo cuando se ve.
- **Agentes que se cortan por contexto** (~130-150 mil tokens): brief con presupuesto, una tarea por agente, avance en
  `ESTADO_v2.md` para retomar. Dos tramos en un agente = se corta a la mitad.
- **Agentes tocando comunes a la vez:** cada agente en su carpeta; comunes al final, uno solo.
- **`pkill -f`** de un agente reinició los ayudantes de Claude: matar solo por PID. Ponerlo en cada brief.
- **La Mac se duerme con la tapa cerrada a batería** (caffeinate no lo evita): los agentes se cortan; retomarlos.
- **Respaldos dentro de `public/`** hacen lento cada render: van a `respaldos/`.

## Juez antes de mostrar (19/10/26)
Antes de mandarle a Leandro una versión, pasala por el juez calibrado con sus notas (`~/.claude/skills/analizar-edicion/juez/`):
```bash
SK=~/.claude/skills/analizar-edicion; P=~/.local/share/demucs-venv/bin/python
$P $SK/juez/hojas_juez.py "<entrega>.mp4" "<carpeta>/juez/<version>" <original1> <original2> ... [--tramo t0,t1]
```
Después un agente `trabajador`: "Sos el juez de edición. Leé enteros `$SK/juez/juez.md` y `$SK/juez/perfil.md` y juzgá
`<carpeta>/juez/<version>/` siguiendo juez.md; escribí `juicio.json` ahí." Usalo como lista de errores, no como nota: arreglá los errores que marca con segundo y lo visto, y volvé a juzgar
(hasta 2 vueltas) sin preguntarle. La nota sola no decide nada (en la prueba ciega del 19/10 erró 3,5 puntos de
media en casos nuevos y bajó a 3 versiones que él aprobó). Se muestra con la lista de lo que quedó. Lo común a todos los estilos (corte, voz,
mezcla, música, subtítulo, zona, salida) está en `$SK/piezas/LISTA_COMUN.md`: si este estilo se aparta, que sea a propósito.

## Tanda: mismo estilo pero distinto (19/10/26)
Si son 2 o más videos del mismo cliente, seguir `~/.claude/skills/analizar-edicion/piezas/VARIEDAD_TANDA.md`: mismo estilo (letra, paleta, caja), pero cada video con su
propio hook, orden de arranque, orden de pantallas, forma de lista, color dominante, fotos y música, asignados en una
tabla antes de editar el primero. Fotos usadas en `usadas.txt` de la tanda; al terminar cada uno, tira de cuadros
contra los ya hechos: si arranca igual que otro, se cambia antes de mostrar.
