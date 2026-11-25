# Estilo Mateo: medidas, formas y lugares

Análisis completo: `~/Claude-bases/Mateo Di Benedetto - analisis edicion 2026-09-30/`
(`ANALISIS - como hace los videos mateo di benedetto.md`, `ARMADOS - como pone las fotos, video por video.md`,
`FORMAS - todas las formas de poner imagenes.md`). Leerlo solo si hace falta una medida que no está acá.

## La persona
- Entera, 100 % del tiempo. Crudo vertical nativo 1080x1920, sin reencuadre ni zoom.
- Cara: Mateo 24-30 % del alto. Manu quedó en 17 %: eso es rodaje, no edición. Pedir la cámara más cerca.

## Imágenes
- Clip o foto ARRIBA, detrás de la cabeza: la persona va recortada encima (recorte de Vision, `recorte_lote`).
- Fotos abajo, encima de la persona: quietas, sin borde, sin sombra, corte seco. Nada animado y sin efectos de sonido.
- Origen: ~80 % fotos estilo Pinterest y ~20 % b-roll del cliente.
  - Pinterest: `gallery-dl`, 8 por búsqueda, búsquedas en inglés del tipo "... aesthetic", lado corto >= 700 px
    (`hoja_pinterest.py` marca en rojo las chicas). `busquedas.tsv`: frase \t letra \t búsqueda; las elegidas van en
    `elegidas.tsv`.
  - b-roll: `_indice.csv` de BROLL_RAIZ (columnas Carpeta, Archivo, Duración (s)); en el plan, `f:n` foto, `v:n:x` cuadro
    del video n en el segundo x, `c:n:x` clip de 8 s 960x540 desde x. `p:ruta` = foto local relativa a trabajo/.
- Ritmo: una imagen nueva cada ~1,1 s (Mateo 0,8-1,7 s).
- Imagen + subtítulo + corte cambian en el MISMO cuadro. El 100 % de los cortes de pausa queda tapado por un cambio.

## Las 12 formas (nunca dos iguales seguidas)
clip + costados, par, clip + abajo, racimo, chica, trío, solo clip, chica + abajo, cuatro, una sobre el cuerpo, ráfaga,
vacío. El vacío (sin imagen, 0,5-2,6 s) va en frases personales y remates.

## Lugares de plan.py (LUGARES, en px de 1080x1920)
- `clip` (90, 110, 990, 616): arriba, detrás de la cabeza.
- `A`, `C`, `B`, `D`: cascada abajo. `izq` / `der`: costados. `cuerpo`: una sobre el cuerpo. `chica`.
- `r0`-`r2`: racimo. `rafaga`: varias seguidas en el mismo lugar.
- JUEGOS = (frase, forma, [(palabra, lugar, imagen)]); GIRAR para rotar; SUB para corregir subtítulos.
- RESALTAR {palabra: texto} y CORTAR_ANTES {palabras}: solo para la última frase (CTA). En Manu: «RESISTENCIA» y cortes
  forzados en "resistencia"/"y".

## Ritmo de la voz
- Pausas < 0,35 s (Mateo no tiene ninguna de 350 ms o más): `cortar.py` parte en pausas > 0,30 s y deja 0,06 s.
- ~4,3 palabras/s. Duda natural de < 0,35 s: se deja (MAX_PAUSA de esa toma).

## Subtítulos
SF Pro (`/System/Library/Fonts/SFNS.ttf`) Semibold, mayúscula de 33 px, blanco 250 con contorno negro de 3 px, una
línea bajo el mentón (base y = 925), ancho máximo 860 px. 1-4 palabras por bloque (promedio 3), bloque >= 0,27 s;
reparto por programación dinámica sin dejar palabras débiles solas (DEBILES en render.py).

## Audio
Voz -14 LUFS, compresión 3:1 (`highpass=f=70,acompressor=threshold=0.1:ratio=3:attack=5:release=120:makeup=1`).
Música 15,5 LU debajo de la voz (14-18; el peor 10 % >= 10), con ducking. Total -14 LUFS, pico <= -1 dBTP (limitador con
techos de -2 a -3,5 hasta que dé).

## Render y entregas
- `render.py`: libx264 crf 15 preset medium bt709 -> `tmp/video.mp4`.
- Liviano: crf 20, `-g 30`, `-maxrate 8M -bufsize 16M`, audio copia, `+faststart` (el de 16 Mbps se trababa en el
  reproductor).
- Paquete Premiere: `premiere/<FECHA> <CLIENTE> <TEMA> <VERSION> - paquete Premiere/` con el .xml, el .srt, `medios/`
  (crudo, voz, clips `c_*.mp4`, PNG de fotos ya ubicadas, música, mp4 final, `<CLIENTE> recortado (va encima de las
  fotos de arriba).mov` ProRes 4444 con alfa, PNG `sub NNN ...`, `Voz procesada (como el mp4).wav`, `Musica con ducking
  (como el mp4).wav`), LEEME.txt y el `.zip` al lado.
- XML (FCP7) que Premiere lee bien (probado en Premiere, 08/10/26):
  - Center de Movimiento en unidades de MEDIO ANCHO, en los dos ejes: horiz = (x − W/2)/(W/2), vert = (y − H/2)/(W/2)
    (en 1080x1920: /540; vert negativo = arriba). Con /H en vert los clips caían 430 px más abajo. Escala: % del
    tamaño propio del clip; Recortar: % del clip.
  - Audio sin marcas de Premiere: nada de `premiereTrackType`, `pproTicksIn/Out`, `numOutputChannels` ni
    `outputchannelindex`. Con ellas Premiere arma la secuencia sin pistas de audio. El audio queda cortado a cuadro.
  - Rutas absolutas siempre (FCP7 no admite relativas): en otra compu pide "Vincular medios" > Buscar > `medios/`.

## Qué no copiar de Manu
Lo de `ejemplo_manu/` (tomas, plan, búsquedas) es de ese video: sirve de modelo, no se reusa. La música, el RESALTAR y el
DESFASE son de cada video.

Cambios de la skill respecto de lo entregado a Manu: el paquete lleva la versión en el nombre ("... v4 - paquete
Premiere"), el .mov se llama "<CLIENTE> recortado (...)" y la música se registra por carpeta del proyecto.
