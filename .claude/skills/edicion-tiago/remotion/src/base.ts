// Datos fijos de la base 24 cps del 06 de Persona (public/base24 = enlace a "base 24 cps"). No cambia con el estilo.
// Sin imports de remotion: lo usan también scripts/exportar.mjs y el test (en node).
import tiempos from "../public/base24/tiempos.json";
import palabras from "./palabras.json";

export const FPS = 24;
export const W = 1080;
export const H = 1920;
/** Lienzo de Persona: cuadros reales 1080x1620 (base24/cuadros_base, ya con base.cube). */
export const CRIS_W = 1080;
export const CRIS_H = 1620;
/** Cuadros del video (50,208 s). */
export const DURACION = 1205;
if (tiempos.cuadros_total !== DURACION || tiempos.fps !== FPS) throw new Error("base24/tiempos.json no es la base de 1205 cuadros a 24");

// ---------------------------------------------------------------- errores del estilo
/** Un error del estilo: el mensaje de siempre y sus datos para scripts/validar.mjs (texto, cuadro, qué, cuánto, sugerencia). */
export type Falla = {msg: string; texto?: string; cuadro?: number; que?: string; cuanto?: string; sugerencia?: string};
const lista = () => (globalThis as unknown as {__validar?: Falla[]}).__validar;
/** true solo dentro de scripts/validar.mjs (pone globalThis.__validar = [] antes de cargar el estilo). */
export const juntando = () => lista() !== undefined;
/** Studio, render y exportar: tira Error con `msg` (frena en el primero, como siempre). En validar.mjs lo anota y
 *  sigue: junta todos los errores en una pasada (el que llama sigue con lo que tenga). */
export const falla = (msg: string, d: Omit<Falla, "msg"> = {}) => {
  const l = lista();
  if (!l) throw new Error(msg);
  l.push({msg, ...d});
};

/** Cuadros pensados a 30 cps -> a 24 (x0,8). */
export const de30 = (n: number) => n * 0.8;
/** Segundos -> cuadro (redondeado). */
export const cuadro = (s: number) => Math.round(s * FPS);
export const segundos = (f: number) => f / FPS;
const pad = (n: number) => String(n).padStart(4, "0");
/** Cuadro de Remotion f (desde 0) -> nombre de archivo de la base (desde 0001). */
export const archivo = (f: number) => pad(Math.min(DURACION - 1, Math.max(0, Math.floor(f))) + 1);

// ---------------------------------------------------------------- cortes (piezas del crudo)
/** ini incluido, fin excluido, en cuadros de Remotion (desde 0). */
export type Pieza = {n: number; ini: number; fin: number};
export const PIEZAS: Pieza[] = tiempos.piezas.map((p) => ({n: p.pieza, ini: p.cuadro_inicio - 1, fin: p.cuadro_fin}));
/** Cuadros donde hay corte (el primero de cada pieza, sin el 0). */
export const CORTES: number[] = PIEZAS.slice(1).map((p) => p.ini);
export const piezaDe = (f: number): number => {
  let i = 0;
  while (i + 1 < PIEZAS.length && PIEZAS[i + 1].ini <= f) i++;
  return i;
};
/** Primer corte después de f (o el final). */
export const corteSiguiente = (f: number) => PIEZAS[piezaDe(f)].fin;
export const corteAnterior = (f: number) => PIEZAS[piezaDe(f)].ini;
export const cruzaCorte = (f0: number, f1: number) => piezaDe(f0) !== piezaDe(Math.max(f0, f1 - 1));

// ---------------------------------------------------------------- palabras (alineadas a base24/voz.wav)
export type Palabra = {word: string; start: number; end: number};
export const PALABRAS: Palabra[] = palabras;
const norm = (s: string) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9%]/g, "");
/** Segundo en que empieza la palabra que arranca con `texto`, la más cercana a `aprox` (±0,6 s). Falla si no está. */
export const Q = (texto: string, aprox: number): number => {
  const n = norm(texto);
  let mejor: Palabra | null = null;
  for (const w of PALABRAS) {
    if (!norm(w.word).startsWith(n) || Math.abs(w.start - aprox) > 0.6) continue;
    if (!mejor || Math.abs(w.start - aprox) < Math.abs(mejor.start - aprox)) mejor = w;
  }
  if (!mejor) {
    falla(`No encuentro "${texto}" cerca de ${aprox} s`, {texto, cuadro: cuadro(aprox), que: "palabra que no está",
      cuanto: `ninguna a ±0,6 s de ${aprox} s`, sugerencia: "mirar palabras.json (texto y segundo)"});
    return aprox;
  }
  return mejor.start;
};
/** Fin (s) de esa misma palabra. */
export const QFin = (texto: string, aprox: number): number => {
  const s = Q(texto, aprox);
  return (PALABRAS.find((w) => w.start === s) ?? {end: s + 0.3}).end;
};
