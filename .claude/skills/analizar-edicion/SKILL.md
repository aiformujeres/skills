---
name: analizar-edicion
description: "Analiza cómo edita un creador (reels, TikTok, YouTube) para llevar su estilo a anuncios, y compara nuestra prueba con la referencia. Usar con \"analizá cómo edita X\", \"quiero copiar este estilo\", \"compará con la referencia\", \"¿cuál era el estilo de Barsol?\". NO usar para editar (edicion-*)."
---

# Analizar cómo edita un creador (y aprender de cada análisis)

## Metadata
- **Dominio:** análisis de edición de video corto · copiar un estilo de orgánico a anuncios de Meta (Reels)
- **Stack:** `reels_ig.mjs` (Chrome sin cuenta) · yt-dlp · Groq whisper-large-v3 (palabra por palabra) · Demucs ·
  OpenCV · OCR y recorte de Apple (Swift) · ffmpeg · subagentes con un brief fijo · Python del venv de Demucs
- **Complejidad:** Alta (un análisis de 10 videos: ~1 h de medición y un analista `trabajador` por video)
- **Origen:** 7 análisis del 27/09 al 02/10/26 en `~/Claude-bases/` y el cruce del 29/09
  (`~/Claude-bases/Analisis de edicion - cruce y metodo 2026-09-29/2026-09-29-cruce-analisis-edicion.md`). La skill la
  pidió Leandro el 02/10/26 a la noche: "una skill para analizar que cada vez que vaya analizando se vaya auto mejorando". El 02/10
  ya había dicho "tenemos información de cómo nosotros analizamos los videos, usala".

## Qué hay en la skill

| Carpeta / archivo | Qué es |
|---|---|
| `kit/` | El único kit de medición. **No se copia a cada análisis**: se corre desde acá. |
| `kit/medir_todo.sh` | Transcribe y mide todos los videos de una carpeta (o de un control) |
| `kit/numeros.py` | Las 33 medidas de cada video, el banco de creadores, la tarjeta de control (`--comparar`, `--videos`, `--anterior`, `--efectos`, bloque POR EVENTO) y qué separa a los más vistos (`--separa`) |
| `kit/crudo.py` | El crudo antes de editar: cuadros repetidos, cara, brillo y los textos del fondo que la tarjeta saca |
| `kit/perfil.py` | De la lista de reels de un perfil a la tabla con vistas, el top N y las hojas de miniaturas |
| `kit/por-formato/` | Detectores de un formato (tarjetas, pantallas de color, franja) |
| `kit/control-pruebas/` | Scripts de control de las pruebas, sin adaptar (boca, texto contra voz, contraste, fluidez, letras, tartamudeos): ver su `LEEME.md` |
| `referencia/brief.md` | Plantilla del brief para los analistas (núcleo fijo + módulo del formato) |
| `referencia/analisis.md` | Plantilla del documento final y de la tarjeta de control |
| `referencia/fuentes/` | Las fuentes enteras: lo que dijo Leandro en 660 mensajes (Barsol v6), los aprendizajes de replicar y generar (Inmenta) y el cruce del 29/09 |
| `referencia/editores.md` | Cómo dicen que editan los profesionales (editor de Casaubon, Madrazo, Heras, Devin): números para comparar |
| `referencia/varios-reels.md` | Método desde el 03/10: el estilo sale de 6 a 10 reels, la prueba se cruza contra todos y Leandro ve la v1 |
| `referencia/control.md` | Lo que mira Leandro: checklist de la prueba antes de mostrarla (escala, fluidez, texto, color, sonido, IA, coherencia, lo descartado) |
| `aprendizaje/registro.jsonl` | Todo lo aprendido: correcciones, errores del método, arreglos del kit, veredictos |
| `aprendizaje/aprender.py` | Anota, agrupa, propone reglas y sube scripts mejorados al kit |
| `aprendizaje/numeros.csv` | El banco: una fila por creador con sus medidas (Heras, Devin, Barsol, John, Casaubon x2, Inmenta, Mateo) |
| `aprendizaje/estilos.md` | Cada creador analizado, qué salió, su veredicto, y lo que se repite entre creadores |
| `piezas/LISTA_COMUN.md` | **Leer antes de escribir código de un estilo nuevo**: lo que se repite en los 8 estilos aprobados (corte, voz, mezcla, música, efectos, subtítulo, zona, salida), los 15 errores que él marca una y otra vez y los controles antes de mostrar |
| `base/` | **La base común en código**: `nuevo_estilo.py` arma la skill de un estilo nuevo ya andando (corte, cámara, subtítulo, mezcla, entrega, control) y `comun.py` tiene las funciones que todos usan (HDR, voz, mezcla, exportar, controlar). Ver `base/LEEME.md` |
| `piezas/INVENTARIO.md` | Cada pieza ya hecha (script, componente, valor) por estilo, con ruta y si él la aprobó. Antes de escribir algo nuevo, buscarlo acá (`grep -i`) |
| `juez/` | El juez calibrado con sus notas viejas: `perfil.md` (cómo puntúa él), `juez.md` (orden del agente), `hojas_juez.py` (las 4 hojas que mira) y `calibrar.py` (compara contra sus notas) |
| `aprendizaje/preferencias.json` | Preferencias de Leandro que mandan sobre cualquier estilo (zona segura, música, voz, mezcla, letra, silencios, final), calibradas con la v4 aprobada del 06 |

## Reglas de Leandro (valen antes que todo lo demás)

- **Respuestas cortas**: primero la respuesta, 3 o 4 puntos como máximo; las tablas largas van al `.md`
  (memoria `respuestas-cortas-tdah`). **Sin rayas (—)** (memoria `sin-rayas-em-dash`).
- **Su OK solo para créditos de IA e instalar algo.** Agentes, renders y trabajo local sin costo se lanzan solos y se
  avisa en una línea qué se lanzó y cuánto tarda (03/10/26: "¿por qué me pide mi OK? Yo quiero que se haga
  automáticamente, ni perder tiempo en eso"). Lo técnico lo decido yo ("fijate qué es lo mejor y tratá de resolver
  vos") (memoria `pedir-ok-antes-de-ejecutar`).
- **Nunca su cuenta de Instagram** ("me la pueden llegar a banear"): lista sin cuenta y videos sueltos con yt-dlp
  (memorias `instagram-bajar-perfil`, `instagram-sin-usar-la-cuenta`).
- **La edición, no el entorno**: "no es por la pared de madera, es por cómo hace las fotos... buscamos la edición, no
  el entorno de él" (02/10, Mateo). El set y la ropa son rodaje.
- **Medir escala, no presencia**: px y % del cuadro, cuántas veces por minuto. "Tiene los recursos" no es "se parece"
  (memoria `copiar-estilo-medir-antes-de-mostrar`).
- **Nada se muestra sin la tarjeta de control** (paso 8). Ya falló dos veces (John 30/09, Mateo 02/10).
- **Después del análisis él espera la edición**: el 06 del cliente (o el anuncio que diga) en ese estilo.
- **Nunca un estilo sacado de un solo reel** (03/10/26): de 6 a 10 del formato copiado; es regla lo que se repite en
  la mayoría; la prueba se cruza en texto contra todos y en imagen contra los 2 o 3 más parecidos; 0 FALLA en
  `chequeo.py`; Leandro ve la v1. Todo en `referencia/varios-reels.md`. La tanda de 11 con un reel cada uno: "quedaron
  muy mal".
- **Cada veredicto se anota apenas lo da** (paso 10), en esta sesión o en cualquier otra.
- **Primero lo gratis**: "soluciones que no cuesten plata", "hay una solución gratis" (4 veces, Inmenta y Mateo, 01-02/10).
  Si hay una salida sin créditos, va primero; los créditos se proponen con el número.
- **Autocrítica antes de mostrar**: "volver a hacer un análisis más a profundidad y ser autocrítico" (3 veces, 30/09 y
  02/10). Repasar `referencia/control.md` entera contra el render, no solo los números.
- **Todo en castellano, también lo que escriben los agentes** ("Escribí en español", John 30/09 y 02/10). Con creadores
  en inglés, cada frase citada va traducida.
- **Tiempo**: decir hora estimada al arrancar y avisar al terminar (pregunta seguido "¿terminaste?"). Si una prueba va a
  tardar más de ~20 min, proponer agentes en paralelo de entrada ("45 minutos para hacer 15 segundos, una locura"):
  `trabajador` si construyen o critican, `mecanico` si solo renderizan lo ya escrito o miden.
- **Trabaja con 5 o 6 sesiones a la vez** y les manda lo mismo ("cruzá con todo lo aprendido"). Antes de cada versión,
  no solo al empezar: `aprender.py arranque` (reglas vigentes y todo lo pendiente, una línea cada una) en vez de releer
  `registro.jsonl` entero, y de `estilos.md` solo la fila del creador en curso. `aprender.py resumen` (reglas para
  proponerle) va solo en el chat de seguimiento o al cerrar, no en cada chat. `referencia/control.md` se sigue leyendo
  entera. En el registro se escribe solo con `aprender.py anotar`.

## Trigger Conditions
- "analizá cómo edita @x", "mirá estos reels y decime cómo los hace", "quiero copiar este estilo"
- "agarrá los 10 videos más vistos de este chabón y hacé un análisis en profundidad"
- "usá toda la data que tenemos", "usá lo que sabemos de cómo analizamos videos"
- Pasa links de reels, un perfil, o una carpeta con videos de otro creador para copiarle la edición
- "compará nuestra prueba con la referencia", "medí el render contra X", "¿se parece?"
- Da un veredicto sobre una prueba de estilo ("me encantó", "muy alejado", "se nota demasiado el recorte")

## Prerequisite Knowledge & Assumptions
- **Python del kit:** `P=~/.local/share/demucs-venv/bin/python` (3.9, con cv2, scipy, PIL, matplotlib, numpy y
  Demucs). El `python3` del sistema no tiene PIL: solo sirve para `palabras.py`, `perfil.py` sin miniaturas y
  `aprender.py`.
- **Groq:** en esta Mac la key está en el llavero (`security find-generic-password -s GROQ_API_KEY`); la línea de
  `~/.config/watch/.env` quedó comentada. `palabras.py` del kit la busca en los dos. 10 videos en menos de 1 minuto.
  Si no hay Groq o hay que ahorrar, transcribir local (`palabras.py --local`, OK de Leandro del 02/10).
- **Chrome** en `/Applications/Google Chrome.app` y node 22 para `reels_ig.mjs` (perfil vacío, sin cuenta).
- **ffmpeg 9:** `-vsync` ya no existe; el kit usa `-fps_mode passthrough`.
- **Esta Mac:** 36 GB y 1,5 TB libres (02/10/26): `medir_todo.sh` mide 2 o 3 videos a la vez.
- **Shazam:** `shazamio` no está instalado en el venv. Para identificar canciones, pedir OK e instalarlo
  (`$P -m pip install shazamio`), o confirmar a mano con correlación cruzada (memoria
  `musica-sale-de-los-propios-videos`).
- **Bases:** los análisis viejos viven en `~/Claude-bases/<Creador> - analisis edicion <fecha>/`; los nuevos, con la
  fecha adelante (`~/CLAUDE.md`, orden de la Mac): `~/Claude-bases/AAAA-MM-DD analisis edicion <Creador>/` y
  `.../AAAA-MM-DD prueba estilo <Creador> - anuncio <N>/`, cada uno con su acceso en
  `~/Trabajo/2 Recursos/Análisis de edición/`. No se mueven (memoria `carpetas-de-claude-no-se-mueven`).
- **Zona segura de Reels** en 1080x1920: x 65-1015, y 270-1248 (memoria `zonas-seguras-meta-reels`).
- **El crudo de prueba** de siempre: el 06 del cliente. La **v4 aprobada** ("quedó excelente", 30/09) está en
  `~/Claude-bases/Prueba tiempos de corte - anuncio 06 2026-09-29/` (`06 - fluido v4.mp4`, `salida/cortes.txt`,
  `tmp/voz.wav`, `spec.py` con `FLUIDO=1`). El mapa de cuadros y los tiempos de palabra verificados están en
  `~/Claude-bases/Prueba estilo Casaubon comunicadores - anuncio 06 2026-09-30/trabajo/` (`mapa_cuadros.json`,
  `piezas.json`, `palabras_john_v3.json`). El crudo original está en
  tiene que estar conectado; viene acostado 1620x1080, `transpose=1`). Medida con el kit, la v4 da: voz -14,2 LUFS,
  música 15,5 LU bajo la voz, mezcla -14,0, cara 18 %, 0 silencios muertos. Lo ya medido del crudo y la v4 (cuadros por
  segundo, cara, brillo, cortes, palabras con tiempos, cámara sin repetidos y máscaras ya hechas) está en `FICHA 06.md`
  de la carpeta de la v4: leerla primero en vez de volver a medir.

## Step-by-Step Procedure (The SOP)

### 0. Variables y lo que ya se aprendió (siempre, antes de hablar)
```bash
SK=~/.claude/skills/analizar-edicion; K=$SK/kit; P=~/.local/share/demucs-venv/bin/python
python3 $SK/aprendizaje/aprender.py arranque     # reglas vigentes y todo lo que todavía no es regla, en corto
$P $K/numeros.py --banco                         # los creadores anteriores y el rango de cada medida
```
De `aprendizaje/estilos.md`, solo la fila del creador en curso (`grep -n "<Creador>" $SK/aprendizaje/estilos.md`),
nunca el archivo entero. De `referencia/control.md`, acá solo los títulos (`grep -n '^## ' $SK/referencia/control.md`):
se lee entera una vez, al planear la prueba (paso 7). Y lo que muestra `arranque` (lo aprendido que todavía no
está en los pasos). Si vuelve a un chat viejo, abrir con el pedido original y lo que falta, en 2 líneas. `aprender.py
resumen` (reglas para proponer) solo en el chat de seguimiento o al cerrar: si marca **PROPONER REGLA**, decírselo en
una línea. Si quedan veredictos pendientes en `estilos.md` (`grep -n -iE 'pendiente|sin veredicto|sin aprobar' ...`), una
línea: "quedan sin veredicto: ...".

### 1. Paso 0 con él (en el chat, antes de bajar nada)
Preguntar solo lo que no dijo:
- Para qué cliente y qué anuncio (por defecto, el 06 del cliente) y qué graba ese cliente (plano, set, pantallas, b-roll).
- Los links o el perfil, y cuántos. **Elegidos a mano** (comparten estilo: todos a fondo, importa el estilo fijo) o
  **perfil entero** (la lista con vistas de todo el perfil, el top 10 a fondo **y 3-5 de los menos vistos de la misma
  época**: sin los de abajo, "lo que separa" es opinión; Heras se hizo 8 contra 8).
- Si hay pares: re-subidas, A/B, un video reeditado, crudo con su editado (lo más preciso que hay).
- Si el editor tiene tutorial, Loom o curso: va primero, pero si no coincide con los videos manda lo medido (el Loom de
  Casaubon decía espaciado -60; los videos van de -30 a -90). Con eso Casaubon salió aprobado a la primera.
- "Pensá cómo plantearlo" con material adjunto quiere decir el análisis entero, no un plan (memoria
  `casaubon-comunicadores-analisis`).
- Si es para orgánico o para anuncio (en orgánico se respetan sus posiciones).

Con eso, el plan en 3 líneas: carpeta, cuántos agentes (un video por analista, `trabajador`), tiempo estimado y créditos (cero
salvo que se generen imágenes). Si no hay créditos, arrancar sin esperar OK (03/10/26); con créditos, esperar el OK.

**Medir el crudo antes de editar** (regla del 03/10/26): `$P $K/crudo.py "<crudo>" [girar] "<salida.json>"` da
cuadros repetidos, cuadros reales por segundo, cara en % del alto y brillo (el 06 del cliente: `girar` 1, repite 1 de cada
5 desde el 10, 23,96 reales por segundo, brillo 0,17; ya medido en `FICHA 06.md` de la carpeta de la v4: leerla
primero en vez de volver a medir). Se descubrió 3 veces por separado porque no se medía. Con
repetidos, se renderiza desde los cuadros reales (`referencia/control.md` §8). Con cara o luz lejos de la referencia,
avisar el **techo del crudo** antes de prometer (el cliente 25-28 % del alto contra John 13 y Mateo B 9-15; Manu 17 % y
cuarto oscuro). El techo se avisa pero no elige el formato: el formato se elige por la edición (paso 7). En una tanda,
el crudo se mide una vez y se pasa la ruta del JSON en la orden. El JSON se guarda como `<prueba>/control/crudo.json`:
la tarjeta saca de sus números los textos del fondo (tapa de libro, cuadro).

### 2. Carpeta y descarga
```bash
R=~/Claude-bases/"$(date +%F) analisis edicion <Creador>"
mkdir -p "$R/videos" "$R/_analisis" "$R/recursos/capturas"
ln -s "$R" ~/Trabajo/"2 Recursos/Análisis de edición/"                          # su acceso en el orden de la Mac
# perfil entero: lista con vistas sin cuenta (12 por página, 3 s entre páginas, tope 480 reels)
node $K/reels_ig.mjs <usuario> "$R/_analisis/reels_todos.json"
$P $K/perfil.py "$R/_analisis/reels_todos.json" "$R/_analisis" 10 --miniaturas  # csv, top.txt, abajo.txt, perfil.txt, hojas
# ANTES de bajar: catálogo de formatos y armados de TODO el perfil (abajo), y sumar a top.txt lo que el top no trae
cat "$R/_analisis/abajo.txt" >> "$R/_analisis/top.txt"                        # los de abajo también se bajan
# elegidos a mano: escribir los códigos (lo que va después de /reel/) en $R/_analisis/top.txt
cd "$R/videos" && while read c; do yt-dlp -q --no-warnings -o "%(upload_date)s_%(id)s.%(ext)s" \
  --write-info-json "https://www.instagram.com/reel/$c/"; sleep 3; done < ../_analisis/top.txt
```
TikTok y YouTube: yt-dlp con el link, mismo nombre `<fecha>_<id>`.

**Perfil entero: catálogo antes del top 10** (regla del 03/10/26). Recorrer las portadas de **todos** los reels
(`miniaturas_hoja_NN.jpg`, 40 por hoja por fecha; rojo = top N, amarillo = 10 veces la mediana) y escribir
`$R/_analisis/formatos.csv` (código, fecha, vistas, formato, armado). Después, la lista de formatos y armados (dónde van
las imágenes, cuántas, tamaño, orden), cada uno con cuántos de N y vistas medianas. Recién ahí se elige el top 10, y a
`top.txt` se suman 1 o 2 de cada formato que el top no trae. En Mateo v3 el top 10 no vio el formato con fondo verde y
la regla promedio dio un solo armado de fotos: Mateo usa muchos.
Si hay re-subidas del mismo video: bajarlas a `videos/repetidos/` y compararlas con `$P $K/pares.py` (desde la raíz).

### 3. Medir (código, sin agentes)
```bash
nohup zsh $K/medir_todo.sh "$R" es 3 > "$R/_analisis/medir_todo.log" 2>&1 & disown   # sobrevive si se cierra la app
$P $K/numeros.py "$R"                                                   # tabla por video + mediana
```
~1-2 min por reel de 1 min. Si el video es en inglés, `en`. Revisar los fps de cada uno (hay de 24). Para frenarlo,
matar por PID, nunca `pkill -f medir.py`: el kit es uno solo y mataría las mediciones de otras sesiones (memoria
`matar-procesos-por-pid`). Mientras mide,
`$P $K/vistazo.py "$R/videos/<stem>.mp4" "$R/_analisis/vistazo/<stem>.jpg" 3 180 12` de cada video.

### 4. Pasada rápida (yo)
Mirar los vistazos y la tabla de `numeros.py` contra el banco: qué formatos hay (letra por formato, "A collage",
"B sentado con tarjetas"...), cuántos de cada uno, el recurso estrella de cada formato y en qué se separa de los
creadores anteriores. Con perfil entero, partir del catálogo del paso 2 (`formatos.csv`) y mirar las vistas
**relativas a la mediana** por formato, con tema, duración y re-subidas al lado.
- **Reglas y tarjeta por formato**, nunca el promedio de formatos mezclados ("algo cambia cada 0,8 s" de Devin salió de
  30 videos de varios formatos; la temperatura de Mateo iba de 3,8 a 23,7 en todos y de 17,3 a 22,8 en el C). Cada
  armado del formato copiado entra al plan con su frecuencia.
- Etiquetar el formato y el recurso de cada video **sin mirar las vistas** (en Tengo un Plan, lo que "parecía" separar
  no se sostuvo a ciegas) y comparar dentro del mismo mes.
- `$P $K/numeros.py "$R" --separa`: qué medidas acompañan a los más vistos (Spearman y tercios). Con menos de 10
  videos es pista, no regla. Antes de creerle, controlar fecha, tema, duración, fijados y re-subidas, y separar
  **alcance de captura**: comentarios cada 100 vistas, likes ocultos y fijados (una re-subida sin el "comentá X" sacó
  1.113 comentarios contra 25.284 con más vistas). En Heras lo que separaba era el plano mediano (4,3 s), el hueco más
  largo sin nada nuevo y el hook sin música (7 de 8 contra 4 de 8), no la cantidad de recursos.
- Si el creador cambió de estilo en el tiempo (Heras cambió de letra 3 veces en 2026), el spec sale de la época actual.

### 5. Brief y analistas
- Copiar `referencia/brief.md` a `$R/_analisis/BRIEF.md` y completarlo: el creador, el pedido con sus palabras, la
  tabla de videos, lo ya medido con números, y el **módulo del formato** (qué medir del recurso estrella). Al copiarlo,
  borrar la cabecera de plantilla y los "Ejemplos de módulo del formato" (el analista no los usa): menos para leer.
- **Un video de ejemplo terminado primero** (el más representativo, lo hace un analista solo, `trabajador`): los demás
  copian ese nivel. Revisarlo antes de largar el resto.
- Después, **un analista por video** (`subagent_type: "trabajador"`: analizar es criterio). `mecanico` solo para
  pasos sin juicio (inventariar cuadros, medir, armar hojas). Nunca `general-purpose` acá: no hace falta navegador,
  este pedido: "Sos analista. Leé una vez el brief: `<ruta>` y seguilo al pie de la letra. Tu video: ... El
  ejemplo terminado está en ... Del ejemplo, leé solo la sección que te sirva de modelo (grep -n '^## ' y sed -n)".
  Guardan el JSON antes del MD (si se cortan por el límite, se relanza solo lo que falta; si se cerró la app, siguen
  vivos y se retoman con SendMessage a su id, memoria `inmenta-analisis-edicion`).
- Miden con los scripts del kit; un método nuevo se valida reproduciendo un número ya medido (el mismo render dio 77 % o
  16 % de "cambio en el corte" según el analista). Escriben en castellano.
- Además de los analistas por video, **uno transversal** (`trabajador`) mide solo el recurso estrella en todos los videos.
- Con 20 videos o más, la síntesis va por tema: juntar la misma sección de todos y un agente `trabajador` por capítulo.

### 5b. Verificar cada propuesta (antes de la síntesis y antes de cada plan)
Regla del 03/10/26. Cada propuesta de los analistas o de un cruce de críticas se re-mide antes de usarla y queda como
**real / a medias / cae**, con el número re-medido, el creador y el video (y segundo) de donde sale. Tabla en
`$R/_analisis/VERIFICACION.md` (o `<prueba>/control/VERIFICACION_vN.md`). Al plan entran solo las reales, y de las a
medias, la parte que se sostuvo. Es lo que se hizo en Barsol v7: de 21 propuestas del cruce de la v6, 2 eran falsas y
17 tenían partes que se cayeron ("40 px como dato de Barsol" y Barsol usa 7-22 px; el 3:1 venía de Casaubon; "37 %
quietos" era grano). En el cruce de John v4, 6 de 7 analistas marcaron como defecto algo que él ya había aprobado:
chequear contra el veredicto del creador en `estilos.md` (su fila, con grep) y `referencia/control.md`.

### 6. Síntesis
- Juntar los JSON en tablas con Python (contar "en X de N", nunca a ojo).
- Escribir `$R/ANALISIS - como edita <creador>.md` con la plantilla de `referencia/analisis.md`. Cada conclusión con
  su número. Separar **lo que separa** (los que más pegan) del **estilo fijo**, y todo por origen: edición / IA /
  rodaje / guion. Filtro: "¿sale con lo que graba el cliente?". Lo de guion va a la skill `guiones`.
- Cada referencia con sus números: una regla sacada de un video se confirma en los demás del formato antes de
  aplicarla ("cambiar de mundo solo por sección" era de John y no vale para Barsol).
- Sumarlo al banco: `$P $K/numeros.py "$R" --guardar "<Creador>"`.
- En el chat: 3-4 puntos y la propuesta para el anuncio. Si la prueba no gasta créditos, seguir con ella sin esperar
  OK (él espera la edición después del análisis); si gasta, esperar el OK.

### 7. Prueba en el anuncio (sin OK salvo créditos)
- **Arrancar de la base común, no de cero**: `python3 $SK/base/nuevo_estilo.py <nombre> --creador "X"` arma
  `edicion-<nombre>/` con todo andando (sigue su `SKILL.md`); solo se escriben los recursos firma en `Estilo.tsx` y los
  cambios en `estilo.json`. Para un script suelto, importar `base/comun.py`, no copiar bloques. Leer `piezas/LISTA_COMUN.md` entera. Corte, voz, mezcla, música,
  efectos, subtítulo, zona y salida se toman de ahí tal cual; solo se cambia un valor si el creador cae fuera del rango
  (y se anota por qué). Lo propio del creador se busca primero en `piezas/INVENTARIO.md` (`grep -i "<recurso>"`): si
  otro estilo ya lo hizo y él lo aprobó, se reusa esa pieza.
- Antes de planear, leer `referencia/control.md` entera (lo que él ya marcó y lo que ya se descartó). Al plan entran
  solo propuestas verificadas (paso 5b).
- Copiar **el formato que hace reconocible al creador y trae vistas**, aunque haya que achicar o reencuadrar al cliente
  (piso: cara ~15-17 % del alto). El que "calza con el crudo" solo si coincide: Mateo v1 usó el primer plano, el
  formato que menos vistas trae, y "se veía quieta" ("es por cómo hace las fotos, él hace múltiples fotos").
- Motor: `edicion-heras` (Remotion, Premiere) si hay gráficos animados; Python + ffmpeg cuadro por cuadro si es corte
  seco (así salió Mateo C).
- Partir de la v4 del 06 (corte, voz y mapa de cuadros aprobados; rutas en "Prerequisite Knowledge"). Video y voz del **mismo mapa** (memoria
  `video-y-voz-del-mismo-mapa`).
- **Plan pantalla por pantalla** antes de animar (así salió Casaubon a la primera), con `preferencias.json` chequeado
  en el plan y no solo en la tarjeta (Mateo v2 copiaba un subtítulo de 25-36 px). Posiciones medidas en alturas de cara
  desde el centro de la cara y después llevadas a la zona segura (a ojo quedaba una grilla pareja).
- En cada recurso, qué de la frase muestra (si no tiene respuesta, se cambia: John 02/10 "el único efecto que no me
  gustó"). Nada de textos que el crudo no dice (Devin 02/10: "sacá los textos inventados").
- IA solo en fondos, objetos y manos; la cara y la voz son las del crudo ("el hook se ve muy falso").
- Orden: pares de cuadros (los primeros, en la intensidad mínima y la máxima del rango del creador) → ~20 s → el
  video entero.
- Traducir de orgánico a anuncio: forma de la música (secciones, cortes, silencios) pero nivel de
  `preferencias.json`; todo en la zona segura; subtítulo bajo el mentón y de 40 px o más; sin CTA de "comentá X" ni
  loop ni placa final (va el botón de Meta); sin canciones ni letras con derechos; un recurso estrella por anuncio y
  arranques distintos entre anuncios.

### 8. Tarjeta de control (antes de mostrar, siempre)
```bash
V=v2   # una carpeta por versión: con dos videos adentro compara la mediana de los dos
mkdir -p "<prueba>/control/$V/videos" && cp "<entrega>.mp4" "<prueba>/control/$V/videos/nuestro_$V.mp4"
zsh $K/medir_todo.sh "<prueba>/control/$V" es 1
$P $K/numeros.py "<prueba>/control/$V" --comparar "<Creador>" --videos <stems del formato que copiamos> \
  --anterior "<prueba>/control/v1" --efectos "<lista de efectos del código de la mezcla>"
# el crudo.json del paso 1 va en <prueba>/control/crudo.json: la tarjeta saca sola los textos del fondo
```
Contra los videos del formato copiado, no contra todo el creador: los formatos mezclados abren el rango (temperatura de
Mateo: 3,8 a 23,7 en todos, 17,3 a 22,8 en el formato C).
Reglas del 03/10/26 (informe de errores frecuentes):
- **Se mide el archivo que se entrega**, el normalizado a -14, no el render. Devin v6: la tarjeta corrió sobre el
  render (-17,1 LUFS contra -14,0 de la entrega) y 8 de los 10 FUERA salían de ahí. Si `total_lufs` no da -14, la
  tarjeta avisa.
- **Defectos puntuales, no solo promedios.** El bloque POR EVENTO lista texto sobre la cara con su duración, tramos
  con letra de menos de 40 px, subtítulos de un instante, música muda al arrancar y efectos por tipo, repetidos y sin
  corte cerca. Devin v6: "NADIE" tapó la boca 1,5 s y `texto_sobre_cara_pct` daba 1 %. Cada línea se mira y se
  corrige o se explica (`referencia/control.md` §12).
- **Cada arreglo pasa por la tarjeta entera**, con la columna "versión anterior" (`--anterior`): lo que EMPEORÓ se
  corrige o se explica. Inmenta v7: el arreglo subió la cabeza hasta el texto. Devin v6: arreglar el ritmo dejó la
  mezcla en -17.
- `sfx_min` no se compara (el detector cuenta los golpes de la música). Los efectos se cuentan desde el código con
  `--efectos`.
Correr la tarjeta es mecánico: si se delega, `subagent_type: mecanico` (corre, junta la tabla y lista los FUERA).
Cada FUERA se corrige o se explica (eso es criterio: el chat o un `trabajador`). Además:
- Repasar **toda** `referencia/control.md` (lo que él ya marcó): la tarjeta sola no vio el plano vacío ni el botón que
  se salía en Barsol v6.
- Revisar el render entero con la cámara aplicada, no el final de cada plano (a 2 cuadros por segundo en general y a 6
  solo a ±0,5 s de cada corte), y contar las piezas del plan que no aparecen. Siempre en hojas: `vistazo.py` cada 0,5 s
  con 12 columnas para el entero y `tira.py <t-0,5> <t+0,5> ... 5` alrededor de cada corte; nunca cuadros sueltos uno por
  uno (un cuadro suelto solo para un detalle, recortado a esa zona).
- Lo que el LEEME o el plan dan por hecho se vuelve a medir sobre el mp4 con el mismo número que lo encontró (Barsol
  v5: "13 cuadros quieta" eran 3 a 5).
- Si la IA toca a la persona, la boca del render contra la del crudo (`kit/control-pruebas/boca.swift`), r 0,95 o más.
- Recursos y efectos cada 30 s, imágenes por frase, cómo entran, y 3-4 pares lado a lado mirando la edición. Con el
  veredicto, cuadro a cuadro contra cada original (8-14 pares): "comparar frames con frames... ayudó mucho".
- Autocrítica: releer la prueba como si fuera él, con `referencia/control.md` al lado, y corregir antes de mostrar.
- **Juez (antes de mostrar, siempre)**: él no tiene que ser el primero en ver los errores.
  ```bash
  $P $SK/juez/hojas_juez.py "<entrega>.mp4" "<prueba>/juez/$V" <original1> <original2> ... [--tramo t0,t1]
  ```
  Después un agente `trabajador` con esta orden: "Sos el juez de edición. Leé enteros `$SK/juez/juez.md` y
  `$SK/juez/perfil.md` y juzgá `<prueba>/juez/$V/` siguiendo juez.md; escribí `juicio.json` ahí." Se usa como lista
  de errores, no como nota: se arreglan los errores que marca con segundo y lo visto, y se vuelve a juzgar, hasta 2
  vueltas, sin preguntarle. Se le muestra con lo que quedó. La nota sola no decide nada: en la prueba ciega del 19/10
  acertó en los casos con los que se ajustó (error 1,4) pero erró 3,5 en casos nuevos, sin acertar el orden entre
  versiones (calibración en `~/Claude-bases/2026-10-19 juez de edicion - calibracion/`).

Tabla en `<prueba>/control/CONTROL.md` con la plantilla de `referencia/analisis.md` (medida, nuestro, versión
anterior, rango, estado, qué se hizo); si falta o no tiene la versión, la tarjeta avisa. Recién ahí se muestra, con una línea de qué se revisó y qué quedó distinto, el video al
final del chat y una copia liviana para el celular (memoria `videos-al-celular-copia-liviana`). Si se muestran dos
versiones: en qué segundo cambian, el cuadro de ese momento y cuál recomiendo (no distingue versiones casi iguales).

### 9. Cierre: aprender (obligatorio, al terminar el análisis y al terminar la prueba)
1. Cada corrección que dio en el chat durante el trabajo ya tendría que estar anotada (se anota en el momento):
   `python3 $SK/aprendizaje/aprender.py anotar <tipo> "<qué pasó y qué cambia>" "<Creador>" <area>`.
   Reusar un tipo de `aprender.py tipos` si encaja; si no, uno nuevo corto (`control-edicion-no-entorno`).
   También se anotan los errores del método que encontré yo (un número que no cerró, un detector que falló).
2. Scripts: `python3 $SK/aprendizaje/aprender.py kit "$R"`. Lo que se escribió para este análisis va en
   `$R/_kit_extra/`; si es general y anduvo, `aprender.py subir <archivo> [por-formato]`. Un arreglo a un script del
   kit se hace directo en `$K` (guardando la versión vieja en `kit/_versiones/`) y se anota con área `kit`.
3. `aprendizaje/estilos.md`: la fila del creador y "Lo que se repite entre creadores" (sube el conteo o se anota la
   contradicción con su número).
4. "Notas del método" al final del ANALISIS (agentes, tiempo, qué falló).
5. `python3 $SK/aprendizaje/aprender.py resumen`. Si algo pide PROPONER REGLA: una línea en el chat. Con su OK, se
   escribe en "Reglas aprendidas" (abajo) o en el paso que corresponda, y `aprender.py regla <tipo>`.
6. La memoria del proyecto del creador (`<creador>-analisis-edicion`, como las anteriores) con dónde quedó y qué falta.
7. `python3 $SK/aprendizaje/aprender.py cierre "$R" "<Creador>"`: no se da por cerrado mientras diga FALTA.
8. Al final del mensaje, una línea: "Aprendí: ..." y otra con dónde quedó la carpeta.

Además, todas las mañanas a las 9 la tarea programada `aprender-analizar-edicion` lee los chats de edición del día anterior, anota lo que se haya escapado (`aprender.py ya-anotado` antes de anotar), junta tipos repetidos con `aprender.py fusionar` y le propone a Leandro las reglas nuevas. Igual se anota en el momento: la pasada es la red.

### 10. Veredicto (cuando llegue, en esta sesión o en otra)
Apenas diga algo de una prueba de estilo: `aprender.py anotar veredicto-<creador> "<lo que dijo, literal>" "<Creador>"
prueba`. Cómo leerlo: "me encantó, igual..." o "la mejor que hicimos, se puede mejorar" es **aprobado con
correcciones** (se sigue iterando); "no me termina de convencer", "flojo", "lejos todavía", "muy alejado" es
**rechazo**. A veces manda una captura con el segundo a la vista: leer la imagen y ubicar el momento. Dicta por voz:
"Hitfield" es Higgsfield, "Ipsis" es lipsync, "Victorelas" es Víctor Heras, "nano enana" es Nano Banana, "ChagPT" es
ChatGPT. Después, la columna Veredicto de `estilos.md`, y si es una corrección que vale para otros estilos, su propio tipo.
Si había juicio del juez para esa versión, anotar su nota y la de él en
`~/Claude-bases/2026-10-19 juez de edicion - calibracion/datos/nuevos.jsonl` (`{"video", "referencias", "nota_leandro",
"frase", "nota_juez", "fecha"}`): cada diferencia de 2 o más puntos es una regla del `perfil.md` que hay que corregir.
Si la versión queda aprobada, sumar sus piezas a `piezas/` (una fila por pieza en jsonl: `python3 $SK/piezas/_fuente/agregar.py < filas.jsonl`).
Si lo aprueba y pide skill ("armá un skill de esto"), la skill de edición nueva se arma aparte (`skill-extractor`).
Al copiar un estilo nuevo: 2 a 5 referencias, las 4 especificaciones (cortes, subtítulos con tipografía exacta, efectos, detalles), capturas de qué copiar y qué NO, revisión cuadro por cuadro y recién después crear la skill: `referencia/receta-para-copiar-estilos.md`.
Si la versión pasa a ser la mejor del estilo (aprobada, o la que reemplaza a una rechazada), copiar su versión liviana a
`~/Claude-bases/Ejemplos de estilos de edicion/` (`cp -c`, reemplazando la anterior de ese estilo) y actualizar su
fila en el `LEEME.md` de esa carpeta.

### 11. "¿Cuál era el estilo X? Mostrame uno"
Un video por estilo en `~/Claude-bases/Ejemplos de estilos de edicion/` (pedido del 02/10/26: "que quede uno para ver
cómo lo hacemos; si te lo pido, me lo das y listo"). Se manda ese archivo con SendUserFile y una línea de qué es y su
veredicto (del `LEEME.md` de la carpeta). Sin análisis ni propuestas, salvo que las pida.

## Reglas aprendidas
Las de antes del 02/10/26 ya están en los pasos de arriba. Las nuevas entran acá con su OK, con fecha y de dónde
salieron, y se marcan con `aprender.py regla <tipo>`.
- **02/10/26** (pidió "agregásela ya" con todo lo aprendido): primero lo gratis, autocrítica antes de mostrar, todo en
  castellano, la IA no toca la cara, efectos que no se repiten, comparar contra el formato copiado, una carpeta de
  control por versión, elegir el formato por la edición y no por el crudo. Están en las reglas, los pasos 7-8 y
  `referencia/control.md`.
- **03/10/26** (informe de errores frecuentes, aprobado por Leandro): medir el crudo antes de editar (paso 1,
  `kit/crudo.py`); catálogo de formatos y armados de todo el perfil antes del top 10 (paso 2); reglas y tarjeta por
  formato (paso 4); verificar cada propuesta antes del plan (paso 5b); la tarjeta mide el archivo entregado y los
  defectos puntuales, y cada arreglo pasa por la tarjeta entera con la versión anterior (paso 8, `control.md` §12);
  música en un solo rango, 12-16 LU bajo la voz (`control.md` §7).

## Ideas sin construir (de las investigaciones del 29-30/09; proponer cuando haga falta)
- Ritmo en columnas separadas (cortes de cámara, cambios de gráfico, cambios de subtítulo) y el hueco más largo sin
  nada nuevo fuera del subtítulo, con `eventos.py` y las cajas del OCR: fue lo que más separó en Heras.
- Música medida solo mientras habla y sin los golpes de efecto (hoy `musica_hablando_db` es una aproximación).
- Cada efecto contra el corte más cercano para separar efectos reales de golpes de la música (`sfx_min` está inflado).
- Anclar cada palabra de Groq al arranque de la voz en `vocals.wav` (alineador forzado), y caras con Apple Vision en
  vez de Haar.
- `pares.py --ab` para los A/B del creador (restar el audio y medir el residuo de imagen por bloques): lo que cambia
  entre variantes es lo que el creador no tiene resuelto.
- Adaptar al kit los scripts de `kit/control-pruebas/` (fluidez, letras, contraste, boca, texto contra voz).
- Modo "anuncios de una página" de la Biblioteca de anuncios (ordenar por posición, copias y relanzamientos).

## Common Pitfalls & Error Handling
- **Si síntoma:** la transcripción sale en inglés. **Fix:** `IDIOMA=es` (Barsol y John salieron en inglés por eso).
- **Si error:** `Unrecognized option 'vsync'`. **Fix:** el `tira.py` viejo; el del kit usa `-fps_mode passthrough`.
- **Si síntoma:** muchos SFX detectados. **Fix:** el detector cuenta golpes de la música (Barsol: 55-132 detectados,
  13-25 reales). Confirmar cada uno con `espectro.py`.
  7,38 contra 8,08); las pausas salen de la voz separada (`pausas.json`), no de Groq.
- **Si síntoma:** la transcripción trae frases que nadie dijo, o una sola frase. **Fix:** Whisper inventa sobre la
  música, y si la canción tiene voz transcribe la canción: transcribir desde `stems/vocals.wav`.
- **Si síntoma:** el texto parece entrar a tiempo pero él dice "a destiempo". **Fix:** el OCR del kit va a 3 cuadros
  por segundo y no ve un adelanto de 1-2 cuadros: `kit/control-pruebas/texto_vs_voz.py`.
- **Si síntoma:** `con_cara_pct` bajo con la persona a la vista. **Fix:** el detector (Haar) no ve caras de perfil ni
  oscuras; mirar la hoja.
- **Si síntoma:** `cortes_min` bajo en un estilo de imágenes que cambian. **Fix:** cuenta de menos cuando cambia una
  imagen chica (Mateo v1: 7,2 por minuto contra 12 a mano); contarlo en la línea de eventos.
- **Si síntoma:** un analista no puede leer las hojas o da un error de tamaño de imagen. **Fix:** las hojas miden
  2180 px de ancho y con más de 20 imágenes en la conversación el límite es 2000 px por lado: que lea de a pocas o use
  `vistazo.py`.
- **Si síntoma:** el LEEME dice que algo se corrigió. **Fix:** medir el mp4 con el mismo número que lo detectó; el plan
  no es el render (la gigante salía 50-80 px más arriba que en el plan).
- **Si síntoma:** `subtitulo_px` no coincide con el tamaño de letra del spec. **Fix:** el kit mide el alto de la caja del
  OCR en 1080x1920 (con sombra), no el cuerpo de la letra: en Mateo v2 la caja da 45 px y la mayúscula 30.
- **Si síntoma:** muchos "cortes" en un video sin cortes de cámara. **Fix:** son cambios de imagen o de gráfico; el
  analista los separa en la línea de eventos.
- **Si error:** `reels_ig.mjs` no encuentra la consulta. **Fix:** Instagram cambió la página; pasar los links a mano
  (`top.txt`) y avisar. Nunca entrar con su cuenta.
- **Si síntoma:** yt-dlp se bloquea. **Fix:** pasa a los ~180 pedidos; esperar y seguir con 3 s entre pedidos.
- **Si síntoma:** un analista se cortó por el límite de uso. **Fix:** relanzar solo los videos sin JSON en
  `por_video/`.
- **Si síntoma:** un video no se lee o la lectura cuelga. **Fix:** iCloud lo dejó sin bajar (memoria
  `icloud-archivos-dataless-no-se-leen`); trabajar en `~/Claude-bases`.
- **Si síntoma:** `numeros.py` deja vacías las columnas de color. **Fix:** se corrió con `python3`; usar `$P`.
- **Si síntoma:** `sumar.py` falla. **Fix:** solo lee el esquema de "eventos" (Barsol, John, Inmenta) y espera nombres
  `AAAAMMDD_`; para el resto, juntar los JSON con Python a medida.
- **Si síntoma:** un detector de `por-formato/` da cajas raras. **Fix:** tienen medidas escritas a mano de un video
  (`medir_tarjetas.py`: zona del subtítulo y 500-700, x > 570); revisarlas arriba del archivo.
- **Si síntoma:** el disco se llena. **Fix:** `medir_todo.sh` ya borra `_dm` y `audio.wav`; los `stems/` pesan ~50 MB
  por minuto de video. Remotion deja ~400 MB por render en `$TMPDIR` (memoria `remotion-llena-el-disco`).
- **Si síntoma:** la tarjeta de control marca la música FUERA de la preferencia con un render que suena bien.
  **Fix:** la preferencia está en LU del kit, música y efectos juntos (12-16; la v4 aprobada da 15,5); si él aprobó otro
  nivel, actualizar `preferencias.json` y anotarlo.
- **Si síntoma:** `sfx_min` da 28 por minuto en un video con 0 efectos (Manu 03/10). **Fix:** el detector cuenta los
  golpes de la música; la tarjeta ya no lo compara. Contar los efectos desde el código con `numeros.py --efectos`. La
  medida automática sin la música sigue pendiente (separar repeticiones con REPET falló en 3 de 4 pruebas).
- **Si síntoma:** la tarjeta da letra de 300 px o mucho texto fuera de zona y en el video no hay. **Fix:** el OCR lee
  el fondo (tapa de libro, cuadro). Medir el crudo con `kit/crudo.py` y dejar `control/crudo.json`: la tarjeta saca
  esos textos (Manu v2: fuera de zona de 43 % a 12 %). Lo que el OCR inventa en el fondo puede quedar: mirarlo.
- **Si error:** una prueba de Remotion pasada por AirDrop no arma (`Cannot find native binding` de rspack o "installed
  esbuild for another platform") y el binario desapareció. **Fix:** llegaron en cuarentena y macOS los borra al primer
  uso. Con su OK: reponer lo que falte del zip (`unzip -p`) y `xattr -d com.apple.quarantine` solo a los Mach-O de
  `node_modules`, comparando md5 con `~/.claude/skills/edicion-heras/remotion/node_modules`. Antes de correr nada
  (John 02/10, registro `kit-airdrop-cuarentena`).
- **Si síntoma:** después de un `pip install` en el venv falla Whisper o Demucs. **Fix:** pip sube numpy a 2.x aunque
  se le pase constraint; volver a `$P -m pip install numpy==1.26.4` y probar `import torch, demucs`.
- **Si error:** `No such filter: 'drawtext'`. **Fix:** el ffmpeg de Homebrew de esta Mac no trae drawtext; rotular las
  hojas con Pillow.
- **Si síntoma:** un recurso de la referencia puesto "porque el creador lo usa" no le gusta. **Fix:** escribir en el
  plan qué de la frase muestra cada recurso (`referencia/control.md` §9); el que no tiene respuesta se cambia.

## Verification
- [ ] `$R/_analisis/medidas/<stem>/volumen.json` existe para cada video y `numeros.py "$R"` muestra la tabla entera.
- [ ] Hay un JSON y un MD por video en `por_video/`, y cada conclusión del ANALISIS tiene "en X de N" o un número.
- [ ] El creador está en el banco (`numeros.py --banco`) y en `estilos.md`.
- [ ] La prueba pasó por `numeros.py --comparar` y cada FUERA está corregido o explicado en `CONTROL.md`.
- [ ] `aprender.py cierre "$R" "<Creador>"` no dice FALTA, y las correcciones y el veredicto están en `registro.jsonl`.
- [ ] La prueba pasó por toda `referencia/control.md` y por la autocrítica antes de mostrarse.
- [ ] Ningún texto para él tiene rayas (—).
