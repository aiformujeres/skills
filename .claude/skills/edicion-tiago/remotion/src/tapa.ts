// Tapa: una placa o tarjeta que tapa el plano completo y muestra a Persona en otro lugar, achicado (sin la cámara).
// Mientras dura, validar (zona.ts) mide boca, ojos y pelo donde Persona se ve de verdad, y plan.json lleva esa cámara.
// Sin imports en tiempo de ejecución: la usan estilo.ts (por sus componentes), zona.ts, pantallas.ts y exportar.ts.
// La cámara del plano completo la pone pantallas.ts (ponerTapas) al cargar el plan.

/** Matriz afín crudo -> pantalla: x' = a·x + c·y + e, y' = b·x + d·y + f. */
export type Mat = {a: number; b: number; c: number; d: number; e: number; f: number};
/** Cámara de camara.tsx (s, th, bx, by). */
export type CamBase = {s: number; th: number; bx: number; by: number};
/** Empujón dentro de la tarjeta (s del video): escala de `de` a `a` sobre el punto (ax, ay) de la tapa. */
export type Empuje = {t0: number; t1: number; de: number; a: number};
/** Dónde va Persona mientras tapa: crudo -> pantalla x·k + dx, y·k + dy. ent / sal: cuadros que tarda en achicarse al
 *  entrar y en volver al plano completo al salir (0 = ya está). (ax, ay): punto fijo de los empujones (la cara). */
export type DefTapa = {k: number; dx: number; dy: number; ent: number; sal: number; ax: number; ay: number; empujes?: Empuje[]};
export type Tapa = DefTapa & {f0: number; f1: number};

const TAPAS: Tapa[] = [];
let CAM: ((f: number) => CamBase) | null = null;
const FPS = 24;

export const ponerTapas = (ts: Tapa[], cam: (f: number) => CamBase) => {
  TAPAS.length = 0;
  TAPAS.push(...ts);
  CAM = cam;
};
export const tapaEn = (f: number) => TAPAS.find((t) => f >= t.f0 && f < t.f1);

const sat = (x: number) => Math.min(1, Math.max(0, x));
const sale = (x: number) => 1 - Math.pow(1 - sat(x), 3);
const inOut = (x: number) => {
  const t = sat(x);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
};

/** 0 = plano completo, 1 = adentro de la tarjeta. Entra frenando, sale acelerando y frenando. */
export const pesoTapa = (t: Tapa, f: number) => {
  const lf = f - t.f0;
  const entra = t.ent > 0 ? sale((lf + 1) / t.ent) : 1;
  const resta = t.f1 - 1 - f;
  const vuelve = t.sal > 0 ? inOut((resta + 0) / t.sal) : 1;
  return Math.min(entra, vuelve);
};

/** Escala del empujón en el segundo s (se queda en `a` al terminar; antes del primero, 1). */
export const empujeEn = (t: DefTapa, s: number) => {
  let z = 1;
  for (const e of t.empujes ?? []) {
    if (s < e.t0) break;
    const p = inOut((s - e.t0) / Math.max(1e-6, e.t1 - e.t0));
    z = e.de + (e.a - e.de) * p;
  }
  return z;
};

/** Persona en la tarjeta en el cuadro f (con el empujón). */
export const matTarjeta = (t: DefTapa, f: number): Mat => {
  // compensa el tamaño de la cara por pieza (como la cámara): en los cortes dentro de la tapa la cara no salta
  const ta = tapaEn(f);
  const z = empujeEn(t, f / FPS) * (ta && CAM ? CAM(f).s / CAM(ta.f0).s : 1);
  const k = t.k * z;
  return {a: k, b: 0, c: 0, d: k, e: t.ax - (t.ax - t.dx) * z, f: t.ay - (t.ay - t.dy) * z};
};
export const matCam = (c: CamBase): Mat => {
  const co = Math.cos(c.th) * c.s;
  const sn = Math.sin(c.th) * c.s;
  return {a: co, b: sn, c: -sn, d: co, e: c.bx, f: c.by};
};
const mezcla = (p: Mat, q: Mat, w: number): Mat => ({
  a: p.a + (q.a - p.a) * w, b: p.b + (q.b - p.b) * w, c: p.c + (q.c - p.c) * w,
  d: p.d + (q.d - p.d) * w, e: p.e + (q.e - p.e) * w, f: p.f + (q.f - p.f) * w,
});
export const componer = (p: Mat, q: Mat): Mat => ({
  a: p.a * q.a + p.c * q.b, b: p.b * q.a + p.d * q.b, c: p.a * q.c + p.c * q.d, d: p.b * q.c + p.d * q.d,
  e: p.a * q.e + p.c * q.f + p.e, f: p.b * q.e + p.d * q.f + p.f,
});
export const invertir = (m: Mat): Mat => {
  const det = m.a * m.d - m.b * m.c;
  const a = m.d / det, b = -m.b / det, c = -m.c / det, d = m.a / det;
  return {a, b, c, d, e: -(a * m.e + c * m.f), f: -(b * m.e + d * m.f)};
};
export const css = (m: Mat) => `matrix(${m.a}, ${m.b}, ${m.c}, ${m.d}, ${m.e}, ${m.f})`;
export const aplicar = (m: Mat, x: number, y: number) => ({x: m.a * x + m.c * y + m.e, y: m.b * x + m.d * y + m.f});

/** Dónde se ve Persona de verdad en el cuadro f (crudo -> pantalla): la cámara, o la tapa mezclada con ella. */
export const camVista = (f: number, base: CamBase): Mat => {
  const t = tapaEn(f);
  if (!t) return matCam(base);
  return mezcla(matCam(base), matTarjeta(t, f), pesoTapa(t, f));
};
/** Para los componentes: la cámara del plano completo en f (la registra pantallas.ts). */
export const camBase = (f: number): CamBase => {
  if (!CAM) throw new Error("tapa: falta ponerTapas (pantallas.ts)");
  return CAM(f);
};
