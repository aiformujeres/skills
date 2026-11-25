---
name: edicion-podcast-multicam
description: "Edita un clip de podcast de 2-3 personas filmado en UN plano 4K como multicámara (Darle Forma, Tengo un Plan): recortes en quien habla, planos de escucha, subtítulo chico bajo el mentón, título de tesis. Usar con \"podcast multicámara\", \"estilo podcast-multicam\", \"formato A\"."
---

# Edición Podcast multicámara (Darle Forma, Tengo un Plan): del crudo al video

## Metadata
- **Dominio:** edición de video vertical (Reels / anuncios).
- **Stack:** base común (`~/.claude/skills/analizar-edicion/base/comun.py`) · corte de `clipear-podcast/scripts/cortes.py
  plan` (spec del clip) · `scripts/multicam.py` (corte, voz, música y cámara por recortes) · Vision (cajas de cara) ·
  Python `~/.local/share/demucs-venv/bin/python` · ffmpeg (VideoToolbox) · Remotion 4.0.530 (node_modules de
  `edicion-heras`) · kit-cortes (control de uniones). Sin Whisper ni Groq si el spec ya trae las palabras.
- **Origen:** 2026-10-19, armada con `nuevo_estilo.py` y probada con el clip 02 de Manu ("Si te interrumpe").
  Análisis: `~/Claude-bases/2026-10-19 analisis edicion formatos IG Manu/_analisis/por_video/` (DeFVe4nzRFL = Darle
  Forma, DeqMEo6sKtS = Tengo un Plan). Prueba: `Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-19 formatos IG/
  A podcast multicam - 02 si te interrumpe/` (ESTADO.md con todo lo decidido).

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `estilo.json` | Los valores de la base común y lo que cambia para Podcast multicámara (Darle Forma, Tengo un Plan) (con el porqué en `cambios`). |
| `referencia/estilo.md` | Lo medido del creador: qué lo hace reconocible, recursos firma, números contra la base. |
| `scripts/multicam.py` | `cortar` (spec -> cortes.txt, voz.wav, musica_bus.wav, palabras, encuadre.json; `--mover`/`--fundido` para retocar bordes), `hablantes` (Vision; no alcanza con conductores de perfil), `camara` (camara.mp4 desde planos.json, decodifica solo cada tramo con -ss; aplica el color: corrección por cámara de `<C>/color.json` + `color.look` de estilo.json). |
| `scripts/medir_piel.py` | Color contra la referencia: Y, contraste, p5/p95, saturación del cuadro y piel SOLO dentro de la cara de Vision (R/B, G/R, saturación). `$PY $S/medir_piel.py <video> <carpeta_trabajo> 2 <hasta_s>`. |
| `scripts/preparar.sh` | Arma `<T>/podcast-multicam/remotion` (node_modules enlazados). Con un encuadre.json de multicam no corre base.py. |
| `scripts/plan_ejemplo.py` | El plan del clip 02 (PLANOS = quién y qué recorte en cada tramo, título, marca, destello, placa, 1 efecto). Valida uniones con cambio de plano, cortes del 4K, x1,3 misma persona, Manu <= 11 s. `--hoja` = un cuadro por plano. Escribe planos.json y datos.json. |
| `scripts/render.sh` | Render, mezcla, entrega bt709 + copia del celular y tarjeta de control (sale 1 si algo queda en rojo). |
| `remotion/src/Estilo.tsx` | Cámara + recursos firma (`Titulo`, `Marca`, `Destello` de 2 cuadros, `Placa` al corte, `Enfasis` = palabra gigante) + subtítulo propio (Poppins 600 56 px, hasta 4 palabras, sin animación, bajo la barbilla de cada plano). |
| `remotion/src/Subtitulos.tsx`, `zona.ts` | Subtítulo y zona segura de la base. |

## Lo que viene de la base (no reescribir)
Todo lo de `~/.claude/skills/analizar-edicion/piezas/LISTA_COMUN.md`: HDR, corte y voz, uniones, mezcla a -14,
música, efectos, subtítulo, zona, salida. Si Podcast multicámara (Darle Forma, Tengo un Plan) cae fuera de un rango, cambiar el valor en `estilo.json` y
anotarlo en `cambios`. Las funciones están en `analizar-edicion/base/comun.py` (`sdr`, `voz`, `mezclar`, `nivelar`,
`exportar`, `controlar`, `cortes`).
Cámara: si el crudo no llega abajo, la franja bajo y 1248 se rellena con el mismo cuadro reflejado, desenfocado y
oscurecido (queda bajo la interfaz del anuncio). Si el creador usa otro encuadre, cambiar `encuadre` en `estilo.json`.

## Lo propio de Podcast multicámara (Darle Forma, Tengo un Plan)
Números y porqué en `referencia/estilo.md` (tabla referencia contra prueba).
- **Recursos firma:** corte en quien habla (3-8 cuadros antes de su voz) + planos de escucha de 1,4-1,7 s; título de
  tesis en 2 líneas justificadas (blanco chico + palabra fuerte grande en coral #FF5A4E de Manu) de 0 a ~2,3 s, sale
  con fundido de 8 cuadros; golpe de color coral de 2 cuadros (brillo <= 0,6) con whoosh + golpe en el corte a la placa
  final (2,5 s, cuadro quieto desenfocado + nombre + tesis, entra al corte, sin fundido); 1-2 palabras gigantes de
  énfasis en las frases clave (`ENFASIS` de plan.py, como "NATY" de Darle Forma: Poppins Black, mayúscula ~95 px,
  resplandor suave, bajo el mentón, fuera de los botones); marca "Manu Casaubon" en texto al 50 % arriba (no hay logo).
- **Ritmo:** referencias 10-12 cambios/min con pausas conservadas. Con el corte apretado de Leandro cada unión lleva
  cambio de plano (si no, salto): la prueba da ~24/min. Persona sola <= 8-11 s; misma persona en planos seguidos solo
  con escala x1,3 o más. Recortes del 4K: general 2160, medio 1620, cerrado 1440, primer 1080 (techo 1,78x), cara al
  35 % del alto, aire hacia donde mira (Manu 55 % del ancho, conductores 42 %).
- **Look:** las referencias son cálidas y contrastadas; el crudo de Manu (set blanco) sale gris y lechoso sin color
  (juez prueba 02: 7, "gris y lavado"). Siempre: `color.look` de estilo.json (curva S suave + piel menos verde + sat x1,2)
  y, si el 4K trae varias cámaras, igualarlas en `<C>/color.json` (por rango de segundos del crudo). Medir con
  `medir_piel.py` contra las referencias: piel R/B 1,95-2,6, G/R 0,55-0,6; si R/B pasa de 2,5 la piel se ve naranja.
  Subtítulo blanco con sombra suave, sin caja, minúscula de oración.
- **Sonido:** hook sin música; la música entra con el primer cambio de plano (17 LU bajo la voz). Un solo efecto.

## Preferencias acordadas (valen antes que todo)
- Pedir OK antes de cada paso que no pidió. En el chat, la conclusión en una línea y máximo 3 viñetas; tablas a archivo.
- Lo que nombra, se ve en ese momento ("esta página", "mirá": la cosa real, no una gráfica que la describa).
- No sacar frases enteras para acortar; tropiezos y tomas falsas sí.
- Medir contra la referencia antes de mostrar: él no tiene que encontrar lo que un script mide.

## Paso a paso
Variables:
```bash
S=~/.claude/skills/edicion-podcast-multicam/scripts; PY=~/.local/share/demucs-venv/bin/python
B=~/.claude/skills/analizar-edicion/base/comun.py; REG=~/Claude-bases/kit-cortes/regulador.py
```
1. **Crudo y carpeta.** `T=<carpeta del cliente>/03-produccion/<AAAA-MM-DD> .../<NN-tema>`. `python3 $B info <crudo 4K>`:
   si es HDR, la cámara lo pasa a SDR. Mirar con `scdet` si el 4K ya viene editado (cortes duros): ningún plano puede
   cruzar uno (anotarlos en `CORTES_FUENTE` de plan.py).
2. **Corte, voz, música y palabras** (del spec de clipear-podcast, sin Whisper):
   ```bash
   $PY $S/multicam.py cortar "$T" --spec <spec.json> --clip N --musica <tema> --fuente <crudo 4K>
   ```
   Pausas apretadas a 0,13 s; un tramo < 1 s entre dos uniones se une (no se puede tapar con un cambio de plano).
3. **Remotion:** `bash $S/preparar.sh "$T"` (solo arma la carpeta; con el encuadre de multicam no corre base.py).
4. **Quién habla:** `multicam.py hablantes` solo si se ven las bocas de frente. Si no: contenido de las palabras + tono
   (f0 mediana por palabra: Manu ~97-112 Hz, conductor azul ~127-137). Anotarlo en ESTADO.md en segundos de salida.
5. **Planos:** copiar `$S/plan_ejemplo.py` a `$T/podcast-multicam/plan.py`, reescribir `PLANOS` (t0, quién, recorte;
   cada unión de `encuadre.json` con cambio de plano; corte al que habla 3-8 cuadros antes de su voz; 2-3 escuchas de
   1,6 s), `QUITAR` (astillas), `TITULO`, `EFECTOS` (el whoosh en `voz_dur` + 0,015) y la ruta de las cajas de cara.
   `cd "$T/podcast-multicam" && $PY plan.py --hoja` -> mirar `T/control/recortes.jpg`; después `$PY plan.py` hasta 0 errores.
6. **Color y cámara:** sacar 1 cuadro de cada cámara del 4K (los cortes del 4K), hacer hoja original/corregido con
   la misma persona en las dos cámaras, escribir `$T/podcast-multicam/color.json` (ver `estilo.json` color.camaras; el
   del clip 02 está en `referencia/estilo.md`). Después `python3 $REG esperar && $PY $S/multicam.py camara "$T"`
   (camara.mp4 en `remotion/public/media`, ~5 min). Revisar con `medir_piel.py` sobre el render.
7. **Render y control:** `bash $S/render.sh "$T"/podcast-multicam "<NN - nombre>"` con `run_in_background` (espera turno
   y regulador, Remotion `--concurrency=2`). `CONTROL.md` todo en verde; si "cortes de toma" da ❌, mirar
   `cortes/informe.md` y la energía de la fuente cada 2,5 ms alrededor del borde, y volver al paso 2 con
   `--mover "a:ENTRADA=NUEVA,b:SALIDA=NUEVA"` (corrido al mínimo entre palabras) y, si las palabras van pegadas,
   `--fundido "a:ENTRADA=0.03"` (cúbico, se come la cola de la otra palabra). Correr PLANOS y EFECTOS con el mapa nuevo,
   pasos 5-7. Antes de renderizar se puede pre-chequear la voz nueva con `comun.cortes(C, C/"video.mp4")` (la imagen
   vieja solo informa).
8. **Comparar:** hoja de 12 cuadros de la prueba contra 6 de cada referencia (`T/control/comparar.jpg`).
9. **Juez** (abajo) y **entrega:** la copia de `salida/para ver en el celular/` y la ruta del original.

## Correcciones
- Cambió el corte: pasos 2, 5, 6 y 7 (los t0 de PLANOS y el efecto se corren con el mapa nuevo: los tiempos de salida
  después del borde cambian lo mismo que el borde; revisar QUITAR porque cambian los índices de palabras).
- Cambió solo la música o los efectos: `plan.py` y `render.sh ... --solo-mezcla`.

## Juez antes de mostrar
Antes de mostrarle una versión, el juez de `analizar-edicion/juez/juez.md` (un `trabajador` por versión, con las
hojas de `hojas_juez.py`). Usalo como lista de errores, no como nota: arreglá los errores que marca con segundo y lo
visto, y volvé a juzgar (hasta 2 vueltas) sin preguntarle. La nota sola no decide nada (en la prueba ciega del 19/10
erró 3,5 puntos de media en casos nuevos). Se muestra con la lista de lo que quedó.

## Errores conocidos
(Los de todos los estilos ya están en `LISTA_COMUN.md` (b).)
- 19/10/26: el 4K del Podcast 28 NO es un plano fijo: es el podcast ya editado (cortes duros en 3183,16 y 3188,67). Un
  plano que cruza uno de esos cortes salta de ángulo: `CORTES_FUENTE` en plan.py y la validación "cruza un corte del 4K".
- 19/10/26: conductores de perfil: Vision ve poco la boca y `hablantes` dice "manu" todo el tiempo; la diferencia de
  cuadros en la caja de la boca toma el movimiento de la cabeza del de al lado. Quién habla: contenido + tono (f0).
- 19/10/26: el audio es estéreo pero L = R (0,0 dB de diferencia): los canales no dicen quién habla.
- 19/10/26: la caja de cara de Vision termina en la boca, no en el mentón: el subtítulo va en barbilla + 0,28 cara + 20
  px (con +38 tapaba el mentón).
- 19/10/26: en zsh, `for w in $(echo ... | sed ...)` no separa palabras (no hace word splitting): usar un array o Python.
- 19/10/26: kit-cortes marcó 3 ❌ en la voz con el corte del spec: "que la" pegados (ataque comido), una palabra que
  arranca muy bajo y sin aire ("porque": Whisper no la oye; devolverle ~0,15 s de aire) y la salida de un tramo que
  cortaba la "Y" siguiente. Se arreglan con `--mover`/`--fundido` (paso 7), sin tocar la imagen.
- 19/10/26: la astilla que queda al principio de un tramo (cola de la palabra anterior) va en `QUITAR` para que no
  salga en el subtítulo; si cambia el corte, los índices cambian.

## Tanda: mismo estilo pero distinto (19/10/26)
Si son 2 o más videos del mismo cliente, seguir `~/.claude/skills/analizar-edicion/piezas/VARIEDAD_TANDA.md`: mismo estilo (letra, paleta, caja), pero cada video con su
propio hook, orden de arranque, orden de pantallas, forma de lista, color dominante, fotos y música, asignados en una
tabla antes de editar el primero. Fotos usadas en `usadas.txt` de la tanda; al terminar cada uno, tira de cuadros
contra los ya hechos: si arranca igual que otro, se cambia antes de mostrar.
