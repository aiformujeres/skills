# Imágenes de arriba: literales, IA, blanco sobre negro, mismo personaje

## La regla
- **Literal a la frase**: se ve exactamente lo que dice ("mi psiquiatra me dio el alta" -> un médico le da la mano a
  él). Nada de metáforas ni grabados antiguos (Leandro sobre los Doré: "No tiene nada que ver la imagen con lo que
  estoy hablando… está muy sobrecargada").
- **Dibujo blanco sobre negro limpio** (tiza/tinta, como Gabriel en DX5 y Defn), un solo sujeto, mucho negro vacío.
- **Siempre el mismo personaje**: la persona del video, descrita igual en todos los prompts (`plan.PERSONAJE` -> `{EL}`).
- Una cada ~2,3 s, solo en la historia, corte seco.

## Estilo base (fijo en `generar_ia.py`, va al final de cada prompt)
```
black and white illustration, white chalk and ink drawing on a pure black background, clean bold white linework with
soft white hatching for shading, single subject, minimal, lots of empty black space, high contrast, cinematic,
no text, no letters, no words
```
Personaje de Leandro: `a slim young man in his twenties with short dark wavy hair, wearing a plain black t-shirt`.

## Cómo escribir la escena
Sujeto + acción concreta + 1 objeto que ancle la frase. Sin abstracciones ("hope", "change"): mostrar el gesto o el
objeto. Si la frase es abstracta, buscar el momento físico que la dice (abajo: "cambio de era" = una puerta enorme que
se abre con luz).

## Tabla de "Recaída y acción" (frase -> qué se ve -> prompt; `{EL}` = personaje)
| n | Frase | Qué se ve | Escena del prompt |
|---|---|---|---|
| 1 | Hace tres semanas mi psiquiatra me dio el alta | médico le da la mano | an older friendly doctor in a white coat shaking hands with {EL}, both smiling, calm simple office with a desk |
| 2 | Y nada, hoy siento que estoy teniendo una recaída. | sentado en la cama, cabeza entre las manos | {EL} sitting on the edge of a bed with his head in his hands |
| 3 | Yo ahora estoy muy metido en esto de la IA. | laptop con red neuronal | {EL} sitting at a laptop, a glowing neural network of connected nodes rising from the laptop screen |
| 4 | Este video se está editando con IA. | manos y línea de tiempo de edición | close-up of two hands typing on a keyboard in front of a monitor showing a video editing timeline with clips on tracks |
| 5 | Me sorprende cómo avanza todo | asombrado mirando un robot | {EL} with an amazed face, wide eyes, watching a humanoid robot walk forward |
| 6 | obvio que me di mi espacio para estar mal, | acostado mirando el techo | {EL} lying alone on his bed looking at the ceiling, quiet dark room |
| 7 | pero hay que seguir. | camina por un camino | {EL} walking forward on a long road, seen from the side, determined stride |
| 8 | Se viene un cambio de era | puerta enorme con luz | a huge door opening with bright light pouring out, {EL} standing in front of it seen from behind |
| 9 | no sé si todos somos conscientes | todos con el celular, él mira alrededor | three people staring down at their phones, {EL} in the center looking up and around, aware |
| 10 | muchas oportunidades que tenemos hoy | pasillo de puertas abiertas | {EL} standing in a long hallway full of open doors with light coming out of each door |
| 11 | no sé si en el futuro van a existir | mira una ciudad futura | {EL} seen from behind looking at a distant futuristic city on the horizon |
| 12 | lo que me sacó de mi depresión fue | sale de un pozo | {EL} climbing out of a dark deep hole towards the light above |
| 13 | el accionar y el hacer. | trabaja en el escritorio | focused {EL} working hard at a desk, writing in a notebook next to a laptop |
| 14 | hoy el hacer es más fácil que nunca. | laptop con íconos que salen | smiling {EL} with a laptop, glowing icons of a video camera, music note and photo floating out of the screen |
| 15 | No te digo que no estés mal, | sentado en el piso abrazando las rodillas | sad {EL} sitting on the floor against a wall, hugging his knees |
| 16 | no te digo que estés bien. | sonríe en paz al sol | {EL} smiling peacefully with eyes closed, face lit by soft sunlight |
| 17 | Solo digo que hagas, que avances, | sube una escalera | {EL} climbing up a staircase step by step, seen from the side |
| 18 | que aproveches todas las herramientas | escritorio con laptop, celu, cámara, micrófono | {EL} at a desk with a laptop, a smartphone, a camera and a microphone, ready to create |
Hechas: 1 y 2 (buenas; la 2 con zoom 1,06 por una marca falsa "Iter"). Archivo completo: `ejemplo_leandro/frases.tsv`.

## Motores, en este orden
1. **FLUX.1 schnell, espacio oficial de Hugging Face** (`black-forest-labs/FLUX.1-schnell`, `generar_ia.py`): gratis,
   sin cuenta; modelo Apache 2.0 (uso comercial, salidas libres). Cupo anónimo de ZeroGPU: ~2 imágenes, vuelve ~24 h.
   Con un token gratis de Hugging Face hay más cupo (lo decide Leandro).
2. **mflux local** (`generar_ia.py --motor mflux`): FLUX schnell en la Mac, ~10 GB de descarga: pedir el OK de Leandro.
   De a una, contando el tope de 2 modelos pesados a la vez.
3. **Higgsfield**: cotizar antes y con el OK de Leandro.
- **No:** Pollinations (modelo "sana", marca de agua, ignora el estilo: salió anime). AI Horde y otros Spaces: el
  guardián frena la subida de datos.

## Después de generar
`procesar_ia.py` -> mirar `control/<VERSION>/imagenes_hoja.jpg` (con su frase) y `imagenes_ia/hoja_semillas.jpg`
(elegir semilla). Cambiar `semilla` / `recorte` en `plan.IMAGENES` y volver a correr.
