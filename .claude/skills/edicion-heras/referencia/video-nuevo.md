# Usar el análisis de Heras con un video nuevo

El análisis (`~/Claude-bases/Herasmedia - analisis edicion/guia/`) no se "aplica" como un filtro: se traduce en
decisiones del `spec.py` de cada video. `heras.py` es el motor y no cambia; lo que cambia por video es `spec.py`
(qué se dice, qué va en cada palabra, qué música). Este archivo es el camino de la guía al spec.

## 1. Qué del análisis se traduce en qué

| Regla medida en Heras (guia/00-resumen.md) | Qué decide en el spec |
|---|---|
| Promesa contada antes del segundo 8 (6/8 de los más vistos) | Poner un `titulo` o gigante con el número de la promesa antes de t=8 s ("En menos de / 14 DÍAS") |
| Nunca más de ~3 s sin algo nuevo en pantalla | Revisar `salida/ritmo.txt` (lo escribe `preparar()`): ningún tramo > 3 s |
| Cada número que dice tiene su prueba en pantalla | `contador`, `imagen` (ícono 3D), `pildoras` con el dato, anclados a la palabra del número |
| Hook sin música (7/8) | La primera sección de `musica` arranca después del hook |
| Música por secciones, ~10 dB bajo la voz, cortada en seco antes del remate | 3 secciones en `MUSICAS`/`musica`; la sección termina ~0,1 s antes de la frase remate (`fin: y_b14 - 0.12`) y el remate entra con `impacto_grave` |
| Énfasis por tamaño, nunca color en el subtítulo | Palabras gigantes en Anton (`G.append(...)`), subtítulo siempre blanco |
| Plano mediano corto (3,2 s) | Alternar `a_cara` / `a_panel` y los zooms ZOOM_A/ZOOM_B por pieza (ya automático) |
| CTA "comenta PALABRA" | En orgánico sí. En **anuncios no**: Meta pone su botón; va la flecha (`cta` con `boton=None`) |
| Antes y después del mismo caso (5/8) | Si el cliente tiene capturas reales, `imagen`/`clip` con el antes y el después |
| IA solo como golpe de 3 a 5 s | `clip` de Higgsfield en un momento, nunca todo el video |

Los capítulos con el detalle: 01 (formatos y guion), 02 (subtítulos y letras), 03 (63 recursos con medidas),
04 (sonido y los 30 efectos), 05 (rodaje y ritmo). Un análisis por reel en `../analisis/<id>.md`.

## 2. Pasos para el spec de un video nuevo

1. **Transcribir por palabra** (Groq, rápido):
   ```bash
   ~/.local/share/demucs-venv/bin/python ~/.claude/skills/edicion-kruceros/scripts/palabras.py <trabajo>/palabras <trabajo>/crudo/crudo.mov
   ```
   Deja `palabras/crudo.json` (`words: [{word, start, end}]`). Groq a veces oye mal ("Espera" por "Pero"):
   el texto de los BLOQUES manda, las palabras de Groq solo dan los tiempos.
2. **Girar y medir el crudo:** `SRC = (ancho, alto)` del crudo ya vertical y `GIRO` (`"transpose=1"` si se grabó de
   costado, `"null"` si ya es vertical). Sacar un cuadro y medir los ojos: `CARA = (x_ojos, y_ojos)`,
   `OJOS_SRC = y_ojos`, `OJOS_OUT` = dónde quedan en la salida (~590 para que la cara quede en la zona segura).
   `PIP_VENT` = qué parte del crudo se ve en el recuadro (x, y, ancho, alto, cuadrado alrededor de la cara).
3. **BLOQUES:** una entrada por frase que se queda, con el texto corregido y el rango del crudo:
   `{"id": "B07", "ini": 29.30, "fin": 38.40, "texto": "Después trabajamos contigo uno a uno..."}`.
   Lo que no está en un bloque se corta (tomas falsas, repeticiones). Proponer en el chat qué se saca para acortar.
4. **plan():** anclar cada recurso a una palabra con `at("palabra", "B07", n)` (n = aparición dentro del bloque).
   Estructura típica (ver `scripts/spec_ejemplo_agencia.py`):
   - HOOK sin música: gigante(s) a cara con `pop` y `impacto_zoom`.
   - Promesa con número antes del segundo 8 (`titulo` serif chico + Anton grande).
   - Secciones: `a_panel(t)` cuando entran gráficos (él pasa al recuadro 840x840), `a_cara(t)` al volver.
   - Cada sección con su música; corte en seco antes del remate + `impacto_grave`.
   - CTA: flecha hacia el botón de Meta, sin botón propio.
5. **Mostrar el plan en el chat antes de renderizar**: tabla segundo, palabra, qué entra, por qué (regla de Heras).
   Esperar el OK.

## 3. Catálogo de recursos del motor (heras.py)

Todos los tiempos son de salida (después de los cortes). `x, y` en píxeles de 1080x1920; mantener todo en
y 270-1248 y x 65-1015.

| tipo | campos | se ve como |
|---|---|---|
| gigante (`G.append`) | `grande`, `t_grande`, `ini`, `fin`, `pop` (1.04 por defecto, 1.18 en el hook), `glow` | palabra en Anton blanca con golpe de escala |
| `titulo` | `lineas: [(texto, fuente, tam, dy, color)]`, `y` | Instrument Serif (SERIF / SERIF_I) chico + Anton grande |
| `pildoras` | `items: [{txt, t, x, y, tam, alto, icono: "check"/"x"}]` | pastillas de vidrio que entran con la palabra |
| `checklist` | `items: [{txt, t, icono}]`, `uno_por_vez`, `y`, `alto`, `letra`, `tam_icono` | tarjeta con ícono 3D + texto + check, un ítem por vez con puntos |
| `duelo` | `a/b: {txt, t}` (`\n` para renglones), `t_revelar`, `y`, `ancho`, `alto` | dos tarjetas, rojo con X contra verde con check |
| `contador` | `desde`, `hasta`, `fmt` ("+{}", "${:,}"), `t_contar`, `dur`, `tam`, `sub`/`sobre` | número Anton que cuenta con tics |
| `imagen` | `archivo` (PNG de `higgsfield/png/`), `x`, `y`, `ancho`, `circulo_vidrio`, `flotar` | ícono 3D en círculo de vidrio |
| `calendario` / `grilla` | `n`, `cols`, `celda`, `t_llenar`, `cada` | casilleros que se llenan con tics |
| `linea` | `titulo`, `t_dibujar`, `dur`, `etiquetas_x`, `etiqueta` | gráfico de línea que sube |
| `clip` | `archivo` (mp4), `modo` "area"/"full", `rect` | golpe de video IA (cohete) |
| `flash` | `ini`, `fin` | destello blanco de 0,1 s |
| `cta` | `boton=None` | flecha que rebota hacia el botón de Meta |
| `regalo` | `titulo` | documento borroso ("PASO A PASO") |
| `foto` | `archivo` (`recursos/…`), `modo` "tarjeta" (`x`, `y`, `ancho`, `alto`) o "completa" (`zoom`), `foco` (fx, fy) | prueba social: tarjeta redondeada con la captura del perfil o una foto; o foto a pantalla completa con acercamiento lento (b-roll) y el subtítulo encima |

Efectos (`sfx(nombre, t, pico_db)`): archivos de `audio_lib/sfx/` (la skill trae los 19 en `sfx/`). El spec de
ejemplo trae `AJUSTE_EFECTOS` (whoosh y riser -10 dB, golpes -8, el resto -4) que se suma al pico de cada efecto:
pedido del 29/09, sin eso el whoosh_barrido quedaba a -0,7 dB del promedio de la voz y no se entendía lo que decía.
Mantenerlo en todo spec nuevo.

Íconos 3D: la skill trae 14 en `iconos/` (guion, edición, campaña, estrategia, calendario, cohete, crecimiento,
mundo, trofeo, dinero, celular, palabras 3D). Íconos nuevos: Higgsfield, con OK previo porque gasta créditos
(memoria `higgsfield-hooks-ia-sobre-material-real`).

Música: Pixabay (licencia para anuncios, sin atribución) en `~/Claude-bases/Herasmedia - prueba/audio_lib/pixabay/`.
Siempre dos versiones (A beats, B corporativa) y que elija.

Puntos de entrada (`desde_pista`, segundos: pasada la intro y sobre un golpe), medidos el 29/09/26:

| pista | desde | pista | desde |
|---|---|---|---|
| melodigne-dopamine | 22,0 | retrositive-entreprendre | 46,21 |
| melodigne-structure | 28,0 | retrositive-tutoriel | 44,31 |
| melodigne-victory-road | 9,0 | u_wo28p5ctsf-trader | 5,82 |
| melodigne-vainqueurs | 22,10 | audiocopper-confident | 34,0 |
| melodigne-process | 18,99 | nickogloire-inspirational-pop-upbeat | 36,0 |
| melodigne-working | 27,00 | jeremusic70-inspiring-cinematic-journey | 125,0 (clímax, para el cierre) |
| melodigne-lofi-memory | 21,98 | | |

En una tanda, un trío distinto por video y ninguna pista de arranque repetida (reparto de la tanda del cliente en
(-14 LUFS menos `debajo_db`) y si una pista se queda corta rellena con silencio sin avisar: verificar que
`duración - desde_pista` alcance para cada sección.

## 4. Qué preguntar antes de arrancar

- Qué crudo y para qué cliente (leer el `CLAUDE.md` del cliente).
- Si quiere entrada con IA (1,2 s, gasta créditos) o `INTRO_S = 0`.
- Qué música (A/B) y si hay capturas reales para las pruebas de los números.
- Si lo quiere también editable en Premiere (paso 7 de la skill).


## 5. Prueba social de casos (29/09/26)

Cuando el hablante nombra a un cliente: tarjeta con la captura de su Instagram (foto, usuario con tilde, seguidores)
al decir el nombre, con el hablante en el recuadro; el contador en el número; una foto `completa` de la persona en la
frase del logro (evento, trofeo, escenario, auto). Qué fotos sirven y cuáles no: memoria `prueba-social-que-si-y-que-no`.
Base del caso del cliente: `~/Claude-bases/el cliente - recursos de casos 2026-09-29/` (`_para_videos/` = lo que va a `recursos/`).
