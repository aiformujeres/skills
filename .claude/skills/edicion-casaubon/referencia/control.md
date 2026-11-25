# La tarjeta de control (`scripts/control.py`)

Mide el plan y el render contra los números de los 4 reels de Manuel ANTES de mostrárselo a Leandro. Junta en un solo
script los chequeos que en las pruebas Barsol y John se hicieron recién después de que él marcara el problema (memorias
`copiar-estilo-medir-antes-de-mostrar`, `fluidez-no-es-densidad`, `copiar-estilo-no-repetir-recursos`,
`texto-a-destiempo-verificar-tiempos`, `rojo-sobre-rojo-medir-contraste`, `zonas-seguras-meta-reels`).

`$PY $S/control.py "$T"/casaubon` mide el plan; con el video (`$PY $S/control.py "$T"/casaubon salida/<video>.mp4`,
lo corre `render.sh`) suma lo que se ve y se oye. Deja `CONTROL.md`. **Todo en verde antes de mostrar**; si algo queda en
rojo a propósito, decirlo en una línea.

Variables: `S=~/.claude/skills/edicion-casaubon/scripts; PY=~/.local/share/demucs-venv/bin/python`.

| Chequeo | Manuel (medido) | Aceptado (sin tolerancias escondidas) | Si falla |
|---|---|---|---|
| % cámara | 27-50 | 27-54 (el 06 aprobado: 51) | pasar tramos de cámara a color o palabra |
| % color con tarjeta | 18-32 | 18-32 | más o menos datos mostrados en tarjeta |
| % palabra sola | 4-10 | 4-12 (06: 11) | juntar o sacar un par |
| % lista | 0-11 | 0-11 | |
| % b-roll | 7-27 | 3-31 (06: 3) | |
| % hook partido | 4-5 | 4-9 (06: 7, anuncio corto) | acortar el hook |
| Cambios de pantalla por minuto | 14,8-18,6 | 13,3-20,1 | juntar o partir pantallas |
| Cámara más larga | 6-11,5 s | ≤ 11,8 s | cortarla con una palabra sola o una tarjeta |
| Destellos por minuto | 6-12,5 | 6-12,5 | los pone `finalizar` |
| Misma pantalla gráfica dos veces seguidas | 0 | 0 (el par de palabras solas no cuenta) | alternar |
| Texto fuera de la zona segura | | 0 | bajar `px` o partir la línea |
| Texto antes de que lo diga | nunca | 0. Mide contra el ancla, contra el motor de Heras (más de 0,15 s antes) y contra los cortes de toma (entra antes del corte y el motor la oye después); las corregidas a mano cuentan como verificadas | mirar la energía y anotar en `palabras_ajustes.json` |
| Texto más de 0,45 s tarde (sin contar conectores) | +0,05-0,21 s | 0 | anclar la línea a su primera palabra |
| Línea visible menos de 0,4 s | | 0 | juntar bloques |
| Líneas de un mismo bloque a menos de 0,15 s | cada línea con su palabra | 0-2 | juntar en una línea |
| Tarjeta o ítem de lista de menos de 0,3 s | | 0 (memoria texto-a-destiempo: "se lee como muy rápido") | alargar o sacar |
| Letra chica / grande (mediana) | 55-80 / ~101-105 px | 55-80 / 96-110 (por el rol pedido, no por el tamaño final) | volver a los valores de `casaubon.py` |
| Letra grande mínima | | ≥ 96 px | partir la línea que se achicó |
| Efectos | casi ninguno | ≤ 12, ninguno más de 3 veces, nunca dos iguales seguidos | sacar o rotar |
| Texto sobre la cara | nunca | 0 | mirar `encuadre.json`: la barbilla en ≤ 1040 |
| Contraste (luminancia real, con todo el texto adentro y lejos del destello) | | ningún bloque < 3:1 | fondo más oscuro/claro o `chs()` |
| Silencio en las uniones entre tomas (mediana / máximo) | Manuel deja más aire; el 06 aprobado: 0,12 / 0,31 s | ≤ 0,16 / ≤ 0,32 s (uno de hasta 0,42 antes de un remate) | `UNIONES_PAREJAS = True` en el spec de Heras y volver a cortar |
| Pausas de 350-600 ms por minuto | Manuel ~3,9; 06 aprobado 0 | ≤ 1 | idem |
| Cortes de toma (con video; `~/Claude-bases/kit-cortes/chequear_cortes.py` con piezas, voz, texto y fuente; deja `casaubon/cortes/`) | | 0 ❌ (regla 08/10/26: "si queda mal, no lo pongas"); cada 🟡 escuchado; hojas de pares miradas siempre | mover el borde al silencio real, otra toma o sacar esa parte (SKILL.md, "Cortes"); sin esto `render.sh` sale con error |
| Tema de música (ya con el plan) | | del catálogo libre (`~/Claude-bases/musica-sin-copyright`), uno, no usado en otro video | otro tema con `musica.py elegir`; sin esto `render.sh` no lo registra y sale con error |
| Música bajo la voz mientras habla (ya con el plan, sin video; BS.1770, ventanas de 400 ms) | 7,7-14,8 LU | 14-18 LU, objetivo 15,5; peor 10 % ≥ 10 LU (06 aprobado: 15,0 / 10,9) | cambiar `MUSICA_EXTRA_DB` lo que dice la nota y rehacer solo el audio |
| Hook sin música | 3 de 4 | entra a los 1,5 s o después | idem |
| Volumen final | ~-15 LUFS | -14 LUFS | lo deja `mezcla.py` |

Lo que el control NO ve y hay que mirar en la hoja de pares: si el tamaño y la escala se parecen a Manuel (cara,
tarjetas, letra), si una tarjeta tapa algo importante de la foto, si el destello tiene la fuerza del suyo.
