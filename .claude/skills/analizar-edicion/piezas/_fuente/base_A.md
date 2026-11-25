# Base común: Tiago, Casaubon comunicadores, Gael, Inmenta y Casaubon franja (verificado en código, 19/10/26)

Rutas: `skills/` = `~/.claude/skills/`, `bases/` = `~/Claude-bases/`. "Ref." = versión de referencia que eligió `base_comun.md`.
Las celdas marcadas **corrige** dicen algo distinto de lo que hoy está escrito en `base_comun.md`.

## Corte y voz
Ref.: motor Heras (`edicion-heras/scripts/heras.py` + `spec.py`, `UNIONES_PAREJAS = True`).
- **Tiago:** motor Heras con `FLUIDO=1` (v4 del 06); después `scripts/base24/verificar_audio.py` comprueba desfase ~0 ms por pieza. Coincide.
- **Casaubon:** motor Heras (`heras.py --solo-audio`) con las opciones de fluidez v4 y `UNIONES_PAREJAS = True` (SKILL paso 2). Coincide.
- **Gael:** no corta: "voz y guion aprobados no se tocan" (usa la voz del 06 v4). Coincide por herencia.
- **Inmenta:** motor Heras (paso 2 igual al de Casaubon); `scripts/mapa.py` saca video y voz del mismo mapa. Coincide.
- **Franja:** otro motor: `cortes.plan(spec, clip, verificar=True, apretar=True)` de `skills/clipear-podcast/scripts/cortes.py`, voz cortada por muestra, video con `setpts=PTS-STARTPTS` (`franja.py` `render`). No coincide; es para podcast horizontal de varias personas.
- Velocidad 1,0x en los 5 (ninguno usa atempo).

## Pausas y uniones
Ref.: 06 aprobado, unión mediana ~0,12 s, control mediana <= 0,16 y máximo <= 0,32; respira 0,24 s al cerrar idea.
- **Tiago, Inmenta:** las del motor Heras. Coinciden.
- **Casaubon:** las del motor; `scripts/control.py` mide uniones mediana <= 0,16 / máximo <= 0,32 s (una de hasta 0,42 antes de un remate) y pausas de 350-600 ms <= 1 por minuto (Manuel ~3,9; el 06 da 0) (`referencia/control.md`). Coincide y es el que pone los umbrales.
- **Gael:** no corta, no aplica.
- **Franja:** pausas > 0,35 s quedan en 0,13 (`clipear-podcast/scripts/cortes.py`, línea 199 `+ 0.13`), 0 entre piezas (antes 0,22 fijos daban mediana 0,25 y máximo 0,63: "se sentía cortado"). Objetivo: 0 pausas de 350-600 ms por minuto. No coincide en el número (0,13 contra ~0,12 y sin respiro de 0,24), sí en la regla de 350 ms.

## Mezcla y volumen
Ref.: `edicion-tiago/remotion/scripts/v2_mezcla_tramo.py` (ganancia fija + limitador solo en picos).
- **Tiago:** -14 LUFS con ganancia lineal; `alimiter limit=0.79` solo si el pico previsto pasa **-1,5 dBTP**, y corrige la ganancia hasta 5 vueltas porque el limitador come ~40 % (líneas 143-168). **Corrige**: la base dice -1,3 dBTP (es lo que dice el SKILL, el código usa -1,5). Las viejas `mezcla.py` (v1) y `v2_mezcla.py` usan loudnorm dos pasadas lineal a -1 dBTP.
- **Casaubon:** `scripts/mezcla.py` ganancia fija `-14 - lufs(mix)` + `alimiter limit=0.84` (~-1,5 dBFS de muestra, no true peak) siempre, sin corregir lo que come el limitador. **Corrige**: la base lo pone en "loudnorm lineal dos pasadas"; es el mismo método que Tiago, en versión más simple.
- **Gael:** `scripts/mezcla.py` -14 LUFS, pico <= -1 dBTP con limitador solo si hace falta, mide con `ebur128` (`OBJ_LUFS, LIM_TP = -14.0, -1.0`). Coincide en el método; pico -1.
- **Inmenta:** `scripts/mezcla.py` línea 35 `loudnorm=I=-14:TP=-1.5:LRA=11` en **una pasada (dinámico)**. No coincide: es justo lo que en Tiago "aplastaba los golpes". Con 6 efectos en 21 s se nota poco, pero hay que pasarla a la ref.
- **Franja:** `franja.py` `ganancia(wav, objetivo=-13.4)` + `CADENA = alimiter limit=0.84` (apunta a -13,4 para que tras el limitador dé -14); voz con `highpass 80` y `acompressor threshold -28 dB ratio 2 makeup 6.3`. Mismo método que la ref., con compensación fija en vez de vueltas.
- Resumen: 4 de 5 ya son "ganancia fija + limitador" (la ref.); solo Inmenta usa loudnorm dinámico. Pico: -1,5 en Tiago, Inmenta y (aprox.) Casaubon y franja; -1 en Gael.

## Color y look de la persona
Ref.: `edicion-casaubon/scripts/base.py` (bloque "crudo HDR") + `edicion-tiago/color/base.cube` y `aplicar.md`.
- **HDR en código: solo Casaubon** (`base.py` líneas 288-301: `scale_vt` bt709, `nv12`/`p010le`, `transpose` según rotación). **Corrige** "10 de 10 mismo bloque copiado": Tiago, Inmenta y franja lo tienen solo como instrucción en el SKILL; `heras.py`, `base24.py`, `cuadros_reales.py` y `franja.py` no convierten. `tiago/color/hacer_luts.py` (línea 157) solo avisa "video HDR". Esto pesa: Tiago e Inmenta sacan los cuadros con sus propios scripts, así que un crudo HLG pasaría lavado si nadie lo convierte a mano antes.
- **Tiago:** cubos `base.cube` + `look_tiago.cube` + levante chico de luma + curva de medios `Y + 0,15·Y·(1-Y)`, negros sin tocar, horneado en `v2_prep.py`; nada en Remotion (`Look.tsx` neutro, viñeta y grano apagados). Es la ref.
- **Casaubon:** no gradúa (no hay `eq`, `curves` ni `lut3d` en `base.py` ni en `Casaubon.tsx`). Coincide con "look natural".
- **Gael:** sin persona; luz local naranja (#F86015, pantalla #F94B01) en `sis.ts`. No aplica.
- **Inmenta:** `persona_real.py` pone la luz de la oficina IA sobre la persona: ganancia por color en luz lineal medida en mejillas, frente y nariz (descartadas la ganancia punto por punto y la curva por canal, `referencia/versiones.md`). No coincide a propósito (es el estilo).
- **Franja:** `COLOR = curves 0/0 0.25/0.21 0.5/0.5 0.75/0.8 1/1, eq saturation 1.04` sobre toda la fuente. No coincide: sube contraste; es leve y quedó aprobado.

## Subtítulo
Ref.: `edicion-tiago/remotion/src/v2/comunes/Subtitulos.tsx` (Poppins 700 58 px, top 1160, <= 3 palabras, corte en pausas de 0,35 s, entra en 2 cuadros, clave en color).
- **Tiago:** es la ref. Clave lavanda. Palabras realineadas con `scripts/realinear_palabras.py` (MMS_FA). Uno solo en pantalla; `Pildora` lo reemplaza en el CTA.
- **Casaubon:** `Casaubon.tsx` `Texto`/`BloqueTexto`, Sequel Sans apilado: chica Light 74 px, grande SemiBold 104 px (énfasis 130-180), chica SemiBold 66 sobre color, ancho máx. 880, tracking -0,05 (`casaubon.py` líneas 34-37); y según el plan. No coincide (estilo propio). Sequel sin licencia.
- **Gael:** sin subtítulo clásico: palabra a palabra con la voz (`comp.tsx` `Pal`, `Letras`, `Teclea`; `kit3d.tsx` `Verbo`, `Sust`): naranja mientras suena y después blanco, verbos mono 50 tecleado, sustantivos Archivo 900 de 84-160 px, 40 px delante del objeto. No coincide (estilo).
- **Inmenta:** sin subtítulo: bloques `titulo`, `recortado`, `mano`, `libre` en `Inmenta.tsx` (Archivo Black + Instrument Serif Italic + Sacramento; cap 64-230). No coincide (estilo).
- **Franja:** `capa_sub` EB Garamond 60 con trazo y sombra, una línea; `SUB_TOP` 1317 en el layout orgánico y 1126 con `--anuncio`; título Proxima Nova Semibold 67 (o Montserrat 62), paso 84. **Ojo:** 1317 queda fuera de la zona segura (1248): para anuncios siempre `--anuncio`.

## Zona segura
Ref.: `edicion-tiago/remotion/src/zona.ts` (`chequear()`: x 65-1015, y 270-1248, Feed 292, boca, ojos, pelo, letra >= 40 px).
- **Tiago:** es la ref. (parte de la v1 rechazada, pero el control sirve).
- **Casaubon:** `casaubon.py` `ZONA = (65, 270, 1015, 1248)`; además barbilla en y 1040 o menos e imagen real hasta y 1248 (`base.py`). Mismos números.
- **Gael:** x 65-1015, y 270-1248 y letra >= 40 px en el SKILL; `scripts/hoja.py` la dibuja en azul en la hoja. Mismos números, sin chequeo automático.
- **Inmenta:** y 270-1248, x 65-1015; títulos arriba de la cabeza (techo y 420-440); columna de botones desde x 888 a partir de y 845 (`referencia/estilo.md`). Mismos números + la columna (sumarla a `zona.ts`).
- **Franja:** `LAYOUTS["anuncio"]` = franja y 480 alto 608, título 300-418, sub 1126 (dentro); `"casaubon"` (orgánico) = franja 650, título 420-553, sub 1317 (fuera). Coincide solo con `--anuncio`.

## Música
Ref.: `bases/musica-sin-copyright/musica.py` + catálogo + `usadas.tsv` (objetivo `OBJETIVO_LU = 15.5`, `DUCKING_DB = 4.0`, `EQ_VOZ` -3 dB en 2,5 kHz).
- **Tiago:** 15,5 LU bajo la voz (`v2_mezcla_tramo.py` línea 73; el docstring dice 13,5, está viejo), muda antes de `musica_desde` (f137 = 5,71 s) y entra con fundido de 12 cuadros; baja 4 dB en la placa (`musica_baja`). Usa la música de la v1 del 06, no el catálogo.
- **Casaubon:** la del motor Heras, 14-18 LU (objetivo 15,5; el 06 da 15,0; peor 10 % >= 10 LU), ducking 4 dB, EQ -3 dB en 2,5 kHz, hook sin música, silencio antes del remate; tema del catálogo, nunca repetido; mide con `musica.py`. Coincide.
- **Gael:** **música + efectos** a 12 LU bajo la voz (`--lu-mx 12`), muda hasta 7,12 s. **Corrige** el "Gael ~12" de la base: el 12 es la suma con los efectos, no la música sola.
- **Inmenta:** la del motor Heras, 12-17 LU (SKILL). Coincide en rango.
- **Franja:** catálogo, `EQ_MUSICA` -18 dB en 1150 Hz + -3 dB en 2,5 kHz, ducking 4 dB, 15,5 LU, entra tras la primera frase; frena si queda fuera de 14-18 LU o si el tema ya se usó. Coincide (es el que más usa `musica.py`).

## Efectos de sonido
Ref.: `edicion-tiago/remotion/public/sfx/` + `src/sonido_medidas.json` + jerarquía de `v2_sonido_total.py`.
- **Tiago:** es la ref.: 39 efectos en 51 s (45/min), boom -3,8, golpes -11, notas -13/-15, tildes -18, whoosh ~-21, chicos -22; notas sin repetir dos seguidas; pico del efecto en su cuadro (`Sonido.tsx` + `.tramo.json`).
- **Casaubon:** pocos efectos de `datos.json` (clicks en palabras solas, golpe donde entra la música, algún riser, brillo en el CTA) desde `skills/edicion-heras/sfx` (`mezcla.py` línea 17). Banco de Heras, no el de Tiago.
- **Gael:** sintetizados o de biblioteca en `mezcla.py`, raleados con `ralear_sonidos.py` (GAP 0,28 s: 146 en 50 s, 2,9/s). No coincide (estilo sin persona).
- **Inmenta:** 6 en 21 s desde `skills/edicion-heras/sfx`, dB bajo el pico de la voz (`efectos.json`). Banco de Heras.
- **Franja:** ninguno.
- Para unificar: Casaubon e Inmenta pueden apuntar al banco de Tiago (superconjunto del de Heras) sin cambiar nada más.

## Exportar
Ref.: `edicion-tiago/remotion/scripts/render.sh` (bt709 rango tv + copia liviana).
- **Tiago:** `remotion.config.ts` pone h264, yuv420p, `setColorSpace("bt709")`, 8M, jpeg 95, concurrencia 4; `render.sh` además etiqueta bt709 rango tv en VUI y contenedor, AAC 256k y copia 720x1280 de ~28 MB (tope 2 Mbps). **Ojo:** `render.sh` es el de la v1 (composición Demo y `mezcla.py` v1); la v11 aprobada salió de `remotion render V2-48 --muted` + `v2_mezcla_tramo.py` (AAC 256k, video copiado). 48 cps sobre base 24 (`A48.tsx`).
- **Casaubon:** `render.sh` con el chip a 40M (VMAF 98,38), 30 cps (`casaubon.py` `FPS = 30`), copia 720x1280 de ~28 MB tope 2 Mbps, tarjeta de control. Sin etiqueta bt709.
- **Gael:** `entregar.sh` video copiado + AAC 320k; `_celular` CRF 23 de <= 15 MB (sube el CRF de a 2 hasta 35); 30 cps. Sin etiqueta bt709.
- **Inmenta:** `render.sh` chip a 40M, 30 cps (`comun.py`), copia 720x1280 (~28 MB), `MUESTRA=<seg>`. Sin etiqueta bt709.
- **Franja:** libx264 CRF 17 yuv420p al fps de la fuente; `--celular` 720x1280 a 2 Mbps. Sin etiqueta bt709.
- **Corrige** "bt709 rango tv en 10 de 10": de estos 5 solo Tiago etiqueta bt709 (0 apariciones de `bt709` en los render de Casaubon, Gael, Inmenta y franja ni en sus `remotion.config.ts`). Y la copia liviana está en los 5 (Tiago también, por `render.sh`).

## Control de calidad
Ref.: `bases/kit-cortes/chequear_cortes.py` + `tartamudeos.py` y `uniones.py` en 0 + hoja con `vistazo.py`/`tira.py` + pares.
- **Tiago:** `edicion-heras/scripts/cortes.py` (puente al kit) sobre el mp4 a 48, hojas `pares_N.jpg` siempre; fluidez con `scripts/medir/escala48_pared.py` (solo pared), `saltos.py`, tiras a 48 cuadro a cuadro; `zona.ts` + `test_rebote.mjs`. Coincide y suma fluidez.
- **Casaubon:** `cortes_temprano.py` (kit apenas sale el audio) + `control.py` (25 chequeos contra Manuel, incluye el kit) + `pares.py` antes del render. Coincide; es el modelo de tarjeta.
- **Gael:** no corta, así que no usa el kit; `medir/cortes.py`, `picos.py` (v5 1,20 picos/s), `raros.py`, `ritmo.py` (sacudida p90 1,97), `hoja.py` con zona y `par.py`. Propio, con sentido.
- **Inmenta:** `render.sh` corre `edicion-heras/scripts/cortes.py` al final; `boca.py` (r >= 0,95; v8 0,959), `quieta.py` (0-2 %), `temblor_manos.py` (v8 2,7 y 1,9), hoja a 6 cps. Coincide y suma controles de recomposición.
- **Franja:** `controlar_cortes` llama a `chequear_cortes.py --piezas --voz --texto --fuente` y frena con ❌; hoja de 4 cuadros. Coincide.
