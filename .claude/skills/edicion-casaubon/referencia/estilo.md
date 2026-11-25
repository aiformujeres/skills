# Cómo edita Manuel Casaubon los reels "comunicadores" (lo medido)

Fuente: 4 reels de @manuelcasaubon (Paren la Mano 23/07, Damián Kuc 02/09, Nico Fernández Miranda 03/09, Gabriel
Rolón 26/09/2026) medidos cuadro por cuadro por 4 analistas, y los 2 Loom de su editor leídos en el panel de Premiere
(`loom.md`). Análisis completo, un .md y un .json por reel y capturas:
`~/Claude-bases/Casaubon comunicadores - analisis edicion 2026-09-30/`.

## El formato

Él a cámara en pantalla completa con el subtítulo apilado en el pecho, y cada 3 a 5 s corta a una pantalla gráfica
que muestra lo que dice: fondo de color con la prueba en una tarjeta redondeada, una palabra sola, una lista, un
b-roll. Entre cámara y pantalla, un destello de luz cálida de 4 cuadros. La cámara es la mitad del video (27-50 %).

## Subtítulo en cámara (57 bloques medidos)

| | Medido | Lo que usa la skill (anuncio) |
|---|---|---|
| Línea chica | Sequel Sans **Light Head**, 55-80 px (alto de x 29-44), blanca | 74 px |
| Línea grande | Sequel Sans **SemiBold Head**, ~101-105 px; énfasis 130-180 | 104 px; números 140-170 |
| Posición | Bases en y 1140-1185 (chica) y 1227-1245 (grande), 77-87 px entre bases, centrado, ancho ~880 | grande en 1186 (su 1245 toca el borde de la zona segura, 1248) |
| Qué va en la grande | La palabra que carga la frase (concepto, dato, remate) | igual |
| Entrada | Fundido de 5 a 15 cuadros, desenfoque de 0 a 3 px solo al principio, sin escala | 6 cuadros, 3 px que se van en 4 |
| Cuándo | Cada línea con su palabra, +2 a +12 cuadros después. Nunca antes | +2 cuadros |
| Salida | Por corte, 1 a 9 cuadros vacíos antes del bloque siguiente; un bloque dura ~1,1-1,3 s | corte, 2 cuadros vacíos |
| Sombra | Ninguna en cámara (el Loom: "si se pierde, una muy difuminada") | muy suave (0 2px 18px, 35 %) |
| Zoom | El texto no hace zoom con la cámara | igual |
| Interletrado | Chica -35 a -60, grande -30 a -90 (el Loom dice -60 para todo) | -0,05 em las dos |
| Chica en palabra sola | (no aplica: ahí usa una sola línea SemiBold) | SemiBold 66 (`chs`): la Light se perdía sobre color |
| Tarjeta que crece | 12-42 % lineal | 5 % (más se sale de la zona segura) |
| Palabra sola | 0,4-1 s | 0,5-1,5 s (en anuncio el guion es más denso) |
| Entrada del CTA | desenfoque + opacidad en 21 cuadros | igual, desenfoque de 14 px a 0 |
| Destello en cambio de sección | 6-17 cuadros (Nico) | 6 cuadros donde se pasa `largos=` |

## Reparto del tiempo

| Pantalla | Paren | Kuc | Nico | Rolón |
|---|---|---|---|---|
| Cámara | 45 % | 50 % | 27 % | 48 % |
| Color con tarjeta | 28 % | 20 % | 18 % | 32 % |
| b-roll | 11 % | 16 % | 27 % | 7 % |
| Blanca / palabra sola | 8 % | 5 % | | 6 % |
| Lista 1/2/3 | | 3 % | 11 % | |
| Hook partido | 4 % | 4 % | 5 % | 4 % |
| Destellos | 12 | 13 | 7 | 15 |

15 a 19 cambios de pantalla por minuto sin contar destellos; nunca más de 6-11 s sin cambio; 45 a 57 bloques de
subtítulo por minuto.

## Cada pantalla

- **Hook partido (4 de 4):** 2,5-3,3 s. Arriba el clip de lo que nombra (y 0-577), franja negra con el subtítulo
  (y 578-807), él abajo con la cara en y ~1100.
- **Color con tarjeta:** fondo plano o con viñeta, del tono de la imagen o del set (azul del estudio en Paren, rojo
  del libro en Nico, bordó y marrón de la biblioteca en Rolón: el editor usa el cuentagotas). Título arriba con el mismo
  apilado, a veces con sombra difusa. Tarjeta centrada, quieta o que crece lineal 12-42 %; horizontales ~1000x600 radio
  54-78, verticales ~650x1200 radio 26-30, borde nítido; el borde difuminado solo en IA y b-roll. El título cambia por
  corte mientras la tarjeta cambia de imagen.
- **Palabra sola:** crema o blanco con letra del color de la pantalla anterior, o al revés. SemiBold ~120 px centrado.
  En pares que completan una frase ("comunica fácil" / "lo difícil"). Click en el corte (Paren).
- **Lista:** fondo blanco, número SemiBold de 250-290 px, la frase en dos líneas, tarjeta 4:5.
- **b-roll:** a pantalla completa o en tarjeta. Nico: blanco y negro con trama y la palabra en verde lima #e0e63a
  grande arriba ("transmite" ~170 px / "mucha autoridad" ~85).
- **CTA:** la palabra entre comillas en mayúsculas (118 px) entra con desenfoque + opacidad en 21 cuadros (el "dese opa"
  del Loom) y queda fija ~6 s mientras cambian las líneas chicas.
- **Destello:** luz amarilla a naranja (#fbdb82 a #be5522, pico casi blanco-amarillo) de 4 cuadros en cada paso entre
  cámara y pantalla gráfica; 6-17 en cambios de sección (Nico). De cámara a palabra sola y entre color y lista, corte
  seco. En la skill, entre palabra sola y color o lista también va destello (así se aprobó el 06).
- **Zoom de cámara:** empuje lineal 1,0 a 1,1-1,25 en 3-5 s, o arranca en 1,3-1,5 después del destello y se aleja
  frenando en 0,6-1,8 s. Rolón alterna dos encuadres a 7,5 % en cada corte de toma.

## Sonido

Música de colchón 7,7-14,8 LU bajo la voz (Rolón, el más nuevo, 14,8). En 3 de 4 el hook va sin música o casi y la
música entra con la primera pantalla de color (Rolón 7,1 s, Kuc 9,8 s). Casi sin efectos: golpes graves donde entra
la música, un click en las palabras solas, algún riser. Sin whoosh en los destellos.

## Encuadre

La cara ocupa ~0,25 del alto del cuadro (caja de Haar) y su centro queda en y 0,27-0,34. El subtítulo cae en el pecho,
~300 px debajo del mentón. Con el crudo del cliente (vertical de costado, 1080x1620) eso es el crudo a tamaño nativo subido
116 px; agrandado a pantalla completa la cara quedaba 25 % más grande y 360 px más abajo (el subtítulo le tapaba el
mentón). `base.py` lo calcula solo para cualquier crudo.

## Lo que no sirve tal cual para anuncios

- Tarjetas verticales de 1.200 px de alto y títulos en y 150-400: caen bajo la interfaz. En anuncio, tarjetas de 880x620
  entre y 580 y 1200 y títulos con base en 500.
- La tercera línea del subtítulo y los textos debajo de las tarjetas (y > 1248).
- "Comentá la palabra": en el anuncio es el botón de Meta. Se mantiene la palabra fija con la que cierra la oferta.
