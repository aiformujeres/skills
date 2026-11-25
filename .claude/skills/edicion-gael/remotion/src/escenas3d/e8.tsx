// E8 (03/10/26): "Y en menos de 14 días vamos a poder implementar esta estrategia en tu negocio."
// Calendario de escritorio con dos semanas que se tachan en ráfaga mientras el cronómetro da la vuelta; viaje al fondo
// al sistema de E5 en chico (hoja, línea de tiempo, panel) que se enchufa por un cable en el piso al tablero del
// negocio; en "negocio" llega la chispa, el tablero destella y su curva sube. Tiempo: segundos de la voz.
import React from "react";
import {AbsoluteFill} from "remotion";
import {C, clamp01, eInOut, eOut, eViaje, lerp, smooth} from "../sis";
import {
  BORDE, Cam, Capa, Chispa, Cuerpo, Destello, Escena3D, Escenario, FY, Fase, LINEA, Num, Obj, PANEL, PAPEL, Piso, PropsEscena, Pt, Rotulo,
  Sombras, Sust, Svg, TINTA, TINTA2, TrazoLuz, V3, Verbo, W, aCam, aMundo, bez, bisagra, camA, camFases, dPoli, dof, enPant, enPoli, entra,
  movDe, pulso, res, rnd, sacudon, useTiempo,
} from "../kit3d";

// ---------- objetos ----------
const OCal: Obj = {x: 0, y: 0, z: 0, ry: 12};
const OG2: Obj = {x: -1760, y: 30, z: -1380, ry: 14}; // hoja de guion en chico
const OV2: Obj = {x: -1230, y: 60, z: -1720, ry: -12}; // línea de tiempo en chico
const OK2: Obj = {x: -1620, y: -80, z: -2080, ry: 10}; // panel de campaña en chico
const OB: Obj = {x: 0, y: -40, z: -3500, ry: 10}; // tablero del negocio
const objetos = () => [OCal, OG2, OV2, OK2, OB];

// ---------- cámara ----------
const CA0 = camA(OCal, 1500, 6, 6, 0, 40), CA1 = camA(OCal, 1455, 8, 6.6, 0, 40);
const CIN: Cam = {...CA0, tx: -420, yaw: 10, D: 1700}; // viene de la izquierda: el contenido corre a la izquierda
const CS0: Cam = {tx: -1500, ty: -60, tz: -1700, D: 1800, yaw: -5, pitch: 9, roll: 0, P: 1500};
const CS1: Cam = {...CS0, D: 1730, yaw: -7.5};
const CB0 = camA(OB, 1500, -6, 6, 0, -20), CB1 = camA(OB, 1450, -8, 6.6, 0, -20);
const CBX: Cam = {...CB1, ty: CB1.ty - 120}; // salida abajo: la cámara sube, el contenido baja
const FASES: Fase[] = [
  {t0: 21.3, t1: 21.62, a: CIN, b: CA0, e: eOut},
  {t0: 21.62, t1: 22.4, a: CA0, b: CA1, e: (x) => x},
  {t0: 22.4, t1: 22.7, a: CA1, b: CS0, e: eViaje, giro: -12, bache: 0.3, alabeo: 2.5},
  {t0: 22.7, t1: 24.18, a: CS0, b: CS1, e: (x) => x},
  {t0: 24.18, t1: 24.48, a: CS1, b: CB0, e: eViaje, giro: 12, bache: 0.25, alabeo: -2.5},
  {t0: 24.48, t1: 24.97, a: CB0, b: CB1, e: (x) => x},
  {t0: 24.97, t1: 25.14, a: CB1, b: CBX, e: (x) => x * x},
];
export const camara = (t: number) => {
  const c = camFases(FASES, t);
  c.ty += sacudon(t, 21.84); // golpe del 14
  return c;
};

// ---------- palabras (medidas en la voz: "esta" 23,64; "tu" 24,34; "negocio" 24,52, fin 24,95) ----------
const WA: W[] = [{s: "Y", t: 21.4, fin: 21.5}, {s: "en", t: 21.5, fin: 21.56}, {s: "menos", t: 21.56, fin: 21.7}, {s: "de", t: 21.7, fin: 21.8}];
const N14: W = {s: "14", t: 21.82, fin: 22.1};
const NDIAS: W = {s: "DÍAS", t: 22.24, fin: 22.46};
const WB1: W[] = [{s: "vamos", t: 22.52, fin: 22.66}, {s: "a", t: 22.66, fin: 22.72}, {s: "poder", t: 22.72, fin: 22.94}];
const WB2: W[] = [{s: "implementar", t: 22.94, fin: 23.54}, {s: "esta", t: 23.64, fin: 23.8}];
const NE: W = {s: "ESTRATEGIA", t: 23.86, fin: 24.24};
const WT: W[] = [{s: "en", t: 24.27, fin: 24.34}, {s: "tu", t: 24.34, fin: 24.5}];
const NN: W = {s: "NEGOCIO.", t: 24.52, fin: 24.95};

// ---------- utilidades: líneas 3D (cable en el piso, se recortan contra la cámara) ----------
const sub = (pts: V3[], paso = 70): V3[] => {
  const r: V3[] = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1];
    const n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) / paso));
    for (let k = 0; k < n; k++) r.push([lerp(a[0], b[0], k / n), lerp(a[1], b[1], k / n), lerp(a[2], b[2], k / n)]);
  }
  r.push(pts[pts.length - 1]);
  return r;
};
const dProy = (c: Cam, pts: V3[]) => {
  let d = "", pen = false;
  for (const p of pts) {
    const q = aCam(c, p);
    if (q[2] < 140) { pen = false; continue; }
    const s = enPant(q, c.P);
    d += `${pen ? "L" : "M"}${s[0].toFixed(1)} ${s[1].toFixed(1)}`;
    pen = true;
  }
  return d;
};
const punto = (c: Cam, p: V3): Pt | null => {
  const q = aCam(c, p);
  return q[2] < 140 ? null : enPant(q, c.P);
};
// cable: oscuro desde t0, se dibuja con punta de luz (dib), queda encendido; chispa que lo recorre (chis)
const Linea3D: React.FC<{c: Cam; t: number; pts: V3[]; t0: number; dib: [number, number]; chis?: [number, number]; ancho?: number}> = ({c, t, pts, t0, dib, chis, ancho = 2.5}) => {
  if (t < t0) return null;
  const n = pts.length - 1;
  const f = eInOut((t - dib[0]) / dib[1]);
  const hasta = pts.slice(0, Math.max(1, Math.round(f * n)) + 1);
  const u = chis ? (t - chis[0]) / chis[1] : -1;
  const encendido = u >= 1 ? 1 : 0.55;
  const cab = f > 0 && f < 1 ? punto(c, hasta[hasta.length - 1]) : null;
  const ic = Math.round(clamp01(u) * n);
  const pc = u > 0 && u < 1.05 ? punto(c, pts[Math.min(n, ic)]) : null;
  return (
    <g>
      <path d={dProy(c, pts)} fill="none" stroke="#3A2A22" strokeWidth={ancho + 3} opacity={clamp01((t - t0) / 0.2)} />
      {f > 0 && <path d={dProy(c, hasta)} fill="none" stroke={C.naranja} strokeWidth={ancho} opacity={encendido} style={{filter: "drop-shadow(0 0 5px rgba(248,96,21,0.6))"}} />}
      {u > 0 && u < 1.05 && <path d={dProy(c, pts.slice(Math.max(0, ic - 7), ic + 1))} fill="none" stroke="#FFB27A" strokeWidth={ancho + 3} strokeLinecap="round" style={{filter: "blur(1.5px)"}} />}
      {cab && <Chispa x={cab[0]} y={cab[1]} k={0.5} />}
      {pc && <Chispa x={pc[0]} y={pc[1]} k={0.95} />}
    </g>
  );
};

// =====================================================================================
// CALENDARIO de escritorio: dos semanas (14 casillas) que se tachan en ráfaga + cronómetro
// =====================================================================================
const CW = 600, CH = 560, CX0 = 30, CEL = 72, GAP = 6, CELH = 132, FILAS = [130, 270];
const T_X = (k: number) => 21.86 + k * 0.038; // tachón de cada casilla (14 en 0,53 s)
const T_FIN = 22.36; // la aguja completa la vuelta y el calendario destella

const cuna = (cx: number, cy: number, r: number, a: number) => {
  if (a <= 0.5) return "";
  if (a >= 359.5) return `M${cx - r} ${cy}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0Z`;
  const x = cx + r * Math.sin(a * Math.PI / 180), y = cy - r * Math.cos(a * Math.PI / 180);
  return `M${cx} ${cy}L${cx} ${cy - r}A${r} ${r} 0 ${a > 180 ? 1 : 0} 1 ${x.toFixed(1)} ${y.toFixed(1)}Z`;
};

const Crono: React.FC<{t: number}> = ({t}) => {
  const cx = 110, cy = 145, r = 86;
  const vuelta = eInOut((t - 21.8) / (T_FIN - 21.8));
  const ang = 360 * vuelta + Math.max(0, t - T_FIN) * 50 + (t < 21.8 ? 6 * Math.sin(t * 9) : 0);
  const aprieta = t > 21.76 && t < 21.86 ? 7 : 0;
  const onda = clamp01((t - 21.78) / 0.22);
  const tip = (rr: number, a: number) => [cx + rr * Math.sin(a * Math.PI / 180), cy - rr * Math.cos(a * Math.PI / 180)];
  const [nx, ny] = tip(r - 12, ang), [bx, by] = tip(-18, ang);
  return (
    <Svg w={220} h={250}>
      <rect x={97} y={24 + aprieta} width={26} height={26} rx={4} fill="#8A8D9C" stroke="#3A3D4C" strokeWidth={2} />
      <rect x={90} y={14 + aprieta} width={40} height={12} rx={4} fill={aprieta ? C.naranja : "#C3C5D0"} style={{filter: aprieta ? "drop-shadow(0 0 8px rgba(248,96,21,0.6))" : undefined}} />
      <circle cx={cx} cy={cy} r={r + 12} fill="#2A2C38" stroke="#4A4D5C" strokeWidth={3} />
      <circle cx={cx} cy={cy} r={r} fill="#ECE8E1" />
      <path d={cuna(cx, cy, r - 4, Math.min(360, ang))} fill={C.naranja} opacity={0.2} />
      {Array.from({length: 60}, (_, k) => {
        const may = k % 5 === 0, [x1, y1] = tip(r - 4, k * 6), [x2, y2] = tip(r - (may ? 16 : 9), k * 6);
        return <path key={k} d={`M${x1} ${y1}L${x2} ${y2}`} stroke={k * 6 <= ang && vuelta < 1.001 && t > 21.8 ? C.naranja : TINTA} strokeWidth={may ? 2.4 : 1.2} />;
      })}
      {[0, 15, 30, 45].map((n, k) => {
        const [x, y] = tip(r - 32, k * 90);
        return <Num key={k} x={x} y={y + 5} s={String(n)} size={15} w={700} al="middle" color={TINTA} />;
      })}
      <Num x={cx} y={cy + 42} s="τ" size={16} al="middle" color={TINTA2} />
      <path d={`M${bx} ${by}L${nx} ${ny}`} stroke={C.naranja} strokeWidth={4} strokeLinecap="round" style={{filter: "drop-shadow(0 0 4px rgba(248,96,21,0.6))"}} />
      <circle cx={cx} cy={cy} r={7} fill={TINTA} stroke={C.naranja} strokeWidth={2} />
      {onda > 0 && onda < 1 && <circle cx={cx} cy={cy} r={r + 14 + 40 * onda} fill="none" stroke={C.naranja} strokeWidth={2} opacity={0.7 * (1 - onda)} />}
    </Svg>
  );
};

const Calendario: React.FC<{t: number; o: Obj; filtro?: string; rot: number}> = ({t, o, filtro, rot}) => {
  const sube = entra(t, 21.34, 0.5);
  const lev = bisagra(CH, 82 * (1 - sube));
  const op = clamp01(sube * 3) * (1 - smooth(22.66, 22.74, t));
  const sc = entra(t, 21.46, 0.42);
  const flash = pulso(t, T_FIN, 0.04, 0.24);
  const avance = clamp01((t - 21.86) / (T_FIN - 21.86));
  let chis: Pt | null = null;
  const celdas = Array.from({length: 14}, (_, k) => {
    const x = CX0 + (k % 7) * (CEL + GAP), y = FILAS[Math.floor(k / 7)];
    const ap = eOut((t - (21.44 + k * 0.022)) / 0.18);
    const u1 = clamp01((t - T_X(k)) / 0.06), u2 = clamp01((t - T_X(k) - 0.025) / 0.06);
    const a: Pt = [x + 12, y + CELH - 16], b: Pt = [x + CEL - 12, y + 18], a2: Pt = [x + 12, y + 18], b2: Pt = [x + CEL - 12, y + CELH - 16];
    if (u2 > 0 && u2 < 1) chis = [lerp(a2[0], b2[0], u2), lerp(a2[1], b2[1], u2)];
    else if (u1 > 0 && u1 < 1) chis = [lerp(a[0], b[0], u1), lerp(a[1], b[1], u1)];
    const brillo = t < T_X(k) + 0.2 ? 1 : 0.4;
    return (
      <g key={k} opacity={ap} transform={`translate(0 ${10 * (1 - ap)})`}>
        <rect x={x} y={y} width={CEL} height={CELH} rx={3} fill={u1 > 0 ? "#F2C9AE" : "#F1EDE7"} stroke="#BDB7AE" strokeWidth={1.2} />
        <Num x={x + 9} y={y + 24} s={String(k + 1)} size={20} w={700} color={u1 > 0 ? "#9A4A22" : TINTA} />
        {u1 > 0 && <path d={`M${a[0]} ${a[1]}L${lerp(a[0], b[0], u1)} ${lerp(a[1], b[1], u1)}`} stroke={C.naranja} strokeWidth={7} strokeLinecap="round"
          style={{filter: `drop-shadow(0 0 ${4 * brillo}px rgba(248,96,21,${0.7 * brillo}))`}} />}
        {u2 > 0 && <path d={`M${a2[0]} ${a2[1]}L${lerp(a2[0], b2[0], u2)} ${lerp(a2[1], b2[1], u2)}`} stroke={C.naranja} strokeWidth={7} strokeLinecap="round"
          style={{filter: `drop-shadow(0 0 ${4 * brillo}px rgba(248,96,21,${0.7 * brillo}))`}} />}
      </g>
    );
  });
  const cp = chis as Pt | null;
  return (
    <>
      <Capa o={o} x={-300} y={-40} z={-20} w={CW} h={CH} extra={lev} filtro={filtro} op={op}>
        <div style={{position: "absolute", inset: 0, background: "#8E8A84", borderRadius: 6, transform: "rotate(-1.8deg) translate(-10px,-6px)"}} />
      </Capa>
      <Capa o={o} x={-300} y={-40} w={CW} h={CH} extra={lev} filtro={filtro} op={op}>
        <div style={{position: "absolute", inset: 0, borderRadius: 6, background: `linear-gradient(100deg, #EFEBE4 0%, ${PAPEL} 55%, #C9C4BC 100%)`}} />
        <Svg w={CW} h={CH}>
          <rect x={0} y={0} width={CW} height={44} rx={6} fill={TINTA} />
          {Array.from({length: 9}, (_, k) => <rect key={k} x={44 + k * 64} y={-16} width={12} height={36} rx={6} fill="#9A9DAC" stroke="#3A3D4C" strokeWidth={1.5} />)}
          <rect x={30} y={66} width={170 * eOut((t - 21.42) / 0.25)} height={16} rx={2} fill={TINTA} />
          <rect x={214} y={70} width={70 * eOut((t - 21.48) / 0.25)} height={9} rx={2} fill={TINTA2} />
          <Num x={570} y={82} s="01 · 14" size={16} w={600} al="end" color={TINTA2} />
          {Array.from({length: 7}, (_, k) => <rect key={k} x={CX0 + k * (CEL + GAP) + 24} y={108} width={24} height={6} rx={2} fill={k > 4 ? "#A8836C" : TINTA2} />)}
          {celdas}
          {/* regla de avance: 0 a 14 */}
          <path d={`M30 470H380`} stroke="#BDB7AE" strokeWidth={6} strokeLinecap="round" />
          <path d={`M30 470H${30 + 350 * avance}`} stroke={C.naranja} strokeWidth={6} strokeLinecap="round" opacity={avance > 0 ? 1 : 0} />
          {Array.from({length: 15}, (_, k) => (
            <g key={k}>
              <path d={`M${30 + k * 25} 482v${k % 7 === 0 ? 12 : 6}`} stroke={TINTA2} strokeWidth={1.2} />
              {k % 7 === 0 && <Num x={30 + k * 25} y={512} s={String(k)} size={15} w={600} al="middle" color={TINTA2} />}
            </g>
          ))}
          {cp && <Chispa x={cp[0]} y={cp[1]} k={0.55} />}
        </Svg>
        <Destello op={flash} />
      </Capa>
      <Capa o={o} x={190} y={300} z={60} w={220} h={250} extra={bisagra(250, 82 * (1 - sc))} filtro={filtro} op={clamp01(sc * 3) * op}>
        <Crono t={t} />
      </Capa>
      <Capa o={o} x={-300} y={536} w={300} h={30} filtro={filtro} op={clamp01(sube * 2) * op}>
        <Svg w={300} h={30}><Num x={0} y={18} s="fig. 01" size={16} /></Svg>
      </Capa>
      <Capa o={o} x={-330} y={-420} z={40} w={900} h={380} filtro={filtro} op={rot * op}>
        <Verbo t={t} ws={WA} x={0} y={64} size={50} cursorHasta={21.8} />
        <Sust t={t} w={N14} x={-8} y={330} size={300} wdth={112} caida />
        <Sust t={t} w={NDIAS} x={392} y={330} size={130} wdth={112} />
      </Capa>
    </>
  );
};

// =====================================================================================
// EL SISTEMA DE E5 EN CHICO: hoja, línea de tiempo, panel (se levantan en "implementar")
// =====================================================================================
const T_SUBE = [22.6, 22.67, 22.74];
const Marco: React.FC<{w: number; h: number; borde: number; flash: number}> = ({w, h, borde, flash}) => (
  <>
    <div style={{position: "absolute", inset: 0, background: PANEL, borderRadius: 10, opacity: borde}} />
    <Svg w={w} h={h}>
      <rect x={1} y={1} width={w - 2} height={h - 2} rx={10} fill="none" stroke={BORDE} strokeWidth={1.5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - borde} />
      <g opacity={borde}>{[0, 1, 2].map((k) => <circle key={k} cx={18 + k * 15} cy={15} r={4} fill={k === 0 ? "#4A4D5C" : "#2E3140"} />)}</g>
      <path d={`M0 29H${w}`} stroke={LINEA} strokeWidth={1.2} opacity={borde} />
    </Svg>
    <Destello op={flash} />
  </>
);

const MiniHoja: React.FC<{t: number}> = ({t}) => {
  const filas = Array.from({length: 13}, (_, i) => {
    const y = 58 + i * 23 + (i > 5 ? 16 : 0), enc = i === 0 || i === 6;
    const x0 = enc ? 34 : i % 3 === 2 ? 90 : 34, x1 = enc ? 150 + rnd(i) * 40 : 200 + rnd(i + 9) * 60;
    return {y, x0, x1, h: enc ? 9 : 6, t0: 22.72 + i * 0.085, col: enc ? TINTA : TINTA2};
  });
  let cx = 34, cy = 58;
  return (
    <div style={{position: "absolute", inset: 0, background: `linear-gradient(100deg, #EFEBE4 0%, ${PAPEL} 55%, #C9C4BC 100%)`,
      clipPath: "polygon(0 0, 90% 0, 100% 7%, 100% 100%, 0 100%)"}}>
      <Svg w={300} h={390}>
        <path d="M270 0V27H300Z" fill="#BDB7AE" />
        {filas.map((q, i) => {
          const u = clamp01((t - q.t0) / 0.07);
          if (u <= 0) return null;
          const xr = lerp(q.x0, q.x1, u);
          cx = xr; cy = q.y;
          return (
            <g key={i}>
              {i === 0 && <rect x={q.x0 - 4} y={q.y - 13} width={(q.x1 - q.x0 + 8) * eOut((t - 23.6) / 0.2)} height={17} fill={C.naranja} opacity={0.3} />}
              <rect x={q.x0} y={q.y - q.h} width={xr - q.x0} height={q.h} rx={1} fill={q.col} />
              {(i === 0 || i === 6) && <Num x={20} y={q.y} s={i === 0 ? "1" : "2"} size={12} w={700} al="middle" color={TINTA} />}
            </g>
          );
        })}
        <rect x={cx + 2} y={cy - 10} width={6} height={12} fill={C.naranja} opacity={t > 22.72 && Math.floor(t * 6) % 2 === 0 ? 1 : 0} />
        <Num x={150} y={372} s="· 1 ·" size={11} color="#9C988F" al="middle" />
      </Svg>
    </div>
  );
};

const MiniVideo: React.FC<{t: number}> = ({t}) => {
  const W0 = 60, W1 = 480;
  const ph = W0 + (((t - 22.84) * 190) % (W1 - W0));
  const clips = [[0, 80], [84, 96], [184, 60], [248, 92], [344, 72]];
  return (
    <Svg w={500} h={300}>
      {Array.from({length: 15}, (_, k) => <g key={k}><path d={`M${W0 + k * 30} 52v${k % 5 === 0 ? -10 : -5}`} stroke={C.gris} strokeWidth={1.1} />{k % 5 === 0 && <Num x={W0 + k * 30 + 3} y={43} s={String(k / 5)} size={11} />}</g>)}
      {[[66, 130], [140, 196], [206, 250]].map(([a, b], k) => (
        <g key={k}>
          <rect x={10} y={a + 4} width={W0 - 22} height={b - a - 8} rx={3} fill="#1A1C26" stroke={LINEA} />
          <circle cx={W0 - 20} cy={(a + b) / 2} r={3} fill={k === 0 ? C.naranja : "#4A4D5C"} />
        </g>
      ))}
      {clips.map(([x, w], k) => {
        const e = entra(t, 22.76 + k * 0.045, 0.34), xx = W0 + x + 200 * (1 - e);
        return (
          <g key={k} opacity={clamp01((t - 22.76 - k * 0.045) / 0.08)}>
            <rect x={xx} y={68} width={w} height={60} rx={4} fill={k % 2 ? "#2B2E3A" : "#30333F"} stroke="#454858" />
            <rect x={xx} y={68} width={w} height={12} rx={4} fill="#3A3D4C" />
            {k % 2 === 0 ? <circle cx={xx + w / 2} cy={104} r={11} fill="#8D90A0" /> : <path d={`M${xx + 2} 118L${xx + w * 0.4} 96L${xx + w * 0.7} 110L${xx + w - 2} 92V126H${xx + 2}Z`} fill="#4A4D5C" />}
          </g>
        );
      })}
      {Array.from({length: 104}, (_, k) => {
        const x = W0 + k * 4, a = 0.2 + 0.8 * Math.abs(Math.sin(k * 0.19) * Math.sin(k * 0.05 + 1)), cr = eOut((t - 22.84 - k * 0.002) / 0.25);
        const h = (2 + 20 * a) * cr;
        return <rect key={k} x={x} y={168 - h} width={2} height={h * 2} fill={x < ph && t > 22.84 ? "#D9DAE2" : "#6E7182"} />;
      })}
      <path d={`M${W0} 228H${W1}`} stroke="#3A3D4C" strokeWidth={5} strokeLinecap="round" opacity={eOut((t - 22.84) / 0.2)} />
      {t > 22.84 && <g><path d={`M${ph} 34V256`} stroke={C.naranja} strokeWidth={2} /><path d={`M${ph - 7} 34h14l-7 9z`} fill={C.naranja} /></g>}
      <Num x={490} y={20} s={`00:00:0${Math.floor(Math.max(0, t - 22.84) * 2) % 10}`} size={12} color={C.grisClaro} al="end" />
    </Svg>
  );
};

const CURVA_K: Pt[] = bez([280, 268], [350, 262], [410, 210], [478, 92], 20);
const T_INT = [22.98, 23.12, 23.26];
const MiniPanel: React.FC<{t: number}> = ({t}) => {
  const dib = clamp01((t - 23.36) / 0.45), pk = enPoli(CURVA_K, eInOut(dib));
  return (
    <Svg w={500} h={330}>
      {[0, 1, 2].map((k) => {
        const y = 72 + k * 58, on = res((t - T_INT[k]) / 0.2), ap = eOut((t - 22.8 - k * 0.05) / 0.25);
        return (
          <g key={k} opacity={ap}>
            <rect x={24} y={y - 6} width={[120, 96, 136][k]} height={9} rx={2} fill="#8A8D9C" />
            <rect x={24} y={y + 12} width={[80, 64, 92][k]} height={6} rx={2} fill="#4A4D5C" />
            <rect x={182} y={y - 10} width={54} height={28} rx={14} fill={on > 0.5 ? C.naranja : "#1E2029"} stroke={on > 0.5 ? C.naranja : "#4A4D5C"} strokeWidth={1.5}
              style={{filter: on > 0.5 ? "drop-shadow(0 0 7px rgba(248,96,21,0.55))" : undefined}} />
            <circle cx={196 + 26 * on} cy={y + 4} r={10} fill={on > 0.5 ? "#FFF6EE" : "#6F7282"} />
            {Math.abs(t - T_INT[k] - 0.06) < 0.12 && <circle cx={209} cy={y + 4} r={14 + 34 * clamp01((t - T_INT[k]) / 0.18)} fill="none" stroke={C.naranja} strokeWidth={2} opacity={0.7 * (1 - clamp01((t - T_INT[k]) / 0.18))} />}
          </g>
        );
      })}
      {[0.4, 0.55, 0.5, 0.7, 0.92].map((b, k) => {
        const h = 60 * b * res((t - 23.3 - k * 0.04) / 0.3);
        return <rect key={k} x={24 + k * 42} y={300 - h} width={30} height={Math.max(0, h)} rx={3} fill={k === 4 ? C.naranja : "#3A3D4C"} />;
      })}
      <path d="M260 29V316" stroke={LINEA} strokeWidth={1.2} />
      {[0, 1, 2, 3, 4].map((k) => <g key={k} opacity={eOut((t - 22.84 - k * 0.03) / 0.3)}><path d={`M280 ${268 - k * 50}H480`} stroke={k === 0 ? "#4A4D5C" : LINEA} strokeWidth={1.1} /><Num x={274} y={272 - k * 50} s={String(k * 2)} size={11} al="end" /></g>)}
      <path d={dPoli(bez([280, 262], [360, 258], [420, 246], [478, 232], 12))} fill="none" stroke="#6F7282" strokeWidth={1.6} strokeDasharray="5 5" opacity={0.8 * eOut((t - 22.9) / 0.3)} />
      <TrazoLuz pts={CURVA_K} t0={23.36} dur={0.45} w={3} k={0.7} />
      {dib >= 1 && <circle cx={pk[0]} cy={pk[1]} r={8 + 16 * (((t - 23.81) * 1.6) % 1)} fill="none" stroke={C.naranja} strokeWidth={2} opacity={0.8 * (1 - (((t - 23.81) * 1.6) % 1))} />}
    </Svg>
  );
};

const Mini: React.FC<{t: number; o: Obj; k: number; filtro?: string; op: number}> = ({t, o, k, filtro, op}) => {
  const ent = entra(t, T_SUBE[k], 0.42);
  if (ent <= 0 || op <= 0) return null;
  const [w, h, y0] = [[300, 390, -130], [500, 300, -120], [500, 330, -130]][k];
  const extra = bisagra(h, 82 * (1 - ent));
  const borde = eOut((t - T_SUBE[k]) / 0.3);
  const flash = pulso(t, 23.7 + k * 0.08, 0.04, 0.2) + pulso(t, 24.3, 0.04, 0.2);
  const a = clamp01(ent * 2.5) * op;
  return (
    <>
      <Capa o={o} x={-w / 2} y={y0} w={w} h={h} extra={extra} filtro={filtro} op={a}>
        {k === 0 ? <><MiniHoja t={t} /><Destello op={flash} /></> : <Marco w={w} h={h} borde={borde} flash={flash} />}
      </Capa>
      {k > 0 && <Capa o={o} x={-w / 2} y={y0} z={6} w={w} h={h} extra={extra} filtro={filtro} op={a}>{k === 1 ? <MiniVideo t={t} /> : <MiniPanel t={t} />}</Capa>}
      <Capa o={o} x={-w / 2} y={y0 + h + 14} w={240} h={26} filtro={filtro} op={a}>
        <Svg w={240} h={26}><Num x={0} y={16} s={`fig. 0${k + 2}`} size={16} /></Svg>
      </Capa>
    </>
  );
};

// =====================================================================================
// TABLERO del negocio: curva plana que, al llegar la chispa, destella y empieza a subir
// =====================================================================================
const BW = 760, BH = 480;
const T_LLEGA = 24.56, T_SUBE_C = 24.7;
const CURVA_B: Pt[] = bez([60, 410], [330, 404], [520, 330], [716, 168], 28);
const PLANA: Pt[] = Array.from({length: 33}, (_, k) => [60 + k * 20, 410 + 3 * Math.sin(k * 1.3) + 2 * rnd(k)]);
const Tablero: React.FC<{t: number; o: Obj; filtro?: string}> = ({t, o, filtro}) => {
  const ent = entra(t, 23.62, 0.45);
  if (ent <= 0) return null;
  const extra = bisagra(BH, 82 * (1 - ent));
  const borde = eOut((t - 23.62) / 0.3);
  const flash = pulso(t, T_LLEGA, 0.04, 0.26);
  const dib = clamp01((t - T_SUBE_C) / 0.38), pk = enPoli(CURVA_B, eInOut(dib));
  const scan = enPoli(PLANA, ((t - 23.7) * 0.9) % 1);
  const enchufe = t > T_LLEGA;
  return (
    <>
      <Capa o={o} x={-380} y={-120} w={BW} h={BH} extra={extra} filtro={filtro} op={clamp01(ent * 2.5)}>
        <Marco w={BW} h={BH} borde={borde} flash={flash} />
        <Svg w={BW} h={BH}>
          <g opacity={borde}>
            {[0, 1, 2].map((k) => <rect key={k} x={BW - 200 + k * 62} y={8} width={54} height={16} rx={4} fill="none" stroke={k === 0 && enchufe ? C.naranja : "#3A3D4C"} strokeWidth={1.3} />)}
            {[0, 1, 2].map((k) => {
              const x = 40 + k * 232, cr = res((t - T_SUBE_C - 0.08 - k * 0.06) / 0.3);
              return (
                <g key={k}>
                  <rect x={x} y={48} width={212} height={84} rx={6} fill="#1A1C26" stroke={LINEA} />
                  <rect x={x + 14} y={62} width={[90, 70, 104][k]} height={8} rx={2} fill="#8A8D9C" />
                  <rect x={x + 14} y={86} width={60 + 70 * cr * [0.9, 0.6, 1][k]} height={26} rx={3} fill={k === 2 && cr > 0.5 ? C.naranja : "#3A3D4C"} />
                  <path d={`M${x + 150} 112l12 ${-8 - 10 * cr}l12 ${4 - 6 * cr}l12 ${-6 - 12 * cr}`} fill="none" stroke={cr > 0.5 ? C.naranja : "#4A4D5C"} strokeWidth={2} />
                </g>
              );
            })}
            {[0, 1, 2, 3, 4, 5].map((k) => <g key={k}><path d={`M60 ${440 - k * 56}H716`} stroke={k === 0 ? "#4A4D5C" : LINEA} strokeWidth={1.1} /><Num x={50} y={444 - k * 56} s={String(k * 2)} size={12} al="end" /></g>)}
            {[1, 2, 3, 4, 5, 6, 7].map((k) => <Num key={k} x={60 + (k - 1) * 109} y={464} s={String(k)} size={12} al="middle" color={k <= 1 + 6 * dib ? C.grisClaro : C.gris} />)}
          </g>
          <path d={dPoli(PLANA)} fill="none" stroke="#6F7282" strokeWidth={2} strokeDasharray="6 6" opacity={0.85 * borde} />
          {t < T_LLEGA && <circle cx={scan[0]} cy={scan[1]} r={4} fill="#A4A7B5" opacity={borde} />}
          <clipPath id="areaB8"><rect x={60} y={100} width={Math.max(0, pk[0] - 60)} height={360} /></clipPath>
          <linearGradient id="gradB8" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={C.naranja} stopOpacity={0.32} /><stop offset="1" stopColor={C.naranja} stopOpacity={0} /></linearGradient>
          {dib > 0 && <path d={`${dPoli(CURVA_B)}L716 440L60 440Z`} fill="url(#gradB8)" clipPath="url(#areaB8)" />}
          <TrazoLuz pts={CURVA_B} t0={T_SUBE_C} dur={0.38} w={3.5} k={0.9} />
          {dib >= 1 && <><circle cx={716} cy={168} r={7} fill={C.naranja} /><circle cx={716} cy={168} r={10 + 24 * (((t - 25.08) * 1.8) % 1)} fill="none" stroke={C.naranja} strokeWidth={2} opacity={0.8 * (1 - (((t - 25.08) * 1.8) % 1))} /></>}
          <circle cx={0} cy={450} r={10} fill={enchufe ? C.naranja : "#1E2029"} stroke={enchufe ? C.naranja : "#4A4D5C"} strokeWidth={2} style={{filter: enchufe ? "drop-shadow(0 0 8px rgba(248,96,21,0.7))" : undefined}} />
        </Svg>
      </Capa>
      <Capa o={o} x={-380} y={BH - 120 + 16} w={240} h={26} filtro={filtro} op={clamp01(ent * 2)}>
        <Svg w={240} h={26}><Num x={0} y={16} s="fig. 05" size={16} /></Svg>
      </Capa>
      <Capa o={o} x={-380} y={-420} z={40} w={900} h={260} filtro={filtro} op={t > 24.1 ? 1 : 0}>
        <Rotulo t={t} ws={WT} n={NN} cursorHasta={24.52} />
      </Capa>
    </>
  );
};

// =====================================================================================
// MUNDO
// =====================================================================================
const HUB: V3 = [-1230, FY, -1950];
const SOCK = aMundo(OB, [-380, 330, 0]);
const RAMAS: V3[][] = [
  [aMundo(OG2, [0, 260, 0]), [OG2.x, FY, OG2.z], [OG2.x, FY, HUB[2]], HUB],
  [aMundo(OV2, [0, 180, 0]), [OV2.x, FY, OV2.z], HUB],
  [aMundo(OK2, [0, 200, 0]), [OK2.x, FY, OK2.z], [OK2.x, FY, HUB[2]], HUB],
].map((r) => sub(r as V3[]));
const TRONCO = sub([HUB, [-700, FY, HUB[2]], [-700, FY, SOCK[2]], [SOCK[0], FY, SOCK[2]], SOCK]);

const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  const rotA = 1 - smooth(22.33, 22.4, t);
  const sombraA = smooth(22.4, 22.52, t);
  const fA = [dof(c, OCal), sombraA > 0.01 ? `brightness(${(1 - 0.6 * sombraA).toFixed(3)})` : ""].filter(Boolean).join(" ") || undefined;
  const opMini = 1 - smooth(24.36, 24.44, t);
  const sombraM = smooth(24.18, 24.28, t); // los objetos chicos se oscurecen al irse la cámara (sin manchón)
  const fM = (o: Obj) => [dof(c, o), sombraM > 0.01 ? `brightness(${(1 - 0.55 * sombraM).toFixed(3)})` : ""].filter(Boolean).join(" ") || undefined;
  const opB = 1 - smooth(24.12, 24.22, t);
  const cuerpos: Cuerpo[] = [
    {o: OCal, x0: -300, x1: 300, yb: 520, op: clamp01(entra(t, 21.34, 0.5) * 2) * (1 - smooth(22.66, 22.74, t))},
    {o: OG2, x0: -150, x1: 150, yb: 260, op: clamp01(entra(t, T_SUBE[0], 0.42) * 2) * opMini},
    {o: OV2, x0: -250, x1: 250, yb: 180, op: clamp01(entra(t, T_SUBE[1], 0.42) * 2) * opMini},
    {o: OK2, x0: -250, x1: 250, yb: 200, op: clamp01(entra(t, T_SUBE[2], 0.42) * 2) * opMini},
    {o: OB, x0: -380, x1: 380, yb: 360, op: clamp01(entra(t, 23.62, 0.45) * 2)},
  ];
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} marcas={[{o: OCal, t: 21.4}, {o: OG2, t: 22.64}, {o: OV2, t: 22.7}, {o: OK2, t: 22.78}, {o: OB, t: 23.66}]} />
        <Sombras c={c} items={cuerpos} />
        {opMini > 0 && RAMAS.map((r, k) => <Linea3D key={k} c={c} t={t} pts={r} t0={23.5} dib={[23.54 + k * 0.05, 0.22]} chis={[24.2, 0.1]} ancho={2} />)}
        <Linea3D c={c} t={t} pts={TRONCO} t0={23.5} dib={[23.6, 0.55]} chis={[24.3, T_LLEGA - 24.3]} />
      </svg>
      <Escenario c={c}>
        <Calendario t={t} o={OCal} filtro={fA} rot={rotA} />
        {[OG2, OV2, OK2].map((o, k) => <Mini key={k} t={t} o={o} k={k} filtro={fM(o)} op={opMini} />)}
        <Tablero t={t} o={OB} filtro={dof(c, OB)} />
      </Escenario>
      {/* "vamos a poder implementar esta ESTRATEGIA": arriba, dentro de la zona segura */}
      {t > 22.4 && opB > 0.004 && (
        <AbsoluteFill style={{opacity: opB}}>
          <Verbo t={t} ws={WB1} x={88} y={330} size={50} cursorHasta={22.87} />
          <Verbo t={t} ws={WB2} x={88} y={400} size={50} cursorHasta={23.86} />
          <Sust t={t} w={NE} x={82} y={540} size={106} wdth={125} caida />
          <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
            <TrazoLuz pts={[[86, 572], [994, 572]]} t0={23.94} dur={0.3} w={3} k={0.9} />
          </svg>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

export const E8: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc)} />;
};
