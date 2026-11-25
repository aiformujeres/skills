// E11 (03/10/26): "como lo hemos hecho con más de 10 negocios."
// Objeto: la misma pared de 50 pantallitas de E6 (e6_pantallas.tsx, sin tocar). La cámara arranca pegada a la pantalla
// 25 (la elegida) y se aleja mientras la pared se enciende en ola desde ella; en "con más de" un barrido de luz recorre
// las 50; en "10" diez pantallas salteadas se ponen naranjas de a una (chispa, onda, se adelantan, su curva sube) y el
// resto se oscurece; al final la cámara empuja hacia la 25 para salir "adentro" (E12 entra desde ahí).
// Tiempo: segundos de la voz. Escena del video entero: indice.ts (31,333-33,433; entra afuera, sale adentro).
import React from "react";
import {AbsoluteFill} from "remotion";
import {C, clamp01, eInOut, eOut, lerp, smooth} from "../sis";
import {
  Cam, Capa, Chispa, Cuerpo, Escena3D, Escenario, FY, Fase, Obj, Piso, PropsEscena, Sombras, Sust, Svg, V3, Verbo, W,
  aCam, aMundo, camFases, dof, enPant, entra, movDe, pulso, sacudon, useTiempo,
} from "../kit3d";
import {EstP, Muro, SH, SW, celda, curvaP} from "./e6_pantallas";

// ---------- objetos ----------
const OW: Obj = {x: 0, y: 60, z: 0, ry: 6}; // pared de pantallas
const K25 = 25; // la elegida (columna 6, fila 3): local (90, 0)
const ELEG = [11, 38, 2, 46, 29, 7, 33, 40, 16, 25]; // las diez, en el orden en que se encienden
const T10 = 32.56, DJ = 0.033; // primera naranja y paso entre una y otra
const tEl = (j: number) => T10 + j * DJ;
const DZ = 90; // cuánto se adelantan las diez
const pto = (l: V3): Obj => {
  const p = aMundo(OW, l);
  return {x: p[0], y: p[1], z: p[2], ry: OW.ry};
};
const S25 = pto([90, 0, 0]), S25f = pto([90, 0, DZ]);

// ---------- palabras (medidas en la voz: "como" suena 31,40; "diez" tiene el golpe en 32,62; fin 33,14) ----------
const W1: W[] = [{s: "como", t: 31.4, fin: 31.53}, {s: "lo", t: 31.54, fin: 31.62}, {s: "hemos", t: 31.64, fin: 31.8}, {s: "hecho", t: 31.82, fin: 31.95}];
const W2: W[] = [{s: "con", t: 32.03, fin: 32.12}, {s: "más", t: 32.15, fin: 32.3}, {s: "de", t: 32.32, fin: 32.47}];
const W10: W = {s: "10", t: 32.56, fin: 32.76};
const WN: W = {s: "NEGOCIOS.", t: 32.8, fin: 33.14};

// ---------- cámara ----------
// entra "afuera": pegada a la 25 y alejándose rápido (eOut: la velocidad más alta en el corte, como la salida de E10)
const CIN: Cam = {tx: S25.x, ty: S25.y, tz: S25.z, D: 560, yaw: -2, pitch: 3, roll: 0, P: 1500};
const CW0: Cam = {tx: 0, ty: 125, tz: 0, D: 4900, yaw: 4, pitch: 7, roll: 0, P: 2400}; // plano general
const CW1: Cam = {...CW0, tx: 35, ty: 135, D: 4480, yaw: 5.8, pitch: 7.4};
const CF: Cam = {tx: S25f.x, ty: S25f.y, tz: S25f.z, D: 1350, yaw: -2, pitch: 3, roll: 0, P: 1800}; // la 25 en el centro
const FASES: Fase[] = [
  {t0: 31.333, t1: 31.97, a: CIN, b: CW0, e: eOut, giro: 5, alabeo: -2.5},
  {t0: 31.97, t1: 32.98, a: CW0, b: CW1, e: (x) => x},
  {t0: 32.98, t1: 33.434, a: CW1, b: CF, e: (x) => x * x, alabeo: 1.5},
];
export const camara = (t: number) => {
  const c = camFases(FASES, t);
  c.ty += sacudon(t, T10 + 0.04, 14);
  return c;
};
const objetos = (): Obj[] => [OW];
const ESQ: V3[] = [[-890, -320, 0], [890, 320, 0], [10, -56, 0], [170, 56, 0]];

// ---------- estado de cada pantalla ----------
// ola de encendido desde la 25 (la 25 ya está dibujando su curva en el primer cuadro)
const tLuz = (k: number) => {
  if (k === K25) return 31.24;
  const {c, r} = celda(k);
  return 31.4 + 0.065 * Math.hypot(c - 5, r - 2);
};
// barrido de luz vertical sobre la pared (x local de la banda)
const TB0 = 31.97, TB1 = 32.47;
const xBar = (t: number) => lerp(-1010, 1010, eInOut((t - TB0) / (TB1 - TB0)));
const barrido = (t: number, x: number) => (t < TB0 || t > TB1 + 0.1 ? 0 : Math.exp(-Math.pow((xBar(t) - x) / 85, 2)));
const DIM = 0.78;
const estado = (t: number) => (k: number): EstP => {
  const cl = celda(k), j = ELEG.indexOf(k);
  const sw = barrido(t, cl.x);
  if (j < 0) return {tl: tLuz(k), flash: 0.85 * sw, alto: 1 + 0.22 * sw, dim: DIM * smooth(32.8, 33.0, t)};
  const tj = tEl(j);
  const on = smooth(tj - 0.02, tj + 0.04, t);
  return {
    tl: tLuz(k),
    dz: DZ * entra(t, tj, 0.42),
    nar: on,
    sel: on,
    alto: 1 + 0.22 * sw + 0.62 * entra(t, tj + 0.02, 0.5),
    flash: Math.max(0.85 * sw, pulso(t, tj, 0.03, 0.26)),
  };
};

// =====================================================================================
// piezas
// =====================================================================================
// banda de luz que recorre la pared, con chispa en los dos rieles
const Barrido: React.FC<{t: number; filtro?: string}> = ({t, filtro}) => {
  const op = smooth(TB0, TB0 + 0.05, t) * (1 - smooth(TB1 - 0.06, TB1, t));
  if (op <= 0.01) return null;
  const x = xBar(t);
  return (
    <Capa o={OW} x={x - 70} y={-362} z={24} w={140} h={704} filtro={filtro} op={op}>
      <div style={{position: "absolute", inset: 0, background: "linear-gradient(90deg, rgba(255,214,180,0) 0%, rgba(255,214,180,0.13) 38%, rgba(255,232,214,0.3) 50%, rgba(255,214,180,0.13) 62%, rgba(255,214,180,0) 100%)"}} />
      <div style={{position: "absolute", left: 68, top: 0, width: 4, height: 704, background: "#FFE4D0", boxShadow: `0 0 14px rgba(248,96,21,0.8), 0 0 4px #FFE4D0`}} />
      <Svg w={140} h={704}>
        <Chispa x={70} y={22} k={1.1} />
        <Chispa x={70} y={682} k={1.1} />
      </Svg>
    </Capa>
  );
};
// una de las diez: onda que se abre desde el borde y chispa en la punta de su curva
const Ping: React.FC<{t: number; k: number; j: number; filtro?: string}> = ({t, k, j, filtro}) => {
  const tj = tEl(j);
  if (t < tj - 0.04 || t > tj + 0.5) return null;
  const cl = celda(k), M = 70;
  const u = clamp01((t - tj) / 0.38);
  const s = 1 + 0.55 * eOut(u);
  const lat = 1 + 0.1 * Math.sin(t * 5.3 + k * 1.9);
  const pts = curvaP(k, 1 + 0.62 * entra(t, tj + 0.02, 0.5), lat);
  const tip = pts[pts.length - 1];
  const dz = DZ * entra(t, tj, 0.42);
  return (
    <Capa o={OW} x={cl.x - SW / 2 - M} y={cl.y - SH / 2 - M} z={dz + 6} w={SW + 2 * M} h={SH + 2 * M} filtro={filtro}>
      <Svg w={SW + 2 * M} h={SH + 2 * M}>
        {u > 0 && u < 1 && (
          <rect x={M + SW / 2 - (SW / 2) * s} y={M + SH / 2 - (SH / 2) * s} width={SW * s} height={SH * s} rx={8 * s} fill="none"
            stroke={C.naranja} strokeWidth={3 * (1 - u) + 0.6} opacity={0.9 * (1 - u)} />
        )}
        <Chispa x={M + tip[0]} y={M + tip[1]} k={1.25} op={pulso(t, tj + 0.02, 0.03, 0.2)} />
      </Svg>
    </Capa>
  );
};
// cruz con coordenadas en el piso bajo la pared (se apaga antes de que llegue "10", que cae ahí)
const MarcaPiso: React.FC<{c: Cam; t: number; o: Obj; t0: number; t1: number}> = ({c, t, o, t0, t1}) => {
  const op = clamp01((t - t0) / 0.25) * (1 - smooth(t1, t1 + 0.1, t));
  if (op <= 0.01) return null;
  const p = aCam(c, [o.x, FY, o.z]);
  if (p[2] < 200) return null;
  const s = enPant(p, c.P), e = c.P / p[2];
  return (
    <g opacity={op}>
      <path d={`M${s[0] - 16 * e} ${s[1]}H${s[0] + 16 * e}M${s[0]} ${s[1] - 9 * e}V${s[1] + 9 * e}`} stroke={C.gris} strokeWidth={1.4} />
      <text x={s[0] + 20 * e} y={s[1] - 8 * e} fontFamily="JBMono" fontSize={15} fill={C.gris}>{`(${Math.round(o.x)}, ${Math.round(o.z)})`}</text>
    </g>
  );
};

// =====================================================================================
// MUNDO
// =====================================================================================
const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  const f = dof(c, OW);
  const est = estado(t);
  const cuerpos: Cuerpo[] = [{o: OW, x0: -920, x1: 920, yb: 264 + SH / 2, op: smooth(31.5, 31.75, t)}];
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} rango={[-3200, 3200, -6400, 5600]} niebla={[2600, 7000]} />
        <Sombras c={c} items={cuerpos} />
        <MarcaPiso c={c} t={t} o={OW} t0={31.72} t1={32.4} />
      </svg>
      <Escenario c={c}>
        <Muro t={t} o={OW} filtro={f} est={est} fig="fig. 02" />
        <Barrido t={t} filtro={f} />
        {ELEG.map((k, j) => <Ping key={k} t={t} k={k} j={j} filtro={f} />)}
      </Escenario>
      {/* "como lo hemos hecho / con más de" arriba; 10 NEGOCIOS. abajo, sobre la misma línea base */}
      <Verbo t={t} ws={W1} x={88} y={334} size={50} cursorHasta={31.96} />
      <Verbo t={t} ws={W2} x={88} y={400} size={50} cursorHasta={32.5} />
      {t > W10.t - 0.1 && <Sust t={t} w={W10} x={76} y={1150} size={240} wdth={112} caida />}
      {t > WN.t - 0.1 && <Sust t={t} w={WN} x={446} y={1150} size={80} wdth={112} />}
    </AbsoluteFill>
  );
};

export const E11: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc, ESQ)} />;
};
