---
name: edicion-mateo
description: "Edita un crudo vertical en el estilo orgánico de Mateo Di Benedetto: foto o clip detrás de la cabeza, fotos estilo Pinterest encima, corte seco cada ~1,1 s, subtítulo SF Pro bajo el mentón. Usar con \"editá como Mateo\", \"estilo Mateo Di Benedetto\", \"como el de Manu La guerra del arte\"."
---

# Edición Mateo: del crudo al reel orgánico con fotos detrás de la cabeza

## Metadata
- **Dominio:** reels verticales a cámara, estilo orgánico (no anuncio con gráficos).
- **Stack:** PY = `~/.local/share/demucs-venv/bin/python` (numpy, cv2, PIL, scipy) · PYW = `~/.local/share/whisper-venv/bin/python`
  (Whisper large-v3 MLX) · ffmpeg · gallery-dl · `recorte_lote` (Vision, arm64) · `~/Claude-bases/musica-sin-copyright`.
- **Origen:** 08/10/26, armada sobre la v4 de Manu "La guerra del arte"
  (`~/Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-03 Manu estilo Mateo/`). Análisis de Mateo:
  `~/Claude-bases/Mateo Di Benedetto - analisis edicion 2026-09-30/`.

## Qué hay en la skill
| Carpeta | Qué es |
|---|---|
| `scripts/` | Pipeline. `nuevo.py` los copia a `<proyecto>/trabajo/` y se corren desde ahí (leen `trabajo/config.py` vía `comun.py`). Todos responden `--help`. |
| `scripts/auditar/` | Control de cortes: `auditar_cortes.py`, `oido.py` (+ `wh.py`, `f0.py`). Se quedan en la skill; leen el proyecto con `--proyecto`. |
| `referencia/estilo.md` | Medidas de Mateo, las 12 formas, lugares de `plan.py`, Pinterest, subtítulos, audio, paquete. |
| `referencia/cortes.md` | Las tres miradas del control de cortes y cómo decidir (casos de Manu). |
| `ejemplo_manu/` | `config.py`, `tomas.py`, `plan.py`, `busquedas.tsv`, `elegidas.tsv` de Manu v4: modelo, no se reusa. |

## El estilo (detalle en `referencia/estilo.md`)
- Persona entera el 100 % del tiempo, crudo vertical sin reencuadre.
- Foto o clip ARRIBA detrás de la cabeza; fotos abajo encima de la persona, quietas, sin borde ni sombra, corte seco.
  Nada animado, sin efectos de sonido.
- ~80 % fotos Pinterest ("... aesthetic", lado corto >= 700 px), ~20 % b-roll del cliente.
- Imagen nueva cada ~1,1 s. 12 formas, nunca dos iguales seguidas; vacío en frases personales y remates.
- Imagen + subtítulo + corte en el mismo cuadro. Cada corte de pausa tapado por un cambio.
- Pausas < 0,35 s. Subtítulo SF Pro Semibold blanco con contorno, una línea, ~3 palabras por bloque.

## Primero: ¿el crudo es HDR? (17/10/26)
Antes de cortar, mirar el crudo: `ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer,pix_fmt -of default=nw=1 <crudo>`.
Si `color_transfer` es `arib-std-b67` (HLG del iPhone) o `smpte2084`, es HDR: sin convertir sale lavado y con la piel pálida.
Al decodificar el crudo usar `-hwaccel videotoolbox -hwaccel_output_format videotoolbox_vld` y
`-vf "scale_vt=color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,hwdownload,format=nv12,..."`
(`format=p010le` si el pix_fmt tiene "10"). Con VideoToolbox no endereza solo: si trae `rotation=-90`, sumar `transpose=clock` después del hwdownload. Ejemplo hecho: `edicion-casaubon/scripts/base.py` (busca "crudo HDR"). Avisarle a Leandro que vino en HDR.

## Trigger Conditions
- Pasa un crudo vertical a cámara y pide "editá como Mateo", "estilo Mateo Di Benedetto", "orgánico estilo Mateo".
- "como el de Manu La guerra del arte", "la foto arriba detrás de la cabeza", "hacé otro como el de Manu".
- Nueva versión de un video ya hecho con esta skill (subir VERSION y CAMBIO en `config.py`).

## Step-by-Step Procedure
Desde `<proyecto>/trabajo/`, salvo el paso 1. `<proyecto>` = `<cliente>/03-produccion/AAAA-MM-DD <Cliente> estilo Mateo`
(clientes de la agencia: la ruta real en `~/Desktop/el cliente/clientes/<cliente>`).

1. **Proyecto nuevo.** Elegir música primero:
   `python3 ~/Claude-bases/musica-sin-copyright/musica.py elegir --mood <mood> --dur <s>` (decir en el chat cuál y por qué).
   ```
   PY ~/.claude/skills/edicion-mateo/scripts/nuevo.py --carpeta "<proyecto>" --crudo "<video>.MP4" [--voz "<audio>.m4a"] \
      --cliente X --tema "Y" [--broll "<raíz b-roll>"] [--musica <id> --desde S]
   ```
   Enlaza (no mueve) crudo y voz, mide fps, tamaño y DESFASE, escribe `trabajo/config.py`. Revisar config.py.
2. **Transcribir:** `PYW transcribir.py` -> `palabras/indices.txt`. Elegir TOMAS en `tomas.py` (modelo: `ejemplo_manu/tomas.py`).
3. **Cortar:** `PY cortar.py` -> `tmp/piezas.json`, `tmp/palabras_linea.json`, `tmp/voz.wav`. Leer el texto que lista.
4. **Movimiento:** `PY movimiento.py` (una vez por crudo).
5. **Máscaras:** `PY mascaras.py` y `PY mascaras.py --verificar` (código 1 si falta alguna). SIEMPRE después de cada `cortar.py`.
6. **Pinterest:** `trabajo/pinterest/busquedas.tsv` -> `zsh pinterest.sh` ->
   `python3 hoja_pinterest.py hoja.jpg pinterest/<frase> ...`; mirar la hoja y anotar en `elegidas.tsv`.
7. **Plan:** `plan.py` (JUEGOS, LUGARES, SUB, RESALTAR / CORTAR_ANTES para el CTA) -> `PY imagenes.py`.
8. **Render:** `PY render.py linea` (línea de tiempo + aviso de máscaras) -> `PY render.py maqueta 12.5 30` (cuadros
   en `../control/maqueta/m_*.jpg`; borrar los viejos antes y mirarlos en una hoja:
   `python3 ~/.claude/skills/edicion-gael/scripts/hoja.py ../control/maqueta ../control/maqueta_hoja.jpg 360 4`, no uno
   por uno) -> `PY render.py` -> `tmp/video.mp4`.
9. **Mezcla:** `PY mezcla.py` -> `salida/<FECHA> <CLIENTE> <TEMA> estilo Mateo <VERSION> <CAMBIO>.mp4` (no pisa sin `--pisar`).
10. **Mandar el video ya** y, en paralelo, control de cortes (abajo) y barrido de caras (correrlos y armar las hojas:
    `subagent_type: mecanico`; mirar los pares y decidir los 🟡: el chat o un `trabajador`).
11. **Liviano:** `zsh liviano.sh` -> `salida/<...> liviano.mp4`.
12. **Premiere:** `PY armar_xml.py && PY -B empaquetar.py` -> `premiere/<FECHA> <CLIENTE> <TEMA> <VERSION> - paquete Premiere/` + `.zip`.

## Control de cortes (obligatorio en cada versión; detalle en `referencia/cortes.md`)
Sobre el mp4 de `mezcla.py`. Salen en `<proyecto>/control/cortes/<VERSION>/`. K = `~/.claude/skills/edicion-mateo/scripts/auditar`.
```
PY $K/auditar_cortes.py --proyecto "<proyecto>"          # huecos, bordes, fundido, Whisper ±1/±2,5 s, pares_N.jpg
python3 ~/Claude-bases/kit-cortes/chequear_cortes.py "<mp4>" --salida ../control/cortes/<VERSION>/kit \
   --piezas tmp/piezas.json --voz tmp/voz.wav --texto tmp/palabras_linea.json --fuente <VOZ> --desfase <DESFASE>
PY $K/oido.py --proyecto "<proyecto>"                    # huecos sin puntuación, reinicios, tono, arrastres, colas
```
0 ❌ en el kit, cada 🟡 escuchado, hojas de pares miradas, `oido.txt` sin huecos SIN puntuación ni marcas sin explicar.

## Reglas duras
- **Cortes perfectos o no van.** Sin silencio limpio, se saca la frase. Reinicio ("No..." + "No lo cambies"): otra toma.
- La duda natural de < 0,35 s se deja (MAX_PAUSA). El soplido de las "-l" es como habla la persona: no se corta.
- **Máscaras después de cada corte:** `cortar.py` -> `mascaras.py` -> `--verificar` -> render. `render.py` frena si un
  cuadro con algo arriba no tiene máscara ("corré mascaras.py").
- **Ninguna foto tapa la cara.** Barrido en cada versión: `python3 ~/.claude/skills/analizar-edicion/kit/vistazo.py
  "<mp4>" ../control/cortes/<VERSION>/caras.jpg 3` (un cuadro cada 3 s) + `render.py linea`; mirar la hoja entera.
- **Música:** base `~/Claude-bases/musica-sin-copyright`, un tema distinto por video, licencia libre, sin voces ni drops.
  15,5 LU bajo la voz (14-18, peor 10 % >= 10). Total -14 LUFS, pico <= -1 dBTP. `mezcla.py` chequea y registra con
  ruta = carpeta del proyecto (las versiones del mismo video pasan). Demucs para sacar batería solo en Pixabay (Mixkit no
  deja remix).
- No pisar entregas viejas: cada versión con su VERSION y CAMBIO.

## Entregas
Todo en la carpeta del proyecto en `03-produccion` del cliente, nombres con la fecha adelante:
- `salida/AAAA-MM-DD <Cliente> <tema> estilo Mateo vN <qué cambió>.mp4`
- `salida/AAAA-MM-DD <Cliente> <tema> estilo Mateo vN <qué cambió> liviano.mp4` (el de mandar por chat)
- `premiere/AAAA-MM-DD <Cliente> <tema> vN - paquete Premiere/` (xml, srt, medios/, LEEME.txt) + `.zip` al lado.
Nada suelto en Descargas ni el Escritorio. Decirle a Leandro en una línea dónde quedó.

## Velocidad
- Todos los arreglos juntos en UNA pasada de render. Nada de renders por arreglo.
- Mandar el video apenas sale `mezcla.py`; auditar (cortes, caras, liviano, paquete) en paralelo.
- Subagentes chicos (`mecanico` para correr y medir, `trabajador` para decidir cortes) con archivo de estado
  `<proyecto>/control/cortes/ESTADO.md`: qué se hizo, qué falta, rutas.

## Common Pitfalls
- Objetos del fondo en la máscara (lámpara de Leandro, 16/10/26): Vision los toma como persona y quedan encima de la foto
  de arriba. `mascaras.py` ya limpia (deja solo la persona); si aparece algo raro arriba, mirar la máscara de ese cuadro.
- Correr `cortar.py` y renderizar sin `mascaras.py`: la foto de arriba tapa la cara (v4 de Manu, 1:07).
- Creerle a un solo auditor: el piso de `chequear_cortes.py` a veces está descalibrado; si discrepa con
  `auditar_cortes.py`, escuchar.
- `oido.py` usa la caché `whisper_voz.json`; se rehace sola si `tmp/voz.wav` es más nuevo.
- Cara chica en el crudo (Manu 17 %, Mateo 24-30 %): es rodaje; avisar para la próxima grabación.
- `transcribir.py` y `wh.py` (de `oido.py`) siguen locales a propósito (MLX large-v3 con PYW): `oido.py` usa la duración de
  cada palabra y Groq las pega. Van por `~/Claude-bases/kit-cortes/transcripcion_comun.py`: candado de la Mac (máx. 2
  Whisper locales) y caché (repetir no vuelve a transcribir). `auditar_cortes.py` solo compara texto: va por Groq.
- El liviano de 16 Mbps se trababa: usar `liviano.sh` tal cual (8M máx, keyint 30).

## Verification
- `mascaras.py --verificar` da 0 y `render.py linea` no avisa máscaras faltantes.
- Control de cortes: 0 ❌, 🟡 escuchados, pares mirados, `oido.txt` limpio.
- Hoja de caras cada 3 s: ninguna foto sobre la cara.
- `musica.py medir` o el log de `mezcla.py`: -14 LUFS, pico <= -1 dBTP, música 14-18 LU bajo la voz.
- Existen el mp4, el liviano y el paquete (.xml abre en Premiere con los medios enlazados, .zip al lado).

## Pendiente
- No probados de punta a punta (necesitan un render): `mezcla.py`, `armar_xml.py`, `completar_paquete.py`.
- `scripts/auditar/` compila y lee bien `config.py`, pero no se corrió entero sobre un proyecto nuevo.
- `hoja_audio.py` de Manu (hojas de forma de onda) no se pasó: el kit ya da `audio_N.jpg`.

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
