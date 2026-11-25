# De la v1 a la v8 (06 del cliente, 01 al 03/10/26)

Todo en `~/Claude-bases/Prueba estilo inmenta - anuncio 06 2026-10-01/` (LEEME por versión, `control/`, `salida/`).
Memoria: `~/.claude/projects/-Users-lean-Desktop-el cliente/memory/inmenta-analisis-edicion.md`.

| v | Qué pidió Leandro antes | Qué se hizo | Créditos |
|---|---|---|---|
| v1 | "¿hiciste un estilo que se parezca? me parece que no" | Texto de inmenta sobre el crudo (un tratamiento por frase, 9 cortes, amarillo) | 0 |
| v2 | "le falta, no se parece" | Comparación cuadro por cuadro: color nuevo, cámara quieta, un solo sistema de texto | 0 |
| prueba IA | "probemos FLUX 3 Video Edit" | 10 s: con el encuadre original no sirve; con la persona al 60 % sobre pared crema, sí | 10 |
| v3 | "después del seg 3 lo hiciste muy bien, hacelo" | Los 21 s con FLUX en dos tramos; texto en rojo | 23,9 |
| v4 | "el lipsync no es perfecto, los gestos de la cara no me cierran" | La cara real encima de la oficina; luz de la IA medida en la piel; manos de la IA | 0 |
| v5 | "un parpadeo en la imagen", "el micrófono anda mal" | IA a 30 cps con flujo óptico, máscaras suavizadas, micrófono real opaco | 0 |
| v6 | "el recorte se nota demasiado" | Pared limpia junto a la cabeza, relleno de luz en la cara, borde y sombra de contacto, remera igualada | 0 |
| v7 | (seguir sin pedir OK) | Cuadros reales sin repetidos, luz de inmenta, un plano por corte | 0 |
| v8 | punto 6 aprobado: manos | Manos de la IA promediadas con vecinos alineados por flujo; IA sin manos dobles; huecos negros | 0 |

**Veredicto de la v8 (03/10/26): "Quedó bien, la verdad."** Aprobada y guardada como esta skill.

## Lo descartado (no volver a probarlo)
- **La cara de la IA:** redibujada 9 % más chica y 11 px más arriba; boca contra el crudo r 0,20 y -0,43.
- **El encuadre original como fuente de FLUX:** arranca oscuro y se aclara a la mitad.
- **Ganancia de luz punto por punto:** copia la cara de la IA (manchas). **Curva por canal:** quema la frente y tiñe la
  remera. Va una ganancia por color en luz lineal, medida en mejillas, frente y nariz.
- **Subir la mesa para tapar la costura de abajo:** deja flotando la base del micrófono que la IA dibujó delante.
- **Micrófono semitransparente** (alfa 0,82): se veía el de la IA y titilaba el color de la remera.
- **Ganancia de la remera píxel por píxel:** el ruido la hacía saltar (salpicado que titilaba). Va sobre la imagen
  suavizada.
- **Sombra de contacto al 10 %:** halo oscuro (va al 4 %). Borde de luz más fuerte que 15 %: halo.
- **Color de referencia de la piel iluminada del cliente:** verdoso. **Relleno de luz con el cuello:** cara chata.
- **Borrar lo claro solo en franjas:** dejaba ver lo de abajo.
- **Curva de luz pareja:** oscurecía la cara. **Bajar solo las luces altas:** contraste en 47 (inmenta 56-63).
- **Ancla de cámara en los ojos:** en los cerrados la cabeza llegaba al texto.
- **Corte extra en 525:** 33,6 cortes/min y plano máximo 2,7 s, fuera de inmenta.
- **Escala 1,0 en el tramo B:** se veía el borde oscuro de la IA desde y 1862.
- **Mezclar los dos cuadros de la IA donde no coinciden:** manos dobles (por eso `ia30b`).

## Medidas que lo prueban
- Parpadeo (% del brillo, v4 / v5 / crudo): contorno 7,1 / 2,9 / 2,7; micrófono 6,0 / 1,3 / 0,8.
- Mejillas (diferencia de L*): 51 → 26 (v6).
- Cara repetida: 20 % → 0,6 % (v7).
- Temblor de las manos (mediana, tramo A / B): 3,7 / 2,8 → 2,7 / 1,9 (v8).
- Boca contra el crudo: 0,96 (v7), 0,973 (v8).
