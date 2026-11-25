# Scripts de control de las pruebas (sin adaptar)

Copiados el 02/10/26 de las carpetas "Prueba estilo ..." para que no se pierdan (Descargas se archiva a los 3 meses).
Cada uno resolvió una corrección de Leandro en su prueba. **No están adaptados al kit**: varios tienen escritas las
rutas, los cuadros o los tiempos de su prueba (los marcados con *). Antes de usar uno, leer la cabecera, cambiar las
rutas y **validarlo reproduciendo un número ya medido** (regla: un método nuevo se valida contra un número conocido).
Cuando uno se adapte y ande sobre cualquier mp4, moverlo a `kit/` con `aprender.py subir` y sacarlo de esta lista.

| Script | Mide | Para qué corrección | Origen |
|---|---|---|---|
| `boca.swift` + `boca_desfase.py` | Apertura de labios con Vision y desfase con la voz (±300 ms) | IA sobre la cara: comparar la boca del render contra la del crudo, r 0,95 o más (contra la voz da ruido) | Barsol v3 `sincro/` |
| `texto_vs_voz.py`* + `ocr_cada_cuadro.swift` | Cuadro en que aparece cada palabra contra el ataque de la voz (bloque de 5 ms que pasa el piso + 15 dB) | "las hace a destiempo": el OCR del kit va a 3 cps y no alcanza | John v4 |
| `control_casaubon.py`* | Reparto de pantallas, ritmo, zona, texto antes o 0,45 s tarde, líneas de menos de 0,4 s, tamaños, efectos, texto en boca, contraste, LUFS | La tarjeta que dio 22 de 22 a la primera | Casaubon comunicadores |
| `contraste_rojo_deltae.py`* + `contraste_rojo_wcag.py` | ΔE Lab de cada letra roja contra un anillo de 7-31 px, y luminancia WCAG | "sobrepone rojo con rojo": ΔE ≥30 (mejor 50) y 3:1 | Barsol v6, John v4 |
| `fluidez.py`* | Vueltas de zoom y paneo, cortes que siguen el sentido, salto de color en el corte, grupos de texto a la vez, viaje de la atención | "sobrecargada pero no fluida" | John |
| `quietud_y_grano.py`* | % de cuadros quietos (diferencia < 2) y grano | "no fluye" | John |
| `camara_mov.py` + `camara_fase.py`* | Zoom %/cuadro, paneo px/cuadro, racha quieta (flujo óptico; fase para fondos lisos) | "que se mueva dentro del plano" | Barsol, John v4 |
| `letras_movimiento.py`* | Palabra en movimiento después de entrar, recorrido al entrar, % inclinadas | "las letras no tan rígidas" | John |
| `letra_silueta.py`* | Distancia letra-silueta (p5) y % de letra sobre la persona | "el texto alrededor de la cabeza... se ve muy mal" | Barsol v6 |
| `destellos.py`* | Cuadros con brillo > 0,8 y saltos por minuto | Destellos que queman a blanco | Barsol v6 |
| `tartamudeos.py` | Tropiezos adentro del corte (transcripción literal con dos modelos) | "estás poniendo el error" | Prueba tiempos de corte |
| `efectos_a_tiempo.py` + `voz_banda_1a4k.py` | % de cortes con un sonido que pica a tiempo; voz sobre música en 1-4 kHz | "los efectos se repiten / suenan raros" | John v4 audio |
| `musica_ventanas.py`* + `efectos_sobre_voz.py`* | Voz contra música en ventanas de 400 ms; cada efecto contra la voz en 120 ms | "el whoosh suena muy fuerte, no se entiende" | John v4 |
