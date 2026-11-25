---
name: edicion-gabriel-alvarez
description: "Edita un crudo vertical en el estilo de Gabriel Álvarez (@soygabrielalvarez): pantalla partida con dibujo IA blanco sobre negro arriba y la persona abajo, destello, moral a pantalla completa, piano. Usar con \"editá como Gabriel Álvarez\", \"estilo Gabriel\", \"pantalla partida con dibujo arriba\"."
---

# Edición Gabriel Álvarez: historia en pantalla partida, destello y moral

## Metadata
- **Dominio:** reels verticales a cámara, orgánico, formato fábula/anécdota -> moral.
- **Stack:** python3 del sistema o PY = `~/.local/share/demucs-venv/bin/python` (numpy, PIL, scipy) · ffmpeg ·
  Groq (`~/Claude-bases/kit-cortes/transcripcion_comun.py`) · `~/Claude-bases/musica-sin-copyright` ·
  FLUX.1 schnell (Hugging Face o mflux local).
- **Origen:** 17/10/26, armada sobre la v6 de Leandro "Recaída y acción"
  (`~/Documents/Personal/2026-10-17 Leandro estilo Gabriel Alvarez/`, v1 5/10 -> v5 8/10 -> v6 más claro y con brillo).
  Análisis: `~/Claude-bases/2026-10-17 analisis edicion Gabriel Alvarez/ANALISIS - como edita Gabriel Alvarez.md` (13 reels).
- Reusa de edicion-mateo: `cortar.py`, `tomas_plantilla.py`, `nuevo.py` (medir crudo, desfase) y `auditar/oido.py`.

## Qué hay en la skill
| Carpeta | Qué es |
|---|---|
| `scripts/` | Pipeline. `nuevo.py` los copia a `<proyecto>/trabajo/` y se corren desde ahí (leen `config.py` vía `comun.py`). Todos responden `--help`. |
| `referencia/estilo.md` | Medidas de Gabriel y lo que se aprendió de v1 a v6 (color, letras, destello, ritmo). |
| `referencia/imagenes.md` | Regla de imágenes literales, estilo base del prompt, tabla frase -> qué se ve -> prompt, motores. |
| `ejemplo_leandro/` | `config.py`, `plan.py`, `tomas.py`, `prompts.tsv`, `frases.tsv` de "Recaída y acción": modelo, no se reusa. |

## El estilo (detalle en `referencia/estilo.md`)
- **Dos actos.** Historia (~70 % del video) en pantalla partida: imagen arriba a todo lo ancho (y 0-830), persona abajo
  (cabeza y torso). Destello de 12 cuadros (naranja -> blanco -> cola roja). Moral (10-22 s) a pantalla completa, sin imágenes.
- **Imágenes: LITERALES a la frase.** Dibujo IA blanco sobre negro limpio (tiza/tinta), un solo sujeto, mucho negro
  vacío, SIEMPRE el mismo personaje (la persona del video). Una cada ~2,3 s, corte seco. NUNCA grabados antiguos ni
  metáforas. Leandro sobre la v6 con grabados de Doré: "No tiene nada que ver la imagen con lo que estoy hablando…
  está muy sobrecargada".
- **Color:** NO oscurecer a la persona. Brillo de cara ~85-90 (0-255; Gabriel 43-95, crudo de Leandro 79, la v4
  oscura daba 68). Casi neutro, viñeta casi nula.
- **Letras:** Poppins Bold palabra por palabra; entra borrosa y gris -> nítida y blanca en 4 cuadros; una palabra clave
  1,9x por bloque de 3-7 palabras. Brillo blanco sutil alrededor (como Gabriel), NO sombra oscura. En la historia, sobre
  la costura; en la moral, sobre el pecho.
- **Ritmo:** voz a 1,08x (Gabriel 4,15 pal/s), 0 pausas >= 350 ms. Música de piano/ambiente sin batería ni voces,
  con el bajón cayendo en el destello.

## Primero: ¿el crudo es HDR?
`nuevo.py` lo mide (`color_transfer` `arib-std-b67` o `smpte2084`) y pone `HDR = True` y `ROTACION` en `config.py`;
`render.py` lo pasa a SDR con VideoToolbox. Avisarle a Leandro que vino en HDR.

## Trigger Conditions
- Pasa un crudo vertical y pide "editá como Gabriel Álvarez", "estilo Gabriel", "pantalla partida con dibujo arriba".
- "como el de Recaída y acción", "historia arriba y moral abajo".
- Nueva versión de un video ya hecho con esta skill (subir VERSION y CAMBIO en `config.py`).

## Step-by-Step Procedure
Desde `<proyecto>/trabajo/`, salvo el paso 1. `<proyecto>` = `<cliente>/03-produccion/AAAA-MM-DD <Cliente> estilo Gabriel`
(lo personal de Leandro: `~/Documents/Personal/`). Estado del trabajo en `<proyecto>/control/ESTADO.md` (qué se hizo,
qué falta, rutas): lo leen los subagentes.

1. **Proyecto nuevo.** Música primero: `python3 ~/Claude-bases/musica-sin-copyright/musica.py elegir --mood <mood> --dur <s>`
   (piano/ambiente en menor, sin batería; decir cuál y por qué).
   ```
   python3 ~/.claude/skills/edicion-gabriel-alvarez/scripts/nuevo.py --carpeta "<proyecto>" --crudo "<video>" \
      [--voz "<audio>.m4a"] --cliente X --tema "Y" [--musica <id>]
   ```
2. **Transcribir:** `python3 transcribir.py` (Groq) -> `palabras/indices.txt`. Elegir TOMAS en `tomas.py`
   (modelo: `ejemplo_leandro/tomas.py`).
3. **Cortar:** `PY cortar.py` (de Mateo) -> `PY pausas.py` -> `tmp/palabras_g.txt` (índice, tiempo, pieza, palabra).
4. **Plan:** `python3 borrador_plan.py` -> `tmp/plan_borrador.py` e `imagenes_ia/frases_borrador.tsv` (propuesta de
   destello, imágenes y bloques: revisar a mano). `plan.py` (plantilla con todo explicado): `IMAGENES` (una por frase, ancladas a la palabra donde entra),
   `DESTELLO_PALABRA` (primera palabra de la moral, ~70 %), `BLOQUES` (subtítulos), `PERSONAJE`. Escribir
   `imagenes_ia/frases.tsv` (frase -> escena literal con `{EL}`). Mirar `python3 render.py linea`.
5. **Imágenes:** `python3 generar_ia.py --seco` (mirar prompts) -> `python3 generar_ia.py` -> `python3 procesar_ia.py`
   -> mirar `control/<VERSION>/imagenes_hoja.jpg`: ¿cada una dice lo que dice la frase? ¿mismo personaje?
6. **Render:** `python3 ~/Claude-bases/kit-cortes/regulador.py esperar` -> `python3 render.py 40 46` (tramo de prueba,
   mirarlo en hoja con `vistazo.py`) -> `python3 render.py` -> `tmp/video.mp4`.
7. **Mezcla:** `PY mezcla.py --sugerir` (DESDE para que el bajón caiga en el destello; ponerlo en `config.MUSICA_DESDE`)
   -> `PY mezcla.py` -> `salida/<FECHA> <CLIENTE> <TEMA> estilo Gabriel <VERSION> <CAMBIO>.mp4` (no pisa sin `--pisar`).
8. **Celular:** `zsh celular.sh` -> `... celular.mp4` (720x1280, < 30 MB). Mandárselo a Leandro.
9. **Control (en cada versión):** `python3 groq_control.py` (palabras contra el corte, pausas >= 350 ms) y
   `python3 contraste.py` (hoja contra 10 reels de Gabriel en 6 momentos) -> `control/<VERSION>_puntaje.md`:
   puntaje del 1 al 10 y "qué falta para 10" (pago / guion / grabación / gratis).

## Ejecución por subagentes
Cada agente se llena a ~150 mil tokens: repartir en tandas, cada una lee y actualiza `control/ESTADO.md`.
- **Imágenes:** `trabajador` escribe frases.tsv y elige semillas; `mecanico` corre generar/procesar y arma la hoja.
- **Render + mezcla + celular:** `mecanico`.
- **Contraste + puntaje:** `trabajador` (mira las hojas y escribe `<VERSION>_puntaje.md`).

## Reglas duras
- **Imágenes literales, mismo personaje, blanco sobre negro.** Si una imagen no se entiende con la frase, se cambia.
  Nada de grabados ni metáforas.
- **Motores de imagen, en este orden:**
  1. FLUX.1 schnell en el espacio oficial de Hugging Face (`generar_ia.py`, por defecto): gratis, cupo de ~2 imágenes
     sin cuenta (después espera y reintenta solo; el cupo vuelve ~24 h).
  2. mflux local en la Mac (`--motor mflux`, ~10 GB de descarga): pedir el OK de Leandro antes de bajarlo.
  3. Higgsfield, cotizando antes y con el OK de Leandro.
  Pollinations no sirve (marca de agua, ignora el estilo).
- **No oscurecer a la persona:** brillo de cara ~85-90. Si Leandro dice "me veo oscuro", subir `COLOR["gamma"]` (más
  bajo = más claro; 0,80 ya lava).
- **Mac:** antes de cada render, `regulador.py esperar` (y `estado`/`arrancar` si está apagado). Transcribir y
  controlar con Groq, no Whisper local. Remotion, si se usa, con `--concurrency=4` como mucho.
- **Música:** base `~/Claude-bases/musica-sin-copyright`, un tema por video, licencia libre. 9 LU bajo la voz (Gabriel
  6; Leandro prefiere más baja: decidir con él), -14 LUFS, pico <= -1 dBTP. `mezcla.py` la chequea y registra;
  `--prueba` no registra.
- No pisar entregas viejas: cada versión con su VERSION y CAMBIO.

## Entregas
En la carpeta del proyecto, con la fecha adelante:
- `salida/AAAA-MM-DD <Cliente> <tema> estilo Gabriel vN <qué cambió>.mp4`
- `salida/... celular.mp4` (< 30 MB, el de mandar)
- `control/vN_puntaje.md` + `control/vN/` (hojas, Groq, contraste).
Decirle a Leandro en una línea dónde quedó.

## Velocidad
- Todos los arreglos de una versión en UNA pasada de render (entero ~90 s de reloj por 55 s de video).
- Probar con un tramo (`render.py 40 46`) antes del render entero.
- Mandar el celular apenas sale; Groq y contraste en paralelo.

## Common Pitfalls
- Grabados antiguos (Doré, Commons): Leandro los rechazó. Ni para salir del paso.
- Cupo de Hugging Face agotado a las 2 imágenes: no buscar otros sitios (el guardián frena subir datos); seguir el
  orden de motores y preguntar.
- Sombra oscura bajo las letras (v4): tapa el brillo y no es Gabriel.
- Objetos del fondo (extintor de Leandro): taparlos con `plan.TAPAR` (máscara fija, cámara quieta).
- Imagen con marca falsa o letras en una esquina: `recorte` (zoom 1,06) en el item de `plan.IMAGENES`.
- `plan.IMAGENES` usa índices de `tmp/palabras_g.json`: si se rehace el corte, revisar los índices (`render.py linea`).

## Verification
- `render.py linea`: historia 63-75 %, moral 10-22 s, una imagen cada ~2,3 s, bloques seguidos sin "MAL".
- Hoja de imágenes: cada una literal a su frase, mismo personaje, blanco sobre negro.
- Brillo de cara ~85-90 en historia y moral.
- `groq_control.py`: todas las palabras, 0 pausas >= 350 ms.
- `mezcla.py`: -14 LUFS, pico <= -1 dBTP. Celular < 30 MB.
- `contraste.py` mirado y `vN_puntaje.md` con puntaje y "qué falta para 10".

## Pendiente
Probado el 17/10/26 en una copia de "Recaída y acción": todos compilan y responden `--help`; `nuevo.py`, `pausas.py`,
`borrador_plan.py`, `procesar_ia.py`, `render.py linea` y `render.py 40 46` (cuadros iguales a la v6), `mezcla.py
--sugerir` y `--prueba` (no registra), `celular.sh`, `contraste.py` y `groq_control.py` (200/200, 0 pausas).
No probado todavía:
- `generar_ia.py` contra Hugging Face (no había cupo) y `--motor mflux` (no está instalado: pide el OK de Leandro).
- Un proyecto nuevo de punta a punta (transcribir -> cortar de Mateo -> pausas -> render entero -> mezcla registrando).
- `render.py` con crudo HDR y con `plan.TOMAS` (variante DX5).
- `borrador_plan.py` propone el destello por puntuación (en Leandro dio 66 %; a mano se eligió 74 %): revisarlo siempre.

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
