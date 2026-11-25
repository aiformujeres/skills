---
name: edicion-heras
description: "Edita un crudo a cámara estilo @herasmedia (Víctor Heras) para anuncios, editable en Premiere con gráficos y subtítulos nativos. Usar con \"editá como Heras\", \"que se vea premium como Heras\", \"la palabra detrás de la cabeza\", \"la B2\". NO usar para pasar a Premiere otro estilo (paquete-premiere)."
---

# Edición Heras: del crudo a la secuencia editable de Premiere

## Metadata
- **Dominio:** edición de video vertical para anuncios (Reels) + automatización de Premiere Pro.
- **Stack:** Python `~/.local/share/demucs-venv/bin/python` (numpy, Pillow, soundfile) · ffmpeg · Whisper por Groq
  (`~/.claude/skills/edicion-kruceros/scripts/palabras.py`) · Premiere Pro 2026 (26.5) + `adobe-premiere-pro-mcp`
  1.2.8 con el panel CEP "MCP Bridge" · Higgsfield opcional (íconos 3D, entrada con IA).
- **Complejidad:** Alta.
- **Origen:** 27-30/09/26. Análisis de 31 reels de Heras; anuncio de la agencia (crudo 2:32 → 70 s) renderizado
  y llevado a Premiere en tres pasos (capas .mov → "premium" → "editable").

## Qué hay en la skill
| Carpeta | Qué es |
|---|---|
| `scripts/heras.py` | Motor: cortes por palabra, cámara (cara / recuadro), gráficos, subtítulos, mezcla. No se toca por video. |
| `scripts/spec_ejemplo_agencia.py` | El spec del anuncio de la agencia: modelo para escribir el de cada video. |
| `scripts/intro.py` | Entrada con IA de 1,2 s (clip de Higgsfield invertido que termina en su cara). |
| `scripts/capas_premiere.py`, `stems_premiere.py` | Proyecto de Premiere por XML (capas .mov con alfa) + 4 pistas de audio. |
| `scripts/editable_premiere.py`, `efectos_premiere.py`, `tandas_jsx.py`, `premiere_mogrt/mogrt.py` | Secuencia editable: piezas, subtítulos nativos, efectos sueltos y los .jsx que los colocan. |
| `scripts/ppro.py` | Cliente del conector por stdio si la sesión no carga las herramientas `mcp__premiere-pro__*`. |
| `scripts/preparar_premiere.sh`, `premiere_lote.py` | **Tanda de varios videos** (sección C): fabrica y arma la secuencia editable de cada video sola, sin la "premium". |
| `scripts/cortes.py` | **Control de cortes obligatorio** (sección G3): audita cada corte de voz con `kit-cortes` y frena la entrega si hay ❌. Lo usan también `edicion-tiago` y `edicion-inmenta`. |
| `scripts/tartamudeos.py` | **Chequeo obligatorio antes de mostrar el plan:** transcribe literal la voz ya cortada y marca tropiezos que quedaron adentro. |
| `scripts/contar_premiere.py` | Cuenta clip por clip cada secuencia contra el plan (piezas, subtítulos, efectos, A3 silenciada). |
| `scripts/comparar_premiere.py`, `previsualizar_premiere.py`, `exportar_premiere.py` | Cuadros de Premiere contra los del motor, vista previa renderizada, exportar a MP4 a -14 LUFS. |
| `remotion/`, `scripts/graficos_remotion.py`, `scripts/remotion_datos.py` | **Gráficos con Remotion** (sección F, por defecto en videos nuevos desde el 29/09/26). |
| `scripts/capas_fuente.py`, `capas.py`, `silueta.swift`, `instancias.swift` | **Escena en capas** (sección H): la palabra gigante detrás de la cabeza en el plano abierto, con una sola cámara. B2 aprobada el 02/10/26. |
| `scripts/aprender.py`, `aprendizaje/` | **Aprende de cada corrección** (sección D): lee lo que Leandro cambió en Premiere y lo que corrigió por chat; a la tercera vez propone regla. |
| `referencia/video-nuevo.md` | **Cómo usar el análisis de Heras con otro video**: regla → decisión del spec, catálogo de recursos. |
| `referencia/premiere.md` | Todo lo que funciona y lo que no con el conector (leer antes de tocar Premiere). |
| `sfx/`, `iconos/`, `fuentes/` | 19 efectos (Mixkit), 14 íconos 3D (Higgsfield), Poppins / Anton / Instrument Serif. |

Análisis completo: `~/Claude-bases/Herasmedia - analisis edicion/guia/` (empezar por `00-resumen.md`).
Caso de referencia terminado: `~/Claude-bases/Herasmedia - prueba/` y el proyecto `Claude.prproj` (secuencias
"Anuncio agencia - premium" y "Anuncio agencia - editable").

## Preferencias acordadas (valen antes que todo lo demás)
- **Pedir OK antes de ejecutar** cada paso (incluso lecturas contra Meta); respuestas cortas, máximo 3-4 viñetas;
  sin rayas largas. Mostrar el plan de edición en el chat antes de renderizar.
- **Recuadro grande cuadrado** redondeado, como la v1, con la **cabeza entera adentro**: `PIP_RECT = (160, 690, 760, 760)`
  y `PIP_VENT = (0, 300, 1080, 1080)` (tanda del cliente, 29/09 noche). Ni círculo chico ni rectángulo ancho.
- **Zona segura de Reels:** todo (cara, subtítulo, gráficos) en y 270-1248, x 65-1015. Sin botón de CTA propio:
  Meta pone el suyo; va una flecha que apunta abajo.
- **Look premium:** fondo = su propio video desenfocado; tarjetas de vidrio; Instrument Serif para lo chico y Anton
  blanco para lo grande; sin cromo, neón ni dorado; entradas suaves.
- **Nada de celulares multiplicándose con IA.** Nada de voz clonada en hooks. Íconos 3D y cohete de Higgsfield sí.
- **Subtítulos debajo del mentón, nunca sobre la boca** (29/09: "tienen que estar abajo de su mentón"). Poppins
  SemiBold blancos: `SUB_Y_CARA = 1195` (62 px) con `OJOS_OUT = 545`, y `SUB_Y_PIP = 1214` (58 px, `SUB_W_PIP = 720`)
  con el recuadro de 760. La flecha del CTA va en y 1262, debajo del subtítulo.
- **Para bajar el texto nunca se sube la cámara dentro del recuadro.** El 29/09 se pasó `PIP_VENT` de 300 a 410 y le
  cortó la cabeza en los 10 videos ("se le cortó la cabeza", tuvo que pedir rearmar todo). Con el recuadro de 840 en
  690 no entran las dos cosas: cabeza entera deja el mentón en ~1230-1275 y el texto debajo cae en lo que tapa Meta.
  Se achica el recuadro (o se sube, pero pisa los títulos de arriba). Antes de cambiar el encuadre, mostrar cuadros
  reales con las opciones y la franja de Meta marcada.
- **Efectos debajo de la voz:** whoosh y riser -10 dB, golpes -8, el resto -4 (`AJUSTE_EFECTOS` del spec).
- **Música:** dos versiones (A beats, B corporativa) para que elija; hook sin música; corte en seco antes del remate.
- **En una tanda, música distinta por video** (29/09: los 10 salieron con la misma que el anuncio de la agencia porque
  todos partieron del spec de ejemplo). Cada video con su trío en `MUSICAS["A"]`, ninguna pista de arranque repetida;
  puntos de entrada de las 13 pistas en `referencia/video-nuevo.md`.
- **Duelo:** rojo con X y verde con check desde que aparece cada tarjeta (no solo al final); ícono en la esquina.
- **En Premiere, cada cosa por separado** (duración y posición propias), textos nativos, subtítulos nativos.
- **Letra mínima 40 px** en todo lo que va en pantalla (píldoras tam ≥ 40 y alto ≥ 84, rótulos serif ≥ 44). Si no
  entra, mostrar menos a la vez antes que achicar (29/09).
- **Fluidez y música (aprobado el 30/09/26: "quedó excelente")**: la voz respira al cerrar cada idea (0,24 s) pero
  **nunca hace pausa donde la música está cortada** (hook sin música, silencio antes del remate, final): ahí queda todo
  mudo. Música ~13,5 dB debajo de la voz mientras habla (no los 9,5 de Heras: la quiere más baja), que baja sola cuando
  habla. Zoom solo al empezar frase. Valores en `spec_ejemplo_agencia.py`; detalle en la sección G.
- **Criterio propio**: nada de una regla pareja en todo el video; decidir por lugar (hook, cierre de idea, remate, CTA),
  medir contra una referencia (Heras) y revisar uno mismo antes de mostrar (sección G, "Antes de mostrar").
- **No sacar frases enteras para acortar** sin preguntar: en la tanda del 29/09 pidió volver a poner todas las que se
  habían sacado "porque repetían" y dejar el CTA doble como se grabó. Tomas falsas y repeticiones sí se sacan.
- **Muestra en movimiento antes del video entero** (03/10/26, del curso Máquina de Edición IA): paso 6b; en una tanda, la del primer video antes de fabricar los demás. Los
  cuadros sueltos no muestran ritmo, sincronía ni el nivel de la música.
- **Cada corrección, por tramo** (03/10/26, del mismo curso): antes de tocar, escribir en el chat en qué segundos está,
  qué cambia y qué no se toca. Mostrar solo ese tramo con un segundo antes y después, no el video entero. Si el mismo
  error vuelve, buscar la causa antes de probar otra vez: nada de cambiar valores a ciegas.

## Primero: ¿el crudo es HDR? (17/10/26)
Antes de cortar, mirar el crudo: `ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer,pix_fmt -of default=nw=1 <crudo>`.
Si `color_transfer` es `arib-std-b67` (HLG del iPhone) o `smpte2084`, es HDR: sin convertir sale lavado y con la piel pálida.
Al decodificar el crudo usar `-hwaccel videotoolbox -hwaccel_output_format videotoolbox_vld` y
`-vf "scale_vt=color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,hwdownload,format=nv12,..."`
(`format=p010le` si el pix_fmt tiene "10"). Con VideoToolbox no endereza solo: si trae `rotation=-90`, sumar `transpose=clock` después del hwdownload. Ejemplo hecho: `edicion-casaubon/scripts/base.py` (busca "crudo HDR"). Avisarle a Leandro que vino en HDR.

## Trigger Conditions
- Pasa un crudo a cámara (de costado o vertical) y pide editarlo "como Heras", "premium", "con gráficos".
- "usá el análisis de Heras", "¿cómo uso el análisis con otros videos?", "hacé lo mismo con este".
- "pasalo a Premiere", "que lo pueda editar", "no puedo cambiar la duración de cada ítem", "los subtítulos están mal
  en Premiere", "suenan muy fuerte los efectos", "se ve trabado", "poné lo amarillo en verde".
- "la escena en capas", "la B2", "la palabra detrás de la cabeza", "hacé lo wow", "que yo quede delante de los
  gráficos" (sección H).

## Step-by-Step Procedure

### A. Video nuevo en estilo Heras
1. **Leer contexto:** `CLAUDE.md` del cliente, `guia/00-resumen.md`, `referencia/video-nuevo.md` y
   `aprendizaje/reglas_propuestas.md` (más las correcciones del mismo cliente en `aprendizaje/correcciones.jsonl`).
   Preguntar lo de la sección 4 de `video-nuevo.md` (entrada con IA, música, capturas de prueba, si va a Premiere).
2. **Carpeta de trabajo** (el motor usa su propia carpeta como raíz):
   ```bash
   T=~/Downloads/"<Cliente> - edicion Heras <AAAA-MM-DD>"; S=~/.claude/skills/edicion-heras
   mkdir -p "$T"/crudo "$T"/palabras "$T"/higgsfield/png "$T"/audio_lib/sfx "$T"/salida "$T"/tmp
   cp "$S"/scripts/*.py "$T"/ && cp -R "$S"/scripts/premiere_mogrt "$T"/
   cp "$S"/scripts/spec_ejemplo_agencia.py "$T"/spec.py
   cp "$S"/sfx/*.mp3 "$T"/audio_lib/sfx/ && cp "$S"/iconos/*.png "$T"/higgsfield/png/
   ln -s ~/Downloads/"Herasmedia - prueba/audio_lib/pixabay" "$T"/audio_lib/pixabay
   cp "<ruta del crudo>" "$T"/crudo/crudo.mov
   ```
3. **Transcribir por palabra:**
   ```bash
   ~/.local/share/demucs-venv/bin/python ~/.claude/skills/edicion-kruceros/scripts/palabras.py "$T"/palabras "$T"/crudo/crudo.mov
   ```
4. **Escribir `spec.py`** siguiendo `referencia/video-nuevo.md`: `SRC`, `GIRO`, `INTRO_S`, `CARA`/`OJOS_*`,
   `PIP_VENT`, `BLOQUES` (texto corregido + rango del crudo) y `plan()` con cada recurso anclado a
   `at("palabra", "Bxx")`. Dejar `AJUSTE_EFECTOS`. **Mostrar el plan en el chat** (segundo, palabra, recurso, regla
   de Heras que cumple) y esperar el OK.
5. **Tropiezos adentro del corte** (29/09: "estás poniendo el error" en la mitad de la tanda de 10). Whisper limpia las
   repeticiones del crudo ("mi equipo es... mi equipo escribe" lo anota como "mi equipo escribe"), el BLOQUE se escribe
   con ese texto limpio y el motor se queda con todo lo que hay entre `ini` y `fin`: el subtítulo sale bien y el audio
   trae el tropiezo. Después de escribir el spec:
   ```bash
   cd "$T" && MUSICA=A ~/.local/share/demucs-venv/bin/python heras.py --solo-audio
   ~/.local/share/demucs-venv/bin/python tartamudeos.py "$T"     # deja salida/tartamudeos.txt
   ```
   Cada TROPIEZO se arregla partiendo el bloque en dos alrededor de lo que sobra (el segundo empieza en la palabra
   buena). Las marcas "revisar" suelen ser números o nombres escritos distinto ("4 mil" / "4.000"). Ningún
   transcriptor agarra todos: el turbo de Groq encontró dos que large-v3 no; si hay dudas, Whisper local medium
   (~5 GB: de a uno y con el candado de la Mac, máx. 2 Whisper locales; ~5 min por minuto con la Mac cargada):
   `python3 ~/Claude-bases/kit-cortes/transcripcion_comun.py --con-candado whisper tmp/voz.wav --model medium --initial_prompt "<el PROMPT del script>"`.
5b. **Cortes, solo audio** (sección G3), antes de renderizar: `cd "$T" && ~/.local/share/demucs-venv/bin/python cortes.py`.
   Cada ❌ se arregla en el spec y se vuelve a correr hasta 0 ❌.
6. **Cuadros sueltos antes de renderizar**, y revisar la zona segura (y 270-1248, x 65-1015) sobre cada uno:
   ```bash
   cd "$T" && MUSICA=A ~/.local/share/demucs-venv/bin/python heras.py --cuadros 4.9,11.8,30,55
   rm -rf tmp/hoja_cuadros && mkdir -p tmp/hoja_cuadros && cp salida/cuadro_*.jpg tmp/hoja_cuadros/
   python3 ~/.claude/skills/edicion-gael/scripts/hoja.py tmp/hoja_cuadros salida/cuadros_hoja.jpg 360 4   # una hoja con la zona segura en azul
   ```
   Mirar la hoja (`salida/cuadros_hoja.jpg`), no los cuadros uno por uno. Un `cuadro_*.jpg` suelto solo para un
   detalle (una letra, un borde), recortado a esa zona.
   Mirar `salida/ritmo.txt`: ningún tramo de más de ~3 s sin algo nuevo.
6b. **Muestra de 10 s en movimiento** (hook y primer gráfico, con voz, subtítulo y música A):
   ```bash
   cd "$T" && MUSICA=A ~/.local/share/demucs-venv/bin/python heras.py --hasta 10     # salida/heras-prueba-parcial.mp4
   ```
   Los gráficos salen con el dibujo del motor (mismo diseño y tiempos; el movimiento de Remotion se ve en el paso 7).
   Mandarla con `SendUserFile` y renderizar entero recién con su OK. Para mostrar una corrección del medio:
   `--hasta <fin del tramo + 1>` y recortar con `ffmpeg -ss <inicio - 1>`.
7. **Renderizar las dos músicas**, con los gráficos de Remotion (sección F) salvo que pida el motor solo
   (y la entrada con IA si `INTRO_S > 0`; necesita `higgsfield/v_hook_alejar.mp4` y
   `cuadro_hook.jpg`, con OK porque gasta créditos):
   ```bash
   cd "$T" && for M in A B; do MUSICA=$M ~/.local/share/demucs-venv/bin/python heras.py; done
   ~/.local/share/demucs-venv/bin/python intro.py salida/heras-prueba-A.mp4 salida/final-A.mp4
   ```
   La B tarda segundos si la imagen es la misma (10/10/26): el render entero deja `salida/<nombre>-<M>.huella` y si
   otra música da la misma huella se copia el video y se cambia solo el audio (dice "misma imagen que..."; probado:
   2662 cuadros iguales a un render entero, 56 s → 6 s). Si la música cambia la imagen (p. ej. `SIN_MUSICA_DEBAJO`
   distinto) se renderiza entero solo. `RENDER_TODO=1` lo fuerza. El render entero espera lugar en el turnero
   (`analizar-edicion/kit/turno.sh`); `SIN_TURNO=1` lo saltea.
   **Antes de entregar, `cortes.py` sobre el video final** (sección G3): con algún ❌ no se entrega.
   Entregar en Descargas con copia liviana para el celular si pesa más de 30 MB (memoria `videos-al-celular-copia-liviana`).

### B. Llevarlo a Premiere editable (leer `referencia/premiere.md` antes)
8. **Capas y audio base:**
   ```bash
   cd "$T" && ~/.local/share/demucs-venv/bin/python capas_premiere.py "$T"/premiere
   ~/.local/share/demucs-venv/bin/python stems_premiere.py "$T"/premiere/media
   ```
9. **En Premiere** (`verify_premiere_connection` primero): importar `premiere/proyecto.xml` (herramienta
   `import_fcp_xml`), agregar `pista_voz.wav` en A1, `pista_musica_A.wav` en A2 y `pista_musica_B.wav` en A3
   **silenciada**. Guardar. Esa es la secuencia "premium" (referencia para comparar).
10. **Piezas editables:**
   ```bash
   cd "$T" && ~/.local/share/demucs-venv/bin/python editable_premiere.py "$T"/premiere_editable
   ~/.local/share/demucs-venv/bin/python efectos_premiere.py "$T"/premiere_editable
   ~/.local/share/demucs-venv/bin/python tandas_jsx.py "$T"/premiere_editable "<Nombre> - editable" "$T"/premiere_editable/tandas
   ```
   `plan.json` dice cuántas pistas de video hacen falta (`pistas` + 1 para subtítulos); `efectos.json`, las de audio.
11. **Armar la secuencia editable:** `duplicate_sequence` de la premium con el nombre "<Nombre> - editable",
    `set_active_sequence`, volver a silenciar A3 (`setMute(1)`: la copia no lo trae). Correr cada .jsx con
    `execute_extendscript` → `{"script": "(function(){$.evalFile('<ruta>'); return __res;})()"}` en este orden:
    `0_preparar` → agregar pistas de video (`add_track`, video, above) → `1_png_*` → `2_clips_*` → `3_subs_*` →
    agregar pistas de audio y **devolver voz y músicas a A1-A3** (se agregan arriba) → `4_efectos_*`. Guardar cada 2
    o 3 tandas.
12. **Vista previa fluida:** ajustes de la secuencia a ProRes Proxy 540x960, previsualizaciones al disco que tenga
    lugar y `renderAll()` (recetas en `referencia/premiere.md`). Esperar a que la carpeta deje de crecer.

### C. Tanda de varios videos en un mismo proyecto (29/09/26, 10 anuncios del cliente)
Una secuencia por video en el mismo proyecto; nunca todo en una sola línea de tiempo (~200 clips por video en una Mac
1. **Carpeta por video** (paso 2) con el crudo enlazado (`ln -s`, no copia) y su `palabras/crudo.json`.
2. **Specs en paralelo:** un agente `trabajador` (`subagent_type: trabajador`; solo terminal y archivos) cada dos videos, con el paso 5 (tartamudeos) en el brief y las decisiones ya tomadas (cámara, `INTRO_S`, nombres,
   letra mínima, no calcar el ejemplo). Revisar cada `salida/revision.jpg` y mostrar en el chat una tabla de una línea
   por video + lo que hay que confirmar (nombres, frases sacadas, datos dudosos) con `AskUserQuestion`.
   Antes de fabricar, la muestra del paso 6b del primer video (03/10/26): lo que esté mal se arregla en el spec antes
   de que se repita en todos (el 29/09 los 10 salieron con la misma música por copiar el spec de ejemplo).
3. **Fabricar** (por video, ~3,5 min; en serie, no en paralelo con la Mac apretada):
   `bash preparar_premiere.sh "$T" "V03 " "03 - Nombre"` → `EDITABLE=1` en capas (solo V1 hablante + los .mov que
   siguen siendo video), `PREFIJO` (PNG, efectos y bins únicos: `colocar_jsx` busca los PNG por nombre en todo el
   proyecto) y `BASE_PISTA` desde `capas.json`. Los tics de cada contador van en un solo clip (eran 69 de 123 efectos).
4. **Armar** (por video, ~1,5 min en un proyecto nuevo): `python3 premiere_lote.py "$T" "03 - Nombre" "V03 "` importa el
   XML, agrega todas las pistas antes del audio, pone voz/A/B (B silenciada), corre las tandas y deja la vista previa en
   ProRes Proxy. Retoma solo (`lote_estado.json`). Un solo armado a la vez: dos en paralelo se pisan la secuencia activa.
5. **Verificar:** `contar_premiere.py "$T" "03 - Nombre"` (que no falte nada) y `comparar_premiere.py "$T" "03 - Nombre"` saca de Premiere los mismos segundos que `salida/cuadro_*` y
   arma `premiere_editable/comparacion.jpg`. Para no mirar todo, medir la diferencia normalizada por cuadro y ver solo
   los peores (lo normal es medio cuadro de desfase en un contador o un gesto).
6. **Vista previa** para que revise: `previsualizar_premiere.py --todas`. **Exportar** cuando diga:
   `exportar_premiere.py "<destino>" --todas` (exporta dentro de Premiere con `exportAsMediaDirect`, ~35 s por minuto
   de video; el `export_sequence` del conector usa Media Encoder y en esta Mac no llegó a abrir).
   Cortes (G3): `cortes.py` solo audio en cada carpeta antes de fabricar, y sobre cada MP4 exportado antes de mandarlo.

**Rearmar** (cambió el spec): archivos con nombre nuevo, nunca la misma ruta (ver `referencia/premiere.md`, "Rearmar
una tanda"); después `contar_premiere.py` y `comparar_premiere.py` de todas.

### D. Aprender de cada corrección (29/09/26, método de chengfeng-videocut)
La skill anota lo que Leandro corrige y, cuando la misma corrección aparece **3 veces**, propone convertirla en regla.
Registro: `aprendizaje/correcciones.jsonl` (una línea por corrección). Propuestas: `aprendizaje/reglas_propuestas.md`.
1. **Cuando corrige algo en el chat**, anotarlo en el momento, reusando el tipo si ya existe (`resumen` los lista):
   ```bash
   python3 ~/.claude/skills/edicion-heras/scripts/aprender.py chat "frase_restaurada" "volver a poner X" "el cliente" "05 - Freelancer embudo"
   ```
2. **Antes de exportar una tanda** (él ya la revisó en Premiere), leer lo que cambió: duración, posición, tamaño o
   apagado de cada gráfico y subtítulo, huecos en la cámara, volumen de voz, música y efectos, efectos borrados.
   Solo lee Premiere. `SECO=1` adelante muestra sin anotar.
   ```bash
   python3 aprender.py premiere "$T/01-..." "01 - Nombre" "$T/02-..." "02 - Nombre"
   ```
3. **`python3 aprender.py resumen`**: si algo marca "PROPONER REGLA", mostrarlo en el chat en una línea con los casos y
   esperar su OK. Con el OK, pasarlo a "Preferencias acordadas" de este archivo y agregar `"ya_es_regla": true` a esas
   líneas del registro.
- **Límite:** Premiere 2026 no deja leer el texto de los títulos (llega como un carácter). Los cambios de texto
  (nombres mal escritos, palabras) se anotan por chat.
- Probado el 29/09 con los 10 del cliente: 0 diferencias (no había retocado nada) y 6 de 6 cambios simulados detectados.

### F. Gráficos con Remotion (videos nuevos, decidido el 29/09/26)
Mismo diseño que el motor (posiciones, tamaños, vidrio, fuentes); cambia el movimiento: píldoras con resorte, tilde y
X que se dibujan, contadores tipo odómetro, títulos que caen, íconos que caen y flotan, piezas que ruedan cuando una
reemplaza a otra en el mismo lugar. Remotion hace títulos (Anton / Instrument Serif), píldoras, contadores, imágenes,
flecha del CTA y palabras gigantes sin frase chica; el motor sigue con lista, duelo, calendario, línea, grilla,
regalo, flash, fotos y clips de IA (`remotion_datos.cubierto`).
```bash
cd "$T" && REMOTION=1 MUSICA=A ~/.local/share/demucs-venv/bin/python heras.py     # salida/heras-base-A.mp4
~/.local/share/demucs-venv/bin/python graficos_remotion.py --musica A              # salida/heras-remotion-A.mp4
```
- Los datos quedan en `remotion_datos/graficos.json`; se pueden retocar y volver a correr con `--solo-render`.
- Disco (30/09/26): cada `remotion render`/`still` sobre `src/index.ts` copia `public/` entero a `$TMPDIR` y si se
  corta no lo borra; ese día 74 copias de 419 MB llenaron la Mac. `graficos_remotion.py` ya arma el bundle una vez
  (`remotion_datos/bundle`), renderiza desde ahí y lo borra al terminar. Cualquier script suelto (cuadros, pruebas)
  hace lo mismo: `npx remotion bundle --out-dir <dir> --public-dir=<pub>` y después `render <dir> Graficos ...`.
- Para Premiere: `--premiere` deja `salida/graficos-remotion.mov` (ProRes 4444 con transparencia). Va en una pista
  arriba de todo, con las pistas de gráficos nativos apagadas debajo (el ojo), para editar texto si hace falta.
  **La primera vez, probar un solo clip:** Premiere leyó como premultiplicado el alfa de los .mov qtrle y el ProRes
  de Remotion no se probó en esta Mac. Todavía no está automatizado en `premiere_lote.py`.
- Tiempos en esta Mac (06 del cliente, 49,7 s): base 2 min 40 s, gráficos y armado 1 min 30 s.
- Para cambiar animaciones: `remotion/src/Graficos.tsx` (leer antes la skill oficial `remotion-markup`). Aprendido:
  `overflow: hidden` en vez de `clip-path` (no recorta en el render), `damping` de 12 o más en escalas, sin Tailwind.
- Las skills oficiales se actualizan solas con `npx skills add remotion-dev/skills -g -a claude-code --copy -y -s <nombre>`;
  nunca `npx skills update -g -y` (actualiza todas las skills globales).
- Fuentes (30/09/26): `package.json` lleva `"sideEffects": ["*.css", "./src/fuentes.ts"]`; con solo `*.css` rspack
  descarta `import "./fuentes"` y la fuente que no esté instalada en la Mac sale en Times. Chequeo: `--log=verbose`
  tiene que mostrar un "Loading font" por cada `loadFont`.

### H. Animaciones premium (30/09/26: "me encantó") y escena en capas (B2 aprobada el 02/10/26)
`graficos_remotion.py --premium` (o `"premium": true` en `graficos.json`): mismo ritmo para todo (entrada 12 cuadros,
salida 7, escalonado 3), desenfoque de movimiento (`CameraMotionBlur`, 5 muestras), brillo detrás de cifras, títulos e
íconos, viñeta y grano. Probado en los primeros 15 s del 06 (`Prueba tiempos de corte.../premium/`): render 1 min.
- **Brillo sutil** (0,24): con 0,45 tiraba a neón, que él descartó para este look.
- **Contraluz con la máscara:** solo en planos de cara y muy suave (13 %): al 30 % se veía como contorno de figurita y en
  el recuadro iluminaba el borde del cuadro.
- **Viñeta y grano:** Heras no usa ninguno. Lado a lado (A contra A2) casi no se nota; la B2 aprobada los lleva. Se
  apagan con `"vineta": false` / `"grano": false` en `graficos.json` o `capas.py video --sin-vineta --sin-grano`.

**Escena en capas** (`scripts/capas_fuente.py`, `capas.py`, `instancias.swift`, `silueta.swift`; la opción `capa` del
Remotion de la skill). En vez de pegar los gráficos sobre el video, arma cada cuadro: cuarto sin la persona → palabra
gigante → persona con micrófono → recuadro → gráficos → subtítulo → grano, con una sola cámara. **Solo en el plano
abierto** (cara con palabra gigante): el plano se abre (persona a 1,124 en vez de 1,33, ojos en y 793) y la palabra
queda detrás de la cabeza (la coronilla tapa ~30 % de las letras, tope y ≥ 292); empuje 3,5 %/s con paralaje (cuarto
35 %, palabra 60 %), foco al hablante y la luz de la palabra apenas sobre el pelo. Cara y recuadro quedan iguales a la
premium (el recuadro empuja 0,5 %/s); paso cara ↔ recuadro con resorte (200/24) y desenfoque de movimiento.
Prueba: primeros 15 s del 06 en `~/Downloads/Prueba escena en capas - anuncio 06 2026-09-30/` (LEEME; A, A2, B, B2).
Veredicto 02/10/26: B2 "a mí también se ve mejor".
```bash
cd "$T"    # con heras.py, spec.py, remotion_datos.py y graficos_remotion.py (sección A); FLUIDO=1 si el spec lo pide
P=~/.local/share/demucs-venv/bin/python; S=~/.claude/skills/edicion-heras/scripts
$P capas_fuente.py [segundos]                       # capas/fuente + capas/linea.json (sin segundos: entero)
swiftc -O "$S"/silueta.swift -o capas/silueta && capas/silueta capas/fuente capas/mascaras
swiftc -O "$S"/instancias.swift -o capas/instancias && capas/instancias capas/fuente/0000.png capas/inst_0000
$P graficos_remotion.py --solo-datos --premium      # remotion_datos/graficos.json
$P capas.py datos                                   # palabra detrás de la cabeza -> capas/b_*.json
$P capas.py remotion                                # capas detras / frente / grano + vineta.png (un solo bundle)
$P capas.py video --cuadros 0.6,7.0                 # cuadros en capas/cuadro_*.jpg; sin --cuadros: salida/capas-A.mp4
rm -rf tmp/hoja_capas && mkdir -p tmp/hoja_capas && cp capas/cuadro_*.jpg tmp/hoja_capas/ && \
  python3 ~/.claude/skills/edicion-gael/scripts/hoja.py tmp/hoja_capas salida/capas_hoja.jpg 360 4   # mirar esta hoja, no los cuadros sueltos
```
- **Descartado: la cabeza saliendo del recuadro** (la B, 30/09): para sacarla había que bajar el borde de arriba 140 px,
  el recuadro visible quedaba en 620 y la cabeza que sobresalía flotaba sobre su propio video desenfocado: "se ve
  transparente", "demasiado chico". No volver a proponerlo.
- **Micrófono:** la silueta de Vision (`VNGeneratePersonSegmentationRequest`) lo deja gris, a medias.
  `instancias.swift` (`VNGenerateForegroundInstanceMaskRequest`) da persona + micrófono + brazo sólidos; con cámara en
  trípode alcanza un cuadro (se usa de y 1150 para abajo).
- **"Contorno de figurita" contra la palabra blanca:** el borde a medias del pelo dejaba pasar el blanco. Alfa firme
  (0,2-0,85 con suavizado) y luz de la palabra 0,45 con borde ancho. El halo de la premium va a la mitad en el plano
  abierto (el cuarto está más oscuro) y no se cuela sobre el micrófono.
- **Encuadre calibrado con el cliente** (`E_SRC` = ojos del crudo girado en 530,617; `AB_S`): en otro crudo medirlo sobre
  una máscara antes de renderizar y mostrar cuadros del plano abierto.
- **06 entero (02/10/26):** `~/Claude-bases/Prueba escena en capas - 06 entero 2026-10-02/` (atajos a `heras.py` y
  `remotion_datos` de la carpeta de la v4; audio de `06 - fluido v4.mp4` con `--audio`). Tiempos en la Mac nueva:
  cuadros 1 min, siluetas 4 min, Remotion 10 min (casi todo la capa de grano; `--capas detras` sola, 40 s), video
  3 min con `--procesos 12`. Lo que hizo falta para el video entero (ya en `capas.py`):
  - **Empuje del recuadro con tope:** 0,5 %/s lineal en un recuadro de 14 s da 7 % y las píldoras salen de la zona
    segura; ahora se frena suave hacia 4 % (`TOPE_PANEL`, tanh). Medido: máximo 3,8 %.
  - **Palabra que cae tarde** ("14 DÍAS": plano en 21,38, palabra en 21,80): con el plano abierto desde el arranque el
    subtítulo quedaba sobre el mentón. Ahora sigue en cara hasta que cae la palabra y corta al abierto.
  - **Gráficos del motor** (en el 06, solo el cohete de IA): `capas_fuente.py` guarda los eventos y `capas.py` los
    dibuja con `Hh.DIBUJAR` en una capa que acompaña el empuje. Las gigantes con frase chica todavía no (lo avisa).
    Las gigantes fuera del plano abierto van con `detras: false` a la capa de adelante.
- **Antes de mostrar:** cuadros de cada plano abierto y de sus transiciones (`--cuadros`, mirados en la hoja de arriba), la zona segura de
  la capa de adelante con el empuje, -14 LUFS y la duración contra la v4.

### G2. Uniones parejas (01/10/26, después de "los cortes no están tan fluidos" en el 07 del cliente)
`UNIONES_PAREJAS = True` en el spec (ya está en `spec_ejemplo_agencia.py`). Medido: el 06 aprobado tiene las uniones en
~0,12 s y ninguna pausa de 350 ms o más; el 07 tenía 10 uniones de 0,34-0,43 s porque `PAUSA_FIN_FRASE` se sumaba al
silencio que ya traía el corte y Groq marca el arranque de la palabra adentro del silencio anterior (la pieza nueva
arrancaba con silencio). `parejar_uniones()` mide el silencio real a cada lado de cada unión y lo recorta a 0,16 s
dentro de la frase, `PAUSA_FIN_FRASE` + 0,06 al cerrar una idea con música debajo y `PAUSA_REMATE` antes del remate, sin
tocar la palabra (80 ms de cola, 50 ms antes del ataque). Con eso el 07 pasó de 5,7 a 0 pausas de 350-600 ms por
minuto (mediana de unión 180 → 130 ms) y el 06 quedó prácticamente igual (115 → 100 ms). `uniones.py` en 0.

### G. Fluidez y música (aprobado el 30/09/26, va por defecto en el spec de ejemplo)
Pedido de Leandro al ver la tanda del cliente: "no se ve fluido cómo habla" y "la música está fuerte". Medido en los 10:
ninguna pausa de 350 ms o más (todo pegado, también antes del remate) y música solo 7-10 dB debajo de la voz, fija.
Opciones del spec (apagadas por defecto):
```python
COLA_LIBRE = True          # la ultima pieza de cada bloque sigue hasta el final real de la cola (09: "venden" se oia "ven")
PAUSA_FIN_FRASE = 0.38     # aire despues de . ? ! (silencio del propio crudo, sin pisar la palabra siguiente)
PAUSA_FIN_COMA = 0.12      # aire despues de , ; :
ZOOM_POR_FRASE = True      # en cara, el zoom cambia al empezar una frase, no en cada pieza
MUSICA_EXTRA_DB = 3        # la musica 3 dB mas abajo que debajo_db
MUSICA_DUCKING_DB = 5      # baja 5 dB mientras el habla y vuelve en las pausas (ataque 20 ms, suelta 380 ms)
MUSICA_EQ_MEDIOS_DB = -3   # recorte de medios (2,5 kHz) en la musica
```
En el 06: 49,7 → 52,4 s, pausas de 350 ms o más de 0 a 3, música mientras habla de 7,4 a 15,2 dB debajo de la voz
(`tmp/musica_bus.wav` queda para medir). Le gustó más ("está mejor") pero oyó "im-implementar": la primera versión
de `COLA_LIBRE` estiraba la cola hasta el arranque de la toma repetida que venía después en el crudo. Arreglado: la
cola se frena en el primer valle y nunca pasa lo que vuelve a sonar.

**Criterio de pausas (v3, 30/09/26, después de "ahora se pasa, se queda muy callado en partes"):** nada de pausa pareja.
Referencia medida en 38 reels de Heras, por minuto de habla: ~26 pausas de 80-200 ms, ~7 de 200-350 y ~3 de 350-600.
- Hook sin música (`SIN_PAUSA` con sus bloques): sin aire extra; sin música, la pausa es un hueco.
- Cierre de idea normal: `PAUSA_FIN_FRASE = 0.24`. Comas: nada.
- **Nunca pausa de voz donde la música está cortada** (v4, 30/09: "cuando dice 10 negocios se queda medio callado"):
  el motor detecta solo los bloques que terminan sin música debajo (hook, silencio antes del remate, final) y no les
  agrega aire (`SIN_MUSICA_DEBAJO`, rearma una vez). El silencio del remate lo hace la música, no la voz.
- `PAUSA_REMATE` / `PAUSA_ANTES_DEL_REMATE` quedan para remates con música debajo; si no la hay, gana la regla anterior.
- Música: `MUSICA_EXTRA_DB = 2`, `MUSICA_DUCKING_DB = 4`, `MUSICA_EQ_MEDIOS_DB = -3` → 13,5 dB debajo de la voz
  mientras habla (Heras 9,5, el exportado 7,4). Medir con `tmp/musica_bus.wav` contra `tmp/voz.wav`.
- **Antes de mostrar, medir:** perfil de pausas contra Heras, música contra voz, `uniones.py` y `tartamudeos.py`.
  Ojo: si el spec cambia sin cambiar de tamaño en el mismo segundo, Python usa el `.pyc` viejo: borrar `__pycache__`.

**Trabas en las uniones: `uniones.py` (obligatorio antes de mostrar un corte).** Whisper no las oye (limpia las
repeticiones), así que se buscan en el audio del crudo: pieza que termina en pleno sonido después de un silencio (se
coló el arranque de otra toma) o que empieza en pleno sonido y recién después de un silencio arranca lo que va.
```bash
~/.local/share/demucs-venv/bin/python uniones.py "$T"      # 0 = limpio; cada hallazgo trae el segundo del video
```
Validado con el caso de "implementar" (lo encuentra) y corrido en los 10 del cliente: 2 en el 08 (s 30 y 42).

### E. Corte apretado (opcional; en la práctica prefirió más aire, no usar salvo que lo pida)
`PAUSA_COMPRIMIR = True` y `PAUSA_UNIONES = True` en el spec dejan cada pausa (y el aire de cada unión) en 50 ms: 30
después de la cola y 20 antes de la palabra siguiente, medidas 11 dB bajo la mediana de la voz (regla del prompt de
Kaisar). En el 06 bajó de 49,7 a 46,1 s, sin palabras perdidas según `tartamudeos.py`. Por defecto está apagado; se
prende solo si él lo aprueba. Los márgenes normales (`PRE`/`POST` 0,05/0,09 más el ensanche de 20 ms) ya coinciden
con los medidos por un editor ruso contra su edición a mano (60 ms antes, 120 después).

### G3. Cortes (obligatorio, 08/10/26)
Regla de Leandro: **"los cortes tienen que ser perfectos; si queda mal, no lo pongas"**. `cortes.py` pasa todos los
cortes de voz por `~/Claude-bases/kit-cortes/chequear_cortes.py` (de su `LEEME.md`, solo la parte que haga falta, con grep -n) con la mejor combinación:
piezas exactas (`tmp/piezas.json`, lo deja `heras.py`), voz (`tmp/voz.wav`), palabras (`tmp/palabras_salida.json`) y
el crudo de cada pieza como fuente (lo único que ve una palabra comida sin silencio).
```bash
cd "$T" && P=~/.local/share/demucs-venv/bin/python
$P cortes.py                          # solo audio, después de --solo-audio      -> salida/cortes_control_audio/
$P cortes.py salida/final-A.mp4       # el video que se entrega (mide solo la entrada de intro.py) -> salida/cortes_control/
```
- **Sale con código 1 si hay algún ❌: no se entrega.** Arreglo: mover el borde del bloque al silencio real (`ini`/`fin`
  o `saltar` en el spec), usar otra toma o sacar esa parte. Volver a correr hasta 0 ❌. Nunca entregar con un ❌.
- 🟡 (chasquido, unión larga, palabra dudosa sin fuente): escuchar el corte y mirar su `audio_N.jpg`; decidir y anotarlo.
- **Las hojas `pares_N.jpg` se miran siempre** (Read, 20 pares por hoja): salto de cara, mano cortada o foto que tapa los
  decide el ojo, no la herramienta.
- No ve tono ni manos. Sin `--texto` no hay Whisper (el motor siempre lo deja; un spec viejo sin `palabras_salida.json`
  necesita el motor nuevo).

## Common Pitfalls & Error Handling
- **Si** oye una traba ("im-implementar") y la transcripción no la muestra → Whisper limpia las repeticiones: correr
  `uniones.py` (busca en el audio del crudo lo que se cuela en el borde de cada pieza). No descartar un hallazgo de
  energía porque el texto "se lee bien".
- **Si** alargar la cola de un bloque mete el arranque de otra toma → la cola se frena en el primer valle, no pasa de
  120 ms y nunca pasa lo que vuelve a sonar después de un silencio (así quedó `cola_y_pausa`).
- **Si** "se queda callado" en partes → pausa de voz donde no hay música debajo o pausa pareja en todas las frases.
  Medir silencios reales de la voz (< -45 dB) y la música debajo de cada uno (`tmp/musica_bus.wav`).
- **Si** un cambio del spec no cambia el resultado → Python usa el `.pyc` viejo cuando el archivo cambia sin cambiar
  de tamaño en el mismo segundo: `rm -rf __pycache__` (o `PYTHONDONTWRITEBYTECODE=1`) antes de renderizar.
- **Si** un bucle de zsh pasa valores vacíos (`set -- $cfg`) → zsh no separa palabras de variables sin comillas; el
  render falla en silencio y se miden archivos viejos. Pasar cada valor explícito y no tapar la salida con `>/dev/null`
  sin revisar el código de salida.
- **Si** `add_text_overlay` o `setValue` en el texto dejan el gráfico en blanco → es Premiere 2026: usar
  `mogrt.py` + `importMGT` (nunca escribir el texto por script).
- **Si** una plantilla propia no aparece o cae en 0 s → se le cambió el cuadro 1920x1080; dejarlo como el Basic Title.
- **Si** el .mogrt pisó gráficos de al lado → `importMGT` pisa 4,9 s: pistas vacías, orden de tiempo, `clip.end`.
- **Si** el usuario ve subtítulos monoespaciados abajo → alguien usó `create_caption_track`; esa pista no se borra
  por script: pedirle clic derecho en la pista "Subtítulo" > Eliminar pista (u ocultarla con el ojo).
- **Si** `ExtendScript execution timed out after 45000ms` o `bridge_unavailable` → no reintentar a ciegas: leer
  `/tmp/premiere-mcp-bridge/response-*.json`; bajar el tamaño de tanda; pedir que cierre Chrome.
- **Si** "suenan muy fuerte" → revisar primero `isMuted()` de A3 (la copia no trae el silencio) y después los
  efectos (`AJUSTE_EFECTOS`).
- **Si** la vista previa se traba con la barra verde → códec de previsualización pesado contra un disco lento
  (ProRes Proxy 540x960) o la Mac sin memoria (reiniciar y abrir solo Premiere).
- **Si** los renglones de una tarjeta quedan muy separados → `mLeading` se suma al automático: 0,16 x tamaño.
- **Si** Groq oye otra palabra ("Espera" por "Pero") → el texto del BLOQUE manda; las palabras solo dan tiempos.
- **Si** los archivos van al Kingston (exFAT por USB, 41 MB/s) → escribir es lento: esperar con un Monitor, no
  con sleeps; las plantillas `liviano=True` pesan 20 KB.
- **Si** por stdio `execute_extendscript` devuelve el texto suelto (no `{"result": ...}`) → `texto()` de
  `premiere_lote.py` acepta los dos; un id con comillas pegadas da "Sequence not found" en `add_track`.
- **Si** una píldora de color (verde "Activos", roja) sale translúcida en Premiere → `editable_premiere.py` viejo: la
  tarjeta tiene que llevar `tinte=p["fondo"]`.
- **Si** hay que sacar archivos del proyecto → `create_bin` + `move_items_to_bin` + `delete_bin` (borrar ítem
  suelto no funciona). Copiar el .prproj antes.

## Verification
- La muestra de 10 s (paso 6b) tuvo su OK antes del render entero.
- `cortes.py` sobre el video final: 0 ❌, cada 🟡 escuchado y las hojas de pares miradas.
- `uniones.py` da 0 y `tartamudeos.py` da 0 tropiezos (el "Gracias" o "Subtitulado por..." del final es invento de Whisper).
- Ningún silencio de voz de más de ~200 ms sin música debajo; música 12-15 dB bajo la voz mientras habla.
- Cuadros exportados con `export_frame` de la editable y la premium en los mismos segundos (uno por sección):
  mismas posiciones, textos y colores; subtítulos Poppins en el mismo lugar.
- Conteo por pista con ExtendScript: clips de video = cámara + .mov que quedan + `plan.json` + subtítulos;
  efectos = `efectos.json`; A3 silenciada.
- Nada fuera de y 270-1248, x 65-1015.
- La voz se entiende sobre los whoosh (medir: el efecto más fuerte ≥ 8 dB debajo del promedio de la voz).
- El usuario reproduce en Premiere sin trabas y la barra de render está verde.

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
