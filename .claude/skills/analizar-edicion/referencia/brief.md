# Plantilla del brief para los analistas

Copiar a `<raiz>/_analisis/BRIEF.md` y completar lo que está entre `{llaves}`. Sale del brief de Mateo (02/10/26), el
más completo. El núcleo vale para cualquier creador; el **módulo del formato** se escribe para cada uno después de la
pasada rápida (ejemplos al final). Cada analista lo lee entero antes de empezar.

---

# Brief: análisis cuadro por cuadro de un reel de {creador}

Castellano, frases cortas, **sin rayas largas (—)**: usar coma, paréntesis o punto.

## Para qué

{creador} ({@usuario}, {seguidores}) hace {de qué son sus videos}. Leandro pidió {el pedido, con sus palabras} para
llevar ese estilo a **anuncios de Meta (Reels)** de {cliente}: {qué graba el cliente: plano, set, si hay pantallas o
b-roll}.

Ya analizamos a otros creadores ({lista de estilos.md}). Lo que más nos costó:
- copiar "los recursos" sin la **escala** (cuánto ocupa cada cosa, cuánto dura, cuántas veces aparece). Medí siempre
  en px y en % del cuadro.
- no separar lo que es **guion**, **rodaje** y **edición** (y mirar el entorno en vez de la edición: "buscamos la
  edición, no el entorno de él").
- copiar posiciones de orgánico que en un anuncio quedan tapadas: la interfaz de Reels tapa todo lo que esté fuera de
  **x 65-1015, y 270-1248** (en 1080x1920).
Queremos saber **qué hace, cómo lo hace exactamente (medido) y por qué**, para rehacerlo con código (Python + ffmpeg +
Remotion) sin inventar nada.

## Los {N} videos (`<stem>` = `<fecha>_<código>`)

| puesto | stem | vistas | x mediana | dur | fps | formato (primera mirada) | tema |
|---|---|---|---|---|---|---|---|

{Descripción corta de cada formato visto en la pasada rápida: "confirmalo o contradecilo con medidas".}

## Lo que ya medimos (todo en la carpeta)

Raíz: `{raiz}` (si tiene espacios, siempre entre comillas).

- `videos/<stem>.mp4` y `videos/<stem>.info.json` (caption, likes, comentarios).
- `_analisis/palabras/<stem>.json|txt`: transcripción por palabra (Groq). Los tiempos pueden estar corridos hasta
  0,5 s: confirmá con la energía de la voz. Nombres propios pueden salir mal.
- `_analisis/medidas/<stem>/`:
  - `linea.txt`: **todo junto en orden**: palabras, ✂ CORTE (pueden ser cambios de imagen o de tarjeta, no de
    cámara: confirmalo), ♪ SFX (tipo tentativo; el detector también cuenta golpes de la música), ☺ cara (alto y
    centro en fracciones), ▭ TEXTO (OCR) y ⏸ PAUSA. Leelo entero.
  - `linea_fondo.txt`: lo que **no es edición**, para descontarlo al leer `linea.txt`: ♫ golpes de la música,
    ♪≈ SFX de `linea.txt` que caen en un golpe (probable música; si la cabecera dice que al azar caería un % alto,
    confirmalo de oído) y ▭ FONDO (texto del cuadro, libro o remera; "posible" se confirma con un cuadro). Leelo
    entero junto con `linea.txt`.
  - `hoja_XX.jpg`: 4 cuadros por segundo, 50 por hoja, con el tiempo arriba a la izquierda.
  - `textos.txt|json` (OCR de Apple: entra/sale, alto en px, si cae en la zona segura, si repite la voz;
    orientativo), `pausas.txt` (medidas en la voz separada), `volumen.json` (LUFS), `medidas.json` (crudo),
    `stems/` (Demucs: vocals, drums, bass, other).
- `_analisis/numeros.csv`: las medidas de cada video y la mediana (ritmo, voz, música, cara, color, texto).
- `_analisis/vistazo/<stem>.jpg`: un cuadro cada 2-3 s, para orientarte rápido.
- {Lo ya medido en todos, con números: rango de voz, música, palabras/s, pausas.}

## Herramientas

`P=~/.local/share/demucs-venv/bin/python` · `K=~/.claude/skills/analizar-edicion/kit`

Usá siempre `$P` (es el único Python con PIL, numpy, scipy, matplotlib y cv2). ffmpeg 9: `-fps_mode passthrough`, no
`-vsync`.
- Cuadro por cuadro: `$P $K/tira.py "<video>" <t0> <t1> "<salida.jpg>" [cada_n=1] [ancho=240] [x,y,w,h en fracciones]`.
- Cuadro entero: `ffmpeg -nostdin -v error -y -ss <t> -i "<video>" -frames:v 1 -q:v 2 "<salida.jpg>"`, solo para
  medir un detalle a resolución completa, y recortado con `-vf crop=w:h:x:y` a esa zona (bordes, letras, esquinas)
  antes del Read. **Para ver qué pasa, siempre hojas** (`hoja_XX.jpg`, `vistazo.py`, `tira.py`): una hoja de 12
  cuadros gasta casi lo mismo que un cuadro suelto. Nunca Read de cuadros sueltos uno por uno.
- Hoja de un tramo: `$P $K/vistazo.py "<video>" "<salida.jpg>" <cada_s> <ancho> <cols> <t0> <t1>`.
- Sonido: `$P $K/espectro.py "<raiz>/_analisis/medidas/<stem>" <t0> <t1> "<salida.png>"` (ventanas de 6-10 s).
  whoosh = mancha ancha de 0,1-0,8 s; golpe = raya vertical con graves; click = raya fina aguda; música = patrón.
- OCR de un cuadro: `$K/ocr <imagen.jpg>`. Colores: `$P -c "from PIL import Image; ..."` con `getpixel`.
- Cambios entre cuadros (entradas y salidas de gráficos, saltos de la persona): `$P $K/eventos.py "<video>" "<out.json>"`.
- **Medir en px:** abrí el cuadro entero con PIL y buscá el borde (la fila o columna donde el color salta) en vez de
  estimar a ojo.
- {Detectores del formato, si aplican: `$K/por-formato/medir_tarjetas.py`, `pantallas.py`, `franja.py`,
  `zoom_cortes.py` (instrucciones arriba de cada archivo; revisar lo que tienen escrito a mano).}

Guardá lo tuyo en `_analisis/tiras/<stem>/`, `_analisis/espectros/<stem>/` y `recursos/capturas/`.

## Método (todo obligatorio, en este orden)

1. Leé `info.json`, la transcripción, `linea.txt` entero, `textos.txt`, `pausas.txt`, `volumen.json` y su fila de
   `numeros.csv`.
2. Mirá **todas** las hojas en orden y armá la **línea de eventos**: una fila por cada cosa que entra o cambia en
   pantalla (gráfico, texto, imagen, cambio de plano, zoom, color): t0, t1, capa, qué es, qué dice en ese momento,
   palabra que lo dispara, desfase en cuadros, función. **Esta tabla es lo más importante.**
   - **Desfase con signo y por capa**: negativo = antes de la palabra. Se anota aparte para subtítulo, texto grande e
     imagen (en Mateo la imagen entra 5-13 cuadros antes; los subtítulos suelen ir de -0,25 a +0,14 s).
   - **Escena** (vocabulario cerrado): `completa_subtitulo`, `cara_abajo_grafico_arriba`, `cara_en_tarjeta`,
     `dividida`, `frase_completa`, `contador`, `mockup_ui`, `duelo`, `lista`, `broll`, `sin_recurso`.
   - **Transición**: `corte`, `flash` (1-2 cuadros), `whip` (~4), `negativo`, `zoom_blur`, `blur_in`,
     `tarjeta_que_crece`, `empuje`, `corte_en_accion`, `tapar_lente`, `negro`. Con sus cuadros y si marca sección
     (Heras: ~81 % cortes secos).
   - **Animación**: cuadros de entrada y de salida, qué se anima (opacidad, escala, x, y, blur, máscara), escalonado y
     curva (`corte`, `lineal`, `suave`, `rebote`). Lo profesional: 2-3 propiedades, salida más rápida que la entrada,
     nada lineal; el rebote se lee como plantilla.
3. **Hook (0 a 3 s) cuadro por cuadro**: qué hay en el cuadro 0, primeras palabras, cuándo entra el primer recurso.
4. **{El recurso estrella del formato}, medido a resolución completa** (ver módulo del formato).
5. **Prueba muda**: leé solo los textos del OCR en orden; ¿cuentan el video sin audio? ¿Se apaga el subtítulo cuando
   entra un titular? **Subtítulo** (al menos 6 bloques a resolución completa): familia estimada, peso, color hex, contorno o sombra,
   alto de la "x" y de mayúscula en px, ancho del bloque, centro x e y, palabras por bloque, duración de un bloque
   (mediana), desfase contra la palabra dicha (cuadros), animación, lugar respecto de la cabeza. Si hay título, lo
   mismo.
6. **Cámara y rodaje**: plano, alto y centro de la cara (de `linea.txt` y medido en 2 cuadros), set, luz, saltos de
   imagen al sacar pausas y **cuántos tapa un recurso**. El zoom **se mide con código, no a ojo** (los jueces a ojo se
   pierden los punch-ins): `salto_corte` y `zoom_plano_pct_s` de `numeros.csv`, o el alto de la cara plano por plano en
   `medidas.json`. Clasificar cada cambio de escala: entrada lenta (1,00 a 1,06 en ~1,7 s), empujón (1,10-1,25 en
   ~0,4 s sobre la palabra), micro (~1,05), corte a otro encuadre (cuántos niveles de encuadre usa y cuánto dura el
   mismo). Un 4 % no se ve; un 7-8 % sí.
7. **Sonido**: música por tramo (entra en qué segundo, hook con o sin música, huecos de 1-5 s antes del remate o la
   cifra, cuánto baja en la prueba y en el CTA, si baja cuando él habla), efectos reales (confirmá cada SFX con el
   espectro: el detector cuenta golpes de la música; anotá su desfase en ms contra el evento y cuánto queda bajo la voz),
   cómo suena la voz, pausas y si corta la voz antes del remate a propósito (Heras: 0,3-2,3 s).
8. **Guion**: bloques con tiempos (hook, promesa, problema, prueba, explicación, ejemplos, giro, cierre, CTA), en qué
   segundo aparece la primera promesa o tensión, recursos (paradoja, "no X sino Y", tríadas, segunda persona,
   pregunta, cita, historia, lista, antes y después), CTA y su palabra.
9. **Ritmo**: cambios visuales por minuto, mediana y máximo de segundos sin cambio, bloques de subtítulo por minuto.
   Contá aparte planos y overlays (los overlays no reemplazan un cambio de plano) y el **hueco más largo sin nada nuevo
   fuera del subtítulo** (en Heras separaba vistas: 2,9 s en los que pegan contra 6,5 s). Qué sostiene un plano largo:
   overlays, subtítulo, movimiento, diálogo, cámara, hueco de música, video en tarjeta.
10. **Para anuncios**: qué cae fuera de x 65-1015, y 270-1248 y en qué % del tiempo; cómo adaptarlo; qué hace falta
    que grabe el cliente y qué sale solo con edición; qué no aplica. Separá siempre **edición / generación con IA /
    rodaje / guion**.

## Entrega por video

### `_analisis/por_video/<stem>.json` (guardalo apenas tengas la línea de eventos y el subtítulo)

```json
{
 "video": "<stem>", "formato": "", "dur": 0, "fps": 0, "vistas": 0, "vs_mediana": 0, "likes": 0, "comentarios": 0,
 "tema": "", "hook_texto": "", "cta": "", "cta_palabra": null,
 "guion": {"bloques": [{"t0": 0, "t1": 0, "rol": "", "resumen": ""}], "primera_promesa_s": 0, "recursos": []},
 "eventos": [{"t0": 0, "t1": 0, "capa": "fondo|persona|grafico|texto|subtitulo|transicion",
              "tipo": "", "detalle": "", "palabra": "", "desfase_cuadros": 0, "sfx": null, "cuadros_anim": 0,
              "funcion": "ilustrar|prueba|enfasis|marcar_seccion|reset_atencion|tapar_corte|cta",
              "origen": "edicion|ia|rodaje|guion", "con_que": "remotion|ffmpeg|recorte_persona|ia_imagen|ia_video|stock|grabar",
              "anuncio": "aplica|adaptar|no_aplica", "escena": "", "transicion": null,
              "anim": {"entrada_cuadros": 0, "salida_cuadros": 0, "propiedades": [], "curva": "", "escalonado_s": 0}}],
 "camara": {"plano": "", "cara_alto_pct": 0, "cara_centro_px": [0, 0], "set": "", "se_mueve": false, "zoom": [],
            "saltos": 0, "saltos_tapados": 0},
 "subtitulo": {"familia": "", "peso": "", "color": "", "contorno_sombra": "", "alto_x_px": 0, "alto_mayus_px": 0,
               "centro_px": [0, 0], "ancho_max_px": 0, "palabras_bloque_mediana": 0, "dur_bloque_mediana_s": 0,
               "desfase_cuadros": [], "animacion": "", "lugar_vs_cabeza": ""},
 "titulo": null,
 "musica": {"bajo_voz_lu": 0, "caracter": "", "cambios": [], "huecos": []},
 "sfx": [{"t": 0, "tipo": "", "evento": "", "desfase_ms": 0, "vs_voz_db": 0}],
 "voz": {"palabras_por_s": 0, "pausa_max_ms": 0, "como_suena": ""},
 "ritmo": {"cambios_visuales_por_min": 0, "seg_sin_cambio_mediana": 0, "seg_sin_cambio_max": 0},
 "zona_segura": {"fuera_pct_tiempo": 0, "detalle": ""},
 "formato_modulo": {},
 "reglas": ["cuando <situación>, hace <recurso>, porque <función>"],
 "anuncio": {"aplica": [], "adaptar": [], "no_aplica": [], "material_cliente": []},
 "dudas": []
}
```

### `_analisis/por_video/<stem>.md`

```
# <stem> · puesto <n> · <vistas> vistas (x<vs_mediana>) · <dur> s · formato <X> · <tema>
## Guion (tabla t | rol | qué dice | qué se ve)
## Línea de eventos (tabla completa)
## {Recurso estrella}: medidas, entrada y salida (con 3 tiras)
## Subtítulo y título (medidas, con 2 recortes a resolución completa)
## Cámara y rodaje
## Sonido
## Ritmo
## Reglas que aplica
## Para anuncios y material del cliente
## Dudas
```

### Capturas
`recursos/capturas/<stem>_<t>s_<recurso>.jpg`, resolución completa, hasta 8 por video.

## Reglas

- No inventes. Lo que no viste o no mediste va a "dudas". Los números salen de medir.
- Archivos largos (`linea.txt` de un video largo, el ejemplo terminado, `textos.txt`): por tramos con `sed -n` o Read
  con offset/limit, nunca `cat` del archivo entero de una vez. Salidas largas de scripts, a un archivo, y mirá solo
  lo que necesitás (grep, tail).
- Cada regla o propuesta lleva su número, el video y el segundo, para poder verificarla (regla del 03/10/26: en
  Barsol v7, de 21 propuestas 2 eran falsas y 17 a medias).
- Medí con los scripts del kit. Si inventás un método, validalo primero reproduciendo un número ya medido de la
  referencia (el mismo render dio 77 % o 16 % según quién midió).
- Todo en castellano, aunque el creador hable en inglés (las citas, traducidas).
- Mirá la edición, no el entorno: el set, la pared o la ropa se anotan en cámara y rodaje, no son el estilo.
- Tocá solo tus archivos: otros analistas trabajan en paralelo.
- No bajes nada de internet. No uses ninguna cuenta.
- Terminá y guardá cada video (json y md) antes de pasar al siguiente.
- **Respuesta final** (máximo 25 líneas): por video, las medidas clave del recurso estrella y del subtítulo, el plano y
  la cara, la música, las 5 reglas que más se repiten y cualquier problema con las herramientas (eso alimenta la
  mejora del kit).

---

## Ejemplos de módulo del formato (para copiar y adaptar)

- **Tarjetas sobre la persona (Mateo B):** línea de "juegos" (desde que entra la primera tarjeta hasta que se limpian),
  por tarjeta x0 y0 x1 y1 en px, zona, contenido, origen (pintura, foto, película, meme, captura, texto), relación con
  lo que dice (literal, persona citada, metáfora, clima), palabra disparo y desfase. Totales: por minuto, máximo a la
  vez, duración mediana, % del tiempo con tarjeta, cobertura mediana, si tapan los saltos. Detector:
  `por-formato/medir_tarjetas.py`.
- **Pantallas de color con prueba (Casaubon comunicadores):** cada pantalla con color hex, qué prueba muestra, cuánto
  dura, cómo entra y sale. Detector: `por-formato/pantallas.py`.
- **Franja (Casaubon franja):** posición y alto de la franja, zoom por plano, título fijo. Detectores:
  `por-formato/franja.py`, `zoom_cortes.py`.
- **Tipografía cinética (Barsol):** palabra gigante detrás de la persona, px, entrada en cuadros, arcos de cabeza por
  30 s, máscara de la persona (`recorte_lote`).
