# T5 · cuadros globales 924-1209 (E21-E26), composición `T5`

Entrada propia: `src/v2/tramos/T5/index.ts` (no toca Root.tsx). `T5.tsx` exporta `T5`, `INICIO` (924) y `DUR` (286).
Tiempos y 7 efectos (uno de cada uno): `T5.tramo.json`. 1205-1209 repiten el cuadro 1204 bajo la placa.

- E21-E22 (924-1019) plano abierto: salen las tarjetas de T4 y el logo; píldora; agenda de vidrio (x 740, 1,15x) y
  cursor TÚ que reserva (clic 959); Titulo2 "ASESORÍA / 100 % / GRATUITA" detrás del pelo con golpe en 975.
- E23 (1020-1064) pantalla completa (zoom 1,04 -> 1): videollamadas TÚ / AGENCIA (1,18x, y 330) y la línea que pasa
  por detrás de la cabeza (capa `detras` de `PlanoCompletoDetras`); conectan en 1050 ("juntos").
- E24 (1065-1130) tarjeta PLAN a la IZQUIERDA (a la derecha le tapaba un ojo: el cliente se inclina a la derecha), anuncio
  real 02 y 3 filas con resaltador y tilde (1074, 1091, 1108).
- E25-E26 (1131-1209) golpe al plano abierto, logo 3D que vuelve (sigue el golpe con `escala`), píldora 1159, placa
  final 1182 (logo de `LOGO_DESDE` al centro, lema, rótulo).

Variantes propias (en `Piezas.tsx`): `PlanoCompletoDetras` (PlanoCompleto de comunes + capa `detras` entre el cuarto y
el cliente; se usa con `luces={0}`), `VidrioCaja` (vidrio con grosor de 7 capas). Lo compartido (Logola agencia, Pildora,
PlacaFinal) está en `../compartidos/LEEME.md`.
Render: `zsh $K/turno.sh ./node_modules/.bin/remotion render src/v2/tramos/T5/index.ts T5 v2_T5_mudo.mp4 --muted --gl=angle`
y `$P scripts/v2_mezcla_tramo.py v2_T5_mudo.mp4 src/v2/tramos/T5/T5.tramo.json v2_T5.mp4`.
Vuelta 2 (copias `*.vuelta1`): tarjetas de T5 con `VidrioLuz` (vidrio más claro, borde de luz con destello, rótulos
≥ 22 px en pantalla); `LuzLocal` (halo en la pared + partículas alrededor del gráfico) va en la capa `detras`, detrás de
el cliente. `VidrioCaja` NO cambia: la usan T4 (vía compartidos/VidrioCaja.tsx) y TarjetasT4Salen para el corte 923/924.
Título en un renglón "100 % GRATUITA" (y 350, 100 px) arriba de la coronilla. Render a `prueba/v2_T5_mudo.mp4` y
mezcla a `prueba/v2_T5.mp4`.
Vuelta 3 (fluidez, copias `*.vuelta2`): el logo de T4 queda igual en 924 (540, 372, 580) y sale en 965-971 (`LogoSale`:
sube 220 px acelerando, -12 %, desenfoque, fundido); ya no vuelve en 1131: E25 lleva el título "SI QUIERES / SABER"
(1141/1149, sale 1175) y el logo vuelve en la placa. `Placa.tsx` = variante de PlacaFinal (más oscura, paso en 8 cuadros
con curva, logo que entra en el centro, lema y rótulo en 6). `RotuloT5` (mono 17 px) en lugar del rótulo de 24 de
Titulo2; título E22 de 114 px. `PildoraT5` agrega subida y salida de 6 a la Pildora de compartidos. `PlanoCompletoDetras`
aplica la deriva de comunes (`derivaCamara`, no mueve `detras` ni `delante`). Render con `--timeout=120000`.
