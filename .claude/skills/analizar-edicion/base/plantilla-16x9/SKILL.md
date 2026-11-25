---
name: edicion-__NOMBRE__
description: >-
  Edita un crudo a cámara para YouTube horizontal 16:9 en el estilo de __CREADOR__ (completar: qué lo hace
  reconocible en una frase). Usar con "editá como __CREADOR__", "estilo __NOMBRE__" o un crudo horizontal pidiendo
  esa edición. NO usar para: anuncios o Reels verticales (los otros edicion-*), edicion-youtube (pizarra),
  clipear-podcast, guiones.
---

# Edición __CREADOR__ (YouTube 16:9): del crudo al video

## Metadata
- **Dominio:** edición de video horizontal 16:9 para YouTube (1920x1080 a 30 cps).
- **Stack:** base común (`~/.claude/skills/analizar-edicion/base/`: `comun.py`, `plantilla-16x9`) · corte de
  `edicion-youtube/scripts` (transcribir, cortar, control_cortes, clics, caras, bundle) · Python
  `~/.local/share/demucs-venv/bin/python` · ffmpeg · Groq · Remotion 4.0.530 (node_modules de `edicion-heras`).
- **Origen:** __FECHA__, armada con `nuevo_estilo.py --formato 16x9`. Análisis: `<base de análisis de __CREADOR__>`.

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `estilo.json` | Los valores de la base 16:9 y lo que cambia para __CREADOR__ (con el porqué en `cambios`). |
| `referencia/estilo.md` | Lo medido del creador: qué lo hace reconocible, recursos firma, números contra la base. |
| `scripts/preparar.sh` | Arma `<T>` con la forma de edicion-youtube, pasa el crudo HDR a SDR y copia Remotion y `plan.py`. |
| `scripts/plan_cortes_ejemplo.json` | El `plan.json` de cortes (tramo, sacar, pausa_max 0,5, respiro 0,3). |
| `scripts/plan_ejemplo.py` | El plan de un video (recursos, zoom, efectos, música, clave) que escribe `datos.json`. |
| `scripts/render.sh` | Render, voz, música, mezcla, entrega bt709 + copia del celular, hoja y tarjeta de control. |
| `remotion/src/Estilo.tsx` | Cámara a pantalla completa con zoom por tramo + recursos + subtítulo. Lo propio va en `<Recurso>`. |
| `remotion/src/Subtitulos.tsx`, `zona.ts` | Subtítulo abajo-centro y zona segura de YouTube. |

## Lo que viene de la base (no reescribir)
- **Corte de YouTube, no de anuncio** (`edicion-youtube/estilos/pizarra/estilo.md` sección 4): se sacan pausas largas,
  muletillas, errores, repeticiones y arranques en falso; no frases enteras. Respiro de 0,3 s; nada de pegar frases a
  0,1 s como en un anuncio. Los scripts se llaman desde `edicion-youtube`, no se copian.
- **Voz y mezcla** con `comun.py` (`voz`, `mezclar`, `nivelar`, `exportar(formato="16x9")`, `controlar(formato="16x9",
  cortes_yt=T)`): -14 LUFS, pico -1,5, música 15,5 LU bajo la voz con ducking, efectos del banco de Tiago.
- **Cámara:** el crudo entero a pantalla completa (sin recorte vertical). Punch-in (`punch`) o empuje lento (`suave`)
  por tramo en `plan.py`, de 1,03 a 1,25, desde el centro de la cara; t0 y t1 en un corte (plan.py avisa si no).
- **Subtítulo:** Poppins 700 54 px, hasta 5 palabras, abajo-centro (y 900), ancho máximo 1344 px (70 %). plan.py lo baja
  si la boca (con el zoom) llega más abajo, y da error si igual la taparía. Si el creador no quema subtítulos, sacar
  `<Subtitulos>` de `Estilo.tsx` y anotarlo.
- **Zona** (`zona.ts`): título seguro 5 % (x 96 a 1824, y 54 a 1026), letra mínima 32 px y nada importante en la
  esquina inferior derecha (desde x 1440 y desde y 756): la tapan la barra, la marca del canal y la pantalla final.
- Si __CREADOR__ cae fuera de un rango, cambiar el valor en `estilo.json` (y en el componente) y anotarlo en `cambios`.

## Lo propio de __CREADOR__ (completar con el análisis)
- **Recursos firma:** (los 2-3 que están en la mayoría de sus videos; cada uno es un `case` en `Estilo.tsx`; la
  `tarjeta` de ejemplo se borra o se adapta).
- **Ritmo:** cortes por minuto, punch-in por minuto, plano más largo, cada cuánto entra un recurso.
- **Look:** letra, colores, si tiene color propio (cubo horneado antes de Remotion, nunca look en Remotion).
- **Sonido:** música sí o no (y desde cuándo), qué efectos y dónde.

## Preferencias acordadas (valen antes que todo)
- Pedir OK antes de cada paso que no pidió. En el chat, la conclusión en una línea y máximo 3 viñetas; tablas a archivo.
- Muestra de 20 a 30 s antes del video entero (como en `edicion-youtube`).
- Lo que nombra, se ve en ese momento ("esta página", "mirá": la cosa real, no una gráfica que la describa).
- No sacar frases enteras para acortar; tropiezos y tomas falsas sí.
- Medir contra la referencia antes de mostrar: él no tiene que encontrar lo que un script mide.

## Paso a paso
Variables:
```bash
S=~/.claude/skills/edicion-__NOMBRE__/scripts; Y=~/.claude/skills/edicion-youtube/scripts
PY=~/.local/share/demucs-venv/bin/python; B=~/.claude/skills/analizar-edicion/base/comun.py
T="<carpeta del cliente>/03-produccion/<AAAA-MM-DD> __NOMBRE__ <tema>"
```
1. **Crudo, HDR y carpeta:** `bash $S/preparar.sh "$T" <crudo>`. Mira el crudo con `comun.py info`; si es HDR
   (`arib-std-b67` o `smpte2084`) lo pasa a SDR bt709 con `comun.py sdr` (VideoToolbox, `crudo/crudo_sdr.mov`) y
   avisa: decírselo a Leandro. También avisa si el crudo no es 1920x1080.
2. **Transcribir (Groq):** `python3 $Y/transcribir.py "$T"`. Leer con `$PY $Y/palabras.py "$T" texto [t0 t1]` y
   buscar con `buscar "frase"`. Nunca `--local` salvo que Groq falle (y de a uno).
3. **Cortes:** en `$T/plan.json`: `tramo`, `sacar` (errores, muletillas, repeticiones, arranques en falso),
   `pausa_max` 0,5, `respiro` 0,3, `saltos_crudo` "auto". Después:
   ```bash
   $PY $Y/cortar.py "$T" && $PY $Y/control_cortes.py "$T"     # control obligatorio: sale 1 con un ❌
   $PY $Y/clics.py "$T/tmp/voz.wav" <segundos de las uniones>   # (los "sal" de tmp/cortes.json)
   ```
   **Con un ❌ no se sigue:** mover el borde al silencio real (copiar `tmp/piezas.json` al plan como `"piezas"` y
   retocarlo), otra toma o sacar esa parte; cortar y control de nuevo. Los 🟡 se escuchan; las hojas
   `control/cortes/informe/pares_*.jpg` se miran siempre.
4. **Cara:** `$PY $Y/caras.py "$T"` (la usan el zoom y la altura del subtítulo).
5. **Plan:** reescribir `$T/plan.py` para este guion (recursos con `que_se_ve`, zoom, efectos, clave y, si va, música
   de `musica.py elegir`) con los segundos de `$T/palabras.txt`, y correrlo (`$PY "$T/plan.py"`) hasta que no queden
   errores ni avisos. Si hay música: `musica.py registrar <tema> --video "<nombre>" --skill edicion-__NOMBRE__ --ruta "$T"`.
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

## Tanda: mismo estilo pero distinto (19/10/26)
Si son 2 o más videos del mismo cliente, seguir `~/.claude/skills/analizar-edicion/piezas/VARIEDAD_TANDA.md`: mismo
estilo (letra, paleta, caja), pero cada video con su propio hook, orden de arranque, orden de pantallas, color
dominante, fotos y música, asignados en una tabla antes de editar el primero.
