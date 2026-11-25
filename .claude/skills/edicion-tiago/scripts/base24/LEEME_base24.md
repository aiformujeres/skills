# Base 24 cps del anuncio 06 (03/10/26)

el cliente en cuadros REALES del crudo, a 24 cps, con tiempos, voz alineada y máscaras. Sin intermedios de flujo óptico.

## Qué hay
- `cuadros/0001.jpg` a `1205.jpg`: 1080x1620, JPG calidad 95 (4:4:4), ya girado. Uno por cuadro de salida a 24 cps.
  1205 cuadros reales distintos: ninguno inventado ni repetido.
- `tiempos.json`: por cuadro, pieza (1-23), cuadro real usado (`real`, `crudo_cuadro30`, `t_crudo_s`), tiempo ideal y
  desvío (máx 21 ms). `piezas`: cuadro de inicio y fin de cada una (los cortes, a 24 cps). `sincronia`: control de voz.
- `voz.wav`: la voz de la v4 aprobada (48 kHz), arranca en el cuadro 1. 50,190 s; el video dura 50,208 s (1205 cuadros).
- `mascaras/0001.png` a `1205.png`: gris 8 bits, 1080x1620, blanco = el cliente (micrófono y su brazo incluidos).
  Suavizadas 5 cuadros solo dentro de cada pieza, erosión 2 px, borde difuminado ~3 px, sin umbral.
- `microfono.png`: la parte fija del micrófono que se sumó a cada máscara (por si un estilo la quiere sacar).
- `caras.json`: cara por cuadro ([x, y, ancho, alto] en fracciones, y desde arriba, y en píxeles). Sin suavizar.
- `_vision_sin_suavizar/`: máscaras crudas de Vision (persona y primer plano). No usar directo.
- `control/hoja_cortes.jpg`: 12 cuadros alrededor de 2 cortes con la máscara superpuesta.
- `scripts/`: `base24.py` (cuadros y tiempos), `verificar_audio.py` (voz y sincronía), `mascaras.py`,
  `primer_plano.swift` (+ binario), `control.py`, y los `.log`. Python del kit: `~/.local/share/demucs-venv/bin/python`.
  Orden: base24.py → verificar_audio.py → recorte_lote (kit) y primer_plano → mascaras.py → control.py.

## Cómo se usa desde Remotion
- Composición `fps: 24`, `durationInFrames: 1205`. Todo lo que esté en cuadros a 30, ×0,8.
- Copiar la carpeta (o un enlace) a `public/base24/`. Cuadro de Remotion `f` = archivo `f + 1`:
  `staticFile(\`base24/cuadros/${String(f + 1).padStart(4, "0")}.jpg\`)` con `<Img>`.
- Voz: `<Audio src={staticFile("base24/voz.wav")} />` desde el cuadro 0.
- Máscara: misma numeración en `base24/mascaras/`. CSS `maskImage` + `maskMode: "luminance"`, o `<mask>` de SVG
  (luminancia por defecto). Teñir el fondo con la máscara invertida, en una sola capa.
- Cortes: `tiempos.json > piezas[].cuadro_inicio` (1-based; en Remotion restar 1). Reiniciar ahí lo que dependa del plano.
- Color: `color/base.cube` (cuando esté) solo sobre el cliente, antes de textos y gráficos.
- Entrega: `--color-space=bt709`, h264 yuv420p rango tv. Verificar con ffprobe: `color_range=tv`, `color_space=bt709`.

## Decisiones (y por qué)
- Tiempo sacado de `piezas.json` de la v4 sin redondear (el `mapa_cuadros.json` a 30 corría la boca hasta 15 ms).
  Correlación voz contra audio del crudo: 0,0 ms en las 23 piezas.
- Cuadro real por cuadro de salida contra el reloj de la cámara (23,97 cps), no contra el cuadro de 30 donde aparece.
  El método greedy de Slider en la pieza 19 repetía y salteaba un cuadro cada 4 (temblor). Ahora: 0 repetidos y
  0 salteos dentro de las piezas.
- Decodificación BT.709 rango tv (el crudo no trae etiqueta; los reproductores lo muestran así).
- Micrófono: Vision lo deja fuera de la persona (agujero en el pecho). Se suma una máscara fija del micrófono (cámara
  quieta) y se cierra la rayita entre micrófono y remera.
- Manos movidas: Vision a veces pierde la mano con desenfoque. Se completa con el primer plano de Vision.
  Queda un resto en los cuadros 930-932 (mano semitransparente, ~50 %).
