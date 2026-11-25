// Zona segura de YouTube 16:9 (1920x1080) de la base común (plantilla-16x9, 19/10/26).
// - Márgenes de título seguro: 5 % a cada lado (96 px a los costados, 54 px arriba y abajo). Todo texto y tarjeta adentro.
// - Esquina inferior derecha (desde x 1440 y desde y 756): la tapan la barra de YouTube, la marca del canal y las
//   tarjetas de pantalla final. Nada importante ahí.
// - Letra mínima 32 px (edicion-youtube estilo.md sección 7: nada que haya que leer por debajo de 32).
export const ANCHO = 1920;
export const ALTO = 1080;
export const ZONA = {x0: 96, x1: 1824, y0: 54, y1: 1026, letraMin: 32, esquinaX: 1440, esquinaY: 756};

/** true si la caja (x, y, ancho, alto) entra en el título seguro y no pisa la esquina inferior derecha */
export const dentro = (x: number, y: number, w: number, h: number) =>
  x >= ZONA.x0 && x + w <= ZONA.x1 && y >= ZONA.y0 && y + h <= ZONA.y1 &&
  !(x + w > ZONA.esquinaX && y + h > ZONA.esquinaY);

/** y de arriba del subtítulo: la que calculó plan.py (debajo de la boca, aun con punch-in), sin salir de la zona */
export const subtituloArriba = (top: number, alto = 76) => Math.min(Math.max(top, ZONA.y0), ZONA.y1 - alto);
