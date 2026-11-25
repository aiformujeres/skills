// Objeto compartido de la tanda 3 (E6 y E11, 03/10/26): la pared de 50 pantallitas, una por negocio (10 columnas x 5
// filas parada sobre el piso). Cada pantallita es el tablero chico de un negocio: barra de título, grilla, una curva que
// sube y tres barras. Sin letras: los rótulos de la pared son números de escala (columnas 01-10, filas 1-5).
// Cada escena decide el estado de cada pantalla con `est(k)` (cuándo se enciende, si se adelanta, si está en naranja).
import React from "react";
import {C, clamp01, eInOut, eOut, mezcla} from "../sis";
import {BORDE, Capa, FY, LINEA, Num, Obj, Pt, Svg, dPoli, pulso, rnd} from "../kit3d";

export const COLS = 10, FILAS = 5, NP = 50;
export const SW = 160, SH = 112, PX = 180, PY = 132;
// centro local de la pantalla k (columna c, fila r)
export const celda = (k: number) => {
  const c = k % COLS, r = Math.floor(k / COLS);
  return {c, r, x: -810 + c * PX, y: -264 + r * PY};
};
// estado de una pantalla: tl = cuándo se enciende; dz = cuánto se adelanta; nar = curva y borde en naranja (0-1);
// sel = borde naranja que queda; alto = cuánto sube la curva; dim = cuánto se apaga (0-1); flash = destello extra
export type EstP = {tl: number; dz?: number; nar?: number; sel?: number; alto?: number; dim?: number; flash?: number};

const FORMA = Array.from({length: NP}, (_, k) => ({
  p: 0.8 + rnd(k * 3.1 + 1) * 1.7,
  h: 0.42 + rnd(k * 5.7 + 2) * 0.38,
  f: rnd(k * 7.3 + 3) * 6,
  b: [0, 1, 2].map((j) => 0.25 + rnd(k * 11 + j) * 0.75),
  ti: rnd(k * 2.3 + 9),
}));
const NPT = 16;
export const curvaP = (k: number, alto: number, lat: number): Pt[] => {
  const F = FORMA[k];
  return Array.from({length: NPT}, (_, j) => {
    const u = j / (NPT - 1);
    const y = 98 - 64 * Math.min(1.18, F.h * alto) * lat * Math.pow(u, F.p) - 4 * Math.sin(u * 8 + F.f) * (1 - u);
    return [10 + u * 112, Math.max(24, y)] as Pt;
  });
};
// parte dibujada de una curva (x creciente): hasta la fracción q del ancho
const parte = (pts: Pt[], q: number): Pt[] => {
  const xm = pts[0][0] + (pts[pts.length - 1][0] - pts[0][0]) * q;
  const out: Pt[] = [];
  for (let j = 0; j < pts.length; j++) {
    if (pts[j][0] <= xm) out.push(pts[j]);
    else {
      const a = pts[j - 1], b = pts[j], k = (xm - a[0]) / (b[0] - a[0]);
      out.push([xm, a[1] + (b[1] - a[1]) * k]);
      break;
    }
  }
  return out;
};

export const Pantalla: React.FC<{t: number; k: number; e: EstP}> = ({t, k, e}) => {
  const enc = clamp01((t - e.tl) / 0.1);
  const dib = eInOut((t - e.tl - 0.03) / 0.32);
  const nar = clamp01(e.nar ?? 0), sel = clamp01(e.sel ?? 0);
  const lat = 1 + 0.1 * Math.sin(t * 5.3 + k * 1.9);
  const pts = curvaP(k, e.alto ?? 1, lat);
  const vis = dib > 0 ? parte(pts, dib) : [];
  const tip = vis.length ? vis[vis.length - 1] : pts[0];
  const col = mezcla("#C9CCD8", C.naranja, nar);
  const fl = Math.max(e.flash ?? 0, enc > 0 ? pulso(t, e.tl + 0.03, 0.03, 0.2) : 0);
  const naranjo = Math.max(nar, sel);
  const borde = naranjo > 0.02 ? mezcla("#3E4152", C.naranja, naranjo) : mezcla(LINEA, "#3B3E4F", enc);
  return (
    <>
      <div style={{position: "absolute", inset: 0, borderRadius: 7, background: "#0C0D14"}} />
      <div style={{position: "absolute", inset: 0, borderRadius: 7, background: "linear-gradient(170deg, #2C3145 0%, #1C1F2C 60%, #151721 100%)", opacity: enc,
        boxShadow: naranjo > 0.02 ? `0 0 ${10 + 14 * naranjo}px rgba(248,96,21,${(0.5 * naranjo).toFixed(3)})`
          : fl > 0.02 ? `0 0 ${(26 * fl).toFixed(1)}px rgba(255,150,90,${(0.55 * fl).toFixed(3)})` : undefined}} />
      <Svg w={SW} h={SH}>
        <rect x={1} y={1} width={SW - 2} height={SH - 2} rx={7} fill="none" stroke={borde} strokeWidth={naranjo > 0.3 ? 2.4 : 1.3} />
        <g opacity={enc}>
          {[0, 1, 2].map((j) => <circle key={j} cx={11 + j * 8} cy={11} r={2.4} fill={j === 0 ? "#4A4D5C" : "#2E3140"} />)}
          <rect x={40} y={9} width={30 + FORMA[k].ti * 40} height={4} rx={2} fill="#4A4D5C" />
          <path d="M8 20H152" stroke={LINEA} strokeWidth={1} />
          {[44, 66, 88].map((y) => <path key={y} d={`M10 ${y}H122`} stroke={LINEA} strokeWidth={1} />)}
          <path d="M10 98H122" stroke="#3A3D4C" strokeWidth={1.2} />
          {vis.length > 1 && (
            <>
              <path d={`${dPoli(vis)}L${tip[0]} 98L10 98Z`} fill={col} opacity={0.1 + 0.08 * nar} />
              <path d={dPoli(vis)} fill="none" stroke={col} strokeWidth={3.4 + 0.6 * nar} strokeLinejoin="round" strokeLinecap="round" />
              <circle cx={tip[0]} cy={tip[1]} r={4.6} fill={dib < 1 || nar > 0.3 ? C.naranja : "#E8E9EF"} />
            </>
          )}
          {FORMA[k].b.map((b, j) => {
            const h = 70 * b * eOut((t - e.tl - 0.08 - j * 0.04) / 0.3) * (0.92 + 0.08 * Math.sin(t * 4 + j + k));
            return <rect key={j} x={130 + j * 8} y={98 - h} width={5} height={Math.max(0, h)} rx={1.5} fill={j === 2 && nar > 0.3 ? C.naranja : "#3E4152"} />;
          })}
        </g>
        {/* destello de encendido: la pantalla se llena de luz cálida y se apaga en ~0,2 s (se lee la ola en plano general) */}
        {fl > 0.01 && <rect x={0} y={0} width={SW} height={SH} rx={7} fill="#FFD6B8" opacity={0.4 * Math.max(e.flash ?? 0, enc > 0 ? pulso(t, e.tl + 0.03, 0.03, 0.14) : 0)} />}
        {fl > 0.01 && <rect x={-1} y={-1} width={SW + 2} height={SH + 2} rx={8} fill="none" stroke="#FFC7A0" strokeWidth={3.2} opacity={fl} />}
      </Svg>
    </>
  );
};

// la pared: marco de fondo (rieles, patas hasta el piso, números de escala) y las 50 pantallas
export const Muro: React.FC<{t: number; o: Obj; filtro?: string; est: (k: number) => EstP; op?: number; fig?: string; marco?: number}> = ({
  t, o, filtro, est, op = 1, fig = "fig. 02", marco = 1,
}) => {
  const piso = FY - o.y; // y local del piso
  const H = piso + 420;
  return (
    <>
      <Capa o={o} x={-960} y={-420} z={-18} w={1920} h={H} filtro={filtro} op={op * marco}>
        <Svg w={1920} h={H}>
          {/* rieles detrás de cada fila y patas hasta el piso */}
          {Array.from({length: FILAS}, (_, r) => {
            const y = 420 - 264 + r * PY;
            return <path key={r} d={`M40 ${y - 30}H1880M40 ${y + 30}H1880`} stroke={BORDE} strokeWidth={2} opacity={0.8} />;
          })}
          {[40, 1880].map((x) => (
            <g key={x}>
              <path d={`M${x} ${420 - 340}V${H}`} stroke={BORDE} strokeWidth={5} />
              <path d={`M${x - 40} ${H - 2}H${x + 40}`} stroke={BORDE} strokeWidth={5} />
            </g>
          ))}
          <path d={`M40 ${420 - 340}H1880`} stroke={BORDE} strokeWidth={4} />
          {Array.from({length: COLS}, (_, c) => (
            <Num key={c} x={960 - 810 + c * PX} y={420 - 352} s={String(c + 1).padStart(2, "0")} size={18} al="middle" />
          ))}
          {Array.from({length: FILAS}, (_, r) => <Num key={r} x={18} y={420 - 258 + r * PY} s={String(r + 1)} size={18} al="middle" />)}
          <Num x={40} y={420 + 380} s={fig} size={18} />
        </Svg>
      </Capa>
      {Array.from({length: NP}, (_, k) => {
        const cl = celda(k), e = est(k);
        const f = (e.dim ?? 0) > 0.01 ? [filtro, `brightness(${(1 - 0.62 * (e.dim ?? 0)).toFixed(3)})`].filter(Boolean).join(" ") : filtro;
        return (
          <Capa key={k} o={o} x={cl.x - SW / 2} y={cl.y - SH / 2} z={e.dz ?? 0} w={SW} h={SH} filtro={f} op={op}>
            <Pantalla t={t} k={k} e={e} />
          </Capa>
        );
      })}
    </>
  );
};
