---
name: edicion-estudiar-con-manu
description: "Edita un crudo para YouTube 16:9 estilo Estudiar con Manu (Manu Casaubon): hook en montaje de stock con preguntas, palabra gigante en color, subtítulo MAYÚS de 3 palabras. Usar con \"editá como Estudiar con Manu\", \"estilo estudiar-con-manu\". NO usar para tarjetas y título 3D (edicion-yt-casaubon)."
---

# Edición Manu Casaubon (Estudiar con Manu) (YouTube 16:9): del crudo al video

## Metadata
- **Dominio:** edición de video horizontal 16:9 para YouTube (1920x1080 a la cadencia del crudo).
- **Stack:** base común (`~/.claude/skills/analizar-edicion/base/`: `comun.py`, `plantilla-16x9`) · corte de
  `edicion-youtube/scripts` (transcribir, cortar, control_cortes, clics, caras, bundle) · Python
  `~/.local/share/demucs-venv/bin/python` · ffmpeg · Groq · Remotion 4.0.530 (node_modules de `edicion-heras`).
- **Origen:** 2026-10-19, armada con `nuevo_estilo.py --formato 16x9`. Análisis: `~/Claude-bases/2026-10-19 analisis edicion formatos YouTube Manu/estudiar/` (`spec.json`, `ANALISIS.md`).
  Muestra: `~/Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-19 formatos YouTube/estudiar/`.

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `estilo.json` | Los valores de la base 16:9 y lo que cambia para Manu Casaubon (Estudiar con Manu) (con el porqué en `cambios`). |
| `referencia/estilo.md` | Lo medido del creador: qué lo hace reconocible, recursos firma, números contra la base. |
| `scripts/preparar.sh` | Arma `<T>` con la forma de edicion-youtube, pasa el crudo HDR a SDR y copia Remotion y `plan.py`. |
| `scripts/plan_cortes_ejemplo.json` | El `plan.json` de cortes (tramo, sacar, pausa_max 0,5, respiro 0,3). |
| `scripts/plan_ejemplo.py` | El plan de un video (recursos, zoom, efectos, música, clave) que escribe `datos.json`. |
| `scripts/hoja_broll.py` | Hoja de 2 cuadros por clip para elegir b-roll (`<T>/broll/`). |
| `scripts/render.sh` | Render, voz, música, mezcla, entrega bt709 + copia del celular, hoja y tarjeta de control. |
| `remotion/src/Estilo.tsx` | Cámara a pantalla completa con zoom por tramo + recursos + subtítulo. Recursos `broll`, `palabra`, `apilado`. |
| `remotion/src/Subtitulos.tsx`, `zona.ts` | Subtítulo de Manu (Montserrat Black 70 px, 3 palabras, y 904) y zona segura. |

## Lo que viene de la base (no reescribir)
- **Corte de YouTube, no de anuncio** (`edicion-youtube/estilos/pizarra/estilo.md` sección 4): se sacan pausas largas,
  muletillas, errores, repeticiones y arranques en falso; no frases enteras. Respiro de 0,3 s; nada de pegar frases a
  0,1 s como en un anuncio. Los scripts se llaman desde `edicion-youtube`, no se copian.
- **Voz y mezcla** con `comun.py` (`voz`, `mezclar`, `nivelar`, `exportar(formato="16x9")`, `controlar(formato="16x9",
  cortes_yt=T)`): -14 LUFS, pico -1,5, música 15,5 LU bajo la voz con ducking, efectos del banco de Tiago.
- **Cámara:** el crudo entero a pantalla completa (sin recorte vertical). Punch-in (`punch`) o empuje lento (`suave`)
  por tramo en `plan.py`, de 1,03 a 1,25, desde el centro de la cara; t0 y t1 en un corte (plan.py avisa si no).
- **Subtítulo:** la base trae Poppins 54 px de 5 palabras; acá se reemplazó por el de Manu (abajo). plan.py igual
  lo baja si la boca (con el zoom) llega, y da error si la taparía.
- **Zona** (`zona.ts`): título seguro 5 % (x 96 a 1824, y 54 a 1026), letra mínima 32 px y nada importante en la
  esquina inferior derecha (desde x 1440 y desde y 756): la tapan la barra, la marca del canal y la pantalla final.
- Si Manu Casaubon (Estudiar con Manu) cae fuera de un rango, cambiar el valor en `estilo.json` (y en el componente) y anotarlo en `cambios`.

## Cadencia: la del crudo (regla, Leandro 19/10/26)
- **La salida va a la cadencia del crudo; 24→30 da tirones (Leandro 19/10/26: "en el 0:06 parece que Manu se quedó
  quieto").** El crudo de Manu es 24000/1001 (23,976): llevado a 30 repite 1 cuadro de cada 5 (diferencia 0,0 cada 5
  cuadros) y la cara va a tirones. `plan.json` lleva `"fps": "crudo"` (viene en `plan_cortes_ejemplo.json`):
  `cortar.py` lee el `r_frame_rate` del crudo con ffprobe y deja `cortado.mp4` y `tmp/cortes.json` (`fps`, `fps_txt`)
  a esa cadencia; `plan.py` toma `FPS` de ahí (nada de 30 fijo), pasa el stock (25/30) a esa cadencia y Remotion
  (`datos.fps`) y la tarjeta de control la usan. Control a mano: diferencia entre cuadros seguidos en la cara (recorte
  central, gris) sin 0,0 periódico.

## Lo propio de Manu (Estudiar con Manu) (detalle y números en `referencia/estilo.md`)
- **Recursos firma** (`Estilo.tsx`, uno por `case`; se cargan en `RECURSOS` de `plan.py`):
  - `broll` con `titulo`: stock a pantalla completa + línea chica blanca (83 px; 120 si va sola) + palabra gigante
    (175 px, se achica si no entra) en `celeste` (degradé #A0FFF6 a blanco), `amarillo` o `rojo` (con borde), + `remate`
    amarillo opcional. Cada palabra aparece cuando la dice (`chica_t`, `grande_t`, `remate_t`). Ej.: "¿REALMENTE EXISTE" +
    "LA PASIÓN?"; "EL MEJOR" + "FISIOTERAPEUTA" + "DEPORTIVO"; "ELEGÍ UN" + "SECTOR" + "QUE TE APASIONA".
  - `broll` con `frase` (2 líneas blancas de 100 px) o solo (sigue el subtítulo).
  - `palabra`: palabra gigante sobre el set, DEBAJO del mentón (amarilla #FFCC00 o celeste). Rojo no: sobre el set
    oscuro no se lee (plan.py da error); el rojo #9F0000 con borde va solo como `grande` de un título de stock.
  - `apilado` (2023, opcional): 2-3 líneas, la última en celeste #41DCDD, debajo del mentón (hasta 180 px; se achica
    para entrar hasta y 1026). Para la idea central, 1 o 2 por video.
  - **Nunca texto sobre boca ni nariz** (juez 19/10/26: los apilados al centro tapaban la cara). plan.py pone `top` de
    `palabra` y `apilado` en el mentón de ese tramo (con el zoom) + 24 px y da error si la letra queda bajo 90 px:
    acortar las líneas o sacar el punch-in de ese tramo.
  - No poner un texto grande en cada frase: palabras sueltas cada 20-30 s, no dos seguidas en menos de 4 s.
  - Planos con corte seco. Textos palabra por palabra con la voz (`chica_t` y `grande_t` como lista; la gigante con
    un pop de 3 cuadros) y salida seca apenas termina la frase: si falta `hasta`, plan.py lo pone donde termina la voz
    de la última palabra. El subtítulo se esconde con `titulo`, `frase`, `palabra` y `apilado`; en un stock con
    título vuelve cuando el título sale (`hasta`) y sigue hasta que entra la primera palabra.
- **Hook (primeros 15-30 s):** montaje: un plano de stock cada 1-1,5 s, casi todos con un pedazo de pregunta en
  pantalla; él aparece poco y con punch-in. Efecto en casi cada cambio. **Leandro 19/10/26 ("se queda demasiado tiempo
  la pregunta; tiene que ser más dinámico"):** cada texto del hook dura 1,5 s como mucho desde su primera palabra
  (`TOPE_PREGUNTA`, Estilo.tsx lo corta igual) y sale apenas termina la frase; una pregunta larga se parte en pedazos
  de 2 a 5 palabras, cada uno sobre otro plano de stock (o el set con punch-in); ningún plano del hook dura más de 2 s
  (`TOPE_PLANO_HOOK`). `HOOK_FIN` = segundo en que termina el montaje. plan.py imprime `hook 0-X: N cambios` y avisa
  si un texto o un plano pasa el tope. Muestra v3: 17 cambios en 22,8 s, textos de 0,8 a 1,5 s.
- **Ritmo del cuerpo:** 14,5 a 16 cambios de plano por minuto (Vyaw 14,5; la muestra con 17,7 se juzgó apurada) (cuenta jump cuts, b-roll y punch-in), 45 a 55 % del tiempo sin su
  cara, plano mediano ~3 s. Punch-in alternando 1,0 y 1,2 en los jump cuts y en pausas entre frases. `plan.py` imprime
  `ritmo:` con los dos números: ajustar hasta que caigan en rango. Para bajar cambios sin perder stock: un clip
  largo con el título que se va (`hasta`) en vez de dos planos; un punch-in que termine en el borde de un b-roll.
- **Subtítulo:** siempre, Montserrat Black 70 px, MAYÚS, blanco, 3 palabras por bloque, centro en y 904, sin animación;
  resaltado amarillo #F6D408 raro (~0,4/min, `CLAVE`).
- **Look:** ajuste suave solo en la cámara (`LOOK` en Estilo.tsx: contraste y saturación +5 %, sepia 0,06 = un poco
  más cálido), del spec `color.ajuste_crudo`. El stock queda como viene. Si el crudo ya es cálido, bajar la sepia.
- **Sonido:** cama instrumental siempre (`musica.py elegir`, 15,5 LU bajo la voz); ~11-14 efectos/min del banco de
  Tiago pegados a cortes y textos (clic, pop, golpe, whoosh), respetando `revisar_efectos`.

## B-roll gratis
- **Con navegador (Pexels, licencia libre, uso comercial, sin atribución):** buscar en pexels.com/es-es/buscar/videos/<tema>/.
  Las páginas de Pexels y Pixabay dan 403 a curl, pero dentro de pexels.com (consola o `javascript_tool`)
  `fetch('/download/video/<id>/', {method: 'HEAD'}).then(r => r.url)` devuelve la URL de `videos.pexels.com`, y esa sí
  baja con `curl -L -o <T>/broll/<tema>_<n>.mp4 "<url>"`. Anotar nombre y URL en `<T>/broll/urls.tsv`.
- Temas: uno por cosa nombrada en el guion (profesiones, lugares, objetos) + genéricos para el hook (estudiantes,
  persona pensando, cuaderno, facultad). 2-3 clips por tema. Elegir con `$PY $S/hoja_broll.py "$T/broll" "$T/broll_hoja.jpg"`.
- `plan.py` corta cada clip (`desde`, largo del tramo + 0,5 s) y lo pasa a 1920x1080, a la cadencia del crudo, sin audio, bt709.
- **Sin navegador:** no inventar. Reemplazar el stock por tarjetas de texto: `broll` no aplica; usar `apilado` o
  `palabra` sobre el set, o una pregunta grande sobre fondo oscuro (sumar un `case` simple). Pierde algo de ritmo en el hook.

## Preferencias acordadas (valen antes que todo)
- Pedir OK antes de cada paso que no pidió. En el chat, la conclusión en una línea y máximo 3 viñetas; tablas a archivo.
- Muestra de 20 a 30 s antes del video entero (como en `edicion-youtube`).
- Lo que nombra, se ve en ese momento ("esta página", "mirá": la cosa real, no una gráfica que la describa).
- No sacar frases enteras para acortar; tropiezos y tomas falsas sí.
- Medir contra la referencia antes de mostrar: él no tiene que encontrar lo que un script mide.

## Paso a paso
Variables:
```bash
S=~/.claude/skills/edicion-estudiar-con-manu/scripts; Y=~/.claude/skills/edicion-youtube/scripts
PY=~/.local/share/demucs-venv/bin/python; B=~/.claude/skills/analizar-edicion/base/comun.py
T="<carpeta del cliente>/03-produccion/<AAAA-MM-DD> estudiar-con-manu <tema>"
```
0. **B-roll:** bajarlo a `$T/broll/` (sección B-roll gratis) y armar la hoja para elegir.
1. **Crudo, HDR y carpeta:** `bash $S/preparar.sh "$T" <crudo>`. Mira el crudo con `comun.py info`; si es HDR
   (`arib-std-b67` o `smpte2084`) lo pasa a SDR bt709 con `comun.py sdr` (VideoToolbox, `crudo/crudo_sdr.mov`) y
   avisa: decírselo a Leandro. También avisa si el crudo no es 1920x1080.
2. **Transcribir (Groq):** `python3 $Y/transcribir.py "$T"`. Leer con `$PY $Y/palabras.py "$T" texto [t0 t1]` y
   buscar con `buscar "frase"`. Nunca `--local` salvo que Groq falle (y de a uno).
3. **Cortes:** en `$T/plan.json`: `tramo`, `sacar` (errores, muletillas, repeticiones, arranques en falso),
   `pausa_max` 0,5, `respiro` 0,3, `saltos_crudo` "auto". Después:
   ```bash
   $PY $Y/cortar.py "$T" && $PY $Y/control_cortes.py "$T"     # control obligatorio: sale 1 con un ❌
   ~/.venvs/mlx-whisper/bin/python $Y/repeticiones.py "$T"   # lo dicho dos veces (se corrigió): queda solo la última toma
   $PY $Y/clics.py "$T/tmp/voz.wav" <segundos de las uniones>   # (los "sal" de tmp/cortes.json)
   ```
   **Sin huecos al entrar Manu (Leandro 19/10/26):** escuchar el pase del hook a la cara; un silencio > 0,3 s ahí se
   nota como "pausa muy grande". Medirlo con RMS, no con Whisper (Errores conocidos, v6).
   **Si lo dice dos veces seguido, se equivocó (Leandro 19/10/26):** `repeticiones.py` re-escucha el corte en tramos de
   3 s, uno cada 1,5 s (Whisper sobre el crudo entero, y hasta en tramos de 8 s, borra la repetición: así se escaparon
   "si querés, si querés" y "cómo podés, cómo podés" en el ARRANQUE y Leandro lo marcó dos veces) y lista cada frase repetida con su contexto. La que quedó
   trunca o se dice igual de nuevo: sacar la PRIMERA toma ("después de este video, literalmente después de este
   video", "para el banco, para el banco principal", "un un"). Las repeticiones a propósito (enumeración, anáfora)
   quedan y se anotan en CONTROL.md. Revisar también que el tramo arranque en la primera palabra de la frase (no
   perder el "Si" del arranque) y que la primera frase se diga UNA vez: el arranque es donde más se traba Manu.
   Al final se corre también sobre el video terminado (`repeticiones.py "$T" --wav salida/<video>.mp4`) y se leen
   todas las que da: cualquiera que no sea a propósito se corrige antes de entregar.
   **Con un ❌ no se sigue:** mover el borde al silencio real (copiar `tmp/piezas.json` al plan como `"piezas"` y
   retocarlo), otra toma o sacar esa parte; cortar y control de nuevo. Los 🟡 se escuchan; las hojas
   `control/cortes/informe/pares_*.jpg` se miran siempre.
4. **Cara:** `$PY $Y/caras.py "$T"` (la usan el zoom y la altura del subtítulo).
5. **Plan:** reescribir `$T/plan.py` para este guion (recursos con `que_se_ve`, zoom, efectos, clave y, si va, música
   de `musica.py elegir`) con los segundos de `$T/palabras.txt`, y correrlo (`$PY "$T/plan.py"`) hasta que no queden
   errores ni avisos. Si hay música: `musica.py registrar <tema> --video "<nombre>" --skill edicion-estudiar-con-manu --ruta "$T"`.
6. **Render y control:** `bash $S/render.sh "$T" "<nombre>"` (con `run_in_background`; espera turno y regulador solo).
   `CONTROL.md` todo en verde (1920x1080, cps del crudo, bt709, -14 LUFS, celular 1280x720, música, cortes sin ❌ sobre el
   render final); si no, no se muestra. Mirar `salida/<nombre>-hoja.jpg` y lo de la lista (c) de `LISTA_COMUN.md`
   que se mira a ojo (`analizar-edicion/kit/tira.py` en cada zoom y recurso, `pares_*.jpg`).
7. **Juez** (abajo) y **entrega:** `salida/<nombre>.mp4` y la copia de `salida/para ver en el celular/`. Si la
   carpeta está en Descargas, moverla a la del cliente (`03-produccion`) y dejar un enlace oculto.

## Correcciones
- Cambió solo la música o los efectos: `plan.py` y `bash $S/render.sh "$T" "<nombre>" --solo-mezcla`.
- Cambió un recurso, un zoom o el subtítulo: `plan.py` y `render.sh` (sin `--solo-mezcla`).
- Cambió el corte: pasos 3 a 6 de nuevo (las palabras y la cara se recalculan con el corte nuevo).

## Juez antes de mostrar
Antes de mostrarle una versión, el juez de `analizar-edicion/juez/juez.md` (un `trabajador` por versión, con las
hojas de `hojas_juez.py`). Usalo como lista de errores, no como nota: arreglá los errores que marca con segundo y lo
visto, y volvé a juzgar (hasta 2 vueltas) sin preguntarle. La nota sola no decide nada (en la prueba ciega del 19/10
erró 3,5 puntos de media en casos nuevos). Se muestra con la lista de lo que quedó.

## Errores conocidos
(Ir sumando: fecha, qué pasó, cómo se evita. Los de todos los estilos ya están en `LISTA_COMUN.md` (b).)
- Whisper adelanta la primera palabra de una frase hasta 0,3 s: para elegir un borde, `energia.py` o `saltos.py` de
  edicion-youtube, no solo el segundo de la palabra.
- Un enlace roto en `proyecto/public/media` rompe el bundle: correr `cortar.py`.
- 19/10/26 (muestra): sacar una repetición corta ("Sí. Sí,") con `sacar` dio ❌ dos veces en control_cortes (las dos
  palabras van pegadas y Whisper las ubica mal). Si una repetición de 1 palabra no sale limpia, dejarla.
- 19/10/26 (muestra v2): preguntas de 2,4 a 4,2 s sobre un mismo plano en el hook ("ELEGIR UNA CARRERA QUE
  ¿TE APASIONE?" 4,2 s). Leandro: "se queda demasiado, más dinámico". Ahora tope de 1,5 s por texto y 2 s por plano
  en el hook (plan.py avisa, Estilo.tsx corta).
- 19/10/26: Whisper juntó una repetición ("terminar dedicándome. Terminar dedicándome") en una sola palabra de 2,3 s
  ("dedicándome" 16,38-18,70). Una palabra que dura más de ~1 s es sospechosa: re-transcribir ese trozo partido en
  los silencios (energia.py) y corregir `palabras/crudo.json` antes de cortar, o el subtítulo pierde palabras.
- 19/10/26 (v4): salida a 30 cps con el crudo a 23,976: 1 cuadro repetido cada 5, Manu "se queda quieto" (0:06).
  Ahora `"fps": "crudo"` en plan.json y FPS leído de `tmp/cortes.json` (sección Cadencia).
- 19/10/26 (v4): la pieza terminaba en el segundo de fin de Whisper ("comunica" 21,94) y se comía la cola de la
  palabra (voz hasta 22,08). El fin de pieza va en el silencio medido (RMS < -50 dB), no en el `end` de Whisper;
  retocar `piezas` en plan.json. El texto en pantalla dice lo que se oye ("COMUNICAR"), no lo que uno supone
  ("COMUNICACIÓN"); Leandro lo leyó así, 19/10/26.
- 19/10/26 (v6, Leandro: "en el 0:04 hace la intro bien y cuando se lo ve a él hay una pausa muy grande"): entre
  "apasione." y "Te voy a contar" había 0,9 s de silencio y `pausa_max` no lo sacó porque Whisper puso "Te" adentro
  del silencio (la palabra empezaba 0,8 s antes de la voz). Ahora, en el pase del hook a la cara de Manu (y en cada
  unión del arranque), medir el silencio real con RMS (< -50 dB, cada 20 ms) y no con los segundos de Whisper; si pasa
  de 0,3 s, partir la pieza en `piezas` de plan.json (v7: 7,549-10,70 + 11,30-15,766). Ojo: los tiempos de plan.py
  son de SALIDA: todo lo que viene después del corte se corre lo que se sacó (incluidas las listas `"t"` de
  apilados y frases), y lo que caía adentro se pega al borde.
- `drawtext` no está en el ffmpeg de la Mac: los rótulos de hojas van con PIL (como `hoja_broll.py`).

## Tanda: mismo estilo pero distinto (19/10/26)
Si son 2 o más videos del mismo cliente, seguir `~/.claude/skills/analizar-edicion/piezas/VARIEDAD_TANDA.md`: mismo
estilo (letra, paleta, caja), pero cada video con su propio hook, orden de arranque, orden de pantallas, color
dominante, fotos y música, asignados en una tabla antes de editar el primero.
