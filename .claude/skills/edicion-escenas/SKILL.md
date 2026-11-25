---
name: edicion-escenas
description: "Formato B de Manu (\"charla con escenas\"): la cara del que habla y, cuando nombra algo mostrable, una escena de 1-3 s a lo ancho con franjas negras (b-roll gratis, nunca IA). Usar con \"editá como Loidi con escenas\", \"charla con escenas\", \"formato B\". NO usar para Loidi con 2 celulares (edicion-manu-loidi)."
---

# Edición Loidi con escenas: del crudo al video

## Metadata
- **Dominio:** edición de video vertical (Reels / anuncios).
- **Stack:** base común (`~/.claude/skills/analizar-edicion/base/`: `comun.py`, esta plantilla) · motor de cortes de
  `edicion-heras` · cámara de `edicion-casaubon/scripts/base.py` · Python `~/.local/share/demucs-venv/bin/python` ·
  ffmpeg · Groq · Remotion 4.0.530 (node_modules de `edicion-heras`).
- **Origen:** 2026-10-19, armada con `nuevo_estilo.py`. Análisis: `~/Claude-bases/2026-10-19 analisis edicion formatos IG Manu/`
  (sección 3, referencias `20261015_DehFC9VRxyr` y `20250930_DPOhO1Kjc5b`). Primera prueba: `~/Trabajo/1 Clientes/Manu
  Casaubon/03-produccion/2026-10-19 formatos IG/B escenas - 10 mi miedo era que las chicas/` (ESTADO.md tiene todo el camino).

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `estilo.json` | Los valores de la base común y lo que cambia para Loidi con escenas (con el porqué en `cambios`). |
| `referencia/estilo.md` | Lo medido del creador: qué lo hace reconocible, recursos firma, números contra la base. |
| `scripts/preparar.sh` | Arma `<T>/escenas/` (Remotion con node_modules enlazados) y hace cámara y palabras. |
| `scripts/cortes_podcast.py` | Paso 2 si la fuente es un podcast horizontal: piezas con `clipear-podcast/cortes.py plan`, crudo recortado a la persona, voz y palabras. `--ajustes` corre bordes de piezas. |
| `scripts/base_vision.py` + `caras.swift` | `base.py` de edicion-casaubon con la cara medida por Vision (3/4 y perfil) y el corte desordenado resuelto (crudo en orden de salida en `tmp/base_orden/`). |
| `scripts/palabras_local.py` | Palabras con Whisper local small (con candado) cuando Groq está al tope. `preparar.sh "$T" --groq` usa Groq. |
| `scripts/buscar_mixkit.py` | Clips de video gratis de Mixkit (solo licencia videoFree) + hoja de miniaturas. |
| `scripts/buscar_libres.py` | Fotos y videos libres de Commons + Openverse (cc0/pdm) + hoja. Lento: en segundo plano. |
| `scripts/musica_bus.py` | Bus de música: hook mudo, entra con la primera escena (12 cuadros), ducking 4 dB, EQ -3 dB 2,5 kHz, calla antes del remate. |
| `scripts/plan_ejemplo.py` | El plan de un video (recursos, efectos, palabras clave) que escribe `datos.json`. |
| `scripts/render.sh` | Render, mezcla, entrega bt709 + copia del celular y tarjeta de control (sale 1 si algo queda en rojo). |
| `remotion/src/Estilo.tsx` | Cámara (con `contraste`) + `Escena` (corte seco o `fundido`) + `Titulo` + `Tipeo` + subtítulo. Lee `fundido`, `contraste` y `sub_entero` de datos.json (los pone plan.py desde `estilo.json`). |
| `remotion/src/Subtitulos.tsx`, `zona.ts` | Subtítulo de la base con `entero` (bloque entero de una, un solo color, como Deh) y zona segura. |

## Lo que viene de la base (no reescribir)
Todo lo de `~/.claude/skills/analizar-edicion/piezas/LISTA_COMUN.md`: HDR, corte y voz, uniones, mezcla a -14,
música, efectos, subtítulo, zona, salida. Si Loidi con escenas cae fuera de un rango, cambiar el valor en `estilo.json` y
anotarlo en `cambios`. Las funciones están en `analizar-edicion/base/comun.py` (`sdr`, `voz`, `mezclar`, `nivelar`,
`exportar`, `controlar`, `cortes`).
Cámara: si el crudo no llega abajo, la franja bajo y 1248 se rellena con el mismo cuadro reflejado, desenfocado y
oscurecido (queda bajo la interfaz del anuncio). Si el creador usa otro encuadre, cambiar `encuadre` en `estilo.json`.

## Lo propio de Loidi con escenas
Números contra las referencias en `referencia/estilo.md`. En corto:
- **Recursos firma** (`Estilo.tsx`): `Escena` (video a lo ancho 1080x1660 con franjas negras de 130 px, **corte seco**
  al entrar y salir como Deh; fundido solo si el cliente lo pide: `estilo.json` `escenas.fundido_cuadros` = 6; foto
  real solo con paneo lineal 64-145 px/s), `Titulo` (2 líneas blancas con sombra, SIN caja, 0,3-2,5 s, con SUS
  palabras), `Tipeo` (frase clave en mayúscula que se tipea, con `tecleo_celular`/`clic_select`).
- **Uniones de escenas:** nunca podcast de 1-4 cuadros entre dos escenas (escena, podcast, escena en 2 s se ve
  entrecortado): si quedan a menos de ~0,5 s, pegarlas (t1 de una = t0 de la otra).
- **Ritmo:** 8-10 escenas por minuto, 1,2-3 s cada una, entran con la primera palabra de la frase (literal o metáfora).
  Tope 45 % del total y de cada tramo de 30 s; los últimos 10-15 s, solo cara.
- **Look:** cara 0,21 del alto, centro y 0,29; cámara con `contraste` 1,08 (el set sale chato y verdoso); subtítulo
  Poppins 56 px #F8F7F3 centrado en y ~1005, encima de la escena, bloque entero de una (sin gris en la palabra que
  viene, sin palabra clave en color: `CLAVE = []`, y cortando el bloque en , . ? !).
- **Sonido:** hook mudo; la música entra con la primera escena, 15,5-15,8 LU bajo la voz, calla antes del remate.
- **Escenas, en este orden:** b-roll del cliente (`B-Roll Manu/_indice.csv`) > Mixkit videoFree > Commons/Openverse
  cc0/pdm. Nada de IA, películas ni virales (derechos). Licencia y URL en `escenas/LICENCIAS.md`.

## Preferencias acordadas (valen antes que todo)
- Pedir OK antes de cada paso que no pidió. En el chat, la conclusión en una línea y máximo 3 viñetas; tablas a archivo.
- Lo que nombra, se ve en ese momento ("esta página", "mirá": la cosa real, no una gráfica que la describa).
- No sacar frases enteras para acortar; tropiezos y tomas falsas sí.
- Medir contra la referencia antes de mostrar: él no tiene que encontrar lo que un script mide.

## Paso a paso
Variables:
```bash
S=~/.claude/skills/edicion-escenas/scripts; H=~/.claude/skills/edicion-heras/scripts; PY=~/.local/share/demucs-venv/bin/python
B=~/.claude/skills/analizar-edicion/base/comun.py
```
1. **Crudo y carpeta.** `T=<carpeta del cliente>/03-produccion/<AAAA-MM-DD> escenas/<NN-tema>`.
   `python3 $B info <crudo>`: si dice `"hdr": true`, avisarle (la cámara lo convierte sola en el paso 3). Después los
   pasos 2 y 3 de la sección A de `edicion-heras` (carpeta, transcripción con Groq).
2. **Corte y voz** con el motor de Heras: `cp $H/heras.py $H/tartamudeos.py $H/uniones.py "$T"/`. En `spec.py`, las
   opciones de fluidez v4 (líneas 17-24 de `$H/spec_ejemplo_agencia.py`) y `UNIONES_PAREJAS = True`; `BLOQUES` del
   guion; `plan()` de `edicion-casaubon/referencia/spec_plan_minimo.py` (solo música); `MUSICAS` con un tema nuevo de
   `musica.py elegir`.
   ```bash
   cd "$T" && MUSICA=A $PY heras.py --solo-audio && $PY tartamudeos.py "$T" && $PY uniones.py "$T"   # los dos en 0
   ```
   **Si la fuente es un podcast horizontal** (no un crudo a cámara), en vez de heras:
   ```bash
   $PY $S/cortes_podcast.py "$T" <spec.json de clipear-podcast> <clip> <x0> <ancho> --fuente "<fuente local>"
   ```
   (x0/ancho = la franja de la persona en el 4K, a todo el alto). Deja `salida/cortes.txt`, `crudo/crudo.mov`,
   `tmp/voz.wav` y `tmp/palabras_salida.json`. En `spec.py` de T, `GIRO = None`.
3. **Cámara y palabras:** `bash $S/preparar.sh "$T"`. Lo que imprime: la cara donde dice `estilo.json` y la barbilla
   en y 1040 o menos (si no, parar y avisarle). Revisar `palabras_revisar.txt` (como en `edicion-casaubon` paso 5).
4. **Escenas, música y plan.**
   - Frases mostrables (literal o metáfora) con sus tiempos de `escenas/palabras.json`: 8-10 por minuto.
   - Buscar por frase: b-roll del cliente; `$PY $S/buscar_mixkit.py "<inglés>" <carpeta nueva>` (hoja de miniaturas,
     pausa entre pedidos); `$PY $S/buscar_libres.py ... --video` en segundo plano. Cada bajada a su carpeta
     `escenas/<nombre>/`, licencia y URL en `escenas/LICENCIAS.md`.
   - Música: `musica.py elegir` y `chequear`, después `$PY $S/musica_bus.py "$T" <tema> --entra <1ª escena> --calla <antes
     del remate> --desde S [--lu 15.8]` (subir a 15,8 si el peor 10 % queda < 10).
   - Reescribir `"$T"/escenas/plan.py` (escenas con `t0/t1/src/desde/foco` o `foto/pan`, `TITULO` con sus palabras,
     `TIPEOS`, `EFECTOS`) y correrlo hasta que no queden errores ni avisos (chequea 1,2-3 s, 8-10,5 por minuto, 45 %
     total y por tramo de 30 s). Si se cambia el corte, los tiempos del plan se corren a mano.
5. **Render y control:** `bash $S/render.sh "$T"/escenas "<NN - nombre>"` (correr con `run_in_background`).
   `CONTROL.md` todo en verde; si no, no se muestra. Después lo de la lista (c) de `LISTA_COMUN.md` que se mira a ojo:
   hojas de pares contra todos los videos del creador (`analizar-edicion/kit/vistazo.py` o `tira.py`), tira de cuadros
   seguidos en cara y contorno, `pares_*.jpg` de `cortes/`.
6. **Juez** (abajo) y **entrega:** la copia de `salida/para ver en el celular/` con `SendUserFile` y la ruta del original.
   Si la carpeta está en Descargas, moverla a la del cliente (`03-produccion`) y dejar un enlace oculto.

## Correcciones
- Cambió solo la música o los efectos: `bash $S/preparar.sh "$T" --solo-audio` (si cambió la música del motor),
  `plan.py` y `bash $S/render.sh "$T"/escenas "<nombre>" --solo-mezcla`.
- Cambió el corte: pasos 2 a 5 de nuevo (el plan se corre con las palabras nuevas).

## Juez antes de mostrar
Antes de mostrarle una versión, el juez de `analizar-edicion/juez/juez.md` (un `trabajador` por versión, con las
hojas de `hojas_juez.py`). Usalo como lista de errores, no como nota: arreglá los errores que marca con segundo y lo
visto, y volvé a juzgar (hasta 2 vueltas) sin preguntarle. La nota sola no decide nada (en la prueba ciega del 19/10
erró 3,5 puntos de media en casos nuevos). Se muestra con la lista de lo que quedó.

## Errores conocidos
- 23/10/26 (Cachetada v4, vale para todos): cada escena de stock muestra CLARO lo que dice la voz, sin audio. Antes del render, `analizar-edicion/kit/hoja_stock.py` y cambiar lo que no se entienda.
(Ir sumando: fecha, qué pasó, cómo se evita. Los de todos los estilos ya están en `LISTA_COMUN.md` (b).)
- 19/10/26 · Juez 7,5 a la prueba con fundido de 6 cuadros: doble imagen en 4 uniones y una "mancha rosa" (el
  colectivo rosa fundiéndose sobre la cara). Por eso corte seco por defecto. Mixkit 100xxx (público en un cine) da
  AccessDenied: buscar otro id. Clip muy oscuro: `vf` en la escena de plan.py (p. ej. `eq=...:gamma=1.3`).
- 19/10/26 · Haar frontal de `base.py` no ve a Manu de 3/4 (2 de 33 cuadros): usar `base_vision.py` (lo hace `preparar.sh`).
- 19/10/26 · Corte desordenado (gancho primero): `base.py` exige mapa hacia adelante. `base_vision.py` arma el crudo en
  orden de salida en `tmp/base_orden/`.
- 19/10/26 · `cortes.py plan` con "apretar" dejó «comunicar» sin la última sílaba y 3 uniones < 0,05 s (control de
  cortes en rojo). Medir la energía del crudo cada 20 ms en cada ❌ y correr el borde hasta el piso con
  `cortes_podcast.py --ajustes`; después preparar, plan con tiempos corridos, `musica_bus --calla` y render.
- 19/10/26 · Whisper local small (`palabras_local.py`) se comió una repetición ("lado de tu vida, en algún") y
  escribió "buling": el subtítulo saltaba palabras que se oyen. Comparar `escenas/palabras.json` contra
  `tmp/palabras_salida.json` (difflib) después de preparar; si faltan, transcribir con large-v3 (`palabras.py --groq`
  cae solo al respaldo mlx si Groq está bloqueado) y `palabras_local.py "$T" escenas --json <voz.json>`.
- 19/10/26 · Openverse tarda más de 2 min y a veces corta: `buscar_libres.py` en segundo plano.
- 19/10/26 · Mixkit devuelve 429 si se piden muchas páginas seguidas: pausa entre pedidos. Los ids 100xxx dan
  AccessDenied al bajar: elegir otros.
- 19/10/26 · La base renderiza a 30 cps y el crudo del podcast es 23,976 (control.md §9 pide los cps del crudo). Sin
  arreglar en la base: el control da ✅ porque mide contra `datos.json`. Arreglo pendiente en `base.py`/`Root.tsx` (fps
  del crudo).
- 19/10/26 · Otro proceso borró la carpeta temporal de Remotion a mitad del render (pruebas A y C): si falla por eso,
  `regulador.py esperar` y relanzar una vez.

## Tanda: mismo estilo pero distinto (19/10/26)
Si son 2 o más videos del mismo cliente, seguir `~/.claude/skills/analizar-edicion/piezas/VARIEDAD_TANDA.md`: mismo estilo (letra, paleta, caja), pero cada video con su
propio hook, orden de arranque, orden de pantallas, forma de lista, color dominante, fotos y música, asignados en una
tabla antes de editar el primero. Fotos usadas en `usadas.txt` de la tanda; al terminar cada uno, tira de cuadros
contra los ya hechos: si arranca igual que otro, se cambia antes de mostrar.
