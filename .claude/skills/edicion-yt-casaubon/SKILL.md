---
name: edicion-yt-casaubon
description: "Edita un crudo para YouTube 16:9 del canal de Manu Casaubon: subtítulo blanco en 2 pesos que se mueve alrededor de la cara, tarjetas oscura/crema, título 3D detrás de la cabeza. Usar con \"editá como Manu Casaubon\", \"video de YouTube de Manu\". NO usar para: anuncios (edicion-casaubon), Estudiar con Manu."
---

# Edición Manuel Casaubon (YouTube 16:9): del crudo al video

## Metadata
- **Dominio:** edición de video horizontal 16:9 para YouTube (1920x1080 a 30 cps).
- **Stack:** base común (`~/.claude/skills/analizar-edicion/base/`: `comun.py`, `plantilla-16x9`) · corte de
  `edicion-youtube/scripts` (transcribir, cortar, control_cortes, clics, caras, bundle) · Python
  `~/.local/share/demucs-venv/bin/python` · ffmpeg · Groq · Remotion 4.0.530 (node_modules de `edicion-heras`).
- **Origen:** 2026-10-19, armada con `nuevo_estilo.py --formato 16x9`. Análisis:
  `~/Claude-bases/2026-10-19 analisis edicion formatos YouTube Manu/casaubon/` (`ANALISIS.md`, `spec.json`, `hoja_resumen.jpg`).
- **Letras:** `Inter.ttf` variable (opsz 32 = Inter Display; 300 fina, 800-900 negrita) e `InstrumentSerif-Italic.ttf`,
  en `remotion/public/fuentes/` (gratis, OFL).
- **Muestra hecha:** `~/Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-19 formatos YouTube/casaubon/`
  (`plan.py` = el `plan_ejemplo.py` de acá; `ESTADO.md` con el diseño segundo a segundo).

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `estilo.json` | Los valores de la base 16:9 y lo que cambia para Manuel Casaubon (con el porqué en `cambios`). |
| `referencia/estilo.md` | Lo medido del creador: qué lo hace reconocible, recursos firma, números contra la base. |
| `scripts/preparar.sh` | Arma `<T>` con la forma de edicion-youtube, pasa el crudo HDR a SDR y copia Remotion y `plan.py`. |
| `scripts/plan_cortes_ejemplo.json` | El `plan.json` de cortes (tramo, sacar, pausa_max 0,5, respiro 0,3). |
| `scripts/plan_ejemplo.py` | El plan de la muestra (subtítulos, tarjetas, oscuras, título, destellos, zoom, música) que escribe `datos.json`: se reescribe el diseño (arriba) para cada guion; el motor (abajo) queda. |
| `scripts/persona.py` | Recorte de Manu (Vision, local) para el título detrás de la cabeza: `proyecto/public/media/persona/`. |
| `scripts/render.sh` | Render, voz, música, mezcla, entrega bt709 + copia del celular, hoja y tarjeta de control. |
| `remotion/src/Estilo.tsx` | Cámara con zoom (curva/empuje/suave/punch) y oscuridad, subtítulo de 2 pesos, `tarjeta`, `oscura`, `titulo3d` (+ persona), `destello`. |
| `remotion/src/zona.ts` | Zona segura de YouTube. (`Subtitulos.tsx` de la base no se usa: el subtítulo es propio.) |

## Lo que viene de la base (no reescribir)
- **Corte de YouTube, no de anuncio** (`edicion-youtube/estilos/pizarra/estilo.md` sección 4): se sacan pausas largas,
  muletillas, errores, repeticiones y arranques en falso; no frases enteras. Respiro de 0,3 s; nada de pegar frases a
  0,1 s como en un anuncio. Los scripts se llaman desde `edicion-youtube`, no se copian.
- **Voz y mezcla** con `comun.py` (`voz`, `mezclar`, `nivelar`, `exportar(formato="16x9")`, `controlar(formato="16x9",
  cortes_yt=T)`): -14 LUFS, pico -1,5, música con ducking (Manu: 14,5 LU, `"lu"` en MUSICA), efectos del banco de Tiago.
- **Cámara:** el crudo entero a pantalla completa (sin recorte vertical), zoom desde el centro de la cara.
- **Zona** (`zona.ts`): título seguro 5 % (x 96 a 1824, y 54 a 1026), letra mínima 32 px y nada importante en la
  esquina inferior derecha (desde x 1440 y desde y 756): la tapan la barra, la marca del canal y la pantalla final.
- Si Manuel Casaubon cae fuera de un rango, cambiar el valor en `estilo.json` (y en el componente) y anotarlo en `cambios`.

## Lo propio de Manu Casaubon (detalle y números en `referencia/estilo.md` y `estilo.json`)
- **Subtítulo de 2 pesos, no siempre:** bloques `(lugar, fina, negrita)` en `SUBS` de plan.py. Fina Inter 300 ~92 px
  arriba, negrita Inter 800 ~136 px abajo (apretada -0,045 em), blanco sin caja. Lugar `izq` / `der` (columnas de 640 px
  a los lados de la cara, y 230) o `abajo` (centro x 900, base y 975). En columna, una frase larga se parte en 2
  renglones para no achicar la letra. 2-4 palabras por línea: si una línea no entra al 80 % de su tamaño, plan.py da
  error y hay que partir el bloque en dos (juez 19/10/26: bloques de 6-7 palabras salían a 65 px). Cada palabra entra a su segundo (Whisper +0,3 s) con fundido + desenfoque
  0,25 s y halo blanco breve. plan.py mide con la letra real (PIL) y avisa si pisa la cara con el zoom: cambiar de
  lugar o bajar el zoom. Dejar tramos sin subtítulo (en sus videos hay 20-60 s sin nada).
- **Tarjeta lisa** (`TARJETAS`): fondo oscura #2A2524 o crema #E4CCB9, 2-3 líneas: fina (izq), negrita MAYÚS 170 px
  (centro), serif itálica de remate 140 px (der); cada línea entra a su segundo. Corte seco o con destello.
  Varias seguidas alternan oscura / crema (0,9-1,4 s cada una).
- **Cámara oscura** (`OSCURAS`): brillo 45 % + desenfoque 6 px y 2-4 palabras MAYÚS 120 px al centro, palabra a palabra.
- **Título 3D detrás de la cabeza** (`TITULO`, solo en el hook): `persona.py <T> t0 t1` primero; MAYÚS 180-230 px en
  perspectiva, una palabra celeste; la persona va encima, dentro del mismo zoom que la cámara. La cabeza puede tapar
  el pie de las letras o el borde de una palabra, nunca una letra entera (juez 19/10/26: "RESIST NCIA" no se leía).
  Si la palabra es larga, un renglón arriba (`"junto": true` en la 2.ª línea) con la cabeza cortando solo el pie.
  `plan.py` avisa si la persona tapa más de la mitad de una letra o si el título sale del cuadro.
- **Zoom** (`ZOOM`): casi todos los tramos con uno. `curva` (1 -> z con entrada 0,4-0,5 s o 2,3 s, vuelve en 3,2 s),
  `empuje` lineal (1,09-1,2 en 5-11 s), `punch` fijo entre cortes. Bordes en cortes.
- **Destello** (`DESTELLOS`): 0,5 s centrado en el cambio de plano, 1-2 por video corto, con whoosh suave a -24 dB.
- **Música:** cama tonal suave sin batería ~86 BPM (`musica.py elegir`), 14,5 LU bajo la voz desde el arranque.
- **Look:** el del crudo (cálido ámbar, es de rodaje). Sin cubo.

## Preferencias acordadas (valen antes que todo)
- Avanzar solo hasta terminar, sin pedir OK (19/10/26); nunca mandar nada al cliente sin su OK. En el chat, la conclusión en una línea y máximo 3 viñetas; tablas a archivo.
- Muestra de 20 a 30 s antes del video entero (como en `edicion-youtube`).
- Lo que nombra, se ve en ese momento ("esta página", "mirá": la cosa real, no una gráfica que la describa).
- No sacar frases enteras para acortar; tropiezos y tomas falsas sí.
- Medir contra la referencia antes de mostrar: él no tiene que encontrar lo que un script mide.

## Paso a paso
Variables:
```bash
S=~/.claude/skills/edicion-yt-casaubon/scripts; Y=~/.claude/skills/edicion-youtube/scripts
PY=~/.local/share/demucs-venv/bin/python; B=~/.claude/skills/analizar-edicion/base/comun.py
T="<carpeta del cliente>/03-produccion/<AAAA-MM-DD> yt-casaubon <tema>"
```
1. **Crudo, HDR y carpeta:** `bash $S/preparar.sh "$T" <crudo>`. Mira el crudo con `comun.py info`; si es HDR
   (`arib-std-b67` o `smpte2084`) lo pasa a SDR bt709 con `comun.py sdr` (VideoToolbox, `crudo/crudo_sdr.mov`) y
   avisa: decírselo a Leandro. También avisa si el crudo no es 1920x1080.
2. **Transcribir (Groq):** `python3 $Y/transcribir.py "$T"`. **Audio aparte o .mov con el audio corrido** (el
   `crudo.mov` de Manu traía el audio arrancando en 4,883 s): sincronizar con correlación cruzada (voz del audio
   aparte contra la del video), meter el desfase con `adelay` (silencio al inicio: `-af adelay=<ms>:all=1`) para que
   el audio arranque en 0, y transcribir eso: así la transcripción queda en tiempo de video. Si ya se transcribió
   corrido, sumar el desfase a las palabras (`palabras/crudo_video.json`) y apuntar `plan.json` `"palabras"` ahí. Leer con `$PY $Y/palabras.py "$T" texto [t0 t1]` y
   buscar con `buscar "frase"`. Nunca `--local` salvo que Groq falle (y de a uno).
3. **Cortes:** en `$T/plan.json`: `tramo`, `sacar` (errores, muletillas, repeticiones, arranques en falso),
   `pausa_max` 0,5, `respiro` 0,3, `saltos_crudo` "auto". Después:
   ```bash
   $PY $Y/cortar.py "$T" && $PY $Y/control_cortes.py "$T"     # control obligatorio: sale 1 con un ❌
   ~/.venvs/mlx-whisper/bin/python $Y/repeticiones.py "$T"   # lo dicho dos veces (se corrigió): queda solo la última toma
   $PY $Y/clics.py "$T/tmp/voz.wav" <segundos de las uniones>   # (los "sal" de tmp/cortes.json)
   ```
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
   errores ni avisos. Antes, si hay título detrás de la cabeza: `$PY $S/persona.py "$T" <t0> <t1>`. La música se
   registra sola en `render.sh` (`musica.registrar`), así no se repite en otro video.
6. **Render y control:** `bash $S/render.sh "$T" "<nombre>"` (con `run_in_background`; espera turno y regulador solo).
   `CONTROL.md` todo en verde (1920x1080, 30 cps, bt709, -14 LUFS, celular 1280x720, música, cortes sin ❌ sobre el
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
- 19/10/26: el audio del `.mov` de Manu arranca 4,883 s después del video; sin corregir, todo queda corrido. Mirar
  `ffprobe -show_entries stream=start_time` del audio y del video, o correlación si el audio vino aparte (paso 2).
- 19/10/26: Whisper large viene ~0,3 s adelantado respecto a la voz real (medido con energía): plan.py suma
  `ADELANTO = 0.3` a las palabras del subtítulo. Y estira palabras sobre silencios: cortar.py no ve esas pausas;
  auditar silencios en `tmp/voz.wav`.
- 19/10/26: en las columnas izq/der una frase de 3-4 palabras a 136 px no entra al costado de la cara: se parte en
  renglones (plan.py) en vez de achicar a 70-80 px (se veía chico contra su referencia).

## Tanda: mismo estilo pero distinto (19/10/26)
Si son 2 o más videos del mismo cliente, seguir `~/.claude/skills/analizar-edicion/piezas/VARIEDAD_TANDA.md`: mismo
estilo (letra, paleta, caja), pero cada video con su propio hook, orden de arranque, orden de pantallas, color
dominante, fotos y música, asignados en una tabla antes de editar el primero.
