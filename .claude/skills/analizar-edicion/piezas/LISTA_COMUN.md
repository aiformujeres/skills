# Lista común: leer antes de escribir código de un estilo nuevo

Sale de 8 estilos aprobados por Leandro (detalle y conteos en `INVENTARIO.md`, sección "Base común"). Rutas: `skills/` =
`~/.claude/skills/`, `bases/` = `~/Claude-bases/`. Cambiar un valor solo si el creador cae fuera del rango, y anotar por qué.

## a) Base común: usá esto

En código: `analizar-edicion/base/` (19/10). `nuevo_estilo.py` arma la skill con todo esto puesto; `comun.py` tiene `sdr` (1), `voz` (2), `nivelar` y `mezclar` (4, 6), `exportar` y `celular` (10), `controlar` y `cortes` (c). Las rutas de abajo son de dónde salió cada pieza.

1. **Crudo:** ffprobe `stream=color_transfer,pix_fmt`; si es `arib-std-b67` o `smpte2084`, copiá el bloque HDR de `skills/edicion-casaubon/scripts/base.py` (l. 288-301): `scale_vt` bt709, `nv12` o `p010le`, `transpose=clock` si `rotation=-90`. Después `analizar-edicion/kit/crudo.py` (24 reales guardados como 30, cara, brillo).
2. **Corte y voz:** `skills/edicion-heras/scripts/heras.py --solo-audio` con `spec.py` `UNIONES_PAREJAS = True`, palabras por Groq (`bases/kit-cortes/transcripcion_comun.py`), 1,0x. Voz: highpass 80, compresor 3:1 a -24 dB, loudnorm -14 / -1,5 / LRA 7.
3. **Uniones:** mediana ~0,12 s (control <= 0,16, máximo <= 0,32; 0,42 solo antes de un remate); respiro 0,24 s al cerrar idea, solo con música debajo; 0 pausas de 350-600 ms; aire nunca menos de 0,05 s.
4. **Mezcla:** `skills/edicion-tiago/remotion/scripts/v2_mezcla_tramo.py`: ganancia lineal a -14 LUFS, `alimiter 0.79` solo si el pico pasa -1,5 dBTP, hasta 5 vueltas. Nunca loudnorm dinámico.
5. **Música:** `bases/musica-sin-copyright/musica.py`: tema nuevo del catálogo (no en `usadas.tsv`), 15,5 LU bajo la voz (14-18), ducking 4 dB, EQ -3 dB en 2,5 kHz; hook mudo y entra con fundido de 12 cuadros; calla antes del remate.
6. **Efectos:** banco `skills/edicion-tiago/remotion/public/sfx/` + `src/sonido_medidas.json`; niveles de `v2_sonido_total.py` (boom -3,8, golpes -11, notas -13/-15, tildes -18, whoosh -21, chicos -22 dB); pico del efecto en su cuadro.
7. **Color:** no tocar salvo HDR. Si el creador tiene look: `skills/edicion-tiago/color/base.cube` (solo el cliente) + cubo del estilo + curva `Y + 0,15·Y·(1-Y)`, horneado antes de Remotion. Nada de look en Remotion.
8. **Subtítulo:** `skills/edicion-tiago/remotion/src/v2/comunes/Subtitulos.tsx` (Poppins 700 58 px, <= 3 palabras, corte en pausas de 0,35 s, entra en 2 cuadros), con `top` de `bajoElMenton()`.
9. **Zona:** `skills/edicion-tiago/remotion/src/zona.ts`: x 65-1015, y 270-1248 (Feed 292), letra >= 40 px, columna de botones desde x 888 bajo y 845.
10. **Salida:** `npx remotion render <comp> --muted --color-space=bt709` + mezcla + pasos 5-6 de `skills/edicion-tiago/remotion/scripts/render.sh` (etiqueta bt709 rango tv, AAC 256k, copia 720x1280 a 2 Mbps). 30 cps, o 48 sobre base 24 si el crudo tiene 24 reales. Premiere: `skills/paquete-premiere`.
11. **Antes de lanzar render o ffmpeg en lote:** `python3 bases/kit-cortes/regulador.py estado` y `esperar`; Remotion con `--concurrency=2` si hay varios chats (4 como mucho).
12. **Tanda:** si son 2 o más piezas del mismo cliente, `piezas/VARIEDAD_TANDA.md`: mismo estilo, pero cada una con su hook, arranque, orden de pantallas, forma de lista, color dominante, fotos y música.

## b) Errores que Leandro marca una y otra vez, y cómo evitarlos

1. **Tosco, acelerado o lento** (x10). Golpes por segundo y movimiento contra el original (Gael v4: 1,45 contra 0,40 = "acelerado"); llegadas sin rebote (`test_rebote.mjs`); ninguna pantalla quieta más que en el original (CCC: 4,7 s "muy lento").
2. **Se ve IA o falso** (x11). Cara y voz siempre reales; IA solo en fondo, objetos o manos. Recorte y parpadeo se juzgan en tiras de cuadros seguidos, no sueltos; parpadeo del contorno cerca del crudo (Inmenta 2,9 % contra 2,7); boca >= 0,95 con `boca.py` si hay algo encima.
3. **Cortes de voz** (x11). Toma de corrido antes que una con arranque en falso. Groq borra "eh/em/este": buscarlos en el audio (`tartamudeos.py`). Después de afinar pausas, volver a chequear (a 0,08 s se comió "Flow", "Granola"). Muletilla pegada a la palabra: se deja y se avisa.
4. **Micro errores** (x10). Pegar cada recurso al cuadro del corte con `round()`, no `int()`; ningún tramo de 1-4 cuadros sueltos; solapar salida y entrada (sin cuadros casi negros en el corte); último cuadro con brillo >= 0,05. Al cambiar tomas, rehacer el recorte de la persona (fotos que tapan los ojos).
5. **Repetido o "todo igual"** (x8). Cada sonido 5 veces como mucho, nunca dos iguales seguidos ni el mismo en menos de 10 s; recursos por tipo cada 30 s cerca del original; música sin loop.
6. **Imagen que no tiene que ver con la frase** (x8). Para cada tramo escribir "qué de la frase se ve"; si no hay respuesta, cambiar el recurso. Stock (23/10/26, Cachetada v4: "ideas" era una cara): cada clip muestra CLARO la palabra, entendible sin audio; el "qué se ve" se escribe mirando los cuadros, nunca del título del banco; nada de caras genéricas ni detalles que no se reconocen. Control con `kit/hoja_stock.py`.
7. **Sonido** (x7). Efectos 8-10 dB bajo la voz (el whoosh fuerte tapa); mirar largo y pico del efecto antes de ponerlo; voz con retoque suave, nunca reducción de ruido + compuerta (Loidi v6 "se escucha peor").
8. **Piel o luz no natural** (x5). Sin luz de borde, bokeh, grano ni viñeta agregados; persona no más oscura que el crudo (Gabriel v4 "muy oscuro"); HDR convertido (si no, sale lavado).
9. **Texto mal** (x5). Letra >= 40 px, bajo el mentón, nada sobre la cara, nada rojo sobre rojo, cada texto >= 0,4 s, entra con su palabra (±2 cuadros).
10. **Copiado de un solo video** (x3). Tabla recurso por reel con todos los videos de la referencia antes de cada versión.
11. **Material de otros clientes o del creador** (x3). Solo logos, capturas y caras del cliente; nunca la cara del creador copiado.
12. **Textos inventados** (x3). Todo texto en pantalla lo dice la voz.
13. **Panel vacío o congelado** (x3). Algo entra desde el primer cuadro; la tarjeta crece con sus filas.
14. **Imágenes estiradas** (x2). Capturas horizontales en `contain`, no `cover`; nada agrandado más allá de su resolución.

## c) Controles antes de mostrarle nada (todos en verde, si no, no se muestra)

- [ ] HDR: ffprobe del crudo hecho; si era HDR, el crudo pasó por VideoToolbox (el log de base.py dice "pasado a SDR") y la piel no sale lavada en la hoja.
- [ ] `chequear_cortes.py VIDEO --salida DIR --voz --texto --fuente --piezas` sale con código 0; `tartamudeos.py` y `uniones.py` en 0.
- [ ] Uniones: mediana <= 0,16 s, máximo <= 0,32 s; 0 pausas de 350-600 ms; 0 silencios muertos.
- [ ] mp4 final con `ffmpeg -i X -af ebur128=peak=true -f null -`: -15 a -13 LUFS integrados, pico <= -1 dBTP.
- [ ] `musica.py` medir: 14-18 LU y peor 10 % >= 10; tema anotado en `usadas.tsv` y distinto del de otros videos.
- [ ] Efectos contados desde la lista del código (el kit cuenta golpes de la música); ninguno repetido más de 5 veces.
- [ ] `zona.ts` `chequear()`: 0 % de texto fuera de zona, nada sobre boca, nariz u ojos, letra >= 40 px.
- [ ] ffprobe del mp4: h264, yuv420p, 1080x1920, `color_space=bt709`, `color_range=tv`, cps esperado; existe la copia del celular.
- [ ] Recorrido de cortes: ningún tramo de cámara de menos de 4 cuadros, ningún cuadro negro, brillo final >= 0,05.
- [ ] Tarjeta `edicion-casaubon/scripts/control.py` (o la del estilo) contra los números del creador.
- [ ] Hojas de pares con `kit/vistazo.py` o `tira.py`, tramo por tramo contra todos los videos de la referencia; tira de cuadros seguidos en cara y contorno.
- [ ] Stock: `kit/hoja_stock.py` (3 cuadros de cada clip al lado de la frase dicha) mirada clip por clip; cada uno se nombra al toque sin audio y coincide con su "qué se ve". Si no, se cambia antes del render.
- [ ] Juez: errores que marca (con segundo) arreglados. Su nota es orientativa, no frena una entrega (prueba ciega 19/10).
- [ ] Tanda: cada pieza con hook, arranque, lista, color, fotos y música distintos a las otras (tabla de asignación y tira contra las ya hechas).
- [ ] Pedidos del cliente aplicados (mandan sobre el creador).
