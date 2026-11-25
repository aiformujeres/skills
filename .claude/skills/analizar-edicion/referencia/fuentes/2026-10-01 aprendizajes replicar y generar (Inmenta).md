# Aprendizajes: replicar y generar un estilo sobre el 06 del cliente

01/10/26. Para la v2 del 06 en estilo @inmenta_digital. Sale de las pruebas John, Barsol, Casaubon comunicadores,
escena en capas, Heras (fluido y premium) y la v1 de inmenta.

## Qué se leyó

- **Entero:** las 21 memorias pedidas. John: `LEEME.md`; en `comparacion/` CRITICA, CRITICA_v2, CRITICA_v3, FLUIDEZ,
  LETRAS, PLAN v2, "v3 - medida", "video entero - medida", `numeros.txt`, `fluidez.txt`; en `v4/` el BRIEF, el PLAN v3
  (775 líneas), las 7 `comparacion/*/CRITICA.md`, `comparacion_v2/_audio/CRITICA_audio.md`,
  `aprendizajes/feedback-leandro.md` y `aprendizajes/investigacion.md`. Barsol: `LEEME.md`, `COMPARACION`,
  `v2/INTERFAZ.md`, `v4/INTERFAZ_v4.md`, `COMPARAR_v4/v5`, las 18 CRITICA de v4, v5 y v6 y los 5 `.md` de
  `v6/aprendizajes/` (v7 no tiene CRITICA ni aprendizajes). Casaubon: `LEEME.md`, `CONTROL.md`, `trabajo/control.py`.
  Capas: `LEEME.md`. Informe wow. Cruce y método. `edicion-heras` (SKILL, `aprendizaje/`, `referencia/`) y
  `edicion-casaubon` (SKILL). Inmenta: `LEEME.md`, `comparacion/BRIEF`, `comparacion/numeros.txt` y el ANALISIS.
- **Sin abrir (no se citan):** las 7 `John/v4/comparacion_v2/*/CRITICA_v2.md` (entran solo a través del PLAN v3, que
  las resume); en `John/v4/aprendizajes/` barsol, heras, casaubon-tella y devin-kruceros-clips; las `research_notes/` de
  la investigación; ninguna lámina .jpg; ningún script salvo `control.py`.
- Del material pedido se leyó el 100 % de los `.md`.

Rutas abreviadas:

| Sigla | Ruta |
|---|---|
| `mem/x` | `~/.claude/projects/-Users-lean-Desktop-el cliente/memory/x.md` |
| `J/` | `~/Downloads/Prueba estilo John - anuncio 06 2026-09-30/` |
| `B/` | `~/Downloads/Prueba estilo Barsol - anuncio 06 2026-09-30/` |
| `C/` | `~/Downloads/Prueba estilo Casaubon comunicadores - anuncio 06 2026-09-30/` |
| `capas` | `~/Downloads/Prueba escena en capas - anuncio 06 2026-09-30/LEEME.md` |
| `wow` | `~/Downloads/Investigacion - edicion wow 2026-09-30/reports/Salto de calidad en la edición.md` |
| `cruce` | `~/Downloads/Analisis de edicion - cruce y metodo 2026-09-29/2026-09-29-cruce-analisis-edicion.md` |
| `SH/` | `~/.claude/skills/edicion-heras/` |
| `SC` | `~/.claude/skills/edicion-casaubon/SKILL.md` |
| `I/` | `~/Downloads/Prueba estilo inmenta - anuncio 06 2026-10-01/` |
| `IA` | `~/Downloads/Inmenta Digital - analisis edicion 2026-09-30/ANALISIS - como hace los videos inmenta.md` |
| `B/.../0807` | `B/<versión>/comparacion/20260807_Dbvg-nZT6XL/CRITICA.md` (igual con 0814, 0822, 0824, 0902, 0928) |
| `J/v4/DELs` | `J/v4/comparacion/20241230_DELsB0tStDu/CRITICA.md` (igual con DPHY, DTCr, DTm1, DW1x, DZDq, DaAs) |

## En 5 líneas

1. Tener los recursos no es parecerse. Primero la escala (cara, texto, luz), después los recursos.
2. Fluido no es "menos cosas": es imagen que se mueve dentro del plano, un solo foco y palabras por corte.
3. Casi todo lo que corrigió Leandro lo mide un script: texto antes de la voz, rojo sobre rojo, zona segura,
   efectos fuertes o repetidos, texto sobre la cara, planos vacíos.
4. Casaubon salió a la primera con spec, pares antes del video y tarjeta de control. John y Barsol llevaron 4-5 vueltas.
5. Con un primer plano fijo, la mitad de la distancia es rodaje. El techo es "cabeza parlante muy bien editada".

---

## 1. Para replicar un estilo

### 1.1 El orden que funcionó

1. Paso 0 con él: qué graba el cliente y cuál es el techo del crudo, dicho antes de editar (`cruce` §5; `mem/copiar-estilo-medir-antes-de-mostrar`).
2. Análisis entero de la referencia, no solo un plan ("¿ya hiciste el análisis completo?") (`mem/casaubon-comunicadores-analisis`).
3. Partir del corte y la voz de la v4 aprobada ("quedó excelente") y no tocarlos (`J/v4/PLAN v3`, "No hacer").
4. Medir la escala con el mismo kit en la referencia y en nuestro render: cara en pantalla, alto de cara, texto en el cuadro, looks, movimiento, brillo (`J/comparacion/numeros.py`, `fluidez.py`, `letras/letras.py`).
5. Escribir el plan pantalla por pantalla antes de animar (`SC` paso 5).
6. Hoja de pares contra la referencia antes del render, mirada por uno mismo (`SC` paso 6).
7. Tarjeta de control en verde antes de mostrar (`C/CONTROL.md`; `J/v4/PLAN v3` C22).
8. Con el veredicto, comparar cuadro contra cuadro con cada video de la referencia: 8-14 pares y 4-6 tiras por video, un analista por grupo (`J/v4/BRIEF - cuadro a cuadro.md`). Leandro: "comparar frames con frames... ayudó mucho" (`B/v6/aprendizajes/chats-leandro.md`).
9. Volver a medir cada corrección con el mismo número que la encontró. En Barsol v5 tres cambios "hechos" del LEEME no se confirmaron (`B/v5/.../0807`).
10. Decirle en una línea qué se revisó (`mem/criterio-propio-medir-contra-referencia`).

### 1.2 Lo que dijo Leandro, qué lo causó y qué lo resolvió

| Prueba | Lo que dijo | Causa medida | Qué lo resolvió | Fuente |
|---|---|---|---|---|
| Heras v2 (28/09) | "algo donde se dan muchos celulares, eso queda muy feo" | clip de IA de celulares multiplicándose | volver a cara + flash + palabra; IA solo en sets y objetos | `SH/aprendizaje/correcciones.jsonl` |
| Premiere (29/09) | "el efecto whoosh... suena más fuerte, que no se entiende lo que dice" | whoosh a -0,7 dB del promedio de la voz | whoosh y riser -10 dB, golpes -8, resto -4 | `SH/referencia/video-nuevo.md`; `SH/SKILL.md` |
| Tanda el cliente (29/09) | "los subtítulos... están sobre su cara... tiene que estar abajo de su mentón" | subtítulo sobre la boca | subtítulo bajo el mentón | `SH/SKILL.md` |
| Tanda el cliente (29/09) | "me subió la imagen y se le cortó la cabeza" | `PIP_VENT` de 300 a 410 | se mueve el texto, nunca a él | `SH/SKILL.md` |
| Tanda el cliente (29/09) | "la música está bastante fuerte" | música 7-10 dB bajo la voz | 13,5 dB bajo la voz | `SH/SKILL.md` G |
| Tanda el cliente (29/09) | "son todos muy parecidos, dentro del estilo deberían haber matices" | 8 de 10 arrancan igual | un spec por formato, música distinta por video | `cruce` §3; `B/v6/aprendizajes/chats-leandro.md` |
| 06 fluido (30/09) | "se queda muy callado en partes... un intermedio... más criterio propio" | la misma pausa larga en todas las frases | pausas por lugar; v3 "mejoró muchísimo, me encanta" | `mem/criterio-propio-medir-contra-referencia` |
| 06 v3 (30/09) | "cuando dice 10 negocios se queda medio callado" | pausa de voz justo donde la música se corta | la voz solo pausa con música debajo; v4 "quedó excelente" | `SH/SKILL.md` G |
| Capas B (30/09) | "se me hace raro la parte de él adentro del cuadrado", "se ve transparente", "demasiado chico" | la cabeza afuera achicaba el recuadro a 620 de alto | descartado; capas solo en el plano abierto | `mem/prueba-escena-en-capas-06` |
| John nivel 3 | "está muy muy muy alejado a la referencia" | cara 99,6 % del tiempo y 518 px (John típico 13 %, 70-280 px); texto 4,3 % del cuadro (18-30 %); 4 looks (18-49); movimiento 2,8 (5,4-14,4) | v2: él al 50-60 % sobre 11 mundos, cara 271 px | `J/comparacion/CRITICA.md`, `numeros.txt` |
| John v2 | "está mejor, pero le falta mucho, lo siento medio flojo" | fondo quieto 87 %; 93 % de las palabras con el mismo gesto y congeladas; busto centrado que flota | CRITICA_v2 y música como la v4 de Heras | `J/comparacion/CRITICA_v2.md` |
| John v2 | "el hook se ve muy falso" | la IA redibujó la cara; labios al revés por el clip invertido | IA solo escritorio y mano, crudo real en la pantalla (0 créditos) | `mem/johnbucog-analisis-edicion` |
| John v2 | "se ve como muy sobrecargada, pero no fluida" | movimiento real en 9 % de cuadros (John 10-43); texto en 3+ lugares 30 % (John ~9) | v3: escenas en video, un bloque por plano, desenfoque | `J/comparacion/FLUIDEZ - por que no fluye.md` |
| John v2 | "en el original las letras son como más fluidas, no tan rígidas" | palabra en movimiento 17 % (John 42-85); recorrido al entrar 9 px (21-55) | v3: 56 % y 33 px | `J/comparacion/LETRAS - por que se ven rigidas.md` |
| John v3 | "Me encantó" / "las hace como a destiempo y una la ponen muy rápido" | "configurar" en 11,83 s en un json viejo; lo dice en 12,30 | transcripción nueva con `IDIOMA=es` + ataque por energía | `mem/texto-a-destiempo-verificar-tiempos` |
| John entero | "la mejor que hicimos... más fluido, que no se repita tanto los sonidos, la música está medio rara, algunos efectos medio raros" | 88 efectos, `impacto_grave` 18 veces; tres canciones pop y 7 s muda | v4: una sola música, 58 efectos de 18 sonidos, 3 analistas cuadro por cuadro | `J/LEEME.md` |
| Barsol nivel 3 | "se ve muy bien pero muy alejado a lo que te pasé; más similar y más fluido" | cara 25 % del alto (10-15); movimiento 1,3 (2,6-5,9); brillo 0,09 (0,15-0,36) | v2: movimiento 2,9, brillo 0,27 | `B/COMPARACION - nivel 3 contra Barsol.md`, `B/LEEME.md` |
| Barsol nivel 3 | "los textos siguen de una forma más orgánica" | arcos chicos lejos de la cabeza | texto que sigue la silueta | `B/v6/aprendizajes/chats-leandro.md` |
| Barsol v2 | "hay partes donde él habla y se escucha más tarde" | trim + concat por pieza: boca hasta 0,21 s atrás | cada cuadro del mismo mapa que la voz | `mem/video-y-voz-del-mismo-mapa` |
| Barsol v2 | "sobrepone rojo con rojo y no se distingue. No lo hace así el original" | 16 de 34 rojas con ΔE < 30 | set en penumbra, rojo sobre casi negro: 0 perdidas | `mem/rojo-sobre-rojo-medir-contraste` |
| Barsol v3 | "hiciste muchas cosas muy repetitivas... el texto rodeando la cabeza... veinte veces... y en algunas lo hiciste mal" | 11,4 por 30 s contra 2-4; gigantes 7,2 contra 2,2-4,2 | v4: reparto como Barsol + `revisar.sh` | `mem/copiar-estilo-no-repetir-recursos` |
| Barsol v4 | "mejoramos un montón" + "los efectos de sonido se repiten demasiado" + "el que está en el segundo 33 se ve muy mal" + "me gusta que sea prolijo visualmente como los originales" | 72 efectos en 50 s, el mismo golpe 20 veces; arco fijo con la cabeza en movimiento | v5: 27-33 efectos de 13 sonidos; arcos que siguen la cabeza | `B/LEEME.md` v5 |
| Barsol v5 | "mejoró una guasada" | | v6 con segunda vuelta de comparación | `mem/barsolmedia-analisis-edicion` |
| Casaubon | "está increíble. Arma un skill de esto" | spec del editor, pares antes del video, control 22 de 22 | skill `edicion-casaubon` | `mem/casaubon-comunicadores-analisis` |
| Inmenta | "¿hiciste un estilo que se parezca? me parece que no" y después "siento que le falta, que no se parece al original" | análisis + antes y después no eran el estilo; v1 con cara 27,7 % y fondo oscuro | este documento | `mem/inmenta-analisis-edicion`, `I/comparacion/BRIEF - cuadro a cuadro.md` |

### 1.3 Aprendizajes medidos (regla · número · fuente)

**Escala y encuadre**
- Medir la escala antes que los recursos: John v1 tenía anillo, roja detrás y golpes, pero la cara 99,6 % y 518 px (`J/comparacion/PLAN v2 - como acercarse a John.md`).
- Achicarlo acerca: a 50-60 % la cara pasó de 518 a 271 px y casi todo entró en rango (`J/LEEME.md` v2).
- Pero hay piso: con el recuadro a 620 de alto fue "demasiado chico" (`mem/prueba-escena-en-capas-06`).
- Cada corte cambia el tamaño x1,3 o más: la v5 de Barsol con x1,16 se leía como salto (`B/v5/.../0807`).
- Dos tamaños parecidos se ven iguales: 0,6 contra 0,74 da x1,23; usar 0,55 y 1,0 (x1,8) (`B/v6/.../0928` nueva 6).
- Subirlo para tener pecho: Barsol pone el 43 % del texto en ~430 px de pecho; la v5 tenía 140 px y 6 % (`B/v5/.../0928` nueva 1).
- Un busto que termina en degradé flota: taparlo con un objeto o cortarlo por el borde del cuadro (`J/comparacion/CRITICA_v2.md` §3).
- Techo de nitidez: escala real de 0,85-0,9; la cara llega al 93-106 % del crudo, el límite es el rodaje (`J/v4/aprendizajes/investigacion.md` #12).
- Cara mucho más clara que el fondo delata el recorte: 7,5-9 en los planos oscuros contra 1,48 de Barsol (`B/v6/aprendizajes/investigaciones.md` regla 34).

**Mundo, luz y movimiento**
- Fluido = movimiento real dentro del plano: John 10-43 % de los cuadros, la v2 9 % (`J/comparacion/FLUIDEZ`).
- Fotos de IA con zoom son una presentación: 87 % del fondo quieto en la v2 de John (`J/comparacion/CRITICA_v2.md` §1).
- Fondo y persona con la misma transformación se leen como zoom sobre una foto: separar capas con paralaje (`CRITICA_v2` §1).
- La cámara sigue el mismo sentido a través del corte: el zoom se daba vuelta en 5 cortes (`J/v4/DELs` corrección 1).
- Los fondos lisos esconden el movimiento: textura 6 contra 44 de John; grano σ 2-2,5 y textura de pared (`J/v4/PLAN v3` C17).
- Ningún tramo quieto de más de 10 cuadros: la v6 de Barsol tenía 6 planos con 11-17 (`B/v6/.../0822` nueva 5).
- Cada referencia con sus números: "cambiar de mundo solo por sección" y "contraste alto" de John no valen para Barsol (`B/v6/aprendizajes/john-devin-kruceros.md`).
- Brillo: Barsol v2 subió de 0,09 a 0,27 con su propio set limpio y cálido, sin IA (`B/LEEME.md` v2).

**Texto: tamaño, lugar y bloques**
- El texto ocupaba 4,3 % del cuadro contra 18-30 %; la blanca de 58 px contra cajas de ~176 (`J/comparacion/CRITICA.md` §2).
- Nada de casilleros fijos: 19 de 24 rojas caían en 3 lugares (`CRITICA` §3).
- Un bloque por frase, cerca de la cara: texto en 3+ lugares 30 % contra 9 % (`FLUIDEZ`).
- Bloques que se tocan: vecina a 0-3 px en John, 62 px en la v2 (`CRITICA_v2` §4).
- Jerarquía fija de tamaños: 88 / 132 / 220 / 380 px, dos pesos (`J/v4/PLAN v3` C30). Mínimo absoluto de Leandro: 40 px (`SH/SKILL.md`).
- La clave 1,6-2,8 veces el conector (`B/v6/aprendizajes/john-devin-kruceros.md` regla 18).
- Si no entra, se cambia de recurso: nada por debajo de 0,15 de la cara; PERMITIR quedó en 42 px (`B/v5/.../0902` nueva 3).
- Si un componente no entra, se cambia el encuadre del plano, no se esconde el texto (`mem/copiar-estilo-no-repetir-recursos`).
- Nada quieto sobre el pelo o la frente: 7 planos en la v5, 0 en Barsol (`B/v5/.../0928` nueva 2).
- Texto de adelante a 30-40 px de la caja de la cara y nunca en boca o mentón: 22 de 220 cajas la tocaban (`J/v4/PLAN v3` C10).
- Conector afuera de la gigante, 15-25 px arriba y alineado a su borde: estaba 96-100 % adentro (`B/v4/.../0928` corrección 4).
- Bloques alineados a 4 px o escalonados a propósito: 20-70 px de corrimiento (`B/v4/.../0807` corrección 6).
- En pantalla, la palabra que dice: "100% GRATIS" contra "gratuita" (`B/v6/aprendizajes/chats-leandro.md` regla 21).

**Texto: entrada, movimiento y tiempo**
- Palabras por corte, solo la clave animada: la v2 animaba 42 de 45 (`FLUIDEZ`).
- La palabra viaja con la escena y no se congela: de 17 % a 56 % en movimiento (`J/comparacion/v3 - medida contra John.md`).
- Estela direccional, no `blur()` parejo; peso 700 de base (`LETRAS`).
- Sin rebote: `outBack` se pasaba 5-7 % en tarjetas, pastillas y pines (`J/v4/PLAN v3` C23).
- Opaca desde el primer cuadro: había un cuadro fantasma en CLIENTES, MIL y CONVIENE (`J/v4/DTCr` corrección 4).
- Ningún texto antes de que lo diga: 40 de 167 palabras se veían más de 0,15 s antes porque el grupo entraba entero (`J/v4/aprendizajes/feedback-leandro.md` #2).
- Si la mezcla atrasa la voz 50 ms, se atrasan también el texto y los efectos (`J/v4/aprendizajes/investigacion.md` #4).
- Groq pone la primera palabra de una toma antes del corte ("Bencorde" 0,2 s antes) (`SC`, errores).
- Lectura: 13 cuadros con la clave entera antes del primer cuadro de salida, no del corte; ESCALAR quedaba 3 (`B/v6/.../0807` corrección 2).
- Cada línea visible 0,4 s o más; dos cosas a menos de 0,3 s se leen "muy rápido" (`C/trabajo/control.py`; `mem/texto-a-destiempo-verificar-tiempos`).
- Nunca voz sin texto más de 0,6-1,1 s: el plano 34 de Barsol v6 quedó 1,70 s vacío porque el arco no entró y no se dibujó (`B/v6/aprendizajes/john-devin-kruceros.md` #2).
- Si una palabra motiva el corte, el corte va en su ataque con la palabra puesta; si no, el texto entra al sonar (`J/v4/PLAN v3` C07).

**Texto y cabeza**
- Detrás de la cabeza: tapa 10-25 % de las letras, nunca la cara (`wow` técnica 1); máximo 40 % y solo palabras de 6 letras o más (`B/v4/.../0902` corrección 5).
- Números detrás de la cabeza no se leen: el "+50" quedó tapado (`wow`, "Qué no conviene").
- La palabra detrás va a la altura de la frente; arriba de la cabeza se lee "como un sombrero" (`J/comparacion/CRITICA.md` §5).
- Lo que toca la cabeza la sigue: distancia palabra-cabeza de 15 px o menos por plano; era 26-65 (`J/v4/DW1x` corrección 3).
- Anillo como John: cruza detrás a la altura de ojos o frente, palabras a los costados, frente vacío, nace detrás de la cabeza (`J/v4/DaAs`, "cuatro reglas").
- Letra del arco fija: al achicarlo a él, ESCALAR bajó de 88-93 a 51-65 px (`B/v6/.../0807` nueva 4).
- Nada girado 90°: 7 rojas así se leían "como el lomo de un libro" (`J/comparacion/CRITICA.md`).

**Color y contraste**
- Rojo solo sobre casi negro o claro; ninguna palabra con ΔE < 30 y la mayoría ≥ 50 (`mem/rojo-sobre-rojo-medir-contraste`).
- Medir también por luminancia (3:1): 60 de 102 bloques rojos estaban bajo 3:1 y `revisar.sh` los daba por buenos (`B/v6/aprendizajes/casaubon-plan.md` #3).
- Negro sobre rojo da 2,7:1 y no se lee; blanco da 6,8:1 (`B/v5/.../0902`).
- Sin halo de color: la luz roja de borde de 30-50 px era lo primero que delataba el recorte (`B/v4/.../0807` corrección 1).
- El blanco y negro va entero, él incluido, con contraste ≥ 0,20; con él a color quedó "apagado" (`B/v6/.../0824` nueva 7).

**Transiciones**
- Transición de 1-2 cuadros y la imagen asentada al siguiente: las nuestras 4 y 4, John 1 y 1 (`J/v4/DTCr` corrección 1).
- Un golpe dentro del mismo set tiene que cambiar el 45 % del cuadro o más: cambiaba 13-16 % (`J/v4/DTCr` corrección 2).
- Destellos con tope de brillo 0,6 y un solo cuadro > 0,8 en todo el video: había 19 (`B/v4/.../0822` corrección 2).
- Negativo solo sobre un plano con contraste, alternado a los dos lados del corte (`J/v4/DTm1` corrección 1).
- El plano que sale ya se mueve antes del corte: Barsol 16 / 47 / 80 px por cuadro (`B/v4/.../0807` corrección 2).
- No repetir el tipo: 12 barridos en 50 s contra 3 en todo un video de Barsol (`B/v6/.../0902` nueva 4).

**Repetición**
- Contar recursos cada 30 s contra la referencia y repartir como ella (`mem/copiar-estilo-no-repetir-recursos`).
- Palabras gigantes: 22 en 50 s contra 0-6 cada 30 s en John (`J/v4/PLAN v3` C20).
- Revisar el último cuadro de cada plano con y sin texto, no solo el de la palabra (`mem/copiar-estilo-no-repetir-recursos`).

**Sonido**
- Música 12-15 dB bajo la voz mientras habla (13,5 aprobado); a 7-10 "bastante fuerte", más baja "muy bajita" (`SH/SKILL.md` G; `feedback-leandro.md` #3).
- Medir música + efectos contra la voz: 11,8 LU la música sola, 8,0 con los efectos (`feedback-leandro.md` #3).
- Cada efecto se coloca por su pico: 25 de 58 sonaban más de 3 cuadros tarde, mediana 469 ms (`J/v4/aprendizajes/investigacion.md` #2).
- Recortar los archivos largos: el riser de 10 s y el tecleo de 4,5 s sonaban enteros (`J/v4/comparacion_v2/_audio/CRITICA_audio.md` #2).
- Los huecos de música callan también los efectos: caían 1,5 / 12,8 / -1,6 dB (`CRITICA_audio` #3).
- Techo contra la voz: golpes 6-8 dB abajo, whoosh 10 (`J/v4/PLAN v3` C14).
- Variedad: 5 usos como máximo, nunca dos iguales seguidos; la familia whoosh suena igual aunque rote (14 pares casi iguales) (`CRITICA_audio` #7).
- Cantidad: de 72 a 27-33 fue "mejoró una guasada" (`mem/barsolmedia-analisis-edicion`; `mem/copiar-estilo-no-repetir-recursos`).
- Los golpes, solo con archivos que pegan en los primeros 60 ms (`CRITICA_audio` #5).
- Hook sin música, pero con sonido en cada gigante (`CRITICA_audio` #8).
- La voz nunca hace pausa donde no hay música debajo (`SH/SKILL.md` G).

**Prolijidad y control**
- Zona segura x 65-1015, y 270-1248 en todos los cuadros y con el empuje aplicado: 26 % de las cajas quedaban afuera (`B/v6/aprendizajes/john-devin-kruceros.md` #1).
- Tarjetas, flechas y gráficos también van a la auditoría (`J/v4/PLAN v3` C29).
- Borde del crudo con rampa de 60 px: 133 cuadros con la mano cortada en recta (`J/v4/PLAN v3` C02).
- Render a 30 cps como el crudo: a 24, tirón en las manos 6 veces por segundo (`J/v4/PLAN v3` C31).
- Contadores con un solo número por cuadro (`J/v4/PLAN v3` C18).
- La tarjeta mide lo que Leandro ya marcó: `revisar.sh` no vio el plano vacío ni el botón que se salía (`B/v6/aprendizajes/casaubon-plan.md` #6).

---

## 2. Para generar

### 2.1 Máscaras de Vision
- Silueta: `SH/scripts/silueta.swift` (`VNSequenceRequestHandler`), 465 máscaras en 32 s, sin titilar (`mem/barsolmedia-analisis-edicion`).
- Usa `accurate`; Apple recomienda `balanced` para video: medir el borde entre cuadros (`wow`, chequeos).
- Suavizado: `B/trabajo/persona.py` pasa a WebP con alfa, 0,25/0,5/0,25 sin cruzar cortes, desenfoque 0,8 px (`wow`, tabla de reuso).
- Micrófono: Vision lo deja gris. `instancias.swift` con `VNGenerateForegroundInstanceMaskRequest` da persona + micrófono + brazo sólidos; una sola alcanza porque es trípode (`capas`; `mem/prueba-escena-en-capas-06`).
- Alfa firme: (a - 0,2) / 0,65. Un borde de pelo a medias contra la palabra blanca se ve "contorno de figurita" (`mem/prueba-escena-en-capas-06`; `J/v4/aprendizajes/feedback-leandro.md` #13).
- Sobre fondo claro: erosionar 2 px, fundir 1,5-2 px y pintar 0-3 px con el color de adentro; si no, línea gris de 2-3 px (`J/v4/PLAN v3` C09).
- `J/v4/persona_limpia.py` saca los dedos sueltos; falta la rampa de 60 px contra el borde del crudo (`J/v4/PLAN v3` C02).
- Cabeza: `J/v4/cabeza.py`, centro del tercio de arriba de la máscara, promedio de 3 cuadros (`J/v4/DW1x` corrección 3).
- Tropiezo: el seguimiento no puede pedir el cuadro del corte (promedio vacío, NaN, el arco desaparecía) (`mem/barsolmedia-analisis-edicion`).
- Manos: `I/trabajo/manos.swift` saca la punta del dedo con Vision para las palabras que salen de la mano (`I/LEEME.md`).
- Contorno de la silueta para texto: `contorno.py` (casco convexo de la máscara) (`mem/barsolmedia-analisis-edicion`).
- De la misma máscara salen clones, silueta blanca, contorno rojo y collage de recortes de su cara (`J/LEEME.md`; `B/v4/INTERFAZ_v4.md`).

### 2.2 Escena en capas en Remotion
- Base: video y máscara adentro de Remotion. Capas: fondo, detrás, persona, delante. Una sola cámara (`wow` técnicas 1-2).
- Geometría común: salida = (p - [cx, cy]) * s + [tx, ty], con [cx, cy] el centro de la cara (`B/v2/INTERFAZ.md`).
- Paralaje John v3: fondo 0,8, texto atrás 0,92, el cliente 1, escritorio 1,12, texto adelante 1,04 (`J/LEEME.md` v3).
- Paralaje Barsol v6: fondo 0,5, detrás 0,8, persona 1, delante 0,55 (`B/v6/aprendizajes/investigaciones.md` regla 24).
- Capas B: persona a 1,124, la coronilla tapa ~30 % de las letras desde y 293, empuje 3,5 %/s, foco al hablante (`mem/prueba-escena-en-capas-06`).
- Luz de la palabra sobre el pelo: 0,45 con borde ancho; el contraluz aprobado es 13 % (`mem/prueba-escena-en-capas-06`; `SH/SKILL.md` H).
- Costo: 0 créditos, medio día (`wow`).
- Tropiezo: `fuente.py` sin `FLUIDO=1` arma el corte viejo y pisa `cortes.txt` de la v4 (`capas`).
- Tropiezo: el empuje sube la gigante fuera de la zona (INFOPRODUCTOR hasta y 152): pivote en su borde de arriba o medir al final del empuje (`B/v6/aprendizajes/investigaciones.md` corrección 2).
- Tropiezo: Bloque y LineaPalabras se ajustan a la zona antes de la cámara del texto: dejarles margen (`mem/barsolmedia-analisis-edicion`).
- Tropiezo: si un componente no entra, no dibuja nada sin avisar: hace falta otro recurso de respaldo (`B/v6/.../0822` nueva 2).
- Tropiezo: un agente que precalcula archivos por cuadro mató un render; calcular en vivo si faltan (`mem/barsolmedia-analisis-edicion`).
- Tropiezo: un `str.replace` pisó dos componentes a la vez (`mem/barsolmedia-analisis-edicion`).

### 2.3 Desenfoque de movimiento propio
- `CameraMotionBlur` mezcla dos planos en el cuadro del corte: se hizo uno propio, 8 muestras con obturador centrado y recortado al plano (`mem/johnbucog-analisis-edicion`).
- Sumar copias con `plus-lighter` y opacidad 1/n deja escalones: peine cada n de 0,85-0,94 contra 0,48-0,71 en John (`J/v4/aprendizajes/investigacion.md` #1).
- `HtmlInCanvasMotionBlur` tiene el mismo problema (ídem).
- Arreglo: promedio corrido (copia k a opacidad 1/(k+1), mezcla normal), 1 copia si nada se mueve más de 4 px por cuadro, n = ceil(px / 2) hasta 24 (`J/v4/PLAN v3` C01).
- Con más de ~20 px por cuadro, 24-32 muestras o desenfoque direccional; si no, copias a rayas (`J/v4/DW1x` corrección 5).
- Render: la v3 de 20 s tardó ~10 min (cada cuadro dibujado 8 veces); el video entero ~25 min (`J/LEEME.md`).
- Para revisar rápido, la misma composición sin desenfoque (`JohnV3Nitido`) (`J/LEEME.md` v3).

### 2.4 Anillo 3D
- CSS 3D real: `rotateY` + `translateZ`, cara de atrás oculta, a la altura del pelo (`mem/johnbucog-analisis-edicion`).
- Ángulo por letra según su ancho real: con paso fijo se ve mal (ídem).
- Entra rápido (8° por cuadro con desenfoque) y frena de frente; letra de 150-260 px; elipse de ~380 x 140 inclinada 10-20° (`J/comparacion/CRITICA.md`; `CRITICA_v2` §2).
- La mitad de atrás va en la capa "detrás": la espiral de Barsol v3 mostraba las letras espejadas delante de él (`B/v4/INTERFAZ_v4.md`).
- Sigue la cabeza (`seguir` en `CamaraPlano`); la cabeza tapa 25 % como máximo ("de·icar" no se leía) (`J/v4/PLAN v3` C32).

### 2.5 Sets y escenarios
- Su propio set limpio, armado con las máscaras sin él, graduado cálido, con la luz precalculada (`luz_C.py`): Barsol v2, 0 créditos (`mem/barsolmedia-analisis-edicion`; `B/v2/INTERFAZ.md`).
- Ojo con el cálido: los estantes naranjas hicieron rojo sobre naranja; la v3 lo pasó a penumbra (`B/LEEME.md` v3).
- Sets de Nano Banana Pro con la luz del set horneada en él (tinte + borde ancho y suave): John v3, "me encantó" (`J/LEEME.md` v3).
- Sentado: el crudo corta los hombros desde y ≈ 1195; se prolongan en diagonal (`persona_v3.py`) y un escritorio tapa lo de abajo (`mem/johnbucog-analisis-edicion`).
- Tropiezo: la mesa generada tenía patas y se veía el vacío bajo el cuerpo; se usó el escritorio de otro set (ídem).
- Costo: imagen 2 créditos. John v2 ~16 (6 imágenes + 1 Wan); v3 ~19,5 (3 Wan 720p + 3 sets); video entero +4 (2 sets). Barsol nivel 3: 6 (3 escenas); v2: +8 (4) (`J/LEEME.md`; `B/LEEME.md`).

### 2.6 Escenas de IA en video (Wan)
- Wan 2.7 desde la imagen ya hecha: lápiz que escribe, edición corriendo, mapa con luz; los pines siguen el mapa con `seguir_mapa.py` (`J/LEEME.md` v3).
- Costo: 2,5 créditos por segundo a 1080p, 1,5 a 720p; 3 s a 720p = 4,5 (`mem/higgsfield-hooks-ia-sobre-material-real`).
- Escenas quietas siguen siendo fotos: las de Barsol v6 tenían 60-90 % de cuadros quietos (`B/v6/aprendizajes/john-devin-kruceros.md` #8).
- Íconos y palabras 3D: `nano_banana_pro` "on pure solid black background" y fondo afuera por brillo (`mem/higgsfield-hooks-ia-sobre-material-real`).
- Desde una imagen 1:1 devuelve 1:1. Los presets "IN THE DARK" y "3D RENDER" frenan: reintentar con `declined_preset_id`, no cobra (ídem).

### 2.7 Hooks con IA sobre material real
- John v1: `nano_banana` (celular en la mano con el cliente en pantalla) + `wan2_7` desde el cuadro real, invertido para terminar en él; 9,5 créditos (`mem/johnbucog-analisis-edicion`).
- `end_image` exige `start_image`: se genera el movimiento inverso y se invierte (`mem/higgsfield-hooks-ia-sobre-material-real`).
- Falló como "muy falso": la IA redibuja la cara, los labios van al revés y la mezcla de cuadros queda blanda (`mem/johnbucog-analisis-edicion`).
- Arreglo (0 créditos): IA solo para escritorio y mano; en la pantalla corre el crudo real (cover por alto) y la cámara entra en escala logarítmica y aterriza a escala 1 sin corte (`J/LEEME.md` v3).
- Con voz: `wan2_7` conserva el audio bit a bit; generar el TTS primero (0,9) y medir; tira al gris medio (8 % más claro o 24 % más oscuro); cuadro sin texto quemado (`mem/higgsfield-hooks-ia-sobre-material-real`).

### 2.8 Extender el plano
- John v1: crudo bajado 120 px con arriba y abajo reflejados y oscurecidos: "se ven como barras" (`J/comparacion/PLAN v2`).
- Casaubon: crudo nativo subido 116 px, abajo el mismo cuadro reflejado y oscurecido bajo la interfaz: aprobado (`C/LEEME.md`).
- Inmenta v1: crudo nativo bajado 300 px, arriba el mismo cuarto desenfocado (`I/LEEME.md`).
- Barsol: el degradé a negro desde el 64 % dejaba la franja de abajo 72 % negra; empezar en 80 % y llegar a negro en 88 % (`B/v4/.../0822` corrección 9).
- Al achicarlo, el borde vertical del crudo corta la mano (x ~158-173): fundido de 60 px u objeto delante (`B/v4/.../0928` corrección 2).
- `base.py` de Casaubon calcula escala y posición solo y avisa si la barbilla pasa de y 1040 (`SC` paso 3).

### 2.9 Mapa de video y voz
- Cada cuadro de salida sale del mismo mapa que la voz: crudo = a + (n/30 - o) + 0,0386 s de `start_time` del audio (`mem/video-y-voz-del-mismo-mapa`).
- Trim + concat por pieza atrasó la boca hasta 0,21 s; la boca medida con Vision dio demasiado ruido (r 0,1): verificar por cuadros (ídem).
- Scripts: `B/v3/trabajo/cuadros_v3.py`, `heras.py` (`lin.crudo`) e `I/trabajo/cuadros.py` (el mapa de la v6 de Barsol) (`I/LEEME.md`).

### 2.10 Mezcla de audio
- Base: la v4 aprobada. Hook sin música, 13,5 dB bajo la voz, ducking 4 dB, medios -3 dB, silencio antes del remate (`SH/SKILL.md` G).
- Uniones parejas (~0,12-0,16 s): a 0,34-0,43 s "los cortes no están tan fluidos" (`SH/SKILL.md` G2).
- Segundos hasta el pico de cada archivo: whoosh_rapido 0,72, whoosh_aire 0,71, impacto_whoosh 0,55, impacto_zoom 0,51, brillo_whoosh 0,45, whoosh_barrido 0,33, impacto_grave 0,05 (`CRITICA_audio` #1).
- Recortes: riser 8,2-10,07 s, tecleo 0-0,45, brillo 1,0-2,8; el motor de Heras ya lo hacía y `mezcla_v4.py` lo perdió (`CRITICA_audio` #2).
- Un efecto con `fin` suena solo de `t` a `fin` (antes sonaba el riser entero) (`SC`, errores).
- Una música desde el golpe del hook con 3 huecos antes de los remates, en vez de tres canciones (`J/LEEME.md`, video entero v2).
- La música termina en su propio quiebre; fundido final de 120 ms (`J/v4/PLAN v3` C42).
- Campana de -12 dB en 950 Hz a la música donde pisa la voz (`J/v4/PLAN v3` C43).
- Entrega a -14 LUFS, pico bajo -1 dBTP, sin negro al final (`J/v4/PLAN v3`, reglas globales).
- Licencia: Mixkit o Pixabay; las canciones de Casaubon tienen derechos (`mem/casaubon-analisis-edicion`).

### 2.11 Tarjeta de control
- `C/trabajo/control.py`: reparto de pantallas, ritmo, zona segura, texto antes o más de 0,45 s tarde, línea < 0,4 s, líneas a < 0,15 s, tamaños, efectos, texto en boca o mentón, contraste < 3:1, LUFS; cada uno contra los rangos de la referencia (`C/CONTROL.md`: 22 de 22).
- Lo que le faltaba a John y Barsol: tiempos texto-voz, contraste, cara, borde del crudo, bandas, picos y nivel de efectos, música + efectos, conteo por 30 s, `blackdetect`, `freezedetect`, `silencedetect`, `ebur128` (`J/v4/PLAN v3` C22).
- El control mide contra los cortes y el motor, no contra la misma transcripción que usa el plan (`mem/casaubon-comunicadores-analisis`).
- Mira todos los cuadros del plano con la cámara aplicada, no solo el último (`B/v6/.../0822` nueva 1).
- Suma "pieza del plan que no aparece en el render" (`medir_presencia.py`) (`B/v6/.../0822` nueva 2).

### 2.12 Pares antes de mostrar
- `pares.py` de la skill Casaubon: un cuadro por tipo de pantalla, referencia a la izquierda; mirarla uno mismo (`SC` paso 6).
- Para comparar: un cuadro por evento y uno cada 0,5 s, 8-14 pares, 4-6 tiras de 6-10 cuadros, todo medido; solo ffmpeg y PIL, sin render; borrar los cuadros (`J/v4/BRIEF`; `I/comparacion/BRIEF`).
- Agentes en paralelo: Barsol v2 tardó 23, 43 y ~50 min por agente y 8,7 min de render (`mem/barsolmedia-analisis-edicion`).
- Cuando los analistas se contradicen, se decide mirando las láminas y midiendo (`J/v4/PLAN v3`, contradicciones).

### 2.13 Render y disco
- Cada render o still copia `public/` (~419 MB) a `$TMPDIR`; 67 copias llenaron 25 GB. Bundle una vez y `rmSync` en un `finally` (`mem/remotion-llena-el-disco`; `mem/remotion-bundle-llena-el-disco`).
- Limpieza segura: solo carpetas `remotion-*` de más de 30-60 min (otra sesión puede estar renderizando) (ídem).
- `"sideEffects": ["*.css", "./src/fuentes.ts"]` en `package.json`; si no, la fuente sale en Times (`SH/SKILL.md` F).
- JPEG 95 y bt709: con JPEG 80 la letra de 64 px pierde 2,5 dB; leído como bt709 el rojo se corre ΔE 6-7 (`J/v4/PLAN v3` C45).
- Mac de 8 GB: renders de a uno, cuadros sueltos de a 4-6 (`B/v2/INTERFAZ.md`).
- Tiempos: Barsol niveles 2-5 min, v2 8,7, v4 5,4; Casaubon ~3 min; inmenta v1 70-140 s; premium de 15 s 1 min (LEEMEs; `mem/inmenta-analisis-edicion`).
- `palabras.py` del kit manda `IDIOMA=en` por defecto: usar la copia de Casaubon o `IDIOMA=es` (`mem/casaubon-analisis-edicion`).

---

## 3. Lo que se probó y se descartó

| Qué | Por qué | Fuente |
|---|---|---|
| Cabeza fuera del recuadro | "se ve transparente", "demasiado chico", "raro adentro del cuadrado" | `mem/prueba-escena-en-capas-06` |
| Hook con la cara redibujada por IA | "muy falso" | `mem/johnbucog-analisis-edicion` |
| IA sobre la persona (reescalar o reiluminar la cara) | choca con "IA solo en sets y objetos" | `J/v4/PLAN v3` I01 |
| Clip de IA de celulares multiplicándose | "queda muy feo" | `SH/aprendizaje/correcciones.jsonl` |
| Voz clonada en hooks | no la quiere | `SH/SKILL.md` |
| Rojo sobre naranja o rojo, halo rojo ancho | "sobrepone rojo con rojo y no se distingue" | `mem/rojo-sobre-rojo-medir-contraste` |
| Luz roja de borde alrededor de él | banda de 30-50 px que delata el recorte | `B/v4/.../0807` corrección 1 |
| Contraluz al 30 % o luz de borde fina | "contorno de figurita" | `SH/SKILL.md` H |
| Sumar copias con `plus-lighter` (8, 12, 24) | escalones; "con 24 se veía en franjas" | `J/v4/aprendizajes/investigacion.md` |
| `CameraMotionBlur` de Remotion | mezcla dos planos en el corte y altera el color | `mem/johnbucog-analisis-edicion`; `wow` |
| Texto a 1/3 de la cámara | pegado al vidrio: letras rígidas | `J/comparacion/LETRAS` |
| Rebote (`outBack`, damping < 12) | "dibujo animado", se lee como plantilla | `mem/prueba-remotion-anuncio-06`; `J/v4/PLAN v3` C23 |
| Fotos de IA quietas con zoom lento | 87 % del fondo quieto | `J/comparacion/CRITICA_v2.md` |
| Busto centrado que termina en degradé, con `drop-shadow` | flota y deja halo gris | `CRITICA_v2` §3 |
| Silueta de frente sobre color | "el ícono de perfil vacío" | `CRITICA_v2` §3 |
| Silueta magenta sobre negro | bloque recortado de costados rectos | `B/v4/.../0822` par 12 |
| Rojas giradas 90° | "lomo de libro" | `J/comparacion/CRITICA.md` |
| Anillo chato de 5-7 palabras | "una vincha o un subtítulo curvo" | `J/comparacion/CRITICA.md` |
| Rojas en 3 casilleros fijos | plantilla | `J/comparacion/CRITICA.md` §3 |
| Destellos que queman a blanco; negativo de un set oscuro | 0,76-0,98 de brillo; negativo lavado | `B/v4/.../0822`; `J/v4/DTm1` |
| 13 barridos iguales que pasan por negro | se gastan y el texto sale doble | `B/v5/.../0822` |
| Barrido con el borde estirado | rayas en el 35 % del cuadro | `J/v4/DELs` tira 02 |
| Tres cortes en 0,7 s en el hook | Barsol abre con un plano | `B/v4/.../0807` corrección 9 |
| Música al nivel de John (3-8 LU) | "bastante fuerte" | `J/v4/PLAN v3`, "No hacer" |
| Tres canciones pop, 7 s muda al arrancar | "la música está medio rara" | `J/LEEME.md` |
| 72-88 efectos, el mismo golpe 20 veces | "se repiten demasiado" | `mem/copiar-estilo-no-repetir-recursos` |
| Bajar la música para compensar efectos fuertes | se arregla en los efectos | `J/v4/PLAN v3`, "No hacer" |
| Subir la cámara para hacer lugar al texto | "se le cortó la cabeza" | `SH/SKILL.md` |
| Agrandar al cliente por encima de ~0,9 | se ablanda | `J/v4/aprendizajes/investigacion.md` #12 |
| Pausa larga pareja | "se queda muy callado" | `mem/criterio-propio-medir-contra-referencia` |
| Corte apretado (pausas de 50 ms) | prefirió más aire | `SH/SKILL.md` E |
| Sacar frases enteras o el CTA doble | pidió volver a ponerlas | `SH/aprendizaje/correcciones.jsonl` |
| Billetes junto a "$200.000" y un equipo que no es el suyo | puede leerse como promesa de ingresos (no verificado) y no es su equipo | `wow` |
| Números detrás de la cabeza | el "+50" no se leyó | `wow` |
| Viñeta y grano por defecto | Heras no los usa: solo con A/B | `wow`; `capas` |
| Fondo generado con IA en Barsol | "ya se descartó una vez": su propio set | `B/v2/INTERFAZ.md` |
| Mapas de profundidad, Beeble, edición generativa sobre el plano hablado, Video Relight (135 créditos por 15 s, solo web) | 8 GB, no corre en Mac, riesgo en cara y labios, caro | `wow` |
| Partir palabras largas por la caída de energía | adelantaba palabras que estaban bien | `SC`, errores |
| Botón de CTA propio | Meta pone el suyo; el de Barsol v6 se desbordaba | `SH/SKILL.md`; `B/v6/.../0928` nueva 1 |
| Reflejar arriba y abajo para el plano abierto | "se ven como barras" | `J/comparacion/PLAN v2` |
| Texto en perspectiva sobre la pared (inmenta v1) | la pared está de frente a la cámara | `I/LEEME.md` |

---

## 4. Aplicado a inmenta: la v2 del 06

### La v1 contra inmenta (kit sobre los mismos tramos)

Fuente: `I/comparacion/numeros.txt`.

| Medida | v1 | Inmenta (7 videos) | Lectura |
|---|---|---|---|
| Alto de cara | 532 px (27,7 %) | 236-357 px (12-19 %), mediana 283 | casi el doble |
| Centro de la cara en y | 989 | 689-972, mediana 829 | muy abajo |
| Brillo | 0,17 | 0,40-0,59 | la mitad de luz |
| Contraste | 41 | 56-75 | plano |
| Rojo menos azul (temperatura) | -2 | -0,1 a +48, mediana +25 | frío contra cálido |
| Letra mediana / máxima | 78 / 753 px | 32-124 / 145-356 px | la más grande es el doble de la de inmenta |
| Cuadro con texto | 1,45 % | 2,7-64 %, mediana 6,8 | poco texto |
| Textos a la vez | 1,28 | 1,35-4,92 | |
| Movimiento | 1,77 | 0,69-3,17 | en rango: no copiar la cámara de John o Barsol |
| Música bajo la voz | 14,2 LU | 6-17 (tutoriales 12-17) | bien |

Lo que la v1 ya tiene y se queda: el corte y la voz de la v4, 0 créditos, palabras por corte, 5 efectos distintos,
música a 14 LU, el loop, las fuentes de Google y la zona segura (ahora en todos los cuadros, no solo en el último).

Una contradicción a resolver con imagen: inmenta escribe la frase en el cuadro 0 y la voz entra a 1,4-2,9 s (`IA` §2),
pero la regla de Leandro es nunca texto antes de que lo diga. El hook se resuelve con el resultado a la vista, no con
texto adelantado.

### Checklist para la v2

1. [ ] Medir primero: cara 532 px contra ~283, brillo 0,17 contra 0,40-0,59, frío contra cálido. Eso es lo que "no se parece".
2. [ ] Avisar el techo en una línea: inmenta graba de día, en lugares claros y con gestos; el crudo es primer plano oscuro.
3. [ ] Achicarlo a cara ~280-310 px con la cara en y ~830, alternando tamaños x1,3 o más; no más chico ("demasiado chico").
4. [ ] Fondo claro y cálido: su cuarto armado con las máscaras y graduado (Barsol subió 0,09 a 0,27 sin IA) o set de Nano Banana Pro (2 créditos, con OK).
5. [ ] Borde del crudo con rampa de 60 px y algo que tape abajo; nada de busto en degradé ni barras reflejadas.
6. [ ] Resultado a la vista antes del s 3 sin texto adelantado: la apertura del antes y después, si la aprueba.
7. [ ] Un tratamiento por frase y nunca dos iguales; contar recursos cada 30 s contra los 10 de inmenta.
8. [ ] Palabras por corte; solo anima lo que nace de un gesto (la mano: 4 cuadros con estela direccional).
9. [ ] Texto anclado a la escena (100 % de la cámara); zona segura medida en el cuadro más acercado de cada plano.
10. [ ] Escala de inmenta: clave al doble, conectores al 35-45 %; títulos de 150-360 px (la letra más grande de la v1 mide 753); palabra del pecho de 55 px o más.
11. [ ] Detrás de la cabeza solo palabras de 6 letras o más, tapadas 25 % como máximo; el 50 va adelante o al costado.
12. [ ] La máscara se prende cuando la cabeza está fuera de la zona del texto (truco del 01 de inmenta).
13. [ ] Lo que toca la cabeza la sigue (`cabeza.py`); nada quieto sobre pelo, frente o cara; 30-40 px de aire.
14. [ ] La palabra que dice: "Latinoamérica", no "LATAM".
15. [ ] Tiempos con transcripción nueva (`IDIOMA=es`) y ataque por energía: nada antes de la voz, 0,4 s mínimo, 0,7-1,1 s de frase completa antes del corte.
16. [ ] Contraste por luminancia 3:1 o más: el amarillo #fce877 y el blanco sobre un fondo claro hay que medirlos.
17. [ ] Blanco y negro entero, él incluido (contraste 0,20 o más); el color vuelve en un cuadro con su clic.
18. [ ] Cortes secos o escondidos detrás de algo grande (letra opaca de 2 cuadros por el lado libre); sin destellos ni barridos.
19. [ ] Sonido: pocos efectos, cada uno por su pico, 8 dB o más bajo la voz, sin repetir; hook sin música; los huecos callan los efectos.
20. [ ] Prolijidad: alfa firme, micrófono por instancias, sin dedos sueltos, borde sin gris sobre claro; verificar con un anuncio real la columna derecha (x > 888 desde y 845).
21. [ ] Proceso: cuadro contra cuadro con los 10 (BRIEF hecho), tarjeta con los rangos de `numeros.txt`, pares antes del render, render con OK y bundle borrado.
22. [ ] Lo que es rodaje (gestos, pared libre, plano abierto) va a la lista de tomas de `IA` §6, no a IA sobre su cara.
