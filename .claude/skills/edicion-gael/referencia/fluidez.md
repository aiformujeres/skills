# Fluidez: de "super acelerado" a "perfecto"

## Qué pasó
v4 (las 14 escenas armadas en paralelo, con corte seco y barrido de 5+5 cuadros) recibió este veredicto: "está
buenísimo pero parece todo super acelerado más que algo fluido".

Medido contra Gael con `scripts/medir/ritmo.py`, el movimiento mediano era igual. Lo que sobraba eran **picos**: cortes,
destellos, sacudones y llegadas con rebote. Cada pico es un "golpe" que el ojo cuenta.

| Medida | Gael | v4 | v5 "perfecto" |
|---|---|---|---|
| Picos de actividad por s | 0,40 | 1,45 | 1,20 |
| Sacudida p90 (cambio brusco de movimiento) | 0,65 | 1,82 | 1,97 |
| Voz (palabras por s) | 2,58 | 3,57 | 3,57 |
| Sonidos | (no medido) | 239 (4,8/s) | 146 (2,9/s) |

v5 sigue lejos de Gael en números, pero Leandro lo aprobó. Lo que queda es estructural: 14 mundos en 50 s y una voz un
38 % más rápida, que no se tocan. **No perseguir los números de Gael**: sirven para ver hacia dónde mover, no como meta.

## Qué cambió de v4 a v5 (todo ya está en la skill)
| Dónde | v4 | v5 |
|---|---|---|
| Paso entre escenas | Corte seco con barrido de 5+5 cuadros (`Gael06v4`) | `VideoEntero.tsx`: las dos escenas juntas, paneo seno de 16 cuadros (laterales) o 20 (verticales), zoom x4 de 16 cuadros para adentro/afuera, costura de 70 px, una sola viñeta |
| Viajes de cámara (`eViaje`, sis.ts) | Potencia 3,5 | 2,2: arranca y frena más suave |
| Llegadas (`res`, kit3d) | Resorte con rebote de ≈12 % | Curva cúbica sin rebote |
| Sacudón | Amplitud completa | 25 %, más lento |
| Destellos (`pulso`) | Lo que pedía cada escena | Suben 2,2 veces y bajan 1,5 veces más lento |
| Doble imagen | Desde 50 px por cuadro, de golpe | Aparece de a poco entre 80 y 200 px por cuadro, opacidad 0,22 |
| Escena entera | Quieta entre golpes | Empuje lento y constante del 4 % (`DERIVA`) |
| Entrada/salida en `E<n>solo` | 5 cuadros | 9 cuadros (`TRANS`) |
| Sonidos | 239 | 146 (`ralear_sonidos.py`, separación de 0,28 s; se quedan todos los viajes y golpes) |

## Reglas que salen de acá
- Un solo golpe fuerte por escena. Nada de destellos de 2-3 cuadros ni sacudones encadenados.
- Las llegadas, sin rebote.
- Ningún corte seco en el video entero: siempre `VideoEntero`.
- El sonido raleado antes de mezclar. Un sonido por acción, pero no por cada micro-acción.
- Después de cada render del video entero, correr `picos.py`:
  - `ritmo.py` da el total.
  - `picos.py` da los picos por escena, clasificados como corte, destello o movimiento.
  - La escena con más picos por segundo es la que hay que suavizar.
- Ojo con la métrica: el "cortes por s" de `ritmo.py` cuenta los paneos rápidos como cortes. En un video con
  `VideoEntero`, mirar picos y sacudida, no cortes.
- Comparar mirando, en `cortes.py` (hoja de cuadros alrededor de cada paso), además de los números.
