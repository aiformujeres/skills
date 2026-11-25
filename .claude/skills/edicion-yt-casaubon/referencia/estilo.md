# Manuel Casaubon: lo medido y en qué se aparta de la base

Sale de `analizar-edicion` (`~/Claude-bases/2026-10-19 analisis edicion formatos YouTube Manu/casaubon/`: `ANALISIS.md`,
`spec.json`, `hoja_resumen.jpg`). 6 videos del canal @manuelcasaubon. "Base" = valor de la plantilla 16:9 sin tocar.

## Qué lo hace reconocible (3 líneas)
- Subtítulo blanco en 2 pesos (fina chica arriba, negrita grande abajo) que entra palabra por palabra con desenfoque
  y cambia de lugar alrededor de la cara; no está siempre.
- Tarjetas lisas a pantalla entera, oscura #2A2524 y crema #E4CCB9, con 3 letras (fina, negrita MAYÚS, serif itálica).
- La cámara nunca queda quieta (zoom digital 1,0-1,2 con curva suave) y se oscurece al 45 % para una frase en MAYÚS.

## Recursos firma (los que están en la mayoría de sus videos)
| Recurso | En cuántos videos | Cada cuánto | Cómo entra y sale | Componente en Estilo.tsx |
|---|---|---|---|---|
| Subtítulo 2 pesos | 6 de 6 | por tramos (20-60 s sin nada) | palabra a palabra, fundido + desenfoque 0,25 s, halo | `Subtitulo` (datos `subs`) |
| Tarjeta lisa oscura/crema | 6 de 6 | 1,9 por min, 2,1 s | corte seco o destello; línea a línea; empuje 1,00-1,03 | `Tarjeta` (`tarjeta`) |
| Zoom continuo | 4 de 5 medidos | casi siempre | curva 1-1,2 (vuelta 3,2 s) o empuje 1,5-1,9 %/s | `escala` (datos `zoom`) |
| Título 3D detrás de la cabeza | 5 de 6 | 1 en el hook, 2,3 s | palabras con desenfoque; la persona encima | `Titulo3d` + `Persona` (`titulo3d`) |
| Cámara oscura + MAYÚS | 4 de 6 | 1,25 por min, 1,3 s | brillo 45 % + desenfoque 6 px en 0,2 s | `Oscura` + `oscuridad` (`oscura`) |
| Destello naranja a blanco | 4 de 6 | 1-2 en una muestra | 0,5 s centrado en el cambio de plano | `Destello` (`destello`) |

No armados todavía (salen en menos videos o necesitan material): tarjetas con recuadro (captura flotante, radio
grande), b-roll propio con subtítulo, punch-in en blanco y negro (0408), resaltador amarillo #F8F890, pastilla
"Seguir" de Instagram al cierre.

## Números contra la base
| Medida | Manuel Casaubon | Base | Se usa | Por qué |
|---|---|---|---|---|
| Cortes por minuto (kit, con tarjetas) | 20,6 (15-29) | - | lo que dé el corte | cuenta jump cuts y tarjetas |
| Cortes cámara a cámara por min | 3,6 (0,75-6,5) | - | lo que dé el corte | |
| Plano más largo | 25 s mediana | - | sin tope: lo mueve el zoom | |
| Unión / pausa máxima | 0,5 s, 230 palabras por min | 0,12 s / 0,5 | pausa_max 0,5, respiro 0,3 | igual que la base |
| Cara (alto) | 31 % (21-52), centrada | la del crudo | la del crudo | plano medio corto fijo |
| Música bajo la voz | 14,55 LU (8-19,4), pad 86 BPM | 15,5 LU | 14,5 LU | medido |
| Subtítulo | fina 95 / negrita 115-140 px, lugar libre | Poppins 54 px abajo | Inter 300 92 / 800 136 px | medido |
| Zoom | 1,0-1,2 continuo, curva o empuje | punch 1,08 en cortes | curva/empuje/punch por tramo | medido por el fondo |
| Efectos por minuto | casi ninguno confirmado | - | whoosh suave en los destellos | el kit sobrecuenta |
| Look | cálido ámbar, sin grano, SDR | - | el del crudo | es de rodaje |
