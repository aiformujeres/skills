---
name: edicion-gael
description: "Edita un anuncio SIN persona a cámara estilo Gael Troncoso: animación 100 % código en Remotion, objetos en 3D sobre grilla, cámara que viaja continua, palabra por palabra en naranja. Usar con \"editá como Gael\", \"motion de código\", \"otro anuncio así sin cara\". NO usar con persona a cámara (edicion-tiago)."
---

# Edición Gael Troncoso: de la voz al anuncio de motion 3D

## Metadata
- **Dominio:** anuncios verticales de Reels (1080x1920, 30 cps) sin persona, solo voz.
- **Stack:**
  - Remotion 4.0.530 + React 19, CSS 3D (perspective, preserve-3d), sin three.js.
  - Python 3: numpy, soundfile; la mezcla con `~/.local/share/demucs-venv/bin/python`.
  - ffmpeg.
  - Whisper por Groq con `palabras.py` del kit (caché; `--local` = whisper small, con candado de la Mac).
  - Kit `K=~/.claude/skills/analizar-edicion/kit` (`turno.sh`, `tira.py`, `vistazo.py`).
  - **Cero créditos de IA.**
- **Origen:**
  - Análisis de un reel de Gael (`~/Claude-bases/2026-10-03 analisis edicion Gael Troncoso/`, acá `$R`).
  - Prueba con el 06 del cliente:
    - v3 sacó 1 de 10.
    - E5 sola, con el método de objetos 3D: "esto es increíble... Hacelo".
    - v4 entero: "super acelerado".
    - **v5 fluido: "perfecto"** (04/10/26).
  - El proyecto aprobado vive en `$R/prueba/` y no se mueve. `remotion/` de esta skill es su copia limpia.

## Qué hay en la skill

| Carpeta / archivo | Qué es |
|---|---|
| `remotion/src/kit3d.tsx` | **El kit:** cámara en órbita (`Cam`, `camA`, `camFases`, `eViaje`, `eLargo`, `sacudon`), `Escenario` + `Capa` (planos 3D anclados a objetos), `Piso` de grilla, `Sombras`, `Cable`, palabras (`Verbo`, `Sust`, `Rotulo`), `Escena3D` (desenfoque, doble imagen, viñeta, empuje lento), `Provisorio` |
| `remotion/src/sis.ts`, `comp.tsx`, `camara.ts`, `fuentes.ts` | Colores, tiempos de palabras (`P`), curvas; `Chispa`, `ChispaViaje`, `TrazoLuz`, `Cursor`; letras (Archivo, mono, Instrument Serif en `public/fuentes`) |
| `remotion/src/VideoEntero.tsx` | **El ensamble aprobado:** las escenas en un viaje continuo (paneo seno de 16-20 cuadros, zoom x4 para adentro/afuera, costura de 70 px, una viñeta) |
| `remotion/src/Sueltas.tsx` | `E<n>solo` (una escena sola) y `Muestras3D` (cuadros sueltos por segundo de la voz) |
| `remotion/src/escenas3d/` | Las 14 escenas del 06 como ejemplo terminado + `indice.ts` (cortes y direcciones). **`e5.tsx` es la vara.** Objetos compartidos: `e2_celular`, `e3_objetos`, `e6_pantallas`, `e13_obj` |
| `scripts/nuevo_proyecto.py` | Arma la carpeta de un video nuevo, pasa las palabras de whisper, propone cortes en los silencios y escribe `indice.ts` con escenas provisorias |
| `scripts/mezcla.py` | Voz + música + efectos sintetizados o de biblioteca (lee `trabajo/sonidos/e<n>.json` e `indice.ts`). -14 LUFS, pico ≤ -1 dBTP |
| `scripts/ralear_sonidos.py` | Deja ~3 sonidos por s (todos los viajes y golpes; chicos separados 0,28 s) |
| `scripts/entregar.sh` | Mezcla + une con el mudo + copia `_celular` (≤ 15 MB) |
| `scripts/hoja.py`, `par.py` | Hoja de cuadros con la zona segura; par lado a lado contra Gael |
| `scripts/medir/` | `ritmo.py` (picos/s, sacudida, quietos), `picos.py` (picos por escena), `cortes.py` (hoja alrededor de cada paso), `raros.py` (cuadros sueltos de otra escena: choque de puertos) |
| `referencia/sistema_3d.md` | **Las reglas de cada escena** (kit, cámara con números, objetos, palabras, luz, sonidos, reglas de Leandro, cómo probar) |
| `referencia/brief_escena.md` | Brief para los agentes de escenas en paralelo (y el corto para vueltas) |
| `referencia/plan_3d_06.md` | Modelo de plan: las 14 escenas del 06 con palabras y tiempos, objeto real, 3D y sonidos |
| `referencia/fluidez.md` | Por qué v4 era "acelerado", qué se cambió y las medidas contra Gael |
| `referencia/vueltas.md` | Veredictos de cada vuelta y lo que se probó y no va |
| `referencia/analisis_gael.md` | El análisis de cómo edita Gael (sistema visual, segundo a segundo) |

## Preferencias acordadas (valen antes que todo lo demás)
- **El veredicto es el ojo de Leandro.** No autocalificarse: un 7,5 propio fue un 1 de 10. Los números de `medir/`
  orientan, no aprueban.
- **Voz y guion aprobados no se tocan:** ni re-cortar, ni acelerar, ni cambiar palabras.
- **Fluido antes que cargado.** Un solo golpe fuerte por escena, llegadas sin rebote, nada de destellos cortos. Paso
  continuo entre escenas, nunca corte seco. Sonidos raleados.
- **Luz local,** nunca brillo general. Naranja solo en lo que suena y en un punto caliente; el resto en penumbra.
- **Objetos reales del trabajo del cliente** que hacen algo (se tipea, se corta, se tilda, sube), nunca cajas con
  palabras.
- **Zona segura y texto:**
  - Zona segura x 65-1015, y 270-1248.
  - Letra legible de 40 px o más.
  - Ningún texto que la voz no dice; en las interfaces, barras.
  - Sin final en negro (brillo del último segundo ≥ 0,05).
  - Sin CTA de "comentá".
- **Música:** muda en el gancho, hasta la primera frase de oferta (en el 06, 7,12 s). Música y efectos ~12 LU bajo la
  voz.
- **No esperar su OK** para agentes, renders ni vueltas sin costo. El OK solo hace falta para créditos de IA o para
  instalar algo.
- A Leandro: corto, lo importante primero, sin rayas (—), en castellano.

## Primero: ¿el crudo es HDR? (17/10/26)
Antes de cortar, mirar el crudo: `ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer,pix_fmt -of default=nw=1 <crudo>`.
Si `color_transfer` es `arib-std-b67` (HLG del iPhone) o `smpte2084`, es HDR: sin convertir sale lavado y con la piel pálida.
Al decodificar el crudo usar `-hwaccel videotoolbox -hwaccel_output_format videotoolbox_vld` y
`-vf "scale_vt=color_matrix=bt709:color_primaries=bt709:color_transfer=bt709,hwdownload,format=nv12,..."`
(`format=p010le` si el pix_fmt tiene "10"). Con VideoToolbox no endereza solo: si trae `rotation=-90`, sumar `transpose=clock` después del hwdownload. Ejemplo hecho: `edicion-casaubon/scripts/base.py` (busca "crudo HDR"). Avisarle a Leandro que vino en HDR.

## Trigger Conditions
- "editá el 0X de <cliente> como Gael", "estilo Gael Troncoso", "motion de código como Gael", "otro anuncio así sin
  cara"
- "corregí / mejorá la escena X" o "que sea más fluido" sobre un video de este estilo
- Pasa una voz aprobada (sin video de la persona) y pide animación de objetos 3D, palabra por palabra, cámara que viaja

## Step-by-Step Procedure

### 0. Variables y lectura (siempre)
```bash
S=~/.claude/skills/edicion-gael; R=~/Claude-bases/"2026-10-03 analisis edicion Gael Troncoso"
P=~/.local/share/demucs-venv/bin/python; K=~/.claude/skills/analizar-edicion/kit
python3 ~/.claude/skills/analizar-edicion/aprendizaje/aprender.py arranque    # lo aprendido desde el 04/10
```
- Leer `referencia/vueltas.md` y `referencia/fluidez.md`.
- `sistema_3d.md` lo leen los agentes de escena. El chat principal lo lee solo si va a juzgar o corregir una escena.
- Lo pesado (renders, transcripción) va por `zsh $K/turno.sh <comando>` en segundo plano, porque hay otros chats
  renderizando.

### A. Video nuevo
1. **Carpeta:** el nombre lleva la fecha adelante, `T=~/Claude-bases/"$(date +%F) edicion Gael - <cliente> <anuncio>"`. Su
   acceso va en `~/Trabajo/1 Clientes/<cliente>/03-produccion/`. Para armarla:
   ```bash
   python3 $S/scripts/nuevo_proyecto.py crear "$T" --voz <voz_aprobada.wav> [--musica <musica.wav>]
   ```
   Esto deja `remotion/` (copia de la skill con node_modules clonados, sin las escenas del 06), `trabajo/voz.wav`,
   `trabajo/musica.wav`, `renders/escenas/`, `entrega/`, `control/` y `tandas/`.
2. **Palabras:**
   ```bash
   python3 $K/palabras.py "$T/trabajo/palabras" "$T/trabajo/voz.wav"     # Groq; si un tiempo queda corrido: --local
   python3 $S/scripts/nuevo_proyecto.py palabras "$T"
   ```
   El primer comando transcribe con whisper. El segundo escribe `remotion/src/palabras.json` (`[{w, t}]`). Después,
   revisar a mano los números, los nombres y las palabras cortas.
3. **Cortes de escena en los silencios:**
   ```bash
   python3 $S/scripts/nuevo_proyecto.py silencios "$T"
   ```
   Lista los silencios ≥ 80 ms en cuadros, junto a la frase que cierra cada uno. Elegir 10-14 escenas de 2-9 s, una por
   idea, con el corte en el medio del silencio. Alternar las direcciones (izq/der/arriba/abajo), con 1-2 `adentro` y 1
   `afuera`.
   ```bash
   python3 $S/scripts/nuevo_proyecto.py cortes "$T" --cortes 0,48,108,...,TOTAL --dirs izq,arriba,der,adentro,...
   ```
   Esto escribe `indice.ts` y deja `e1..eN.tsx` provisorios. Con `npx tsc` limpio y el render de `Video`, se ven los
   pasos con cajas.
4. **Plan** escena por escena: un `trabajador` lo escribe en `$T/trabajo/PLAN_3D.md`, con
   `referencia/plan_3d_06.md` de modelo (22 KB: que lea el encabezado y 2-3 escenas con `grep -n '^#'` y `sed -n`, no
   las 14). Por escena va:
   - las palabras con sus tiempos, corrigiendo las que whisper ubica mal;
   - el objeto real del mundo del cliente;
   - qué hace en 3D, frase a frase;
   - los sonidos.

   Al final del plan, un reparto en tandas de 1-3 escenas que comparten objeto o son vecinas.
   - Un solo cambio de mundo naranja, en la cifra más fuerte.
   - Una sola palabra en serif.
5. **Una escena primero, llevada al nivel** (como E5 en el 06), si el mundo del cliente es distinto al del 06: la más
   rica del video. Mandarla sola a Leandro antes de seguir. Si es muy parecido al 06, saltar al paso 6.
6. **Escenas en paralelo:**
   - Clones: `cp -cR "$T/remotion" "$T/tandas/t<N>"` (en APFS no ocupan lugar).
   - Un `trabajador` por tanda, como mucho 6, con `referencia/brief_escena.md`.
   - **Un puerto distinto por tanda** (3811-3816).
   - Cada uno devuelve `e<n>.tsx` (+ `e<n>_*.tsx`), su render suelto, su hoja y `trabajo/sonidos/e<n>.json`.
   - El avance queda en `trabajo/tandas_estado.md`.
7. **Juntar** (mecánico: si se delega, `subagent_type: mecanico`):
   - Copiar solo los archivos de cada tanda a `$T/remotion/src/escenas3d/`.
   - `npx tsc --noEmit` limpio.
   - Si un archivo compartido cambió en dos tandas, quedarse con la última versión y re-renderizar las que lo usan.
8. **Render del video entero** (composición `Video`) y revisión de los pasos (ver Comandos). Correr el render y los
   tres medidores es mecánico (`subagent_type: mecanico` si se delega: devuelve números y rutas de las hojas); mirar
   las hojas y decidir qué escena vuelve es criterio (el chat o un `trabajador`):
   - `cortes.py`: hoja de cuadros alrededor de cada paso.
   - `raros.py`: cuadros sueltos de otra escena.
   - `picos.py`: escenas con demasiados picos.
   - Las escenas flojas vuelven a su tanda con el brief corto.
9. **Sonido** (mecánico; `mecanico` si se delega): `ralear_sonidos.py`, después `entregar.sh` con `SONIDOS_DIR=trabajo/sonidos_ralo`. Mirar en el log que
   salga FINAL -14 LUFS y música+efectos ~12 LU.
10. **Entrega:**
    - Copia en `$T/entrega/AAAA-MM-DD <cliente> <anuncio> estilo Gael vN.mp4` y `... celular.mp4`.
    - Antes de mandarlo, agregar `~/Claude-bases` a la sesión con `request_directory`.
11. **Veredicto:**
    - Apenas lo da, correr `aprender.py anotar veredicto-gael-troncoso "<sus palabras>" "Gael Troncoso" prueba` y
      sumar la fila en `$T/control/BUCLE.md`.
    - Entrega final a `~/Trabajo/1 Clientes/<cliente>/03-produccion/`.

### B. Correcciones (al 06 o a un video hecho con la skill)
Se trabaja en el proyecto del video (`$R/prueba/` para el 06), no en la skill.
- **Una escena:**
  1. Copiar `<archivo>.antes-vueltaN`.
  2. Corregir en un clon de tanda con puerto propio.
  3. Revisar con `E<n>solo` y una hoja.
  4. Copiar al proyecto y re-renderizar `Video`.
- **"Acelerado" o "brusco":**
  1. `picos.py` sobre el render, para ver qué escena y qué tipo de pico (paso, destello, movimiento).
  2. Suavizar ahí, sin tocar el kit: un golpe por escena, viajes de 8-10 cuadros o más largos, menos sonidos.
  3. Si es en todo el video, el kit es el lugar. Antes de cambiarlo, respaldar en `trabajo/respaldo_vN/`. Ojo: las
     escenas del 06 ya dependen de los valores actuales.
- **Un paso entre escenas:**
  - La dirección se cambia en `CORTES` de `indice.ts`.
  - La duración y el zoom, en `MEDIO` y `ZOOM` de `VideoEntero.tsx`.
  - Si el fondo de una escena cambia (pantalla naranja), la viñeta global baja con `VINETA_BAJA` de `indice.ts`.
- Si se movió un tiempo, los sonidos de esa escena se re-escriben y se vuelve a ralear.

### Comandos (desde `$T/remotion`, con `S` y `K` definidos)
```bash
npx tsc --noEmit > ../control/tsc.txt 2>&1
zsh $K/turno.sh npx remotion render Video ../renders/vN_mudo.mp4 --concurrency=4 --hardware-acceleration=if-possible --video-bitrate=40M --port=3820 > ../renders/vN.log 2>&1   # chip 40M y 4 en paralelo (10/10/26)
npx remotion render Muestras3D ../control/m --sequence --image-format=jpeg --port=3821 --props='{"t":[10.2,12.9]}'
python3 $S/scripts/hoja.py ../control/m ../control/m.jpg 150 10        # hoja con zona segura
cd .. && python3 $S/scripts/ralear_sonidos.py --proyecto .             # trabajo/sonidos -> trabajo/sonidos_ralo
PROYECTO=. SONIDOS_DIR=trabajo/sonidos_ralo EXTRA_MEZCLA="--mus-entra <s> --lu-mx 12" \
  zsh $S/scripts/entregar.sh renders/vN_mudo.mp4 renders/vN.mp4         # mezcla + mux + _celular
python3 $S/scripts/medir/cortes.py renders/vN_mudo.mp4 control/cortes_vN.jpg --proyecto .
python3 $S/scripts/medir/raros.py renders/vN_mudo.mp4                 # cuadros sueltos de otra escena
python3 $S/scripts/medir/picos.py renders/vN_mudo.mp4 --proyecto .    # picos por escena
python3 $S/scripts/medir/ritmo.py renders/vN_mudo.mp4 $R/videos/20261003_DeCbTEyBBTU.mp4
```

## Reglas del estilo (lo que llevó al "perfecto")
El detalle con números está en `referencia/sistema_3d.md`.

**Mundo.** Fondo #12131C con grilla y viñeta. Planos CSS 3D parados en escalera hacia el fondo, sobre un piso de grilla
en perspectiva (y = 640), con sombras, líneas de caída, coordenadas y "fig. 0N". Cada frase es un objeto real que hace
lo que la frase dice.

**Cámara.**
- Órbita (objetivo, distancia, giro, inclinación, lente).
- Visitas con D ≈ 1500, P = 1500, ~20° de giro total y 6-7° de inclinación, con deriva lenta.
- Viajes de 8-10 cuadros con `eViaje` (potencia 2,2), giro, bache y alabeo.
- Revelaciones de 0,6-1 s con lente larga.
- Profundidad de campo por objeto.
- Toda la escena empuja un 4 % lento.

**Paso entre escenas.** Nunca corte seco: las dos escenas se ven juntas y la cámara pasa de una a otra (seno de
16/20 cuadros, zoom x4 para adentro/afuera). Los primeros y últimos cuadros de cada escena tienen que estar armados.

**Palabras.**
- Solo las que dice la voz, entrando con su palabra.
- Naranja mientras suena, después blanco.
- Verbos y palabras chicas: mono 50 tecleado con cursor.
- Sustantivos clave: Archivo 900 de 84-160 px, letra por letra con extrusión, a veces con caída en 3D y golpe.
- Ancladas al objeto, 40 px delante.

**Luz.** Un punto caliente por momento (chispa, punta de trazo, chispa que recorre un cable), destellos de borde
lentos y el resto en penumbra. Un solo cambio de mundo a pantalla naranja #F94B01 con letras negras.

**Ritmo.** Una acción visible cada ~0,5 s, pero un solo golpe fuerte por escena, llegadas sin rebote y nada que
parpadee. Medido (v5 aprobado): 1,20 picos/s; Gael da 0,40, con una voz un 38 % más lenta.

**Sonido.**
- Un sonido por acción, sintetizado o de biblioteca: viaje, tecleo, encaje, clic, corte, interruptor, deslizador,
  curva, chispa, golpe.
- Raleado a ~3/s (146 en 50 s).
- El whoosh de cada paso, con el pico en el corte.
- Música muda en el gancho.
- Mezcla a -14 LUFS, pico ≤ -1 dBTP, música y efectos 12 LU bajo la voz.

## Errores conocidos
- **Renders en paralelo sin `--port` propio:** Remotion mezcla cuadros de otra escena en el video. Un puerto por agente
  y `raros.py` sobre cada render.
- **Un agente borró todos los `$TMPDIR/remotion-*`** y rompió renders de los otros. Cada uno borra solo lo suyo, y
  mata procesos solo por PID (nunca con `pkill -f`).
- **Cuadros negros en cada corte:** el barrido del kit con `LARGO` de 1250 px sacaba todo de cuadro. Quedó en 400/520,
  y en el video entero ya no se usa (lo reemplaza `VideoEntero`).
- **"Super acelerado":** venía de los picos, no de la velocidad (corte seco, rebote, sacudón completo, destellos
  cortos, 239 sonidos). Ver `fluidez.md`.
- **Zoom `adentro` con la palabra de la escena anterior inflándose en pantalla:** la capa que sale necesita su fundido
  (`opA` en `VideoEntero`).
- **Viñeta doble en el paso** (una por escena): en el video entero va una sola (`SinVinetaCtx`).
- **palabras.json falla en las palabras cortas** (la "e" de E5: 12,94 contra 13,48 real). Medir la voz con RMS cada
  10 ms en las palabras que importan.
- **Comentario pegado al código:** en `pulso`, un `//` en la misma línea comentó el cuerpo. Comentarios arriba.
- **Hoja de cuadros con `select` de ffmpeg y comillas** salía vacía. `cortes.py` decodifica una vez y elige.
- **"Cortes por s" de `ritmo.py`** cuenta los paneos rápidos como cortes. En videos con `VideoEntero`, mirar picos y
  sacudida.
- **Agentes que se cortan por contexto** (~150 mil tokens): 1-3 escenas por agente, avance en `tandas_estado.md`, brief
  con presupuesto.
- **Archivo compartido cambiado en una tanda** (`e6_pantallas.tsx`): copiarlo a la tanda que lo usa antes de su render
  final.
- **Escenas que arrancan oscuras** (3-4 cuadros): con el paso continuo se ven al lado de la anterior. El primer cuadro
  tiene que estar armado.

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
