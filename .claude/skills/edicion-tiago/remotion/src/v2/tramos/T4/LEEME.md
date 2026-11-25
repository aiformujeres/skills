# T4 · cuadros globales 669-923 (E17-E20), composición `T4`

Entrada propia: `src/v2/tramos/T4/index.ts`. `T4.tsx` exporta `T4`, `INICIO` (669) y `DUR` (255). Tiempos y efectos:
`T4.tramo.json` (7 golpes sin marca + 16 chicos con `"chico": true`, -17 a -23 dB; la mezcla y Studio ignoran la marca).

- Cámara única (`camara(x)` en T4.tsx): un div que escala el PlanoAbierto de comunes (cuadro real + el cliente + gráficos).
  669-701 pantalla completa (1,1075 alrededor de 540, 1920), golpe en 702 y alejamiento en 8 cuadros, golpe en 802
  alrededor de los ojos; desde 809 escala 1 (como arranca T5).
- E17: tarjetas 04 (desde su cuadro 6) y 10 (desde el 174) detrás del cliente (`detras`), caja #7857F5 que cuenta 0 -> 200,
  MIL en 732, DÓLARES AL MES tipeado en 736. E18: baldosas de 10 rubros (glifos propios en `Piezas.tsx`), tildes cada
  2 cuadros desde 765, la caja gira en 783 a +10 NEGOCIOS. E19: casillero punteado TU NEGOCIO, Cursor TÚ trae la baldosa
  (cohete) y encaja en 825. E20: Logola agencia (mismas props que T5), PildoraAnillo propia, tarjetas 01/06 que terminan
  donde T5 las saca en 924 (video en su cuadro 150 en 924).
- Variantes propias: `PildoraAnillo` (la Pildora compartida no tiene anillo ni contenido libre), `Tilde`, `Chispas`,
  `Tipeado`. `VidrioCaja` se importa de `../compartidos/VidrioCaja` (hoy re-exporta la de `T5/Piezas.tsx`; mover
  el cuerpo ahí cuando se abra T5).

## Vuelta 2 (03/10 23:05)
- E17: tarjetas 262x466 (antes 228x406) en x 120 / 698, y 512 del plano abierto: debajo de la caja y de DÓLARES AL MES,
  al costado de la cabeza. En pantalla completa miden x ~69-354 / 723-1009 (dentro de la zona). Luz propia: halo
  violeta-lila detrás (div en `detras`), `luz` 0,55 fija + destello al entrar, borde lila 2 px, video x1,28 con
  brightness 1,5, y una 2.ª pasada de brillo ~0,8 s después de entrar (sostiene el hueco antes del golpe de 702).
- Píldora 100 % DEDICADA: y 518 (antes 508), 410x54, texto 30 px, halo hacia abajo: no pisa la bajada del logo (~475-495).
- DÓLARES AL MES 4 px más arriba (top 454).
- Empalme 923 -> 924 medido contra T5 renderizado con el plano nuevo: logo idéntico (x 236-867, y 274-494), tarjetas
  idénticas, mismo brillo. Copias de la vuelta 1: `*.vuelta1`.

## Vuelta 3 (03/10 23:35, fluidez)
- Deriva de cámara: la de comunes (PlanoAbierto) entra sola; la cámara propia (`camara`) no la pisa y vale 1 desde 809.
- Caja: ensanche de MIL en 4+3 cuadros con pasada; MIL entra 3 cuadros después; giro rotateX 0-180 en 8 cuadros INOUT
  (cambia de cara a los 90), ancho acompaña, cuenta +0 -> +10 en 787-795. Píldora: 6 cuadros (máscara, escala 0,9 -> 1).
- Logo: envoltorio propio en T4.tsx (opacidad 3 cuadros + escala 1,10 -> 1 alrededor de 540, 372) y `durEntra={8}`.
- Sonido: tilde f777 -27 y whoosh f837 -23 en el json, pero la mezcla los sube a -18 (piso). Copias: `*.vuelta2`.

## Vuelta 10 (04/10, animación)
- Tarjetas17 (f671/674) entran volando como Tiago T05 26,33 / T03 24,42. Son 5 cuadros SUAVE: suben 110 px, vienen 70 px de afuera, rotateZ ∓18 a ∓2,5, rotateY ±35 a ±10, desenfoque 8 a 0 y escala 0,8 a 1 con una pasada de 1,035 que asienta en +8. Tiempos y sonido sin cambios. Copia: `*.antes-vuelta10`.
