// E10 (03/10/26): "es lo que te va a permitir poder escalar a más de 200 mil dólares al mes".
// El único cambio de mundo del 06. Primero el tablero de facturación de un cliente (panel con regla 0-200, 12 columnas
// y una curva con punta de luz que sube; la cámara la sigue inclinándose hacia arriba). Cuando la punta toca el 200,
// un disco naranja sale de la punta y llena la pantalla: un plano #F94B01 que ocupa todo, con las letras negras
// (extrusión naranja oscura) que caen de a una con su palabra y se acumulan: MÁS DE / 200 / MIL / DÓLARES / AL MES.
// Desde 31,10 la cámara se aleja del plano naranja (se ve parado sobre el piso) para la salida "afuera" hacia E11.
// Tiempo: t en segundos de la voz. Escena: 27,833-31,333 (indice.ts). Método y kit: e5.tsx, kit3d.tsx.
import React, {useContext} from "react";
import {AbsoluteFill} from "remotion";
import {Chispa, Pt, dPoli} from "../comp";
import {C, FPS, GROT, clamp01, eIn, eInOut, eOut, fv, lerp, smooth} from "../sis";
import {
  BORDE, Cam, Capa, Cuerpo, Destello, Escena3D, Escenario, FY, Fase, LINEA, Num, Obj, PANEL, Piso, PropsEscena, Sombras, Sust, Svg, TxtCtx,
  V3, Verbo, W, aMundo, bisagra, camA, camFases, dof, entra, mezCam, movDe, proy, pulso, res, rnd, sacudon, useTiempo,
} from "../kit3d";

// =====================================================================================
// TIEMPOS (medidos en la voz: "permitir" 28,52-28,94, cierre de la p de "poder" 28,94-29,02, "escalar" pegado desde
// ≈29,18, "más" 29,70, "de" 29,84, "doscientos" 29,92-30,30, "mil" 30,34, "dólares" termina con la s de 30,84-30,90,
// "al" arranca 30,92 (el json dice 30,78: falla), "mes" 31,02-31,26)
// =====================================================================================
const L1: W[] = [
  {s: "es", t: 27.96, fin: 28.04}, {s: "lo", t: 28.04, fin: 28.12}, {s: "que", t: 28.12, fin: 28.2},
  {s: "te", t: 28.2, fin: 28.3}, {s: "va", t: 28.3, fin: 28.44}, {s: "a", t: 28.44, fin: 28.5},
];
const L2: W[] = [{s: "permitir", t: 28.5, fin: 28.95}, {s: "poder", t: 28.98, fin: 29.16}];
const NE: W = {s: "ESCALAR", t: 29.16, fin: 29.5};
const LA: W[] = [{s: "a", t: 29.5, fin: 29.58}];

const T_C0 = 28.4; // la curva arranca
const T_TOPE = 29.5; // la punta toca el 200
const T_EMP = 29.44; // empuje de cámara a la punta
const T_N = 889 / FPS; // 29,633: pantalla naranja (el disco ya tapó todo)
const T_ALEJA = 31.1; // la cámara se aleja del plano naranja

// =====================================================================================
// TABLERO de facturación (panel 900 x 700 en el piso)
// =====================================================================================
const OT: Obj = {x: 0, y: 100, z: 0, ry: -10};
const PW = 900, PH = 700;
const GX0 = 130, GX1 = 860, GY0 = 610, GY1 = 110; // valor 0 en GY0, 200 en GY1
const vy = (v: number) => GY0 - (v / 200) * (GY0 - GY1);
const curvaV = (s: number) => 10 * Math.pow(20, s); // de 10 a 200: sube como una exponencial
const curvaP = (s: number): Pt => [GX0 + s * (GX1 - GX0), vy(curvaV(s))];
const EXP = 1.35; // la punta arranca lenta y llega disparada al tope
const sTip = (t: number) => Math.pow(clamp01((t - T_C0) / (T_TOPE - T_C0)), EXP);
const tDeS = (s: number) => T_C0 + Math.pow(s, 1 / EXP) * (T_TOPE - T_C0); // cuándo pasa la punta por s
const N_COL = 12;
const COLS = Array.from({length: N_COL}, (_, k) => {
  const s = (k + 0.5) / N_COL;
  return {x: GX0 + s * (GX1 - GX0), v: 0.78 * curvaV(s), tb: 27.8 + k * 0.042, tp: tDeS(s)};
});
// punta en el mundo (la curva vive en la capa z 8 del tablero)
const tipMundo = (t: number): V3 => {
  const p = curvaP(sTip(t));
  return aMundo(OT, [-PW / 2 + p[0], -PH / 2 + p[1], 8]);
};

// =====================================================================================
// PLANO NARANJA: parado sobre el piso; de frente a la cámara llena la pantalla (1 px del plano = 1 px de pantalla)
// =====================================================================================
const ON: Obj = {x: 700, y: FY - 1300, z: -700, ry: 0};
const NX0 = -650, NY0 = -900, NW = 1300, NH = 2200; // el plano en coordenadas locales (base en el piso)
// pantalla (a escala 1) -> coordenadas dentro del plano
const PX = (sx: number) => sx - 540 - NX0;
const PY = (sy: number) => sy - 759 - NY0;

// =====================================================================================
// CÁMARA
// =====================================================================================
const C0 = camA(OT, 1750, -8, 7, 0, -150);
const CIN: Cam = {...C0, tx: C0.tx - 320, yaw: C0.yaw - 4}; // entra acompañando el viaje a la izquierda
const C1: Cam = {...camA(OT, 1700, -6.5, 6.6, 0, -150)};
const FASES0: Fase[] = [
  {t0: 27.833, t1: 28.13, a: CIN, b: C0, e: eOut},
  {t0: 28.13, t1: T_C0, a: C0, b: C1, e: (x) => x},
];
// mientras la curva sube, la cámara sigue a la punta, se acerca y se inclina hacia arriba
const camSigue = (t: number): Cam => {
  const w = smooth(T_C0, 29.3, t), k = smooth(T_C0, T_EMP, t);
  const tip = tipMundo(t);
  const dz = (t - T_C0) * 0.03;
  return {
    tx: lerp(C1.tx, tip[0], 0.8 * w), ty: lerp(C1.ty, tip[1] - 120, 0.8 * w), tz: lerp(C1.tz, tip[2], 0.8 * w),
    D: C1.D * lerp(1, 0.75, k) * (1 - dz), yaw: C1.yaw + 13.5 * k, pitch: C1.pitch - 11 * k, roll: 1.6 * Math.sin(Math.PI * k), P: C1.P,
  };
};
const camPunta = (t: number): Cam => {
  const tip = tipMundo(t);
  return {tx: tip[0], ty: tip[1], tz: tip[2], D: 210, yaw: 10, pitch: -4.6, roll: 3.2, P: 1500};
};
// mundo naranja: deriva lenta (empuja apenas y gira) y al final se aleja
const CN0 = camA(ON, 1500, 3.4, 0.4, 0.8, 0);
const CN1 = camA(ON, 1450, -2.6, -0.4, -0.5, 0);
const CN2 = camA(ON, 4300, -7, 8, -1.8, 120);
const FASES1: Fase[] = [
  {t0: T_N, t1: T_ALEJA, a: CN0, b: CN1, e: (x) => x},
  {t0: T_ALEJA, t1: 31.34, a: CN1, b: CN2, e: eIn},
];

// palabras negras: texto, segundo en que suena, x izquierda y línea base (pantalla a escala 1), tamaño
type PN = {s: string; t: number; x: number; base: number; size: number; amp: number};
const ADV: Record<string, number> = {M: 1.071, Á: 0.862, S: 0.799, D: 0.852, E: 0.788, "2": 0.735, "0": 0.736, I: 0.381, L: 0.724, Ó: 0.917, R: 0.857, A: 0.862};
const NEG: PN[] = [
  {s: "MÁS", t: 29.7, x: 100, base: 425, size: 130, amp: 26},
  {s: "DE", t: 29.86, x: 100 + 355 + 34, base: 425, size: 130, amp: 5},
  {s: "200", t: 29.95, x: 86, base: 735, size: 360, amp: 15},
  {s: "MIL", t: 30.34, x: 100, base: 885, size: 150, amp: 7},
  {s: "DÓLARES", t: 30.6, x: 100, base: 1045, size: 140, amp: 7},
  {s: "AL", t: 30.92, x: 100, base: 1180, size: 130, amp: 5},
  {s: "MES", t: 31.02, x: 100 + 206 + 34, base: 1180, size: 130, amp: 6},
];
const CAE = 0.1, ESC = 0.026; // cada letra cae en 3 cuadros; una letra cada 0,026 s
const tLetra = (w: PN, j: number) => w.t - 2 / FPS + j * ESC;
const tAterriza = (w: PN) => w.t - 2 / FPS + CAE; // la primera letra toca el plano
const anchoDe = (w: PN) => w.s.split("").reduce((a, ch) => a + (ADV[ch] ?? 0.8), 0) * w.size;

export const camara = (t: number): Cam => {
  if (t < T_N) {
    let c = t < T_C0 ? camFases(FASES0, t) : camSigue(t);
    if (t > T_EMP) c = mezCam(c, camPunta(t), eIn((t - T_EMP) / (T_N - T_EMP)));
    return c;
  }
  const c = camFases(FASES1, t);
  for (const w of NEG) {
    const ta = tAterriza(w);
    c.ty += sacudon(t, ta, w.amp, w.amp > 12 ? 0.32 : 0.2);
    c.tx += 0.5 * sacudon(t, ta + 0.012, w.amp, w.amp > 12 ? 0.32 : 0.2);
  }
  return c;
};
const objetos = (t: number): Obj[] => (t < T_N ? [OT] : [ON]);

// =====================================================================================
// TABLERO
// =====================================================================================
const Tablero: React.FC<{t: number; filtro?: string}> = ({t, filtro}) => {
  const sube = entra(t, 27.74, 0.42);
  const lev = bisagra(PH, 82 * (1 - sube));
  const op = clamp01(sube * 3);
  const borde = eOut((t - 27.72) / 0.3);
  const s = sTip(t);
  const tip = curvaP(s);
  const n = 70;
  const pts: Pt[] = Array.from({length: n + 1}, (_, k) => curvaP((k / n) * s));
  const flash = pulso(t, T_TOPE, 0.04, 0.22);
  const tope = t > T_TOPE;
  const lev2 = clamp01((t - 28.0) / 0.25);
  return (
    <>
      {/* espesor del panel (placa de atrás) */}
      <Capa o={OT} x={-PW / 2 + 10} y={-PH / 2 + 12} z={-26} w={PW} h={PH} extra={lev} filtro={filtro} op={op}>
        <div style={{position: "absolute", inset: 0, background: "#090A0F", borderRadius: 12, border: `1.5px solid ${BORDE}`, opacity: borde}} />
      </Capa>
      <Capa o={OT} x={-PW / 2} y={-PH / 2} w={PW} h={PH} extra={lev} filtro={filtro} op={op}>
        <div style={{position: "absolute", inset: 0, background: PANEL, borderRadius: 12, opacity: borde}} />
        <Svg w={PW} h={PH}>
          <rect x={1} y={1} width={PW - 2} height={PH - 2} rx={12} fill="none" stroke={BORDE} strokeWidth={1.5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - borde} />
          <g opacity={borde}>
            {[0, 1, 2].map((k) => <circle key={k} cx={22 + k * 18} cy={18} r={5} fill={k === 0 ? "#4A4D5C" : "#2E3140"} />)}
            {[0, 1, 2].map((k) => <rect key={k} x={PW - 190 + k * 58} y={9} width={52} height={18} rx={4} fill="none" stroke={k === 1 ? C.naranja : "#3A3D4C"} strokeWidth={1.3} />)}
            <rect x={96} y={12} width={150} height={10} rx={2} fill="#8A8D9C" />
            <rect x={258} y={14} width={84} height={7} rx={2} fill="#4A4D5C" />
            <path d={`M0 36H${PW}`} stroke={LINEA} strokeWidth={1.2} />
            {/* resumen arriba: barras grises (sin letras) */}
            <rect x={GX0} y={58} width={120} height={9} rx={2} fill="#8A8D9C" />
            <rect x={GX0 + 132} y={60} width={70} height={6} rx={2} fill="#4A4D5C" />
          </g>
          {/* grilla y regla 0-200 (decorado) */}
          {[0, 25, 50, 75, 100, 125, 150, 175, 200].map((v, k) => {
            const ap = eOut((t - 27.76 - k * 0.025) / 0.3), may = v % 50 === 0, y = vy(v);
            const activo = may && s > 0 && Math.abs(vy(curvaV(s)) - y) < 18;
            const es200 = v === 200 && (tope || s > 0.93);
            return (
              <g key={k} opacity={ap}>
                <path d={`M${GX0} ${y}H${GX0 + (GX1 - GX0) * ap}`} stroke={v === 0 ? "#4A4D5C" : LINEA} strokeWidth={may ? 1.3 : 0.8} strokeDasharray={may ? undefined : "3 6"} />
                <path d={`M${GX0 - (may ? 14 : 8)} ${y}H${GX0}`} stroke={C.gris} strokeWidth={1.2} />
                {may && <Num x={GX0 - 20} y={y + 6} s={String(v)} size={18} al="end" color={es200 || activo ? C.naranja : C.gris} w={es200 ? 700 : 400} />}
              </g>
            );
          })}
          {COLS.map((cl, k) => <Num key={k} x={cl.x} y={GY0 + 30} s={String(k + 1)} size={14} al="middle" color={s * N_COL > k ? C.grisClaro : C.gris} />)}
          {/* columnas que crecen de a una */}
          {COLS.map((cl, k) => {
            const cr = res((t - cl.tb) / 0.3);
            if (cr <= 0) return null;
            const h = (GY0 - vy(cl.v)) * cr;
            const luz = t > cl.tp ? pulso(t, cl.tp + 0.02, 0.02, 0.35) : 0;
            const pasada = t > cl.tp;
            return (
              <g key={k}>
                <rect x={cl.x - 17} y={GY0 - h} width={34} height={Math.max(0, h)} rx={3} fill={pasada ? "#46302A" : "#343849"} />
                <rect x={cl.x - 17} y={GY0 - h} width={34} height={Math.min(5, h)} rx={2} fill={pasada ? C.naranja : "#666A7E"} opacity={pasada ? 0.55 + 0.45 * luz : 1}
                  style={{filter: luz > 0.05 ? `drop-shadow(0 0 ${6 * luz}px rgba(248,96,21,0.8))` : undefined}} />
              </g>
            );
          })}
          {/* línea de antes (gris punteada, plana) */}
          <path d={dPoli([[GX0, vy(16)], [GX0 + 240, vy(19)], [GX0 + 500, vy(22)], [GX1, vy(26)]])} fill="none" stroke={C.gris} strokeWidth={2} strokeDasharray="6 6"
            opacity={0.75 * lev2} />
          {/* área bajo la curva */}
          {s > 0.002 && (
            <>
              <linearGradient id="gradE10" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={C.naranja} stopOpacity={0.34} /><stop offset="1" stopColor={C.naranja} stopOpacity={0} /></linearGradient>
              <path d={`${dPoli(pts)}L${tip[0]} ${GY0}L${GX0} ${GY0}Z`} fill="url(#gradE10)" />
              {/* lectura de la punta en la regla: marcador y línea punteada */}
              <path d={`M${GX0} ${tip[1]}H${tip[0]}`} stroke={C.naranja} strokeWidth={1.2} strokeDasharray="4 6" opacity={0.45} />
              <path d={`M${GX0 - 2} ${tip[1]}l-14 -8v16z`} fill={C.naranja} />
              <path d={`M${tip[0]} ${tip[1]}V${GY0}`} stroke={C.naranja} strokeWidth={1} strokeDasharray="3 5" opacity={0.35} />
            </>
          )}
          {/* tope: la línea del 200 se enciende */}
          {tope && <path d={`M${GX0} ${GY1}H${GX0 + (GX1 - GX0) * eOut((t - T_TOPE) / 0.12)}`} stroke={C.naranja} strokeWidth={3} style={{filter: "drop-shadow(0 0 6px rgba(248,96,21,0.9))"}} />}
        </Svg>
        <Destello op={flash} />
      </Capa>
      {/* curva con punta de luz (capa en relieve) */}
      <Capa o={OT} x={-PW / 2} y={-PH / 2} z={8} w={PW} h={PH} extra={lev} filtro={filtro} op={op}>
        <Svg w={PW} h={PH}>
          {s > 0.002 && (
            <>
              <path d={dPoli(pts)} fill="none" stroke={C.naranja} strokeWidth={9} opacity={0.25} style={{filter: "blur(5px)"}} />
              <path d={dPoli(pts)} fill="none" stroke={C.naranja} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" />
              <Chispa x={tip[0]} y={tip[1]} k={1 + 0.9 * smooth(29.2, T_TOPE, t)} />
            </>
          )}
          {tope && [0, 1].map((j) => {
            const u = clamp01((t - T_TOPE - j * 0.05) / 0.25);
            return u > 0 && u < 1 ? <circle key={j} cx={tip[0]} cy={tip[1]} r={14 + 120 * eOut(u)} fill="none" stroke={C.naranja} strokeWidth={3 * (1 - u) + 0.5} opacity={1 - u} /> : null;
          })}
        </Svg>
      </Capa>
      <Capa o={OT} x={-PW / 2} y={PH / 2 + 22} w={300} h={30} filtro={filtro} op={op}>
        <Svg w={300} h={30}><Num x={0} y={18} s="fig. 10" size={16} /></Svg>
      </Capa>
    </>
  );
};

// =====================================================================================
// PLANO NARANJA y letras negras
// =====================================================================================
const Plano: React.FC<{t: number; c: Cam}> = ({t, c}) => {
  const vis = useContext(TxtCtx);
  const golpe = pulso(t, 29.71, 0.02, 0.14);
  // regla negra de decorado a la derecha (0 abajo en 1180, 200 arriba en 305) y su marcador que sube hasta el 200
  const RX = 1002, R0 = 1180, R1 = 305;
  const ry = (v: number) => R0 - (v / 200) * (R0 - R1);
  const dibR = eOut((t - T_N) / 0.32);
  const mv = 200 * eOut((t - 29.7) / 0.3) + (t > 30.0 ? 1.5 * Math.sin((t - 30) * 9) : 0);
  const filtro = dof(c, ON);
  return (
    <>
      {/* espesor (se ve cuando la cámara se aleja y gira) */}
      <Capa o={ON} x={NX0 + 14} y={NY0} z={-34} w={NW} h={NH} filtro={filtro}>
        <div style={{position: "absolute", inset: 0, background: "#7A2400"}} />
      </Capa>
      <Capa o={ON} x={NX0} y={NY0} w={NW} h={NH} filtro={filtro}>
        <div style={{position: "absolute", inset: 0, background: `radial-gradient(ellipse 820px 1250px at ${PX(520)}px ${PY(760)}px, #FF5A10 0%, ${C.lleno} 46%, #DB4000 100%)`}} />
        {golpe > 0.01 && <div style={{position: "absolute", inset: 0, background: `radial-gradient(circle 900px at ${PX(330)}px ${PY(380)}px, rgba(255,236,214,${0.55 * golpe}) 0%, rgba(255,140,60,0) 70%)`}} />}
        <Svg w={NW} h={NH}>
          <g opacity={vis}>
            {/* regla */}
            <path d={`M${PX(RX)} ${PY(R0)}V${PY(lerp(R0, R1, dibR))}`} stroke={C.negro} strokeWidth={2.5} />
            {Array.from({length: 21}, (_, k) => {
              const v = k * 10, may = v % 50 === 0, y = ry(v);
              if (dibR < k / 20) return null;
              return (
                <g key={k}>
                  <path d={`M${PX(RX - (may ? 20 : 10))} ${PY(y)}H${PX(RX)}`} stroke={C.negro} strokeWidth={may ? 2.5 : 1.5} />
                  {may && <Num x={PX(RX - 26)} y={PY(y) + 7} s={String(v)} size={20} al="end" color={C.negro} w={600} />}
                </g>
              );
            })}
            {t > 29.7 && <path d={`M${PX(RX + 2)} ${PY(ry(mv))}l16 -10v20z`} fill={C.negro} />}
            {/* línea negra fina bajo el 200, de la cifra a la regla */}
            <path d={`M${PX(104)} ${PY(768)}H${PX(lerp(104, RX - 4, eInOut((t - 30.02) / 0.3)))}`} stroke={C.negro} strokeWidth={3} opacity={t > 30.02 ? 1 : 0} />
            {/* marcas de registro y figura */}
            {[[70, 286], [1010, 1232], [70, 1232]].map(([x, y], k) => (
              <path key={k} d={`M${PX(x) - 12} ${PY(y)}h24M${PX(x)} ${PY(y) - 12}v24`} stroke={C.negro} strokeWidth={2} opacity={0.75 * clamp01((t - T_N - k * 0.05) / 0.1)} />
            ))}
            <Num x={PX(100)} y={PY(1238)} s="fig. 10" size={18} color={C.negro} w={500} />
          </g>
          {/* ondas y astillas de cada golpe de letra */}
          {NEG.map((w, i) => {
            const ta = tAterriza(w), u = (t - ta) / (i === 0 ? 0.55 : 0.42);
            if (u <= 0 || u >= 1) return null;
            const cx = PX(w.x + anchoDe(w) / 2), cy = PY(w.base - 0.35 * w.size);
            const R = i === 0 ? 1100 : i === 2 ? 800 : 420;
            return (
              <g key={i}>
                <circle cx={cx} cy={cy} r={40 + R * eOut(u)} fill="none" stroke="#B83400" strokeWidth={(i === 0 ? 10 : 5) * (1 - u) + 1} opacity={0.75 * (1 - u)} />
                {i === 0 && <circle cx={cx} cy={cy} r={20 + 0.6 * R * eOut(u)} fill="none" stroke="#FFE2C8" strokeWidth={4 * (1 - u)} opacity={0.6 * (1 - u)} />}
                {Array.from({length: 10}, (_, j) => {
                  const a = Math.PI * (1.05 + 0.9 * rnd(i * 17 + j)), v = 260 + 420 * rnd(i * 31 + j), dt = u * 0.42;
                  const x = cx + Math.cos(a) * v * dt * (0.6 + 0.8 * rnd(j + i)), y = PY(w.base) + Math.sin(a) * v * dt + 900 * dt * dt;
                  const sz = 5 + 8 * rnd(i * 7 + j * 3);
                  return <rect key={j} x={x - sz / 2} y={y - sz / 2} width={sz} height={sz} fill={C.negro} opacity={1 - u}
                    transform={`rotate(${u * 400 * (rnd(j) - 0.5)} ${x} ${y})`} />;
                })}
              </g>
            );
          })}
        </Svg>
      </Capa>
      {NEG.map((w, i) => <Palabra key={i} t={t} w={w} vis={vis} />)}
    </>
  );
};

// una palabra negra: cada letra es un plano que cae desde la cámara al plano naranja y golpea; sombra en el plano
const extruN = (size: number) => {
  const m = Math.max(6, Math.round(0.055 * size)), out: string[] = [];
  const A = [190, 58, 0], B = [92, 24, 0];
  for (let j = 1; j <= m; j++) {
    const k = j / m;
    out.push(`${(0.75 * j).toFixed(1)}px ${j}px 0 rgb(${A.map((v, q) => Math.round(lerp(v, B[q], k))).join(",")})`);
  }
  return out.join(", ");
};
const Palabra: React.FC<{t: number; w: PN; vis: number}> = ({t, w, vis}) => {
  if (t < tLetra(w, 0)) return null;
  let x = w.x;
  const sh = extruN(w.size);
  return (
    <>
      {w.s.split("").map((ch, j) => {
        const adv = (ADV[ch] ?? 0.8) * w.size;
        const lx = x;
        x += adv;
        const tl = tLetra(w, j), a = (t - tl) / CAE;
        if (a <= 0) return null;
        const cae = a < 1;
        const z = cae ? 14 + 650 * (1 - a * a) : 14;
        const ta = tl + CAE;
        const aplasta = cae ? 1 : 1 - 0.08 * (1 - res((t - ta) / 0.3));
        const crece = 1 + 0.012 * Math.max(0, t - ta);
        const op = clamp01(a * 2.5) * vis;
        const top = w.base - 0.834 * w.size;
        const caja = {w: adv + 60, h: w.size * 1.25};
        const letra = (color: string, extra: React.CSSProperties) => (
          <div style={{position: "absolute", left: 0, top: 0, fontFamily: GROT, fontSize: w.size, lineHeight: `${w.size}px`, fontVariationSettings: fv(112, 900),
            whiteSpace: "pre", color, transformOrigin: `${adv / 2}px ${0.8 * w.size}px`, ...extra}}>{ch}</div>
        );
        return (
          <React.Fragment key={j}>
            {/* sombra apoyada en el plano */}
            <Capa o={ON} x={lx - 540} y={top - 759} z={1} w={caja.w} h={caja.h} op={op * (cae ? a * a * 0.8 : 0.8)}>
              {letra("rgba(96,22,0,0.55)", {transform: `translate(${10 + 30 * (cae ? 1 - a : 0)}px, ${14 + 40 * (cae ? 1 - a : 0)}px) scale(${crece})`, filter: `blur(${cae ? 14 - 8 * a : 6}px)`})}
            </Capa>
            <Capa o={ON} x={lx - 540} y={top - 759} z={z} w={caja.w} h={caja.h} op={op}>
              {letra(C.negro, {textShadow: sh, transform: `scale(${crece}, ${crece * aplasta}) rotateX(${cae ? -22 * (1 - a) : 0}deg)`,
                filter: cae ? `blur(${(5 * (1 - a)).toFixed(1)}px)` : undefined})}
            </Capa>
          </React.Fragment>
        );
      })}
    </>
  );
};

// =====================================================================================
// MUNDO
// =====================================================================================
const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  if (t >= T_N) {
    // el plano naranja: al alejarse se ve parado en el piso, con su luz derramada en la grilla
    const aleja = smooth(T_ALEJA, T_ALEJA + 0.12, t);
    const b0 = proy(c, aMundo(ON, [NX0, NY0 + NH, 0])), b1 = proy(c, aMundo(ON, [NX0 + NW, NY0 + NH, 0]));
    const cuerpos: Cuerpo[] = [{o: ON, x0: NX0, x1: NX0 + NW, yb: NY0 + NH, op: aleja}];
    return (
      <AbsoluteFill>
        <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
          <Piso c={c} t={t} marcas={[{o: ON, t: T_ALEJA}]} />
          {aleja > 0.01 && (
            <>
              <Sombras c={c} items={cuerpos} />
              <ellipse cx={(b0[0] + b1[0]) / 2} cy={(b0[1] + b1[1]) / 2 + 30} rx={Math.abs(b1[0] - b0[0]) * 0.9} ry={Math.abs(b1[0] - b0[0]) * 0.22}
                fill={C.lleno} opacity={0.45 * aleja} style={{filter: "blur(40px)"}} />
            </>
          )}
        </svg>
        <Escenario c={c}>
          <Plano t={t} c={c} />
        </Escenario>
      </AbsoluteFill>
    );
  }
  // tablero
  const tip = proy(c, tipMundo(t));
  const sale = 1 - smooth(29.5, 29.58, t);
  const disco = clamp01((t - T_TOPE) / 0.12);
  const cuerpos: Cuerpo[] = [{o: OT, x0: -PW / 2, x1: PW / 2, yb: PH / 2, op: clamp01(entra(t, 27.74, 0.42) * 2)}];
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} marcas={[{o: OT, t: 27.86}]} />
        <Sombras c={c} items={cuerpos} />
      </svg>
      <Escenario c={c}>
        <Tablero t={t} filtro={dof(c, OT)} />
      </Escenario>
      {/* "es lo que te va a / permitir poder / ESCALAR a": arriba, dentro de la zona segura */}
      {sale > 0.01 && (
        <div style={{position: "absolute", inset: 0, opacity: sale}}>
          <Verbo t={t} ws={L1} x={88} y={330} size={50} cursorHasta={28.43} />
          <Verbo t={t} ws={L2} x={88} y={402} size={50} cursorHasta={29.09} />
          <Sust t={t} w={NE} x={84} y={540} size={120} wdth={112} caida />
          <Verbo t={t} ws={LA} x={800} y={540} size={50} cursorHasta={29.6} />
        </div>
      )}
      {/* disco naranja que sale de la punta y llena la pantalla */}
      {disco > 0 && (
        <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
          <circle cx={tip[0]} cy={tip[1]} r={20 + 2100 * eIn(disco)} fill={C.lleno} />
          <circle cx={tip[0]} cy={tip[1]} r={20 + 2100 * eIn(disco)} fill="none" stroke="#FFC9A0" strokeWidth={16} opacity={0.85} style={{filter: "blur(6px)"}} />
          <circle cx={tip[0]} cy={tip[1]} r={60 * (1 - disco) + 10} fill="#FFF4E8" opacity={1 - disco} style={{filter: "blur(8px)"}} />
        </svg>
      )}
    </AbsoluteFill>
  );
};

export const E10: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return (
    <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => (Math.abs(tc - T_N) < 1 / FPS ? 0 : movDe(camara, objetos, tc))}
      vineta={(tc) => (tc < T_N ? lerp(1, 0.25, smooth(T_TOPE, T_N, tc)) : lerp(0.25, 1, smooth(T_ALEJA, T_ALEJA + 0.2, tc)))} />
  );
};
