---
name: edicion-pantalla-ia
description: Formato pantalla dividida de la agencia solo con el crudo de cámara: arriba la cara cortada, abajo un diagrama animado que se arma solo según lo que dice (estilo del cliente, trazos a mano). Usar con "pantalla dividida con IA", "hacé la parte de abajo vos", "videos 07-24 del cliente".
---

# Pantalla dividida IA

Del crudo de cámara sale el 9:16 completo. No hace falta grabar la pantalla: el diagrama de abajo lo genera el
kit y se sincroniza con lo que dice.

Kit: `~/Claude-bases/kit-pantalla-dividida/`. Su `README.md` tiene el detalle de cada paso y de los ids de piezas.
Proyecto del primer lote (6 videos, 22/11/26): `~/Trabajo/1 Clientes/la agencia (agencia)/03-produccion/2026-11-22 pantalla dividida IA/`.

## Pasos

1. **¿El crudo es HDR?** Mirar con `ffprobe` (`color_transfer`). `preparar.py` lo convierte solo si es HLG.
2. **Carpeta `videos/NN-tema/` con `config.json`.**
   - `crudo` y `keep`: los tramos buenos. Mirar la transcripción para sacar tomas falsas.
   - `diagrama`: el número en `fuente/contenido.py`.
   - `palabras` y `frases`: opcionales. Sin ellos transcribe con Groq y arma subtítulos de 2 a 4 palabras.
3. **Diagrama.** Si es un tema nuevo (07-24 u otro), agregarlo en `fuente/contenido.py` con el mismo formato y
   correr `python3 scripts/partes.py N`.
4. **Cortar la cámara.**
   - `python3 ~/Claude-bases/kit-cortes/regulador.py esperar`
   - `<venv con numpy>/bin/python scripts/preparar.py videos/NN-tema`
   - Sale `camara.mp4` y `tiempos.json`.
5. **Escribir `cues.json`.** Es la parte de "IA": leer `tiempos.json` y las piezas, y decidir qué se enciende,
   adónde va la cámara y qué se marca en cada frase. Ejemplo aprobado: `videos/04-leads/cues.json`.
   - Un paso cada 1,5 a 4 s. `foco` de 2 nodos y nunca el diagrama entero después del hook.
   - Trazos como el cliente en la tablet: lista `trazos` en cada paso, `{tipo, id | de+a, en}`, con `en` = la
     palabra exacta. Solo lo que usa el cliente: `circulo` (lazo grande al nodo entero), `flecha` (arco del nodo
     anterior al que nombra), `subrayar` (ondulado), `tilde` (alta, en listas), `parentesis`. Lapicera negra
     fina, sin colores, sin lápiz a la vista. Cada marca se dibuja distinta (variantes que se turnan) y con
     ritmo de mano; la pantalla se arrastra como un dedo y queda quieta. En caso y CTA, nada. Detalle en el README.
   - Cierre: un paso en el caso con foco `["caso","cta"]` y el último en la palabra del CTA con `final: true`.
6. **Render y chequeo.**
   - `python3 scripts/render.py videos/NN-tema --solo-cues` y después `python3 scripts/render.py videos/NN-tema`.
   - Para probar marcas sin render completo: `--solo-props` + `npx remotion still` (ver README).
   - Hoja con `vistazo.py` cada 6 s. Si hay tramos sin cambios o encuadres raros, corregir el cues y repetir.
7. **Entrega.** Copiar `final.mp4` a la carpeta del cliente (`03-produccion/...`), una sola versión, y decirle a
   Leandro dónde quedó. Nunca mandarlo al cliente ni al grupo sin su OK.

## Reglas del cliente (no romper)

- Nunca escribir "crédito". `preparar.py` lo oculta junto con reparación y triunfante.
- El hook tiene que verse en el primer cuadro. El diagrama completo se ve durante el hook.
- Solo las cifras de casos aprobadas. La palabra del CTA en pantalla, igual a la que dice.
- Ritmo dinámico, sin pausas quietas. Cierre con caso más "Comenta «X»", centrado y quieto.

## Errores ya resueltos

- Si una frase no se encuentra, `render.py` corta con error: usar palabras que estén en `tiempos.json`.
- vistazo.py necesita PIL: correrlo con el venv del scratchpad o uno con pillow.
- 22/11: probé 12 tipos de marca con colores y un lápiz grande dibujado. Leandro dijo que no: tiene que
  parecer el cliente escribiendo en la tablet, como en sus editados. Copiar lo de él (README), no inventar marcas.
- 23/11: el cursor y las marcas todas iguales parecían de máquina. Fuera el lápiz; variantes de cada marca,
  ritmo de mano y arrastre con inercia (medido en el editado del cliente con `estimateAffinePartial2D` cuadro a cuadro).
- 23/11 (3.ª vuelta): pocos lazos y más prolijos; subrayados largos lentos. Para que parezca en vivo: marcas
  según la fuerza de la voz (`e` en props), algunas tarde, frenadas a mitad de trazo, tinta pareja con puntas
  redondas y perfil de mano, puntas de flecha y tildes medidas en el cliente (README). Al micro-reajuste de pantalla
  Leandro le dijo que no. el cliente muestra un cursor de lápiz, pero Leandro no lo quiere.
- Ghost bajo (13 %) dejaba la pantalla vacía. Por eso queda en 38 %, con trazos que se acumulan como en el del cliente.
- Franja blanca arriba en el hook: la cámara ahora no se sale del lienzo y va pegada arriba.
- Círculos que tachaban títulos: en los nodos rodean solo el ícono y sus líneas.
- CTA pálido al final: se enciende junto con `caso`.
