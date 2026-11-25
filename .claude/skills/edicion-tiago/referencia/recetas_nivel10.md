# Recetas para llevar el 06 del cliente al nivel de Tiago (después del 1 de 10)

Fuentes: curso "Máquina de Edición IA" (resúmenes + `recursos/guia/guia-completa.md`, clases 6, 7, 8.1, 8.2, extra),
skill `edicion-heras` (§F, §H, `remotion/src/Graficos.tsx`), `objetos3d.py` de MotionDeen, informe "Salto de calidad",
ANALISIS de Tiago (§3 y §7, fichas 04, 05b, 06 y 08), `analizar-edicion/referencia/control.md` §10-11 y el proyecto
(`src/tiago.tsx`, `tapa.ts`, `camara.tsx`, `subtitulos.tsx`, `estilo.ts`, `movimiento.ts`). Cuadros de Tiago medidos a
30 cps: a nuestros 24 cps, multiplicar por 0,8.

## En 5 líneas: cómo edita Tiago según su propio curso

1. **Herramienta:** app Codex con GPT-6 Astra (Alto) o Claude Code con "Fable 5.1" (Alto), siempre con la skill
   `remotion-best-practices`. Todo en Remotion: Three.js/R3F para el 3D. No usa After Effects.
2. **Orden:** prueba técnica de 5 s renderizada (solo lo más difícil: el 3D o el recorte) → muestra de 10-15 s del
   tramo más difícil → video entero en vista previa → exportar. No pasa al paso siguiente sin aprobar el anterior.
3. **Pide por escenas:** un prompt numerado del tipo "frase → qué aparece y qué hace", con dirección visual, marco e
   íconos que actúan (se dibujan, se tachan, se tildan, se arman). Los gráficos explican, no repiten palabras.
4. **3D real y verificado:** maqueta con geometría de verdad, luz, sombra y oclusión, animada por el cuadro. En los
   anuncios, la tarjeta que gira 360°, las capas de vidrio y las maquetas del 05b son 2,5D animado.
5. **Qué hicimos distinto:** armamos los 50 s de una sola vez con tipos genéricos de la plantilla. El chequeo de zona
   achicó y sacó títulos (2 textos a la vez contra 2,8-6,4 de Tiago). Quedó sin 3D y sin desenfoque de movimiento. La
   placa y las tarjetas llevan relleno en vez de material real, y el cierre no tiene logo. Validamos con cuadros
   sueltos, no con un render de la técnica difícil.

## Qué hay que instalar y cuántos créditos

| para qué | qué | versión (Remotion del proyecto: 4.0.530, React 19.2.3) |
|---|---|---|
| 7 de las 9 recetas | **nada**: CSS 3D, máscaras de Vision, `@remotion/motion-blur` (ya está), ffmpeg | - |
| Maqueta u objeto 3D con volumen real (receta 3b) y logo extruido (7) | `@remotion/three`, `three`, `@react-three/fiber`, `@types/three` (dev) | `@remotion/three@4.0.530` (exacta, misma que remotion), `three@0.178.0`, `@react-three/fiber@9.2.0`, `@types/three@0.170.0`: son las versiones con las que se prueba `@remotion/three@4.0.530` (sus devDependencies). Fiber 9.x pide react >=19 <19.4: el 19.2.3 entra. Drei no hace falta (10.7.9, solo si se cargan GLB) |
| Onda de voz en la placa (2) | `@remotion/media-utils` | ya está en `node_modules` (4.0.530) como dependencia indirecta. Para usarla bien: `npx remotion add @remotion/media-utils`. Alternativa sin instalar: picos de `voz.wav` con numpy a un JSON |
| Opcional: color y brillos en WebGL (9) | `@remotion/effects` | 4.0.530 exacta |

- Comandos (NO corridos): `npx remotion add @remotion/three` y después `npm i three@0.178.0 @react-three/fiber@9.2.0`
  y `npm i -D @types/three@0.170.0`.
- Con three o effects, el render pide `Config.setChromiumOpenGlRenderer("angle")` en `remotion.config.ts` (lo dice la
  regla `effects.md`; para three, confirmarlo en la prueba de 5 s).
- Reglas oficiales de 3D (`~/.claude/skills/remotion-markup/3d.md`): `<ThreeCanvas width height>` con luces, todo
  animado con `useCurrentFrame()`, `useFrame` prohibido, `<Sequence layout="none">` dentro del canvas.
- **Créditos: 0 en la ruta recomendada.** Hay dos opcionales de Higgsfield, los dos con OK previo de Leandro, y el
  costo no se midió acá (consultarlo con `models_explore` antes de gastar):
  - íconos nuevos de vidrio violeta, como los de Tiago (imagen);
  - `generate_3d` (imagen → malla GLB) para un logo u objeto.
  

## Las recetas

Formato: **Tiago** (lo medido) · **Ya tenemos** (ruta) · **Parámetros** · **Falta** · **Instalar / créditos**.
Regla del kit que hay que respetar: sin rebote (`movimiento.ts`: resortes con amortiguación crítica, `critico()`).
Choque a decidir: `movimiento.ts` dice "solo transform y opacidad", pero Tiago entra con desenfoque (`filter: blur`) en
títulos y en la placa final. Pedir OK para esa excepción.

### 1. Título gigante detrás de la cabeza (sube más que todo lo demás)
- **Tiago:** condensada de 234-321 px (UM FIM DE SEMANA 234 px, x 15-1065, y 321-555, apoyada en el pelo; LEGENDA
  318 px, y 252-570; el pelo tapa ~24 px). Degradé de blanco a lavanda. Entra en 3 cuadros con máscara y sale en 6
  disolviéndose con desenfoque. Lleva una nota tonal y un rótulo chico espaciado arriba (24 px, "LEVAVA"). En el 06,
  el tramo del dolor va en blanco y negro.
- **Ya tenemos:**
  - `Detras` en `src/tiago.tsx` y las capas de `src/Demo.tsx` (el cliente → capa detras → `CrisRecortada` → frente).
  - 1205 máscaras en `public/base24/mascaras`.
  - El método completo en heras §H "escena en capas": `~/.claude/skills/edicion-heras/scripts/capas_fuente.py` (cuarto
    sin la persona), `capas.py`, `silueta.swift` e `instancias.swift` (micrófono sólido).
  - `geo` y `Gigante` en `/Users/lean/Trabajo/2 Recursos/Análisis de edición/Pruebas del anuncio 06 (Mac vieja)/Prueba
    estilo Barsol - anuncio 06 2026-09-30/remotion/src/Barsol.tsx`.
- **Por qué salió mal en la v1:** con la cara grande, la cabeza del cliente llega a y 50-180 y no queda lugar arriba. El
  título quedó en ~100 px ("ESCRIBES", cortado) y el chequeo sacó PORQUE DELEGAR, UNA AGENCIA y ESCALAR.
- **Parámetros:**
  - Plano abierto solo mientras está el título: el cliente a ~0,85 del tamaño actual (heras: 1,124 en vez de 1,33), con los
    ojos en y ~800-860 y la cabeza más abajo, no la cámara más arriba ("subir la cámara para hacer lugar" ya se descartó).
  - Anton de 230-300 px, como mucho 2 palabras cortas y nunca números. Ancho ≤ 900 px (x 65-1015). La coronilla tapa
    10-30 % de las letras y el título no pasa más arriba de y 292.
  - Color: degradé de #FFFFFF a #C2A7E1, con la luz de la palabra sobre el pelo a 0,45 (heras).
  - Rótulo arriba: Poppins 24 px, espaciado 0,3 em.
  - Paralaje: cuarto 35 % y palabra 60 % de un empuje de 3,5 %/s. Entra en 3 cuadros (máscara de abajo hacia arriba +
    fundido) y sale en 5 (disuelve). Nota tonal (`public/sfx/nota_*.mp3`).
  - Alfa firme de 0,2-0,85 para que el pelo no deje pasar el blanco.
- **Falta:**
  - Un nivel "abierto-capas" en `camara.tsx`, con el cuarto limpio de `capas_fuente.py` para tapar los bordes al achicar.
  - Volver a poner los 3-4 títulos que la v1 sacó.
  - Opcional: el cliente en blanco y negro (`grayscale(1)` solo en su capa) en el tramo del dolor.
- **Instalar / créditos:** nada / 0.

### 2. Placa del Editor IA con línea de tiempo (la nuestra es "la placa de la agencia")
- **Tiago:**
  - Ventana en x 66-1044, y 255-1461, con barra de arriba ("Editor IA · gravacao_06.mov") y el chip "IA EDITANDO".
  - Vista previa en vivo en x 108-516, y 366-1101 (la cara ocupa el 9-11 % del alto).
  - "VOCÊ PEDE" se tipea a ~15 caracteres/s y termina en un botón violeta de enviar. "A IA EDITA" se va tildando.
  - Línea de tiempo abajo: regla de tiempos y 4 pistas (VÍDEO con tira de miniaturas, LEGENDA con bloques violeta,
    EDIÇÃO con clips con nombre, ÁUDIO con onda) y un cabezal que corre.
  - Ocupa el 21 % del video. En el 05b una **cámara virtual** recorre la placa: baja a la línea de tiempo, una tijera
    corta las pausas ("-4,6 s de pausas"), entra a la vista previa y las imágenes vuelan a su lugar.
- **Ya tenemos:** `Marco` en modo placa, `Pedido` (tipeado) y `Fila` (tilde) en `src/tiago.tsx` (PLACA k 0,69, vista
  previa 85-485 x 352-1040) y las matrices de achicar y crecer en `src/tapa.ts`. La v1 tiene panel, 4 filas y barra, sin
  línea de tiempo.
- **Falta (todo gratis):** un componente `LineaDeTiempo`.
  - Tira de miniaturas con `public/base24/cuadros_base`: una cada ~0,5 s, 60 px de alto.
  - Onda de `public/base24/voz.wav`, con picos precalculados a JSON.
  - Pista de subtítulos con bloques sacados de `src/palabras.json`.
  - Pista EDICIÓN con las 4 tareas que dice el cliente (GUIONES, EDITAR, CONFIGURAR, IMPLEMENTAR).
  - Cabezal atado al cuadro, barra con "cris_06.mov" y el chip "AGENCIA TRABAJANDO".
  - Cámara virtual: un contenedor con escala y traslado por cuadro (1 → 1,6), en 2-3 movimientos con pausa.
  - Entra con whoosh y sale sin sonido (receta 5).
- **Instalar / créditos:** nada (o `media-utils`) / 0.

### 3. Maqueta o ícono 3D que actúa (lo que Leandro llamó "los efectos en 3D")
- **Tiago en anuncios:**
  - Tarjeta que gira 360° en Y con el logo en el dorso (04): se achica en 11,57-11,90, gira en 11,97-12,44 y lleva el
    rótulo "360° · EM 3D".
  - 4 láminas de vidrio que se separan (fondo, texto, persona recortada, íconos) y se cierran (04, 16,03-17,07).
  - Íconos en perspectiva pegados a los estantes.
  - En el 05b, maquetas que actúan cada frase:
    - celular "Novo reel" con me gusta que suben (1 → 48 → 297 → 402);
    - 4 casilleros 01-04 que se llenan con tarjetas (CORTE, LEGENDA, EFEITO, ANIMAÇÃO), cada una con su nota tonal;
    - anillo de íconos que se junta en un bloque de 3x3 y se vuelve destello;
    - archivo que sube de 7 a 100 %.
- **En el curso (8.1):** maqueta Three.js de verdad (sala isométrica que se abre en 3 capas y se reconstruye).
- **Cuatro caminos, de más barato a más caro:**
  - **a. CSS 3D en Remotion (sin instalar):**
    - `perspective: 1400px`, `transform-style: preserve-3d` y `rotateY`/`rotateX` calculados por cuadro.
    - El dorso con `backface-visibility: hidden`. Las capas de vidrio son 4 `div` con distinto `translateZ` dentro de un
      contenedor que gira 20-30°.
    - Sombra de contacto: un `div` desenfocado debajo, que se achica cuando el objeto sube.
    - Recortar con `overflow: hidden`, no con `clip-path`, que no recorta en el render (heras §F).
    - Cubre la tarjeta que gira, las capas, los casilleros y el celular que actúa.
  - **b. `@remotion/three`:** para volumen real con luz (maqueta, logo extruido con `ExtrudeGeometry` desde el SVG,
    objeto que gira con brillo especular). Instalar como dice la tabla.
  - **c. `objetos3d.py`:** `~/Claude-bases/2026-10-03 analisis edicion MotionDeen/prueba/trabajo/objetos3d.py`.
    - Raymarching en numpy, PNG con alfa en N poses: `python objetos3d.py diana|aro|reloj <poses> [lado]`.
    - 0 créditos. Cambiar la paleta a violeta con `hexc`.
    - Para un objeto nuevo hay que escribir su SDF. Sirve para 1 objeto héroe.
  - **d. Íconos 3D ya hechos:**
    - 14 de Higgsfield en `~/.claude/skills/edicion-heras/iconos/`, ya copiados a `public/iconos`, en blanco, plata y
      dorado. Los de Tiago son de vidrio violeta: teñirlos con un duotono CSS.
    - Animarlos como heras (`Graficos.tsx` ~l. 425-470): caen con rotación de -16° a 0° y sombra, con resorte crítico
      (sin rebote).
    - Tiago los pone de a uno por palabra, de 150-210 px, alrededor de la cabeza, con un pop de 3 cuadros.
- **Para el 06:**
  - Las 4 tareas → 4 casilleros que se llenan con tarjetas que entran grandes y se achican a su lugar (a).
  - "más de 50 negocios" → la tarjeta que gira con el dorso de la agencia (a).
  - "14 días" → calendario que se tacha (heras `iconos/calendario.png` + trazo SVG que se dibuja).
  - Un objeto héroe con (b) o (c) en el gancho.
- **Instalar / créditos:** nada para a, c y d; las versiones de la tabla para b / 0.

### 4. Tarjetas de contenido a los costados
- **Tiago:** en el 08, dos tarjetas redondeadas con **videos** de su contenido: izquierda x 54-366, y 639-1182;
  derecha x 711-1020, y 651-1164. Entran con fundido de 3 cuadros, escalonadas 0,13 s. En la oferta (7 de 9) son
  tarjetas o ventanas del curso de ~315-366 x 506-585 px, a menudo detrás de la cabeza.
- **Ya tenemos:** `Lateral` en `src/tiago.tsx` (LATERAL: izquierda 65-455, derecha 625-1015, y 300-700), con el cliente
  recortado encima con `mask-mode: luminance`. En la v1 mostró solo texto ("AGENDA").
- **Falta:** material real: 2-3 videos o capturas de trabajos de la agencia (reels de clientes, panel de Meta). Pedirle
  al cliente qué se puede mostrar.
  - Dentro de la tarjeta: `<OffthreadVideo muted>` o `<Img>`, con radio de 24 px, borde violeta de 2 px y un brillo
    suave detrás (copia desenfocada de la imagen: palanca 10 del informe).
  - Inclinación `rotateY(±10°)` hacia la cara, y que acompañe la cámara (cámara compartida).
  - Tamaño ~300 x 530 dentro de x 65-1015.
- **Instalar / créditos:** nada / 0.

### 5. Transición del cuadro que se achica
- **Tiago:** el cuadro entra achicándose en 7 cuadros (6-15) y sale creciendo en 8 (5-9). Lleva whoosh al entrar y
  sale sin sonido. En el 05b, alejamiento largo de 1,031 a 0,446 en 20 cuadros. En el 04 se achica y además gira.
- **Ya tenemos:** `src/tapa.ts` (`matTarjeta`, `pesoTapa`, mezcla de matrices) + `Marco`. Hoy ENTRA = 5 y SALE = 3
  cuadros a 24.
- **Parámetros:** entra en 6 cuadros a 24 y sale en 6. Sombra que crece con la distancia. Inclinación 3D en el viaje
  (`rotateY` de 8° a 0°). `public/sfx/whoosh_barrido.mp3` al entrar.
- **Falta: desenfoque de movimiento.** Usar `<HtmlInCanvasMotionBlur>` de `@remotion/motion-blur` (desde 4.0.529, ya
  instalado), con 8 muestras y obturador de 180°.
  - No se puede anidar. Para verlo en el Studio hace falta Chrome 149 con un flag; para renderizar, nada.
  - **No usar `CameraMotionBlur`:** heras lo tiene, pero `control.md` §10 lo descarta porque mezcla dos planos en el
    corte y altera el color.
  - Si HtmlInCanvas no toma las máscaras o el video, usar el desenfoque propio de John (8 muestras, recortado al plano;
    ver `analizar-edicion/referencia/fuentes/2026-10-01 aprendizajes ... (Inmenta).md` §2.3).
- **Instalar / créditos:** nada / 0.

### 6. Zoom de golpe
- **Tiago:**
  - En los 9: 15,7 zooms por minuto (empujones y pulsos de +5,5 %, alejamientos de -4 %).
  - En el 05b, el más nuevo: 3 golpes de **1 cuadro** en cambios de sección ("de repente", "Mas", "máquina"). Salta de
    1,003 a 1,047 en 1 cuadro y **asienta** en 1,021 en 0,3 s: no vuelve a 1.
- **Ya tenemos:** `golpe()` en `src/camara.tsx` (sube en 3 cuadros y vuelve a 1: es un pulso) y `CAMARA.golpes` en
  `src/estilo.ts`: 4 golpes de 10-12 cuadros, a 1,05-1,06. Límites en `src/movimiento.ts` (golpes de 8-12 cuadros,
  4 como mucho).
- **Falta:** modo "golpe que asienta".
  - Sube en 1 cuadro a 1 + a (a = 0,04-0,05), baja en 6-7 cuadros a 1 + a/2 y se queda así hasta el próximo corte.
    Campo nuevo `asienta: 0.5`.
  - 3 golpes, en los cambios de sección. `impacto_zoom.mp3`.
  - Hay que adaptar `LIMITES.golpeMin` (hoy 8): el salto dura 1 cuadro.
- **Instalar / créditos:** nada / 0.

### 7. Logo + píldora + placa final con desenfoque
- **Tiago:**
  - Logo MÁQUINA DE EDIÇÃO IA arriba de la cabeza (x 126-939, y 255-468) en la palabra "máquina", con una nota (9 de 9).
  - Píldora violeta #7953F3 de 528 x 84 ("Toque em Saiba mais ↓"), que entra en 1-3 cuadros en "Toque", 5,2 s antes
    del final, en y 1296 (fuera de zona).
  - Placa final de 1,22 s con logo, lema, web y flecha. Entra con fundido y desenfoque en 4-6 cuadros, con brillo 0,11
    (nunca negro) y boom grave de 60-100 Hz.
- **Ya tenemos:**
  - La v1 cierra con "HAZ CLIC ACÁ ABAJO" en un marco y sin logo.
  - `Flecha` de heras (`Graficos.tsx` l. 473: se dibuja hacia el botón de Meta) y el `Brillo` que cruza el vidrio
    (l. 44).
  - `public/sfx/impacto_grave.mp3`.
- **Falta:**
  - **El logo de la agencia del cliente** en SVG o PNG grande (pedirlo). Hacerlo 3D con CSS (5-8 copias apiladas con
    `translateZ` para darle grosor + `Brillo`) o extruido con three (receta 3b).
  - Placa final de 1,2 s: degradé #120A22 → #24124A, logo + lema + flecha hacia abajo. Entra en 4 cuadros con
    desenfoque de 12 a 0 px (es la excepción a "solo transform y opacidad"), con boom.
  - Píldora: `control.md` §10 tiene descartado el "botón de CTA propio" y el ANALISIS dijo que no se lleva. Si Leandro
    ahora la quiere, va **en lugar del subtítulo** durante "haz clic" (dentro de y ≤ 1248), como hace Tiago con
    LEGENDAS en el 04.
- **Instalar / créditos:** nada (three solo para el logo extruido) / 0.

### 8. Subtítulo palabra por palabra con fantasma (lo más cerca que estamos)
- **Tiago:**
  - Blanco, palo seco bold, sin contorno ni caja, centrado en y 1188.
  - Mayúscula de 42 px (caja de 60). 3 palabras por bloque, 0,67 s cada uno.
  - La palabra nueva sube en 2 cuadros; las que faltan se ven como fantasma. Clave en #C2A7E1. El bloque queda fijo.
  - En el 04 y el 07 se apaga mientras está el título.
- **Ya tenemos:** `src/subtitulos.tsx` en modo "escribe" con fantasma, claves y cajas, configurado en `src/estilo.ts`
  (SUBTITULOS: tam 64, y 1198, fantasma 0,3, colorClave #C2A7E1, cajas #7C4DFF).
- **Ajustes:**
  - Bajar `tam` hasta que mida 54-66 px (la v1 mide 71).
  - Subida de 2 cuadros (hoy 3).
  - Apagarlo mientras esté el título gigante (receta 1) y cuando la placa ya muestre el texto (clase 7: "ocultá los
    subtítulos cuando entran las tarjetas").
- **Instalar / créditos:** nada / 0.

### 9. Look y color
- **Tiago:** set oscuro con luz violeta: brillo 0,22 (0,18-0,26), contraste 61 (53-68), saturación 49, temperatura +5.
  Gráficos violeta y lavanda. El tramo del dolor va en blanco y negro (saturación de la persona 24-32).
- **Ya tenemos:** la v1 da brillo 0,15 y contraste 40 (lo más lejos de Tiago), con temperatura -6,7.
  `FONDO.tinte` #5B2A9E a 0,18 (`estilo.ts`) y la LUT base del cliente en `public/base24/color`.
- **Falta:**
  - Curva de contraste en la base antes de Remotion: ffmpeg `curves`/`eq` o `lut3d` con un `.cube` propio, sobre
    `cuadros_base`. Proteger la piel con `maskedmerge` y las máscaras ya hechas.
  - Medir con `numeros.py` hasta llegar a brillo ≥ 0,18 y contraste ≥ 53.
  - Blanco y negro en el tramo del dolor.
  - La viñeta y el grano de heras quedan apagados: `control.md` §10 los descarta "por defecto".
- **Instalar / créditos:** nada (o `@remotion/effects` 4.0.530 con `angle`) / 0.

**Sonido de cada receta** (ya está en `public/sfx`): nota tonal en títulos y tildes (`nota_do/mi/sol/do5`), whoosh al
entrar la placa, golpe en el zoom y boom en la placa final. Tiago hace 11,4 por minuto, sin música.

## Prompts del curso para copiar (ya vienen en castellano en la guía; se adaptan los corchetes)

**A. Prueba técnica de 5 s (clase 8.1, tal cual).** Para el 06 hay que cambiar la maqueta por el recurso más difícil:
el título gigante detrás con plano abierto + la tarjeta que gira.
```
En este proyecto independiente de la clase 8.1, usa [VIDEO ORIGINAL]. Primero valida solo la técnica, antes de montar el anuncio completo.
Carga la skill remotion-best-practices instalada y las referencias de 3D pertinentes. Revisa la documentación de @remotion/three y la compatibilidad de las versiones con el proyecto. No instales dependencias en versiones en conflicto ni afirmes usar una skill ausente.
Crea una maqueta conceptual simple con piso, dos paredes, ventana, sofá y mesa, usando geometría real con Three.js / React Three Fiber y ThreeCanvas. Anima en función del cuadro de Remotion. Genera una prueba de 5 segundos que mueva la cámara, abra tres capas y las reúna en la misma sala. Incluye el marco achaflanado con el presentador centrado, sin quitarle el fondo.
Renderiza ese fragmento en un archivo de video y revisa volumen, oclusión, sombras, alineación de los planos y reproducción. No basta con mostrar un cuadro o solo el Studio. Usa geometría local simple y registra el tiempo observado; no compres modelos ni uses renderizado de pago. Presenta la prueba y cualquier limitación real antes de ampliar la edición.
Todas las animaciones deben depender de los cuadros de la composición. No uses CSS animations ni useFrame como reloj del movimiento.
Si la prueba no muestra geometría 3D real, profundidad y reconstrucción de las capas en el video renderizado, no la apruebes. Corrige la prueba corta antes de ampliar el proyecto.
```

**B. Muestra avanzada con 3D (clase 8.1): los bloques que valen para cualquier video.**
```
SKILLS Y EJECUCIÓN
Antes de implementar, carga la skill remotion-best-practices disponible y sus indicaciones pertinentes de creación, markup, animación y 3D. Revisa la documentación oficial y la compatibilidad de las dependencias. No afirmes que usaste una skill que no está instalada. Las skills orientan el trabajo; el video debe implementarse y renderizarse de verdad.
Para los objetos con volumen, usa Three.js / React Three Fiber integrado mediante el ThreeCanvas de @remotion/three. Anima la geometría, los materiales y la cámara en función del cuadro de Remotion. No uses animaciones independientes del reloj de la composición. No sustituyas la maqueta por una sola imagen girando.

CRITERIOS VISUALES
Usa luz, sombra de contacto, profundidad y oclusión coherentes. Mantén una única maqueta entre los estados; los muebles no deben cambiar de lugar entre tomas. Las etiquetas deben seguir asociadas a los objetos y legibles mientras la cámara se mueve. Evita atravesar la geometría y haz pausas cortas en las posiciones principales. La perspectiva tiene una función explicativa.
Usa íconos vectoriales animados y lettering corto que se construye junto con las capas. La voz sigue conduciendo; no pongas varios títulos compitiendo con los subtítulos.

MUESTRA, COSTO Y ENTREGA
Genera primero una muestra de 10 a 15 segundos que abarque [EL TRAMO MÁS DIFÍCIL]. Presenta también tres cuadros: antes, capas separadas y reconstrucción. No presentes cuadros estáticos como si fueran el render de la muestra.
Renderiza un MP4 de prueba y confirma que el movimiento aparece correctamente en el archivo, no solo en el Studio. Espera mi aprobación antes de aplicarlo al video completo.
Si hay un límite real de rendimiento, identifica la causa antes de cambiar el enfoque; no quites el 3D en silencio.
```

**C. Motion explicativo (clase 7): bloques 1 y 4, tal cual.**
```
1. ENTIENDE LO QUE SE DICE Y CONSTRUYE LAS ESCENAS
Analiza la grabación real y divide el contenido en bloques de ideas. Los gráficos deben explicar el contenido. No te limites a poner palabras grandes sobre el video.
[- "frase": qué se ve, dónde y qué hace — una línea por frase]
Sincroniza todo con lo que realmente se dice, sin imponer tiempos fijos de un guion escrito.

4. MOVIMIENTO E ÍCONOS
Crea íconos vectoriales relacionados con lo que se dice. Anima los propios elementos: trazos que se dibujan, días que se marcan, componentes que aparecen, checks que se forman y el resaltado de la tarjeta mencionada.
Combina entradas con opacidad, desplazamiento corto y escala suave, con aceleración y desaceleración naturales. Cambia la composición cuando cambie el tema, conservando el tiempo de lectura. Reduce el énfasis de las tarjetas que no se están explicando.
```
Y de la misma clase: "Si un archivo indicado no está accesible, dilo; no afirmes haber analizado lo que no abriste."

**D. Lettering en capas (clase 8.2): el bloque de profundidad.**
```
MOVIMIENTO CON PROFUNDIDAD
Crea paralaje entre fondo, texto, marco y presentador, con desplazamientos cortos y coherentes. Haz que las palabras pasen detrás del presentador y que pequeños resaltados pasen por delante del marco, usando oclusión real con las máscaras. El texto detrás del rostro no puede reaparecer indebidamente sobre él.
Usa máscaras de revelación, construcción por letras, ajuste de espaciado y transiciones de forma. Preserva caracteres, acentos y legibilidad. No crees eslóganes adicionales, cifras de rendimiento ni promesas de ventas.
Las animaciones deben tener preparación, entrada, permanencia y salida; deja tiempo para comprender el mensaje.
```

**E. Corregir sin rehacer (guía "Revisa sin rehacer").**
```
Ajusta solo estos puntos: 1. [INICIO–FIN]: [PROBLEMA] → [CAMBIO DESEADO]. Preserva la voz, la duración, la identidad y los fragmentos aprobados. No reconstruyas el proyecto ni abras una nueva dirección creativa. Genera vistas previas solo de las partes modificadas, incluyendo algunos segundos antes y después de las transiciones. Espera mi revisión antes de una nueva exportación completa.
```
```
El mismo problema volvió a ocurrir: [DESCRIBE]. Antes de intentar otro cambio, identifica la causa y propón la menor corrección posible. Preserva el resto de la edición y prueba solo el fragmento afectado.
```

**Frases de control (sueltas, para cualquier pedido a un agente):**
- "Renderizá ese tramo en video y revisá volumen, oclusión, sombras, alineación y reproducción. No basta un cuadro ni el Studio."
- "No presentes cuadros estáticos como si fueran el render de la muestra."
- "Los gráficos explican lo que se dice; no pongas solo palabras grandes sobre el video."
- "No sustituyas el 3D por una imagen girando, ni el recorte por un recorte rectangular o una foto congelada."
- "Si hay un límite real, identificá la causa antes de cambiar el enfoque; no saques el 3D en silencio."
- "No afirmes usar una skill o herramienta que no está; no prometas que funciona solo porque la skill está instalada."
- "Mostrá la prueba y cualquier limitación real antes de ampliar la edición; esperá mi aprobación."
- "No compres modelos ni uses render pago; si hace falta algo pago, decí el costo antes."
- "Todas las animaciones dependen del cuadro de la composición: nada de CSS animations ni useFrame."
- "Una inserción principal por vez; título, tarjeta e íconos no compiten por la misma zona."
- "No inventes resultados, cifras, plazos ni antes y después que no estén en la grabación."
- "No escondas defectos del recorte con brillo ni efectos."

## Lo que NO conviene copiar del curso (ya lo hacemos mejor o choca con lo aprobado)

| del curso | por qué no | lo nuestro |
|---|---|---|
| Recorte con `@remotion/video-matting` en el navegador (8.2) | calidad "tipo CapCut" (lo dice él): mentón y hombro comidos, glitch de un cuadro entre capas | Vision de macOS: `silueta.swift` + `instancias.swift` (micrófono sólido), alfa firme, 1205 máscaras ya hechas en `public/base24/mascaras` |
| Seguimiento de cara (`track-faces.swift`, 5-6) | el crudo del cliente es de trípode | `caras.json` + cámara calibrada en `camara.tsx` |
| Marco chico de 42 x 34 % abajo a la derecha y maqueta isométrica blanca (7, 8.1) | look de maqueta simple; el presentador queda chico y su mano pasa por detrás | la cara grande de Tiago (23 % del alto) y la placa solo cuando muestra algo |
| Muestra de 8 s del principio | no prueba lo difícil | muestra del tramo más difícil (la placa con las 4 tareas o el título detrás) |
| Cortes y transcripción de la IA (whisper-cli) | más flojo | `uniones.py`, `tartamudeos.py`, uniones parejas (heras §G2) |
| Subtítulo bajo del 05b (y 1420), píldora en y 1296, títulos en x 15-1065 | fuera de la zona de Reels | todo dentro de x 65-1015, y 270-1248 |
| "Sin música" | preferencia de Leandro: música baja | 12-16 LU debajo de la voz |
| `CameraMotionBlur` (heras §H lo usa) | descartado en `control.md` §10: mezcla planos en el corte y altera el color | `HtmlInCanvasMotionBlur` o el propio de John |
| Skills bono `meia-*` | no aportan (ver `Skills bono de la guia.md`) | las skills `edicion-*` |
| Codex / GPT-6 Astra | mismo stack | seguir con Claude Code + Remotion |
| Clones de la persona, burbuja de pensamiento | 1 de 9; objetos multiplicados por IA ya descartados | - |

## Orden de trabajo para la v2 (el de Tiago)
1. **Prueba técnica de 5 s, renderizada:** plano abierto con el título gigante detrás de la cabeza + tarjeta que gira
   en CSS 3D + desenfoque de movimiento con HtmlInCanvas. Entregar MP4 y 3 cuadros. Si se elige three, instalar
   primero y probarlo acá.
2. **Muestra de 15 s del tramo más difícil:** entra la placa, línea de tiempo y cámara virtual, 4 casilleros que se
   llenan, sale creciendo. Leandro la aprueba.
3. **Video entero en vista previa**, después exportar. Las correcciones van con el prompt E, rehaciendo solo el tramo.
