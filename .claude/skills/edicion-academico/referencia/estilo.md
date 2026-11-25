# Cachetada: lo medido y en qué se aparta de la base

Sale de `analizar-edicion` (`~/Claude-bases/2026-10-23 analisis edicion Cachetada/`: ejemplo `20260326_DWXRfNpBpTh`
y `_analisis/CRUCE formato A.md`, 9 videos). "Base" = valor de `estilo.json` antes de los cambios.

## Qué lo hace reconocible (3 líneas)
- Palabras grandes blancas que se apilan a la izquierda con la voz, la última amarilla itálica (9/9).
- Subtítulo chico en minúscula con la clave amarilla itálica, y la marca chica arriba todo el video (9/9).
- Inserts de stock a pantalla completa de ~1-2 s y pantallas negras con una palabra (8/9 y 6/9).

## Recursos firma (los que están en la mayoría de sus videos)
| Recurso | En cuántos videos | Cada cuánto | Cómo entra y sale | Componente en Estilo.tsx |
|---|---|---|---|---|
| Palabras grandes apiladas | 9/9 (izquierda 6/9, mayúscula 7/9) | 8,5 por minuto (4-12) | cada palabra en 1 cuadro, la pila se va junta | `Grandes` |
| Palabra grande sobre el insert | 8/9 | casi cada insert en los últimos | igual | `Grandes` después de `Inserto` |
| Inserts a pantalla completa | 8/9 | 6,2 por minuto, 1,75 s (ejemplo 1,2 s) | corte seco en el sustantivo | `Inserto` |
| Pantalla negra con palabra | 6/9 | 1-4 por video | corte seco, una palabra por vez | `Negro` |
| Marca arriba | 9/9 | todo el video | fija | `Marca` |
| Cierre "Chau" + logo en negro | 7/9 | 1 | destello, golpe +12 dB | no se usa (ver cambios) |

## Números contra la base
| Medida | Cachetada | Base | Se usa | Por qué |
|---|---|---|---|---|
| Inserts por minuto | 6,2 (5,7-9,7) | - | ~8,9 | Manu habla rápido y en lista: más sustantivos |
| Hueco más largo con cara | 9-24 s | - | ~10 s | |
| Cara (alto / centro y) | 0,18 / 0,33 | 0,25 / 0,30 | 0,18 / 0,33 | plano medio, 9 reels |
| Música bajo la voz | 5,1 LU (1,5-10,7) | 15,5 LU | 16 LU + 2 huecos | preferencia de Leandro manda |
| Subtítulo | Poppins SemiBold 46-58 px, 1-2 palabras, y 50-64 % | Poppins 700 58 px, 3 palabras | 600, 50 px, 2 palabras, y 1090 | bajo el mentón de Manu (806) |
| Palabras grandes | ~140 px, mayúscula 104, x 112-122 | - | Inter 700 hasta 140 px, x 112, pila hasta y 1230 | zona segura |
| Efectos por minuto | 1-2 golpes y el del logo | - | 2 golpes en los negros | |

## Qué cambia de un video a otro (23/10/26, 20 reels: los 9 del cruce + 11 más del perfil)
Leandro: "mantener el estilo, pero el estilo por dentro va cambiando en distintos videos". Lo fijo va en todos; de lo
que cambia, **elegir una opción por video y anotarla arriba de `RECURSOS` en `plan.py`** ("Variante de este video").
En una tanda, que dos videos seguidos no repitan la misma combinación (`VARIEDAD_TANDA.md`). Detalle de los 11 nuevos:
`_analisis/variantes_11.md` de la base. Formato A en el perfil: 104 de 456 reels, mediana 165 mil vistas (perfil 25 mil).

**Fijo (20/20):** marca chica arriba · subtítulo chico en minúscula a media pantalla (y 50-64 %, 18/20), clave amarilla
itálica · palabras grandes blancas Inter bold que aparecen con la voz y apagan el subtítulo · cortes secos · una sola
línea de palabras grandes es lo más común (20/20).

| Qué | Opciones (en cuántos de 20) | Cómo elegir |
|---|---|---|
| Alineación de las grandes | izquierda x ~110 (12) · centradas (8); casi todos mezclan · **repartidas a los dos bordes** ("LA      TUYA", "creado      por", 2 columnas) (6 de 11) | izquierda por defecto; `alinear="repartida"` para 2 palabras cortas fuertes (1-2 por video) |
| Mayúscula o minúscula | mezcla 25-50 % MAYÚSCULA (12) · casi todo MAYÚSCULA (5, los más viejos) | MAYÚSCULA: 1-2 palabras (hook, nombre, número, palabra clave sola). Frases de 3+ palabras en minúscula (juez v3) |
| Cuántas líneas | 1 sola lo más común (20) · pila de 4+ (4 de 11) · lista con coma (2 de 11 + 0326) | sueltas por defecto; pila en el hook y una frase fuerte |
| Altura | centro y 950-1080 (18) · baja ~1300 (2) | `ARRIBA` 900 |
| Amarillo en las grandes | última de la pila (15) · palabra sola MAYÚSCULA amarilla itálica (5, casi siempre sobre insert) · amarilla en el medio, no la última (3 de 11) | sin clave marcada, la última de una pila; 1-2 sueltas amarillas por video |
| Hook | sobre un insert (5 de 11) · pila MAYÚSCULA (5) · palabra sola MAYÚSCULA (4) · arranca sin grandes (3 de 11) · pregunta en minúscula (1) | variar entre videos |
| Tipo de insert | stock oscuro (18) · abstracto de luz/partículas (13) · blanco y negro (8) · dibujo de líneas o diagrama, a veces armándose sobre gris (7) · grabado o pintura antigua (3 de 11) · generado (4) · símbolo plano a pantalla entera (3 de 11) · ilustración riso (2 de 11) · persona citada (2) | 2-3 familias por video |
| Tarjeta sobre negro | **rectangular (9)** · redondeada (5) · ninguna (6); grande (~860 px) o **chica ~1/3 del ancho (4 de 11)**; dos apiladas (1) | una forma por video; rectangular es lo más común |
| Pantalla negra con palabra | ninguna (8) · 1-3 (12); minúscula, a veces pila con la última amarilla | 0-1 en el remate (juez v3: 3 se ven repetidas) |
| Títulos de una lista ("lección uno") | — | cada título armado distinto: mayúscula 2 líneas, una línea minúscula, solo el número, pila de 3 (juez v3) |
| Extras | sticker "Siguiendo" de Instagram (5 de 11) · dibujo de líneas sobre la cara (2 de 11) | opcionales, 1 por video como mucho |
| Ritmo de inserts | 5,7-9,7 por minuto; tramos de cara de 9-24 s y uno largo de hasta 40 s | más al principio, un tramo largo de cara en el medio |
| Cierre | "chau" + logo CACHETADA sobre negro o blanco (16) · termina en la cara (2) | logo solo si el crudo tiene un "chau" después del CTA (controlar() no deja terminar en negro) |
| Música | 1,5-10,7 LU bajo la voz, 79-120 bpm, 1-5 huecos | nivel: preferencia de Leandro (16 LU); bpm y huecos cambian por video |
