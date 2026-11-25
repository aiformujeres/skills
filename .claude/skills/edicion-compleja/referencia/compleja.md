# Nivel compleja (Tengo un Plan): medidas, recursos y por qué va acá

Pedido: Black, grupo EDICION IA, 19/10/26 ("copiar el estilo de Tengo un Plan"). Referencias compleja: DenwXVMNM4C,
DehhpEAgrh0, DeZpFwXRryH. Videos, medidas (`_analisis/numeros.txt`) y hojas en
`~/Claude-bases/2026-10-19 analisis edicion Tengo un Plan compleja/`.

## Por qué los scripts siguen en edicion-simple
Mismo creador, mismo subtítulo, marca, cámara, corte y mezcla que el nivel Simple, ya aprobado. Lo que cambia es la
capa de arriba (b-roll, tarjetas, quemados, palabras). `compleja2.py` importa `simple.py` sin tocarlo. La skill se
separó el 20/10/26 para que el equipo la pida por su nombre; el código quedó en un solo lugar.

## Medidas (mediana de las 3 referencias) contra Simple
| Medida | Compleja | Simple |
|---|---|---|
| Duración | 144 s | 50-60 s |
| Cortes por minuto | 46 | 6-8 |
| Tramo más largo sin corte | 1,1 s | 8-11 s |
| Plano más largo | 5,3 s | |
| Cara (% alto) / cuadros con cara | 23 % / 58 % | |
| Subtítulo | 45 px | igual |
| Letra más grande | 427 px | |
| SFX por minuto (en cortes) | 43 (12) | casi 0 |
| Música bajo la voz | 11 LU | 17 LU |
| Mezcla | -14,2 LUFS | -14 |
| Final | negro | placa |

## Recursos (qué copia compleja.py)
- **b-roll a pantalla completa** (~30 % del tiempo): corte seco, subtítulo en negrita más grande, líneas de tele vieja.
- **Tarjeta** sobre negro, redondeada con bordes suaves (900x~500, centro y 955), subtítulo abajo (y 1290). Entra con un
  destello de luz naranja/blanca (~6 cuadros). Variante película en blanco y negro con perforaciones.
- **Pantalla de texto**: fondo del plano desenfocado y oscuro, trazo de marcador del color del clip con brillo que
  apunta a la negrita, frase chica arriba y palabra gigante en itálica negra que entra de costado (Denw 15,9).
- **Fondo**: la persona recortada (Vision) sobre un b-roll.
- **Punch-ins** del podcast (1,0 / 1,3 / 1,62) cada línea, no más seguido que 1,6 s.
- **Destellos naranjas** en cortes; whoosh en cada entrada, pop en la palabra gigante.
- Sin título de hook (arranca con imagen fuerte). Final oscuro con la marca.

## Decisiones distintas de la referencia (y por qué)
- Música a 14,5 LU bajo la voz (no 11): preferencia de Leandro 12-16 y musica.py pide 14-18; los SFX suman.
- Final no negro puro: último cuadro desenfocado y oscuro con la marca (preferencia brillo_final ≥ 0,05: el loop de
  Reels parpadea).
- b-roll de Mixkit (gratis, sin cuenta), elegido por título con `broll.py`; ninguno se repite (usadas).

## compleja2 ("cine"), lo que corrigió cada vuelta (19/10/26, clip 08 de Manu)
- **v1 (compleja.py) 1/10 de Leandro**: cuarto blanco y plano, stock ajeno, trazo rojo y cursiva que no son del canal.
- **v2 juez 6,5**: color de cine low-key (cine.py), b-roll real de Manu, recorte sobre fondos dibujados, Super 8,
  tarjeta 3D, duotono, quemados. Faltaba: tramos quietos de 5-7 s (movimiento 0,58 contra 1,2; plano más largo
  12 s contra 4,5-7), títulos gigantes (NOVIEMBRE, 2022/2023) y tarjeta de app que no son del canal, recuadros
  limpios sin aire de archivo, quemados que tapaban todo, piel oscura y final casi negro.
- **v3**: b-roll o recuadro cada ~3 s de persona hablando; palabra clave en negrita mediana (124 px) SOBRE el b-roll
  (`"texto"`); recuadro `tv` redondeado con líneas, viñeta, corrimiento de color y grano (también dentro del Super 8);
  recorte sobre rojo plano con la palabra detrás (`tema: color`); palabra sin subrayado y a 200 px; quemados de 0,35 s
  que tapan un costado (`lado`); piel +15 % (ventana 0,42, ganancia 2,0); empuje 8 % podcast y 16 % b-roll; final
  sobre b-roll y cola al 80 % (no negro).
- Los niveles de zoom van relativos al plano medio de `camino` (si no, se apilan y cortan la cara) y se anclan a la
  cabeza con una máscara de Vision por tramo (`anclas2.json`).
- El balance a neutro (`cine.vf(neutro=True)`) es solo para la pared amarilla del podcast: en b-roll da cian.

### v4 (19/10/26, juez de la v3: 6,5 otra vez)
- El juez la vio oscura: la cara estaba bien, pero el cuadro entero daba 0,14-0,19 y las esquinas 0,06-0,09, contra 0,29-0,40 y 0,2-0,4 del original. Medir cuadro y esquinas, no solo la cara. gpod: ventana 0,78, ganancia 1,9, viñeta 0,2, pared 0,35.
- Palabras clave en minúscula y medianas (104 px), con `"subrayado": true` (amarillo que crece) y sin subtítulo mientras están (broll y fondo con `texto`).
- B-roll con `tv(..., 0,45)` por defecto (`"limpio": true` lo saca); cada imagen entra con 4 cuadros de desenfoque (`"seco": true` lo saca).
- EMPUJE_POD 0,12; cola nítida al 70 %; un quemado a un costado en cada corte seco de b-roll.

### v5 y v6 (20/10/26, clips 16 y 09, correcciones de Leandro)
- v5: encuadre desde la cara (plano medio con aire, cerrados cortos); persona recortada entera; música oscura con pulso
  (115-150 BPM, agudos -6 dB) a 14,5 LU; un clic cada 2 entradas; `--remezclar`.
- v6: afuera el recorte sobre color plano y el duotono; el rojo pasa a quemados a pantalla completa en el corte al
  b-roll; el texto sobre b-roll baja si pisa una cara (Haar, local); bordes con `"salida"`/`"entrada"` manuales cuando
  el verificador corta una palabra; transcripción corregida en copia para sacar muletillas pegadas.
