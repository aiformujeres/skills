---
name: edicion-manu-loidi
description: "Edita un tramo de una charla de Manu Casaubon al estilo de Jonatan Loidi (v3): 2 celulares sincronizados, imágenes de Codex ~40 % del tiempo, subtítulos Montserrat de 3 palabras, tipeo del gancho. Usar con \"estilo Loidi\", \"Manu estilo Loidi\", \"como la v3 de Loidi\". NO usar para Loidi con escenas (edicion-escenas)."
---

# Manu estilo Loidi: de la charla y los celulares al reel

## Metadata
- **Dominio:** reel vertical 1080x1920 a 60 cps, 45-60 s, de un tramo de una charla grabada.
- **Stack:** motor de cortes `edicion-heras` (`--solo-audio`) · Python `~/.local/share/demucs-venv/bin/python`
  (SIEMPRE este: el `python3` del sistema no tiene scipy ni soundfile) · ffmpeg · Groq · Vision
  (`analizar-edicion/kit/recorte_lote`) · Codex imagegen (gratis) · Remotion 4.0.530 (node_modules de `edicion-heras`)
  · `~/Claude-bases/musica-sin-copyright/musica.py`.
- **Origen:** 2026-10-19, de la v3 (`~/Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-19 Manu estilo Loidi v3/`,
  juez 7,5). Análisis de Loidi: `~/Claude-bases/2026-10-15 analisis edicion Jonatan Loidi/`. Lo medido y por qué
  se aparta de Loidi: `referencia/estilo.md` y `estilo.json`.

## Qué hay en la skill
| Archivo | Qué hace |
|---|---|
| `scripts/preparar.sh` | Carpeta del video, material enlazado, motor de Heras con el `spec.py` de la v3, Remotion, `plan.py`, corte del tramo de la charla (`crudo.mov`), transcripción, chequeo HDR y sincro de los celulares. |
| `scripts/motor.sh` | `heras.py --solo-audio` + tartamudeos + uniones + `cortes.py` (0 ❌) + `linea.py` + `limpiar_voz.py`. |
| `scripts/plan_ejemplo.py` | El `plan.py` de la v3: TOMAS, CAMS, CARA_ALTO, IMG, LUZ, TIPEO, GRANDE, ENF, HOOK_FIN, MUSICA. |
| `scripts/gen_imagen.sh` | Una imagen con Codex imagegen → `ia/<nombre>.png` y `remotion/public/`. |
| `scripts/render.sh` | datos → revisar → caras + base (si cambió el plan) → Remotion "Loidi" → mezcla → liviano → `cortes.py`. |
| `scripts/tomas.py` | Lo común: carga `plan.py`, piezas del motor, qué cámara se ve en cada tramo (`cam_de` con tolerancia). |
| `scripts/caras.py`, `base.py` | Cara con Vision por celular; base multicámara (escala fija por toma 1-1,5, fundido de 4 cuadros en saltos de la misma cámara). `base.py --seco` solo calcula. |
| `scripts/datos.py` | `remotion/src/datos.json`: planos, imágenes (entran 8 cuadros, empuje 4,5 %/s), subtítulos, tipeo, grande, énfasis. |
| `scripts/revisar.py` | Chequeo en seco antes del render (ver "Reglas del plan"). Sale 1 con algún ❌. |
| `scripts/mezcla.py` | Voz suave + clicks/whoosh alternados/tecleo/impacto + música 15 LU bajo la voz, −14 LUFS, y el mp4 final. |
| `scripts/sincro.py`, `transcribir.py`, `linea.py`, `limpiar_voz.py`, `envolvente.py`, `medir_uniones.py` | Sincro por audio, Groq, palabras al tiempo del video, cadena de voz v6b, nivel del crudo alrededor de un corte, silencio en cada unión. |
| `remotion/src/Loidi.tsx` | Composición "Loidi": base, imágenes, subtítulo (Montserrat 700 63 px, y 880), tipeo Oswald con cursor, grande, énfasis. |
| `referencia/` | `spec_v3.py` (BLOQUES de ejemplo), `juicio_v3b.json` (lo que dijo el juez), `control_v3.md` (tarjeta de la v3). |

## Preferencias (valen antes que todo)
- Avanzar solo hasta terminar, sin pedirle OK a Leandro; si hay que decidir, elegir y anotarlo. Al final, en pocas líneas
  qué se hizo y dónde quedó.
- Nunca mandarle nada a Manu ni al grupo sin el OK de Leandro.
- Todo gratis: imágenes con Codex, Groq, ffmpeg, Remotion. Nada de Higgsfield ni servicios pagos.
- Antes de algo pesado, `regulador.py` (lo hace `render.sh`). Remotion con `--concurrency=2`. Whisper local de a uno.
- No sacar frases enteras para acortar; tropiezos y tomas falsas sí.

## Paso a paso
```bash
S=~/.claude/skills/edicion-manu-loidi/scripts; PY=~/.local/share/demucs-venv/bin/python
C="$HOME/Trabajo/1 Clientes/Manu Casaubon/03-produccion/<AAAA-MM-DD> Manu estilo Loidi <tema>"
```
1. **Elegir el tramo** de la charla (45-60 s de voz final; ideal: una idea con gancho y remate) y los clips de celular
   que lo cubren. Si el material está en Drive, bajarlo con curl a `material/` (como `bajar.sh` de la v3).
2. **Preparar:** `bash $S/preparar.sh "$C" <charla.mp4> <desde> <hasta> <clip1.MOV> [clip2.MOV...]`
   (desde/hasta con 5-10 s de margen). Deja `trabajo/crudo_texto.txt` (palabras con su segundo del crudo) y
   `trabajo/sincro.txt` (desfase de cada clip y qué tramo del crudo cubre). Si algo es HDR, lo avisa: pasar a SDR con
   `python3 ~/.claude/skills/analizar-edicion/base/comun.py sdr <clip> <salida>` y usar esa copia en CAMS.
3. **Corte:** escribir `BLOQUES` en `trabajo/heras/spec.py` (segundos del crudo, en el orden del video; se puede
   reordenar: en la v3 el gancho salió del segundo 89). Ejemplo: `referencia/spec_v3.py`. Después
   `bash $S/motor.sh "$C"`: tiene que dar `cortes.py` 0 ❌. Si da ❌ o una unión suena mal, mover `ini`/`fin` del
   bloque mirando `$PY $S/envolvente.py trabajo/heras/crudo/crudo.mov <t1> <t2>...` y repetir. Los 🟡 de "posible
   chasquido" medirlos antes de tocar (en la v3 eran 1,3 y 3,1 veces lo normal: no eran chasquidos).
4. **Plan:** en `plan.py` (copia de `plan_ejemplo.py`), con los tiempos de `trabajo/linea.txt`:
   - `CAMS`: clip y desfase de `sincro.txt` (`'charla'` solo como respaldo, con desfase `-desde`).
   - `TOMAS`: gancho y cierre a cámara; imágenes en las palabras que nombran algo; cada cambio de celular tapado por
     una imagen (la imagen arranca ANTES del cambio). `CARA_ALTO` 0,10 (0,105 si la cámara está más lejos).
   - `TIPEO` sobre el gancho, `GRANDE` en la palabra remate, `ENF` en la frase final (o `None`). `MUSICA`: tema de
     `musica.py elegir` y desde qué segundo; `HOOK_FIN` = fin del gancho.
5. **Imágenes:** una por toma de imagen, 3-4 a la vez:
   `zsh $S/gen_imagen.sh "$C" <nombre> "<escena en inglés>" &`. Mirarlas en una hoja (`vistazo.py`/`tira.py`); si
   alguna sale oscura, `LUZ`; si no sirve, otra con otro nombre. En `IMG`, el punto hacia el que empuja (x, y).
6. **Chequeo en seco:** `cd "$C" && $PY $S/datos.py && $PY $S/revisar.py` hasta que no haya ❌.
7. **Render:** `bash $S/render.sh "$C" "<AAAA-MM-DD> Manu estilo Loidi <tema>"` (en segundo plano: 5-10 min). Deja
   `salida/<nombre>.mp4` y `salida/<nombre> (liviano).mp4`. `--solo-mezcla` si cambió solo el sonido.
8. **Control y juez** (antes de mostrar):
   - Tarjeta: copiar la salida a `control/<versión>/videos/`, `zsh ~/.claude/skills/analizar-edicion/kit/medir_todo.sh
     control/<versión>` y `numeros.py --comparar "Jonatan Loidi" --videos DaXwezaRq-x Dac3cisRJ2X Da7dnsBM8Hl
     Da7qFRrsU0E --anterior <v6b o la versión anterior>`. Los "FUERA, a propósito" de `referencia/control_v3.md`
     no se arreglan.
   - Juez: `$PY ~/.claude/skills/analizar-edicion/juez/hojas_juez.py <salida> juez/<versión> <refs de Loidi>` y
     `juez.md`. Arreglar lo que marque y volver al paso 6.
   - `control/CONTROL.md` con qué se hizo, la tarjeta y los arreglos (formato de `referencia/control_v3.md`).
9. **Cierre:** decirle a Leandro en una línea dónde quedó. No mandárselo a Manu.

## Reglas del plan (las chequea `revisar.py`)
- Gancho y cierre a cámara; tomas sin huecos desde 0.
- Imágenes 40-45 % del tiempo (❌ fuera de 35-50), ninguna de más de ~3,2 s (❌ más de 4).
- Cada cambio de celular cae debajo de una imagen ya entera (`a + 8 cuadros <= cambio <= b`). Un corte directo de
  cámara a cámara entre tomas es 🟡: vale solo entre ideas.
- Nunca se ve la cámara de la charla (destello, juez v3). Si un tramo no lo cubre ningún celular, mover la toma.
- Escala de cada toma entre 1 y 1,5; subtítulos sin pisarse, de 15 cuadros o más, hasta 3 palabras.

## Errores aprendidos (v3, 2026-10-19)
| Error | Arreglo (ya en la skill) |
|---|---|
| Subtítulos encimados 2 cuadros en cada cambio | `datos.py`: el adelanto de 2 cuadros no pisa el anterior |
| Destello de la cámara de la charla (40,5 s) | `tomas.py` cae a 'charla' solo si ningún celular cubre; `revisar.py` lo marca ❌ |
| Manu transparente encima de la foto al salir | la imagen sale en 4 cuadros (`SALIDA` en `Loidi.tsx`) |
| Fotos quietas | empuje 4,5 %/s (`EMPUJE` en `datos.py`; con 1,07 %/s se veían quietas) |
| Franja gris en la foto | `gen_imagen.sh` sin la instrucción de "franja oscura para el subtítulo" |
| Foto del aula oscura | `LUZ = {'<nombre>': 1.35}` en `plan.py` |
| Subtítulos de menos de 0,25 s | 15 cuadros mínimo: entran antes y acortan el anterior |
| El mismo whoosh dos veces seguidas | `mezcla.py` alterna `whoosh_aire` y `whoosh_barrido` |
| Toma salteada por redondeo del cuadro | `cam_de` con tolerancia de 0,01 s |
| `ModuleNotFoundError: scipy` / `soundfile` | correr todo con `~/.local/share/demucs-venv/bin/python` |
| Groq llegó al tope de gasto | `MOTOR=local` (Whisper mlx, de a uno; el candado ya está) |
| Clip 4K (IMG_1605) | `base.py` escala todo a 1080x1920 al leer |
| `remotion still/render`: 404 en `public/<archivo>` | Remotion no sigue enlaces dentro de `public/`: copiar (`base.py` y `render.sh` ya copian) |

## Prueba en seco (2026-10-19, sobre la v3)
`preparar.sh` → sincro 4,212 / 89,749 (iguales a la v3); `motor.sh` → `piezas.json` y `palabras_video.json` idénticos,
`cortes.py` 0 ❌ (los mismos 2 🟡); `caras.py` + `base.py --seco` → escalas a ±0,006; `datos.py` → `datos.json`
idéntico; `revisar.py` ✅ (y ❌ con un plan roto a propósito); `mezcla.py` → misma mezcla (diferencia 0), −14,0 LUFS,
11 efectos iguales; `remotion still` de 3 cuadros bien (tipeo, "Y PUNTO.", énfasis).
