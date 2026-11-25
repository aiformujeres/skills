# Charla con infografías (Nico Fernández Miranda): lo medido y en qué se aparta de la base

Sale de `analizar-edicion` (`~/Claude-bases/2026-10-19 analisis edicion formatos IG Manu/`, video de referencia
`_analisis/por_video/20261009_DeSdKYFJ7rN.md`). Una fila por número; "base" = valor de `estilo.json` sin tocar.
Prueba contra la que se midió: Manu en la UTN, "dieta de palabras" (19/10/26), `control/comparar.jpg` de esa carpeta.

## Qué lo hace reconocible (3 líneas)
- La charla se corta a un "mundo azul" (#000719 a #03236E con luces que se mueven) que entra desde negro con blur, y ahí
  se dibuja lo que dice: paper 3D, grillas, barras con contador, píldoras naranjas.
- La palabra clave reemplaza al subtítulo: serif cursiva chica arriba + sans negra gigante, ocasional (3-4 por video), casi
  siempre blanca; naranja solo en negaciones.
- Todo entra con blur + fundido + empuje ease-out en 6-12 cuadros, sin rebote; impacto grave suave en cada corte a mundo.

## Recursos firma (los que están en la mayoría de sus videos)
| Recurso | En cuántos videos | Cada cuánto | Cómo entra y sale | Componente en Estilo.tsx |
|---|---|---|---|---|
| Mundo azul con infografía | 1 de 1 medido | 4,0/min, 32 % del tiempo | desde casi negro, blur + fundido 6-12 cuadros; sale en 3-6 cuadros o al corte | Mundo |
| Paper 3D con resaltado | 1 de 1 | al nombrar un estudio | 12 cuadros desde arriba a la derecha, inclinado en perspectiva (rotateX 11->6, rotateY -24->-13, perspectiva 1250), crece ~10-18 %, cabecera tipo revista | Papel |
| Contador con barra | 1 de 1 | al dar un resultado | 30 cuadros ease-out | Contador |
| Énfasis serif + sans gigante | 1 de 1 | 3-4 por video | blur + fundido 4 cuadros | Enfasis |
| Jerarquía / secuencia | prueba UTN | al ordenar ideas | tarjetas sueltas entran con el corte, suben a escalones y se unen con flechas que se dibujan | Hilo |
| Píldoras apiladas | 1 de 1 | al enumerar | de a una con su palabra | Pildoras |
| Inserto de la anécdota | 1 de 1 | 2-3 por video | corte | Inserto |

## Números contra la base
| Medida | Referencia (DeSdKYFJ7rN) | Base | Prueba UTN (19/10/26) | Se usa | Por qué |
|---|---|---|---|---|---|
| Cortes de cámara por minuto | 21,8 (29 planos + 9 saltos) | - | 25,6 | ~22-26 | dos tamaños de plano alternados; el crudo de Manu es una sola cámara |
| Plano mediano / más largo | 2,8 s / 10 s (CU del cierre) | - | 2,35 s / 4,2 s | parte tramos > 4,2 s | sin segunda cámara, un plano largo de recorte cansa |
| Unión mediana | no recorta pausas (15,3 s de silencio) | 0,12 s | 0,15 s | la de la base | la base recorta pausas; la ref no (regla de Leandro manda) |
| Cara (alto) | CU 24-28 %, WS 8-9 % (2 cámaras) | 0,25 / 0,30 | CU 8,6 %, WS 5,7 % | lo que da el crudo | techo x3,0 del crudo 1080p: más zoom queda blando |
| Música bajo la voz | 19,4 LU | 15,5 LU | 14,6 LU | 15,5 LU | la base manda; la ref casi no se oye |
| Subtítulo | Montserrat SemiBold 46-48 px, centro y 1320 (fuera de zona), frase entera en blanco | Poppins 700 58 px | Montserrat 700 54 px, y 1160 | Montserrat 54 px dentro de zona; palabras que vienen al 60 % con borde oscuro + halo | la letra del creador adentro de la zona; al 30 % no se leía sobre pared blanca (juez 19/10/26) |
| Énfasis por minuto | 6,9 (12 en 104 s) | - | 2,8 (4 en 84 s; la 1ª versión tenía 11) | 3-4 por video | con 11 el juez lo vio gastado; en la ref se siente ocasional y blanco |
| Infografías | 7 = 31,9 % del tiempo, 4,0/min | - | 6 = 35 %, 4,3/min | 30-35 % | |
| Efectos por minuto | ~4,0 (impactos graves + 2 golpes) | - | 4,3 (6) | 4-5, rotando 3 sonidos | |
| Color de cámara (pared, Lab) | a* +7, b* +17, Y p98 200-207, p2 25-38 (luz de escenario) | sin tocar | crudo a* -6,5, b* +3, p98 232, p2 19 -> grado a* -1, b* +7, p98 215, p2 8, cara L igual | `camara.color` de estilo.json (en camara.py), SIN viñeta | sacar el verde y bajar blancos sin oscurecer la cara; la viñeta la descartó Leandro (control.md §10) |
| Títulos de infografía | Montserrat Black 44-46 px, tarjetas chicas y densas | - | 76-92 px, tarjetas grandes | grandes | en el celular se leen mejor; la ref es más "fina" (anotado como diferencia) |

## Diferencias que se ven (control/comparar.jpg)
- Las infografías de la ref son más chicas y densas (íconos, texto real del paper, números en tarjetas); las nuestras
  son más grandes y vacías (líneas grises de relleno, casilleros sin texto hasta que lo dice).
- La ref tiene dos cámaras con luz cálida de escenario; el crudo de Manu es un aula blanca con una cámara: se le saca el
  verde y se bajan los blancos (grado de camara.py), pero sigue más claro y neutro que el escenario.
- Paneles: título y primer elemento entran con el corte a azul; los casilleros todavía no dichos muestran rayas, nunca vacíos.
- La ref pone el inserto a pantalla completa; acá va 16:9 con borde blanco sobre su propio fondo desenfocado.
