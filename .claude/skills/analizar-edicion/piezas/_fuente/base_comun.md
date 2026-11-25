Cuenta sobre los **8 estilos aprobados por Leandro**: Heras (06 v4, "quedó excelente"), Tiago (vuelta 11, "está perfecto"),
Gael (v5, "perfecto"), Inmenta (v8, "quedó bien, la verdad"), Casaubon comunicadores (06, "está increíble"), Casaubon franja
veredicto) y Gabriel Álvarez (v4 "me veo muy oscuro") son **usados, no aprobados**: se nombran aparte y no deciden la base.
Verificado en el código el 19/10/26 (detalle estilo por estilo en `_fuente/base_A.md` y `_fuente/base_B.md`). La versión
corta para el constructor está en `LISTA_COMUN.md`.

| Parte | Igual en (de 8 aprobados) | Base que queda (archivo, función, valores) | Qué varía (rango real) | Deuda: pasar a la base |
|---|---|---|---|---|
| Control | `chequear_cortes.py` en 7 de 8 (todos los que cortan; Gael no corta). Hoja de cuadros mirada en 8 de 8. Tarjeta contra el creador solo en Casaubon | Antes de editar: `analizar-edicion/kit/crudo.py` (cuadros reales, cara, brillo) + ffprobe HDR. Apenas sale el audio: `edicion-casaubon/scripts/cortes_temprano.py`. Al final: `bases/kit-cortes/chequear_cortes.py VIDEO --salida DIR --voz --texto --fuente --piezas` (código 1 = no se entrega), `edicion-heras/scripts/tartamudeos.py` y `uniones.py` en 0, `musica.py` medir, `zona.ts` `chequear()`, tarjeta `edicion-casaubon/scripts/control.py`, hojas con `kit/vistazo.py` o `tira.py` y pares (`edicion-casaubon/scripts/pares.py`) contra todos los videos de la referencia | Gael: `medir/` (picos por s, ritmo, raros). Inmenta: `boca.py` (r >= 0,95), `quieta.py`, `temblor_manos.py`. Tiago: `medir/saltos.py`, `escala48_pared.py`, `test_rebote.mjs`. YouTube: `clics.py`. Mateo: `oido.py` (arrastres y titubeos) | Gael sin chequeo de zona automático. Gabriel (sin aprobar) no corre `chequear_cortes.py`. `oido.py` (Mateo) y `clics.py` (YouTube) pueden sumarse a la base |

**Decisiones donde había contradicción** (manda lo que Leandro aprobó):

- **Música bajo la voz: 12-16 LU (`preferencias.json`) contra 14-18 (`musica.py`). Queda `musica.py`: objetivo 15,5, rango
  14-18, peor 10 % >= 10.** Lo aprobado y medido da 15,0-15,5 (06 v4 "quedó excelente" 15,5; Casaubon 06 "está increíble"
  15,0; franja y Tiago v11 15,5). A 7-10 LU le pareció fuerte y Gabriel a 9 lo quiere más bajo; 15,5 entra en los dos
  rangos. Los dos números no se comparan: `preferencias.json` se mide con el kit (música + efectos juntos) y `musica.py` con
  la música sola mientras habla; difieren hasta 2 LU (Loidi: mezcla 13,1, tarjeta 15,2). El que frena es `musica.py`. Los
  13,5 de Heras (30/09) se aprobaron antes de fijar el rango: es lo más fuerte aprobado, no apuntar ahí. Falta corregir el
  rango de `preferencias.json` (fuera de esta carpeta, no se tocó).
- **Pico: -1 dBTP (`preferencias.json`) contra -1,5 (Tiago, Heras). Queda -1,5 de objetivo al mezclar y -1 como máximo
  loudnorm dinámico aplastaba los golpes y rompía la jerarquía voz-efectos en Tiago; recién con ganancia lineal salió "perfecto".
- **Subtítulo en y fija (1115-1214) contra calculada. Queda calculada con `bajoElMenton()`.** La y aprobada cambia con el
- **Bitrate 8M (Tiago) contra 40M (Casaubon). Queda 40M del chip.** Los dos están aprobados; 40M tiene la calidad medida
  (VMAF 98,38) y la copia del celular se hace igual.
- **Corrige la primera versión de esta sección:** HDR "10 de 10 con el bloque copiado" era solo el texto del SKILL (en código
  1 de 8); "bt709 en 10 de 10" eran 2; Casaubon, Mateo y Gabriel no usan loudnorm; Mateo sí corre `chequear_cortes.py` y
  Gabriel no; subtítulo bajo el mentón en 3 de 8, no 6 de 10; YouTube no tiene música ni subtítulo quemado; el 12 de Gael es
