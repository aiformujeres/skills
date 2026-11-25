// Sistema visual del 06 en el estilo de Gael Troncoso (ver trabajo/SISTEMA.md). Todo sale de acá.
import Pal from "./palabras.json";

export const FPS = 30;
export const P = Pal as {w: string; t: number}[];

export const C = {
  fondo: "#12131C",
  naranja: "#F86015",
  lleno: "#F94B01", // pantalla naranja del cambio de mundo
  blanco: "#F3EFEA",
  gris: "#6F7282", // lo dicho antes que pierde foco, rótulos de decorado
  grisClaro: "#A4A7B5",
  negro: "#0C0C11",
};
export const GROT = "Archivo, sans-serif";
export const MONO = "JBMono, monospace";
export const SERIF = "ISerif, serif";
export const fv = (wdth: number, wght: number) => `'wdth' ${wdth}, 'wght' ${wght}`;

// Zona segura de Reels en 1080x1920: todo lo que se lee va adentro.
export const ZONA = {x0: 65, x1: 1015, y0: 270, y1: 1248, cx: 540, cy: 759};

export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const prog = (t: number, t0: number, d: number) => clamp01((t - t0) / d);
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const eOut = (x: number) => 1 - Math.pow(1 - clamp01(x), 3);
export const eIn = (x: number) => Math.pow(clamp01(x), 3);
export const eInOut = (x: number) => {
  const k = clamp01(x);
  return k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
};
// curva de los viajes de cámara. v2: potencia 3,5 (pico 3,5x la velocidad media; la quinta borraba todo en el medio).
// v5 (veredicto v4 "todo super acelerado más que fluido"): potencia 2,2, arranca y frena suave
const PV = 2.2;
export const eViaje = (x: number) => {
  const k = clamp01(x);
  return k < 0.5 ? Math.pow(2, PV - 1) * Math.pow(k, PV) : 1 - Math.pow(2 - 2 * k, PV) / 2;
};
export const smooth = (a: number, b: number, x: number) => {
  const k = clamp01((x - a) / (b - a));
  return k * k * (3 - 2 * k);
};

// tiempos de las palabras (voz v4 aprobada)
export const tw = (i: number) => P[i].t;
export const tfin = (i: number) => Math.min(P[i + 1] ? P[i + 1].t : P[i].t + 0.5, P[i].t + 0.75);
export const ANTES = 2 / FPS; // la palabra entra 2 cuadros antes de sonar (tolerancia ±2 de Leandro)
export const ENTRADA = 5 / FPS; // y tarda 5 cuadros en asentarse

const hex = (h: string) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
export const mezcla = (a: string, b: string, k: number) => {
  const A = hex(a), B = hex(b), q = clamp01(k);
  return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * q)).join(",")})`;
};

// v3: luz local. El naranja brilla poco (la palabra que suena); el punto caliente de cada escena es la `Chispa` (comp.tsx).
// El blanco es nítido: halo apenas visible y solo en la palabra gigante.
export const glowN = (k = 1, a = 1) =>
  `0 0 ${3 * k}px rgba(248,96,21,${0.8 * a}), 0 0 ${12 * k}px rgba(248,96,21,${0.42 * a}), 0 0 ${30 * k}px rgba(248,96,21,${0.16 * a})`;
export const glowB = (k = 1, a = 1) =>
  `0 0 ${3 * k}px rgba(255,250,244,${0.22 * a}), 0 0 ${18 * k}px rgba(255,214,186,${0.07 * a})`;
export const dropB = (k = 1, a = 1) => `drop-shadow(0 0 ${2 * k}px rgba(255,248,240,${0.12 * a}))`;
// sombra desplazada tipo extrusión (la palabra gigante, como GRAPHICS de Gael): capas de 1 px hacia abajo a la derecha,
// del color de la letra hundido en el fondo
export const extru = (size: number, n = 0) => {
  const B = hex(C.blanco), N = hex(C.naranja), F = hex(C.fondo);
  const L = B.map((v, i) => v + (N[i] - v) * clamp01(n));
  const m = Math.max(6, Math.round(0.075 * size)), out: string[] = [];
  for (let j = 1; j <= m; j++) {
    const f = 0.6 + 0.28 * (j / m);
    out.push(`${j}px ${j}px 0 rgb(${L.map((v, i) => Math.round(v + (F[i] - v) * f)).join(",")})`);
  }
  return out.join(", ");
};
export const dropN = (k = 1, a = 1) => `drop-shadow(0 0 ${2 * k}px rgba(248,96,21,${0.35 * a}))`;

// color de una palabra: base -> naranja (n) -> gris (g)
const hexA = (h: string) => [1, 3, 5].map((k) => parseInt(h.slice(k, k + 2), 16));
export const colorPal = (n: number, g: number, base: string = C.blanco) => {
  const B = hexA(base), N = hexA(C.naranja), G = hexA(C.gris);
  // v2: lo dicho queda casi blanco (el gris solo en el decorado chico): como mucho 40 % hacia el gris
  const c = B.map((v, i) => v + (N[i] - v) * clamp01(n)).map((v, i) => v + (G[i] - v) * 0.4 * clamp01(g));
  return `rgb(${c.map((v) => Math.round(v)).join(",")})`;
};
// fin del naranja de una palabra: hasta la siguiente, entre 0,2 y 0,75 s
export const finN = (i: number) => Math.max(tfin(i), P[i].t + 0.2);
// línea base desde arriba con interlínea 1 (medido con fontTools: ascender y descender de cada letra)
export const BASE = {g: 0.834, m: 0.86, s: 0.84};
