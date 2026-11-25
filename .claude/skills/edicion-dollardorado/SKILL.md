---
name: edicion-dollardorado
description: "Edita un crudo a cámara en el estilo de Dollar Dorado (Toni, @dollardoradoyt): 16:9 dentro del vertical, texto chico palabra por palabra al costado de la cara con una palabra grande, remates en serif cursiva, punch-ins secos. Usar con \"editá como Dollar Dorado\", \"estilo dollardorado\", \"como Toni\"."
---

# Edición Dollar Dorado: del crudo al video

## Metadata
- **Dominio:** edición de video vertical (Reels / anuncios).
- **Stack:** base común (`~/.claude/skills/analizar-edicion/base/`: `comun.py`, esta plantilla) · motor de cortes de
  `edicion-heras` · cámara de `edicion-casaubon/scripts/base.py` · Python `~/.local/share/demucs-venv/bin/python` ·
  ffmpeg · Groq · Remotion 4.0.530 (node_modules de `edicion-heras`).
- **Origen:** 2026-10-25, armada con `nuevo_estilo.py`. Análisis: `<base de análisis de Dollar Dorado>`.

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `estilo.json` | Los valores de la base común y lo que cambia para Dollar Dorado (con el porqué en `cambios`). |
| `referencia/estilo.md` | Lo medido del creador: qué lo hace reconocible, recursos firma, números contra la base. |
| `scripts/preparar.sh` | Arma `<T>/dollardorado/` (Remotion con node_modules enlazados) y hace cámara y palabras. |
| `scripts/plan_ejemplo.py` | El plan de un video (recursos, efectos, palabras clave) que escribe `datos.json`. |
| `scripts/render.sh` | Render, mezcla, entrega bt709 + copia del celular y tarjeta de control (sale 1 si algo queda en rojo). |
| `remotion/src/Estilo.tsx` | Cámara + recursos del creador + subtítulo. Lo propio del creador va en `<Recurso>`. |
| `remotion/src/Subtitulos.tsx`, `zona.ts` | Subtítulo y zona segura de la base. |

## Lo que viene de la base (no reescribir)
Todo lo de `~/.claude/skills/analizar-edicion/piezas/LISTA_COMUN.md`: HDR, corte y voz, uniones, mezcla a -14,
música, efectos, subtítulo, zona, salida. Si Dollar Dorado cae fuera de un rango, cambiar el valor en `estilo.json` y
anotarlo en `cambios`. Las funciones están en `analizar-edicion/base/comun.py` (`sdr`, `voz`, `mezclar`, `nivelar`,
`exportar`, `controlar`, `cortes`).
Cámara: si el crudo no llega abajo, la franja bajo y 1248 se rellena con el mismo cuadro reflejado, desenfocado y
oscurecido (queda bajo la interfaz del anuncio). Si el creador usa otro encuadre, cambiar `encuadre` en `estilo.json`.

## Lo propio de Dollar Dorado (medido en 6 reels H2, 25/10/26; detalle en `referencia/estilo.md` y `estilo.json`)
- **Recursos firma:** chico sans Medium palabra por palabra al lado opuesto de la cara (`Bloques`), palabra grande Bold
  2,3x con fade de 6 cuadros (`Grande`), 2-3 remates serif cursiva centrados bajo el mentón (`Serif`), punch-in seco en
  cada palabra fuerte con 6 niveles 1,00-1,22 (`Camara`), pantallas rehechas sin texto inventado (`Insertos`), placa
  blanca #EFEDF1 (`Placa`).
- **Ritmo:** 43 bloques de texto por minuto; un cambio de cámara cada 2-3 s y nunca más de 3,2 s sin cambio; el remate
  serif y las cifras siempre cortan. Toni además cambia de plano a b-roll rodado (33 %): sin ese material, punch-ins.
- **Look:** franja 1080x790 en y 565 con el fondo del propio crudo desenfocado y levantado (no negro), negro arriba y
  abajo; grading en Remotion sobre el crudo `contrast(1.12) saturate(1.32) brightness(1.06)`; letras blancas, la cola
  del bloque al 60 %; Montserrat (VF) + Instrument Serif Italic.
- **Sonido:** cama de música desde el segundo 0 (14,5 LU bajo la voz, muda en el remate del hook), whoosh en el primer
  punch-in, riser + impacto en el remate serif, whoosh rápido al entrar la tarjeta. `scripts/musica_bus.py`.
- **Lo que hay que escribir por video:** `plan.py` (los `BLOQUES` con `antes | grande | cola` y `~ remate`, la tarjeta,
  los insertos con su tiempo, los efectos). `plan_ejemplo.py` es el del 06 del cliente v2.

## Preferencias acordadas (valen antes que todo)
- Pedir OK antes de cada paso que no pidió. En el chat, la conclusión en una línea y máximo 3 viñetas; tablas a archivo.
- Lo que nombra, se ve en ese momento ("esta página", "mirá": la cosa real, no una gráfica que la describa).
- No sacar frases enteras para acortar; tropiezos y tomas falsas sí.
- Medir contra la referencia antes de mostrar: él no tiene que encontrar lo que un script mide.

## Paso a paso
Variables:
```bash
S=~/.claude/skills/edicion-dollardorado/scripts; H=~/.claude/skills/edicion-heras/scripts; PY=~/.local/share/demucs-venv/bin/python
B=~/.claude/skills/analizar-edicion/base/comun.py
```
1. **Crudo y carpeta.** `T=<carpeta del cliente>/03-produccion/<AAAA-MM-DD> dollardorado/<NN-tema>`.
   `python3 $B info <crudo>`: si dice `"hdr": true`, avisarle (la cámara lo convierte sola en el paso 3). Después los
   pasos 2 y 3 de la sección A de `edicion-heras` (carpeta, transcripción con Groq).
2. **Corte y voz** con el motor de Heras: `cp $H/heras.py $H/tartamudeos.py $H/uniones.py "$T"/`. En `spec.py`, las
   opciones de fluidez v4 (líneas 17-24 de `$H/spec_ejemplo_agencia.py`) y `UNIONES_PAREJAS = True`; `BLOQUES` del
   guion; `plan()` de `edicion-casaubon/referencia/spec_plan_minimo.py` (solo música); `MUSICAS` con un tema nuevo de
   `musica.py elegir`.
   ```bash
   cd "$T" && MUSICA=A $PY heras.py --solo-audio && $PY tartamudeos.py "$T" && $PY uniones.py "$T"   # los dos en 0
   ```
3. **Cámara y palabras:** `bash $S/preparar.sh "$T"`. Lo que imprime: la cara donde dice `estilo.json` y la barbilla
   en y 1040 o menos (si no, parar y avisarle). Revisar `palabras_revisar.txt` (como en `edicion-casaubon` paso 5).
4. **Plan:** reescribir `"$T"/dollardorado/plan.py` para este guion (recursos con `que_se_ve`, efectos, clave) y correrlo
   hasta que no queden errores ni avisos.
4b. **B-roll de internet (obligatorio si el cliente no tiene stock, 25/10/26).** Toni cambia de plano cada 3-5 s y la
   cara está el 8 % del tiempo; la v2 de Pri con 81 % de cara le pareció a Leandro que "falta mucho contenido en stock".
   Base `~/Claude-bases/broll-sin-copyright/` (mixkit, gratis, sin cuenta ni atribución; ver su `LEEME.md`):
   `listas/*.tsv` ya tiene 18 tags listados; elegir ids por nombre, `python3 broll.py bajar-ids <tsv>`, mirar
   `hojas/<id>.jpg` (logos, texto, gente a cámara) y anotar `broll.json` en el plan: un clip por idea del guion (plata,
   casa, viaje, cielo, ciudad, gente viviendo), cara como mucho 35 % y nunca más de 6 s seguidos fuera del hook. Los
   clips van recortados a la franja (1080x608 cover, 30 fps, sin audio) a `public/media/broll/`, con corte seco y
   punch-in lento 1,00→1,06. Registrar cada uno con `broll.py usar <id> "<trabajo>"`.
5. **Render y control:** `bash $S/render.sh "$T"/dollardorado "<NN - nombre>"` (correr con `run_in_background`).
   `CONTROL.md` todo en verde; si no, no se muestra. Después lo de la lista (c) de `LISTA_COMUN.md` que se mira a ojo:
   hojas de pares contra todos los videos del creador (`analizar-edicion/kit/vistazo.py` o `tira.py`), tira de cuadros
   seguidos en cara y contorno, `pares_*.jpg` de `cortes/`.
6. **Juez** (abajo) y **entrega:** la copia de `salida/para ver en el celular/` con `SendUserFile` y la ruta del original.
   Si la carpeta está en Descargas, moverla a la del cliente (`03-produccion`) y dejar un enlace oculto.

## Formato horizontal (clip 16:9 de un podcast o charla, 25/10/26)
El 16:9 NO va entero en la franja 1080x608 (y 656): se reencuadra a escala 1,55 anclado al borde opuesto a la persona
Chico 56 (OCR mediana 53), serif 72, grandes con ancho real medido con PIL. `comun.mezclar` recorta al largo de la voz:
alargar `voz.wav` con silencio hasta n cuadros para que entre la placa. La música arranca donde ya suena (no desde 0).
`crudo.json` para la tarjeta se mide sobre el crudo reencuadrado, no el entero.

## Correcciones
- Cambió solo la música o los efectos: `bash $S/preparar.sh "$T" --solo-audio` (si cambió la música del motor),
  `plan.py` y `bash $S/render.sh "$T"/dollardorado "<nombre>" --solo-mezcla`.
- Cambió el corte: pasos 2 a 5 de nuevo (el plan se corre con las palabras nuevas).

## Juez antes de mostrar
Antes de mostrarle una versión, el juez de `analizar-edicion/juez/juez.md` (un `trabajador` por versión, con las
hojas de `hojas_juez.py`). Usalo como lista de errores, no como nota: arreglá los errores que marca con segundo y lo
visto, y volvé a juzgar (hasta 2 vueltas) sin preguntarle. La nota sola no decide nada (en la prueba ciega del 19/10
erró 3,5 puntos de media en casos nuevos). Se muestra con la lista de lo que quedó.

## Errores conocidos
(Los de todos los estilos ya están en `LISTA_COMUN.md` (b).)
- 25/10/26 v1: plano fijo de 50 s con la franja negra alrededor: el juez le puso 4. Se arregla con punch-ins atados a la
  palabra fuerte (`INICIOS` del plan), fondo desenfocado del propio crudo levantado con `brightness(2.3)` y 3 insertos.
- 25/10/26: chico a 40 px dio cajas de 33-39 en el OCR (palabras sin astas). Se subió a 48; con 48 las cortas siguen
  dando 33-39: se explica en CONTROL.md, no se sube más.
- 25/10/26: un candidato débil cercano le robaba el corte al remate o a la cifra: regla `fuerte_cerca` (ventana 0,9 s).
- 25/10/26: cabeza al borde con zoom 1,26: tope 1,22 y `desplaza_y` 90.
- 25/10/26: el serif centrado a 96 px se partía en 2 líneas sobre el mentón: 84 px, `nowrap`, columna [60, 1020].
- 25/10/26: las ventanas de los insertos tapaban las pastillas de la tarjeta a x 300: x 430 con `scale(0.82)`.
- El enlace simbólico a `media/` no entra al bundle de Remotion: enlace duro (`ln`) o copia.
- El fondo desenfocado se hace con ffmpeg antes (ver `preparar.sh`), no en Remotion: un blur de 28 por cuadro es lento.

## Tanda: mismo estilo pero distinto (19/10/26)
Si son 2 o más videos del mismo cliente, seguir `~/.claude/skills/analizar-edicion/piezas/VARIEDAD_TANDA.md`: mismo estilo (letra, paleta, caja), pero cada video con su
propio hook, orden de arranque, orden de pantallas, forma de lista, color dominante, fotos y música, asignados en una
tabla antes de editar el primero. Fotos usadas en `usadas.txt` de la tanda; al terminar cada uno, tira de cuadros
contra los ya hechos: si arranca igual que otro, se cambia antes de mostrar.
