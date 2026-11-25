
Más montajes, paquete-premiere, el kit de analizar-edicion y la base de música donde tocan una fila.
Rutas: `skills/` = `~/.claude/skills/`, `bases/` = `~/Claude-bases/`.

## Celdas "por confirmar", ya confirmadas

| Celda | Lo que dice el código | Archivo |
|---|---|---|
| Subtítulo de Gabriel | **No va bajo el mentón.** Poppins Bold 74 px y la clave 140 px (1,9x), palabra por palabra, 3 a 7 palabras en 1 o 2 líneas, ancho 940 (x 70-1010). Cada palabra entra en 0,13 s de gris borrosa a blanca; halo blanco de 16 px (clave 0,40, resto 0,25). En la historia la base va en y 800 (30 px sobre la costura de y 830), en la moral el centro va en y 1190 (sobre el pecho). | `skills/edicion-gabriel-alvarez/scripts/render.py` (`CHICA`, `CLAVE`, `BASE_HISTORIA`, `CENTRO_MORAL`, `FUNDIDO`, `BRILLO_*`) |
| Subtítulo de YouTube | **No hay subtítulo quemado.** Solo `salida/subtitulos.srt` para subir a YouTube. Si Leandro los pide quemados, no hay componente. | `skills/edicion-youtube/scripts/armar.py` (srt), `estilos/pizarra/estilo.md` sección 8 |
| LU de YouTube | **No hay música**: la skill no mezcla música ("sin música salvo que la pida"). Solo voz: compresor 3:1, ganancia previa automática, alimiter -2,5 dB y loudnorm lineal dos pasadas a -14 LUFS / -1,5 dBTP (prueba: -13,9 LUFS, pico -1,8). | `skills/edicion-youtube/scripts/audio.py` |

fila Música pasa a "debajo de la voz en 7 de 10 con música" (YouTube sin música). Y en Mezcla, YouTube sigue en -1,5 dBTP.

## Fila por fila

### Corte y voz
  mínimo 0,25 s, pieza mínima 0,30 s. Voz limpia con Demucs htdemucs. Velocidad 1,0x. Palabras por Groq, o `--local`
  (Whisper small) para anclar bordes porque Groq venía corrido hasta 0,7 s.
- **Mateo** (`cortar.py`): tomas por índices de palabras, bordes por energía. Velocidad 1,0x (~4,3 palabras/s).
  Transcribe **local** (MLX large-v3 con candado), no por Groq.
- **YouTube** (`cortar.py`): tramo + sacar, bordes al valle de energía ±0,12 s, detecta solo los saltos del creador
  (`saltos.py`). 1,0x.
- **Gabriel**: reusa `cortar.py` de Mateo y suma `pausas.py`; voz a **1,08x** (atempo, 4,15 palabras/s).
- **Montajes** (`cortes.py`): corta videos ya editados, por palabra y valle de energía.
- **Coincide con la referencia (motor Heras)**: ninguno de los cuatro la usa; los cuatro reescriben lo mismo. Confirmado:
  unificar sobre Heras con parámetros (pausa máxima, aire, velocidad).

### Pausas y uniones
  0,09 y hueco 0,18. Protege 0,17 s desde el arranque de cada palabra. Piso: no bajar de 0,05 / 0,08 (`editar.py`,
  `editar_broll.py` línea 129). La base decía "aire 0,05/0,09, hueco 0,18": eso es solo la mejorada.
- **Mateo**: parte pausas de más de 0,30 s y deja 0,06 s; dudas de menos de 0,35 s se dejan (`MAX_PAUSA`). 0 pausas >= 350 ms.
- **Gabriel**: pausas (voz < -45 dB) de más de 0,25 s quedan en ~85 ms, cortando solo en tramo limpio (< -58 dB) con
  45 ms limpios de cada lado; menos de 100 ms no vale un corte (`pausas.py`). 0 pausas >= 350 ms.
- **YouTube**: pausas de más de 0,5 s quedan en 0,3 s (`pausa_max`, `respiro`); piezas a mano pueden congelar el último
  cuadro con tono de sala (`aire_despues`).
- **Coincide**: Mateo y Gabriel cumplen "0 pausas de 350 ms" como el 06; ninguno pareja uniones a ~0,12 como Heras.

### Mezcla y volumen
  música -14,3; con música ~-13,2 LUFS. Pico medido en estéreo (`editar.py`).
- **YouTube**: loudnorm lineal dos pasadas a -14 / **-1,5 dBTP**, con ganancia previa automática para que no caiga en
  modo dinámico (`audio.py`).
- **Mateo y Gabriel**: **no usan loudnorm** (corrige la base). Ganancia fija lineal al total (-14,0 Mateo; -13,6 Gabriel)
  y alimiter sobremuestreado a 192 kHz con techo -2, -2,5, -3, -3,5 dBFS hasta que el mp4 dé <= -1 dBTP. Voz con
  highpass 70 + compresor 3:1 (`mezcla.py` de cada uno; el de Gabriel es copia del de Mateo).
- **Montajes**: no normaliza a LUFS; mide `volumedetect` (mean ~-16,5 dB, pico -0,1 a 0) con alimiter 0,95.
- **Coincide**: Mateo y Gabriel ya hacen lo de la referencia Tiago v2 (ganancia fija + limitador solo en picos).
  el bucle de techos de Mateo (asegura -1 dBTP medido) y la ganancia previa automática de YouTube.

### Color y look de la persona
  `colorspace=all=bt709:iall=bt2020:itrc=bt2020-10:fast=0,eq=gamma=0.95:saturation=1.05` y `-reinit_filter 0`
  (`editar_broll.py` `filtro_video`).
- **Gabriel**: `scale_vt=...bt709,hwdownload,format=nv12|p010le` en el código (`render.py` línea 380); `nuevo.py` mide
  HDR y rotación solo. Look v6: cara a 85-90 (0-255), balance 0,96/1,00/1,05, sat 0,92, niveles 0,015-0,97, gamma
  0,86, curva S 18 %, viñeta 0,18.
- **Mateo y YouTube**: el paso HDR está **solo escrito en el SKILL.md** (bloque copiado del 17/10), no en el código.
  Mateo no toca el color del crudo. YouTube tampoco.
  otro filtro. Refuerza hacer una función común (y sumarla a `analizar-edicion/kit/crudo.py`).

### Subtítulo
  1450 (bajo la barbilla en selfie cercano, `sub_y_camara`), claves en fucsia #E6007E (4-5 por video), contorno 3 px
  solo en `editar_broll.py`. PIL (`editar.py` `dibujar`, `BASE_Y`, `TAM`).
- **Mateo**: SF Pro Semibold, mayúscula de 33 px, blanco 250 con contorno negro 3 px, una línea, base y 925, ancho
  máximo 860, 1-4 palabras (promedio 3), bloque >= 0,27 s, sin palabras débiles solas (`render.py`, `plan.SUB`).
- **Gabriel y YouTube**: ver arriba (no bajo el mentón; YouTube solo SRT).
  cambia fuente (SF Pro) y lugar (y 925, porque la persona va entera y la cara queda más arriba). La y depende del
  encuadre: conviene que la base la calcule desde la cara y no fija.

### Zona segura
- **Mateo**: sin chequeo de zona; el subtítulo (base 925, x 110-970) cae adentro.
- **Gabriel**: `MAX_ANCHO` 940 = x 70-1010 (dentro de 65-1015); en la moral, centro y 1190 con letra de 140 px puede
  pasar de 1248 (sin medir).
- **YouTube**: 16:9, no aplica; aire arriba del marco 12 % (6-15 %).
- **Coincide**: ninguno de los cuatro usa `zona.ts`. Rango de referencia en `analizar-edicion/aprendizaje/preferencias.json`
  (x 65-1015, y 270-1248, 20 px de tolerancia, letra >= 40 px).

### Música
  integrados**, sin ducking ni EQ. Siempre con y sin música.
- **Mateo**: catálogo libre, 15,5 LU bajo la voz (14-18, peor 10 % >= 10), ducking -4 dB, EQ -3 dB en 2,5 kHz.
- **Gabriel**: catálogo libre, piano en La menor sin batería, **9 LU** (Gabriel 6), bajón del tema en el destello
  (`--sugerir`). Fuera del rango a propósito, sin decidir con Leandro.
- **YouTube**: sin música.
- **Montajes**: colchón del cliente separado con Demucs, nivelado por mediana a -23/-25 dB.
- **Referencia** (`bases/musica-sin-copyright/musica.py`): `OBJETIVO_LU` 15,5, `RANGO_LU` 14-18, `DUCKING_DB` 4
  (20 / 380 ms), `EQ_VOZ` -3 dB en 2,5 kHz; 241 temas, 145 usos registrados (139 de Casaubon, 1 de Mateo, 1 de
  Gabriel). **Choque**: `preferencias.json` dice 12-16 LU y `musica.py` 14-18. Unificar (15,5 entra en los dos).

### Efectos de sonido
  Confirma "casi sin efectos" como "sin efectos" en los cuatro.

### Exportar
  celular 720p a 2,2 Mbps (en el SKILL, no en script).
- **Mateo**: libx264 crf 15 medium bt709 a los fps del crudo; `liviano.sh` crf 20, -g 30, tope 8 Mbps. Premiere con su
  `armar_xml.py` + `empaquetar.py`.
- **Gabriel**: libx264 crf 16 medium bt709 a los fps del crudo; `celular.sh` 720x1280 crf 23, tope 3,5 Mbps, AAC 160k.
- **YouTube**: 1920x1080 30 fps, h264 del chip a 40 Mb/s (`render.sh`; `estilo.md` todavía dice 12 Mb/s).
- **Premiere**: `skills/paquete-premiere/scripts/armar_paquete.py` rearma el xml de Manu idéntico (276 clips) y el de
  Heras sin `premiereTrackType` (con esa marca Premiere entra sin audio). Confirma que queda paquete-premiere.

### Control de calidad
- **YouTube**: `control_cortes.py` (puente, código 1 = no se renderiza) + `clics.py` + hoja de 12 cuadros.
- **Mateo**: **sí corre `chequear_cortes.py`** (corrige la base), junto con `auditar_cortes.py` y `oido.py`.
- **Gabriel**: **no corre `chequear_cortes.py`**: solo `groq_control.py` (palabras y pausas >= 350 ms) y `contraste.py`
  (hoja contra 10 reels). Falta sumarle el auditor.
- **Montajes**: su `cortes.py auditar` (picos > -8 dB antes de la unión) y `montar.py verificar` (> 95 %); sin kit-cortes.
- **Kit** (`analizar-edicion/kit`): `vistazo.py` y `tira.py` para las hojas (regla del 03/10), `crudo.py` antes de editar.
- **Coincide**: 8 de 10 corren `chequear_cortes.py` (Mateo sí, Gabriel no). Pasan a la base como complemento
  `oido.py` (arrastres y titubeos) y `clics.py`.

## Veredictos de estos estilos (para la cuenta de "10 con veredicto bueno")
- YouTube: "Me gustó, como base..." (03/10).
- Mateo: v4 de Manu entregada y abierta en Premiere; el "fuera de las fotos es por acá" no aparece en la skill ni en
  el proyecto de Manu; en Ejemplos la v2 figura "sin veredicto".
- Gabriel: sin aprobación explícita. Los puntajes 5 a 8 los pone el propio control (`contraste.py`), no Leandro. Lo de
  Leandro: v4 "me veo muy oscuro"; grabados "muy sobrecargada". Contarlo como "usado", no como aprobado.
