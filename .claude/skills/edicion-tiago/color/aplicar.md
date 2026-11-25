# Color del cliente (anuncio 06): cómo se aplica (03/10/26)

Manda sobre lo que diga cada chat del color (ver `../../2026-10-03 correcciones fluidez y color.md`, sección 4).

## Archivos
- `base.cube`: blancos, negros y piel del cliente. Va en **todos** los estilos, primero.
- `look_NN.cube`: el look del estilo NN, va **después** de base.cube. Hecho: `look_10.cube` (Zache Seno).
- `hacer_luts.py`: genera los dos, aplica y arma el control. `control_NN.jpg` + `control.tsv`: la crítica de color.
- LUT 3D de 33 puntos, entrada y salida en RGB Rec709/sRGB codificado, de 0 a 1.

## Orden
crudo (yuv bt709 rango tv) -> RGB de rango completo **con matriz bt709** -> `base.cube` -> `look_NN.cube` ->
recorte/encuadre -> textos y gráficos -> entrega bt709 rango tv.
Las LUT solo van sobre el video del cliente, nunca sobre textos, gráficos ni fondos agregados.
Si se decodifica sin decir la matriz (ffmpeg sin `in_color_matrix`, el crudo no trae etiqueta) sale con bt601 y los
colores no son los medidos. Los jpg de `../cuadros/` (base24.py) ya están en bt709: sirven tal cual.

## Comandos
Variable de ayuda: `C="/Users/lean/Claude-bases/2026-10-03 tanda 11 estilos - analisis e iteracion/base 24 cps"`

1. Sobre los cuadros de la base (rápido: ~100 cuadros/s). Salida en la carpeta de trabajo de tu chat, nunca encima
   de `cuadros/`:
```
ffmpeg -nostdin -i "$C/cuadros/%04d.jpg" -vf "format=rgb48le,lut3d=file='$C/color/base.cube',lut3d=file='$C/color/look_10.cube',format=rgb24" -pix_fmt yuvj444p -q:v 2 "<tu chat>/prueba/trabajo/cuadros_color/%04d.jpg"
```
   Sin look propio todavía: solo `lut3d=file='$C/color/base.cube'`.
2. Directo del crudo a un video:
```
ffmpeg -i crudo.mov -vf "transpose=1,scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=rgb48le,lut3d=file='$C/color/base.cube',lut3d=file='$C/color/look_10.cube',scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd,format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709" -c:v libx264 -crf 16 salida.mp4
```
   (sin el `setparams` final las primarias y la transferencia quedan "unknown").
3. En Python, para pocos cuadros (~1 s por cuadro, misma interpolación tetraédrica que ffmpeg; diferencia máx 2/255):
   `/opt/homebrew/bin/python3 "$C/color/hacer_luts.py" aplicar <jpg o carpeta> <salida> 10`
4. Remotion no aplica LUT: usar los cuadros ya graduados (1). Entrega con `--color-space=bt709`.

## Looks de los otros estilos
```
zsh ~/.claude/skills/analizar-edicion/kit/turno.sh /opt/homebrew/bin/python3 "$C/color/hacer_luts.py" look NN "/Users/lean/Claude-bases/2026-10-03 analisis edicion <Creador>/videos"
```
Tarda ~1 min. Deja `look_NN.cube`, `control_NN.jpg` y las filas NN de `control.tsv` (reemplaza las viejas).
NN: 01 Bradford Marais, 02 Maxi Suga, 03 Sankalp Pandey, 04 Valentina Covarrubias, 05 Sam Lee, 06 Slider,
07 Daniel Do, 08 Julia, 09 MotionDeen, 10 Zache Seno, 11 Sesar (las carpetas se llaman así). Toma todos los videos
de la carpeta (mp4/mov/webm/mkv), 72 cuadros repartidos. Argumento opcional al final: fuerza de sombras (1 = normal,
0 = solo el negro). Después de correrlo, **mirar `control_NN.jpg`**: la piel de la columna 3 igual a la 2 (±2°),
los negros al nivel del reel (±0,003).
`hacer_luts.py base` rehace base.cube (solo si cambia el crudo).

## Qué hace cada LUT
**base.cube** (curvas por canal, monótonas):
- Neutro: **panel gris de la pared, arriba a la izquierda** (caja x 10-180, y 10-100 del cuadro vertical 1080x1620;
  desenfocado, igual en todo el crudo). En el crudo da RGB 41,6/50,2/52,6 (verde azulado); queda 39,9/39,9/40,1.
  Comprobado con el cuerpo del micrófono (37/47/50 -> 35/36/41) y la remera negra (34/43/48 -> 31/31/34): quedan casi
  neutros, apenas azules (rebote de la pared azul).
- Negro: el 0,5 % más oscuro del crudo (11/18/18, levantado y verde azulado) -> 0,025 neutro.
- Piel: el crudo tiene las sombras verde azuladas y las altas amarillas (los dientes también dan amarillo, 35°), así
  que el neutro de sombra no sirve para las altas: ahí manda la piel. Piel del cliente a tono 23°, sat 0,37, mismo brillo.
- Ganancia máx por canal 1,143 (tope 1,15). Sin sepia, sin rotación de tono, sin saturación global.

**look_NN.cube** (`hacer_look`):
- Mide en el reel, fuera de cara y cuello: negro (1,5 % más oscuro), sombras (p10-p30) y altas (p85-p97), en las dos
  últimas solo la mitad menos saturada (tinte de la luz, no color de las cosas). Nunca el promedio del cuadro.
- Curva de luma que lleva los percentiles 1,5/10/30/50 del cliente hacia los del reel (fuerza 1/0,8/0,6/0,4, tope
  -0,04/+0,03; los medios desde 0,45 no se tocan) y ajusta el negro hasta que coincida medido.
- Tintes en Cb/Cr por zona (negro/sombras/altas desde 0,6 de luma), con tope 0,012/0,022/0,022; los medios sin tinte.
- Máscara de piel dentro de la LUT: colores a ±15° del tono de piel del cliente quedan quietos al 90 % (se apaga a 35°).

## Números (control.tsv)
| | piel tono | sat | Y | negro Y | sombra Y | altas Y (Cb, Cr) |
|---|---|---|---|---|---|---|
| el cliente crudo | 33,2° | 0,38 | 0,49 | 0,064 (verde azulado) | 0,084 | 0,171 |
| + base | 23,3° | 0,37 | 0,49 | 0,026 neutro | 0,039 | 0,135 |
| + base + look_10 | 23,5° | 0,37 | 0,49 | 0,014 neutro | 0,032 | 0,134 |
| reel Zache | 17,7° | 0,50 | 0,40 | 0,012 neutro | 0,027 | 0,369 (-0,012, +0,009 cálido) |

## Lo que queda flojo
- look_10 se nota poco: Zache tiene negros neutros y hondos (eso sí se copió) y lo cálido viene de lámparas en
  cuadro. En el cliente, las altas que no son piel casi no existen, así que el tinte cálido apenas aparece. Más calor
  sería teñir la pared azul (el error de antes). Si se quiere, es tema de fondo (máscara invertida) o de rodaje.
- La pared azul queda más azul que en el crudo (al sacar el velo verde azulado). Es la luz del lugar; no se tocó.
- Zache tiene la piel más saturada (0,50) y más oscura (0,40): es su piel y su luz; no se copia al cliente.
- Las altas del reel (0,37) no se igualan en nivel: aclararía el fondo del cliente.
- Con 33 puntos el aplaste del negro cae en la primera celda (0-0,031): la curva real es lineal ahí; el ajuste del
  negro se hace medido sobre la LUT, por eso coincide igual.
- Falta: correr `look` para 01-09 y 11 y mirar cada `control_NN.jpg`.
