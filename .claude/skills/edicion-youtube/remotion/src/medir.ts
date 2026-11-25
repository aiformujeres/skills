// Medir texto con canvas (las fuentes ya cargadas: ver useFuentes). Asi los graficos se acomodan a cualquier texto
// en vez de usar posiciones fijas. Los minimos de tema.tamanos se respetan siempre: si algo no entra ni al minimo,
// armar.py ya lo avisó (acortar el texto o partirlo).
let ctx: CanvasRenderingContext2D | null = null;

export type Letra = {familia: string; peso: number; tam: number; mayus?: boolean; espaciado?: number};

export const ancho = (texto: string, l: Letra) => {
  if (!ctx) ctx = document.createElement("canvas").getContext("2d");
  const t = l.mayus ? texto.toUpperCase() : texto;
  ctx!.font = `${l.peso} ${l.tam}px "${l.familia}"`;
  return ctx!.measureText(t).width + (l.espaciado ?? 0) * t.length;
};

// el tamaño mas grande entre min y max en el que todos los textos entran (en una linea) en anchoMax
export const ajustar = (textos: string[], anchoMax: number, l: Omit<Letra, "tam">, max: number, min: number) => {
  let tam = max;
  for (const t of textos) {
    const w = ancho(t, {...l, tam: max});
    if (w > anchoMax) tam = Math.min(tam, (max * anchoMax) / w);
  }
  return Math.max(min, Math.floor(tam));
};

// reparte palabras en lineas (devuelve indices por linea)
export const envolver = (palabras: string[], anchoMax: number, l: Letra, hueco: number) => {
  const lineas: number[][] = [];
  let cur: number[] = [], w = 0;
  palabras.forEach((p, i) => {
    const pw = ancho(p, l);
    if (cur.length && w + hueco + pw > anchoMax) {
      lineas.push(cur);
      cur = [];
      w = 0;
    }
    w += (cur.length ? hueco : 0) + pw;
    cur.push(i);
  });
  if (cur.length) lineas.push(cur);
  return lineas;
};

// tamaño y lineas de una frase que tiene que entrar en un recuadro (maxLineas y maxAlto)
export const medirFrase = (palabras: string[], anchoMax: number, l: Omit<Letra, "tam">, max: number, min: number,
  maxLineas: number, maxAlto: number, alto = 1.12) => {
  for (let tam = max; tam > min; tam -= 2) {
    const ls = envolver(palabras, anchoMax, {...l, tam}, tam * 0.28);
    if (ls.length <= maxLineas && ls.length * tam * alto <= maxAlto) return {tam, lineas: ls};
  }
  return {tam: min, lineas: envolver(palabras, anchoMax, {...l, tam: min}, min * 0.28)};
};
