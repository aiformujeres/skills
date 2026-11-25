# Plan 3D del 06: las 14 escenas con el método de E5

**Modelo de plan** (el del 06 del cliente, aprobado "perfecto" el 04/10/26). Para un video nuevo, escribir uno igual en
`<proyecto>/trabajo/PLAN_3D.md`. Reglas y nombres del kit: `referencia/sistema_3d.md`. Ejemplo y vara: `remotion/src/escenas3d/e5.tsx`. El mundo del cliente: agencia que
hace los anuncios (guion, edición, campañas, estrategia) de coaches, consultores e infoproductores. Cada frase muestra un
OBJETO REAL de ese mundo haciendo lo que la frase dice; las palabras van ancladas a los objetos.

Cortes (tabla en `remotion/src/escenas3d/indice.ts`, cuadros a 30 cps, puestos en silencios medidos de la voz). La
dirección es hacia dónde se mueve el contenido en el corte (sale de una = entra de la siguiente).

| escena | cuadros | segundos | entra | sale |
|---|---|---|---|---|
| E1 | 0-48 | 0-1,600 | nada | izq |
| E2 | 48-108 | 1,600-3,600 | izq | arriba |
| E3 | 108-212 | 3,600-7,067 | arriba | der |
| E4 | 212-299 | 7,067-9,967 | der | adentro |
| E5 | 299-438 | 9,967-14,600 | adentro | izq |
| E6 | 438-580 | 14,600-19,333 | izq | arriba |
| E7 | 580-641 | 19,333-21,367 | arriba | izq |
| E8 | 641-754 | 21,367-25,133 | izq | abajo |
| E9 | 754-835 | 25,133-27,833 | abajo | izq |
| E10 | 835-940 | 27,833-31,333 | izq | afuera |
| E11 | 940-1003 | 31,333-33,433 | afuera | adentro |
| E12 | 1003-1155 | 33,433-38,500 | adentro | arriba |
| E13 | 1155-1413 | 38,500-47,100 | arriba | der |
| E14 | 1413-1506 | 47,100-50,200 | der | nada |

Tiempos de palabras: palabras.json; entre corchetes, lo medido en la voz donde el json falla (RMS cada 10 ms). Fin de
frase = donde la voz se calla. En la columna de sonidos, los tiempos son una guía: ajustarlos a lo que se construya.

---

## E1 · 0-1,600 · "Coach, consultor, infoproductor,"
- **Palabras:** Coach, 0,05 · consultor, 0,43 · infoproductor, 0,85 (fin 1,50). Las tres en Archivo 900 grandes: es el
  titular (al final quedan en pila justificada a ~860 px como el gancho decidido: COACH, wdth 125 ~164 px /
  CONSULTOR, wdth 112 ~107 / INFOPRODUCTOR, wdth 100 ~86).
- **Objeto real:** el puesto de trabajo de cada uno, como tres planos de escena: coach = aro de luz con micrófono y un
  escenario chico; consultor = pizarra con un gráfico de barras y un puntero; infoproductor = laptop con el reproductor
  de un curso (lista de capítulos en barras, barra de progreso).
- **3D:** tres planos de 600 px parados en escalera hacia el fondo sobre el piso (como E5). Cada pictograma se DIBUJA con
  trazos de luz (`TrazoLuz`, blanco y naranja) cuando suena su palabra; la palabra cae en su plano (`Sust`, la primera
  con `caida`). Cámara en un solo travelling continuo que pasa los tres (sin cortes), y a 1,20 se abre para que las tres
  palabras queden apiladas dentro de la zona.
- **Siempre se mueve:** travelling; trazos dibujándose; el aro de luz titila, la barra del curso avanza.
- **Primer cuadro:** ya en movimiento (cámara a mitad de un empuje, el primer trazo arrancando). Es el gancho: lo más
  fuerte del video.
- **Sonidos:** 0,05 curva (aro que se dibuja) · 0,05 encaje (COACH,) · 0,43 curva (pizarra) · 0,45
  encaje (CONSULTOR,) · 0,85 curva (laptop) · 0,87 encaje · 1,05 clic (play del curso) · 1,20 viaje (se abre).

## E2 · 1,600-3,600 · "si hoy estás haciendo tus anuncios,"
- **Palabras:** si 1,73 [≈1,69] · hoy 1,83 · estás 2,05 · haciendo 2,31 · tus 2,63 · anuncios, 2,85 (fin 3,55).
  "si hoy estás haciendo tus" en mono tecleado; ANUNCIOS, grande.
- **Objeto real:** los anuncios de hoy del cliente: tres celulares 9:16 con reels (silueta de una persona hablando a
  cámara, subtítulos en barras, botón de play, barra de progreso, íconos de corazón y comentario dibujados, sin números).
- **3D:** tres marcos de celular parados en abanico sobre el piso (el del medio adelante), con cotas finas 1080 / 1920
  en gris (decorado de escala). Cada reel corre: la silueta se mueve (la boca/cabeza en loop), la barra avanza, los
  subtítulos cambian de largo. En "anuncios" el del medio se adelanta con rebote y destella.
- **Siempre se mueve:** órbita lenta alrededor del abanico; reels corriendo.
- **Sonidos:** 1,433 viaje (corte E1→E2) · 1,75 encaje (celular 1) · 1,95 encaje (celular 2) · 2,15 encaje (celular 3)
  · 2,05-2,6 tecleo · 2,85 clic (play del del medio) · 2,90 encaje (se adelanta) · 3,20 curva (barra que se llena).

## E3 · 3,600-7,067 · "escribes, editas y los lanzas tú, déjame hacerlos yo por ti."
- **Palabras:** escribes, 3,66 · editas 4,26 · y 4,74 · los 4,88 · lanzas 4,98 · tú, 5,36 [suena 5,42-5,64] · déjame
  5,74 [≈5,78] · hacerlos 6,02 · yo 6,36 · por 6,64 · ti. 6,86 (fin 7,03). Verbos en mono anclados a cada objeto; TÚ, y
  YO grandes; "déjame hacerlos" y "por ti." mono.
- **Objeto real:** el escritorio del cliente con las tres tareas en chico, hechas a las apuradas por UN cursor solo: la
  hoja de guion (se escriben renglones), una línea de tiempo (un corte de navaja) y el celular con un botón de lanzar
  (ícono de avión de papel o flecha) que al clic dispara el anuncio hacia arriba.
- **3D:** un plano de escritorio inclinado (rotateX) sobre el piso con los tres objetos (reusar dibujo de `e5.tsx`:
  Hoja, Miniatura, navaja, en chico). El cursor corre de uno a otro; tilde (dibujo, no letra) en cada uno al terminar.
  En "tú" todo se apila sobre el cursor (sobrecarga: los objetos tiemblan). En "déjame" los tres objetos se levantan del
  escritorio y vuelan en arco (cámara los sigue, viaje) hacia el otro lado, donde en "yo" los recibe un cursor naranja
  (el del cliente) que los ordena en fila. "por ti." cierra.
- **Siempre se mueve:** el cursor apurado, deriva; después el vuelo.
- **Sonidos:** 3,433 viaje (corte) · 3,66-3,95 tecleo · 4,00 clic (tilde) · 4,30 corte (navaja) · 4,45 clic (tilde) ·
  4,98 clic (lanzar) · 5,05 curva (el anuncio sale disparado) · 5,45 golpe (TÚ,) · 5,80 viaje (vuelan) ·
  6,36 encaje (los recibe YO) · 6,50 / 6,62 / 6,74 encaje (se ordenan) · 6,86 clic.

## E4 · 7,067-9,967 · "tú dedícate a tus clientes y yo me voy a dedicar a poder"
- **Palabras:** tú 7,08 [≈7,14] · dedícate 7,22 · a 7,66 · tus 7,74 · clientes 7,84 [suena 7,90-8,20] · y 7,92 [≈8,24]
  · yo 8,60 [≈8,56] · me 8,76 · voy 8,84 · a 8,92 · dedicar 8,94 · a 9,28 · poder 9,62 (fin 9,98). TÚ, CLIENTES, YO
  grandes; el resto mono.
- **Objeto real:** dos mesas. La del cliente: una videollamada con sus clientes (grilla de 4 recuadros con siluetas; el
  borde naranja de "quien habla" salta de uno a otro, ondas de audio). La del cliente: un plano de trabajo vacío con un marco
  punteado (el lugar de lo que viene).
- **3D:** las dos mesas en el piso, separadas (izquierda TÚ, derecha YO), con un camino en el piso entre ellas. Cámara
  en la videollamada (TÚ → dedícate a → TUS CLIENTES); en "y yo" viaja a la derecha; en "me voy a dedicar a poder" el
  marco punteado se dibuja (`strokeDashoffset`) y la cámara empuja hacia él: la salida `adentro` entra al guion de E5.
- **Siempre se mueve:** el indicador de quién habla, ondas; deriva; el punteado que corre (dashoffset animado).
- **Sonidos:** 6,90 viaje (corte) · 7,14 encaje (aparece la llamada) · 7,30 / 7,55 / 7,80 clic (salta quien habla) ·
  7,90 encaje (CLIENTES) · 8,30 viaje (a la mesa de YO) · 8,60 encaje (YO) · 8,80-9,30 tecleo · 9,30 curva (punteado
  que se dibuja) · 9,62 curva (empuje).

## E5 · 9,967-14,600 · HECHA (no se toca)
"hacer tus guiones, editar tus videos, configurar tus campañas e implementar una estrategia". Guion que se escribe,
línea de tiempo con navaja, panel de campaña con cursor; final: cámara que se aleja, cable con chispa, ESTRATEGIA cae.
Ahora usa el kit (`escenas3d/e5.tsx`) y le suma la entrada `adentro` y la salida `izq` (5 cuadros cada una). Sonidos:
`trabajo/sonidos/e5.json`. OJO: "que" de E6 suena en 14,51-14,64, durante la salida de E5.

## E6 · 14,600-19,333 · "que me ha permitido escalar a más de 50 negocios de servicios, coaching y consultoría"
- **Palabras:** que 14,18 [suena 14,51-14,64: cae en la salida de E5, no se muestra] · me 14,85 · ha 14,95 · permitido
  14,97 · escalar 15,37 · a 15,67 · más 15,79 · de 15,89 · 50 15,97 · negocios 16,45 [≈16,48] · de 16,49 [≈16,97] ·
  servicios, 17,17 [≈17,05] · coaching 17,91 [≈17,94] · y 18,29 · consultoría 18,51 (fin 19,22). "me ha permitido
  escalar a más de" mono; 50 gigante; NEGOCIOS grande; "de servicios," / "coaching" / "y consultoría" como rótulos de
  los tres grupos (Archivo 700-900, 60-84 px).
- **Objeto real:** 50 negocios = 50 pantallitas (tableros chicos de cada negocio: una mini curva, barras) en una grilla
  10 x 5 parada sobre el piso; un contador mecánico de rodillos que gira hasta 50.
- **3D:** el contador cerca de cámara; detrás, la grilla en perspectiva. En "50" los rodillos frenan en 50 (golpe) y las
  50 pantallitas se encienden en ola (15,97-16,6, una cada ~12 ms, cada una con su mini curva que sube). En "servicios",
  "coaching", "consultoría" el grupo (columnas 1-4, 5-7, 8-10) se adelanta en z con rebote, borde naranja y su rótulo; la
  cámara lo recorre de izquierda a derecha.
- **Siempre se mueve:** rodillos, ola de encendido, curvas chicas que laten, travelling.
- **Sonidos:** 14,433 viaje (corte) · 14,85-15,6 tecleo · 15,40 curva (contador arranca) · 15,97 golpe (50) · 16,00-16,6
  chispa (ola de encendido) · 16,48 encaje (NEGOCIOS) · 17,05 encaje (grupo 1) · 17,94 encaje (grupo 2) · 18,51 encaje
  (grupo 3) · 17,5 y 18,2 viaje corto entre grupos.

## E7 · 19,333-21,367 · "en Latinoamérica, Europa y Estados Unidos."
- **Palabras:** en 18,69 [suena ≈19,43] · Latinoamérica, 19,52 · Europa 20,30 · y 20,58 · Estados 20,76 [≈20,66] · (el
  json trae un "y" 20,86 que no existe) · Unidos 20,92 [≈20,88] (fin 21,33). "en" e "y" mono; LATINOAMÉRICA, EUROPA,
  ESTADOS UNIDOS grandes, parados sobre su punto del mapa.
- **Objeto real:** un mapa sobre el piso: contornos simples de América y Europa en líneas finas (el piso de grilla se
  vuelve mapa), coordenadas en los bordes (decorado: "40°N", "0°"), tres alfileres que se levantan.
- **3D:** cámara inclinada mirando el piso (entra desde `arriba`). Alfiler en Latinoamérica con onda; arco de luz
  (`Cable` / `ChispaViaje` levantado en curva) a Europa; otro a Estados Unidos; la cámara barre siguiendo la chispa. Al
  final, triángulo de arcos con la chispa corriendo.
- **Siempre se mueve:** la chispa por los arcos, ondas en los alfileres, barrido.
- **Sonidos:** 19,166 viaje (corte) · 19,52 encaje (alfiler 1) · 19,60 curva (contorno que se dibuja) · 20,00 chispa (arco
  a Europa) · 20,30 encaje (alfiler 2) · 20,45 chispa (arco a EE. UU.) · 20,66 encaje (alfiler 3) · 20,95 curva (cierra
  el triángulo).

## E8 · 21,367-25,133 · "Y en menos de 14 días vamos a poder implementar esta estrategia en tu negocio."
- **Palabras:** Y 21,40 · en 21,50 · menos 21,56 · de 21,70 · 14 21,80 · días 22,24 · vamos 22,46 · a 22,66 · poder
  22,72 · implementar 22,94 · esta 23,54 · estrategia 23,84 · en 24,28 · tu 24,51 · negocio. 24,56 (fin 25,08). "y en
  menos de" mono; 14 gigante; DÍAS grande; "vamos a poder implementar esta" mono; ESTRATEGIA grande; "en tu" mono;
  NEGOCIO. grande.
- **Objeto real:** un calendario de escritorio con dos semanas (14 casillas) y un cronómetro; después, el sistema de E5
  en chico (hoja, línea de tiempo, panel) enchufándose al tablero del negocio del cliente.
- **3D:** el calendario parado en el piso; en "14 días" las 14 casillas se tachan en naranja de a una en ráfaga
  (21,80-22,5) mientras la aguja del cronómetro da la vuelta (τ chico como decorado). Viaje al fondo: los tres objetos de
  E5 en miniatura y un cable por el piso que los conecta con el tablero de "tu negocio" (panel con una curva plana); en
  "negocio" llega la chispa, el tablero destella y su curva empieza a subir.
- **Siempre se mueve:** tachado en ráfaga, aguja, cable y chispa, deriva.
- **Sonidos:** 21,20 viaje (corte) · 21,80 golpe (14) · 21,85-22,5 tecleo (tachones en ráfaga) · 22,24 encaje (DÍAS)
  · 22,60 viaje (al sistema) · 22,94 encaje (los tres objetos) · 23,54 curva (cable) · 23,84 encaje (ESTRATEGIA) · 24,30
  chispa (corre al negocio) · 24,56 encaje (tablero destella) · 24,70 curva (curva que sube).

## E9 · 25,133-27,833 · "Porque delegar la operación a un equipo de expertos"
- **Palabras:** Porque 25,21 · delegar 25,44 · la 25,86 · operación 26,00 · a 26,50 · un 26,66 · equipo 26,80 · de 27,02 ·
  expertos 27,18 (fin 27,77). "porque" mono; "de·le·gar" en serif grande (Instrument Serif, la única definición); "la"
  mono; OPERACIÓN grande; "a un equipo de" mono; EXPERTOS grande.
- **Objeto real:** la operación = una pila de tarjetas de tareas (guion, edición, campaña, estrategia: cada una con su
  ícono dibujado, sin letras) que se reparte a un equipo: un organigrama de nodos (círculos con ícono de pluma, tijera,
  deslizadores, gráfico) unidos por cables.
- **3D:** la pila en primer plano; en "delegar" la tarjeta de arriba se levanta y viaja por un cable; en "operación" se
  reparten todas, cada una a su nodo (chispa por cada cable, el nodo se enciende al recibir). En "equipo de expertos" la
  cámara se aleja y muestra el organigrama entero sobre el piso.
- **Siempre se mueve:** tarjetas volando, chispas, nodos que laten, deriva.
- **Sonidos:** 24,966 viaje (corte) · 25,44 curva (de·le·gar se dibuja) · 25,60 clic (levanta la tarjeta) · 26,00-26,40
  chispa (reparto) · 26,05 / 26,15 / 26,25 / 26,35 encaje (cada nodo) · 26,70 viaje (se aleja) · 27,18 encaje (EXPERTOS).

## E10 · 27,833-31,333 · "es lo que te va a permitir poder escalar a más de 200 mil dólares al mes"
- **Palabras:** es 27,96 · lo 28,04 · que 28,14 · te 28,24 · va 28,38 · a 28,46 · permitir 28,48 · poder 28,86 · escalar
  29,16 · a 29,50 · MÁS 29,74 [arranca 29,70] · DE 29,88 · 200 30,00 · MIL 30,34 · DÓLARES 30,60 · AL 30,78 · MES 31,02
  (fin ≈31,26). "es lo que te va a permitir poder" mono; ESCALAR grande. En la pantalla naranja: MÁS DE / 200 / MIL /
  DÓLARES / AL MES en negro #0C0C11, que entran de a una y se acumulan (200 gigante).
  regla, no datos) y una curva que sube.
- **3D:** el panel en el piso; la curva sube con punta de luz (28,40-29,65) y la cámara viaja con la punta, inclinándose
  hacia arriba; a 29,70 la punta toca el tope y la luz naranja ocupa todo: CAMBIO DE MUNDO, pantalla #F94B01 llena
  (`C.lleno`, una AbsoluteFill dentro del mundo; bajar la viñeta con `vineta={(t) => t > 29.7 ? 0.25 : 1}`), golpe con
  sacudón a 29,74. Las letras negras entran con su palabra (encaje cada una), con una línea negra fina y números de
  escala negros como decorado. Nada quieto: las letras derivan y crecen apenas, la cámara empuja lento. La salida
  `afuera` se aleja de la pantalla naranja hacia E11.
- **Sonidos:** 27,666 viaje (corte) · 27,96-28,6 tecleo · 28,40 curva (curva que sube, dur 1,2) · 29,16 encaje (ESCALAR) ·
  29,74 golpe (cambio de mundo) · 30,00 encaje (200) · 30,34 encaje (MIL) · 30,60 encaje (DÓLARES) · 31,02 encaje (AL MES).

## E11 · 31,333-33,433 · "como lo hemos hecho con más de 10 negocios."
- **Palabras:** como 31,22 [suena ≈31,38] · lo 31,54 · hemos 31,68 · hecho 31,82 · con 32,04 · más 32,24 · de 32,38 · 10
  32,50 · negocios. 32,78 (fin 33,38). "como lo hemos hecho con más de" mono; 10 gigante; NEGOCIOS. grande.
- **Objeto real:** la misma grilla de 50 pantallitas de E6 (mismo dibujo), vista desde lejos.
- **3D:** entra alejándose (`afuera`). En "10" diez pantallitas salteadas se vuelven naranjas de a una (32,50-32,80) con
  chispa y se levantan en z; sus curvas suben más que las demás. Cámara se acerca a una de las diez para salir `adentro`.
- **Siempre se mueve:** las curvas chicas laten, las diez se levantan, deriva hacia la elegida.
- **Sonidos:** 31,166 viaje (corte) · 31,40-32,1 tecleo · 32,50 golpe (10) · 32,52-32,80 chispa (las diez de a una)
  · 32,78 encaje (NEGOCIOS.) · 33,10 curva (empuje a la elegida).

## E12 · 33,433-38,500 · "Y si tú también quieres escalar con una agencia que se dedique 100 % a escalar tus anuncios,"
- **Palabras:** Y 33,52 · si 33,60 · tú 33,65 · también 33,74 · quieres 34,12 · escalar 34,32 · con 34,65 · una 35,06 ·
  agencia 35,20 · que 35,44 · se 35,60 · dedique 35,76 · 100% 36,04 ("cien por ciento" dura hasta ≈36,8) · a 36,84 ·
  escalar 37,32 · tus 37,58 · anuncios, 37,78 (fin 38,46). "y si tú también quieres" mono; ESCALAR grande; "con una"
  mono; AGENCIA grande; "que se dedique" mono; 100 % gigante; "a escalar tus" mono; ANUNCIOS, grande.
- **Objeto real:** el celular con el anuncio de E2 (mismo dibujo) que vuelve; la agencia = la mesa de trabajo con los tres
  objetos de E5 y VARIOS cursores trabajando a la vez (el equipo); una barra de progreso que llega a 100 %.
- **3D:** entra `adentro` desde la pantallita de E11 al celular. En "agencia" viaje a la mesa con la hoja, la línea de
  tiempo y el panel, cada uno con su cursor trabajando a la vez. En "100 %" la barra se llena hasta el tope con chispa
  (golpe). En "tus anuncios" vuelta al celular, que CRECE (el marco 9:16 se agranda en la zona) con el reel corriendo
  más rápido y la barra de progreso naranja. Sale `arriba` (la cámara baja hacia el "acá abajo").
- **Siempre se mueve:** reel, cursores, barra, deriva.
- **Sonidos:** 33,266 viaje (corte) · 33,52-34,2 tecleo · 34,32 encaje (ESCALAR) · 34,80 viaje (a la mesa) · 35,20 encaje
  (AGENCIA) · 35,30 / 35,45 / 35,60 clic (los cursores) · 35,76 deslizador (barra, dur 0,3) · 36,04 golpe (100 %) · 36,10
  chispa · 36,90 viaje (vuelta al celular) · 37,32 encaje · 37,78 encaje (ANUNCIOS,) · 37,85 curva (el marco crece).

## E13 · 38,500-47,100 · "haz clic acá abajo y agenda una asesoría 100 % gratuita en donde te vamos a decir si podemos trabajar juntos y qué es lo que más te conviene para tus campañas."
- **Palabras:** haz 38,60 · clic 38,78 · acá 38,90 · abajo 39,06 · y 39,34 · agenda 39,56 · una 39,79 · asesoría 39,94 ·
  100% 40,44 · gratuita 41,02 · en 41,48 · donde 41,62 · te 41,78 · vamos 41,92 · a 42,10 · decir 42,12 · si 42,57 ·
  podemos 43,02 · trabajar 43,30 · juntos 43,68 · y 44,23 · qué 44,58 · es 44,88 · lo 45,03 · que 45,10 · más 45,22 · te
  45,35 · conviene 45,42 · para 45,76 · tus 45,92 · campañas. 46,16 (fin 46,86). Frases: "haz clic acá" mono + ABAJO
  grande · "y agenda una" mono + ASESORÍA grande · 100 % GRATUITA gigantes · "en donde te vamos a decir si podemos" mono
  + TRABAJAR JUNTOS grandes · "y qué es lo que más te" mono + CONVIENE grande · "para tus" mono + CAMPAÑAS. grande.
- **Objetos reales (4 visitas):** (1) un botón con flecha hacia abajo dentro de la zona (y ≈ 1050-1240) que el cursor
  aprieta en "clic" (se hunde en z, onda, chispa que baja); (2) una agenda: calendario de un mes donde se elige un día y un
  horario (barras, sin horas escritas) y queda marcado con tilde; (3) dos nodos (el cliente y la agencia, sin nombres) que
  se unen con un cable en "juntos" (chispa en el medio, los dos destellan); (4) el panel de campaña de E5 con sus
  deslizadores que se acomodan solos en "conviene" y la curva que sube en "campañas".
- **3D:** las cuatro estaciones en escalera sobre el piso; viajes de 8-10 cuadros entre ellas; en "100 % gratuita" el
  número 100 % gigante cae sobre la agenda. Al final, plano general de las cuatro unidas por un cable.
- **Siempre se mueve:** cursor, onda del botón, agenda que pasa de mes, cable, deslizadores.
- **Sonidos:** 38,333 viaje (corte) · 38,60-38,9 tecleo · 38,78 clic (botón) · 38,82 encaje (se hunde) · 39,06 curva
  (flecha que baja) · 39,40 viaje (a la agenda) · 39,56 clic (día) · 39,94 clic (horario) · 40,05 encaje (tilde) · 40,44
  golpe (100 %) · 41,02 encaje (GRATUITA) · 41,50-42,4 tecleo · 42,45 viaje (a los nodos) · 43,30 curva (cable) ·
  43,68 chispa (se unen) · 44,10 viaje (al panel) · 44,6-45,4 tecleo · 45,42 deslizador · 45,60 interruptor · 46,16 curva
  (CAMPAÑAS.) · 46,40 viaje (plano general).

## E14 · 47,100-50,200 · "Así que si quieres saber, haz clic acá abajo y nos estamos viendo."
- **Palabras:** Así 47,24 [≈47,18] · que 47,36 · si 47,50 · quieres 47,60 · saber, 47,82 · haz 48,42 · clic 48,52 · acá
  48,62 · abajo 48,82 · y 49,14 · nos 49,48 · estamos 49,58 · viendo. 49,82 (fin ≈50,05). "así que si quieres" mono +
  SABER, grande · "haz clic acá" mono + ABAJO grande con la flecha · "y nos estamos" mono + VIENDO. grande.
- **Objeto real:** el mismo botón con flecha hacia abajo de E13 (mismo dibujo), adentro de la zona, y detrás todo el
  sistema del video en chico (hoja, línea de tiempo, panel, grilla) que se va encendiendo.
- **3D:** en "clic" el cursor aprieta el botón; una chispa baja por la flecha hasta el borde de abajo de la zona (señala el
  botón de Meta, sin escribir nada). En "nos estamos viendo" la cámara se aleja lento y el sistema queda encendido con
  luz cálida. Sin negro: el último segundo con brillo medio 0,05 o más; la deriva sigue hasta el último cuadro.
- **Sonidos:** 46,933 viaje (corte) · 47,20-47,8 tecleo · 47,82 encaje (SABER,) · 48,52 clic (botón) · 48,56 encaje · 48,82
  curva (chispa que baja) · 49,20 viaje (se aleja, largo) · 49,82 encaje (VIENDO.) · 49,90 chispa (todo se enciende).

---

## Reparto en 6 tandas (6 agentes en paralelo, cada uno en su copia)

| tanda | escenas | segundos | por qué juntas |
|---|---|---|---|
| 1 | E1, E2, E12 | 1,6 + 2,0 + 5,1 | el gancho y los celulares con reels: E12 trae de vuelta el celular de E2 (mismo dibujo) |
| 2 | E3, E4 | 3,5 + 2,9 | vecinas; los cursores TÚ / YO; E3 reusa los objetos de E5 en chico y E4 empuja hacia E5 |
| 3 | E6, E11 | 4,7 + 2,1 | la misma grilla de 50 pantallitas (E11 enciende 10) |
| 4 | E7, E8 | 2,0 + 3,8 | vecinas; mapa y calendario sobre el piso, cables con chispa |
| 5 | E9, E10 | 2,7 + 3,5 | vecinas; nodos y cables, y la curva que sube hasta el cambio de mundo naranja |
| 6 | E13, E14 | 8,6 + 3,1 | vecinas; el mismo botón con flecha hacia abajo, el cierre sin negro |

Cada agente entrega: `remotion/src/escenas3d/e<n>.tsx` (y `e<n>_*.tsx` si hizo), `trabajo/sonidos/e<n>.json`, render
`renders/e<n>_v1_mudo.mp4` y hoja `renders/e<n>_v1_hoja.jpg`. Objetos compartidos dentro de una tanda: un solo archivo
`e<n>_<objeto>.tsx` importado por las dos escenas de la tanda.
