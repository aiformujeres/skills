---
name: edicion-yt-entrevista
description: "Edita una entrevista por videollamada para YouTube 16:9 en el formato de Manu Casaubon (\"Qué hace un X y cuánto gana\"): intro de Manu, dos cámaras en tarjetas lado a lado y preguntas en placa. Usar con \"editá la entrevista de Manu\", \"estilo yt-entrevista\". NO usar para la llamada vertical de Naza (edicion-llamada)."
---

# Edición Manu Casaubon (entrevistas) (YouTube 16:9): del crudo al video

## Metadata
- **Dominio:** edición de entrevista por videollamada para YouTube (1920x1080 a la cadencia del crudo: 24, 25 o 30 cps, nunca 30 fijo).
- **Stack:** base común (`~/.claude/skills/analizar-edicion/base/comun.py`, plantilla 16x9) · corte de
  `edicion-youtube/scripts` (transcribir, cortar, control_cortes, clics, bundle) · Python
  `~/.local/share/demucs-venv/bin/python` · ffmpeg · Groq · Remotion 4.0.530 (node_modules de `edicion-heras`).
  Todo gratis.
- **Origen:** 2026-10-19, armada con `nuevo_estilo.py --formato 16x9`. Análisis:
  `~/Claude-bases/2026-10-19 analisis edicion formatos YouTube Manu/entrevista/` (`ANALISIS.md`, `spec.json`,
  rediseño en `rediseno/REDISENO.md`). Prueba de diseño: `~/Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-19
  formatos YouTube/entrevista/` (hecha con la referencia OGgqkJpjoFI 720p: todavía no hay crudo real).

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `estilo.json` | Valores de la base 16:9 y lo que cambia para este formato (el porqué en `cambios`). |
| `referencia/estilo.md` | Lo medido: qué lo hace reconocible, recursos firma, números contra la base. |
| `scripts/preparar.py` | Arma `<T>` y el **maestro**: 1 video 3840x1080 con Manu a la izquierda, el invitado a la derecha y el intro delante. HDR a SDR. |
| `scripts/plan_cortes_ejemplo.json` | El `plan.json` de cortes (tramo, sacar, pausa_max 0,5, respiro 0,3). |
| `scripts/plan_ejemplo.py` | El plan de un video (TEMA, ROTULOS, PREGUNTAS, PLANOS, FOCO, MUSICA). preparar.py lo copia a `<T>/plan.py`. |
| `scripts/planos.py` | Motor del plan: PLANOS en segundos del crudo a `datos.json`; controla las reglas del formato; `--proponer` arma un borrador por quién habla. |
| `scripts/render.sh` | Render, voz, música a 14,5 LU, mezcla, entrega bt709 + copia del celular, hoja y tarjeta de control. |
| `scripts/revisar_tarjetas.py` | Control (lo corre render.sh): salto de brillo dentro de una tarjeta en doble o solo = algo ajeno que se coló (placa, stock, galería de Zoom que se reacomoda, pantalla compartida). |
| `scripts/fundir.py` | Fundido cruzado en uniones con música debajo; correr después de cortar.py y antes de control_cortes. |
| `remotion/src/Estilo.tsx` | Intro, doble, solo, placa, b-roll, pastilla del tema, rótulos, entrada a la llamada, congelar. |
| `remotion/src/fuentes.ts`, `zona.ts` | Inter (OFL, en `public/fuentes/`) y zona segura (letra mínima 28). |

## Qué pedirle a Manu que grabe (antes de la entrevista)
- **Cada cámara por separado:** Riverside (lo mejor) o Zoom con "Grabar un video por separado de cada participante"
  y "Grabar un archivo de audio por separado para cada participante" (Configuración > Grabación). Con la galería
  sola se puede (forma B), pero las caras salen chicas y con el nombre de Zoom encima.
- **Intro aparte**, con la cámara buena: Manu solo a cámara, plano medio corto, 60 a 75 s ("hoy hablamos con...,
  qué hace, cuánto gana, qué estudiar"), y el cierre (pedido de like) si quiere decirlo él.
- **1080p, SDR:** si graba con el iPhone, apagar "Video HDR" (Ajustes > Cámara > Grabar video). Si viene en HDR igual,
  preparar.py lo pasa a SDR.
- **Un aplauso** al arrancar la llamada (ayuda a la sincronía) y auriculares los dos (sin eco).
- **Mandar aparte:** nombre, apellido y puesto del invitado (para el rótulo), y la lista de preguntas tal como las
  quiere en placa (con la palabra clave marcada).

## Lo propio del formato (diseño A · Grafito, de REDISENO.md)
- **Estructura:** intro de Manu a cámara (~64-98 s; en la prueba más corto), entrada a la llamada, doble ~49 %,
  solo ~21 %, placas + b-roll ~30 % (después del intro), cierre con pedido de like.
- **Ritmo:** corte seco; ~4,8 cambios de plano por minuto (3,8-6,9). Placas: ~1 intervención con placa por minuto; cada placa dura lo que su pregunta + 0,3-1 s.
- **Placas que siguen la voz (Leandro 19/10/26):** si Manu hace varias preguntas seguidas, va **una placa por
  pregunta** que cambia con su voz: cada una entra ~0,15 s antes de que la diga y la reemplaza la siguiente cuando
  arranca la próxima. **Nunca una sola placa fija para todas.** **Una placa por pregunta, numeradas 1, 2, 3… en orden
  (Leandro 19/10/26):** cada pregunta lleva su propio número aunque venga seguida de otra en la misma intervención
  (antes la tanda entera decía "Pregunta 1": Leandro lo marcó como error). planos.py numera solo; una placa con
  `"etiqueta"` propia (cierre) no gasta número. **Duración: lo que dura la pregunta + 0,3-1 s, sin mínimo fijo**
  (antes 4,5 s: una pregunta corta quedaba colgada). La última placa de cada tanda vuelve a la cámara 0,3-1 s después
  del final (medirlo por energía: Whisper lo corre ~0,1-0,2 s); planos.py avisa si sobra más de 1 s o si se va antes
  de 0,2 s. Si entre la pregunta y la respuesta hay relleno ("Mirá, te cuento de mi experiencia"), se saca en el corte
  y la placa queda corta. Entre placas seguidas la frase vieja (con su etiqueta) se va en 0,13 s y la nueva entra
  palabra por palabra (Estilo.tsx).
  Doble y solo de 4 s o más. Sin zoom ni punch-in. Sin subtítulos.
- **Look:** fondo `#0E1014`; tarjetas radio 28 (doble 840x735 en x 100 y 980, y 180; solo 1188x760 en x 366);
  pastilla del tema fija arriba (Inter 650 40 px + bajada 32 px `#8E95A3`); rótulo dentro de la tarjeta abajo a la
  izquierda con desenfoque (nombre 32 px, rol 28 px). Placa: Inter 700 112 px, palabra clave en `#7DE6DB`, por palabra,
  **siempre lisa** (sin stock detrás: se ve plantilla y deja dos looks de placa; solo con `"fondo_pedido": True`).
- **Sonido:** música de fondo libre a 14,5 LU bajo la voz con ducking, casi nada en los primeros segundos. Efectos casi no.

## Lo que viene de la base (no reescribir)
- **Corte de YouTube** (`edicion-youtube/estilos/pizarra/estilo.md` sección 4): se sacan pausas largas, muletillas,
  errores y arranques en falso; no frases enteras. Respiro 0,3 s. En la entrevista se recorta por respuestas: se
  puede sacar una pregunta entera con su respuesta si no aporta. Los scripts se llaman desde `edicion-youtube`.
- **Voz y mezcla** con `comun.py`: -14 LUFS, pico -1,5, `exportar(formato="16x9")`, `controlar(formato="16x9", cortes_yt=T)`.
- **Zona:** x 96-1824, y 54-1026; nada de texto en la esquina inferior derecha (desde x 1440, y 756).

## Preferencias acordadas (valen antes que todo)
- Avanzar solo hasta terminar, sin pedir OK; si hay que decidir, elegir y anotar por qué (19/10/26). Nunca mandarle
  nada a Manu ni a un grupo sin el OK de Leandro.
- Muestra de 20 a 30 s antes del video entero (como en `edicion-youtube`).
- Lo que nombra el invitado, si se puede, se ve (captura real de la herramienta mejor que stock genérico).
- Medir contra la referencia antes de mostrar.

## Paso a paso
Variables:
```bash
S=~/.claude/skills/edicion-yt-entrevista/scripts; Y=~/.claude/skills/edicion-youtube/scripts
PY=~/.local/share/demucs-venv/bin/python
T="$HOME/Trabajo/1 Clientes/Manu Casaubon/03-produccion/<AAAA-MM-DD> yt-entrevista <puesto>"
```
1. **Crudo y maestro** (`ffprobe` antes: si es HDR, preparar.py lo pasa a SDR y avisa; decírselo a Leandro):
   ```bash
   python3 $S/preparar.py "$T" --manu M.mp4 --invitado I.mp4 --intro N.mp4 [--audio mezcla|manu]   # A: separadas
   python3 $S/preparar.py "$T" --galeria G.mp4 --caja-manu x,y,w,h --caja-invitado x,y,w,h --intro N.mp4   # B: galería
   python3 $S/preparar.py "$T" --maestro V.mp4 --cajas cajas.json                                  # C: ya armado
   ```
   A: `--audio mezcla` si cada pista tiene solo su micrófono (Riverside); `manu` si cada archivo trae la llamada
   entera. Si avisa "sincronía dudosa", revisar a ojo con el aplauso. B: medir las cajas en un cuadro de la galería
   (solo la imagen de la cámara, sin el nombre de Zoom ni bordes).
2. **Transcribir (Groq):** `python3 $Y/transcribir.py "$T"`. Leer con `$PY $Y/palabras.py "$T" texto [t0 t1]`.
   Nunca `--local` salvo que Groq falle (y de a uno).
3. **Cortes:** `$T/plan.json` (`tramo`, `sacar`, `pausa_max` 0,5, `respiro` 0,3, `"fps": "crudo"`). **Cadencia
   (Leandro 19/10/26):** la salida va a la cadencia del crudo, nunca 30 fijo. Un crudo a 24 o 25 cps llevado a 30
   repite 1 cuadro de cada 4-5 y la cara va a tirones. preparar.py arma el maestro a la cadencia de la cámara de Manu
   (o de la galería), cortar.py con `"fps": "crudo"` la conserva y planos.py la pasa a Remotion (`datos.fps`, de
   `tmp/cortes.json`). Verificar: `ffprobe -select_streams v:0 -show_entries stream=r_frame_rate` del crudo y de la
   salida dan lo mismo. Ojo: Zoom graba las cámaras a ~24 cps aunque el archivo diga 30 (cuadros repetidos ya en el
   crudo); eso no se arregla en la edición: pedir Riverside o grabación local a 30. Después:
   ```bash
   $PY $Y/cortar.py "$T"
   $PY $S/fundir.py "$T" 30 <fin de pieza> [--entra 60]     # solo si hay música debajo de una unión (intro, placas)
   $PY $Y/control_cortes.py "$T"     # sale 1 con un ❌: no se sigue
   ~/.venvs/mlx-whisper/bin/python $Y/repeticiones.py "$T"   # lo dicho dos veces (se corrigió): queda solo la última toma
   $PY $Y/clics.py "$T/tmp/voz.wav" <segundos de las uniones>
   ```
   **Si lo dice dos veces seguido, se equivocó (Leandro 19/10/26):** `repeticiones.py` re-escucha el corte en tramos de
   3 s, uno cada 1,5 s (Whisper sobre el crudo entero, y en tramos de 8 s, borra la repetición) y lista cada frase repetida con su contexto. La que quedó
   trunca o se dice igual de nuevo: sacar la PRIMERA toma ("después de este video, literalmente después de este
   video", "para el banco, para el banco principal", "un un"). Las repeticiones a propósito (enumeración, anáfora)
   quedan y se anotan en CONTROL.md. Revisar también que el tramo arranque en la primera palabra de la frase (no
   perder el "Si" del arranque).
   Con un ❌: mover el borde al silencio real (`tmp/piezas.json` al plan como `"piezas"`, por energía y no solo por
   Whisper). Mirar siempre `control/cortes/informe/pares_*.jpg`.
4. **Plan:** en `$T/plan.py`: TEMA y BAJADA (pastilla), ROTULOS (nombre + rol), PREGUNTAS (segundo del crudo y texto
   con la clave entre `*`), MUSICA. Borrador de planos: `$PY "$T/plan.py" --proponer` (por quién habla, con pistas
   separadas). Pasar el borrador a PLANOS, retocarlo y correr `$PY "$T/plan.py"` hasta que no queden errores; los
   avisos de reglas se corrigen o se anotan. B-roll: a `proyecto/public/media/` (Pexels gratis: en el navegador,
   dentro de pexels.com, `fetch('/download/video/<id>/',{method:'HEAD'})` da la URL de videos.pexels.com y se baja
   con curl; o capturas reales de lo que nombra el invitado). Música: `musica.py elegir` y después
   `musica.py registrar <tema> --video "<nombre>" --skill edicion-yt-entrevista --ruta "$T"`.
5. **Render y control:** `CONCURRENCIA=2 bash $S/render.sh "$T" "<nombre>"` con `run_in_background` (espera turno y
   regulador solo; 4 de concurrencia solo si la Mac está sola). `CONTROL.md` todo en verde; si no, no se muestra.
   Mirar `salida/<nombre>-hoja.jpg` y, con `analizar-edicion/kit/tira.py`, la entrada a la llamada y cada placa.
   **Entrada a la llamada limpia (Leandro 19/10/26):** sin blur al final de la intro (`congelar_desde`), sin Manu
   quieto mientras habla (`congelar` < 0,4 s) y sin hueco de voz entre la intro y "Estamos..." (Errores conocidos).
6. **Juez** (abajo) y **entrega:** `salida/<nombre>.mp4` y la copia de `salida/para ver en el celular/`.

## Correcciones
- Cambió solo la música o los efectos: `plan.py` y `bash $S/render.sh "$T" "<nombre>" --solo-mezcla`.
- Cambió un plano, una placa o un rótulo: `plan.py` y `render.sh` (sin `--solo-mezcla`).
- Cambió el corte: pasos 3 a 5 de nuevo (PLANOS está en segundos del crudo: no hay que moverlo).

## Juez antes de mostrar
Antes de mostrarle una versión, el juez de `analizar-edicion/juez/juez.md` (un `trabajador` por versión, con las
hojas de `hojas_juez.py`). Usalo como lista de errores, no como nota: arreglá lo que marca y volvé a juzgar (hasta 2
vueltas) sin preguntarle. Se muestra con la lista de lo que quedó.

## Errores conocidos
(Ir sumando: fecha, qué pasó, cómo se evita. Los de todos los estilos están en `LISTA_COMUN.md` (b).)
- Whisper adelanta la primera palabra de una frase hasta 0,3 s: los bordes, por energía (`energia.py`, `saltos.py`).
- Un enlace roto en `proyecto/public/media` rompe el bundle: correr `cortar.py`.
- 19/10/26: la prueba se hizo con la referencia a 720p (yt-dlp a YouTube lo frena el guardián). Los feeds se agrandan
  1,57x y se ven blandos: con el crudo real (1080p por cámara) no pasa.
- 19/10/26: preparar.py formas A y B sin probar con crudo real; la C sí (prueba).
- 19/10/26: en la galería o un maestro hecho, lo que flota en el borde de las ventanas (aros, nombre de Zoom) entra en la
  tarjeta. Medir las cajas 6 px adentro de la ventana y revisar los bordes con recortes a tamaño real, no solo la hoja.
  En la ref los aros entraban igual por la izquierda de Manu: quedó 22 px adentro (caja [114,130,508,460]: el aro mide ~30 px).
- 19/10/26 (juez v1, 6,5): el "c" de un plano puesto a ojo dejó 1 s de la placa vieja de la ref y 4 cuadros de stock
  DENTRO de las tarjetas (21,0 y 27,5). Ahora `revisar_tarjetas.py` lo marca en rojo. Los bordes de cada plano se
  miden cuadro a cuadro (brillo de la ventana con `signalstats`), no se leen de una hoja de 1 cuadro por segundo.
- 19/10/26: placa con b-roll de código detrás: el juez lo marcó como plantilla. planos.py ahora lo saca.
- 19/10/26 (Leandro): una placa fija de 6,7 s con "¿A qué se dedica un data analytics?" mientras Manu preguntaba otras
  dos cosas antes ("a qué te dedicás", "cómo terminaste trabajando en esto"). Se ve lenta y no coincide con lo que
  dice. Ahora: una placa por pregunta siguiendo la voz y vuelta a la cámara al terminar (regla de arriba).
- 19/10/26 (Leandro): 3 preguntas seguidas decían todas "Pregunta 1" (la "tanda" llevaba un solo número). Tienen que
  decir Pregunta 1, 2, 3 y la siguiente, 4. Ahora planos.py numera una por pregunta.
- 19/10/26 (Leandro): la placa de una sola pregunta duraba 4,1 s (mínimo fijo de 4,5 s y el relleno "Mirá, te cuento
  de mi experiencia" antes de la respuesta). Ahora: sin mínimo, pregunta + 0,3-1 s, y el relleno se corta.

- 19/10/26 (Leandro: "a la hora de empezar la entrevista se ve medio raro"): la intro de la referencia termina
  con un desenfoque, la vista de Zoom arranca borrosa y Manu quedaba congelado 0,68 s mientras ya hablaba. Ahora: la
  intro termina en un cuadro nítido con `"congelar_desde"` (segundo del crudo desde el que la cámara se queda quieta
  hasta el corte, Estilo.tsx), la pieza de la intro corta antes del blur y el `congelar` de la doble dura < 0,4 s
  (lo tapa la animación de las tarjetas). Mirar la entrada con tira.py cuadro a cuadro (cada 3 cuadros).
- 19/10/26: al mover bordes de `piezas`, el largo de cada pieza tiene que dar cuadros enteros (múltiplo de 1/30 s,
  p. ej. 76,3533); si no, los cortes de después se corren y dan ❌. Y después de cortar.py hay que volver a correr
  `$S/fundir.py` sobre voz.wav (los fundidos de la intro y de la última placa) antes de control_cortes, o da ❌.
  Arrancar un borde en la consonante: "Estamos" en 76,42 se comía el ataque; quedó en 76,3533.

## Tanda: mismo estilo pero distinto (19/10/26)
Si son 2 o más videos, seguir `~/.claude/skills/analizar-edicion/piezas/VARIEDAD_TANDA.md`: mismo diseño, pero cada
video con su hook, orden de preguntas, b-roll y música propios.
