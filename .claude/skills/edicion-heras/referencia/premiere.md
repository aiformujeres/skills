# Premiere Pro por el conector MCP: lo que funciona y lo que no

Probado el 28-29/09/26 con Premiere Pro 2026 (26.5.1) en una Mac de 8 GB, conector `adobe-premiere-pro-mcp` 1.2.8
(comunidad, no de Adobe) con el panel CEP "MCP Bridge".

## Conexión

- Herramientas: `mcp__premiere-pro__verify_premiere_connection`, `search_tools`, `get_tool_schema`, `invoke_tool`,
  `list_sequences`. El resto del catálogo (283) se llama con `invoke_tool`. Si la sesión no las carga:
  `python3 scripts/ppro.py invoke <herramienta> '<json>'`.
- `verify_premiere_connection` con `launchIfNeeded: false` antes de todo. Si dice `bridge_unavailable`: el usuario
  abre Ventana > Extensiones > MCP Bridge y toca **Start Bridge** hasta ver "Bridge: Connected". Después de reiniciar
  Premiere hay que volver a abrirlo.
- Si una llamada se corta ("timed out after 45000ms" o `bridge_unavailable`) Premiere puede seguir trabajando:
  mirar `/tmp/premiere-mcp-bridge/response-*.json` y `bridge-heartbeat.json` antes de reintentar. Muchas veces la
  tanda terminó bien.

## Recetas de ExtendScript (con `invoke_tool` → `execute_extendscript`)

- El código va como `{"script": "(function(){ ...; return x; })()"}`. Sin `return` devuelve "undefined".
- **Tandas largas:** escribir el .jsx en un archivo (solo ASCII, acentos como `í`) que empiece con
  `__res=(function(){...})()` y llamarlo con `(function(){$.evalFile('<ruta>'); return __res;})()`.
  `scripts/tandas_jsx.py` los arma. De a 5 clips con títulos, 8 subtítulos, 10 PNG, 24 efectos de audio.
- Guardar entre tandas: `app.project.save()` o la herramienta `save_project`.
- Poner siempre la guarda `if(app.project.activeSequence.name!='<secuencia>') return ...`: el usuario puede
  cambiar de secuencia mientras se trabaja.
- Pistas: `seq.videoTracks.numTracks` (no `numItems`). Clips: `track.clips.numItems`, `clip.start.seconds`,
  `clip.end = time` recorta, `clip.remove(false,false)` saca sin correr lo demás, `clip.disabled = true` apaga.
- Colocar un archivo del proyecto: `track.overwriteClip(projectItem, time.ticks)` (video o audio).
- Motion de un clip: `clip.components[1].properties[0].setValue([x/1080, y/1920], 1)` (posición normalizada),
  `properties[1]` escala. Opacidad: `components[0].properties[0]`; keyframes con `setTimeVarying(true)`,
  `addKey(t)`, `setValueAtKey(t, v, 1)` y el tiempo es de la fuente: `clip.inPoint.seconds + (t - clip.start)`.
- Silenciar pista de audio: `seq.audioTracks[i].setMute(1)`, leer con `isMuted()`.
- Ajustes de secuencia: `st = seq.getSettings(); st.previewCodec = 'apco'; st.previewFrameWidth = 540;
  st.previewFrameHeight = 960; seq.setSettings(st)`.
- Discos de previsualización: `app.setScratchDiskPath(ruta, ScratchDiskType.FirstVideoPreviewFolder)` (y Audio).
- Renderizar la vista previa: `app.enableQE(); qe.project.getActiveSequence().renderAll()` (bloquea el puente
  mientras dura; esperar a que la carpeta de previsualizaciones deje de crecer). Borrar previsualizaciones:
  `qe.project.getActiveSequence().deletePreviewFiles('0', String(seq.end))`.

## Texto nativo (títulos y subtítulos)

- En Premiere 2026 **no se puede escribir el texto de un gráfico por script**: `add_text_overlay` y `setValue` en
  "Texto de origen" (texto suelto o JSON) lo dejan en blanco.
- Lo que anda: `scripts/premiere_mogrt/mogrt.py` arma un .mogrt desde `Basic Title.mogrt` de Premiere con texto,
  fuente (nombre PostScript), tamaño, color, tracking, sombra o brillo e interlineado adentro. El "Texto de origen"
  es un bloque binario: 8 bytes con el largo + JSON en UTF-16LE (`mTextParam.mStyleSheet.mFontName`, `mFontSize`,
  `mText`, `mShadow*`, `mLeading`...).
- Importar con `seq.importMGT(ruta, time.ticks, pista, 0)` por ExtendScript (el `import_mogrt` del conector falla
  callado con plantillas propias: devuelve clipId 00000000). **Pisa** lo que haya en la pista y dura 4,9 s: usar
  pistas vacías, colocar en orden de tiempo y cortar con `clip.end`.
- Después de importar: `components[3]` es el Texto. `properties[3]` escala: ponerla en 100 (Premiere la baja a
  56,25 porque la plantilla es 1920x1080). `properties[2]` posición `[x/1080, y/1920]` con y = **línea de base** y
  x = centro. Con PIL: línea de base = centro de texto_img + (asc - desc) / 2.
- **No cambiar el cuadro 1920x1080 de la plantilla**: si se cambia, Premiere no la dibuja y la pone en 0 s.
- `\r` es salto de renglón. `mLeading` se **suma** al interlineado automático (~1,2 x tamaño): para 1,36 x tamaño,
  `mLeading = 0,16 x tamaño`.
- `liviano=True` saca miniaturas y versiones por idioma: 20 KB en vez de 390 KB (importa igual).
- `importMGT` no deja ítem en el panel de proyecto.

## Subtítulos

- **No usar la pista de subtítulos de Premiere** (`create_caption_track`): sale en letra monoespaciada abajo, bajo
  la interfaz de Meta; el estilo no se toca por script y la pista tampoco se borra por script (ni DOM ni QE). Le
  pedí al usuario que pusiera el estilo y la respuesta fue "los subtítulos los seguís haciendo mal".
- Hacerlos como títulos nativos, uno por frase: `subtitulos_nativos()` en `editable_premiere.py`.

## Proyecto y archivos

- Importar pocos archivos por vez: Premiere se cerró (EXC_BAD_ACCESS en el escaneo de Content Credentials) después
  de ~280 archivos seguidos con la Mac en 5 GB de swap.
- Sacar archivos del proyecto: `delete_project_item` dice "deleted" pero no borra footage y
  `delete_multiple_project_items` falla. Lo que anda: `create_bin` → `move_items_to_bin` con
  `{"binId", "projectItemIds"}` → `delete_bin`.
- Qué archivos usa una secuencia: `get_sequence_structure` no da rutas. Descomprimir el .prproj (gzip) y seguir las
  referencias de cada `VideoClipTrackItem` / `AudioClipTrackItem` hasta `ActualMediaFilePath`.
- `get_unused_media` devuelve todos los ítems, no los sin usar.
- Antes de borrar: copiar el .prproj (`cp -p Claude.prproj "Claude - antes de borrar.prproj"`).

## Secuencias y pistas

- `duplicate_sequence` **no copia el silencio de las pistas**: en la copia sonaban las dos músicas a la vez.
  Repetir `setMute` y comparar con `isMuted()` en las dos.
- `add_track` de video con `position: "above"` agrega arriba (bien). **De audio agrega arriba de A1** y corre la voz:
  después reacomodar con `overwriteClip(clip.projectItem, clip.start.ticks)` en la pista que corresponde.
- El audio del XML de Final Cut 7 no entra (Premiere crea una pista vacía): voz, música y efectos se agregan con
  `import_media` + `add_to_timeline` o `overwriteClip`.
- Capas .mov con alfa: Premiere lee el qtrle como premultiplicado; multiplicar el color por el alfa al exportar
  (`premult()` en `capas_premiere.py`). El vidrio que desenfoca el fondo no sirve en capas sueltas: tarjeta
  translúcida `(30, 32, 40, 150)` con borde fino.

## Reproducción fluida

- La secuencia que viene del XML renderiza en QuickTime Animation 1080x1920 (607 Mbps). Si las
  previsualizaciones van a un disco externo lento (el Kingston lee 41 MB/s) se ve todo trabado. Antes de renderizar:
  ProRes Proxy (`apco`) a 540x960, 13 Mbps.
- Con la Mac en 7 de 8 GB de swap se traba igual aunque esté renderizado: reiniciar la Mac y abrir solo Premiere.
- La resolución de reproducción (1/2, 1/4) no se cambia por script: la cambia el usuario abajo a la derecha del
  monitor de programa.
- Exportar: poner un limitador en la pista maestra (techo -1 dB) para llegar a -14 LUFS como el render de Python.

## Rearmar una tanda (29/09/26, lo que salió mal)

- **No reusar rutas.** Si se reemplaza un archivo en la misma ruta (hablante.mp4, grafico_NN.mov, pista_*.wav) mientras
  Premiere ya lo tiene visto, sigue leyendo el viejo: duración vieja, cámara corrida, contador viejo, y en la misma
  sesión también en un proyecto nuevo. Reiniciar Premiere + vaciar `~/Library/Application Support/Adobe/Common/Media
  Cache Files` y `Media Cache` (con Premiere cerrado) arregló casi todo; dos archivos siguieron viejos hasta
  `projectItem.changeMediaPath(<copia con otro nombre>, true)`. Al rearmar, escribir los archivos con otro nombre.
  Control: duración de cada ítem (`getOutPoint()`) contra ffprobe del archivo.
- **Repetir una tanda de subtítulos suelta pisa las siguientes** (`importMGT` ocupa 4,9 s hasta que se recorta).
  Repetir desde esa tanda hasta la última, en orden. `scripts/contar_premiere.py` cuenta pista por pista contra el plan
  y dice qué segundos faltan.
- **Memoria:** con 8 GB de swap Premiere quedó colgado 20 min en un `renderAll`. Lo que lo destrabó: cerrar Chrome y
  WhatsApp, forzar la salida de Premiere (el proyecto se guarda después de cada armado), vaciar la caché de medios y
  abrir el `.prproj` con `open -a`. El panel MCP Bridge vuelve solo en ~40 s. Previsualizaciones al Kingston:
  `app.setScratchDiskPath('/Volumes/KINGSTON/Premiere - previsualizaciones', ScratchDiskType.FirstVideoPreviewFolder)`.
- **Fotos a pantalla completa y contadores (29/09):** en la editable los .mov (contadores, grillas, flash) quedan en
  pistas bajas y las piezas arriba, así que una foto `completa` tapaba el contador que en el motor va encima. Con
  `EDITABLE=1`, `capas_premiere.py` reserva V2 para esas fotos (pista vacía en el XML), sube los .mov a V3+ y deja
  `pista_fotos` en `capas.json`; `editable_premiere.py` pone las fotos ahí (`FOTO_PISTA`, lo pasa
  `preparar_premiere.sh`).
- **Rearmar con la cámara ya renderizada:** `cp -Rc premiere_v3/media premiere_v4/media` (clon instantáneo en APFS) y
  `VERSION=_v4`: `capas_premiere.py` saltea lo que ya existe y solo reescribe el XML, con rutas nuevas para Premiere.
  Antes, borrar la secuencia vieja (`app.project.deleteSequence`), porque `premiere_lote.py` no reimporta si ya hay
  una secuencia con ese nombre.
