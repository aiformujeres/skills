# Muestra aprobada (base de la skill)

Carpeta: `/Users/lean/Claude-bases/2026-10-03 edicion YouTube horizontal - prueba/` (abajo "P").

## Archivos
- Video: `P/salida/muestra-final.mp4` (1920 x 1080, 30 fps, 75,1 s).
- Versión liviana para mandar: `P/salida/muestra-final (liviana).mp4` (1280 x 720).
- Hoja de cuadros: `referencia/hoja-muestra-aprobada.jpg` (copia de `P/salida/hoja-muestra.jpg`).
- El plan en el formato de la skill: `estilos/pizarra/plan_ejemplo.json`.
- Reglas que se sacaron de ahí: `P/patron.md` (pasadas a `estilos/pizarra/estilo.md`).
- Para verla: `open -a "QuickTime Player" "/Users/lean/Claude-bases/2026-10-03 edicion YouTube horizontal - prueba/salida/muestra-final.mp4"`

## Crudo
Andre Guevara, interés compuesto (`P/crudo/crudo.mp4`). Tramo 58,8 a 143,1 s del crudo ("¿y qué es el interés
compuesto?" hasta "el interés sobre los 11,000"). Salen 75 s.

Para que entrara en 75 s se sacaron 3 frases enteras ("Porque en este caso...", "Es un plazo corto.", "Entonces,
tenemos los 5 años."). Eso es de la muestra, no del estilo: en un video de verdad no se sacan frases para acortar.

## Escenas (segundos de salida)
1. 0 a 3,6: pantalla completa, la pregunta, empuje lento.
2. 3,6 a 27,8: pizarra con flujo (invertir, rendimiento, reinvertir; llave "capital + rendimiento"; vuelta "y vuelve
   a generar intereses") y remate "= intereses sobre los intereses previos".
3. 27,8 a 40,8: pantalla completa con 3 laterales (10,000 pesos / 5 años / 10%).
4. 40,8 al final: pizarra con barras; los laterales suben a la fila de arriba. Año 1: 10,000 + 1,000 = 11,000.
   Año 2: 11,000 + 1,100, llave "10% sobre 11,000".

## Veredicto de Leandro (2026-10-03)
"Me gustó, como base, para saber que ya podemos editar YouTube e ir mejorando y tener distintos tipos de ediciones."

Es la base, no el techo: lo que se arregla en la skill tiene que quedar igual o mejor que esto.

## Lo flojo y cómo quedó en la skill
| en la muestra | en la skill |
|---|---|
| El remate de la pizarra 1 se iba enseguida (v1). | v2: la pizarra dura 0,65 s más y el remate queda quieto 1,7 s. armar.py avisa si queda menos de 1,5 s (`extra_s`). |
| Cámara muy cerca: en el marco, primer plano cerrado y el pelo tocando el borde de arriba. | La escala del marco se elige por plano para dejar aire arriba (`aire_arriba_marco`, `cara_max_en_marco`); arriba se rellena con el fondo del crudo. |
| Solo 2 plantillas (flujo y barras), armadas para este video. | 7 gráficos + laterales que se eligen en `plan.json` sin tocar código (`graficos.md`). |
| Fichas y leyenda con posiciones x fijas, que solo servían para estos textos. | Todo se mide con el texto real y las fuentes; armar.py avisa si algo no entra ni al mínimo. |
| En barras, la píldora de la llave tapaba la barra vecina. | Va del lado sin barra; si los dos lados están ocupados, armar.py avisa. |
| Groq bloqueado por límite de gasto: la transcripción se hizo a mano con whisper local. | `transcribir.py` prueba Groq y cae solo a mlx-whisper local. |
| Los saltos del creador se detectaban aparte y se pegaban a mano en el plan. | `cortar.py` los detecta solo (`"saltos_crudo": "auto"`). |
| Piezas de corte escritas a mano. | Se arman solas con `tramo` + `sacar`; `tmp/piezas.json` queda para retocar si hace falta. |
| Sin chequeo de tiempos. | armar.py avisa: pizarra de menos de 4 s, completa de menos de 2 s entre pizarras, pizarra vacía, elementos pegados a la salida. |
| Sin capítulos. | `salida/capitulos.txt` para la descripción de YouTube. |

## Todavía no está
- Subtítulos quemados (solo SRT).
- Movimiento con perspectiva (la referencia lo pide; acá todo es plano).
- Línea de tiempo y captura de pantalla con zoom como gráficos.
