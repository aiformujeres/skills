// Las 14 escenas del 06 en el video entero (VideoEntero.tsx). Cortes en cuadros enteros (30 cps), puestos en los silencios
// medidos de la voz. `sale` de una escena = `entra` de la siguiente (dirección del contenido en el corte).
// NO editar desde una escena: si un corte tiene que moverse, se decide en el chat principal.
import React from "react";
import {FPS} from "../sis";
import {Dir, PropsEscena} from "../kit3d";
import {E1} from "./e1";
import {E2} from "./e2";
import {E3} from "./e3";
import {E4} from "./e4";
import {E5} from "./e5";
import {E6} from "./e6";
import {E7} from "./e7";
import {E8} from "./e8";
import {E9} from "./e9";
import {E10} from "./e10";
import {E11} from "./e11";
import {E12} from "./e12";
import {E13} from "./e13";
import {E14} from "./e14";

type Def = {n: number; desde: number; hasta: number; comp: React.FC<PropsEscena>};
// cuadros: desde (incluido) hasta (excluido)
const DEFS: Def[] = [
  {n: 1, desde: 0, hasta: 48, comp: E1},
  {n: 2, desde: 48, hasta: 108, comp: E2},
  {n: 3, desde: 108, hasta: 212, comp: E3},
  {n: 4, desde: 212, hasta: 299, comp: E4},
  {n: 5, desde: 299, hasta: 438, comp: E5},
  {n: 6, desde: 438, hasta: 580, comp: E6},
  {n: 7, desde: 580, hasta: 641, comp: E7},
  {n: 8, desde: 641, hasta: 754, comp: E8},
  {n: 9, desde: 754, hasta: 835, comp: E9},
  {n: 10, desde: 835, hasta: 940, comp: E10},
  {n: 11, desde: 940, hasta: 1003, comp: E11},
  {n: 12, desde: 1003, hasta: 1155, comp: E12},
  {n: 13, desde: 1155, hasta: 1413, comp: E13},
  {n: 14, desde: 1413, hasta: 1506, comp: E14},
];
// dirección de cada corte: CORTES[i] = salida de E(i+1) y entrada de E(i+2)
const CORTES: Dir[] = ["izq", "arriba", "der", "adentro", "izq", "arriba", "izq", "abajo", "izq", "afuera", "adentro", "arriba", "der"];

export type Escena = Def & PropsEscena;
export const ESCENAS: Escena[] = DEFS.map((d, i) => ({
  ...d,
  ini: d.desde / FPS,
  fin: d.hasta / FPS,
  entra: i === 0 ? "nada" : CORTES[i - 1],
  sale: i === DEFS.length - 1 ? "nada" : CORTES[i],
}));
export const TOTAL = 1506;
// tramos (segundos de la voz) donde la viñeta global baja; k = cuánto baja (0,7 = queda al 30 %). En el 06: la pantalla naranja de E10.
export const VINETA_BAJA: {desde: number; hasta: number; k: number; rampa?: [number, number]}[] = [{desde: 29.5, hasta: 31.3, k: 0.7, rampa: [0.13, 0.2]}];
