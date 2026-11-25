# Plantilla del documento final y de la tarjeta de control

## `ANALISIS - como edita <creador>.md` (en la raíz del análisis)

Sale del de Mateo (el mejor armado, 02/10/26) más lo que le faltaba y tenía el de Barsol. Respuesta primero, cada
afirmación con "en X de N" y su número, sin rayas largas. Las tablas largas van acá, no al chat.

```
# Cómo edita <creador> (<qué videos: los N más vistos / los N elegidos>)

## En 5 líneas
(la respuesta: qué lo hace reconocible, qué separa lo que pega, qué se lleva a anuncios, qué no)

## 1. Quién es y qué pega
- perfil: cuántos reels, mediana de vistas, desde cuándo crece (perfil.txt)
- qué separa los que más pegan, relativo a su mediana (tema, formato, duración, fecha, re-subidas), con
  `numeros.py --separa` y los fijados, likes ocultos y comentarios cada 100 vistas de `perfil.txt` aparte
- si cambió de estilo en el tiempo, de qué época sale el spec (la actual)
- si lo que separa es guion o tema, decirlo: eso va a la skill guiones, no a la edición

## 2. Los formatos, medidos
(primero el catálogo de todo el perfil, de `_analisis/formatos.csv`: cada formato y cada armado con cuántos de N y la
mediana de vistas, aunque no esté en el top. Después uno por formato: cómo se ve, recurso estrella, números clave en px
y %. Reglas y tarjeta por formato, nunca el promedio de formatos mezclados. Regla del 03/10/26: Mateo v3 se perdió el
formato de fondo verde)

## 3. Estilo fijo (lo que hace siempre)
(tabla por video desde numeros.csv + lo del brief; cada regla "en X de N")

## 4. Números para comparar nuestro render
(la fila del banco y el rango por video: es la tarjeta de control de la prueba)

## 5. Cruce con lo que ya sabíamos
(contra el banco de numeros.csv y estilos.md: en qué se parece y en qué se separa de los anteriores;
si confirma o contradice algo de "Lo que se repite entre creadores")

## 6. Separado por origen
- edición (sale con el crudo que ya tenemos)
- generación con IA (créditos)
- rodaje (lista de tomas para el cliente)
- guion (va a `guiones`)

## 7. Qué usaría en el anuncio <X> de <cliente>
(formato que entra con el crudo del cliente, spec en px dentro de x 65-1015, y 270-1248,
subtítulo bajo el mentón, letra de 40 px o más, música por debajo de la voz según preferencias.json)

## 8. No aplica a anuncios
(CTA de "comentá X", loop final, placas, posiciones fuera de la zona segura, músicas y letras con derechos)

## Propuesta (sin hacer, falta tu OK)

## Notas del método (para el próximo análisis)
(cuántos agentes y cuánto tardó, qué falló del kit, qué se arregló; esto también va al registro de la skill)
```

## Tarjeta de control (antes de mostrar cualquier prueba de estilo)

1. Copiar **el archivo que se entrega** (normalizado a -14, no el render) a `<prueba>/control/<vN>/videos/<nombre>.mp4`
   (una carpeta por versión) y medirlo igual que la referencia: `zsh $K/medir_todo.sh "<prueba>/control/<vN>" es 1`.
2. `$P $K/numeros.py "<prueba>/control/<vN>" --comparar "<creador>" --videos <stems del formato copiado> --anterior
   "<prueba>/control/<vN-1>" --efectos <lista del código>`. Cada medida FUERA se corrige o se explica
   (formato del crudo, preferencia de Leandro, decisión aprobada). Las preferencias de `aprendizaje/preferencias.json`
   mandan sobre el rango del creador. Lo que EMPEORÓ contra la versión anterior también (cada arreglo pasa por la
   tarjeta entera), y cada línea del bloque POR EVENTO (`control.md` §12).
3. Lo que el banco no mide y él mira: contar recursos y efectos cada 30 s contra la referencia, cuántas imágenes por
   frase, cómo entran (cuadros), el final de cada plano (que no se repita un recurso dos veces seguidas).
4. 3 o 4 pares lado a lado (nuestro cuadro contra el suyo en el mismo momento del guion), mirando la **edición**, no el
   set. Recién ahí se muestra, con la tabla en `control/CONTROL.md` y en el chat solo lo que quedó fuera.

Plantilla de `control/CONTROL.md` (una sección por versión, `## vN`; la tarjeta avisa si falta):

| medida | nuestro vN | versión anterior | referencia (rango) | estado | qué se hizo |
|---|---|---|---|---|---|
| total_lufs | -14,0 | -14,3 | -14,5 a -14,1 | ok | entrega normalizada |
| plano_max_s | 9,9 | 9,7 | 12,8 a 38,6 | FUERA, explicado | el crudo no da planos largos |

Lo que empeoró se marca en negrita en "estado". Abajo, el bloque POR EVENTO con lo que se corrigió o se explicó.

Ejemplo real (02/10/26, 06 en estilo Mateo C): contra los dos videos del formato C (`--videos DaUBhW6RiFR,Da3o28aBHDj`)
la temperatura da -0,5 contra 17,3 a 22,8 y el contraste 36 contra 43,6 a 63,9. Contra todo Mateo el rango se abría
(3,8 a 23,7) y escondía la distancia. No se habían medido antes de mostrar. Ojo: la temperatura global mezcla set y
gradación; si queda FUERA, mirar piel contra fondo antes de corregir ("no es por la pared").
