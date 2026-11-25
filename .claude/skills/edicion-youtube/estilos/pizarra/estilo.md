# Estilo "pizarra": reglas

Sale de la clase 9 del curso "Máquina de Edición IA" y de la muestra aprobada
(`../../referencia/muestra-aprobada.md`). Los números son los de `tema.json`: si se cambian ahí, manda `tema.json`.
Cómo va cada gráfico en el plan: `graficos.md`.

**En una línea:** persona en pantalla completa cuando la cara manda; cuando explica algo que se entiende mejor
dibujado, pizarra clara a la izquierda con un gráfico que se arma con la voz y la persona en un marco a la derecha.

## 1. Cuándo abrir la pizarra y cuándo volver

Abrir pizarra cuando hay algo para dibujar:

| lo que dice | gráfico |
|---|---|
| un proceso o un ciclo (pasos en orden) | `flujo` |
| números que crecen o se acumulan por periodo | `barras` |
| un número que impacta | `numero` |
| A contra B | `comparacion` |
| consejos, requisitos, errores | `lista` |
| 2 a 4 datos que se usan juntos | `fichas` |
| una frase para recordar | `cita` |

Pantalla completa: gancho del arranque, opinión, anécdota, emoción, cambio de tema, llamado a la acción. Si no hay
nada claro para dibujar, va completa.

Datos chicos sueltos (un monto, un plazo, un porcentaje) que no merecen pizarra: **laterales** con la persona en
pantalla completa. Si después viene una pizarra sobre esos datos, viajan a su fila de arriba
(`"encabezado": "laterales"`).

Tiempos (armar.py avisa si no se cumplen):
- Abrir en la frase que presenta el tema, un poco antes del primer elemento: así kicker y título ya están cuando
  entra lo primero. Kicker y título solos, como mucho ~2,5 s: si el primer elemento tarda más, abrir más tarde.
- Pizarra: mínimo 4 s.
- Pantalla completa entre dos pizarras: mínimo 2 s (contados desde que la cámara volvió). Si da menos, unir las dos
  pizarras en una o **encadenarlas** (`"seguida": true` en la segunda): la cámara se queda en el marco, el contenido
  de la primera se va y entra el de la segunda. Sirve cuando una idea sigue a la otra sin respiro (A contra B y
  enseguida "por eso..."). 
- Volver cuando la idea se cerró. El remate queda quieto al menos 1,5 s antes de irse (alargar con `extra_s`).
- Ningún elemento entra a menos de 0,5 s de que la pizarra se vaya.

## 2. Cámara

**Pantalla completa**
- Zoom centrado en la cara (la cara no se corre al hacer punch-in).
- Empuje lento dentro de cada plano (`deriva_zoom` 0,02).
- En cada salto, el zoom alterna 1,00 / 1,07 (`punch_in`): el salto parece un cambio de plano.
- El primer plano usa el `zoom` de la primera escena (por defecto 1,00 a 1,04).

**Marco a la derecha**
- x 1220, y 150, 620 x 780, esquinas de 30 (`marco`).
- Cara centrada en horizontal, ojos al 42 % del alto (`ojos_en_marco`). **Manda el aire arriba del pelo: 8 a 15 %
  del alto del marco.** armar.py elige la escala de cada plano para que el aire estimado quede en 12 %
  (`aire_arriba_marco`) en los planos normales y 8,5 % (`aire_arriba_alterno`) en los alternos, nunca menos de 6 %
  (`aire_min_marco`). La diferencia entre los dos es el punch-in del marco en cada salto.
- La cara queda bajo la mitad del alto (`cara_max_en_marco`) solo si se puede sin pasar de 15 % de aire
  (`aire_max_marco`). Con cámara cerca, la cara queda más grande: mejor eso que la persona hundida con un tercio de
  aire arriba. La fuente se agranda como mucho 1,25 x (`marco_escala_max`).
- El pelo se estima a 0,32 x alto de cara sobre la caja de Vision (`pelo_sobre_cara`). Con pelo alto o peinado para
  arriba, subirlo (0,4); con pelo corto, el aire real queda 2 o 3 puntos más alto que el que imprime armar.py.
- Seguimiento de cara suavizado por plano (0,6 s), sin mezclar planos.
- Cámara muy cerca (la cabeza toca el borde de arriba del crudo): el recorte queda más alto que la fuente, la imagen
  se apoya abajo y arriba se rellena con el color del fondo del crudo, con un fundido. Nunca cortar la cabeza.
- Nombre del presentador (`textos.nombre`) abajo en el marco, cuando la cámara ya llegó.

## 3. Transiciones
- Entre modos, la cara viaja de su lugar en pantalla completa al centro del marco: 0,73 s (`transicion_s`), curva
  suave, rectángulo y escala interpolados (no se deforma).
- Si hay un salto a menos de 0,35 s (`pegar_a_salto_s`), la transición se corre para que el salto quede adentro: el
  corte desaparece.
- Al abrir, kicker y título entran durante la transición. Al cerrar, el contenido se va 8 cuadros antes de que se
  mueva la cámara.
- Fundido final de 0,6 s.
- Sin barridos, destellos, giros ni efectos de transición: lo único que se mueve es la cámara.

## 4. Ritmo de corte: YouTube, no anuncio
- Se sacan pausas largas, muletillas, errores, tomas repetidas y arranques en falso.
- No se sacan frases enteras para acortar, salvo que Leandro pida una duración.
- Las improvisaciones que salen bien se quedan, aunque no estén en el guion.
- Respiración entre frases de 0,3 s (entre 0,25 y 0,4). Las pausas de más de 0,5 s quedan en eso (`pausa_max`,
  `respiro`). No pegar las frases como en un anuncio (0,1 s): en un video largo cansa.
- Cortes en el valle de energía, nunca en medio de una palabra, con fundidos de 8 ms.
- Si el crudo ya trae saltos del creador, las piezas arrancan y terminan en esos saltos cuando se puede
  (`"saltos_crudo": "auto"`).

## 5. La pizarra
- Fondo crema, contenido a la izquierda (x 96 a 1150). Arriba, encabezado fijo chico: canal a la izquierda, tema a la
  derecha (`textos`).
- **Kicker:** en acento, con una raya, mayúsculas. 2 a 5 palabras.
- **Título:** Oswald en mayúsculas, 1 o 2 líneas; la última en acento; sube desde una máscara.
- **Gráfico:** uno por pizarra, en el lugar libre entre el título y el remate.
- **Remate** (opcional): la frase que cierra la idea, palabra por palabra, máximo 2 líneas, subrayado en el
  secundario.
- Todo entra en el cuadro de la palabra que lo nombra. Si se vuelve a nombrar algo que ya está, pulso (`t_pulso`).
- Se construye en orden lógico, como si se dibujara. Nada aparece "porque sí".
- **Nunca vacía más de ~1 s.** Sin título, el primer elemento entra a menos de 1 s del final de la transición.
- Entradas: subir y aparecer (10 a 16 cuadros); bloques que aterrizan con un rebote leve; flechas y llaves que se
  dibujan; números que cuentan.

## 6. Colores
- Paleta corta: fondo, tinta, tenue, línea, tarjeta, **un acento** (con su versión suave) y **a lo sumo un
  secundario**.
- Acento: kicker, última línea del título, lo que se resalta. Acento suave: lo que viene de antes (arrastre).
- Secundario: solo el subrayado del remate y de la cita.
- Nada de arco iris ni un color por gráfico.
- Colores de la marca del cliente: en `tema.json`, con fondo claro y tinta oscura (contraste alto).

## 7. Texto legible en un celular
En px sobre 1920 x 1080 (`tamanos`). Los componentes achican solos hasta el mínimo. Si no entra ni al mínimo,
armar.py avisa: acortar o partir el texto. Nunca bajar el mínimo.

| uso | normal | mínimo |
|---|---|---|
| título | 92 | 80 |
| texto principal (pasos, ítems) | 58 | 48 |
| texto secundario (subs) | 36 | 32 |
| número grande | 230 | 120 |
| dato (fichas, laterales) | 112 | 72 |
| remate | 70 | 54 |
| cita | 112 | 68 |

- Nada que haya que leer por debajo de 32.
- 28 (`etiqueta`) solo para el kicker y rótulos como "AÑO 1". 22 (`decorativo`) solo para el encabezado.
- Pocas palabras: la pizarra resume, no transcribe.

## 8. Subtítulos
No se queman por defecto. Van en `salida/subtitulos.srt` para subir a YouTube. Si Leandro los pide quemados, hoy no
hay componente: hay que hacerlo.

## 9. Nada inventado
- Números, nombres, datos y ejemplos: solo los que se dicen (o los del guion que pasó Leandro). No completar periodos,
  no calcular valores que no se dicen, no redondear distinto.
- Remate y cita: las palabras exactas que dice (se alinean con la transcripción; si una no está, armar.py avisa).
- Kicker, título y pasos pueden resumir con pocas palabras, sin agregar ideas.
- Miles con el separador del canal (`miles`).

## 10. Audio y entrega
- Voz: compresor 3:1, ganancia previa automática, limitador y loudnorm de 2 pasadas en modo lineal a -14 LUFS /
  -1,5 dBTP (`audio.py`). Sin música salvo que la pida (la skill no mezcla música).
- 1920 x 1080, 30 fps, h264 12 Mb/s, AAC 256k, faststart. SRT y capítulos aparte.
