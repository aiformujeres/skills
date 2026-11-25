import tema from "./tema.json";

export const C = tema.colores;
export const T = tema.tamanos;
export const FAM_T = tema.fuentes.titulo.familia;
export const FAM_X = tema.fuentes.texto.familia;
export const FT = `"${FAM_T}", sans-serif`;
export const FX = `"${FAM_X}", sans-serif`;
export const PESO_T = tema.fuentes.titulo.peso;
export const FPS = 30;
export const TR = Math.round(tema.transicion_s * FPS);

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const eOut = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
export const eInOut = (x: number) => {
  const t = clamp(x);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
};
// salida con un leve rebote (para que los bloques "aterricen")
export const eBack = (x: number) => {
  const t = clamp(x), s = 1.4;
  return 1 + (s + 1) * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2);
};
// progreso de entrada a partir del cuadro f0 (0 si no hay f0)
export const entra = (f: number, f0: number | undefined, dur = 14) => (f0 === undefined ? 0 : eOut((f - f0) / dur));
// rebote de entrada (0 antes de f0)
export const aterriza = (f: number, f0: number | undefined, dur = 16) => (f0 === undefined || f < f0 ? 0 : eBack((f - f0) / dur));
// pulso que sube y baja (resaltar algo cuando se lo vuelve a nombrar)
export const pulso = (f: number, f0: number | undefined, dur = 26) => {
  if (f0 === undefined) return 0;
  const t = (f - f0) / dur;
  return t < 0 || t > 1 ? 0 : Math.sin(Math.PI * t);
};
export const miles = (n: number, dec = 0) => {
  const [e, d] = Math.abs(n).toFixed(dec).split(".");
  const s = e.replace(/\B(?=(\d{3})+(?!\d))/g, tema.miles);
  const dec_sep = tema.miles === "," ? "." : ",";
  return (n < 0 ? "-" : "") + s + (d ? dec_sep + d : "");
};
// color del tema con transparencia: alfa("#F5F2EC", 0.5)
export const alfa = (hex: string, a: number) => {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};
