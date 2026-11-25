# Cómo analizamos edición y cómo hacerlo mejor

Cruce de los cinco análisis de edición del 27 al 29/09/2026. Leídos enteros: las síntesis, las guías, los briefs,
los LEEME de las pruebas, las correcciones registradas y el informe de la investigación. De los análisis por video
(64 archivos) leí dos completos como muestra y crucé los 30 JSON de Devin con las vistas.

## La respuesta

- **Lo que más sirvió fue medir antes de mirar y comparar pares** (crudo contra editado, versión A contra B, más
  vistos contra menos vistos). Lo que menos, el detalle plano por plano: de Heras escribimos más de 1 MB y la skill
  usa 10 reglas.
- **En los dos creadores, la diferencia más fuerte entre los más vistos y los menos vistos está en el guion**
  (promesa antes del segundo 8, antes y después del mismo caso, una idea que se pueda mostrar). Nosotros copiamos
  sobre todo la edición.
- **Lo que tuviste que corregir salió de copiar orgánico como si fuera anuncio** (zona segura, nivel de música,
  CTA) **y de copiar un solo formato** (8 de 10 anuncios del cliente arrancan igual).
- **Para los próximos videos:** pasada rápida a todos y profunda solo a los que enseñan algo, cuatro medidas
  nuevas, y un cierre fijo: prueba en niveles y nuestro render comparado contra los números de la referencia.

## 1. Los cinco análisis

| | Qué | Cómo se miró | Qué salió | Qué se usó después |
|---|---|---|---|---|
| **Devin Jatho** (27-28/09) | 30 reels | Guía con vocabulario cerrado, un JSON por video, 1.231 eventos sumados | 7 reglas, catálogo, 242 efectos de referencia | Prototipo en 3 niveles, elegiste el 3. Sin skill todavía |
| **Heras** (27-28/09) | 31 reels y 7 variantes A/B | ~40 agentes en 2 sesiones: 34 análisis (~840 KB) y una guía de 6 capítulos (~290 KB) | Qué separa los más vistos, 63 fichas de recursos, 13 formatos | Skill `edicion-heras` (10 reglas, 14 tipos de recurso) y los 10 anuncios del cliente |
| **Tanda del cliente** (29/09) | Nuestros 10 exportados | Transcripción del exportado, cuadros a 1 y 5 por segundo, cada unión contra el crudo, comparado con los números de Heras | Arranques iguales, sin pausas, música alta, falta el antes y después | Pendiente para la próxima tanda |
| **Investigación** (29/09) | 469 fuentes en 10 idiomas | 8 investigadores | Estamos adelante en cortes; faltaba control automático y aprender de correcciones | Aprender de correcciones, tiempos de corte, Remotion |

## 2. Lo que funcionó (se mantiene)

1. **Medir todo antes de que alguien mire.** Cortes, hojas de 4 cuadros por segundo, tiras de cada corte, voz separada
   de la música, LUFS, Shazam, palabras con su tiempo. En Devin todo quedó en una sola línea de tiempo por video
   (`linea.txt`: palabras, cortes, efectos, altura de la cara). Así "algo cambia cada 0,8 s" es un dato.
   qué cortó, que no toca color ni encuadre). V1 contra v2 restando el audio (sale la música limpia). Las variantes
   A/B de Heras restadas cuadro a cuadro: lo único que prueba es la letra del subtítulo.
3. **Más vistos contra menos vistos, contando.** "6 de 8 contra 0 de 8" fue lo más usado de todo Heras. Y separar lo
   que **separa** de lo que es **estilo fijo** (lo hace siempre, no explica las vistas).
4. **Vocabulario cerrado y un JSON por video** (Devin). Permite sumar: "hueco de música en 20 de 30", "0 s de
   desfase en 1.231 eventos". Los .md de Heras hubo que juntarlos por sección con un script.
5. **Un análisis terminado de ejemplo antes de largar la tanda.** Los agentes copian ese nivel.
6. **Cada recurso con su porqué** (ilustrar, prueba, marcar sección, reset de atención). Es lo que deja decidir qué va
   en cada palabra de un video nuevo.
7. **Cerrar con una tabla puente "regla medida → decisión del spec"** (`edicion-heras/referencia/video-nuevo.md`).
   Fue lo que convirtió el análisis en ediciones.
8. **Prototipo en niveles sobre un crudo real** (Devin: cortes y textos / + gráficos / + sonido). Elegiste en una vuelta.

## 3. Lo que falló

| Qué pasó | Dónde | Cómo se notó | Qué cambia en el método |
|---|---|---|---|
| Copiamos posiciones de orgánico: subtítulo al pecho, títulos arriba, botón de CTA propio | Devin y Heras | La primera prueba de Heras tapaba casi todo con la interfaz de Meta; Devin v2 pidió zonas seguras | Marcar cada regla como **aplica / adaptar / no aplica a anuncios**, y medir qué caería bajo la interfaz |
| Un solo formato para todo | el cliente | 8 de 10 arrancan igual, el medio es el mismo en los 10, misma música en los 10 (todos salieron del spec de ejemplo) | Heras usa 13 formatos y un recurso estrella por video. Sacar **un spec de ejemplo por formato**, no uno solo |
| Lo que más separa estaba en el guion | Heras y Devin | Promesa antes del s 8 (6 de 8 contra 0 de 8) y antes y después del mismo caso (5 contra 1). El antes y después casi no está en los 10 del cliente | Separar en la síntesis **guion / rodaje / edición**. Guion va a la skill `guiones`; rodaje, a una lista para el cliente |
| No medimos las pausas de la voz | Heras. Devin sí vio que calla ~0,4 s antes del riser, pero no pasó al motor | "no se ve fluido": una sola pausa de 350 ms o más en los 10 videos | Medir la distribución de pausas de la referencia (ya tenemos los tiempos por palabra) |
| Detalle que nadie usa | Heras | Más de 1 MB escrito y 63 fichas; la skill usa 10 reglas y 14 recursos. Cybertruck, dron y Nueva York no los graba ningún cliente | Pasada profunda solo a los videos que enseñan algo. Filtro: "¿sale con lo que graba el cliente?" |
| Una conclusión que los datos no sostienen | Devin | "Los dos más vistos son los menos cargados de efectos": vale para el 13 (45 eventos por minuto), pero el 16, el más visto, es el más cargado de los 30 (103). Lo que comparten es que el cambio **es** la demostración | Cada conclusión con su número al lado. Con 2 videos no se generaliza |
| Vistas que explica otra cosa | Devin | Los más vistos duran la mitad (23 s) y hablan de temas generales; los tutoriales de una app quedan en 100-450 mil | Vistas relativas a la mediana del creador, con duración y tema anotados, fijados aparte |
| Letra chica | Heras → el cliente | La columna YO no se leía en el celular: letra mínima 40 px | Medir el tamaño de letra de la referencia |
| Dos métodos armados en paralelo | Devin y Heras, mismo día | Dos `medir.py`, dos briefs, dos formatos de entrega | Un solo kit de medición y un solo brief |

## 4. Lo que dicen los dos creadores juntos

**Coinciden** (probablemente vale para cualquiera que copiemos):
- Lo que dice, se ve, en la misma palabra (Devin: 0 s de desfase; Heras: cada número con su prueba en ese instante).
- Prueba real en cada número (Devin: 151 eventos de prueba; Heras: tarjeta de reel con vistas en 28 de 31).
- La música es parte del guion: se corta antes del remate o del cambio de sección y vuelve con un golpe (Heras 29 de
  31, Devin 25 de 30).
- Algo nuevo en pantalla cada menos de 3 s (Devin: máximo 2,4 s de mediana; Heras: ~2,9 en los más vistos).
- Voz a -14 LUFS en los 61 videos.
- CTA con palabra clave y loop final: son de orgánico. En anuncios Meta pone el botón.

**Se diferencian** (eso es el estilo de cada uno):
- **Énfasis:** Devin con color fijo (rojo malo, verde bien, amarillo clave); Heras con tamaño (palabra gigante) y
  nunca color en el subtítulo.
- **Ritmo:** Devin cambia algo cada 0,8 s con gráficos y casi sin cortes de cámara; Heras cambia de plano cada 3,2 s
  y se apoya en locaciones.
- **Material:** Devin, pantallas y UI rehecha; Heras, rodaje (clones, locaciones, IA como golpe de 3 a 5 s).

**Tus preferencias, que ya valen para cualquier estilo:** todo en y 270-1248 y x 65-1015; subtítulo bajo el mentón;
letra de 40 px o más; música ~14 dB bajo la voz y distinta por video; efectos por debajo de la voz; no sacar frases
enteras; nada de IA multiplicando objetos ni voz clonada.

## 5. El método para los próximos

| Paso | Qué | Quién |
|---|---|---|
| 0 | **Antes de bajar nada:** para qué cliente y qué anuncio; qué graba ese cliente (a cámara, pantallas, b-roll); cuántos videos; si hay pares (reels de prueba A/B, un video reeditado, crudo con su editado) | Vos y yo, en el chat |
| 1 | **Bajar y medir** con un solo kit (lo de Devin y Heras juntos, más las medidas de la sección 6) | Código, sin agentes |
| 2 | **Pasada rápida a todos:** ficha corta en JSON (formato, qué pasa en los primeros 3 s, promesa y en qué segundo, prueba, recurso estrella, CTA, números del kit) | 2-3 agentes |
| 3 | **Pasada profunda** solo a ~5 más vistos, ~3 menos vistos y los pares, con el ejemplo terminado adelante | 3-4 agentes |
| 4 | **Síntesis en cuatro listas**, cada regla con "en X de N": lo que separa / estilo fijo / guion o rodaje / no aplica a anuncios | 1-2 agentes |
| 5 | **Puente al sistema:** tabla regla → decisión del spec y un spec de ejemplo por formato (mínimo 3) | Yo |
| 6 | **Prueba en niveles** sobre un crudo real, al lado del video de referencia | Yo, con tu OK |
| 7 | **Tarjeta de control:** nuestro render contra los números de la referencia (tiempo sin cambios, pausas, nivel de música, arranques distintos entre sí, zona segura, letra mínima) | Script |
| 8 | **Cuando corran**, con tu OK: retención de 3 s y costo por agenda por anuncio contra esas mismas variables | Yo |

Heras llevó ~40 agentes. Con este orden deberían alcanzar unos 10 (es una estimación).

## 6. Medidas nuevas

| Medida | Por qué | Cómo |
|---|---|---|
| **Pausas de la voz:** dentro de la frase, al cerrar una idea, antes del remate | Nuestros cortes no respiran | Con los tiempos por palabra que ya sacamos |
| **Texto en pantalla contra voz:** ¿repite lo que dice o dice otra cosa? | Los nuestros repiten la voz; que el texto diga otra cosa es una hipótesis a probar | OCR de Apple (`ocrmac`) sobre los cuadros |
| **Tamaño de letra** y cuánto texto hay a la vez | Letra mínima 40 px | Las cajas del mismo OCR |
| **Qué caería bajo la interfaz de un anuncio** | Las posiciones de orgánico tapan | Máscara de zona segura sobre las hojas |
| **Cara y boca** | Subtítulo bajo el mentón, nada sobre la cara | MediaPipe, en local |
| **Música en LUFS**, por sección y mientras habla | El RMS exagera la música con graves (pasó en Devin) | ebur128 sobre las pistas separadas |
| **Vistas relativas** a la mediana del creador | Duración y tema pesan tanto como la edición | `info.json` y la ficha |
| **Arranques distintos entre sí** | 8 de 10 iguales | Comparar los primeros 3 s de cada video (del creador y de nuestra tanda) |

## 7. Cómo entra al sistema (propuesta, nada hecho)

  palabra, tartamudeos, Remotion, Premiere editable y aprender de correcciones. El próximo creador entraría como un
  "estilo" sobre ese motor (fuentes, colores, posiciones, reglas de sonido y sus recursos nuevos como componentes), no
  como una skill con motor propio.
- **Una skill `analizar-edicion`** con este método, el kit de medición unificado, el brief y la plantilla de ficha.
- **Lo de guion va a `guiones`:** los formatos y hooks de cada creador, como opciones al escribir una tanda.

## 8. Cuando me pases los videos

Necesito: los links o el perfil y cuántos; para qué cliente es; y si tenés algún crudo con su editado en ese estilo.
Con eso arranco por el paso 0 y te muestro el plan antes de correr nada.
