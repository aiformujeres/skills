// Comunes v2 · base: medidas, curvas, nombre del cuadro del crudo y el tipo Tramo (el .tramo.json de cada tramo).
// Uso: import {C, OUT, INOUT, ss, n4, SN} from "./comunes";  const T = TRAMO.t;  n4(TRAMO.f0, f) -> "0355"
import {Easing} from "remotion";

export const FPS = 24;
export const W = 1080;
export const H = 1920;
/** interpolate() con los dos extremos fijos */
export const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
/** salida rápida y frenada larga (entradas) */
export const OUT = Easing.bezier(0.16, 1, 0.3, 1);
/** arranca y frena suave (giros, vueltas) */
export const INOUT = Easing.bezier(0.65, 0, 0.35, 1);
export const ss = (u: number) => u * u * (3 - 2 * u);
/** el crudo (1080x1620) estirado a 1920 de alto */
export const SN = 1920 / 1620;
/** archivo del cuadro del crudo para el cuadro local f de un tramo que arranca en f0 (base24 numera desde 1). Math.round:
 *  las muestras del desenfoque de movimiento no mezclan dos cuadros del crudo. */
export const n4 = (f0: number, f: number) => String(f0 + Math.round(f) + 1).padStart(4, "0");

/** Un efecto de sonido atado a un momento del tramo: en = cuadro local o nombre de un tiempo de t ("ic.1" = t.ic[1]) */
export type Efecto = {en: number | string; mas?: number; sfx: string; db: number};
/** Lo que comparten la composición y scripts/v2_mezcla.py: f0 (cuadro de la base 24 donde empieza), dur (cuadros),
 *  t (tiempos: locales, 0 = f0; o globales de la base 24 si "global": true), efectos. */
export type Tramo = {f0: number; dur: number; global?: boolean; t: Record<string, number | number[]>; efectos: Efecto[]};

/** cuadro LOCAL (0 = f0) de un tiempo del tramo ("gira", "ic.1" o un número en el mismo reloj que t) */
export const cuandoEs = (tramo: Tramo, en: number | string, mas = 0): number => {
  let v: number;
  if (typeof en === "number") v = en;
  else {
    const [k, i] = en.split(".");
    const x = tramo.t[k];
    if (x === undefined) throw new Error(`tramo: no hay t.${k}`);
    v = Array.isArray(x) ? x[Number(i ?? 0)] : x;
  }
  return v + mas - (tramo.global ? tramo.f0 : 0);
};
