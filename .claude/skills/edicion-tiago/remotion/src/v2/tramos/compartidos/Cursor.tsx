// Compartidos v2 · Cursor (C8): flecha de 56 px + píldora con etiqueta ("TÚ" gris en B/N, "TÚ" violeta, "AGENCIA").
// Vuela de parada en parada con estela (copias que se apagan + trazo lila), hace clic (escala 0,9 en 2 cuadros + onda),
// puede llevar un objeto pegado a la punta y la etiqueta se da vuelta (rotateX en 4 cuadros) a otra.
// Todo por cuadro (f con decimales): sirve dentro de <Desenfoque>. Coordenadas = punta de la flecha, en px de pantalla.
// Uso (T1 E03-E04, reloj global):
//   <Cursor f={g} entra={86} sale={170}
//     paradas={[{t: 86, x: 1200, y: 900}, {t: 90, x: 300, y: 640}, {t: 103, x: 880, y: 700, viaje: 4}]}
//     etiquetas={[{desde: 0, texto: "TÚ", tono: "gris"}, {desde: 157, texto: "AGENCIA", tono: "violeta"}]}
//     clics={[105, 123]} realce={[{desde: 129, hasta: 157, escala: 1.4}]}
//     lleva={{desde: 105, hasta: 114, dx: -40, dy: -20, nodo: (x) => <Clip />}} />
//   posCursor(f, paradas) da {x, y, vel} (para pegar otra cosa a la punta desde afuera).
import React from "react";
import {Easing, interpolate} from "remotion";
import {MONO} from "../../comunes/fuentes";

const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const VIAJE = Easing.bezier(0.55, 0, 0.15, 1);

/** llega a (x, y) en el cuadro t; sale de la parada anterior `viaje` cuadros antes (por defecto 4). arco: comba en px */
export type Parada = {t: number; x: number; y: number; viaje?: number; arco?: number};
export type Etiqueta = {desde: number; texto: string; tono?: "gris" | "violeta"};
export type Realce = {desde: number; hasta: number; escala?: number};
export type Lleva = {desde: number; hasta: number; dx?: number; dy?: number; nodo: (f: number) => React.ReactNode};

export type CursorProps = {
  f: number;
  paradas: Parada[];
  etiquetas: Etiqueta[];
  clics?: number[];
  /** aparece (escala 0,5 -> 1 y fundido en 3 cuadros) y se va (3 cuadros) */
  entra?: number;
  sale?: number;
  realce?: Realce[];
  lleva?: Lleva;
  /** copias de la estela (0 = sin estela) */
  estela?: number;
  /** alto de la flecha en px */
  tam?: number;
};

const ptos = (f: number, paradas: Parada[]) => {
  let x = paradas[0].x;
  let y = paradas[0].y;
  for (let i = 1; i < paradas.length; i++) {
    const p = paradas[i];
    const v = p.viaje ?? 4;
    const d = p.t - v;
    if (f <= d) break;
    const u = VIAJE(Math.min(1, (f - d) / v));
    const arco = (p.arco ?? 0.12 * Math.hypot(p.x - x, p.y - y)) * Math.sin(Math.PI * u);
    const len = Math.hypot(p.x - x, p.y - y) || 1;
    // comba perpendicular al viaje (siempre hacia arriba de la línea)
    const nx = (p.y - y) / len;
    const ny = -(p.x - x) / len;
    const sg = ny > 0 ? -1 : 1;
    const nxx = x + (p.x - x) * u + nx * arco * sg;
    const nyy = y + (p.y - y) * u + ny * arco * sg;
    x = nxx;
    y = nyy;
    if (f < p.t) break;
    x = p.x;
    y = p.y;
  }
  return {x, y};
};

/** posición de la punta en el cuadro f y velocidad (px por cuadro) */
export const posCursor = (f: number, paradas: Parada[]) => {
  const a = ptos(f, paradas);
  const b = ptos(f - 0.5, paradas);
  return {x: a.x, y: a.y, vel: Math.hypot(a.x - b.x, a.y - b.y) * 2};
};

const Flecha: React.FC<{tam: number; claro?: string}> = ({tam, claro = "#FFFFFF"}) => (
  <svg width={tam * 0.75} height={tam} viewBox="0 0 30 40" style={{display: "block", overflow: "visible"}}>
    <path d="M1.5 1.5 L1.5 33 L9.6 25.6 L15 38 L21 35.4 L15.6 23.4 L26.5 23.4 Z" fill={claro} stroke="#120C22" strokeWidth={2.2} strokeLinejoin="round" />
    <path d="M4 7 L4 26" stroke="rgba(255,255,255,0.9)" strokeWidth={1.2} strokeLinecap="round" opacity={0.6} />
  </svg>
);

const Pildora: React.FC<{texto: string; tono: "gris" | "violeta"}> = ({texto, tono}) => {
  const gris = tono === "gris";
  return (
    <div
      style={{
        height: 44, minWidth: 110, padding: "0 20px", boxSizing: "border-box", borderRadius: 22, display: "flex", alignItems: "center", justifyContent: "center",
        fontFamily: MONO, fontWeight: 700, fontSize: 26, letterSpacing: "0.12em", whiteSpace: "nowrap",
        color: gris ? "#14111B" : "#FFFFFF",
        background: gris ? "linear-gradient(180deg, #F4F4F6 0%, #C7C7CE 100%)" : "linear-gradient(180deg, #A586FF 0%, #7D54FA 55%, #6337E8 100%)",
        border: gris ? "1px solid rgba(255,255,255,0.9)" : "1px solid rgba(235,225,255,0.65)",
        boxShadow: gris
          ? "inset 0 1px 0 #fff, 0 8px 18px rgba(0,0,0,0.55)"
          : "inset 0 1px 0 rgba(255,255,255,0.55), 0 0 26px rgba(125,84,250,0.85), 0 0 60px rgba(125,84,250,0.4), 0 8px 18px rgba(0,0,0,0.5)",
        textShadow: gris ? "none" : "0 0 10px rgba(255,255,255,0.45)",
      }}
    >
      {texto}
    </div>
  );
};

export const Cursor: React.FC<CursorProps> = ({f, paradas, etiquetas, clics = [], entra = -1e9, sale, realce = [], lleva, estela = 4, tam = 56}) => {
  if (f < entra) return null;
  const vs = sale === undefined ? 0 : interpolate(f, [sale, sale + 3], [0, 1], C);
  if (vs >= 1) return null;
  const ve = interpolate(f, [entra, entra + 3], [0, 1], {...C, easing: OUT});
  const {x, y} = posCursor(f, paradas);

  // clic: baja a 0,9 en 2 cuadros y vuelve en 3; onda que se abre desde la punta
  let kc = 1;
  const ondas: React.ReactNode[] = [];
  clics.forEach((c, i) => {
    if (f >= c && f < c + 5) kc = Math.min(kc, f < c + 2 ? 1 - 0.1 * ((f - c) / 2) : 0.9 + 0.1 * ((f - c - 2) / 3));
    if (f >= c && f < c + 9) {
      const u = (f - c) / 9;
      ondas.push(
        <div key={i} style={{position: "absolute", left: x - 8 - 34 * u, top: y - 8 - 34 * u, width: 16 + 68 * u, height: 16 + 68 * u, borderRadius: "50%", border: `${3 - 2 * u}px solid rgba(225,212,255,${0.9 * (1 - u)})`, boxShadow: `0 0 16px rgba(150,110,255,${0.6 * (1 - u)})`}} />,
      );
    }
  });

  // etiqueta vigente y vuelta (rotateX 4 cuadros: la vieja cae a 90°, la nueva sube desde -90°)
  const orden = [...etiquetas].sort((a, b) => a.desde - b.desde);
  let idx = 0;
  orden.forEach((e, i) => {
    if (f >= e.desde) idx = i;
  });
  let rx = 0;
  let et = orden[idx];
  if (idx > 0 && f < orden[idx].desde + 4) {
    const u = (f - orden[idx].desde) / 4;
    if (u < 0.5) {
      et = orden[idx - 1];
      rx = 90 * (u / 0.5);
    } else rx = -90 * (1 - (u - 0.5) / 0.5);
  }
  const ke = realce.reduce((k, r) => {
    const s = r.escala ?? 1.4;
    const up = interpolate(f, [r.desde, r.desde + 3], [0, 1], {...C, easing: OUT});
    const dn = interpolate(f, [r.hasta, r.hasta + 4], [0, 1], {...C, easing: OUT});
    return k * (1 + (s - 1) * up * (1 - dn));
  }, 1);

  // estela: copias en cuadros anteriores y un trazo que se afina
  const copias: React.ReactNode[] = [];
  const traz: {x: number; y: number}[] = [];
  for (let k = 0; k <= 8; k++) traz.push(ptos(f - k * 0.45, paradas));
  const largo = Math.hypot(traz[0].x - traz[8].x, traz[0].y - traz[8].y);
  if (estela > 0 && largo > 12) {
    for (let k = estela; k >= 1; k--) {
      const p = ptos(f - k * 0.9, paradas);
      copias.push(
        <div key={k} style={{position: "absolute", left: p.x - 2, top: p.y - 2, opacity: 0.32 * (1 - k / (estela + 1)), filter: `blur(${k * 1.2}px)`}}>
          <Flecha tam={tam} claro="#D9CCFF" />
        </div>,
      );
    }
  }
  const op = ve * (1 - vs);
  return (
    <div style={{position: "absolute", inset: 0, opacity: op, pointerEvents: "none"}}>
      {largo > 12 ? (
        <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0, overflow: "visible"}}>
          {traz.slice(0, -1).map((p, i) => (
            <line key={i} x1={p.x + 6} y1={p.y + 10} x2={traz[i + 1].x + 6} y2={traz[i + 1].y + 10} stroke="#C9B4FF" strokeOpacity={0.55 * (1 - i / 8)} strokeWidth={10 * (1 - i / 8) + 1} strokeLinecap="round" />
          ))}
        </svg>
      ) : null}
      {copias}
      {lleva && f >= lleva.desde && f < lleva.hasta ? <div style={{position: "absolute", left: x + (lleva.dx ?? 0), top: y + (lleva.dy ?? 0)}}>{lleva.nodo(f)}</div> : null}
      {ondas}
      <div style={{position: "absolute", left: x - 2, top: y - 2, transform: `scale(${(0.5 + 0.5 * ve) * kc * (1 - 0.3 * vs)})`, transformOrigin: "2px 2px", filter: "drop-shadow(0 6px 10px rgba(0,0,0,0.6))"}}>
        <Flecha tam={tam} />
        <div style={{position: "absolute", left: tam * 0.62, top: tam * 0.8, perspective: 420}}>
          <div style={{transform: `rotateX(${rx}deg) scale(${ke})`, transformOrigin: "0% 50%", backfaceVisibility: "hidden"}}>
            <Pildora texto={et.texto} tono={et.tono ?? "violeta"} />
          </div>
        </div>
      </div>
    </div>
  );
};
