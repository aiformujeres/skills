---
name: edicion-inmenta
description: "Edita un crudo a cámara para anuncios en el estilo de @inmenta_digital: oficina generada por IA de fondo con la persona real encima y texto anclado a la escena. Usar con \"editá como inmenta\", \"estilo inmenta\", \"oficina de IA con la cara real\", o correcciones (\"la mano tiembla\", \"se nota el recorte\")."
---

# Edición inmenta: del crudo al anuncio con oficina de IA y cara real

## Metadata
- **Dominio:** edición de video vertical para anuncios de Reels.
- **Stack:** motor de `edicion-heras` (corte, voz, música) · Python `~/.local/share/demucs-venv/bin/python` (numpy,
  OpenCV, Pillow, soundfile; el del sistema no tiene cv2) · Vision de macOS con `swift` (silueta, caras, manos,
  instancias) · ffmpeg (sin `drawtext`: las hojas se arman con OpenCV o PIL) · Higgsfield `flux_3_video_edit` (créditos)
  · Remotion 4.0.530 (node_modules de `edicion-heras`).
- **Origen:** 30/09 al 03/10/26. Análisis de los 10 reels más vistos de inmenta
  (`~/Claude-bases/Inmenta Digital - analisis edicion 2026-09-30/`) y la prueba con los primeros 21 s del 06 del cliente
  (`~/Claude-bases/Prueba estilo inmenta - anuncio 06 2026-10-01/`), de la v1 a la v8. La v8 la aprobó Leandro el
  03/10/26: "Quedó bien, la verdad." Ejemplo: `~/Claude-bases/Ejemplos de estilos de edicion/Inmenta - anuncio 06 v8
  (aprobado, primeros 21 s).mp4`.
- **Probado:** cada script corrido sobre el 06 da lo mismo que la v8 (cuadros reales, IA a 30 cps y composición:
  idénticos píxel a píxel; cámara automática a 4 px o menos de la hecha a mano; micrófono 91 % igual al hecho a mano; `render.sh` completo: video igual a la v8, PSNR 48 dB, y audio idéntico).
  **No se probó de cero con un crudo nuevo:** la primera vez hace falta FLUX con créditos y revisar cada paso.

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `scripts/preparar.sh` | Arma `<V>/inmenta/` (= `T`): Remotion con node_modules enlazados, plan de ejemplo, voz y música del corte; corre `mapa.py`. No pisa lo que ya hay. |
| `scripts/mapa.py` | Mapa de cuadros (el mismo que la voz) y `T/config.sh` (N, NH, GIRO, CRUDO, MAPA, CORTES_IA, MESA). |
| `scripts/comun.py` | Lo común a todos (carpeta, tamaños, tramos). Todos piden `source "$T/config.sh"` antes. |
| `scripts/cuadros_reales.py` | Cuadros del crudo en su tiempo real, sin repetidos (`remotion/public/nat/`). |
| `scripts/suavizar.py` | Máscaras de Vision suavizadas en el tiempo (sin parpadeo del contorno). |
| `scripts/mic.py` | Máscara del micrófono fijo (`ia/mic_fijo.png`). |
| `scripts/tramos.py` | Las fuentes para FLUX: persona al 60 % sobre pared crema, una por tramo. |
| `scripts/interpolar.py` | La IA de 24 a 30 cps con flujo óptico (`ia30`; con `SIN_FANTASMAS=1`, `ia30b`). |
| `scripts/persona_real.py` | El corazón: fondo de la IA + persona real con la luz de la oficina + manos de la IA suavizadas + luz de inmenta. Deja `cuadros/` y `persona/`. Su docstring explica cada arreglo. |
| `scripts/inmenta.py` | Biblioteca del plan: palabras, bloques de texto, planos de cámara automáticos, escritura de datos y resumen contra inmenta. |
| `scripts/plan_ejemplo_06.py` | El plan del 06 aprobado: el modelo para el de cada video. |
| `scripts/mezcla.py`, `scripts/render.sh` | Audio a -14 LUFS con los efectos del plan; render, mezcla y copia para el celular. |
| `scripts/quieta.py`, `temblor_manos.py`, `boca.py` | Controles: cara repetida, temblor de las manos de la IA, boca contra el crudo. |
| `scripts/caras.swift`, `manos.swift`, `instancias.swift` | Vision: caja de la cara, puntos de los dedos, objetos en primer plano. |
| `remotion/src/Inmenta.tsx` | La imagen: cámara, blanco y negro, bloques `titulo`, `recortado`, `mano`, `libre` (delante o detrás de la persona). |
| `referencia/estilo.md` | **Qué técnica va en qué frase**, letras, colores, zonas, sonido y las medidas de inmenta. |
| `referencia/prompt_flux.md` | El prompt que funcionó y cómo pedir la IA. |
| `referencia/versiones.md` | v1 a v8: qué pidió Leandro, qué se arregló y qué se descartó (y por qué). |
| `referencia/mic_fijo_06.png` | La máscara del micrófono hecha a mano en el 06. |

## Preferencias acordadas (valen antes que todo)
- **0 créditos salvo la IA.** FLUX cuesta ~24 créditos cada 21 s (cobra los segundos reales, incluido lo que se
  descarta). Avisar el costo y esperar el OK antes de generar. Todo lo demás se arregla sin créditos.
- **La cara, la boca y los gestos son los del crudo.** La IA solo pone la oficina, la luz y las manos (con la cara de la
  IA, "el lipsync no es perfecto, los gestos de la cara no me cierran").
- **Medir antes de mostrar:** boca, cara repetida, temblor, tarjeta de control, hoja a 6 cps mirada por uno mismo. Él
  no tiene que encontrar lo que un script mide.
- **Zona segura de Reels:** texto y cara en y 270-1248, x 65-1015.
- **Sonido como inmenta:** casi sin efectos (6 en 21 s en el 06), música 12-17 LU bajo la voz.
- En el chat: la conclusión en una línea y máximo 3 viñetas, sin rayas. Pedir OK antes de cada paso que no pidió.
- **Muestra en movimiento antes del video entero** (03/10/26, del curso Máquina de Edición IA): `MUESTRA=10` en el paso 10. Los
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
- "editá como inmenta", "estilo inmenta", "como el 06 de inmenta", "hacé lo mismo que con el 06 estilo inmenta".
- "poné una oficina de IA de fondo con la cara real", "fondo generado con la persona encima".
- Correcciones de un video hecho con esta skill: "se nota el recorte", "parpadea", "la mano tiembla", "manos dobles",
  "el micrófono anda mal", "cambiá este texto", "más rápido".

## Step-by-Step Procedure
Variables para todos los comandos:
```bash
S=~/.claude/skills/edicion-inmenta/scripts; H=~/.claude/skills/edicion-heras/scripts; K=~/.claude/skills/analizar-edicion/kit; PY=~/.local/share/demucs-venv/bin/python
```
En zsh, pasar los números sueltos (`$PY x.py 0 335`), no en una variable con espacios: zsh no la parte.

### A. Video nuevo
1. **Contexto y crudo.** Leer el `CLAUDE.md` del cliente y `referencia/estilo.md`. Sirve un crudo a cámara en trípode,
   la persona sentada, plano medio o primer plano (el del 06: 1080x1620, cuarto oscuro). Si `mapa.py` avisa que el crudo
   queda de menos de 1350 de alto, avisarle: la persona al 60 % no llena el cuadro de la IA.
2. **Corte y voz con `edicion-heras`** (pasos 2 de `edicion-casaubon`: opciones de fluidez v4 y `UNIONES_PAREJAS = True`
   en el spec, `heras.py --solo-audio`, tartamudeos y uniones en 0). Si viene de una tanda cortada, copiarla a otra
   carpeta `V` y trabajar ahí. Deja `V/salida/cortes.txt`, `V/tmp/voz.wav` y `V/tmp/musica_bus.wav`.
   Antes de seguir: `$PY $H/cortes.py --motor "$V"` (solo audio) en 0 ❌ (sección "Cortes"): la IA se paga sobre este corte.
3. **Carpeta y cuadros reales** (~1 min cada 20 s):
   ```bash
   bash $S/preparar.sh "$V" && T="$V/inmenta" && source "$T/config.sh"
   $PY $S/cuadros_reales.py
   ```
   Imprime cuántos cuadros repite el crudo y a cuántos cps reales va (el 06: 251 de 1259, 23,97 cps). Si el cuadro
   sale de costado, cambiar `GIRO` en `config.sh` y repetir.
4. **Máscaras, caras y micrófono** (Vision, sin instalar nada):
   ```bash
   swift $H/silueta.swift "$T/remotion/public/nat" "$T/trabajo/mascaras"
   $PY $S/suavizar.py "$T/trabajo/mascaras" "$T/remotion/public/nat" "$T/trabajo/mascaras_t"
   swift $S/caras.swift "$T/remotion/public/nat" "$T/trabajo/caras_nat.json"
   $PY $S/mic.py        # solo si hay micrófono a la vista
   ```
   Mirar `ia/mic_fijo_visto.jpg`: en rojo tiene que estar solo el micrófono y su brazo.
5. **Tramos y FLUX (créditos: pedir OK).**
   - Partir el video en tramos de ~11 s (el 06: 0-11,2 y 11,2-21,4). La pared cambia un poco entre tramos: el corte
     entre tramos va en un golpe (blanco y negro con acercamiento) o en un corte del crudo. Anotar en `config.sh`
     `export CORTES_IA="336"` (cuadro donde arranca cada tramo después del primero) y volver a `source`.
   - `$PY $S/tramos.py` deja `ia/tramo_A_fuente.mp4`, `ia/tramo_B_fuente.mp4`... (con 1,5 y 1 s de más al principio:
     la IA tarda en acomodarse; después se descartan).
   - Avisarle el costo (~1 crédito por segundo de fuente: el 06, 23,9 s y 23,9 créditos) y esperar el OK. Con el OK: subir cada fuente y
     generar con `referencia/prompt_flux.md`. Bajar cada resultado a `ia/tramo_<X>_ia.mp4` (sale 704x1248 a 24 cps).
     Mirar un cuadro de cada uno, todos en una hoja (sacar uno por tramo a una carpeta con ffmpeg y
     `python3 ~/.claude/skills/edicion-gael/scripts/hoja.py <carpeta> <hoja.jpg> 360 4`): oficina clara, mesa adelante,
     la persona en el mismo lugar.
6. **IA a 30 cps, máscaras y caras de la IA:**
   ```bash
   cd "$T" && $PY $S/interpolar.py ia/tramo_A_ia.mp4 ia/tramo_B_ia.mp4
   SIN_FANTASMAS=1 $PY $S/interpolar.py ia/tramo_A_ia.mp4 ia/tramo_B_ia.mp4
   swift $H/silueta.swift "$T/remotion/public/ia30" "$T/trabajo/mascaras_ia"
   $PY $S/suavizar.py "$T/trabajo/mascaras_ia" "$T/remotion/public/ia30" "$T/trabajo/mascaras_ia_t"
   swift $S/caras.swift "$T/remotion/public/ia30" "$T/trabajo/caras_ia.json"
   ```
7. **Mesa, fondo limpio y luz.** Mirar un cuadro de `ia30` de cada tramo y anotar en `config.sh` la y del borde de
   arriba de la mesa (`export MESA="1540,1588"`, uno por tramo). Después:
   ```bash
   source "$T/config.sh" && $PY $S/persona_real.py fondo && $PY $S/persona_real.py curvas && $PY $S/persona_real.py curvas6
   ```
   Mirar `ia/fondo_<X>.png`: la pared sin la persona de la IA, sin vetas.
8. **Cuadros finales** (~8 min cada 21 s; primero tres sueltos para mirar):
   ```bash
   $PY $S/persona_real.py 60,200,500 && $PY $S/persona_real.py todo
   ```
   Deja `remotion/public/cuadros/` (cuadro entero) y `persona/` (la persona con alfa, para el texto detrás). Sin
   variables hace la v8 aprobada.
9. **Plan** (texto, cámara, blanco y negro, efectos):
   ```bash
   python3 $K/palabras.py "$T/trabajo/palabras" "$T/trabajo/voz.wav"       # Groq (con caché); --local = whisper small, con candado
   swift $S/manos.swift "$T/remotion/public/cuadros" <desde> <hasta> "$T/trabajo/manos_ia.json"   # si hay bloque mano
   cd "$T" && $PY plan.py
   ```
   Reescribir `T/plan.py` (trae el del 06) con la tabla de `referencia/estilo.md`. El resumen tiene que dar cortes/min y
   plano más largo en rango (si no: `quitar=` o `golpes=` en `planos()`) y ningún hueco de más de 1,7 s sin texto.
10. **Muestra, render, mezcla y copia para el celular:**
    ```bash
    MUESTRA=10 bash $S/render.sh "$T" "<NN> - estilo inmenta"    # salida/<NN> - estilo inmenta - muestra.mp4
    bash $S/render.sh "$T" "<NN> - estilo inmenta"               # el entero, con el OK de la muestra
    ```
    La muestra trae los primeros 10 s con voz, música y efectos (segundos enteros) y no toca `trabajo/video.mp4`.
    Mandarla (y su copia de `para ver en el celular/`) antes del entero.
11. **Control antes de mostrar** (escribirlo en `T/control/CONTROL.md`):
    ```bash
    $PY $S/boca.py                      # r 0,95 o más (06 v8: 0,973)
    $PY $S/quieta.py                    # cara repetida 2 % o menos (06 v7: 0,6 %)
    $PY $S/temblor_manos.py cuadros 0 335     # por tramo (06 v8: mediana 2,7 y 1,9)
    $PY $K/tira.py "$T/trabajo/video.mp4" 0 <dur> "$T/control/hoja_6cps.jpg" 5 180
    $PY $H/cortes.py "$T/salida/<NN> - estilo inmenta.mp4" --motor "$V" --salida "$T/control/cortes"   # 0 ❌ (lo corre render.sh)
    ```
    Tarjeta de control con el paso 8 de `analizar-edicion`, contra los videos del formato:
    `--comparar "Inmenta" --videos 01_20250602_DKaoC1hubgG,04_20250817_DNd161OuP_x,08_20250707_DLyV_yAOmZH,09_20260920_DdhoUcHuHCH`.
    Cada FUERA se corrige o se explica (en el 06 quedaron 2 de audio, a propósito: pocos efectos y hook casi sin
    música). Mirar la hoja entera: texto sobre la cara, cabeza que llega al texto en los planos cerrados, borde oscuro
    de la IA abajo, manos dobles.
12. **Entrega.** `LEEME.md` corto en `T` (qué es, qué se hizo, qué quedó distinto). Mandar la copia de
    `salida/para ver en el celular/` con `SendUserFile` y la ruta del original. Al terminar, el video va a la carpeta del
    cliente (`03-produccion`), según el `CLAUDE.md` global.

### B. Correcciones
- **Texto, tiempos, cámara, efectos:** cambiar `T/plan.py`, correr y `render.sh` (o `--solo-mezcla` si solo cambian
  los efectos). Si vale para siempre, pasarlo a `inmenta.py` o `Inmenta.tsx` de la skill.
- **Un cuadro raro:** `persona_real.py <n1>,<n2>` lo rehace solo a él; mirar antes de `todo`.
- **Mostrar solo lo corregido:** `MUESTRA=<fin del tramo + 1>` en `render.sh` y recortar con `ffmpeg -ss <inicio - 1>`,
  en vez de renderizar todo para cada ajuste.
- **Luz, recorte, manos:** variables de `persona_real.py` (docstring). Volver a medir con los controles.
- **Música o corte:** paso 2, `preparar.sh` de nuevo (copia la voz, rehace el mapa, no pisa el plan) y desde el paso 3.
  Si el corte cambió, los cuadros, la IA y los tramos cambian: avisar que puede hacer falta FLUX de nuevo.

### Cortes (obligatorio, 08/10/26)
Regla de Leandro: **"los cortes tienen que ser perfectos; si queda mal, no lo pongas"**. Los cortes salen del motor de
Heras: se auditan con su `cortes.py` (usa `~/Claude-bases/kit-cortes/chequear_cortes.py`; leer su `LEEME.md`) con
piezas, voz, palabras y el crudo como fuente. Paso 2 solo audio; paso 11 sobre el mp4 (`render.sh` lo corre solo al
final del entero y avisa; la muestra no). Las piezas que pasan el final del video no se auditan.
- **Código 1 = hay ❌: no se entrega.** Mover el borde al silencio real en el spec del motor, usar otra toma o sacar esa
  parte, y rehacer desde el paso 2 (cambian cuadros, tramos y puede hacer falta FLUX: avisar antes).
- 🟡: escuchar el corte y mirar su `audio_N.jpg`; decidir. **Las hojas `pares_N.jpg` se miran siempre**: salto de cara
  real o de la IA, manos que cambian en el corte.
- Prueba sobre la v8 aprobada del 06: ver `~/Claude-bases/kit-cortes/ESTADO.md`.

## Errores conocidos
- **`ModuleNotFoundError: cv2`:** usar `$PY` (`~/.local/share/demucs-venv/bin/python`), no `python3`.
- **zsh no parte palabras:** `set -- $r` o `for r in "0 335"` pasan todo junto; en el 06 lanzó `persona_real.py todo`
  4 veces. Números sueltos o `a=${r%:*}; b=${r#*:}`. `seq -s,` deja una coma al final: `L=${L%,}`.
- **Disco:** cada bundle de Remotion copia `public/` a `$TMPDIR` (miles de cuadros). `render.sh` arma uno y lo borra.
  No correr `npx remotion render src/index.ts` suelto (memoria `remotion-llena-el-disco`). Archivos de `public/`
  enlazados con `ln -s` no se copian al bundle (da 404): copiar los archivos.
- **Crudo que repite cuadros** (captura en vivo a ~24 cps con etiqueta de 30): sin `cuadros_reales.py` la cara se queda
  quieta 1 de cada 5 cuadros (tirones). Medir con `quieta.py`.
- **Parpadeo:** la silueta de Vision tiembla (18 de 255 por cuadro en el contorno); sin `suavizar.py` el borde titila.
- **Cara de la IA:** FLUX redibuja la cara (9 % más chica, 11 px más arriba) y su boca no sigue la voz (r 0,20 y
  -0,43). Por eso va la cara real encima. Prompt sin rechazar el preset "IN THE DARK": arranca oscuro y se aclara.
- **Manos:** el crudo corta los brazos; van las de la IA. Tiemblan (su dibujo cambia cada cuadro) y en los gestos
  rápidos la interpolación dibuja dos manos: `MANOS_FLUJO` y `ia30b` (v8). Lo que FLUX dibujó movido no se arregla
  sin volver a generar.
- **Cámara:** con el ancla en los ojos la cabeza llegaba al texto en los cerrados: ancla arriba de la frente. Con
  escala 1,0 en un tramo donde la IA es oscura abajo se ve el borde (`abierto={"B": 1.07}`). Un corte de más sacó los
  cortes/min de rango (33,6): `quitar=`.
- **Color del texto:** el amarillo de inmenta da contraste 1,0-1,8 sobre la pared clara: rojo #b30d14 (3,2-5,9).
- **Groq bloqueado** (clave o tope de gasto): `palabras.py` ya cae solo a Whisper local con candado; `--local` lo fuerza. En `numeros.py --videos` los nombres van separados por comas.
- **Lo descartado** (con el porqué): `referencia/versiones.md`.

## Verification
- La muestra de 10 s tuvo su OK antes del render entero.
- `cuadros_reales.py`, `interpolar.py` y `persona_real.py todo` terminan con N cuadros en `nat/`, `ia30/`, `ia30b/`,
  `cuadros/` y `persona/`.
- El resumen de `plan.py` dice OK; `boca.py` r ≥ 0,95; `quieta.py` ≤ 2 %; temblor por tramo cerca de 2-3.
- `cortes.py` en 0 ❌ (solo audio en el paso 2 y sobre el mp4 final), cada 🟡 escuchado, hojas de pares miradas.
- Tarjeta de control sin FUERA sin explicar; hoja a 6 cps mirada; `salida/<nombre>.mp4` a -14 LUFS y la copia para el
  celular de menos de 30 MB.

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
