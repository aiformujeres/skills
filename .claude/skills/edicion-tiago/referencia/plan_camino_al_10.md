# Plan v2: del 1 al 10 (06 del cliente en estilo Tiago Lemos)

Sale de: veredicto de Leandro (03/10, "un 1"), comparación cuadro por cuadro contra los 10 anuncios
(`v1_comparacion/a.md`: 02-06 y 05b; `b.md`: 07-10 y 01) y `RECETAS_nivel10.md` (curso de Tiago + edicion-heras +
MotionDeen).

## Nota de la v1 por área (contra Tiago, de 1 a 10)

| área | grupo a | grupo b | qué la baja |
|---|---|---|---|
| look | 2 | 2 | el cliente encajonada en una tarjeta plana el 36 % del tiempo desde el cuadro 0; contraste 40 contra 61; sin luz de recorte ni viñeta |
| títulos | 3 | 3 | chicos, planos, sin degradé ni brillo; aparecen en 1 cuadro; los gigantes detrás quedan mordidos por el pelo ("ES...BES") |
| placas / interfaz | 2 | 2 | placa plana, de frente, mitad vacía; la de Tiago es una ventana inclinada con más de 10 cosas que se mueven |
| 3D | 1 | 0 | no hay nada en 3D |
| animación | 2 | 2 | sin máscara, sin desenfoque de movimiento, sin escalonado, sin empujón de cámara junto al título |
| transiciones | 2 | 2 | corte seco a la placa y fundido cruzado al salir (dos caras superpuestas); Tiago achica y agranda con giro 3D |
| subtítulos | 6 | 6 | lo más cerca: falta pulir |
| sonido | 3 | 4 | 26 efectos sin cambio de imagen al lado; Tiago: una nota por cada cosa que entra |
| cierre / CTA | 1 | 1 | sin logo, sin píldora, sin placa final |
| ritmo | 4 | 3 | huecos de más de 3 s sin nada nuevo |

## Mis errores (los de método, no solo los del video)
1. **No usé el curso de Tiago**, que estaba comprado y bajado (`~/Claude-bases/2026-10-03 curso Maquina de Edicion IA/`):
   enseña la maqueta 3D, el lettering en capas y el motion explicativo, y su orden de trabajo (prueba técnica de 5 s →
   muestra de 15 s del tramo más difícil → video entero).
2. **No usé lo que ya teníamos:** animaciones premium de edicion-heras ("me encantó"), escena en capas con máscaras de
   Vision (B2 aprobada), objetos 3D por código de MotionDeen.
3. **Construí desde medidas, no desde cómo se ve.** Los validadores achicaron y sacaron títulos (2 textos a la vez contra
   2,8 a 6,4 de Tiago) y no los reemplacé por nada del mismo nivel.
4. **Armé los 50 s de una vez** con componentes genéricos de la plantilla, en vez de probar primero lo difícil.
5. **Tardé:** 5 agentes en cadena cortados por contexto, para un resultado de 1.

## Qué es un 10 en cada área (lo que se mide antes de mostrar)
- **Look:** el cliente a pantalla completa mientras habla; contraste 55-65; negros profundos; luz de recorte violeta y magenta;
  viñeta.
- **Títulos:** 2 líneas (blanco + violeta con degradé y brillo) con rótulo mono espaciado, pegados al pelo, 45-56 % del
  ancho; gigantes condensados detrás de la cabeza al 60-97 % del ancho con el cliente recortada encima; entran con máscara en
  4 cuadros + empujón de cámara +4 % + golpe de sonido; salen con desenfoque tapando el corte.
- **Placa:** "panel de la agencia" al 90 % del cuadro, inclinado en perspectiva, con vista previa de un anuncio en vivo,
  pedido que se tipea, tildes en la palabra, línea de tiempo con 4 pistas que se llenan, barra de "listo".
- **3D:** al menos una escena: láminas de vidrio que separan las capas o tarjeta con grosor que gira 360° con el logo en
  el dorso; íconos de vidrio violeta, uno por palabra en la enumeración, con pop de 4-5 cuadros.
- **Maquetas que actúan cada frase** (05b): calendario que se llena en AGENDA, "200 MIL" que cuenta, 10 tarjetas de
  negocios, anuncio de Meta que se publica.
- **Transiciones:** cuadro que se achica y agranda con giro 3D y desenfoque de movimiento; zoom de golpe que salta en 1
  cuadro y se queda.
- **Cierre:** logo de la agencia arriba de la cabeza, píldora violeta con halo, placa final de 1,2 s con su imagen
  desenfocada + logo + boom grave.
- **Ritmo y sonido:** algo nuevo cada 0,9 s; una nota tonal por cada cosa que entra; nada sin evento.

## Orden (el de Tiago)
1. **Prueba técnica de 5 s** (en marcha): el cliente a pantalla completa con look nuevo + título gigante detrás de la cabeza +
   un 3D en CSS que actúa + desenfoque de movimiento. Nota propia ≥ 8 o no se muestra.
2. **Muestra de 15 s del tramo más difícil** (la placa del panel de la agencia con las 4 tareas): Leandro la ve.
3. **Video entero**, por tramos; nota propia por área ≥ 8 antes de mostrar.

## Lo que necesitamos del cliente (sin esto, el cierre y la placa quedan en 7 como mucho)
- Logo de la agencia (PNG o SVG).
- 2 o 3 anuncios de clientes que hayan hecho (para la vista previa en vivo y las tarjetas a los costados).
- Una captura de resultados de Meta Ads (sin datos de clientes a la vista).

## OK pendientes de Leandro
(Decidido sin OK, porque es técnico: las entradas y salidas llevan desenfoque como las de Tiago, aunque el kit
decía "solo transform y opacidad".)
- Instalar `@remotion/three`, `three`, `@react-three/fiber` (gratis) para 3D con luz real. Sin eso, el 3D va en CSS.

## Autocrítica del plan (03/10, antes de ejecutar) y cómo queda corregido
1. **Era una lista de recursos, no una edición.** Tiago no pega efectos: cada gráfico explica la frase que se dice
   (curso, clase 7: "los gráficos deben explicar el contenido, no te limites a poner palabras grandes"). Faltaba el
   **guion visual frase por frase** de los 50 s (qué aparece, qué hace, con qué sonido, en qué cuadro), con algo nuevo
   cada ~0,9 s. Corregido: paso 0 = guion visual antes de construir nada.
2. **La nota propia no sirve si la pongo yo.** A la v1 la di por buena. Corregido: cada muestra la juzga un agente
   aparte, con pares lado a lado contra Tiago y la tabla "qué es un 10" de arriba; si un área queda bajo 8, no se
   muestra.
3. **Los validadores mandaban sobre el estilo.** Fue lo que achicó y sacó títulos. Corregido: solo frenan lo que es
   preferencia de Leandro (zona segura, subtítulo ≥ 40 px, boca y ojos sin tapar, música 12-16 LU, -14 LUFS). Si otra
   regla del kit choca con lo que hace Tiago, gana Tiago, y nunca se saca un recurso sin poner otro del mismo nivel.
4. **Dependía de material que no tenemos.** No se espera: (a) logo: wordmark de la agencia en 3D hasta que llegue el
   ventanas y tarjetas; (c) resultados: solo los números que dice el cliente (más de 50 negocios, 200 mil al mes, 10 negocios,
   14 días). Nada de paneles de Meta con números inventados (el curso también lo prohíbe).
5. **"Panel de la agencia" era vago.** Tiago muestra su producto. Lo del cliente es un servicio: el panel muestra las 4 tareas
   haciéndose solas (guion que se escribe, línea de tiempo que se edita, campaña que se configura, estrategia que se
   arma), cada una con su tilde en la palabra.
6. **El look no estaba probado en este crudo.** Contraste 55-65 en un set oscuro puede quemar la piel o aplastar los
   negros. Se prueba primero en la técnica de 5 s con pares contra Tiago.
7. **Sin tiempos.** Los agentes se cortaban por contexto y todo iba en cadena. Corregido: tramos chicos (≤ 12 s) en
   paralelo (3 agentes como mucho), cada uno con su composición, y un ensamble al final.
8. **3D solo en CSS se queda corto en volumen y luz.** Con el OK de instalar: un objeto héroe en three (logo o
   láminas de vidrio con luz real) y el resto en CSS 3D.

## Orden corregido
0. Guion visual frase por frase (50 s) con recurso, cuadro, sonido y "en N de 9" de Tiago.
1. Técnica de 5 s (en marcha) + instalar three apenas termine el render.
2. Tramos en paralelo: gancho 0-12 s · placa del panel 12-21 s · prueba social 21-35 s · oferta y cierre 35-50 s.
3. Crítico aparte por tramo (pares contra Tiago, ≥ 8 en cada área).
4. Ensamble, chequeo, tarjeta, y recién ahí a Leandro.

## Veredicto del avance (03/10 22:30): 6. "La piel y la iluminación no se ven naturales"
Sube de 1 a 6 por los gráficos (panel que actúa, gigante, tarjeta 3D). Lo que baja es el look.

**Por qué no se ve natural (errores míos):**
1. Hice un color propio (curva fuerte, pared teñida, piel corrida) en vez de usar el color del cliente ya aprobado
   (`base 24 cps/color/base.cube`, manda sobre cualquier chat). Ya existía; no lo usé.
2. Pinté una luz de borde magenta y violeta sobre el cliente y pegué un bokeh detrás: luces que no existen en el cuarto.
3. Plano abierto: el cliente recortada y achicada sobre un cuarto rellenado (47 % inventado) que se mueve distinto que ella.

**Camino de 6 a 10:**
1. Look natural (en curso): base.cube + `look_tiago.cube` (hecho con el mismo sistema: piel 23°, sat 0,38, negros
   como Tiago); el cuarto real se mueve con el cliente; el recorte solo para poner algo detrás del pelo, alineado al píxel;
   sin bokeh, sin luz pintada, sin grano. Pares de la cara contra Tiago antes de mostrar.
2. De Gael: luz local (el brillo va en el gráfico que entra, nunca parejo sobre todo), y un sonido chico por acción
   (clic, tilde, tecleo; ~16 dB bajo la voz, variando el tono) además de los 6-7 golpes por tramo: en Gael E5 dio
   "increíble".
3. De Gael: mi nota propia está descalibrada (Gael 7,5 mía = 1 suya). Cada tramo lo juzga un crítico aparte y lo ve
   Leandro por partes; no espero su OK para seguir, pero cada parte que ve corrige el resto.
4. Tramos: T3 hecho (falta agrandar calendario y chips), T1 y T5 en curso, T4 al final; panel y escalar re-render
   con el look nuevo. Ensamble con un solo plano, un solo subtítulo y un solo color.

## Veredicto del avance 3 (03/10, 0-19 s con look natural): "mejoraste mucho", pide más fluidez
**Camino al 10:**
1. Fluidez (lo que pidió): medir contra Tiago dónde se traba (saltos de más de ~40 px por cuadro sin desenfoque,
   cosas que aparecen en 1-2 cuadros, cámara que frena de golpe, movimientos lineales) y sacar reglas con número para
   todos los tramos. Tiago está a 30 cps y nosotros a 24: prueba técnica a 48 cps (el cliente sigue en sus 24 reales, cada
   cuadro dos veces; los gráficos con el doble de cuadros). Agente en `control/fluidez/`.
2. Crítico aparte de 0-19 s (en curso) y de 19-38 s: un arreglo principal por tramo.
3. Una vuelta más por tramo con las reglas de fluidez + el arreglo del crítico.
4. Ensamble (`src/v2/ensamble/V2.tsx`, ya escrito, tsc 0), sonido total con los sonidos chicos que varían de tono,
   chequeo, y los 50 s a Leandro.

## Vuelta de fluidez (04/10) y crítico final: 7
- Ensamble a 48 cps (`prueba/v2_48.mp4`, mandado a Leandro 02:30). Cámara quieta 5 % (Tiago 4 %; antes 26 %).
- Crítico (`control/critica_final48/critica.md`): look 8, títulos 7, placas 7, 3D 7, animación 6,5, transiciones 6,
  subtítulos 8, sonido 6, cierre 7, ritmo 8, explica 8, fluidez 6,5. Lo que baja: 3 saltos secos de escala (464, 603,
  1131) y títulos y logo que aparecen enteros en 1-2 cuadros.
- Vuelta 5 en 3 agentes: panel (+ CLIENTES de T1) · técnica + T3 (saltos 464 y 603, ESCALAR, DELEGAR) · T4 + T5 (logo
  en 845 con giro, 100 % GRATUITA en 2 líneas, golpe 1131, placa). Después: ensamble 48, crítico otra vez, a Leandro.

## Crítico de la vuelta 5: 7,5 (04/10 05:00)
- Hechos 6 de 11 arreglos; 464 y 603 ya son alejamientos; títulos 8, placas 8, 3D 8; fluidez 7, transiciones 7, sonido 6.
- Los "tirones" del panel (f211, f272, f350, f353,5) que mide el crítico salen de su medidor: a 48 cps el cliente repite cada
  cuadro real dos veces y su medidor (pocos puntos, inl 0,26-0,47) da 0 cada medio cuadro. La diferencia real entre
  cuadros a 48 baja pareja (208-215: 7,97 6,80 5,53 4,97 5,39 4,54 3,88...). No se tocan.
- Vuelta 6: T5 (tarjeta TÚ en 1 cuadro, placa quieta 0,48 s, boom), salida de íconos 458 con el alejamiento desde 461,
  y la música baja 4 dB desde f1186 (mezcla: `musica_baja`).
- Sonido: 119 efectos (33 golpes + 86 chicos) en 50 s. Leandro dijo que 72-88 "se repiten demasiado"; los chicos van
  a -16/-21 dB, pero hay que preguntarle al mandarlo.

## Vuelta 7 (04/10, después del crítico 3: 7,5)
- Lo que queda real: (1) alejamientos y salto en 89-94, 473-477, 1003-1010 y 1131 que se ven a 24 cps: hipótesis, zoom horneado en los cuadros del crudo (edición vieja); un agente lo mide y, si se confirma, lo compensa en comunes para que a 48 se vea en 48 pasos y el salto de 1131 sea una rampa de 8 cuadros. (2) Boom final -3 dB + sub; riser de 1199 atado a "Agenda tu asesoría gratuita" + flecha, o fuera; whoosh de f391 y f464 más fuertes.
- Después: alejamiento único INOUT 461-477 en T3 (si después del zoom horneado sigue frenando en 471), render entero, mezcla, tiras y crítico 4.
- Resultado (04/10): NO hay zoom horneado (pared ±0,07 %, validado con zooms de prueba). Lo "a 24 cps" es el cliente moviéndose (filmada a 24); nuestra cámara ya se mueve en cada cuadro a 48. Para medir cámara: `control/fluidez/escala48.py` (solo pared). Real: el corte del crudo en 1131 (cara salta 21 px) queda pelado porque el alejamiento arranca en 1132,75: se tapa en T5 con el movimiento centrado en el corte. T3 461-477 va con un agente aparte.

## Crítico 4 (vuelta 7): 8 general
- Todo lo visual en 8-8,5 (cámara, transiciones y cierre subieron). Sonido 7: 119 efectos = 142/min contra ~12 de Tiago (05b ~23); golpes a -6 de la voz (Tiago -14); los chicos a -17 tapan la jerarquía.
- Vuelta 8: sonido a 30-34 efectos con jerarquía (boom -6/-8, títulos -10/-12, notas -12/-16, chicos -20/-24), sin tecleo en 1199; CLIENTES entra en ~8 cuadros a 48. Contesta sola la pregunta de los 120 sonidos (y Leandro ya había dicho que 72-88 se repiten demasiado).

## Crítico 5 (vuelta 8): 8 general, sonido 8 (antes 7), títulos 8,5
- Vuelta 9: (a) cierre: aterrizaje del logo + boom 1-2 cuadros después de "viendo", final alargado para ≥1,3 s de placa y boom entero; (b) sonido: whoosh -5/-8, tildes -4, ding f890 → nota, notas en 100 %, +10 NEGOCIOS, CLIENTES, GRATUITA, DELEGAR; boom +3. Después: DUR y musica_baja nuevos en v2_sonido_total.py, render, mezcla, crítico 6.

## Crítico 6 (vuelta 9): 8 (promedio 8,2); cierre 9, sonido 8,5, títulos y subtítulos 8,5
- Vuelta 10, 3 agentes (cada propuesta se verifica contra Tiago antes): (1) look: piel/pared 3x contra 5x de Tiago, oscurecer cuarto y bordes sin tocar la piel; (2) títulos: GRATUITA más grande (verificar 92 % vs 45-56 %), 14 DÍAS 160 px, logo de la placa con el boom, tecleo del gancho desde f86; (3) animación: tarjetas de f671 volando, panel lleno con tarjetas a la derecha sin tapar al cliente.
- Después (vuelta 10b): tarjeta +50 con canto de 30 px y luz, logo ±8°, subtítulo apagado en ESCALAR (técnica).

## Crítico 7 (vuelta 10): 8,5 (promedio 8,64). En 9: títulos, placas, animación, sonido; cierre 9,5
- Vuelta 11 (3 agentes): golpe f137 a +4,6 % y achique f204 en 2-3 cuadros sin rebote + un solo subtítulo en el panel; giro +50 con preludio lento y giro de 0,17 s sin estela; medios de la piel hacia Tiago (0,51 → ~0,585) regenerando public/v2 (copia en public/v2.antes-vuelta11).
- Pendiente (costo medio-alto): el plan como placa a pantalla completa en f1065-1131 reusando el panel (ritmo y explica).
