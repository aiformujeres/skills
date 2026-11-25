// Cámara virtual del 06 (SISTEMA.md): pantalla = R(rz)·(mundo − A)·Z + ancla.
import {clamp01, eViaje, lerp} from "./sis";

export type Cam = {ax: number; ay: number; z: number; rz: number; tilt: number};
export type Lug = {x: number; y: number; s: number; r: number};
const rad = (d: number) => (d * Math.PI) / 180;
export const rot = (x: number, y: number, d: number): [number, number] => {
  const c = Math.cos(rad(d)), s = Math.sin(rad(d));
  return [x * c - y * s, x * s + y * c];
};

// dónde vive cada escena en el mundo
// v2: escenas pegadas (sin hueco vacío en el medio del viaje); lo que asoma de la anterior se desvanece al llegar (`salida`)
const E4: Lug = {x: 2200, y: 2000, s: 1, r: -4};
// caja punteada de E4 (local), adentro vive E5. v2: más grande (430 x 440, misma forma que la zona segura) y E5 a 0,45
export const S5 = 0.45;
export const CAJA5 = {x: 235, y: 180, w: 430, h: 440};
// v3: E4 bajó 35 px para llenar el tercio de abajo de la zona (la caja y E5 con ella)
export const E4DY = 35;
const c5 = rot(CAJA5.x, CAJA5.y + E4DY, E4.r);
const E5: Lug = {x: E4.x + c5[0], y: E4.y + c5[1], s: S5, r: E4.r};
const E6: Lug = {x: E4.x + 60, y: E4.y + 1150, s: 1, r: 0};
export const LUG: Record<string, Lug> = {
  E1: {x: 0, y: 0, s: 1, r: 0},
  E2: {x: 1150, y: 0, s: 1, r: 0},
  E3: {x: 1150, y: 1000, s: 1, r: 0},
  E4,
  E5,
  E6,
  E7: {x: E6.x + 1150, y: E6.y + 400, s: 1, r: 0},
};
// punto local de cada escena que va al centro de la zona segura
// v2: las escenas se dibujan centradas en (0, 0), que cae en el centro de la zona (y 759)
const FOCO: Record<string, [number, number]> = {E1: [0, -30], E2: [0, 0], E3: [0, 0], E4: [0, 0], E5: [0, 0], E6: [0, 0], E7: [0, 0]};

type Hold = {e: string; t0: number; t1: number; dz: number; dx: number; dy: number; tilt?: number};
// escenas quietas (con deriva ≤3 % y ≤10 px) y entre ellas los viajes T1..T6
export const HOLDS: Hold[] = [
  {e: "E1", t0: 0, t1: 1.47, dz: 0.02, dx: 0, dy: 6},
  {e: "E2", t0: 1.83, t1: 3.4, dz: 0.02, dx: 0, dy: -6},
  {e: "E3", t0: 3.72, t1: 6.93, dz: 0.02, dx: 0, dy: 8},
  {e: "E4", t0: 7.23, t1: 9.68, dz: 0.02, dx: 0, dy: 6},
  {e: "E5", t0: 10.1, t1: 14.4, dz: 0.03, dx: 0, dy: 8},
  {e: "E6", t0: 14.78, t1: 19.3, dz: 0.03, dx: -8, dy: 0},
  {e: "E7", t0: 19.62, t1: 21.3, dz: 0.03, dx: 0, dy: 0, tilt: 42},
];
type Viaje = {tipo: "pan" | "push"; bache: number; tiltPico: number};
export const VIAJES: Viaje[] = [
  {tipo: "pan", bache: 0.92, tiltPico: 0}, // T1 paneo a la derecha
  {tipo: "pan", bache: 0.92, tiltPico: 0}, // T2 paneo abajo
  {tipo: "pan", bache: 0.92, tiltPico: 0}, // T3 diagonal con giro de 4°
  {tipo: "push", bache: 1, tiltPico: 0}, // T4 empuje x4 en la caja punteada
  {tipo: "pan", bache: 0.92, tiltPico: 35}, // T5 paneo con inclinación
  {tipo: "pan", bache: 1, tiltPico: 0}, // T6 inclinación hacia el piso del mapa
];

const camHold = (h: Hold, t: number): Cam => {
  const L = LUG[h.e], f = FOCO[h.e];
  const u = clamp01((t - h.t0) / (h.t1 - h.t0));
  const fl = rot(f[0] * L.s, f[1] * L.s, L.r);
  const z = (1 / L.s) * (1 + h.dz * u);
  const rz = -L.r;
  const d = rot((h.dx * u) / z, (h.dy * u) / z, -rz);
  return {ax: L.x + fl[0] + d[0], ay: L.y + fl[1] + d[1], z, rz, tilt: h.tilt ?? 0};
};

export const cam = (t: number): Cam => {
  const H = HOLDS;
  if (t <= H[0].t1) return camHold(H[0], t);
  for (let i = 0; i < H.length; i++) {
    const h = H[i], n = H[i + 1];
    if (t >= h.t0 && t <= h.t1) return camHold(h, t);
    if (n && t > h.t1 && t < n.t0) {
      const q = eViaje((t - h.t1) / (n.t0 - h.t1));
      const a = camHold(h, h.t1), b = camHold(n, n.t0), v = VIAJES[i];
      const zl = Math.exp(lerp(Math.log(a.z), Math.log(b.z), q));
      const rz = lerp(a.rz, b.rz, q);
      const tilt = lerp(a.tilt, b.tilt, q) + v.tiltPico * Math.sin(Math.PI * q);
      if (v.tipo === "push") {
        const k = (a.z * (1 - q)) / zl; // el centro de la caja viaja en línea recta al centro de la pantalla
        return {ax: b.ax - (b.ax - a.ax) * k, ay: b.ay - (b.ay - a.ay) * k, z: zl, rz, tilt};
      }
      const z = zl * (1 - (1 - v.bache) * Math.sin(Math.PI * q));
      return {ax: lerp(a.ax, b.ax, q), ay: lerp(a.ay, b.ay, q), z, rz, tilt};
    }
  }
  return camHold(H[H.length - 1], t);
};

// v2: el texto ya no se apaga en los viajes (se ve deslizar con desenfoque, como Gael). La regla de la zona segura es
// para lo quieto. Solo E4 se apaga cuando la cámara entra en la caja (lo hace E4 con su `fuera`).
export const textoK = (_e: string, _t: number) => 1;
// 0 en las escenas quietas, sube a 1 en el medio de cada viaje (para subir la grilla mientras viaja)
export const viajeK = (t: number) => {
  for (let i = 0; i < HOLDS.length - 1; i++) {
    const a = HOLDS[i].t1, b = HOLDS[i + 1].t0;
    if (t > a && t < b) return Math.sin(Math.PI * ((t - a) / (b - a)));
  }
  return 0;
};
// cuándo se dibuja cada escena (con su viaje de entrada y de salida)
export const VENTANA: Record<string, [number, number]> = {
  E1: [0, 1.98], E2: [1.47, 3.87], E3: [3.3, 7.38], E4: [6.93, 14.93], E5: [8.9, 14.93], E6: [14.4, 19.62], E7: [19.3, 21.4],
};
// v2: al llegar a la escena siguiente, la anterior se desvanece en 0,15 s (lo que asoma fuera de la zona no queda quieto)
const SIGUE: Record<string, string> = {E1: "E2", E2: "E3", E3: "E4", E4: "E6", E5: "E6"};
export const salida = (e: string, t: number) => {
  const n = SIGUE[e];
  if (!n) return 1;
  const t0 = HOLDS.find((h) => h.e === n)!.t0;
  return 1 - Math.max(0, Math.min(1, (t - t0) / 0.15));
};
export const enVentana = (e: string, t: number) => t >= VENTANA[e][0] - 0.05 && t <= VENTANA[e][1] + 0.05;

// pantalla (relativa al ancla) -> mundo, y mundo -> pantalla
export const inv = (c: Cam, sx: number, sy: number): [number, number] => {
  const [x, y] = rot(sx / c.z, sy / c.z, -c.rz);
  return [c.ax + x, c.ay + y];
};
const directa = (c: Cam, wx: number, wy: number) => rot((wx - c.ax) * c.z, (wy - c.ay) * c.z, c.rz);
// cuánto se mueve la pantalla entre dos cámaras (para el desenfoque de movimiento)
export const desplaz = (a: Cam, b: Cam) => {
  const pts = [[0, 0], [-400, -500], [400, -500], [-400, 500], [400, 500], [0, -900], [0, 900]];
  let mx = 0, my = 0, max = 0;
  for (const [sx, sy] of pts) {
    const w = inv(a, sx, sy), s = directa(b, w[0], w[1]);
    const dx = s[0] - sx, dy = s[1] - sy + (b.tilt - a.tilt) * 14;
    mx += dx; my += dy; max = Math.max(max, Math.hypot(dx, dy));
  }
  mx /= pts.length; my /= pts.length;
  return {max, mx, my, coh: Math.hypot(mx, my) / (max || 1)};
};
