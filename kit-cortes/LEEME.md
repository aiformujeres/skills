# kit-cortes: auditar cada corte de un video editado

Para qué: antes de entregar un video, revisar TODOS los cortes y decir cuál está mal. Regla de Leandro (08/10/26):
**"los cortes tienen que ser perfectos; si queda mal, no lo pongas"**. Sirve para cualquier skill de edición.

## Cómo se llama

```
python3 ~/Claude-bases/kit-cortes/chequear_cortes.py VIDEO.mp4 --salida CARPETA \
    [--cortes cortes.tsv|json] [--voz voz.wav] [--texto palabras.json] \
    [--fuente audio_crudo --piezas piezas.json --desfase S] [--rapido] [--sin-separar] [--etiquetas x.json]
```

- **Modo a** (con `--cortes` o `--piezas`): audita esos cortes. Es el bueno: pasarlo siempre que la skill tenga la lista.
  Cortes: tsv/csv/txt (primera columna en segundos o mm:ss) o json (números, `[[t, desde, hasta]]`, `[{"t": ...}]`).
- **Modo b** (sin lista): detecta los cortes por imagen y deja `cortes_detectados.tsv` (corregible a mano para
  volver a correr en modo a).
- `--voz`: la voz sola ya cortada y alineada. Sin esto, separa la voz con demucs (~25 s; queda en la carpeta, caché).
- `--texto` (`[{"w","t","f"}]` en tiempo del video): nombra las palabras del borde y activa Whisper. Sin texto no hay Whisper.
- `--fuente` + `--piezas` (`[t_en_video, desde, hasta]` en tiempo de cámara) + `--desfase` (audio = cámara + S):
  resuelve las palabras dudosas mirando la grabación original.
- `--rapido`: sin Whisper ni caras.
- Se llama con `python3` común: si no tiene scipy, se re-ejecuta solo con el venv de demucs.

Sale: `informe.md` (tabla ✅/🟡/❌ por corte con el porqué), `pares_N.jpg` (20 pares por hoja), `audio_N.jpg`
(energía ±0,6 s + espectrograma), `cortes.json` (todas las medidas). **Código de salida 1 si hay algún ❌.**

## Qué mide cada fila

| columna | qué es |
|---|---|
| sale \| entra | última palabra antes y primera después (de `--texto`) |
| audio | reglas de energía de la voz alrededor del corte |
| texto | si Whisper oye entera la palabra del borde (y la fuente, si hay) |
| total | el peor de los dos |
| unión / aire | silencio entre la última voz y la siguiente; aire antes + aire después del corte |
| imagen | salto de cara (% del alto, veces el movimiento normal, escala). Solo informa: no cambia el veredicto |

## Umbrales y por qué (calibrados con la v2 de "La guerra del arte", Manu, 30 cortes, 8 malos conocidos)

Energía de la voz: ventana 5 ms, paso 2,5 ms.
**Piso por lado de cada corte** (08/10/26; antes era un solo piso = p2, y con tono de sala o residuo de demucs los
silencios quedaban 5-15 dB arriba y daban "palabra partida" falsa):
- Ruido local = lo más bajo del promedio de 30 ms entre 20 y 600 ms de ese lado del corte (silencio digital no cuenta).
- Sin pasar el ruido del otro lado + 6 dB (si un lado no tiene pausas, su mínimo es voz, no ruido).
- Acotado entre max(p2, voz típica − 35) y voz típica − 30 dB. Voz típica = p90 de la energía. p2 = percentil 2 sin
  ±20 ms de cada corte.
- En la v2 de Manu el tope (voz típica − 30) queda debajo del p2: el piso es el p2 de siempre y no cambia nada.
"Callado" = piso + 8 dB (con +6 las colas de aire daban unión 0 en cortes buenos). "Voz" = piso + 14.
Lo que suena a más de 21 dB debajo de la voz típica nunca es "voz" (piso ≥ voz típica − 35).
Tramos sobre callado separados por < 30 ms son uno; es voz si el tramo llega a +14.

❌ (rehacer o sacar):
- La voz cruza el corte (palabra partida).
- Unión < 0,05 s (buenos: mínimo 0,057).
- La voz entra < 20 ms después del corte: ataque comido (buenos: mínimo 0,035; malos 0,002-0,008).
- Voz > piso + 14 entre 8 y 25 ms a cualquier lado (los primeros 8 ms son el fundido).
- Pieza < 0,25 s: residuo de otra toma (caen sus dos cortes).
- Pieza < 0,6 s con el otro borde ❌: hay que sacar la pieza entera.
- Palabra del borde que ningún Whisper (large-v3, turbo; 2,5 s de contexto) oye entera, y la fuente con 0,4 s más sí
  la da entera: el corte se la come. "Entera" = parecido ≥ 0,9 (existe/existen pasa; residencia/resistencia no).

🟡 (escuchar o mirar):
- Unión > 0,35 s: pausa de estilo, ver si sobra.
- Posible chasquido: pico de agudos (> 2 kHz) ≥ 14 dB sobre la mediana de 50 ms, a ±150 ms del corte, sin voz después.
- Salto de volumen > 6 LU entre lados (buenos de la v2 llegan a 4,7).
- Palabra del borde que Whisper no oye entera y no hay `--fuente` para confirmar.
- Modo b: el defecto depende de dónde caiga exacto el corte (la imagen da el corte a ±1 cuadro, 33 ms; se prueban
  todos los puntos posibles: ❌ solo si todos dan mal).
- Modo b: corte "en voz" con evidencia de imagen débil (salto de cara < 5 % o < 5×, escala < 2 %, y diferencia de
  cuadros < 6× la mediana): suele ser foto o zoom, no un corte.

## Resultado en la v2 (08/10/26)

- Modo a (`--voz --texto --fuente`): los 9 malos ❌ (16, 21, 22, 23, 24, 25, 28, 29, 30). Buenos: 17 ✅, 4 🟡
  (6, 7, 17 por chasquido; 14 por chasquido + unión 0,39 s). Cero ❌ falsos.
- Modo a sin `--voz` (demucs) + `--texto --fuente`: los 9 malos ❌; buenos 19 ✅, 2 🟡 (7 y 14, chasquido). Cero ❌ falsos.
- Modo b (solo el video): detecta 26 de 30 cortes + 4 de más (quedan 🟡). Los 7 malos detectados, ❌.
  No detecta 12, 14, 27 ni 29 (el 29 es malo). 28 queda ✅ (sin texto no hay Whisper). Buenos: 14 ✅, 5 🟡 (4, 5, 7, 8, 9:
  dudas de ±1 cuadro).

## Resultado en otras skills con el piso por lado (08/10/26)

| prueba | ❌ antes → después | reales (hoja de audio) |
|---|---|---|
| v2 Manu (a, a con demucs, b) | 9 → 9, 9 → 9, 7 → 7 | idéntico, cero ❌ falsos |
| kruceros popa (voz demucs) | 14 → 3 | 2 claros: colas cortadas de golpe (7 "dos.", 10 "toallas"); 16 probable (la pieza arranca en medio de un ruido/respiración a -32 dB) |
| youtube muestra (crudo sin separar) | 5+2 → 3+2 | 4: 27,06 "previos.", 36,64 "Es", 40,87 "10%.", 74,34 "Ahora,"; dudoso 57,66 (cola a -45) |
| clipear podcast Manu | 100 → 42 | ~23 claros (voz a menos de 15 dB de la típica en el corte); ~18 dudosos a -40/-45 dB (cola suave o tono de sala) |
| heras anuncio agencia | 20 → 18 | 18 (cayeron 20 y 29: cola ya bajada a -45, como 19/22/23 que eran ✅) |

Detalle en `ESTADO.md`. Script anterior: `chequear_cortes.py.antes-piso-2026-10-08`.

## Límites (lo que NO ve)

- **Palabra comida sin silencio** (corte 28: "resistencia" sin "-tencia"): la energía no la separa de un corte bueno en
  una "s". Solo la ve Whisper, y solo con `--texto`; ❌ seguro solo con `--fuente`. Sin texto: no la ve.
- **Chasquidos**: el detector también marca respiraciones/labios en cortes buenos -> solo 🟡. Con voz separada por demucs
  desaparecen (los buenos y los malos).
- **Modo b**: cortes tapados por fotos o hechos en la misma toma sin salto de cara no se detectan (4 de 30 en la v2).
  Los defectos de pocos ms quedan 🟡 si no son claros en todo el cuadro. Mejor pasar la lista.
- Manos a mitad de gesto, tono, labios: no se miden.
- **Las hojas de pares se miran igual**, siempre: el veredicto es de audio; lo visual (salto de cara chico, mano cortada,
  foto que tapa) lo decide el ojo. Las hojas se leen con Read: 20 pares en una imagen.

Historia y pruebas: `ESTADO.md` y `pruebas/`. Versiones anteriores: `chequear_cortes.py.v1-2026-10-08`,
`chequear_cortes.py.antes-piso-2026-10-08` (piso único p2).

## Whisper sin prompt (10/10/26)
Con el PROMPT fijo, Whisper a veces descarta 2,5 s de voz clara y devuelve 0-1 palabra (M3-01 de AI for Mujeres: «tienda.» daba ❌ falso). Esos recortes se repiten sin prompt y queda lo que oiga más. Calibración Manu v2: mismos 30 veredictos. Backup: `chequear_cortes.py.antes-whisper-2026-10-10`.
