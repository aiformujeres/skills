Antes de escribir código, leer `piezas/LISTA_COMUN.md` (base, errores repetidos y controles).

**Se copia tal cual:** voz con `edicion-heras/scripts/heras.py --solo-audio` + spec con `UNIONES_PAREJAS = True` y palabras
por Groq; bloque HDR de `edicion-casaubon/scripts/base.py`; mezcla `edicion-tiago/remotion/scripts/v2_mezcla_tramo.py`;
música `bases/musica-sin-copyright/musica.py` (tema nuevo del catálogo, 15,5 LU); banco `edicion-tiago/remotion/public/sfx/`
con `sonido_medidas.json`; `Subtitulos.tsx` y `zona.ts` de Tiago; `remotion.config.ts` y los pasos 5-6 de `render.sh`; los
controles (`crudo.py`, `cortes_temprano.py`, `chequear_cortes.py`, `tartamudeos.py`, `uniones.py`, `control.py`, `pares.py`,
`vistazo.py`, `tira.py`); `paquete-premiere` si lo piden.

**Se ajusta (un parámetro, solo si el número del creador cae fuera del rango de "Base común"):** pausa larga y aire (0,13 a
0,30 s); LU de música dentro de 14-18 y si el hook va mudo; cantidad y nivel de efectos (0 a 45 por minuto con persona; Gael sin persona ~3 por s); fuente, tamaño,
color de clave y estilo del subtítulo; look (cubo del estilo + curva, nunca luz pintada); cps (30, o 48 sobre 24 si `crudo.py`
da 24 reales); bitrate y copia del celular. Lo que pide el cliente manda sobre el creador (Loidi v5).

**Se construye de cero:** el plan frase por frase (qué se ve en cada frase, que tenga que ver con lo que dice); los gráficos
propios del creador que no estén en `inventario.json`; el color de un cliente nuevo (`edicion-tiago/color/hacer_luts.py`).

**Pasos:**
1. Correr `analizar-edicion` y sacar la tabla de recursos del creador por reel, con todos los videos de la referencia (no uno).
2. Parte por parte, comparar el número del creador con el rango de "Base común": adentro, queda la base; afuera, se cambia ese parámetro y se anota por qué.
3. Para cada recurso visual, filtrar `inventario.json` por `parte` y buscar la pieza aprobada más cercana (por ejemplo, gigante detrás de la cabeza = `tg-titulo`): se usa o se parametriza; si no hay, se marca NUEVO.
4. Construir solo lo NUEVO dentro del proyecto base y medirlo en pares contra el creador.
5. Pasar los controles de `LISTA_COMUN.md` (c) antes de mostrarle nada a Leandro.
6. Con su veredicto, cargar la pieza nueva en el inventario con su frase (`_fuente/agregar.py`).
