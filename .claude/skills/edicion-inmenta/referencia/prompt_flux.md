# Cómo pedir la oficina a FLUX 3 Video Edit (Higgsfield)

Probado el 01/10/26 con el 06 del cliente: 10 s de prueba (10 créditos) y los 21 s en dos tramos (23,9 créditos). Cobra los
segundos reales, incluido lo de más del principio. Sale 704x1248 a 24 cps. Una vez estuvo ~30 min en cola.

## Fuente (`tramos.py`)
La persona recortada con su máscara (y el micrófono fijo) al 60 %, centrada, subida 420 px (cara en y ~900 de 1920),
sobre pared crema lisa (214, 206, 194) con un degradé suave hacia abajo. Con el encuadre original (cuarto oscuro, cara
grande) FLUX arrancó oscuro y se aclaró a la mitad: no sirve.

## Llamada
- Herramienta `generate_video` del conector de Higgsfield, modelo `flux_3_video_edit`, con el video de la fuente subido
  antes (`media_upload`). Confirmar parámetros y duración máxima con `models_explore` antes de la primera llamada.
- **Rechazar el preset "IN THE DARK"**: `declined_preset_id: "24bae836-2c4a-48e0-89b6-49fcc0b21612"`. Sin eso lo aplica
  y la oficina sale oscura.
- Varios tramos: `generate_video_batch` y `jobs_wait`; bajar cada resultado a `ia/tramo_<X>_ia.mp4`.

## Prompt literal (el que funcionó)
> Turn this into a real photographed scene: the man sits at a light wooden table in a bright, sunny modern office with
> a clean cream-white wall with soft natural shadows behind him and a green plant on each side, natural daylight from a
> large window in front of him, soft even light on his face, warm tones. Complete his shoulders and arms naturally; the
> light wooden table in the foreground covers everything below his chest. Keep exactly the same man, the same face and
> identity, expression, mouth movements, hand gestures, black t-shirt and the black microphone on its arm. Static
> camera, same framing, photorealistic, sharp, natural skin, no text.

Cambiar "the man", "black t-shirt" y "the black microphone on its arm" según el crudo (sin micrófono, sacarlo).

## Qué mirar en el resultado
- Oficina clara (brillo ~0,57), mesa de madera adelante que tapa debajo del pecho, plantas a los costados.
- La persona en el mismo lugar y con los mismos gestos (el movimiento de la cabeza del 06 coincidió a 0 cuadros).
- La cara de la IA no importa (va la real encima), pero sus manos sí: si una mano sale borrosa o doble en un gesto,
  eso queda (no lo arregla `persona_real.py`).
- Entre tramos la pared cambia un poco (sombras de hojas / lisa): el corte entre tramos va en un golpe o en un corte.
