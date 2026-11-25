---
name: edicion-llamada
description: "Edita un clip de podcast o llamada como \"Llamada partida\" (Naza Gamero): dos ventanas de videollamada apiladas sobre fondo negro, subtítulo de app y pantallas de interfaz oscura con acento naranja. Usar con \"estilo llamada\", \"formato llamada de Naza\". NO usar para entrevista de Manu (edicion-yt-entrevista)."
---

# Edición Llamada partida (Naza Gamero): del crudo al video

## Metadata
- **Dominio:** edición de video vertical (Reels / anuncios).
- **Stack:** base común (`~/.claude/skills/analizar-edicion/base/`: `comun.py`, esta plantilla) · motor de cortes de
  `edicion-heras` · ventanas con `scripts/ventanas.py` (OpenCV Haar) · Python `~/.local/share/demucs-venv/bin/python` ·
  ffmpeg · Groq · Remotion 4.0.530 (node_modules de `edicion-heras`).
- **Origen:** 2026-10-19, armada con `nuevo_estilo.py`. Análisis:
  `~/Claude-bases/2026-10-19 analisis edicion formatos IG Manu/_analisis/por_video/20261010_DeVJG3uPDch.md`.
  Prueba: `~/Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-19 formatos IG/C llamada - 01 metodologia AREI/`.

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `estilo.json` | Los valores de la base común y lo que cambia para Llamada partida (Naza Gamero) (con el porqué en `cambios`). |
| `referencia/estilo.md` | Lo medido del creador: qué lo hace reconocible, recursos firma, números contra la base. |
| `scripts/ventanas.py` | `medir`: proxies 960x540 + caras (Haar) de los tramos; sin nada: `media/manu.mp4` y `media/conductor.mp4` (950x630, 48 cps; tamaño por ventana con 'tam') desde la fuente, voz, música, palabras, encuadre. |
| `scripts/preparar.sh` | Arma `<T>/llamada/` (Remotion con node_modules enlazados) y corre `ventanas.py`. |
| `scripts/plan_ejemplo.py` | El plan de la prueba AREI: título del hook, nombres, pantallas con tiempos sacados de `palabras.json`; chequea largo y separación. |
| `scripts/render.sh` | Render, mezcla, entrega bt709 + copia del celular y tarjeta de control (sale 1 si algo queda en rojo). |
| `remotion/src/Estilo.tsx` | Fondo, `Ventana` (+ `Indicador` de voz), título del hook, `Pantalla` (`FondoUI`, filas de letras, tarjetas, cadena con flechas, píldoras), `Entra` (blur + escala sin pasarse), `Tipeo`. |
| `remotion/src/Subtitulos.tsx` | Subtítulo de app: Arial 400 44 px mayúscula, sin sombra, cambio seco, centro y 810, apagado en pantallas. |
| `remotion/src/fuentes.ts`, `public/fuentes/` | Arial (de macOS) e Inter (de edicion-youtube). `zona.ts` queda de la base. |

## Lo que viene de la base (no reescribir)
Todo lo de `~/.claude/skills/analizar-edicion/piezas/LISTA_COMUN.md`: HDR, corte y voz, uniones, mezcla a -14,
música, efectos, subtítulo, zona, salida. Si Llamada partida (Naza Gamero) cae fuera de un rango, cambiar el valor en `estilo.json` y
anotarlo en `cambios`. Las funciones están en `analizar-edicion/base/comun.py` (`sdr`, `voz`, `mezclar`, `nivelar`,
`exportar`, `controlar`, `cortes`).
Cámara: acá NO hay cámara a pantalla completa (no se usa base.py de Casaubon): dos recortes fijos de la fuente.

## Lo propio de Llamada partida (Naza Gamero)
Medidas y porqué en `referencia/estilo.md`; valores en `estilo.json` (`cambios`).
- **Layout (vertical 1080x1920):** fondo #141215 (negro #010002 en el hook). Ventana A (el que habla) x 65-1015,
  y 150-780; ventana B (el otro, escuchando) y 800-1430; 950x630, radio 14 (desde la v2 del 19/10: con 950x370 quedaba
  el 40 % de abajo negro; caras siempre dentro de y 270-1248), sin borde ni sombra, nombre abajo a la
  izquierda (Inter 500 24 px), insignia azul de voz arriba a la derecha solo en la de quien habla. Nunca zoom ni paneo.
- **Pantallas de interfaz:** 4 por video de ~60-85 s, de 5,4-7,2 s, una cada 6-17 s de llamada, corte seco de entrada y
  salida, tapan todo (también el subtítulo). Fondo #0B090C con viñeta, luz arriba a la izquierda, brillo naranja abajo
  a la derecha y grano. Título tipeado naranja oscuro con barra naranja (y 300); tarjetas #19171A; acento #EB651E;
  cada elemento entra 0,2 s antes de su palabra con blur y escala (sin pasarse). Una pantalla puede volver al final
  ya armada (Naza vuelve al contador).
- **Hook:** copia de la frase de pago (la que cierra el clip) sobre negro, ventanas iguales, título de 2 líneas
  (Arial 56 px, y 285-395) que aparece por fundido en 0,15 s; las palabras del título las dice él.
- **Subtítulo:** de app, plano, entre las ventanas (centro y 810), mayúscula regular 44 px, cambio seco.
- **Sonido:** cama suave sin batería a 15,5 LU bajo la voz, hook sin música, cero efectos.
- **Ritmo:** saltos de pausa sin tapar (en una llamada se notan poco); lo denso está en las pantallas.

## Preferencias acordadas (valen antes que todo)
- Pedir OK antes de cada paso que no pidió. En el chat, la conclusión en una línea y máximo 3 viñetas; tablas a archivo.
- Lo que nombra, se ve en ese momento ("esta página", "mirá": la cosa real, no una gráfica que la describa).
- No sacar frases enteras para acortar; tropiezos y tomas falsas sí.
- Medir contra la referencia antes de mostrar: él no tiene que encontrar lo que un script mide.

## Paso a paso
Variables:
```bash
S=~/.claude/skills/edicion-llamada/scripts; H=~/.claude/skills/edicion-heras/scripts; PY=~/.local/share/demucs-venv/bin/python
B=~/.claude/skills/analizar-edicion/base/comun.py
```
1. **Crudo y carpeta.** `T=<carpeta del cliente>/03-produccion/<AAAA-MM-DD> llamada/<NN-tema>`.
   `python3 $B info <fuente>`: si dice `"hdr": true`, pasar los tramos a SDR antes (ventanas.py no convierte HDR).
   Después los pasos 2 y 3 de la sección A de `edicion-heras` (carpeta, transcripción con Groq).
2. **Corte y voz** con el motor de Heras: `cp $H/heras.py $H/tartamudeos.py $H/uniones.py "$T"/`. En `spec.py`, las
   opciones de fluidez v4 (líneas 17-24 de `$H/spec_ejemplo_agencia.py`) y `UNIONES_PAREJAS = True`; `BLOQUES` con el
   hook PRIMERO en el crudo (ver errores conocidos); `plan()` solo música, hook mudo; `MUSICAS` con una cama suave
   nueva de `musica.py elegir`. Si el crudo es solo audio armado de varios tramos de la fuente, `FUENTE_4K` y
   `TRAMOS_FUENTE = [(crudo desde, crudo hasta, sumar)]` en `spec.py`.
   ```bash
   cd "$T" && MUSICA=A $PY heras.py --solo-audio && $PY tartamudeos.py "$T" && $PY uniones.py "$T"   # los dos en 0
   ```
3. **Ventanas:** `$PY $S/ventanas.py "$T" medir` (proxies + caras, sugiere recortes; mirar los proxies en hoja con
   `vistazo.py` y probar el recorte en 2-3 cuadros sueltos antes de fijarlo: la caja de Haar es solo el centro de la
   cara). Elegir para B tramos donde el otro ESCUCHA (sin hablar), fuera de los que usa A. Poner `VENTANAS` en
   `spec.py` y `bash $S/preparar.sh "$T"` (~40 s; imprime cuadros esperados = reales).
4. **Plan:** reescribir `"$T"/llamada/plan.py` (pantallas con `que_se_ve`, título del hook, nombres). Los tiempos
   siempre con `t("frase", desde)` sobre `palabras.json` (ojo: si la frase está también en el hook, pasar `desde`).
   Correrlo hasta que no queden errores. Música: medir voz y `musica_bus.wav` con `ebur128` desde el fin del hook y
   bajarla con `volume` hasta 15,5 LU de diferencia. Si se vuelve a correr `preparar.sh`/`ventanas.py`, copia otra vez
   `tmp/musica_bus.wav` sin el ajuste: repetirlo antes del render.
5. **Render y control:** `bash $S/render.sh "$T"/llamada "<AAAA-MM-DD> <nombre>"` (run_in_background; --concurrency=2).
   Antes, cuadros sueltos con `npx remotion still <bundle> Estilo x.png --frame=N` del hook, la llamada y cada pantalla,
   en una hoja. `CONTROL.md` todo en verde; si no, no se muestra. Después `control/comparar.jpg` (12 cuadros de la
   prueba al lado de 12 de `videos/20261010_DeVJG3uPDch.mp4`).
6. **Juez** (abajo) y **entrega:** la copia de `salida/para ver en el celular/` y la ruta del original.

## Correcciones
- Cambió solo la música o los efectos: `bash $S/preparar.sh "$T" --solo-audio` (si cambió la música del motor),
  `plan.py` y `bash $S/render.sh "$T"/llamada "<nombre>" --solo-mezcla`.
- Cambió el corte: pasos 2 a 5 de nuevo (el plan se corre con las palabras nuevas).

## Juez antes de mostrar
Antes de mostrarle una versión, el juez de `analizar-edicion/juez/juez.md` (un `trabajador` por versión, con las
hojas de `hojas_juez.py`). Usalo como lista de errores, no como nota: arreglá los errores que marca con segundo y lo
visto, y volvé a juzgar (hasta 2 vueltas) sin preguntarle. La nota sola no decide nada (en la prueba ciega del 19/10
erró 3,5 puntos de media en casos nuevos). Se muestra con la lista de lo que quedó.

## Errores conocidos
(Ir sumando: fecha, qué pasó, cómo se evita. Los de todos los estilos ya están en `LISTA_COMUN.md` (b).)
- 19/10/26 · **Hook al final del crudo en el motor de Heras**: `Linea.sal()` de `heras.py` asume piezas con crudo
  creciente; con la copia del hook puesta al final del crudo todo mapeaba a 0 ("negative dimensions" en mezclar).
  Se evita poniendo la copia del hook PRIMERO en el crudo (crudo 0-7 = la frase de pago, 1 s de silencio, después el
  clip) y `TRAMOS_FUENTE` para volver a la fuente.
- 19/10/26 · **El Podcast 28 no es una cámara fija con 3 personas**: es el programa ya editado multicámara. Manu está
  solo en su plano (870-942 una sola toma); los conductores aparecen juntos solo cuando preguntan. La ventana B usa
  tramos donde el de verde escucha (reacción, no simultánea). Medir siempre con `ventanas.py medir` antes de recortar.
- 19/10/26 · **Recorte por la caja de Haar**: la caja de 274 px de la propuesta (Haar) cortaba pelo y mentón; la caja
  frontal mide solo el centro de la cara. Probar el recorte en cuadros sueltos y apuntar a la cabeza ~75 % del alto.
- 19/10/26 · **"Mayúscula 44 px" del análisis = tamaño de letra**: tomado como alto de mayúscula, el título llenaba
  los 950 px. El ancho medido de Naza (1209 px para 33 letras a 63) cierra con tamaño de letra.
- 19/10/26 · `ffprobe -count_frames` sobre un concat devuelve el número dos veces: leer el primero (`split()[0]`).
- 19/10/26 · **kit-cortes marca ❌ colas nasales bajo -48 dB**: la cola de "tienen" (a -50 dB) quedaba cortada con
  `UMBRAL_DB = -48` y el control dio ❌ (unión 0,047 s, voz cortada, palabra partida). Se evita con `UMBRAL_DB = -51` en
  `spec.py` y estirando 0,15-0,2 s el fin de los bloques que terminan en palabra cortada.
- 19/10/26 · **Tramos del conductor cortos**: `ventanas.py` asigna B por pieza entera (no parte una pieza entre dos
  tramos); con piezas largas sobra tramo sin usar y faltan segundos ("los tramos de escucha no alcanzan"). Se evita
  sumando en `VENTANAS['b']['tramos']` más tramos de escucha de los que da la cuenta, y mirando cada tramo nuevo en una
  hoja del plano ancho + la transcripción: que pregunte el otro y no el de la ventana B, y que no haya corte de cámara adentro.

## Tanda: mismo estilo pero distinto (19/10/26)
Si son 2 o más videos del mismo cliente, seguir `~/.claude/skills/analizar-edicion/piezas/VARIEDAD_TANDA.md`: mismo estilo (letra, paleta, caja), pero cada video con su
propio hook, orden de arranque, orden de pantallas, forma de lista, color dominante, fotos y música, asignados en una
tabla antes de editar el primero. Fotos usadas en `usadas.txt` de la tanda; al terminar cada uno, tira de cuadros
contra los ya hechos: si arranca igual que otro, se cambia antes de mostrar.
