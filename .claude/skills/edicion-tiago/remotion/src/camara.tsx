// Una sola cámara para Persona y todo lo anclado a la escena (correcciones de la tanda, 03/10).
// - Un plano cada CAMARA.cada cortes (mín. 3), alternando abierto y cerrado (x1,25 como mucho). En los cortes dentro
//   del mismo plano la cara queda en el mismo lugar de la pantalla (cada pieza se ancla en el centro medio de su cara).
// - Adentro del plano, deriva con smoothstep: arranca y termina quieta, pico <= CAMARA.zoomPorS (máx 1,5 %/s).
// - Lo que se valida es el salto de la CARA en cada corte (alto de la cara del crudo x escala, como chequeo.py):
//   x1 (< 1,02) dentro del plano, x1,15-1,25 entre planos. Cada pieza lleva su escala para eso (ver "escala de cada
//   pieza"); si igual no entra (un golpe en un corte), Error.
// - Ruido de mano con semilla fija (mulberry32 + gaussiana filtrada), continuo, sin reiniciar.
// - Golpes de 8-12 cuadros, 4 como mucho.
// - Decimales: nada se redondea a píxel.
// Coordenadas: "crudo" = cuadro de Persona (1080x1620); "pantalla" = 1080x1920. pantalla = b + R(th)·s·crudo.
import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import bocaJson from "../public/base24/boca.json";
import caras from "../public/base24/caras.json";
import {CRIS_H, CRIS_W, DURACION, FPS, H, PIEZAS, W, cuadro, falla} from "./base";
import {CAMARA, SUBTITULOS} from "./estilo";
import siluetasJson from "./siluetas.json";
import {CURVAS, LIMITES, smoothstep} from "./movimiento";

// ---------------------------------------------------------------- validación del estilo
const fallar = (m: string) =>
  falla(`camara (estilo.ts > CAMARA): ${m}`, {texto: "CAMARA (estilo.ts)", que: "cámara", cuanto: m, sugerencia: "ver LIMITES en movimiento.ts"});
const R = CAMARA.ruido;
/** Margen (px de pantalla) que se deja para que el ruido nunca muestre el borde del cuadro. */
export const MARGEN_RUIDO = 3.5 * R.px + 3.5 * ((R.grados * Math.PI) / 180) * Math.hypot(W / 2, H / 2) + 2;
if (CAMARA.factor > LIMITES.reencuadre) fallar(`factor ${CAMARA.factor} > ${LIMITES.reencuadre}`);
if (CAMARA.factor < LIMITES.saltoChico[1]) fallar(`factor ${CAMARA.factor} < ${LIMITES.saltoChico[1]}: el cambio de plano sería un salto chico`);
if (CAMARA.cada < LIMITES.cadaCortes) fallar(`cada ${CAMARA.cada} < ${LIMITES.cadaCortes} cortes`);
if (CAMARA.zoomPorS > LIMITES.zoomPorS) fallar(`zoomPorS ${CAMARA.zoomPorS} > ${LIMITES.zoomPorS}`);
const BASE_MIN = (H + 2 * MARGEN_RUIDO) / CRIS_H;
if (CAMARA.base < BASE_MIN) fallar(`base ${CAMARA.base} no cubre los 1920 de alto con el ruido (mínimo ${BASE_MIN.toFixed(4)})`);
if (CAMARA.golpes.length > LIMITES.golpesMax) fallar(`${CAMARA.golpes.length} golpes (máx ${LIMITES.golpesMax})`);
for (const g of CAMARA.golpes) {
  if (g.dur < LIMITES.golpeMin || g.dur > LIMITES.golpeMax) fallar(`golpe en ${g.t} s de ${g.dur} cuadros (8 a 12)`);
}

// ---------------------------------------------------------------- planos
/** Nivel por pieza: 0 abierto, 1 cerrado. */
const autoNiveles = PIEZAS.map((_, i) => ((Math.floor(i / CAMARA.cada) % 2 === 0) === CAMARA.empiezaCerrado ? 1 : 0));
export const NIVELES: number[] = CAMARA.niveles ?? autoNiveles;
if (NIVELES.length !== PIEZAS.length) fallar(`niveles tiene ${NIVELES.length} valores y hay ${PIEZAS.length} piezas`);
{
  // 1 reencuadre cada 3 cortes como mucho: cada tramo del mismo nivel dura 3 piezas o más (menos el último)
  let largo = 1;
  for (let i = 1; i < NIVELES.length; i++) {
    if (NIVELES[i] === NIVELES[i - 1]) largo++;
    else {
      if (largo < LIMITES.cadaCortes) fallar(`cambio de plano en la pieza ${i + 1} después de ${largo} piezas (mín ${LIMITES.cadaCortes})`);
      largo = 1;
    }
  }
}
// ---------------------------------------------------------------- escala de cada pieza (salto de la CARA en el corte)
// Lo que se ve en un corte es la cara del crudo x la escala: Persona se acerca o se aleja entre tomas. Por eso cada pieza
// lleva su escala: en los cortes del mismo plano la cara queda igual (x1, con la cuenta del chequeo: alto de la caja de
// caras.json x escala, media de 2 cuadros a cada lado); entre planos salta x1,155-1,245. Cada plano arranca en base
// (abierto) o base·factor (cerrado) y se agranda lo justo para cubrir y para que el salto entre.
type Cara = {cuadro: number; centro_px: number[]; cara_px: number[]};
const CARAS = (caras as unknown as {cuadros: Cara[]}).cuadros;
const HC = CARAS.map((c) => c.cara_px[3]);
export type Plano = {ini: number; fin: number; nivel: number; s: number; piezas: number[]};
export const PLANOS: Plano[] = [];
PIEZAS.forEach((p, i) => {
  const ult = PLANOS[PLANOS.length - 1];
  if (ult && ult.nivel === NIVELES[i]) {
    ult.fin = p.fin;
    ult.piezas.push(i);
  } else PLANOS.push({ini: p.ini, fin: p.fin, nivel: NIVELES[i], s: 1, piezas: [i]});
});
/** Margen para que el salto real no quede justo en el borde de la regla. */
const MARGEN_SALTO = 0.005;
const fC = (f: number) => Math.min(DURACION - 1, Math.max(0, f));
/** Cara en pantalla a cada lado del corte c con la escala sc(f) (la cuenta de chequeo.py). */
const caraAntes = (c: number, sc: (f: number) => number) => (HC[fC(c - 2)] * sc(fC(c - 2)) + HC[fC(c - 1)] * sc(fC(c - 1))) / 2;
const caraDespues = (c: number, sc: (f: number) => number) => (HC[c] * sc(c) + HC[fC(c + 1)] * sc(fC(c + 1))) / 2;
const uDe = (pl: Plano, f: number) => (f - pl.ini) / Math.max(1, pl.fin - pl.ini - 1);
/** Deriva (escala = s·k·(1 + A·smoothstep)), pico = zoomPorS: el abierto se acerca y el cerrado se aleja (los dos van
 *  hacia el otro plano; si derivaran los dos para adentro, cada salto entre planos empujaría la escala para arriba). */
const TOPE_DERIVA = Math.max(0, CAMARA.factor / (LIMITES.saltoChico[1] + MARGEN_SALTO) - 1); // la de antes: no empuja la escala
const DERIVA = PLANOS.map((pl) => (pl.nivel ? -1 : 1) * Math.min(TOPE_DERIVA, (CAMARA.zoomPorS * (pl.fin - pl.ini)) / FPS / 1.5));
/** Dentro del plano la cara puede saltar hasta x1,015 (< 1,02 del chequeo): se compensa solo lo que pasa de eso. */
const TOL_MISMO = 1.015;
/** k de cada pieza dentro de su plano (la primera 1): la cara sigue igual en los cortes del mismo plano. */
const KPIEZA: number[] = PIEZAS.map(() => 1);
const sigma = (f: number, pl: number, i: number) => KPIEZA[i] * (1 + DERIVA[pl] * smoothstep(uDe(PLANOS[pl], f)));
PLANOS.forEach((pl, j) => {
  for (const i of pl.piezas.slice(1)) {
    const c = PIEZAS[i].ini;
    KPIEZA[i] = KPIEZA[i - 1];
    const r = caraDespues(c, (f) => sigma(f, j, i)) / caraAntes(c, (f) => sigma(f, j, i - 1));
    KPIEZA[i] *= Math.min(TOL_MISMO, Math.max(1 / TOL_MISMO, r)) / r;
  }
});
const PIEZA_DE: number[] = [];
PIEZAS.forEach((p, i) => {
  for (let f = p.ini; f < p.fin; f++) PIEZA_DE[f] = i;
});
const PLANO_DE: number[] = [];
PLANOS.forEach((p, i) => {
  for (let f = p.ini; f < p.fin; f++) PLANO_DE[f] = i;
});
const SIG = (f: number) => sigma(f, PLANO_DE[f], PIEZA_DE[f]);
{
  // escala de cada plano (la de su primera pieza): base o base·factor, lo que cubre y el salto entre planos (solo se
  // agranda: siempre cubre; queda lo más abierta posible)
  PLANOS.forEach((pl) => {
    let minS = Infinity;
    for (let f = pl.ini; f < pl.fin; f++) minS = Math.min(minS, SIG(f));
    pl.s = Math.max(pl.nivel ? CAMARA.base * CAMARA.factor : CAMARA.base, (BASE_MIN * 1.002) / minS);
  });
  const lo = LIMITES.saltoChico[1] + MARGEN_SALTO;
  const hi = LIMITES.reencuadre - MARGEN_SALTO;
  for (let vuelta = 0; vuelta < 200; vuelta++) {
    let cambio = false;
    for (let j = 0; j + 1 < PLANOS.length; j++) {
      const a = PLANOS[j];
      const b = PLANOS[j + 1];
      const rho = caraDespues(b.ini, SIG) / caraAntes(b.ini, SIG); // salto con escala 1 en los dos planos
      const [qa, qb] = b.nivel > a.nivel ? [lo / rho, hi / rho] : [1 / (hi * rho), 1 / (lo * rho)];
      const q = b.s / a.s;
      if (q < qa * (1 - 1e-9)) [b.s, cambio] = [a.s * qa, true];
      else if (q > qb * (1 + 1e-9)) [a.s, cambio] = [b.s / qb, true];
    }
    if (!cambio) break;
  }
}
/** Escala de cada cuadro sin ruido ni golpes. */
const ESC = (f: number) => PLANOS[PLANO_DE[f]].s * SIG(f);

// ---------------------------------------------------------------- golpes
const GOLPES = CAMARA.golpes.map((g) => ({...g, f: cuadro(g.t)}));
const golpe = (f: number) => {
  for (const g of GOLPES) {
    const d = f - g.f;
    if (d >= 0 && d < g.dur) {
      const sube = CURVAS.entra(Math.min(1, (d + 1) / 3));
      const baja = 1 - smoothstep((d - 3) / (g.dur - 3));
      return 1 + (g.escala - 1) * sube * baja;
    }
  }
  return 1;
};

// ---------------------------------------------------------------- ancla de cada pieza
// La cabeza ENTERA bajo y 270 (control.md:15) en cada cuadro manda (decisión 03/10): la cara baja lo que haga falta
// (P.y >= 270 + ruido + lo que sube el pelo desde la cara, con deriva y golpes). Después, el subtítulo bajo el mentón
// si entra (la cara sube hasta caraY, nunca más arriba de lo que deja la cabeza); si no, sube sobre el mentón, nunca
// sobre la boca: si con la escala del plano no entran la cabeza y el subtítulo, Error con la escala que entra.
/** Zona en y (= SEGURA de zona.ts, que importa este archivo) y margen de la boca (= MARGEN_CARA.boca). */
const ZONA_Y0 = 270;
const ZONA_Y1 = 1248;
const MARGEN_BOCA = 10;
/** Alto del subtítulo con su subida (= subtitulos.tsx: medirTexto("Hg", tam).h + SUBIDA 12). */
const ALTO_SUB = SUBTITULOS.activo ? SUBTITULOS.tam * 1.15 + 12 : 0;
const SIL = siluetasJson as unknown as {escala: number; cuadros: number[][]};
const BOCA = (bocaJson as unknown as {cuadros: {boca_px: number[]; menton_px: number[]}[]}).cuadros;
/** Fila de arriba de la silueta (pelo, scripts/siluetas.py) en el cuadro f: [y, x0, x1] del crudo. */
const filaArriba = (f: number) => {
  const r = SIL.cuadros[f] ?? [];
  if (!r.length) return null;
  let j = 0;
  for (let k = 3; k < r.length; k += 3) if (r[k] < r[j]) j = k;
  return [r[j], r[j + 1], r[j + 2]].map((v) => v * SIL.escala);
};
const clampEn = (v: number, a: number, b: number) => (a > b ? (a + b) / 2 : Math.min(b, Math.max(a, v)));
/** Escala máxima de cada plano con la que entran la cabeza bajo 270 y el subtítulo sobre la boca (boca + 10; la de su
 *  peor pieza): P.y entre 270 + ruido + pelo y 1248 - subtítulo - ruido - 10 - boca. */
export const ESCALA_MAX: number[] = PLANOS.map(() => Infinity);
/** Tramos (s) de CAMARA.fueraDeEscala que no cuentan para la escala máxima ni el ancla de su pieza (Tiago 03/10: un gesto
 *  de 1 s, o Persona adentro de una tarjeta de tapa.ts). La boca contra el subtítulo la sigue midiendo chequear cuadro por
 *  cuadro (con la cara donde se ve de verdad): si el gesto pisa el subtítulo, ese error sale igual. */
const FUERA = ((CAMARA as {fueraDeEscala?: [number, number][]}).fueraDeEscala ?? []).map(([a, b]) => [cuadro(a), cuadro(b)]);
const fueraDeEscala = (f: number) => FUERA.some(([a, b]) => f >= a && f < b);
/** Por pieza: punto del crudo (centro medio de la cara) y dónde va en pantalla. */
const ANCLAS = PIEZAS.map((p, i) => {
  let sx = 0;
  let sy = 0;
  let s = Infinity;
  for (let f = p.ini; f < p.fin; f++) {
    sx += CARAS[f].centro_px[0];
    sy += CARAS[f].centro_px[1];
    s = Math.min(s, ESC(f));
  }
  const n = p.fin - p.ini;
  const F = {x: sx / n, y: sy / n};
  const m = MARGEN_RUIDO;
  const objetivoY = NIVELES[i] ? CAMARA.caraY.cerrado : CAMARA.caraY.abierto;
  // px de pantalla que sube el pelo y bajan la boca y el mentón desde la cara (peor cuadro, con deriva y golpes)
  let pelo = 0;
  let boca = 0;
  let menton = 0;
  for (let f = p.ini; f < p.fin; f++) {
    if (fueraDeEscala(f)) continue;
    const k = ESC(f) * golpe(f);
    const fila = filaArriba(f);
    const [bo, me] = [BOCA[f].boca_px, BOCA[f].menton_px];
    pelo = Math.max(pelo, (F.y - (fila ? fila[0] : CARAS[f].cara_px[1])) * k);
    boca = Math.max(boca, (bo[1] + bo[3] - F.y) * k);
    menton = Math.max(menton, (me[1] + me[3] - F.y) * k);
  }
  const yPelo = ZONA_Y0 + m + pelo; // P.y mínima: el pelo bajo y 270
  const ySub = ALTO_SUB ? ZONA_Y1 - ALTO_SUB - m : Infinity;
  const yMenton = ySub - SUBTITULOS.margenMenton - menton; // P.y máxima con el subtítulo bajo el mentón
  const pl = PLANO_DE[p.ini];
  ESCALA_MAX[pl] = Math.min(ESCALA_MAX[pl], (PLANOS[pl].s * (ZONA_Y1 - ZONA_Y0 - ALTO_SUB - MARGEN_BOCA - 2 * m)) / (pelo + boca));
  // que el cuadro cubra la pantalla con la escala más chica de la pieza (eso no se negocia: si choca, el Error por cuadro)
  const P = {
    x: clampEn(W / 2, W - (CRIS_W - F.x) * s + m, F.x * s - m),
    y: clampEn(Math.max(Math.min(objetivoY, yMenton), yPelo), H - (CRIS_H - F.y) * s + m, F.y * s - m),
  };
  return {F, P};
});
PLANOS.forEach((pl, j) => {
  if (pl.s <= ESCALA_MAX[j] + 1e-9) return;
  const q = ESCALA_MAX[j];
  falla(`camara (estilo.ts > CAMARA): el plano ${j + 1} (${pl.nivel ? "cerrado" : "abierto"}, ${(pl.ini / FPS).toFixed(1)}-${(pl.fin / FPS).toFixed(1)} s) ` +
    `tiene escala ${pl.s.toFixed(3)}: con eso no entran la cabeza bajo y ${ZONA_Y0} y el subtítulo (${ALTO_SUB.toFixed(0)} px) sobre la boca. Entra hasta ${q.toFixed(3)}`,
  {texto: "CAMARA (estilo.ts)", cuadro: pl.ini, que: "escala que no entra", cuanto: `${pl.s.toFixed(3)} (entra hasta ${q.toFixed(3)})`,
    sugerencia: pl.nivel ? `base·factor ≤ ${q.toFixed(3)} (factor ≤ ${(q / CAMARA.base).toFixed(3)} con base ${CAMARA.base}; mín 1,15: si no, bajar base)`
      : `base ≤ ${q.toFixed(3)} (o menos ruido o subtítulo más chico)`});
});

// ---------------------------------------------------------------- ruido con semilla fija
const mulberry32 = (a: number) => () => {
  a |= 0;
  a = (a + 0x6d2b79f5) | 0;
  let t = Math.imul(a ^ (a >>> 15), 1 | a);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const azar = mulberry32(R.semilla);
const gauss = () => {
  const u = Math.max(1e-12, azar());
  return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * azar());
};
/** Ruido gaussiano filtrado (pasa bajos ~R.hz), media 0 y desvío 1, uno por cuadro. */
const ruido = (n: number): number[] => {
  const sig = FPS / (2 * Math.PI * R.hz);
  const k = Math.ceil(3 * sig);
  const ker = Array.from({length: 2 * k + 1}, (_, i) => Math.exp(-0.5 * ((i - k) / sig) ** 2));
  const suma = ker.reduce((a, b) => a + b, 0);
  const crudo = Array.from({length: n + 2 * k}, gauss);
  const out = Array.from({length: n}, (_, i) => ker.reduce((a, w, j) => a + w * crudo[i + j], 0) / suma);
  const med = out.reduce((a, b) => a + b, 0) / n;
  const de = Math.sqrt(out.reduce((a, b) => a + (b - med) ** 2, 0) / n) || 1;
  return out.map((v) => (v - med) / de);
};
const RX = ruido(DURACION);
const RY = ruido(DURACION);
const RT = ruido(DURACION);

// ---------------------------------------------------------------- cámara por cuadro
export type Cam = {s: number; th: number; bx: number; by: number; plano: number; ancla: {x: number; y: number}};
const calcular = (f: number): Cam => {
  const s0 = ESC(f);
  const {F, P} = ANCLAS[PIEZA_DE[f]];
  const tx = P.x - F.x * s0;
  const ty = P.y - F.y * s0;
  const th = (RT[f] * R.grados * Math.PI) / 180;
  const nx = RX[f] * R.px;
  const ny = RY[f] * R.px;
  // b = C + n + R(th)(t - C), con C el centro de la pantalla
  const cx = W / 2;
  const cy = H / 2;
  const c = Math.cos(th);
  const sn = Math.sin(th);
  let bx = cx + nx + c * (tx - cx) - sn * (ty - cy);
  let by = cy + ny + sn * (tx - cx) + c * (ty - cy);
  let s = s0;
  const g = golpe(f);
  if (g !== 1) {
    // el golpe escala alrededor de la cara en pantalla (sigue cubriendo: g >= 1)
    bx = P.x + g * (bx - P.x);
    by = P.y + g * (by - P.y);
    s *= g;
  }
  return {s, th, bx, by, plano: PLANO_DE[f], ancla: P};
};
const CAM: Cam[] = Array.from({length: DURACION}, (_, f) => calcular(f));
export const camara = (f: number): Cam => CAM[Math.min(DURACION - 1, Math.max(0, Math.floor(f)))];
// salto real de la CARA en cada corte (cara del crudo x escala, con deriva y golpes): x1 (< 1,02) o x1,15-1,25
export const saltosCara = () =>
  PIEZAS.slice(1).map((p) => {
    const k = caraDespues(p.ini, (f) => CAM[f].s) / caraAntes(p.ini, (f) => CAM[f].s);
    return {cuadro: p.ini, k, kk: Math.max(k, 1 / k)};
  });
for (const {cuadro: c, kk} of saltosCara()) {
  if (kk > LIMITES.reencuadre + 1e-9) fallar(`salto de cara x${kk.toFixed(3)} en el corte del cuadro ${c} (máx ${LIMITES.reencuadre})`);
  if (kk >= LIMITES.saltoChico[0] && kk < LIMITES.saltoChico[1])
    fallar(`salto chico de cara x${kk.toFixed(3)} en el corte del cuadro ${c} (entre ${LIMITES.saltoChico[0]} y ${LIMITES.saltoChico[1]} no)`);
}

/** Punto del crudo (1080x1620) -> pantalla, en el cuadro f. */
export const aPantalla = (x: number, y: number, f: number) => {
  const {s, th, bx, by} = camara(f);
  const c = Math.cos(th) * s;
  const sn = Math.sin(th) * s;
  return {x: bx + c * x - sn * y, y: by + sn * x + c * y};
};
/** Pantalla -> crudo (la inversa). */
export const aCrudo = (x: number, y: number, f: number) => {
  const {s, th, bx, by} = camara(f);
  const dx = x - bx;
  const dy = y - by;
  const c = Math.cos(th);
  const sn = Math.sin(th);
  return {x: (c * dx + sn * dy) / s, y: (-sn * dx + c * dy) / s};
};

// la cabeza ENTERA bajo y 270 en cada cuadro (control.md:15), con la cámara real (ruido y golpes): la fila de arriba
// de la silueta en pantalla. Un Error por tramo seguido (el peor cuadro).
/** y de pantalla del punto más alto del pelo en el cuadro f (fila de arriba de la silueta). */
export const peloArriba = (f: number) => {
  const fila = filaArriba(f);
  return fila ? Math.min(aPantalla(fila[1], fila[0], f).y, aPantalla(fila[2], fila[0], f).y) : Infinity;
};
{
  let a = -1;
  let peor = 0;
  for (let f = 0; f <= DURACION; f++) {
    const y = f < DURACION ? peloArriba(f) : Infinity;
    if (y < ZONA_Y0) {
      if (a < 0) [a, peor] = [f, f];
      if (y < peloArriba(peor)) peor = f;
    } else if (a >= 0) {
      const pl = CAM[peor].plano;
      falla(`camara: el pelo sube a y ${peloArriba(peor).toFixed(0)} en el cuadro ${peor} (cuadros ${a}-${f - 1}; la cabeza va entera bajo y ${ZONA_Y0})`,
        {texto: "CAMARA (estilo.ts)", cuadro: peor, que: `cabeza sobre y ${ZONA_Y0}`,
          cuanto: `pelo en y ${peloArriba(peor).toFixed(0)} (cuadros ${a}-${f - 1})`,
          sugerencia: `escala del plano ${pl + 1} ≤ ${ESCALA_MAX[pl].toFixed(3)} (base·factor) o menos golpe/ruido`});
      a = -1;
    }
  }
}

const matriz = (s: number, th: number, bx: number, by: number) =>
  `matrix(${s * Math.cos(th)}, ${s * Math.sin(th)}, ${-s * Math.sin(th)}, ${s * Math.cos(th)}, ${bx}, ${by})`;

/** CSS del cuadro de Persona (origen 0 0, elemento de 1080x1620 en 0,0). */
export const transformCris = (f: number) => {
  const c = camara(f);
  return matriz(c.s, c.th, c.bx, c.by);
};

/** CSS para lo anclado a la escena que se diseña en pantalla: el movimiento de la cámara desde el arranque del plano
 *  (deriva, ruido y golpes). En el primer cuadro del plano es la identidad: en un reencuadre no salta con la escala. */
export const transformRelativa = (f: number) => {
  const c = camara(f);
  const r = camara(PLANOS[c.plano].ini);
  const k = c.s / r.s;
  const th = c.th - r.th;
  // M = Mf · Mr^-1: q -> k·R(th)·(q - br) + bf
  const co = Math.cos(th) * k;
  const sn = Math.sin(th) * k;
  const bx = c.bx - (co * r.bx - sn * r.by);
  const by = c.by - (sn * r.bx + co * r.by);
  return `matrix(${co}, ${sn}, ${-sn}, ${co}, ${bx}, ${by})`;
};

/** El cuadro de Persona con la cámara. Adentro: el cuadro, el tinte del fondo o el recorte (todos de 1080x1620). */
export const CamaraCris: React.FC<{children: React.ReactNode}> = ({children}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: "absolute", left: 0, top: 0, width: CRIS_W, height: CRIS_H, transformOrigin: "0 0", transform: transformCris(f)}}>
      {children}
    </div>
  );
};

/** Lo anclado a la escena (textos y gráficos pensados en pantalla) se mueve con la misma cámara. */
export const Camara: React.FC<{children: React.ReactNode}> = ({children}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{transformOrigin: "0 0", transform: transformRelativa(f)}}>{children}</AbsoluteFill>;
};

/** Para el test: velocidad de zoom, reencuadres y cobertura del cuadro. */
export const medirCamara = () => {
  let zoomMax = 0;
  let enCuadro = Infinity; // margen mínimo (px del crudo) entre las esquinas de la pantalla y el borde del cuadro
  for (let f = 0; f < DURACION; f++) {
    const c = camara(f);
    if (f + 1 < DURACION) {
      const d = camara(f + 1);
      const quieto = GOLPES.every((g) => f + 1 < g.f || f >= g.f + g.dur);
      if (d.plano === c.plano && PIEZA_DE[f + 1] === PIEZA_DE[f] && quieto) zoomMax = Math.max(zoomMax, Math.abs(d.s / c.s - 1) * FPS);
    }
    for (const [x, y] of [[0, 0], [W, 0], [0, H], [W, H]]) {
      const p = aCrudo(x, y, f);
      enCuadro = Math.min(enCuadro, p.x, p.y, CRIS_W - p.x, CRIS_H - p.y);
    }
  }
  return {escalaMax: Math.max(...CAM.map((c) => c.s)), escalaMin: Math.min(...CAM.map((c) => c.s)), zoomMaxPorS: zoomMax, reencuadres: PLANOS.length - 1, cortes: PIEZAS.length - 1, margenMinCrudoPx: enCuadro, golpes: GOLPES.length};
};
