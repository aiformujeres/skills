# Estado de la skill edicion-youtube (2026-10-03, terminada y probada)

La skill está terminada. La probó un agente nuevo siguiendo solo SKILL.md, estilo.md y graficos.md, en un tramo
distinto al de la muestra aprobada, y anduvo de punta a punta.

## Prueba genérica (2026-10-03)
- Carpeta: `/Users/lean/Claude-bases/2026-10-03 edicion YouTube horizontal - prueba/prueba-skill/`
  (crudo de Andre Guevara, tramo 171,772 a 214,581 del crudo, cortado en saltos del creador).
- Entregables: `salida/muestra.mp4` (42,8 s, 1920 x 1080, 30 fps, -13,9 LUFS, pico -1,8 dBTP, loudnorm lineal),
  `salida/hoja.jpg`, `salida/subtitulos.srt`, `salida/capitulos.txt` (3 capítulos).
- Escenas: completa (arranque) · pizarra comparación "Solo capital" contra "Capital + más" (ganador en
  "exponencialmente") · pizarra lista **seguida** (sin volver a pantalla completa) "Invertir a largo plazo" +
  "Empezar lo más pronto posible" · completa con lateral "18 a 24 años".
- Pasos: preparar, transcribir (Groq bloqueado: pasó solo a mlx local), cortar (1 pieza, sin pausas largas),
  caras (642 de 642), armar sin avisos, hoja de cuadros sueltos, render.sh, clics (uniones del creador 0,70 / 0,08 /
  0,21, debajo del p99,9 de 1,76).

## Arreglos que salieron de la prueba
- **Aire arriba en el marco** (quedaba hasta un tercio): con cámara cerca, `cara_max_en_marco` 0,5 obligaba a alejar
  el recorte y el plano no alterno se alejaba otro 8 %. armar.py ahora elige la escala por el aire: 12 % normales,
  8,5 % alternos, piso 6 %, techo 15 %; la cara bajo 50 % solo si el aire lo permite. Imprime el aire estimado.
  Parámetros nuevos en tema.json: `aire_arriba_alterno`, `aire_min_marco`, `aire_max_marco`, `marco_escala_max`
  (sale `marco_zoom_alterno`). En la prueba: aire estimado 9 a 12 %, visto en la hoja 10 a 14 %.
- **Pizarras encadenadas** (`"seguida": true`): el audio pegaba la comparación ("ya no linealmente", 192,9) con la
  lista ("largo plazo", 195,1) y la regla de 2 s de pantalla completa no dejaba hacer las dos. armar.py une la ida y
  vuelta de la cámara y no avisa. Documentado en estilo.md y graficos.md.
- `t_sub` en lista y comparación: el sub entra con su palabra.
- Aviso nuevo de armar.py: kicker y título solos más de 2,5 s antes del primer elemento.
- srt: se perdía la primera palabra del tramo (whisper adelanta su inicio); ahora se ubica por el medio de la
  palabra. El último subtítulo ya no pasa del final del video.
- render.sh: sacado el error "no matches found" de zsh con el glob de `$TMPDIR/remotion-*`.
- SKILL.md: hoja de render de 12 cuadros (decía 16), parámetros nuevos, problemas conocidos (cámara cerca, whisper).

## Pendientes reales
- Comparación con 1 ítem por lado: las tarjetas quedan bajas (unos 360 px de 600 libres) y los ítems a 38 px. Se
  leen, pero podrían crecer cuando hay pocos ítems (Comparacion.tsx, `CH` y tamaño de ítem).
- Lista con remate no se probó en video (en este tramo el audio no lo daba); el remate sí está probado con flujo.
- `seguida` probada una vez (comparación a lista). Sin probar: con `encabezado: "laterales"` en la segunda.
- Subtítulos quemados: no hay componente (estilo.md sección 8).
