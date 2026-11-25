# Control: Manu estilo Loidi v3 (tramo nuevo de la charla UTN + clips del celu de Blacki)

Tarjeta contra los 4 reels de Loidi (DaXwezaRq-x, Dac3cisRJ2X, Da7dnsBM8Hl, Da7qFRrsU0E), con la v6b ("el mensajero")
como versión anterior. Archivo: `salida/2026-10-19 Manu estilo Loidi v3.mp4` (50,5 s).

## v3

Pedido (sobre lo que Leandro marcó en v1/v2): cortes más sutiles, imágenes ~40-45 % del tiempo, uniones del motor de
Heras, los clips del celular como segunda cámara, look de la v6b (texto blanco, color natural, voz suave, música baja),
sin saltos de zoom ni barridos, cambio de cámara solo entre ideas, gancho y cierre a cámara.

### Qué se hizo
- **Voz**: tramo nuevo de la charla (crudo 89-128 s y 4-62 s), cortado con el motor de Heras. Tartamudeos 0, uniones 0,
  `cortes.py` 0 ❌ (2 🟡 de "posible chasquido": medido en la voz, el pico en el corte es 1,3 y 3,1 veces lo normal, no
  es un chasquido). Mediana de unión 0,08 s.
- **Cámaras**: IMG_1582 (gancho 0-3,2 y cierre 43-50 a cámara) e IMG_1581 (medio), sincronizadas por audio, encuadre
  fijo por toma siguiendo la cara (escala 1,0-1,5, sin zoom que salte), fundido de 4 cuadros en saltos de la misma cámara.
  El cambio de cámara cae siempre debajo de una imagen ya entera.
- **Imágenes**: 9, 44,7 % del tiempo, ninguna más de 3,1 s. Entran con fundido de 8 cuadros y se van en 4. Empuje lento
  de 4,5 % por segundo. Hechas con Codex (`ia/`), gratis.
- **Texto**: blanco, Montserrat 3 palabras, tipeo "NO ES HABLAR PERFECTO", "Y PUNTO." grande, énfasis final "VAN A VER
  UN GRAN CAMBIO."
- **Audio**: voz con la cadena suave de la v6b, música mixkit "beautiful dream" 15,4 LU bajo la voz, 11 efectos.
  Mezcla −14,0 LUFS.

### Juez (2 vueltas + arreglos)
- v3 (5,5): subtítulos encimados 2 cuadros en cada cambio; destello de la cámara de la charla en 40,5 s; Manu
  transparente sobre la foto en 43 s; foto quieta 5 s (3-7); recital que no decía nada (8-10); imágenes con el mismo armado.
  Arreglos: subtítulos sin pisarse; sin plano de la charla; las imágenes entran antes de la unión de cámara (27,79 y
  40,37); salida en 4 cuadros; foto de 3-7 partida (espejo); orador lejos visto desde el público; caja de regalo vacía
  para "decir nada".
- v3b (7,5): franja gris en la foto del espejo; fotos quietas 3 s; foto del aula (41 s) oscura.
  Arreglos: espejo rehecho sin franja; empuje de 1,07 a 4,5 %/s; aula +35 % de luz.
- Queda sin hacer (a propósito): palabras gigantes detrás de Manu. La v6b, que Leandro eligió con 9, tampoco las tenía.

### Tarjeta (medida sobre v3b; la final solo cambia imágenes y subtítulos cortos)

| medida | v3 | v6b | Loidi | estado | por qué |
|---|---|---|---|---|---|
| dur_s | 50,5 | 34,0 | 72 (55-95) | FUERA, pedido | se pidieron 45-60 s |
| pausas350_min | 1,2 | 0 | 1,05 | FUERA pref. | 1 pausa natural dentro de una pieza; uniones 0 |
| cortes_min / seg_sin_corte / salto_corte / movimiento / zoom_plano | 28,5 / 2,1 / 1,03 / 1,38 / 2,26 | 52,9 / 1,0 / 1,25 / 1,58 / 5,91 | 143 / 0,1 / 1,16 / 2,5 / 5,0 | **FUERA, a propósito** | Leandro pidió cortes más sutiles, sin zoom cada segundo ni barridos |
| brillo / contraste / saturación / temperatura | 0,38 / 52,5 / 19,7 / 7,3 | 0,38 / 53,6 / 21,6 / 7,3 | 0,21 / 41 / 26,7 / −1 | **FUERA, a propósito** | mismo color natural del aula que la v6b (pedido de Manu) |
| textos_a_la_vez / texto_area / texto_dice_otra | 1,38 / 1,7 / 21 | 2,89 / 2,2 / 55 | 5,1 / 3,3 / 65 | FUERA, explicado | el celular ve menos carteles del aula que la cámara de la charla; nuestros textos son los mismos de la v6b |
| texto_sobre_cara | 0 | 1 | 10 | FUERA, mejor | preferencia de Leandro: 0 |
| musica_bajo_voz_lu / total_lufs | 15,4 / −14,0 | 15,6 / −14,0 | 16,3 / −14,25 | ok | |

### POR EVENTO
- Texto sobre la cara: 0.
- Letra de menos de 40 px: solo la diapositiva del fondo ("...perfecto, ...comunicar.").
- Subtítulos de menos de 0,25 s: había 6 ("esos", "No", "bueno", "No hay que", "a día lo", "mejor"); ahora entran
  antes y duran 15 cuadros como mínimo.
- Efectos: whoosh repetido en 5,30 y 7,57: ahora se alternan aire y barrido. "Sin corte cerca": el tecleo va con el
  tipeo, el click de 17,02 con la imagen que entra en fundido y el impacto de 26,97 con "Y PUNTO.".

### Repaso
- Gancho y cierre: Manu a cámara. Ninguna imagen sobre el gancho.
- Visto entero cada 0,5 s (`trabajo/hojas/v3c.jpg`): sin destellos, sin textos encimados.
- Nada se mandó a Manu ni al grupo.
