---
name: edicion-mitxel
description: "Edita un crudo vertical en el estilo de Mitxel Gonzalez: charla en 4:3 muy oscuro, ráfagas de 4 imágenes de archivo sobre la palabra clave, subtítulo Title Case con la clave en negrita cursiva, diseño sonoro. Usar con \"editá como Mitxel\", \"estilo Mitxel Gonzalez\", \"la charla con ráfagas de archivo\"."
---

# Edición Mitxel: del crudo al reel oscuro con ráfagas de archivo

## Metadata
- **Dominio:** reels verticales a cámara, orgánico.
- **Stack:** PY = `~/.local/share/demucs-venv/bin/python` (numpy, scipy, cv2, PIL) · ffmpeg · Groq · `recorte_lote`
  (Vision, local) · Remotion (node_modules enlazado de `edicion-heras`) · Inter e Inter Italic (OFL, locales) ·
  imágenes gratis por API (Wikimedia, Met, NASA). Todo gratis.
- **Corte:** pasos 1-3 de `edicion-mateo` (carpeta, transcripción, tomas y `cortar.py`).
- **Origen:** 31/10/26, "Recaída y acción" de Leandro (v1 a v4; juez 5 a 7,5). Generalizada el 02/11/26.
  Análisis: `~/Claude-bases/2026-10-31 analisis edicion Mitxel Gonzalez/`. Video de la v4:
  `~/Documents/Personal/2026-10-31 Leandro estilo Mitxel Gonzalez/`.

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `referencia/estilo.md` | Lo medido de De4F y el porqué de cada valor. |
| `ejemplo_recaida/plan.json` | El plan exacto de la v4: modelo para llenar el de un video nuevo. |
| `scripts/plan.py` | Carga `plan.json`; lo usan todos. El docstring explica cada campo. |
| `scripts/nuevo.py` | Arma el proyecto (plan, tmp, broll, musica, control, salida, remotion). |
| `scripts/transcribir_groq.py`, `corte.py` | Transcripción con Groq para el corte de mateo; trae el corte al proyecto. |
| `scripts/crudo.py`, `camara.py` | HDR, pts, cuadros repetidos y caras; la cámara 4:3 oscura (`tmp/camara.mp4`). |
| `scripts/proponer_rafagas.py` | Dónde entran las ráfagas, el quiebre y el final. |
| `scripts/bajar.py`, `tratar.py`, `rafagas.py`, `hoja_control.py` | Imágenes: bajar, tratar, armar las ráfagas, hoja para mirar. |
| `scripts/componer.py`, `medir_musica.py` | La música con código y su medida contra De4F. |
| `scripts/armar.py` | Subtítulo + ráfagas en Remotion, mezcla, entrega, versión celular y medidas. |
| `remotion/` | `Mitxel.tsx` (todo sale de `datos.json`). |

## Qué lo hace reconocible (detalle en `referencia/estilo.md`)
- Charla en un 4:3 (1080x810, y 555-1365) con negro alrededor. Plano fijo, ~66 % casi negro, luma ~22, tono frío.
- Una ráfaga de archivo cada ~16,5 s, de 5-7 s. Rellenos de 3-5 cuadros; la clave entra en el cuadro de su palabra
  y dura 11. Destello, negativo, teñido, parpadeo crema/negro, espiral áurea. Los últimos ~12 s sin imágenes.
- Subtítulo Title Case de 1-4 palabras al 60,5 % del 4:3. Chica Inter 66 px; clave Inter Bold Italic 129 px, de gris
  a blanco en 7 cuadros. Fusión "difference". Una clave cada ~1,3 s.
- Música en Re sin melodía: latido doble cada 1,26 s, dron y pad, 94 % abajo de 250 Hz, 9 LU bajo la voz sin ducking.
  Cada ráfaga suena distinto (estática, pico con sub drop, bloques en seco, riser). Quiebre al ~55 %. Final que sube
  ~12 dB y corta en seco.

## Reglas de Leandro
- Todo gratis: imágenes por API sin cuenta, música con código, Remotion local.
- Antes de un render o algo pesado: `python3 ~/Claude-bases/kit-cortes/regulador.py esperar` (si dice "apagado",
  `arrancar` antes). `armar.py` ya lo hace solo. Remotion con `--concurrency=2` (ya puesto en `armar.py`).
- Nada de Whisper local: transcribir con Groq (`transcribir_groq.py`).
- Chequear HDR antes de editar (`crudo.py` lo convierte solo y avisa; decírselo a Leandro).
- Entrega en `03-produccion` del cliente, o en `~/Documents/Personal/<fecha> ...` si el video es de Leandro.
  Nombre con la fecha adelante. Nunca pisar una entrega vieja: subir `version` y `nombre`.
- Nunca mandarle nada a un cliente sin su OK.

## Paso a paso
Variables:
```bash
S=~/.claude/skills/edicion-mitxel/scripts; MS=~/.claude/skills/edicion-mateo/scripts; PY=~/.local/share/demucs-venv/bin/python
C="<cliente>/03-produccion/AAAA-MM-DD <Cliente> <tema> estilo Mitxel"   # carpeta del video (corte de mateo)
P="$C/mitxel"                                                           # proyecto de esta skill
```
1. **HDR:** `ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer,pix_fmt -of default=nw=1 <crudo>`.
   `arib-std-b67` o `smpte2084` es HDR: avisarle (el paso 4 lo convierte).
2. **Corte (mateo, pasos 1-3):**
   ```bash
   python3 $MS/nuevo.py --carpeta "$C" --crudo "<crudo>" --cliente "<Cliente>" --tema "<tema>"
   python3 $S/transcribir_groq.py "$C/trabajo"      # palabras/indices.txt (Groq a veces corre palabras: revisar)
   # elegir TOMAS en "$C/trabajo/tomas.py" (modelo: edicion-mateo/ejemplo_manu/tomas.py)
   cd "$C/trabajo" && $PY cortar.py                  # tmp/piezas.json, palabras_linea.json, voz.wav; leer el texto
   ```
3. **Proyecto y corte:**
   ```bash
   python3 $S/nuevo.py "$P" --crudo "<crudo>" --nombre "AAAA-MM-DD <Cliente> <tema> estilo Mitxel v1" --entrega "$C/salida"
   python3 $S/corte.py "$P" "$C/trabajo"
   ```
4. **Crudo y cámara:** `$PY $S/crudo.py "$P"` (HDR, pts, repetidos, caras) y después
   `$PY $S/camara.py "$P" --prueba 3,20,40` para ver el encuadre. Si la persona se corre dentro de una toma, sumar ese
   segundo del crudo a `partir_caras` y `crudo.py "$P" --rehacer`. La cámara entera tarda ~10 min: la hace `armar.py`.
5. **Ráfagas y claves:** `python3 $S/proponer_rafagas.py "$P" --escribir`. Leer el texto en cada entrada y corregir en
   `plan.json`. Completar por ráfaga `mundo` y `busquedas` (`[[slug, wm|met|nasa, búsqueda, n]]`, slug que empiece con
   `r1`, `r2`...) y la lista `claves` (`[[palabra, segundo]]`, ~1 cada 1,3 s). Modelo: `ejemplo_recaida/plan.json`.
6. **Imágenes:**
   ```bash
   python3 -I $S/bajar.py "$P"                       # deja broll/busquedas.tsv y broll/fuentes.tsv (guardarlos)
   $PY -I $S/rafagas.py "$P"                         # sin imagenes en el plan: borrador en broll/borrador_<id>.json
   $PY -I $S/hoja_control.py "$P"                    # control/hoja_broll.jpg: mirarla
   ```
   Revisar el borrador, pasarlo a `rafagas.<id>.imagenes` y volver a correr `rafagas.py` (todas juntas y en orden: el
   grano depende del orden). Tiene que terminar sin errores de verificación.
7. **Música:** `$PY $S/componer.py "$P" && $PY $S/medir_musica.py "$P" --ffmpeg`. Cada tramo cerca de su objetivo.
8. **Stills y render:**
   ```bash
   $PY $S/armar.py "$P" --still 3,15,33,62           # control/still_*.png + hoja contra De4F (pares en plan.comparar)
   $PY $S/armar.py "$P"                               # con run_in_background
   ```
   Mirar `tmp/medidas.json`: voz -15,5 a -13,5, mezcla -15 a -13, último cuadro 0,05 o más.
9. **Juez** (abajo) y **entrega:** el mp4 y el `celular.mp4` quedan en `plan.entrega`. Decirle en una línea dónde.

## Correcciones
- **Solo música:** cambiar tiempos en `plan.json` (o `musica/ganancias.json`) → `componer.py` + `medir_musica.py` →
  `armar.py "$P" --solo-audio` (con nueva `version`/`nombre`, o `--pisar` si es la misma).
- **Solo imágenes:** editar `imagenes` en `plan.json` (o `bajar.py` con búsquedas nuevas) → `rafagas.py` (todas) →
  `hoja_control.py` → `armar.py` con nueva versión. La cámara no se rehace.
- **Cambió el corte:** paso 2 (`cortar.py`) → `corte.py` (borra caras y cámara viejas) → `crudo.py` →
  `proponer_rafagas.py --escribir` (los tiempos cambian) → claves → `rafagas.py` → `componer.py` → `armar.py`.

## Juez antes de mostrar
```bash
SK=~/.claude/skills/analizar-edicion; REF="$HOME/Claude-bases/2026-10-31 analisis edicion Mitxel Gonzalez/videos/20261024_De4FxgKubnm.mp4"
$PY $SK/juez/hojas_juez.py "<entrega>.mp4" "$P/control/juez/<version>" "$REF"
```
Después un `trabajador`: "Sos el juez de edición. Leé enteros `$SK/juez/juez.md` y `$SK/juez/perfil.md` y juzgá
`$P/control/juez/<version>/` siguiendo juez.md; escribí `juicio.json` ahí." Usarlo como lista de errores, no como nota:
arreglar lo que marca con segundo y volver a juzgar (hasta 2 vueltas) sin preguntar. Se muestra con lo que quedó.

## Errores conocidos
- **Voz medida en mono** (31/10/26): daba 3 LU de menos y la mezcla salía baja. `armar.py` la pasa a estéreo antes de
  medir. No sacarlo.
- **Ráfagas "lentas"** (v1-v2, juez 5): mismo óvalo sepia en todas y claves de 15-33 cuadros que ocupaban media
  ráfaga. Arreglo v3 (juez 7,5): claves de 11 cuadros, rellenos de 3 a pantalla llena, destellos crema/negro de 1
  cuadro. Está en `ajustes` (`clave_max: 11`, `parpadeos: true`): no apagarlo.
- **Cuadros de ffprobe con coma:** `nb_read_frames` puede volver como `2057,` y `int()` falla al medir. Limpiar con
  `.strip().strip(",")`. Además, la suma de cuadros de cada ráfaga tiene que dar exacto
  `round(sale x 30) - round(entra x 30)`; `rafagas.py` lo verifica.
- **Música bajo la voz en R2:** la voz de Leandro baja en ese tramo y la música tapaba. `pico_baja_db: -2`.
- **Último cuadro oscuro:** el 4:3 oscuro es el 42 % del alto; puede dar menos de 0,05. Mirar `medidas.json`.

## Pendientes
- Barridos y parpadeo entre imágenes (De4F los tiene; la v4 no).
- Legibilidad de la clave sobre imagen clara (a los 10, 23, 41 y 52 s de la v4 costaba leerla).
- Imágenes que ilustren de verdad la palabra: en la v4, la calavera de "Artificial" y la piña de "Cambio" no van.
- La lista de búsquedas de la v4 no se guardó (solo `broll/fuentes.tsv`). Ahora `bajar.py` deja `broll/busquedas.tsv`.
