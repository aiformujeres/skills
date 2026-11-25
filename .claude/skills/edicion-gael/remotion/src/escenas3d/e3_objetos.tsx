// Piezas compartidas de E3 y E4 (tanda 2): mesa acostada en el piso, cursor de mouse en el mundo (el blanco del
// cliente y el naranja de Persona) y tilde dibujada. Lo demás está en el kit (src/kit3d.tsx).
import React from "react";
import {C, clamp01, eInOut, eOut, lerp} from "../sis";
import {BORDE, Cam, Capa, FY, Num, Svg, V3, aCam, enPant, res} from "../kit3d";

// mesa: alfombra oscura acostada en el piso; el borde se dibuja desde t0 y lleva marcas de escala en el canto
export const Mesa: React.FC<{x: number; z: number; w: number; d: number; t: number; t0: number; color?: string; n0?: number}> = ({x, z, w, d, t, t0, color = BORDE, n0 = 0}) => {
  const k = eOut((t - t0) / 0.45);
  if (k <= 0) return null;
  return (
    <Capa o={{x, y: FY - 1, z, ry: 0}} x={-w / 2} y={0} z={-d / 2} w={w} h={d} extra="rotateX(90deg)">
      <div style={{position: "absolute", inset: 0, background: "rgba(15,16,24,0.6)", opacity: k}} />
      <Svg w={w} h={d}>
        <rect x={2} y={2} width={w - 4} height={d - 4} fill="none" stroke={color} strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - k} />
        {Array.from({length: Math.floor(w / 100) + 1}, (_, j) => (
          <g key={j} opacity={clamp01(k * 1.6 - j / Math.floor(w / 100))}>
            <path d={`M${j * 100} ${d - 4}v${j % 5 === 0 ? -34 : -16}`} stroke={C.gris} strokeWidth={2} />
            {j % 5 === 0 && <Num x={j * 100 + 8} y={d - 18} s={String(n0 + j * 10)} size={26} />}
          </g>
        ))}
      </Svg>
    </Capa>
  );
};

// tilde dibujada (no letra): círculo que rebota y trazo que se dibuja
export const Tilde: React.FC<{x: number; y: number; t: number; t0: number; color?: string; r?: number}> = ({x, y, t, t0, color = C.blanco, r = 22}) => {
  if (t < t0) return null;
  const s = res((t - t0) / 0.3), d = eOut((t - t0 - 0.04) / 0.16);
  const nar = color === C.naranja;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} style={{filter: nar ? "drop-shadow(0 0 6px rgba(248,96,21,0.7))" : undefined}}>
      <circle r={r} fill={nar ? C.naranja : "#1E2029"} stroke={color} strokeWidth={2.5} />
      <path d={`M${-r * 0.45} ${r * 0.02}L${-r * 0.1} ${r * 0.36}L${r * 0.5} ${-r * 0.34}`} fill="none" stroke={nar ? "#FFF6EE" : color} strokeWidth={r * 0.17}
        strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - d} />
    </g>
  );
};

// cursor de mouse que vive en el mundo: va de punto en punto (coordenadas del mundo) y hace clic; se dibuja en un svg
// de pantalla (encima de los planos) con el tamaño que le da la perspectiva
export type PasoC = {p: V3; t: number; clic?: boolean};
export const posCursor = (pasos: PasoC[], t: number): V3 => {
  let q: V3 = pasos[0].p;
  for (let j = 1; j < pasos.length; j++) {
    const a = pasos[j - 1], b = pasos[j];
    if (t >= a.t) {
      const u = eInOut((t - a.t) / Math.max(0.05, b.t - a.t - 0.04));
      q = [lerp(a.p[0], b.p[0], u), lerp(a.p[1], b.p[1], u), lerp(a.p[2], b.p[2], u)];
    }
  }
  return q;
};
export const CursorM: React.FC<{c: Cam; t: number; pasos: PasoC[]; t0: number; t1: number; color?: string; temblor?: number; k?: number}> = ({
  c, t, pasos, t0, t1, color = C.blanco, temblor = 0, k = 1.9,
}) => {
  const op = clamp01((t - t0) / 0.1) * (1 - clamp01((t - (t1 - 0.12)) / 0.12));
  if (op <= 0) return null;
  const w = posCursor(pasos, t);
  const p = aCam(c, [w[0] + temblor * Math.sin(t * 97), w[1] + temblor * Math.sin(t * 73 + 1), w[2]]);
  if (p[2] < 200) return null;
  const [x, y] = enPant(p, c.P), e = (c.P / p[2]) * k;
  let clic = 99;
  pasos.forEach((q, j) => { if (j > 0 && t >= q.t && q.clic !== false) clic = (t - q.t) * 30; });
  const s = clic < 3 ? 0.84 : 1, r = clic < 8 ? clic / 8 : 2;
  const nar = color === C.naranja;
  return (
    <g opacity={op}>
      {r < 1 && <circle cx={x} cy={y} r={(12 + 34 * r) * e} fill="none" stroke={color} strokeWidth={2.5} opacity={0.8 * (1 - r)} />}
      <path d="M0 0L0 34L9 26L15.5 40L21.5 37.2L15 23.8L27 23.8Z" fill={color} stroke={nar ? "#3A1A08" : C.fondo} strokeWidth={1.6} strokeLinejoin="round"
        transform={`translate(${x} ${y}) scale(${e * s})`} style={{filter: nar ? "drop-shadow(0 0 7px rgba(248,96,21,0.75))" : undefined}} />
    </g>
  );
};
