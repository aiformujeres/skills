# Estado: calibrar chequear_cortes.py (08/10/26)

Tarea: calibrar `chequear_cortes.py` para que su veredicto sea confiable, sumar modo sin lista de cortes y escribir
`LEEME.md`. Verdad de referencia: `~/Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-03 Manu estilo Mateo/control/cortes/ESTADO.md`.
Esa carpeta de Manu SOLO SE LEE (otro agente la está editando). Las pruebas van en `~/Claude-bases/kit-cortes/pruebas/`.

## Hecho

- Copia de la v1: `chequear_cortes.py.v1-2026-10-08`. Script nuevo escrito y probado (ver "Probado" abajo).
- Exploración (scripts en `pruebas/exploracion/`, se corren con `~/.local/share/demucs-venv/bin/python`):
  explora5.py (uniones con distintos umbrales), explora9.py (agudos en el borde + chasquidos), det.py (detección por
  cuadros), cara.py (salto de cara con mediapipe), clasif.py, explora7/8 (fuente).
- Voz separada con demucs del audio del video v2 (tarda 22 s): `pruebas/v2/voz_separada_demucs.wav`.
  Diferencias de cuadros de la v2 (96x170): `pruebas/v2/dif_cuadros.npy`.
- Insumos de la v2 (leer, no tocar): video `salida/2026-10-08 ... v2 fotos Pinterest.mp4`; cortes
  `control/cortes/v2/cortes_v2.json`; voz cortada `trabajo/tmp/v2_antes-cortes/voz.wav`; texto
  `trabajo/tmp/v2_antes-cortes/palabras_linea.json`; piezas `trabajo/tmp/v2_antes-cortes/piezas.json`
  ([t en la línea, desde, hasta] en tiempo de cámara); fuente `trabajo/voz.m4a` con desfase +6,6445 s (audio = cámara + 6,6445);
  Whisper de la fuente ya hecho: `trabajo/palabras/voz_large.json`. Caras mediapipe ya calculadas: `control/cortes/v2/mp_cara.npy`.

## Hallazgos (importantes para el informe)

1. La lista de malos tiene dos etiquetas corridas. Las piezas de ESTADO van numeradas desde 0 (pieza k está entre el corte k
   y el k+1):
   - "20 (fin pieza 20)": la pieza 20 termina en 62,495 = **corte 21**, no el 20. El corte 20 (57,59, "vida. | Lección
     número cuatro") está limpio por energía.
   - "29/30": los dos chasquidos (81,215 y 81,245) y "Este" comido son del **corte 30**. El 29 (80,82) está limpio; solo
     cae si se marca la pieza corta "Punto." (0,505 s) que tiene el otro borde mal.
   - El **corte 22** pega con la pieza 21 (0,18 s, residuo de otra toma; el arreglo la borra). Marcarlo ❌ es acierto real.
   - El **corte 24** está limpio en el borde ("No | lo cambies", unión 0,08 s): solo cae porque la pieza 23 (0,375 s,
     "que"+"No") arranca pegada. Hace falta la regla de pieza corta.
2. Piso: p2 de la energía (ventana 5 ms, paso 2,5 ms) sin ±20 ms de cada corte. Voz cortada: -43,8 dB. Voz separada con
   demucs: -37,7. Audio del video con música: -30,8 (inservible: la música tapa las uniones, hay que separar la voz).
3. Umbral "callado" = piso + **8** (no +6): con +6 el corte 8 (y el 7 con demucs) dan unión 0 por colas de aire de 6-10 dB.
   Voz = piso + 14. Tramos sobre callado unidos si el hueco es < 30 ms; voz = tramo con pico ≥ +14.
   Con +8, en los 21 buenos: unión mínima 0,057 s; mediana ~0,10. Malos: 16 y 21 = 0 (voz cruza el corte), 23 aire_entra
   0,008, 30 aire_entra 0,002-0,004, 25 sale con voz (+30 dB entre 8 y 25 ms antes). Funciona igual con voz.wav y con demucs.
4. Reglas que separan bien (❌): unión < 0,05 s; aire de entrada < 0,02 s (bueno mínimo: 0,035, corte 13); nivel entre 8 y
   25 ms a cualquier lado del corte > piso + 14; pieza < 0,6 s con el otro borde ❌ (da 22, 24, 29); pieza < 0,25 s.
5. Lo que NO separa (dejar como 🟡 o sacar):
   - Corte 28 ("resistencia" sin "-tencia", -40 dB): ni energía, ni agudos, ni sonoridad, ni la fuente por energía lo
     distinguen de buenos (7, 9, 18, 26 cortan igual en una "s"/aire). Solo Whisper: large oye "residencia", turbo "recién".
     Plan: palabra del borde (de --texto) que ningún modelo oye exacta = 🟡; ❌ si con --fuente/--piezas la misma zona con
     0,4 s más de fuente sí se oye exacta. (Pressfield en el 15: la fuente también da "Prefi" -> no se marca.)
   - Chasquidos: detector de agudos (HP 2 kHz, 2 ms: ≥ 14 dB sobre la mediana de 50 ms, subida en < 4 ms, sin voz 6-30 ms
     después) encuentra los del 30 (-106, -78 ms) pero también 6, 14, 17 (buenos). Con demucs desaparecen. -> solo 🟡.
   - Tono (F0): cambia solo entre frases (+7 a +11 st en buenos). Solo informativo.
   - Tiempos de Whisper en la fuente: ±0,1-0,3 s, no sirven para ver palabras partidas.
6. Modo sin lista (cuadros): picos de |dif| > max(3 × mediana15, 4) encuentran los 30 cortes ±1 cuadro, más 35 de más
   (fotos y zooms). Filtro por salto de cara (mediapipe: nariz y ojos / alto de cara, contra el movimiento de alrededor):
   salto ≥ 3 % y ≥ 3 × el movimiento normal, o escala ≥ 2 %, o cara que aparece/desaparece -> queda 26/30 (pierde 30,33;
   33,63; 71,97; 80,81) con 4 de más (21,29; 47,45; 66,70; 86,45), que caen en voz. Plan: si la evidencia de imagen es
   débil (salto < 5 % o < 5× y escala < 2 %), un ❌ por "voz en el borde" baja a 🟡 "posible corte en voz (solo imagen)".
   El aire no sirve para detectar uniones (con demucs se borra la muesca del fundido).

## Probado (08/10/26, segunda sesión)

Script nuevo `chequear_cortes.py` con el diseño de arriba + `LEEME.md` + acceso `~/Trabajo/2 Recursos/Material de edición/2026-10-08 kit cortes`.
Pruebas en `pruebas/v2/`: `a/` (modo a, voz.wav + texto + fuente), `a_demucs/` (modo a sin --voz), `b/` (solo el video),
`tsv_sin_separar/` (lista tsv mm:ss, --sin-separar, --rapido), `eval.py` y `eval_b.py` (comparan con la verdad).

- Modo a con voz.wav + texto + fuente: 9/9 malos ❌ (16, 21-25, 28, 29, 30). Buenos 17 ✅, 4 🟡 (6, 7, 17 chasquido; 14 chasquido
  + unión 0,39). 0 ❌ falsos. Con demucs en vez de voz.wav: 9/9 ❌, 19 ✅, 2 🟡 (7, 14 chasquido).
- Modo b (solo video): 26/30 detectados + 4 de más (🟡). Malos detectados 7/7 ❌; 29 no se detecta; 28 ✅ (sin texto no hay
  Whisper). Buenos 14 ✅, 5 🟡 (4, 5, 7, 8, 9: dudas de ±1 cuadro).

Cambios contra el diseño, medidos:
- Aire de SALIDA < 20 ms no es regla (daba ❌ falso en 5 y 7: 13-15 ms). Solo aire de entrada; la salida la cubre el nivel a 8-25 ms.
- LU: umbral 6, no 4 (buenos 6 y 15 dan 4,5-4,7).
- Whisper por LADO: recorte [c-2,5, c+0,4] para la palabra que sale y [c-0,4, c+2,5] para la que entra; la fuente con la misma
  forma (0,4 s más de la toma original). Con recorte simétrico ±2,5 turbo "completa" resistencia por contexto; con ±1,2 Whisper
  se come palabras enteras al empezar (falsos en 3, 17, 30). "Oída entera" = parecido ≥ 0,9 (existe/existen y quisiera/quisieran
  pasan; residencia/resistencia no). Exacta daba ❌ falsos en 1 y 5.
- Sin --texto no se usa Whisper: comparar large vs turbo pegado al corte ponía 🟡 en casi todos los buenos.
- Modo b: el tiempo de audio sale de la imagen a ±1 cuadro, y con (p-0,5)/fps los buenos 4, 5, 7, 8, 9 daban "voz cruza".
  Se prueban todos los puntos entre p/fps-34 ms y p/fps+12 ms: ❌ si todos dan mal, 🟡 si alguno da limpio.
  Evidencia fuerte de imagen también si la diferencia de cuadros ≥ 6× la mediana (si no, el 16 bajaba a 🟡; los 4 de más dan ≤ 4,4×).
- Imagen solo informa (no cambia el veredicto). Manos y tono no se miden.

## Falta

1. Probarlo en un mp4 aprobado de otra skill (buscar en `~/Desktop/el cliente/clientes/*/03-produccion` o `~/Claude-bases/*Casaubon*`),
   modo b: ver cuántos 🟡/❌ falsos da en un video que no es de Manu (la calibración es de un solo video).
2. Conectarlo a las skills de edición (que pasen la lista de cortes, la voz y el texto: modo a es mucho mejor que el b).

## Conexión a skills (08/10/26, agente heras/tiago/inmenta)
- edicion-heras: conectada. `scripts/cortes.py` (nuevo; lo usan también tiago e inmenta) + `heras.py` deja `tmp/piezas.json` exactas; SKILL.md pasos 5b, 7, C.6, sección G3 y Verification. Prueba: entrega "Anuncio agencia - musica A beats" (motor de 28/09, `pruebas/heras/`): 32 cortes, 12 ✅, 0 🟡, 20 ❌ reales (la voz suena a -10/-30 dB hasta el corte: motor viejo sin cola, colas comidas; ej. 5,33 "servicio.", 9,93 "guiones,", 12,38 "campañas", 7,13 "ti." comido según Whisper+fuente).
- edicion-tiago: SKILL.md con sección "Cortes" y pasos 3 y 13 (usa `cortes.py --motor V`). Prueba pendiente (ver `pruebas/PENDIENTE-conexion-skills.md`).

## Conexión a skills (08/10/26, agente kruceros/youtube/clipear/gael)
- Puente nuevo `auditar_piezas.py`: piezas [t, desde, hasta, crudo] -> chequear_cortes.py modo a con --piezas/--fuente/--voz/--texto; varios crudos = fuente única; `--aparte` para bordes de relleno; `--cortes-extra`.
- edicion-kruceros: conectada. `editar.py` (`control_cortes`) y `editar_broll.py` auditan al final y salen con código 1 si hay ❌; SKILL.md paso 8b + Verification. Prueba (`pruebas/edicion-kruceros/`, re-render del spec popa aprobado): 18 cortes, 1 ✅, 3 🟡, 14 ❌, casi todos FALSOS a ojo: la voz de demucs deja residuo de -51/-58 dB en los silencios y el piso p2 da -63 -> "voz cruza" (ej. corte 5, 9,676: voz termina -0,09 y entra +0,05).
- edicion-youtube: conectada. `scripts/control_cortes.py` (nuevo) + SKILL.md paso 4, tabla, Verification. Prueba (`pruebas/edicion-youtube/`, muestra-final aprobada): 12+2 cortes, 5+2 ❌; dos con Whisper+fuente ("previos." 27,06; "Es" 36,64; "Ahora," 74,34) pueden ser reales; los demás sospechosos de lo mismo (voz.wav es audio crudo sin separar, piso -57).
- clipear-podcast: conectada. `verificar.auditar_bordes` (usa Voz/fallas del kit) + `cortes.py lista` (código 1 si hay ❌) + `cortes.py auditar <spec> <lista.md>`; SKILL.md paso 8 + Verification. Prueba (`pruebas/clipear-podcast/`, lista v2 de Manu): 100 ❌ de 147 bordes: FALSOS en su mayoría, el podcast tiene tono de sala -55/-43 dB y el piso p2 da -70. Falta separar voz (demucs por clip) o un piso que aguante ruido.
- edicion-gael: no corta voz (voz aprobada entera, "ni re-cortar"): no se tocó.
- PENDIENTE: el piso p2 + 8/14 dB no generaliza a material con ruido de fondo. Ver `pruebas/PENDIENTE-kruceros-youtube-clipear.md`.

## Conexión a skills (08/10/26, agente casaubon/franja)
- edicion-franja: conectada. `franja.py` (`controlar_cortes` al final del render: frena antes de registrar música y de la copia del celular; `--solo-cortes` para un render hecho) con `--piezas` (tramos), `--voz voz_comp.wav`, `--texto`, `--fuente` = video original, desfase 0. SKILL.md "Cortes". Prueba (`pruebas/edicion-franja/`, clip 05 del Podcast 28, entrega 05/10, spec_v2): 15 cortes, 6 ✅, 9 ❌. Claros: 24,53 «no. | el» (ataque comido), 27,14 «porque | es» (voz a -15 dB hasta el corte), 48,08 «limitado,» (Whisper + fuente). Otros (38,77 «formar | parte») pueden ser tono de sala: mismo PENDIENTE del piso.

## Resultado del agente casaubon/franja (08/10/26, llegó al chat viejo después del traspaso)
- casaubon y franja conectados y frenan con ❌ (control.py código 4; franja.py --solo-cortes para auditar un render hecho).

## Conexión a skills, cierre tiago/inmenta (08/10/26)
- edicion-tiago: probada sobre la vuelta 11 aprobada del 06 (`pruebas/tiago/`, motor06 = clon del 06): 22 cortes, 12 ✅, 2 🟡 (6, 14: chasquido), 8 ❌. Verificados a mano con `audio_N.jpg` + energía del crudo en cada borde:
  - REALES (4): 5 (8,52 "clientes | y": unión 37 ms, "y" pegada; el ataque no se come), 8 (13,46 "campañas, | implementar": cola de "campañas" cortada ~30 ms mientras bajaba; "implementar" NO está comida: Whisper alucinó «Si no, no, no...»), 10 (19,35 "en | Latinoamérica": la "n" sostenida de "en" cortada en seco), 18 (40,53 "asesoría | 100%": cola de "asesoría" cortada, unión 42 ms).
  - DUDOSOS / probablemente FALSOS (4): 9 (14,77 "que | me"), 11 (21,34 "Unidos. | Y") y 22 (48,26 "saber, | haz"): lo que "cruza" el corte es aire/respiración a -55/-60 dB en el crudo, justo sobre el umbral (piso + 8/14); 21 (47,14 "campañas. | Así"): el corte saca solo 20 ms de pausa (crudo 76,94→76,96); el ❌ de Whisper sobre "campañas." no tiene base (video y fuente casi iguales).
- edicion-inmenta: conectada. SKILL.md paso 2 (solo audio), paso 11, sección "Cortes" y Verification; `scripts/render.sh` lo corre al final del entero (no en MUESTRA) y sale con código 1 si hay ❌ (copia `render.sh.antes-cortes-2026-10-08`). Prueba sobre la v8 aprobada (`pruebas/inmenta/`, primeros 21,4 s, mismo motor): 10 cortes, 5 ✅, 1 🟡 (6), 4 ❌ = los mismos 5, 8, 9, 10 de tiago (mismo corte de voz; correlación 0,72 con la música, desfase 0). Hojas de pares sin saltos raros.
- Conclusión: el corte del 06 aprobado tiene 4 defectos reales chicos. Falsos posibles en tomas con aire/respiración cerca del umbral (mismo problema de piso que kruceros/clipear, más leve).

## Piso por lado del corte (08/10/26, agente recalibración)
Problema: piso único = p2 de la energía. Con tono de sala o residuo de demucs los silencios quedan 5-15 dB arriba y
pasaban "callado" -> "voz cruza" falsa (kruceros 14 ❌/18, clipear 100/147). Copia: `chequear_cortes.py.antes-piso-2026-10-08`.

Regla nueva (en `Voz.pisos`, constantes RUIDO_SUAVE, OTRO_LADO, VOZ_PCT, PISO_MIN_VOZ/PISO_MAX_VOZ): piso por lado del
corte = ruido local (mínimo del promedio de 30 ms entre 20 y 600 ms de ese lado; silencio digital no cuenta), sin pasar
el del otro lado + 6 dB, acotado entre max(p2, p90 − 35) y p90 − 30 (p90 = voz típica). Callado +8 y voz +14 sin cambios.
`cortes.json` suma `piso_sale_db` / `piso_entra_db`; la hoja de audio dibuja las líneas de cada lado.

Probado y descartado (scratchpad, harness con la voz de cada prueba): piso global por percentil (p10-p20), mínimo
estadístico de 1 s (rompe el 16 de la v2), piso solo voz − K (K=30 da bien kruceros y youtube pero se come 5 colas
reales de heras: 15, 20, 24, 27, 29), piso local por lado sin "otro lado + 6" (lado sin pausas da piso de voz, misma pérdida
en heras), mínimo de los dos lados (el lado de silencio digital de clipear tira el piso abajo: 84 ❌).

Resultados (carpetas *_piso / informe_piso / control_piso al lado de las viejas):
- v2 Manu: a, a_demucs y b IDÉNTICOS a antes (mismos t/audio/total en cortes.json): 9/9 malos ❌, 0 ❌ falsos
  (`pruebas/v2/correr_piso.sh`, `a_piso/eval.txt`). En la v2 p90 − 30 < p2: el piso sigue siendo el p2.
- kruceros popa: 14 → 3 ❌ (`edicion-kruceros/correr_piso.log`). Hoja: 7 "dos." y 10 "toallas" = cola a -40 cortada de
  golpe (reales); 16 = la pieza arranca en medio de un ruido/respiración a -32 dB (probable).
- youtube: 5+2 → 3+2 ❌ (`edicion-youtube/correr_piso.log`). Reales: 27,06 "previos.", 36,64 "Es" (Whisper+fuente),
  aparte 40,87 "10%." (sonido a -25 hasta el corte), aparte 74,34 "Ahora," (Whisper+fuente). Dudoso: 57,66 (cola a -45,
  12 dB sobre el ruido). Salen de ❌: 31,10 "breve." (✅) y 53,99 (🟡 Whisper).
- clipear podcast: 100 → 42 ❌ (`clipear-podcast/auditar_piso.log`). ~23 claros (a 8-25 ms del corte suena a menos de
  15 dB de la voz típica); ~18 dudosos a -40/-45 dB (15-21 dB debajo de la voz: cola suave o tono de sala de -43). Sin
  hoja de audio propia en la skill; hoja armada aparte para mirarlos (energía ±0,4 s, todos con voz o ruido pegado al corte).
- heras: 20 → 18 ❌ (`heras/control_piso.log`), los 18 reales en la hoja (voz de -14 a -35 dB hasta el corte; 3 por
  Whisper+fuente). Salen 20 "nadie." y 29 "abajo": cola ya bajada a -45 al cortar, igual que 19/22/23 que eran ✅.
Pendiente: escuchar los ~18 dudosos de clipear y el 57,66 de youtube para saber si hace falta subir PISO_MIN_VOZ
(32 los saca pero pierde 15, 24, 27 de heras, que son reales).
