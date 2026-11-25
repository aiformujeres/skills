---
name: edicion-casaubon
description: "Edita un crudo a cámara para anuncios en el estilo \"comunicadores\" de Manuel Casaubon: pantalla completa, subtítulo apilado, pantallas de color, lista 1/2/3. Usar con \"editá como Casaubon comunicadores\", \"estilo Manuel pantalla completa\". Si dice solo \"como Casaubon\", preguntar: comunicadores o franja."
---

# Edición Casaubon "comunicadores": del crudo al anuncio

## Metadata
- **Dominio:** edición de video vertical para anuncios de Reels.
- **Stack:** motor de `edicion-heras` (cortes por palabra, voz, música) · Python `~/.local/share/demucs-venv/bin/python`
  (numpy, OpenCV, Pillow, soundfile) · ffmpeg · Groq (Whisper; clave en `~/.config/watch/.env`) · Remotion 4.0.530
  (node_modules de `edicion-heras`).
- **Origen:** 30/09/26. Análisis de 4 reels de Manuel y los Loom de su editor
  (`~/Claude-bases/Casaubon comunicadores - analisis edicion 2026-09-30/`). El 06 del cliente editado así
  (`~/Claude-bases/Prueba estilo Casaubon comunicadores - anuncio 06 2026-09-30/`) lo vio Leandro: "está increíble". Esa
  versión salió de scripts de trabajo; esta skill es su versión general: se corrió entera sobre el mismo 06 (control 25
  de 25) y un agente la usó de cero con el 07 (23 pantallas, 85 s, control 25 de 25); lo que encontró está corregido.

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `scripts/preparar.sh` | Arma `<T>/casaubon/` (Remotion con los node_modules enlazados, media, plan de ejemplo). Nunca pisa lo que ya hay. |
| `scripts/base.py` | Plano de cámara (encuadre como Manuel, mismo mapa que la voz), voz y música del motor, palabras con tiempos corregidos y `palabras_revisar.txt`. |
| `scripts/palabras.py` | Transcripción por palabra con Groq (la usa `base.py`). |
| `scripts/casaubon.py` | Biblioteca del plan (tamaños, colores, pantallas, bloques, destellos, validación) y utilidades `palabras`, `paleta`, `energia`. |
| `scripts/plan_ejemplo_06.py` | El plan del 06 aprobado: el modelo para escribir el de cada video. |
| `scripts/pares.py` | Hoja de pares Manuel / nuestro, un cuadro por tipo de pantalla. |
| `scripts/render.sh` | Render entero + mezcla + copia para el celular + tarjeta de control. |
| `scripts/cortes_temprano.py` | Control de cortes (kit-cortes) apenas sale el audio del paso 2, antes de cámara y plan (~20 s). |
| `scripts/correr_tiempos.py` | Si cambia el corte: pasa palabras, ajustes, plan y encuadre al corte nuevo en < 1 s (sección B). |
| `scripts/mezcla.py`, `scripts/control.py` | Audio a -14 LUFS con los efectos del plan; la tarjeta de control (con video, también el control de cortes de `kit-cortes`). |
| `remotion/src/Casaubon.tsx` | La imagen: cámara con zoom, subtítulos, pantallas, tarjetas, lista, b-roll, CTA fijo, destellos. |
| `referencia/estilo.md` | Lo medido en los 4 reels y en qué se aparta la skill (y por qué). |
| `referencia/pantallas.md` | **Cómo escribir el plan**: qué frase va en qué pantalla, bloques, tarjetas, material, colores, efectos. |
| `referencia/control.md` | Cada chequeo, el rango de Manuel y el aceptado, y qué hacer si falla. |
| `referencia/spec_plan_minimo.py` | El `plan()` solo con música para el spec de Heras cuando el crudo es nuevo. |
| `referencia/loom.md`, `referencia/capturas/` | Los valores del panel de Premiere del editor; 10 cuadros de Manuel para los pares. |
| `fuentes/` | Sequel Sans Light / SemiBold / Book / Bold Head. **Copia sin licencia** (`LICENCIA.txt`). |

## Preferencias acordadas (valen antes que todo lo demás)
- **Pedir OK antes de cada paso que no pidió.** En el chat, la conclusión en una línea y máximo 3 viñetas; las tablas
  van a archivo. Sin rayas largas. Si pidió el video entero de una ("analizá todo y después lo editás"), se hace entero.
- **Zona segura de Reels:** todo texto, cara y tarjeta en y 270-1248, x 65-1015. Sin botón de CTA propio.
- **Sin franja de relleno abajo** (09/11/26, Leandro: "saca ese error de todas"): el reflejo desenfocado oscuro que
  rellenaba debajo de la imagen se ve como un error. `base.py` agranda hasta que la imagen real llegue a y 1920 (la cara
  baja hasta y 680 y la barbilla queda en y 1000 o menos). `RELLENO_ABAJO=1` vuelve al reflejo.
- **Subtítulo debajo del mentón**, nunca sobre la boca: el encuadre es el de Manuel (cara ~0,25 del alto, centro en y
  576), no el crudo agrandado a pantalla completa.
- **Música 14-18 LU bajo la voz mientras habla** (objetivo 15,5; peor 10 % ≥ 10 LU; el 06 aprobado da 15,0), hook sin
  música, silencio antes del remate (la v4 aprobada, sección G de `edicion-heras`). Un tema libre por video, nunca
  repetido (ver "Música").
- **No sacar frases enteras** para acortar; tropiezos y tomas falsas sí (se hace en el paso de `edicion-heras`).
- **Medir contra la referencia antes de mostrar:** hoja de pares mirada por uno mismo y tarjeta de control en verde. Él
  no tiene que encontrar lo que un script mide.
- **Lo que nombra, se ve en ese momento** (14/10/26, pedido muchas veces en el 04 de AI for Mujeres): si dice "esta
  página", "esto", "mira", ahí va la cosa real (la web scrolleando, el producto), también en el hook; no una gráfica
  que la describa. Buscar esos deícticos en la transcripción al armar el plan.
- **La letra es paga:** en el primer video de cada cliente, una línea avisando que para pautar hay que comprarla.

## Primero: ¿el crudo es HDR? (17/10/26)
Antes de cortar, mirar el crudo: `ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer,pix_fmt -of default=nw=1 <crudo>`.
Si `color_transfer` es `arib-std-b67` (HLG del iPhone) o `smpte2084`, es HDR: sin convertir sale lavado y con la piel pálida.
`scripts/base.py` ya lo detecta y lo convierte solo (dice "pasado a SDR" en el log); en scripts locales `baseNN.py` copiar ese bloque. Si hay que hacerlo a mano: `-hwaccel videotoolbox -hwaccel_output_format videotoolbox_vld` y
`-vf "scale_vt=color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,hwdownload,format=nv12,..."`
(`format=p010le` si el pix_fmt tiene "10"). Con VideoToolbox no endereza solo: si trae `rotation=-90`, sumar `transpose=clock` después del hwdownload. Ejemplo hecho: `edicion-casaubon/scripts/base.py` (busca "crudo HDR"). Avisarle a Leandro que vino en HDR.

## Trigger Conditions
- Pasa un crudo a cámara (o un anuncio de una tanda) y pide editarlo como Casaubon comunicadores / Manuel pantalla completa.
- "hacé lo mismo que con el 06 en estilo Casaubon", "otro así", "pasá este crudo a ese estilo".
- Correcciones sobre un video hecho con esta skill: "más grande la letra", "cambiá esta tarjeta", "más rápido", "la
  música fuerte".

## Step-by-Step Procedure
**Leer poco (10/10/26, pruebas de velocidad con M3-01 de AI for Mujeres):** el tiempo de una edición es casi todo Claude
leyendo y releyendo; el render tarda segundos. Con solo `referencia/pantallas.md` + `scripts/plan_ejemplo_06.py` + el
`BRIEF.md` del video el plan salió en 3,4 min contra 5,8 leyendo todo, con la mitad de tokens y la misma calidad.
- NO leer el código de la skill (`casaubon.py`, `base.py`, `control.py`, `Casaubon.tsx`) ni `SKILL.md` de Heras entero:
  los mensajes de `plan.py` y `control.py` dicen lo que falta. De Heras, solo la sección que nombra cada paso
  (`grep -n '^#' ~/.claude/skills/edicion-heras/SKILL.md` y `sed -n` de esas líneas). Si un error pide mirar código,
  mirar solo esa función (`grep -n`).
- Leer los archivos que hacen falta juntos, en una sola llamada (`cat a b c`), y no volver a leerlos.
- Con subagentes: pasarles el `BRIEF.md` y la lista corta de arriba, no "leé la skill". Modelo: Opus (Sonnet y Haiku no
  fueron más rápidos; Haiku dejó letra chica y poco contraste).
- Detalle: `~/Trabajo/2 Recursos/Investigaciones/2026-10-10 auditoria cuellos de botella/2026-10-10 pruebas de velocidad - conclusion.md`.

Variables para todos los comandos:
```bash
S=~/.claude/skills/edicion-casaubon/scripts; H=~/.claude/skills/edicion-heras/scripts; PY=~/.local/share/demucs-venv/bin/python
```

### A. Video nuevo
1. **Contexto y carpeta.** Leer el `CLAUDE.md` del cliente, `referencia/estilo.md` y `referencia/pantallas.md`. La
   carpeta del video es `T=~/Downloads/"<Cliente> - estilo Casaubon <AAAA-MM-DD>/<NN-tema>"`.
   - Si viene de una tanda cortada con Heras, **copiarla** a `T` y trabajar ahí (volver a cortar en la original pisaría
     la versión Heras). `rsync -a` copia los enlaces como enlaces (el crudo queda apuntando al disco externo):
     ```bash
     mkdir -p "$T" && rsync -a --exclude 'premiere*' --exclude salida --exclude tmp --exclude __pycache__ "<tanda>/<NN-tema>/" "$T"/
     ```
   - Si el crudo es nuevo: los pasos 2 y 3 de la sección A de `edicion-heras` (carpeta, transcripción del crudo).
2. **Corte y voz con el motor de Heras.**
   ```bash
   cp $H/heras.py $H/tartamudeos.py $H/uniones.py "$T"/
   ```
   - En `spec.py` tienen que estar las opciones de fluidez v4 (líneas 17-24 de `$H/spec_ejemplo_agencia.py`:
     `COLA_LIBRE`, `PAUSA_FIN_FRASE`, `PAUSA_FIN_COMA`, `ZOOM_POR_FRASE`, `MUSICA_EXTRA_DB`, `MUSICA_DUCKING_DB`,
     `MUSICA_EQ_MEDIOS_DB`) y **`UNIONES_PAREJAS = True`** (sección G2 de `edicion-heras`: sin eso las uniones quedan en
     del 06, `~/Claude-bases/Prueba tiempos de corte - anuncio 06 2026-09-29/spec.py`.) `SIN_PAUSA` y
     `PAUSA_ANTES_DEL_REMATE` no hacen falta: el motor detecta solo los bloques sin música.
   - `MUSICA_EXTRA_DB` depende del video: si el control da la música fuera de 14-18 LU, la nota de la fila dice cuánto
     cambiarlo (positivo baja la música; en el 07 hizo falta 3,5) y se rehace solo el audio (sección B).
   - Crudo nuevo: escribir los `BLOQUES` (paso 4 de Heras) y, en vez del `plan()` de gráficos Heras, el de
     `referencia/spec_plan_minimo.py` (solo música). No hace falta mostrar un plan Heras.
   - `MUSICAS` con UN tema, elegido con `musica.py elegir` (ver "Música"). Decir en el chat cuál y por qué.
   ```bash
   cd "$T" && MUSICA=A $PY heras.py --solo-audio      # (FLUIDO=1 delante solo con el spec del 06)
   $PY tartamudeos.py "$T" && $PY uniones.py "$T"     # los dos en 0 antes de seguir
   ```
   Deja `salida/cortes.txt`, `tmp/voz.wav`, `tmp/musica_bus.wav` y `tmp/palabras_salida.json`.
   **Control de cortes temprano** (10/10/26, ~20 s): antes de cámara, palabras y plan, para que un ❌ se arregle cuando
   todavía nada depende de los tiempos (en M3-01 el ❌ apareció en el render, 25 min después, y obligó a correr todo):
   ```bash
   $PY $S/cortes_temprano.py "$T"      # deja "$T"/cortes_temprano/informe.md; sale 1 si hay ❌
   ```
   Usa las palabras del motor sin corregir: un ❌ de texto ("ningún Whisper la oye") puede ser falso; uno de audio no.
   Arreglar los ❌ de audio acá (sección "Cortes"); el control final del paso 7 sigue siendo el que manda.
3. **Cámara y palabras** (~3 min para 50 s con la Mac libre; con otras sesiones renderizando pasó de 20 min: correrlo con
   `run_in_background`, igual que `render.sh`):
   ```bash
   bash $S/preparar.sh "$T" && $PY $S/base.py "$T"
   ```
   Lo que imprime: la cara en ~0,25 del alto, la **barbilla en y 1040 o menos** y la imagen real hasta y 1248 o más.
   Si avisa que la barbilla queda más abajo, parar y avisarle (el crudo está muy cerrado para este formato).
4. **Material:** listar qué imagen va con cada dato del guion y de dónde sale (`referencia/pantallas.md`, sección 4) y
   copiarla a `"$T"/casaubon/remotion/public/media/`. Si falta algo, preguntar antes de seguir.
   Escribir `"$T"/BRIEF.md` (modelo: `pruebas-velocidad/BRIEF.md` de la carpeta de la auditoría): qué es el video, lo
   que la cámara muestra y hay que tapar (otra persona, saltos de imagen, con sus segundos), cada archivo de media y
   qué muestra, colores y letra de la marca, comandos. Es lo que lee quien escribe el plan (uno mismo o un subagente):
   con el brief el plan sale en 3-4 min; sin él, el subagente de M3-01 tardó ~12 buscando esos datos.
5. **Plan:** reescribir `"$T"/casaubon/plan.py` entero para este guion (trae el del 06 como modelo) siguiendo
   `referencia/pantallas.md`. Antes, `palabras_revisar.txt`: cada palabra de ahí que abra una línea se mira con
   `$PY $S/casaubon.py energia "$T" t0 t1`, se anota en `"$T"/casaubon/palabras_ajustes.json`
   (`[{"w": "editas", "cerca": 4.58, "t": 4.26}]`) y se aplica con `$PY $S/casaubon.py ajustes "$T"` (reescribe
   `palabras.json` y `palabras.txt`; `base.py` también los vuelve a aplicar). En el 07 fueron ~8 después de la corrección
   automática. Correr hasta que no queden errores ni avisos (hasta 2 "líneas pegadas" se aceptan):
   ```bash
   cd "$T"/casaubon && $PY plan.py && $PY $S/control.py "$T"/casaubon
   ```
6. **Pares antes del video:**
   ```bash
   $PY $S/pares.py "$T"/casaubon      # "Pares - Manuel vs nuestro.jpg"
   ```
   Mirarla uno mismo (escala de la letra, tarjetas, cara, destello) y arreglar lo que se vea lejos de Manuel. Escribir
   el plan pantalla por pantalla en `"$T"/casaubon/PLAN.md`. En el chat: una línea, máximo 3 viñetas (qué pantallas
   lleva, qué material usa o falta, qué quedó distinto de Manuel) y la hoja con `SendUserFile`. Esperar el OK, salvo que
   haya pedido el video directo.
7. **Render, mezcla, control y entrega** (~3 min):
   ```bash
   bash $S/render.sh "$T"/casaubon "<NN - nombre del anuncio>"
   ```
   `CONTROL.md` todo en verde (si algo queda en rojo a propósito, decirlo). **Cortes:** con algún ❌ `render.sh` sale con
   error y no se entrega (ver "Cortes"); mirar siempre las hojas de pares. Dejar en `T` un `LEEME.md` corto (qué hay,
   qué se hizo, qué no es igual a Manuel, la letra) como el del 06. Mandar la copia de
   `casaubon/salida/para ver en el celular/` con `SendUserFile` (`display: render`: el original pasa los 30 MB) y la
   ruta del original.

### B. Correcciones
- Texto, tiempos, pantallas o tarjetas: cambiar `plan.py` y repetir 5-7.
- Solo la música (nivel o tema; un tema nuevo tiene que salir de `musica.py elegir`): cambiar el spec, `heras.py --solo-audio`, `$PY $S/base.py "$T" --solo-audio` (copia
  voz y música; avisa si el corte cambió) y `bash $S/render.sh "$T"/casaubon "<nombre>" --solo-mezcla` (no vuelve a
  renderizar la imagen). ~1 min en vez de ~30.
- **Cambio de corte con el plan ya escrito** (10/10/26): guardar el corte viejo, rehacer el paso 2 y correr el script
  (pasa cada segundo viejo → crudo → corte nuevo en palabras corregidas a mano, ajustes, plan y encuadre; < 1 s):
  ```bash
  cp "$T"/salida/cortes.txt "$T"/cortes_viejo.txt   # ANTES de heras.py
  cd "$T" && MUSICA=A $PY heras.py --solo-audio && $PY $S/cortes_temprano.py "$T"
  $PY $S/correr_tiempos.py "$T" "$T"/cortes_viejo.txt   # avisa si algún segundo quedó fuera del corte
  ```
  Después cámara (`base.py` con el corte nuevo, o el `--zoom` del video si lo tiene), plan + control y render. Si la
  cámara muestra a otra persona o saltos, volver a medir esos segundos (cambian con el corte).
- Cambio de corte o de voz sin plan todavía: paso 2 y después `base.py` (vuelve a transcribir solo). Si el corte cambió, aparta
  `palabras_ajustes.json` (pasa a `palabras_ajustes_corte_anterior.json`): aplicadas sobre tiempos nuevos enganchaban la
  palabra equivocada ("delegó" quedó después de "la" en el 07). Rehacerlas con `palabras_revisar.txt`. Los segundos
  fijos de `plan.py` (bordes de pantallas y tarjetas) se pasan al corte nuevo a través del crudo (cada segundo viejo →
  pieza → mismo instante del crudo → pieza nueva); después correr el plan y corregir los `w()` que avisen.
- "La letra más grande/chica", "otro color": `CHICA`, `GRANDE`, `CHICA_SEMI` arriba de `casaubon.py` o `px=` / `fondo=`
  en el plan. Volver a medir con `control.py`.
- Animaciones (entrada del texto, destello, zoom, tarjetas): `"$T"/casaubon/remotion/src/Casaubon.tsx` del video
  (`preparar.sh` no lo pisa); si vale para siempre, copiarlo a la skill.
- Si una corrección vale para los próximos videos, anotarla en "Preferencias acordadas".

### C. Tanda
Un `T` por video; planes escritos de a uno (cada uno con su material); renders en serie (Mac de 8 GB: dos renders de
Remotion a la vez se traban). Música, colores y hook distintos entre videos: que no arranquen todos igual (memoria
`cris-tanda-vicente-2-analisis`: 8 de 10 arrancaban igual). La música se registra al pasar el control: elegir el tema
del siguiente después de renderizar el anterior, o anotar a mano los ya elegidos para no repetir.

## Música
Base `~/Claude-bases/musica-sin-copyright/` (`LEEME.md`), compartida con edicion-franja y la futura edicion-mateo.
- **Elegir:** `$PY ~/Claude-bases/musica-sin-copyright/musica.py elegir --mood <mood> --dur <seg>` lista solo temas sin
  usar, con el tramo más parejo (`desde`). Mood según el tono del guion (calmo, confiado, inspirador, energico, tenso,
  ludico); sin voces ni drops.
- **Solo licencia libre** (Pixabay, Mixkit): nada de packs ni temas con derechos (Meta silencia o baja el anuncio).
- **Uno por video, nunca repetido:** `control.py` da rojo (y exit 2) si el tema ya se usó en otro video, no es libre o
  hay más de uno; `render.sh` lo registra en `usadas.tsv` solo si el control pasa. Re-render del mismo `T`: vale.
- **Volumen:** lo mide `control.py` ya con el plan (fila "música debajo de la voz"). Ducking 4 dB y EQ −3 dB en 2,5 kHz
  vienen del motor (`MUSICA_DUCKING_DB`, `MUSICA_EQ_MEDIOS_DB`).

## Cortes
Regla de Leandro (08/10/26): **"los cortes tienen que ser perfectos; si queda mal, no lo pongas"**. Ningún ❌ se entrega.
- `control.py` (con video, lo corre `render.sh`) audita cada corte de toma con `~/Claude-bases/kit-cortes/chequear_cortes.py`
  (`LEEME.md` del kit): arma en `casaubon/cortes/` las piezas (de `salida/cortes.txt`, borde exacto sacado del fundido de
  `tmp/voz_cruda.wav`), el texto (`palabras.json`) y la fuente (el crudo de cada pieza ±3 s, uno o varios archivos), y lo
  corre con `--piezas --voz --texto --fuente` (la fuente es lo único que ve una palabra comida sin silencio). Fila
  "cortes de toma"; exit 4 (6 si también falla la música). Si nada cambió, reusa el resultado (`--solo-mezcla`).
- **❌:** el informe dice el segundo y las palabras (`cortes/informe.md`); la pieza es la fila de `salida/cortes.txt` con
  ese segundo. En el spec de Heras: mover el borde al silencio real, usar otra toma de esa frase o sacar esa parte (si
  la pieza es un residuo de < 0,6 s, sacarla entera). Repetir pasos 2-3 y 7 hasta 0 ❌.
- **🟡** (unión larga, chasquido, salto de volumen, palabra dudosa): escuchar ese corte y mirar `cortes/audio_N.jpg`;
  decidir y, si queda, decir por qué.
- **Hojas de pares `cortes/pares_N.jpg`: mirarlas siempre** (con Read, 20 pares por hoja): mano cortada, salto de cara
  chico, foto que tapa. El veredicto es de audio.
  demucs), casi todos uniones sin aire (< 0,05 s) con la cola a -50/-60 dB. Una voz muy limpia (piso -75 dB) marca más
  que la cruda: escuchar cada ❌; si parece falso, igual no se entrega: avisarle a Leandro con el porqué y esperar su OK.

## Errores conocidos
- **El Loom no es lo que se ve.** El editor dice interletrado -60 y entrada con desenfoque 20 en 12 cuadros; en los 4
  reels el texto entra con un fundido de 5-15 cuadros casi sin desenfoque (el desenfoque fuerte solo en el CTA) y el
  interletrado va de -30 a -90. Manda lo medido (`referencia/estilo.md`).
- **Tiempos de palabras.** Groq pone la primera palabra de cada toma antes del corte ("Ben" de Bencorde 0,2 s antes en
  el 07, y el texto salía antes de que lo dijera), pega palabras ("escribes, editas": "editas" 0,3 s tarde) y parte
  nombres ("Ben" + "Corde"). El motor de Heras tiene sus propios corrimientos ("decir" 0,6 s tarde en el 06). `base.py`
  alinea las dos fuentes por orden, une los nombres partidos, usa el texto corregido de los BLOQUES ("Bencorde",
  "Skool", "Parraguez": anclar `w()` con esa escritura), corre al ataque las que arrancan en silencio y las que
  cruzan un corte (acierta en la mayoría; cuando se equivoca queda tarde, nunca antes) y lista el resto en
  `palabras_revisar.txt`. El control mide contra el motor y los cortes, no contra la misma transcripción. Partir solas
  las palabras "largas" en la caída de energía se probó y adelantaba palabras que estaban bien: no hacerlo.
- **Uniones largas = cortes no fluidos** (01/10/26, 07): el aire de cierre de idea se sumaba al silencio del corte y
  quedaban uniones de 0,4 s. El 06 aprobado tiene ~0,12 s y ninguna de 350 ms. `UNIONES_PAREJAS` en el spec y la fila
  de uniones de `control.py` (mediana ≤ 0,16 s, máximo ≤ 0,32 s salvo un remate).
- **Letra achicada sin aviso:** una línea que no entra en 880 px (670 en la lista) se achica; en el 07 una grande quedó
  en 70 px y el hook pedido a 140 en 96. `finalizar` avisa y el control tiene "letra grande mínima >= 96": partir la
  línea (la grande lleva 2-3 palabras; en el hook, una o dos).
- **Tarjetas que cortan la imagen:** la tarjeta es 880x620 (1,42). Capturas de perfil de Instagram (2,7-3,8 de ancho) y
  fotos verticales de personas: `tarjeta(t0, src, encaje="contain")` o `pos="50% 20%"`.
- **b-roll del 06 con texto propio:** `lapiz.mp4` dice "GUION 06" escrito a mano y se lee. Para otros videos,
  `lapiz_sin_texto.mp4` (la hoja borroneada cuadro por cuadro, la mano y el lápiz nítidos).
- **Contraste:** se mide con luminancia real, con todo el texto adentro y lejos de los destellos (medido en el cuadro
  del destello daba 25 de 30 en rojo).
- **Light sobre color:** la chica Light blanca sobre el oscuro de las pantallas con tarjeta pasa; sobre crema o el tono
  medio (palabra sola) se pierde (contraste 2,3-3): ahí va `chs()`, SemiBold 66.
- **b-roll claro:** en `publicar.mp4` (pantalla blanca) la palabra lima se perdía; con `bn=True` hay un degradé oscuro
  arriba. Sin `bn` el texto va en zona `cam`. Si el control marca contraste en un b-roll, cambiar de clip u oscurecer.
- **Destello:** el de Manuel es un lavado amarillo que deja ver la imagen; el nuestro es un degradé crema que la tapa
  casi entera (HSV medio 23/90/237 contra 28/113/253). El 06 se aprobó así: cambiarlo solo con un par lado a lado y su OK.
- **Efecto con `"fin"`:** suena solo el tramo de `t` a `fin` (antes sonaba el riser entero de 10 s debajo de la voz).
- **Disco:** cada bundle de Remotion copia `public/` a `$TMPDIR`; `pares.py` y `render.sh` arman uno y lo borran
  (memoria `remotion-llena-el-disco`). No correr `npx remotion render src/index.ts` suelto.
- **Fuentes en Remotion:** `package.json` lleva `"sideEffects": ["*.css", "./src/fuentes.ts"]`; sin eso sale en Times.
- **Crudo abierto u horizontal:** `base.py` calcula escala y posición solo; si la imagen no llega a y 1248 agranda
  manteniendo la cara en su lugar (queda más grande que la de Manuel: avisarle).
- **Crudo largo (un podcast de una hora en el disco externo, 21 GB):** `heras.py` lee el audio del crudo entero dos
  veces y `base.py` decodifica el video desde el principio para armar la cámara: con el crudo enlazado al podcast entero
  tardaba horas. Copiar solo el tramo del clip sin recodificar (`ffmpeg -ss <ini> -t <dur> -i <podcast> -map 0:v:0
  -map 0:a:0 -c copy crudo/crudo.mov`, 14 s para 90 s de 4K), verificar con correlación de audio que el segundo 0 sea
  `<ini>`, y correr todos los tiempos (BLOQUES, `saltar`, `palabras/crudo.json`) restando `<ini>` (Manu, 01/10/26).
- **Crudos del cliente en el disco externo:** el nombre tiene un espacio especial antes de "PM"; usar el enlace
  `crudo/crudo.mov` de la tanda (`readlink`), no escribir la ruta a mano.
- **No hay versión editable en Premiere** de este estilo (el editor de Manuel lo arma con cada línea como un clip en
  V4-V6). Si la pide, partir de `edicion-heras` sección B.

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
