---
name: edicion-franja
description: "Edita clips en el formato \"franja\" de Manuel Casaubon: lienzo negro vertical, video horizontal en una franja al medio, título arriba y subtítulo abajo. Usar con \"la franja\", \"estilo franja\", \"como Casaubon con barras\". Si dice solo \"como Casaubon\", preguntar: franja o comunicadores."
---

# Franja (Manuel Casaubon)

## Metadata
- **Origen:** 01/10/26. Análisis de 8 reels de Manuel (`~/Claude-bases/Casaubon - analisis edicion 2026-09-30/`, memoria
  `casaubon-analisis-edicion`) y sus medidas de los tutoriales de Tella (memoria `casaubon-taller-img7252`). Se armó a
  mano para el clip 01 del Podcast 28 y se pasó a skill cuando Leandro pidió los clips de ese podcast en este estilo.
- **Stack:** `~/.local/share/demucs-venv/bin/python` (numpy, scipy, opencv, PIL, soundfile) · ffmpeg · `swift`
  (Vision, para la cara) · la skill `clipear-podcast` (cortes).
- **Tiempo:** ~2 min por clip de 60 s en 4K (Mac de Leandro). Los 20 de un podcast, ~40 min.

## Qué hace
1. **Cortes:** `cortes.plan(spec, clip, verificar=True, apretar=True)`. Las piezas ya vienen cortadas en silencio, sin
   fugas ni tropiezos, y las pausas de más de 0,35 s quedan en 0,13. **Entre piezas no se suma pausa** (la primera
   franja sumaba 0,22 s fijos: uniones de 0,25 de mediana y 0,63 de máximo, y Leandro lo sintió cortado).
2. **Voz y video del mismo mapa:** la voz se corta por muestra; cada tramo de video arranca en el cuadro que le toca
   por el tiempo de salida acumulado, con `setpts=PTS-STARTPTS` (sin eso, un tramo arrancaba un cuadro tarde).
3. **Cámara, siguiendo a quien habla** (pedido de Leandro 01/10/26: "cuando habla una persona, la cámara tiene que
   estar mirando a esa persona"). Vision a 10 cps sobre cuadros de 1920 px detecta TODAS las caras y cuánto se abre
   cada boca (`caras_boca.swift`). En cada plano las caras se agrupan en personas; habla la boca que más se mueve
   (desvío en 1,3 s, claro sobre las demás). Cuando cambia quien habla se CORTA a esa persona (no se panea) y el zoom
   vuelve a empezar; cada toma dura al menos 1 s en la salida. Si quien habla no está en cuadro (plano de los
   conductores mientras habla el invitado), se muestran los que están. `_trabajo/NN/camara.txt` dice a quién mira
   en cada tramo. Antes elegía la cara más grande: en el plano abierto del podcast era la del conductor de adelante
   y se veía a los conductores mientras hablaba Manu. Un plano por pieza original, partido donde la fuente cambia de
   cámara. Zoom 65 → 70 % por toma. Se recorta del 4K: en el plano abierto la cara mide ~200 px y alcanza.
4. **Texto:** título fijo (2 líneas, Proxima Nova Semibold 67; si no está, Montserrat SemiBold 62) y subtítulo de
   una línea (EB Garamond 60, trazo y sombra). La línea que arranca un tramo entra justo con el corte; una línea de
   1-2 palabras que dura menos de 0,7 s se junta con la de al lado. **Signos y tildes salen de lo que se oye**: la
   transcripción del episodio viene sin signos en tramos largos ("no tiene importancia porque opino que…") y con
   tuteo ("opinas"); se toma la forma de la transcripción literal de cada pieza ya cortada ("¿Por qué opino…?
   Porque…", "opinás"). `spec["correcciones"]` corrige lo que Whisper entendió mal ("moletillas" → "muletillas",
   "forro del objeto" → "forro del orto": Whisper cambia las malas palabras).
5. **Sonido:** pasa altos 80 Hz, compresión suave; música del catálogo libre (ver "Música"), EQ 1150 Hz −18 dB y
   −3 dB en 2,5 kHz, ducking de 4 dB mientras habla, nivelada a 15,5 LU bajo la voz; entra después de la primera
   frase; volumen final −14 LUFS.

## Primero: ¿el crudo es HDR? (17/10/26)
Antes de cortar, mirar el crudo: `ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer,pix_fmt -of default=nw=1 <crudo>`.
Si `color_transfer` es `arib-std-b67` (HLG del iPhone) o `smpte2084`, es HDR: sin convertir sale lavado y con la piel pálida.
Al decodificar el crudo usar `-hwaccel videotoolbox -hwaccel_output_format videotoolbox_vld` y
`-vf "scale_vt=color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,hwdownload,format=nv12,..."`
(`format=p010le` si el pix_fmt tiene "10"). Con VideoToolbox no endereza solo: si trae `rotation=-90`, sumar `transpose=clock` después del hwdownload. Ejemplo hecho: `edicion-casaubon/scripts/base.py` (busca "crudo HDR"). Avisarle a Leandro que vino en HDR.

## Uso
```bash
PY=~/.local/share/demucs-venv/bin/python
F=~/.claude/skills/edicion-franja/scripts/franja.py
cd "<carpeta de clips>"   # donde está el spec de clipear-podcast
$PY $F spec.json --clip 1 --titulo "CÓMO EXPLICAR UNA IDEA|DE FORMA ORDENADA" --musica <tema> --salida "<carpeta>" --celular
```
- `--musica <tema>` obligatorio (o `--sin-musica`): id del catálogo. `--desde S` fija el arranque; si no, toma el
  tramo más parejo del tema para la duración del clip.
- `--anuncio`: medidas para la zona segura de Reels (las de Manuel son de orgánico y el subtítulo queda tapado).
- `--sin-musica`, `--sin-apretar`, `--celular` (copia 720x1280 a 2 Mbps para mandar con SendUserFile).
- Deja en `<salida>/_trabajo/NN/` los cuadros, las caras, `subtitulos.txt` (tiempos de cada línea) y `cortes/` (control).
- `--solo-cortes` (sin `--titulo`): solo el control de cortes sobre un render ya hecho con el mismo spec.

## Reglas
- **El título:** la pregunta del que mira, con palabras de quien habla ("CÓMO EXPLICAR UNA IDEA / DE FORMA
  ORDENADA"), en mayúsculas, 2 líneas de hasta ~22 letras (el script avisa si no entra). Proponerlo en el chat con
  su porqué antes o al entregar (memoria `titulares-explicar-en-el-chat-antes`).
- **Un silencio que es parte del chiste no se aprieta:** `"apretar": false` en esa pieza del spec (el clip 02 de Manu
  perdía los 2 s de "intento... [silencio]... ¡Bien ahí!").
- **Los cortes salen de `clipear-podcast`**, no se rehacen acá. Si un corte suena mal, se corrige la lista
  (`spec.json`) y se vuelve a renderizar.
- **Música con derechos, prohibida** (Alej, Dana and Alden, FKJ: los temas de Manuel, todavía en `recursos/musica/`).
- Antes de entregar: control de cortes en 0 ❌ (ver "Cortes"), mirar una hoja de 4 cuadros (título, encuadre,
  subtítulo) y medir las pausas de la voz (`_trabajo/NN/voz_comp.wav`): 0 pausas de 350-600 ms por minuto es lo que se siente fluido.

## Cortes
Regla de Leandro (08/10/26): **"los cortes tienen que ser perfectos; si queda mal, no lo pongas"**. Ningún ❌ se entrega.
- Al terminar el render, `franja.py` audita cada unión de tramos (entre piezas y en las pausas apretadas) con
  `~/Claude-bases/kit-cortes/chequear_cortes.py --piezas --voz --texto --fuente` (`LEEME.md` del kit): voz =
  `voz_comp.wav`, fuente = el video original. Con algún ❌ frena: no registra la música ni hace la copia del celular.
- **❌:** `_trabajo/NN/cortes/informe.md` dice el segundo y las palabras. En `spec.json`: mover el borde de esa pieza al
  silencio real, usar otra toma o sacar esa parte (`"apretar": false` si el ❌ cae en una pausa apretada). Volver a
  renderizar hasta 0 ❌.
- **🟡:** escuchar y mirar `cortes/audio_N.jpg`; decidir. **Las hojas `cortes/pares_N.jpg` se miran siempre.**
- Clip 05 del Podcast 28 (entrega del 05/10): 9 ❌ de 15. Claros: 24,53 «no. | el» (ataque comido), 27,14 «porque |
  es» (voz a -15 dB hasta el corte), 48,08 «limitado,» (Whisper + fuente: comida). Con tono de sala alto el kit puede
  dar ❌ falsos (`kit-cortes/ESTADO.md`, PENDIENTE): escuchar cada ❌; si parece falso, igual no
  se entrega: avisarle a Leandro con el porqué y esperar su OK.

## Música
Base `~/Claude-bases/musica-sin-copyright/` (`LEEME.md`), compartida con edicion-casaubon y la futura edicion-mateo.
- **Elegir:** `$PY ~/Claude-bases/musica-sin-copyright/musica.py elegir --mood <mood> --dur <seg del clip>` lista solo
  temas sin usar, con el tramo más parejo. El mood sale del tono del clip (calmo, confiado, inspirador, energico, tenso,
  ludico); en franja casi siempre calmo o confiado, sin batería fuerte. Decir en el chat cuál y por qué.
- **Un tema por clip, nunca repetido** (tampoco entre clips del mismo podcast). El script chequea `usadas.tsv` antes de
  renderizar y frena si otro video ya lo usó; al terminar lo registra. Re-render del mismo clip: vale.
- **Volumen:** 14-18 LU bajo la voz mientras habla (objetivo 15,5), peor 10 % ≥ 10 LU. Si queda fuera, el script frena
  y deja `_trabajo/NN/musica.wav` para volver a medir con `musica.py medir`.

## Errores conocidos
- **Si síntoma:** la boca va detrás de la voz al final del clip
  **Fix:** algún tramo de video arrancó un cuadro tarde o le faltó uno. El script ya resetea el tiempo de cada tramo y
  frena si un tramo se queda sin cuadros; contar cuadros con `ffprobe -count_frames` contra `round(dur * fps)`.
- **Si síntoma:** el encuadre "patina" un segundo después de un cambio de cámara
  **Fix:** el detector de cambios no lo vio (umbral `CORTE_CAMARA`, 22 de diferencia media); bajarlo un poco.
- **Si síntoma:** el subtítulo aparece antes de que lo diga
  **Fix:** los tiempos de palabra de Groq se corren hasta 0,5 s; el script ancla la línea al corte cuando puede.
  Revisar `subtitulos.txt` contra el audio en las líneas del medio de un tramo largo.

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
