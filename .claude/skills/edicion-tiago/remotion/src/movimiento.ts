// Curvas y ritmos de movimiento a 24 cps. Lo usan textos, gráficos, subtítulos y cámara: no se escriben curvas sueltas.
// Reglas (correcciones de la tanda, 03/10): entrada 5-8 cuadros, salida 3-5 (0 solo en un corte), sin rebote (nada de
// outBack ni resortes con damping bajo), solo transform y opacidad. scripts/test_rebote.mjs prueba todas las CURVAS.
import {Easing, interpolate} from "remotion";
import {falla} from "./base";

export const LIMITES = {
  entraMin: 5,
  entraMax: 8,
  saleMin: 3,
  saleMax: 5,
  golpeMin: 8, // golpes (latigazo, zoom fuerte): 8-12 cuadros, 2 a 4 por video
  golpeMax: 12,
  golpesMax: 4,
  zoomPorS: 0.015, // zoom y deriva de cámara: 1,5 %/s como mucho
  reencuadre: 1.25, // cambio de escala en un corte: x1,25 como mucho (salto total, con la deriva del plano)
  saltoChico: [1.02, 1.15], // y un cambio entre x1,02 y x1,15 en un corte tampoco (se lee como error)
  cadaCortes: 3, // y en 1 de cada 3 cortes como mucho
  rebote: 0.005, // ninguna curva se pasa del valor final más de 0,5 %
} as const;

/** Ritmo común (las constantes de Heras, que estaban a 30, x0,8). */
export const RITMO = {
  entra: 8,
  sale: 5,
  escalon: 2, // entre palabras o piezas que entran escalonadas
  cruce: 5, // una pieza que sale mientras entra otra en el mismo lugar
  subEntra: 6, // subtítulos
  subSale: 3,
} as const;

/** Falla si un ritmo se sale de la regla (lo llaman los componentes con lo que venga del estilo). */
export const validarRitmo = (entra: number, sale: number, quien: string) => {
  if (entra < LIMITES.entraMin || entra > LIMITES.entraMax)
    falla(`${quien}: entrada de ${entra} cuadros (va de 5 a 8)`, {texto: quien, que: "ritmo", cuanto: `entrada ${entra} cuadros`, sugerencia: "5 a 8"});
  if (sale !== 0 && (sale < LIMITES.saleMin || sale > LIMITES.saleMax))
    falla(`${quien}: salida de ${sale} cuadros (va de 3 a 5)`, {texto: quien, que: "ritmo", cuanto: `salida ${sale} cuadros`, sugerencia: "3 a 5"});
};

// ---------------------------------------------------------------- resortes
// Sin rebote hace falta damping >= 2·√(stiffness·mass) (amortiguación crítica). damping 14 con stiffness 170 todavía
// se pasa 13,5 % (medido): la vieja regla "damping >= 14" no alcanza.
export type Resorte = {stiffness: number; damping: number; mass: number};
export const critico = (stiffness: number, mass = 1): Resorte => ({stiffness, mass, damping: 2 * Math.sqrt(stiffness * mass)});
export const RESORTES = {
  normal: critico(170),
  firme: critico(230),
  blando: critico(140),
} as const;

// ---------------------------------------------------------------- curvas 0 -> 1
const cl = (x: number) => Math.min(1, Math.max(0, x));
export const smoothstep = (x: number) => {
  const u = cl(x);
  return u * u * (3 - 2 * u);
};
export const easeInOut = (x: number) => {
  const u = cl(x);
  return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
};

/** Todas las curvas permitidas. El test las recorre: ninguna se puede pasar de 1 ni bajar de 0. */
export const CURVAS = {
  /** entra rápido y frena (la SUAVE de Heras) */
  entra: Easing.bezier(0.16, 1, 0.3, 1),
  /** arranca lento y se va rápido (la SALE de Heras) */
  sale: Easing.bezier(0.55, 0, 0.9, 0.35),
  inOut: Easing.bezier(0.65, 0, 0.35, 1),
  suave: smoothstep,
  cubicaInOut: easeInOut,
  /** los resortes de Heras, con amortiguación crítica */
  resorte: Easing.spring(RESORTES.normal),
  resorteFirme: Easing.spring(RESORTES.firme),
  resorteBlando: Easing.spring(RESORTES.blando),
  /** rebote de la flecha del CTA: la de Heras era bezier(0.2, 1.5, ...) y se pasaba */
  flecha: Easing.bezier(0.2, 1, 0.45, 1),
} satisfies Record<string, (t: number) => number>;
export type Curva = keyof typeof CURVAS;

export const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;

/** 0 -> 1 en `n` cuadros desde `desde` (cuadro local). */
export const entrada = (lf: number, n: number = RITMO.entra, curva: Curva = "entra", desde = 0) =>
  interpolate(lf, [desde, desde + n], [0, 1], {...C, easing: CURVAS[curva]});

/** 0 -> 1 durante la salida: los últimos `n` cuadros antes de `dur`. Con n = 0 (solo en un corte) no hay salida. */
export const salida = (lf: number, dur: number, n: number = RITMO.sale, curva: Curva = "sale") =>
  n <= 0 ? 0 : interpolate(lf, [dur - n, dur], [0, 1], {...C, easing: CURVAS[curva]});

/** Salida cruzada: `RITMO.cruce` cuadros después del final, mientras entra la pieza nueva en el mismo lugar. */
export const salidaCruce = (lf: number, dur: number) =>
  interpolate(lf, [dur, dur + RITMO.cruce], [0, 1], {...C, easing: CURVAS.sale});

/** Valor entre a y b con una curva (para no escribir interpolate a mano). */
export const tramo = (lf: number, f0: number, f1: number, a: number, b: number, curva: Curva = "entra") =>
  interpolate(lf, [f0, f1], [a, b], {...C, easing: CURVAS[curva]});
