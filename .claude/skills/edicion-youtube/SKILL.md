---
name: edicion-youtube
description: "Edita videos horizontales 16:9 para YouTube (clases, webinars, largos) en el estilo \"pizarra\" de la clase 9: persona en marco a la derecha y pizarra con gráficos animados; entrega mp4, srt y capítulos. Usar con \"editá este video para YouTube\", \"como la clase 9\", \"pizarra con gráficos\"."
---

# Edición YouTube horizontal: del crudo al video con pizarra

## Metadata
- **Dominio:** edición de video horizontal 16:9 para YouTube (clases, webinars, videos largos).
- **Stack:** Python `~/.local/share/demucs-venv/bin/python` (numpy, Pillow) · mlx-whisper `~/.venvs/mlx-whisper/bin/python`
  (Groq de primera opción, clave en `~/.config/watch/.env`) · ffmpeg · Vision (swift) para la cara · Remotion 4.0.530
  (node_modules enlazados de `edicion-heras`) · fuentes Oswald + Inter.
- **Origen:** 2026-10-03. Sale de la clase 9 del curso "Máquina de Edición IA". La muestra sobre Andre Guevara la
  aprobó Leandro como base (`referencia/muestra-aprobada.md`).

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `scripts/` | Los pasos, de preparar a render (tabla abajo). |
| `remotion/` | La plantilla: cámara, pizarra y gráficos. `preparar.sh` la copia a cada video. |
| `estilos/pizarra/estilo.md` | **Reglas del estilo:** cuándo abrir la pizarra, cámara, transiciones, ritmo, colores, tamaños. |
| `estilos/pizarra/graficos.md` | **Cómo escribir cada gráfico en el plan**, con ejemplo y límites. |
| `estilos/pizarra/tema.json` | Colores, fuentes, textos, tamaños y geometría por defecto. |
| `estilos/pizarra/plan_ejemplo.json` | El plan de la muestra aprobada: el modelo para cada video. |
| `referencia/muestra-aprobada.md` | La muestra, el veredicto y lo que se corrigió. |
| `referencia/catalogo.jpg`, `referencia/hoja-muestra-aprobada.jpg` | Todos los gráficos armados; cuadros de la muestra. |

## Preferencias de Leandro
- **Escribirle corto:** lo importante primero, frases cortas, sin tablas en el chat.
- **Muestra antes del video entero.** No renderizar el entero sin su OK a la muestra.
- **Mostrarle videos con QuickTime:** `open -a "QuickTime Player" "<mp4>"` (el chat no le reproduce videos). Antes,
  mirar la hoja uno mismo: él no tiene que encontrar lo que se ve en una hoja.
- **Correcciones por tramo:** se toca solo lo que pidió; lo aprobado no se mueve.
- **Entrega en su cajón:** carpeta del cliente, `03-produccion` (clientes de la agencia: la ruta real
  `~/Desktop/el cliente/clientes/<cliente>/03-produccion`). Decirle en una línea dónde quedó.

## Primero: ¿el crudo es HDR? (17/10/26)
Antes de cortar, mirar el crudo: `ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer,pix_fmt -of default=nw=1 <crudo>`.
Si `color_transfer` es `arib-std-b67` (HLG del iPhone) o `smpte2084`, es HDR: sin convertir sale lavado y con la piel pálida.
Al decodificar el crudo usar `-hwaccel videotoolbox -hwaccel_output_format videotoolbox_vld` y
`-vf "scale_vt=color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,hwdownload,format=nv12,..."`
(`format=p010le` si el pix_fmt tiene "10"). Con VideoToolbox no endereza solo: si trae `rotation=-90`, sumar `transpose=clock` después del hwdownload. Ejemplo hecho: `edicion-casaubon/scripts/base.py` (busca "crudo HDR"). Avisarle a Leandro que vino en HDR.

## Pasos
```bash
S=~/.claude/skills/edicion-youtube/scripts; PY=~/.local/share/demucs-venv/bin/python; PYW=~/.venvs/mlx-whisper/bin/python
T=~/"Trabajo/1 Clientes/<cliente>/03-produccion/<AAAA-MM-DD> youtube <tema>"   # sin cliente: preguntar dónde
```
1. **Pedir lo que falta** (en un solo mensaje): crudo; guion (opcional, ayuda con los textos); cliente; colores,
   fuentes y nombre del canal, o "tema por defecto"; si quiere una duración o un tramo.
2. **Preparar:** `bash $S/preparar.sh "$T" "<crudo>"`. Ajustar `$T/proyecto/src/tema.json`: `colores` (un acento y
   a lo sumo un secundario), `fuentes` (el .ttf en `proyecto/public/fuentes/`), `textos` (canal, tema, nombre), `miles`.
3. **Transcribir:** `$PYW $S/transcribir.py "$T"`. Leer con `$PY $S/palabras.py "$T" texto [t0 t1]`.
4. **Cortes con ritmo de YouTube, no de anuncio** (`estilo.md` sección 4). En `plan.json`: `tramo`, `sacar`
   (errores, muletillas, repeticiones, arranques en falso), `pausa_max` 0,5, `respiro` 0,3, `saltos_crudo` "auto".
   Las improvisaciones que salen bien se quedan. `$PY $S/cortar.py "$T"`. Escuchar las uniones (`clics.py`). Si algo
   quedó mal, copiar `tmp/piezas.json` al plan como `"piezas"` y retocarlo.
   **Cortes (obligatorio, 08/10/26):** *"los cortes tienen que ser perfectos; si queda mal, no lo pongas"*.
   `$PY $S/control_cortes.py "$T"` audita cada unión (kit-cortes con voz, texto y el crudo como fuente; también los
   saltos del crudo y los bordes de `aire_despues`) y sale con código 1 si hay un ❌. **Con un ❌ no se renderiza ni se
   entrega:** mover el borde al silencio real (`"piezas"` a mano), otra toma o sacar esa parte; cortar.py y control de
   nuevo. Los 🟡 se escuchan; las hojas `control/cortes/informe/pares_N.jpg` se miran siempre.
5. **Cara:** `$PY $S/caras.py "$T"`.
6. **Plan de escenas:** `escenas` y `capitulos` en `plan.json` (`estilo.md` sección 1 y `graficos.md`). Buscar
   tiempos con `$PY $S/palabras.py "$T" buscar "frase"`. `$PY $S/armar.py "$T"` hasta que no queden avisos (o
   explicar los que quedan).
7. **Revisar cuadros sueltos:** `zsh $S/bundle.sh "$T"` y `$PY $S/hoja_stills.py "$T" "$T/tmp/revision.jpg" <cuadros>`
   (cada pizarra ya armada y cada transición). Mirarla. Después, `rm -rf "$T/tmp/bundle"`.
8. **MUESTRA en movimiento de 20 a 30 s** con una pizarra entera y su ida y vuelta:
   `zsh $S/render.sh "$T" muestra <desde> <hasta>` (segundos de salida). Mirar `salida/muestra-hoja.jpg`, abrirla en
   QuickTime y esperar OK.
9. **Video entero:** `zsh $S/render.sh "$T" final` con `run_in_background` (75 s tardan ~40 s). Mirar
   `salida/final-hoja.jpg` y las transiciones con `tira.py` del kit de analizar-edicion.
10. **Correcciones POR TRAMO.** Anotar cada pedido: segundos, qué cambia y qué no se toca. Cambiar `plan.json` (o
    `tema.json`), `armar.py`, y `zsh $S/render.sh "$T" tramo-<mm-ss> <desde> <hasta>`: mostrar solo ese tramo. Si el
    error vuelve, buscar la causa (aviso de armar.py, `proyecto/src/datos.json`, cuadro suelto) antes de reintentar.
    Con todo aprobado, render entero de nuevo.
11. **Entrega:** `salida/final.mp4` (1080p, -14 LUFS: lo imprime audio.py), `salida/subtitulos.srt` y
    `salida/capitulos.txt` (para pegar en la descripción de YouTube).

## Scripts
| script | qué hace | cómo se llama |
|---|---|---|
| `preparar.sh` | Arma `T`: crudo enlazado, proyecto Remotion, `tema.json` y `plan.json` de ejemplo. Nunca pisa. | `bash $S/preparar.sh "$T" <crudo> [estilo]` |
| `transcribir.py` | Palabras con tiempos del crudo en `palabras/crudo.json`. Groq; si falla, mlx local solo. | `$PYW $S/transcribir.py "$T" [es] [--local]` |
| `palabras.py` | La transcripción con el segundo de cada palabra, o dónde aparece una frase. | `$PY $S/palabras.py "$T" texto [t0 t1]` / `buscar "frase"` |
| `cortar.py` | Corta según el plan: `tmp/cortado.mp4`, `voz.wav`, `cortes.json`, `piezas.json`. | `$PY $S/cortar.py "$T"` |
| `control_cortes.py` | Control de cortes obligatorio (kit-cortes): informe en `control/cortes/informe/`; código 1 si hay ❌. | `$PY $S/control_cortes.py "$T" [--video salida/final.mp4]` |
| `repeticiones.py` | Lo dicho dos veces seguido (se corrigió): re-escucha el corte en tramos de 3 s (uno cada 1,5 s; con 8 s se escapaban) y lista cada repetición con contexto; código 1 si hay. Sacar la primera toma. | `~/.venvs/mlx-whisper/bin/python $S/repeticiones.py "$T"` (y `--wav salida/<video>.mp4` sobre el terminado) |
| `saltos.py` | Saltos que ya trae el crudo (lo usa cortar.py). | `$PY $S/saltos.py <video> <t0> <t1>` |
| `energia.py` | Energía cada 10 ms, para elegir un corte a mano. | `$PY $S/energia.py <video> t0-t1` |
| `caras.py` (+ `caras.swift`) | La cara por cuadro (Vision) en `tmp/caras.json`. | `$PY $S/caras.py "$T" [cada=2]` |
| `armar.py` | Plan a `proyecto/src/datos.json` (cámara, pizarras, laterales en cuadros), srt, capítulos y avisos. | `$PY $S/armar.py "$T"` |
| `bundle.sh` | Bundle de Remotion en `tmp/bundle` con el video copiado. | `zsh $S/bundle.sh "$T"` |
| `hoja_stills.py` | Cuadros sueltos en una hoja; con `--comp Catalogo`, todos los gráficos. | `$PY $S/hoja_stills.py "$T" <hoja.jpg> [--comp Catalogo] [cuadros]` |
| `render.sh` | Bundle, render, audio, hoja de 12 cuadros (`salida/<nombre>-hoja.jpg`) y limpieza. | `zsh $S/render.sh "$T" <nombre> [desde hasta]` |
| `audio.py` | Voz a -14 LUFS y mux (lo llama render.sh). | `$PY $S/audio.py "$T" <mudo.mp4> <salida.mp4> [desde hasta]` |
| `clics.py` | Busca clics en las uniones del audio. | `$PY $S/clics.py "$T/tmp/voz.wav" <t_union> ...` |
| `comun.py` | Funciones compartidas (palabras, tiempos, alinear frases). | módulo |

## Plan (`<T>/plan.json`)
Tiempos en segundos del **crudo** o `"palabra~segundo"`. Modelo: `estilos/pizarra/plan_ejemplo.json`.

| clave | qué es |
|---|---|
| `crudo`, `palabras` | Rutas dentro de `T` (las deja preparar.sh). |
| `tramo`, `sacar` | Qué parte del crudo y qué se saca adentro: `[ini, fin]`, `[[a, b], ...]`. |
| `pausa_max`, `respiro` | Pausas de más de 0,5 s quedan en 0,3 s. |
| `fps` | Cadencia de `cortado.mp4` y `cortes.json`: 30 por defecto, un número o `"crudo"` (la del crudo; edicion-estudiar-con-manu la usa: 23,976 llevado a 30 repite 1 cuadro de cada 5, Leandro 19/10/26). |
| `saltos_crudo` | `"auto"` (detectar), lista de segundos o `[]`. |
| `piezas` | Opcional, a mano: `[{desde, hasta, aire_despues?}]`. Reemplaza tramo y sacar. |
| `capitulos` | `[{t, titulo}]`: 3 o más, de 10 s o más; el primero pasa a 0:00. |
| `escenas` | `completa` y `pizarra`, con gráficos y laterales: `graficos.md`. `"seguida": true` encadena una pizarra con la anterior. |

## Parámetros (`tema.json`)
El de cada video es `<T>/proyecto/src/tema.json` (copia de `estilos/<estilo>/tema.json`): se cambia ahí.
- `colores`: fondo, tinta, tenue, línea, tarjeta, acento, acento_suave, secundario.
- `fuentes`: título (Oswald 600) y texto (Inter); archivo en `public/fuentes`. armar.py mide con estos archivos.
- `textos`: canal y tema (encabezado), nombre del presentador (en el marco). `miles`: separador.
- `tamanos`: normal y mínimo de cada texto (tabla en `estilo.md` sección 7).
- `pizarra`, `marco`, `laterales`: geometría en px de 1920 x 1080.
- Movimiento: `transicion_s` 0,73 · `pegar_a_salto_s` 0,35 · `punch_in` 1,07 · `deriva_zoom` 0,02 ·
  `seguimiento_suavizado_s` 0,6 · `fundido_final_s` 0,6.
- Encuadre del marco (fracciones del alto del marco; manda el aire, ver `estilo.md` sección 2): `aire_arriba_marco`
  0,12 (planos normales) · `aire_arriba_alterno` 0,085 (alternos: el punch-in) · `aire_min_marco` 0,06 ·
  `aire_max_marco` 0,15 · `cara_max_en_marco` 0,5 (solo si el aire lo permite) · `ojos_en_marco` 0,42 ·
  `pelo_sobre_cara` 0,32 · `marco_escala_max` 1,25. armar.py imprime el aire estimado de los planos con marco.
- `imagen`: brillo, contraste, saturación.

## Estilos
| estilo | qué es |
|---|---|
| `pizarra` | Clase 9: completa + pizarra clara a la izquierda con gráficos y persona en marco a la derecha. |

Se elige con el tercer argumento de `preparar.sh` (por defecto `pizarra`). Para sumar uno: carpeta
`estilos/<nombre>/` con `estilo.md` (reglas), `tema.json`, `plan_ejemplo.json` y sus componentes en `remotion/src/`
(si los gráficos cambian, su `graficos.md` y el chequeo de medidas en armar.py). Una fila nueva en esta tabla.

## Problemas conocidos
- **Groq bloqueado por límite de gasto:** transcribir.py cae solo a mlx-whisper local (large-v3-turbo, ~9 s para
  215 s de audio). `--local` saltea Groq.
- **Cámara muy cerca** (la cabeza toca el borde de arriba del crudo): armar.py deja 8 a 15 % de aire con relleno
  arriba (color del fondo del crudo) y la cara queda más grande que `cara_max_en_marco` (lo imprime). Es lo
  esperado: no achicar más, queda la persona hundida.
- **Whisper adelanta la primera palabra** de una frase (hasta 0,3 s): para elegir el inicio de un tramo, mirar la
  energía (`energia.py`) o un salto del crudo (`saltos.py`), no solo el segundo de la palabra.
- **Disco:** cada bundle de Remotion copia `public/` a `$TMPDIR`. Usar `render.sh` (borra el bundle y los
  `$TMPDIR/remotion-*` nuevos), no `npx remotion render` suelto. Después de `hoja_stills.py`, borrar `tmp/bundle`.
- **Enlace roto en `proyecto/public/media`** rompe el bundle: bundle.sh frena; correr cortar.py.
- **Fuentes:** `package.json` lleva `"sideEffects": ["*.css", "./src/fuentes.ts"]`; sin eso sale en Times.
- **Un `T` viejo no recibe arreglos de la skill:** preparar.sh no pisa `proyecto/src/`. Para traer un arreglo, copiar
  ese archivo a mano.

## Verification
- [ ] armar.py sin avisos (o cada uno explicado).
- [ ] Hoja de revisión mirada: textos sobre el mínimo, nada se sale, cara entera con aire en el marco.
- [ ] Muestra de 20 a 30 s aprobada antes del video entero.
- [ ] Cada elemento entra con su palabra; la pizarra nunca queda vacía más de 1 s; el remate queda quieto 1,5 s.
- [ ] Nada inventado: cada número y nombre en pantalla se dice en el audio (o está en el guion).
- [ ] Uniones limpias (clics.py), sin palabras cortadas ni pausas de anuncio.
- [ ] `control_cortes.py` sin ❌ sobre las piezas del render final; 🟡 escuchados y hojas de pares miradas.
- [ ] mp4 1920 x 1080 a 30 fps; audio.py dice -14 LUFS, pico de -1,5 o menos y loudnorm lineal.
- [ ] `subtitulos.srt` y `capitulos.txt` (3 o más, de 10 s o más, el primero en 0:00).
- [ ] Entrega en `03-produccion` del cliente; bundle y `$TMPDIR/remotion-*` borrados; una línea a Leandro con la ruta.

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
