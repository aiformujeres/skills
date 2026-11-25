// Zona segura de Reels de la base común (LISTA_COMUN a9, medida en edicion-tiago/remotion/src/zona.ts): todo texto,
// tarjeta y cara importante adentro; la columna de botones de la derecha empieza en x 888 debajo de y 845.
export const ZONA = {x0: 65, x1: 1015, y0: 270, y1: 1248, letraMin: 40, botonesX: 888, botonesY: 845};

/** true si la caja (x, y, ancho, alto) entra en la zona y no pisa los botones */
export const dentro = (x: number, y: number, w: number, h: number) =>
  x >= ZONA.x0 && x + w <= ZONA.x1 && y >= ZONA.y0 && y + h <= ZONA.y1 && !(x + w > ZONA.botonesX && y + h > ZONA.botonesY);

/** y del subtítulo: debajo del mentón (barbilla de encuadre.json + 30), sin salir de la zona */
export const bajoElMenton = (barbilla: number, alto = 80, margen = 30) =>
  Math.min(Math.max(barbilla + margen, ZONA.y0), ZONA.y1 - alto);
