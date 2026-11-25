---
name: edicion-simple
description: "Edición simple de volumen 9:16 al estilo \"Simple\" de Tengo un Plan (sistema 1 de UTN): clip a vertical, título de tesis en 2 líneas, subtítulo chico y placa final; un comando por clip o tanda. Usar con \"edición simple\", \"sistema 1\", \"UTN\", \"edición de volumen\". NO usar para la compleja (edicion-compleja)."
---

# Edición simple (Tengo un Plan, vertical, volumen)

Copia la edición "Simple" de Tengo un Plan (referencias que pasó Black en EDICION IA el 19/10/26: Derj-u1R03h y
DereHqKRhzx; videos y hojas en `UTN Pablo/02-creativos/2026-10-19 referencia edicion simple tengo un plan/`). Medidas
en `referencia/estilo.md`. Render con PIL + ffmpeg (sin Remotion): liviano, un comando por clip.

**Aprobada por Leandro el 19/10/26** (clips 08, 16 y 09 de Manu Casaubon, en `UTN Pablo/03-produccion/2026-10-19 edicion
simple tengo un plan prueba/`): "esto queda perfecto". Es la vara: no cambiar estilo, tamaños ni tiempos sin que lo pida.

```
PY=~/.local/share/demucs-venv/bin/python; S=~/.claude/skills/edicion-simple/scripts
```

## Pasos

1. **Material.** Dos entradas:
   - Clip de un spec de clipear-podcast (`spec.json`, `--clip N`): el corte sale de ahí (verificado y apretado).
   - Video suelto (`--archivo`): se transcribe con Groq, se recorta de la primera a la última palabra y se aprietan
     las pausas.
   - HDR: con `--archivo` se pasa solo a SDR. Con un spec y fuente HDR, frena: convertir antes (`comun.py sdr`).
   - **Miniatura del episodio (pedirla siempre, regla de Leandro 19/10/26).** La placa final muestra la miniatura del
     episodio completo de YouTube. Al arrancar, pedirle a quien encarga la tanda que la pase (imagen o link del
     episodio; con el link se baja gratis con yt-dlp `--write-thumbnail --skip-download`). Va con `--miniatura` o
     `"miniatura"` en la tanda. Si no la pasa, no frenar: se arma una provisoria con un cuadro del clip y se avisa en
     la entrega.
2. **Hooks.** Uno por clip, en 2 partes `"CONTEXTO|PALABRA"`: arriba el contexto (chico, blanco), abajo 1 o 2 palabras
   fuertes (gigante, en color). Es la tesis del clip, no una pregunta: "YA ESTAMOS EN|CRISIS", "EL CLIENTE QUE YO|
   RECHAZO". Sale de lo que dice el clip; que arranquen distinto entre sí.
3. **Tanda.** Armar `tanda.json` (formato en `scripts/tanda.py`; `"marca": "Programa|Podcast"`) y revisar sin
   renderizar: `python3 $S/tanda.py tanda.json --solo-revisar`. Reparte colores de la paleta (rojo primero, como la
   referencia) y climas de música si faltan, y frena si hay hooks repetidos, que arrancan igual o sin `|`.
4. **Render.** `python3 $S/tanda.py tanda.json` en segundo plano. Primero revisa los cortes de todos (rápido) y
   saltea los que no se arreglan solos; después renderiza los sanos de a uno, esperando al regulador. Un clip suelto:
   `$PY $S/simple.py --spec <spec> --clip N --hook "CONTEXTO|PALABRA" --color "#EF0000" --musica auto --mood calmo
   --marca "Programa|Podcast" [--miniatura img] --salida <carpeta>`
5. **Juzgar.** `python3 $S/hoja.py <carpeta>` arma `_trabajo/hoja.jpg` (5 cuadros por clip). Ponerla al lado de las
   hojas de la referencia (`_hoja/` de la carpeta de referencia). Mirar: título legible y sin tapar la cara, subtítulo
   sobre el pecho (nunca sobre la boca), cortes medio/cerrado que se noten, placa completa. Abrir
   `_trabajo/NN/CONTROL.md` (todo ✅), `_trabajo/NN/cortes/informe.md` (mirar los 🟡) y `_trabajo/NN/muletillas.txt`
   (ningún «queda ... escuchar»).
6. **Entregar.** Carpeta del cliente en `03-produccion`, con la fecha adelante. La copia liviana queda en
   `para ver en el celular/`. En el mensaje de entrega, explicar siempre la placa final: los últimos 3,8 s muestran
   la miniatura del episodio completo con "Mirá ya el episodio completo", para llevar al que mira al episodio largo.
   Decir si se usó la miniatura real o una provisoria armada con un cuadro del clip; si es provisoria, pedir la real
   (o el link del episodio) y se vuelve a renderizar con `--miniatura` (la detección de caras queda guardada: es rápido).

## Qué hace solo

- Corte: `cortes.plan` de clipear-podcast (bordes en silencio, sin fugas ni tropiezos, pausas > 0,35 s a 0,13).
  Antes de renderizar, control de cortes (kit-cortes) en hasta 4 rondas con arreglo solo (pausa devuelta, borde
  corrido al silencio, tramo devuelto si no hay silencio). Si queda alguno, no renderiza y dice qué borde mover.
  Registro en `_trabajo/NN/cortes_arreglados.txt`.
- Muletillas (regla de Leandro 19/10/26: "ojo con la muletilla del E"): antes del control de cortes escucha el clip
  entero como queda (dos modelos, prompt de muletillas) y saca cada «eh/em/mmm» o tropiezo. Primero entre silencios
  (verificar.sacar_extra); si el «eh» está pegado a la palabra («imposible-eh»), corta en el valle de energía y apaga
  la palabra en 80 ms. Vale solo si no se pierde ninguna palabra. Registro en `_trabajo/NN/muletillas.txt`; lo que
  dice "escuchar" quedó adentro. `--con-muletillas` lo saltea.
- Cámara 9:16: sigue a quien habla. Cada plano nuevo alterna medio (cara ~22 % del alto) y cerrado (~31 %), como el
  multicámara de la referencia; un plano de más de 9,5 s se parte. Sin empuje ni zoom lento. Color cálido de
  edicion-podcast-multicam.
- Título: 2 líneas justificadas al mismo ancho, centro en y 1324, Poppins Bold blanca arriba y Poppins Black en el
  color del clip abajo, sombra suave. 3,8 s (`--hook-dur`), se va con fundido de 8 cuadros.
- Subtítulos: Montserrat Medium 40 px, blancos, sombra suave, sin caja ni borde, una línea de ~30 letras en y 960;
  si el mentón baja de ahí, debajo del mentón. Entran cuando se va el título.
- Marca: ícono de YouTube + nombre en negrita + "Podcast", al 50 % en y 1488, todo el video.
- Placa final 3,8 s: último cuadro desenfocado y oscuro, marca al 100 %, miniatura 788x442 (la de `--miniatura` o
  una armada con el cuadro más cerrado del clip, cara a la derecha y el hook en caja amarilla), flecha y "Mirá ya el
  episodio completo". Destello naranja al salir de la voz y blanco al entrar la placa, con golpe + whoosh.
- Audio: voz con highpass y compresor, música 17 LU debajo con ducking (nunca repetida: `usadas.tsv`), sigue sola en
  la placa (+3 dB) y se va en 1,2 s. -14 LUFS, pico -1 dBTP.
- Salida: 1080x1920 a los cuadros por segundo de la fuente, bt709 rango tv, AAC 256k, copia 720x1280 a 2 Mbps.
- Control: `CONTROL.md` (tamaño, color, LUFS, pico, cuadros, cortes, música, título, placa, final no negro, copia).
  Un ❌ en cortes o un rojo en el control: no se entrega.

## Reglas

- Antes de una tanda: `python3 ~/Claude-bases/kit-cortes/regulador.py estado` (si dice apagado, `arrancar`).
- Música: solo del catálogo libre. Si un clima se queda sin temas: `$PY ~/Claude-bases/musica-sin-copyright/musica.py
  bajar-mixkit` (gratis) u otro `--mood`.
- No mandar nada a clientes ni grupos sin que Leandro lo pida.

## Errores conocidos

- 19/10/26: la primera versión de esta skill era horizontal 16:9 con caja negra arriba, hecha sin mirar la
  referencia. Leandro: "nada que ver". Antes de tocar el estilo, mirar las hojas de la referencia.
- 19/10/26, clip 08 de Manu: quedó un «eh» pegado a «imposible» (sin silencio en el medio) que el verificar de
  clipear-podcast no oyó pieza por pieza. Leandro lo notó. Desde entonces corre `sacar_muletillas` sobre el clip entero.
- Fuente en el KINGSTON desconectado: el render frena con "se quedó sin cuadros". Conectar y repetir.
- Línea de arriba del título larga: se achica hasta 44 px y avisa. Si avisa, acortar el contexto.
- Clip con voces encimadas en un borde: el arreglo solo no alcanza y la tanda lo saltea. Mover a mano ese borde del
  spec a una pausa limpia (mirar `_trabajo/NN/cortes_previo/`) y repetir. Pasó con los clips 03 y 06 del spec_v2 de Manu.
- 27/10/26, clips de Melody Sofía (vlog chisme, `scripts/vlog_chisme.py`):
  - Palabra fuerte larga ("SIN MI CONSENTIMIENTO") se salía por los costados: ahora sigue achicando debajo de `px2_min`.
  - `--numero` no encontraba "10 de 10" porque Whisper escribió "Diez de diez": usar `--numero-busca "Diez de diez"`.
  - Voz con tramos muy bajos («Mmm», susurros): bajar toda la música no alcanzaba sin pasar de 18 LU. Ahora
    `bajar_musica` la baja solo en esos tramos (`_bajar_tramos`) y después sube el resto hasta 17,6 LU.
  - `--rosa-dice` con una frase que cae en medio de una línea pinta un pedacito suelto (0,2 s): usar frases que
    coincidan con líneas enteras, y revisar `_trabajo/NN/subtitulos.txt`.

## Nivel compleja: ahora es la skill edicion-compleja (20/10/26)

El procedimiento, las reglas y lo que marcó Leandro están en `~/.claude/skills/edicion-compleja/SKILL.md`. Sus scripts
(`compleja2.py`, `compleja.py`, `cine.py`, `broll.py`) siguen en esta carpeta porque importan `simple.py`: no moverlos.
