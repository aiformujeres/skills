// E3 (03/10/26, tanda 2): "escribes, editas y los lanzas tú, déjame hacerlos yo por ti."
// La mesa del cliente con las tres tareas en chico (hoja de guion, línea de tiempo, celular con botón de lanzar), hechas
// a las apuradas por UN cursor blanco. En "tú" se le apilan encima y tiemblan; en "déjame" vuelan en arco hacia la mesa
// de Persona, donde en "yo" los recibe el cursor naranja y los ordena en fila. Tiempo: segundos de la voz.
import React from "react";
import {AbsoluteFill} from "remotion";
import {Chispa, Pt, TrazoLuz} from "../comp";
import {C, clamp01, eIn, eInOut, eOut, lerp, smooth} from "../sis";
import {
  BORDE, Cam, Capa, Cuerpo, Destello, Escena3D, Escenario, Fase, FY, Num, Obj, PANEL, PAPEL, Piso, PropsEscena, Sombras, Sust, Svg, TINTA, TINTA2,
  Verbo, W, aMundo, bisagra, camA, camFases, dof, entra, movDe, proy, pulso, res, rnd, sacudon, useTiempo,
} from "../kit3d";
import {CursorM, Mesa, PasoC, Tilde} from "./e3_objetos";

// ---------- tiempos de las acciones ----------
const T_TH = 4.02; // tilde de la hoja
const T_CUT = 4.38, T_TT = 4.58; // corte de navaja, tilde de la línea
const T_LANZ = 4.98, T_TC = 5.22; // clic en lanzar (con "lanzas"), tilde del celular
const T_PILA = 5.36, T_VUELO = 5.74, D_VUELO = 0.52;
const T_YO = 6.36, T_FILA = [6.5, 6.62, 6.74], T_FIN = 6.86;

// ---------- objetos: posiciones de base (mesa del cliente), pila, vuelo, fila en la mesa de Persona ----------
const XC = 2600; // centro de la mesa de Persona
const BASE: Obj[] = [{x: -600, y: 0, z: 0, ry: 12}, {x: 0, y: 0, z: -240, ry: 0}, {x: 600, y: 0, z: 0, ry: -12}];
const PILA: Obj[] = [{x: -150, y: -10, z: 30, ry: 10}, {x: 40, y: -330, z: 80, ry: -4}, {x: 170, y: 20, z: 120, ry: -8}];
const LLEGA: Obj[] = PILA.map((p) => ({...p, x: XC + p.x * 0.55, y: -60}));
const FILA: Obj[] = [{x: XC - 450, y: 0, z: 0, ry: 6}, {x: XC, y: 0, z: -120, ry: 0}, {x: XC + 450, y: 0, z: 0, ry: -6}];
const mez = (a: Obj, b: Obj, k: number): Obj => ({x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), z: lerp(a.z, b.z, k), ry: lerp(a.ry, b.ry, k)});
const posObj = (k: number, t: number): Obj => {
  if (t < T_VUELO + 0.05 * k) {
    const o = mez(BASE[k], PILA[k], res((t - T_PILA - 0.03 * k) / 0.3));
    const tb = smooth(5.4, 5.48, t); // temblor de la sobrecarga
    return {x: o.x + tb * 7 * Math.sin(t * 93 + k * 2), y: o.y + tb * 5 * Math.sin(t * 71 + k), z: o.z, ry: o.ry + tb * 3 * Math.sin(t * 57 + k * 3)};
  }
  const u = clamp01((t - T_VUELO - 0.05 * k) / D_VUELO);
  if (u < 1) {
    const e = eInOut(u), s = Math.sin(Math.PI * u);
    const o = mez(PILA[k], LLEGA[k], e);
    return {...o, y: o.y - 430 * s, ry: o.ry + (k - 1 || 0.6) * 22 * s};
  }
  return mez(LLEGA[k], FILA[k], res((t - T_FILA[k] + 0.12) / 0.32));
};
const objetos = (t: number) => [0, 1, 2].map((k) => posObj(k, t));

// ---------- cámara ----------
const cm = (x: number, z: number, D: number, yaw: number, pitch: number, dy: number, roll = 0): Cam => camA({x, y: 0, z, ry: 0}, D, yaw, pitch, roll, dy);
// entra "arriba": la cámara baja (el contenido sube) y llega a la hoja
const CIN = cm(-600, 0, 1500, 2, 10, -200);
const CH0 = cm(-600, 0, 1300, 6, 7, 80), CH1 = cm(-588, 0, 1262, 7.5, 7, 80);
const CT0 = cm(0, -240, 1300, 3, 7, 170), CT1 = cm(12, -240, 1262, 4.5, 7, 170);
const CP0 = cm(600, 0, 1300, -5, 7, 95), CP1 = cm(590, 0, 1255, -6.5, 7, 95);
const CG0 = cm(0, -80, 2200, 0, 9, -110), CG1 = cm(0, -80, 2140, 1.2, 9, -110);
// mesa de Persona; al final deriva a la izquierda (el contenido va a la derecha, como la salida)
const CY0 = cm(XC, -60, 2100, -2, 8.5, -120), CY1 = cm(XC - 45, -60, 2040, -0.8, 8.5, -120);
const FASES: Fase[] = [
  {t0: 3.55, t1: 3.86, a: CIN, b: CH0, e: eOut},
  {t0: 3.86, t1: 4.08, a: CH0, b: CH1, e: (x) => x},
  {t0: 4.08, t1: 4.3, a: CH1, b: CT0, e: eInOut, giro: -6, bache: 0.15, alabeo: 1.5},
  {t0: 4.3, t1: 4.62, a: CT0, b: CT1, e: (x) => x},
  {t0: 4.62, t1: 4.84, a: CT1, b: CP0, e: eInOut, giro: -6, bache: 0.15, alabeo: -1.5},
  {t0: 4.84, t1: 5.3, a: CP0, b: CP1, e: (x) => x},
  {t0: 5.3, t1: 5.5, a: CP1, b: CG0, e: eOut},
  {t0: 5.5, t1: 5.74, a: CG0, b: CG1, e: (x) => x},
  {t0: 5.74, t1: 6.3, a: CG1, b: CY0, e: eInOut, giro: -8, bache: 0.15, alabeo: 2.5},
  {t0: 6.3, t1: 7.12, a: CY0, b: CY1, e: (x) => x},
];
const camara = (t: number) => {
  const c = camFases(FASES, t);
  c.ty += sacudon(t, 5.42, 12);
  return c;
};

// ---------- palabras ----------
const WE: W[] = [{s: "escribes,", t: 3.66, fin: 4.2}];
const WD: W[] = [{s: "editas", t: 4.26, fin: 4.7}];
const WL: W[] = [{s: "y", t: 4.74, fin: 4.86}, {s: "los", t: 4.88, fin: 4.98}, {s: "lanzas", t: 4.98, fin: 5.34}];
const NTU: W = {s: "TÚ,", t: 5.42, fin: 5.64};
const WJ: W[] = [{s: "déjame", t: 5.78, fin: 6.0}, {s: "hacerlos", t: 6.02, fin: 6.34}];
const NYO: W = {s: "YO", t: 6.36, fin: 6.62};
const WP: W[] = [{s: "por", t: 6.64, fin: 6.84}, {s: "ti.", t: 6.86, fin: 7.03}];

// =====================================================================================
// HOJA de guion (380 x 500): renglones tipeados a las apuradas, torcidos
// =====================================================================================
const RH = Array.from({length: 10}, (_, k) => {
  const enc = k % 4 === 0;
  return {y: 74 + k * 36 + Math.floor(k / 4) * 16, x0: enc ? 44 : k % 4 === 2 ? 96 : 44, x1: (enc ? 170 : 220) + rnd(k * 3.1) * 110, t0: 3.6 + k * 0.036, enc,
    rz: (rnd(k * 7.7) - 0.5) * 2.2};
});
const Hoja: React.FC<{t: number; nar: boolean; tt: number}> = ({t, nar, tt}) => {
  let cx = 44, cy = 74;
  return (
    <div style={{position: "absolute", inset: 0, background: `linear-gradient(100deg, #EFEBE4 0%, ${PAPEL} 55%, #C9C4BC 100%)`,
      clipPath: "polygon(0 0, 90% 0, 100% 7%, 100% 100%, 0 100%)"}}>
      <Svg w={380} h={500}>
        <path d="M342 0V35H380Z" fill="#BDB7AE" />
        {RH.map((r, k) => {
          const u = clamp01((t - r.t0) / 0.03);
          if (u <= 0) return null;
          const x1 = lerp(r.x0, r.x1, u);
          cx = x1; cy = r.y;
          return <rect key={k} x={r.x0} y={r.y - (r.enc ? 11 : 8)} width={x1 - r.x0} height={r.enc ? 11 : 8} rx={1} fill={r.enc ? TINTA : TINTA2}
            transform={`rotate(${r.rz} ${r.x0} ${r.y})`} />;
        })}
        {RH.filter((r) => r.enc).map((r, k) => <Num key={k} x={24} y={r.y} s={String(k + 1)} size={13} w={700} al="middle" color={TINTA} />)}
        <rect x={cx + 3} y={cy - 12} width={7} height={14} fill={TINTA} opacity={t < 4.0 || Math.floor(t * 5) % 2 === 0 ? 0.9 : 0} />
        <path d="M30 462H350" stroke="#CFC9C0" strokeWidth={1} />
        <Num x={190} y={482} s="· 1 ·" size={12} color="#9C988F" al="middle" />
        <Tilde x={330} y={64} t={t} t0={tt} color={nar ? C.naranja : C.blanco} />
      </Svg>
    </div>
  );
};

// =====================================================================================
// LÍNEA DE TIEMPO (560 x 330): clips, onda, cabezal, navaja que corta
// =====================================================================================
const LW = 560, LH = 330, LX = 56, V1 = [70, 150], A1 = [166, 214];
const CL = [{x: 0, w: 118, m: 0}, {x: 122, w: 150, m: 1}, {x: 276, w: 112, m: 2}, {x: 392, w: 104, m: 0}];
const CUTX = 196;
const Clip: React.FC<{x: number; w: number; m: number}> = ({x, w, m}) => (
  <g>
    <rect x={x} y={V1[0]} width={w} height={V1[1] - V1[0]} rx={4} fill="#262935" stroke="#454858" strokeWidth={1.2} />
    <rect x={x} y={V1[0]} width={w} height={12} rx={4} fill="#3A3D4C" />
    {Array.from({length: Math.floor((w - 4) / 46)}, (_, j) => {
      const fx = x + 4 + j * 46, cy = V1[0] + 48;
      return (
        <g key={j}>
          <rect x={fx} y={V1[0] + 16} width={42} height={V1[1] - V1[0] - 20} fill={m === 1 ? "#30333F" : "#2B2E3A"} />
          {m !== 2 ? <><circle cx={fx + 21} cy={cy} r={9} fill="#8D90A0" /><path d={`M${fx + 5} ${V1[1] - 4}Q${fx + 21} ${cy + 4} ${fx + 37} ${V1[1] - 4}Z`} fill="#6A6D7C" /></>
            : <path d={`M${fx} ${cy + 16}L${fx + 14} ${cy}L${fx + 26} ${cy + 10}L${fx + 42} ${cy - 6}V${V1[1] - 4}H${fx}Z`} fill="#4A4D5C" />}
        </g>
      );
    })}
  </g>
);
const Linea: React.FC<{t: number; nar: boolean; tt: number}> = ({t, nar, tt}) => {
  const cortado = t >= T_CUT;
  const rip = cortado ? res((t - T_CUT - 0.1) / 0.3) * 80 : 0;
  const ph = LX + 16 + ((t - 3.9) * 230) % (LW - LX - 30);
  const nv = eInOut((t - 4.2) / 0.16), sal = eInOut((t - 4.46) / 0.16);
  const nx = lerp(LX + 400, LX + CUTX, nv) + sal * 160, ny = lerp(14, 110, nv) - sal * 120;
  const nOp = clamp01((t - 4.18) / 0.05) * (1 - clamp01((t - 4.54) / 0.1));
  const ck = pulso(t, T_CUT, 0.03, 0.18);
  return (
    <>
      <div style={{position: "absolute", inset: 0, background: PANEL, borderRadius: 10, border: `1.5px solid ${BORDE}`}} />
      <Svg w={LW} h={LH}>
        {[0, 1, 2].map((k) => <circle key={k} cx={18 + k * 15} cy={16} r={4} fill={k === 0 ? "#4A4D5C" : "#2E3140"} />)}
        <path d={`M0 30H${LW}M${LX - 6} 30V${LH - 24}`} stroke="#262938" strokeWidth={1.2} />
        {Array.from({length: 17}, (_, k) => <path key={k} d={`M${LX + k * 30} 50v${k % 5 === 0 ? -12 : -6}`} stroke={C.gris} strokeWidth={1.2} />)}
        {[0, 1, 2, 3].map((k) => <Num key={k} x={LX + k * 150 + 4} y={42} s={String(k)} size={11} />)}
        <rect x={12} y={V1[0] + 24} width={28} height={30} rx={4} fill="#1A1C26" stroke="#262938" />
        <path d={`M18 ${A1[0] + 20}h5l6-5v16l-6-5h-5z`} fill="#6F7282" />
        <g transform={`translate(${LX} 0)`}>
          {CL.map((c, k) => {
            if (k === 1 && cortado) return <Clip key={k} x={c.x} w={CUTX - c.x} m={c.m} />;
            return <Clip key={k} x={c.x - (k > 1 ? rip : 0)} w={c.w} m={c.m} />;
          })}
          {Array.from({length: 120}, (_, j) => {
            const x = j * 4;
            if (cortado && x >= CUTX && x < CUTX + 80 - rip) return null;
            const a = 0.2 + 0.8 * Math.abs(Math.sin(x * 0.05) * Math.sin(x * 0.013 + 1.1)) * (0.6 + 0.4 * rnd(j));
            const xx = cortado && x >= CUTX ? x - rip : x;
            return <rect key={j} x={xx} y={(A1[0] + A1[1]) / 2 - 2 - 20 * a} width={2.2} height={4 + 40 * a} fill={LX + xx < ph ? "#D9DAE2" : "#6A6D7C"} />;
          })}
        </g>
        <path d={`M${ph} 52V${A1[1] + 6}`} stroke={C.naranja} strokeWidth={2} />
        <path d={`M${ph - 7} 34h14v9l-7 8l-7-8z`} fill={C.naranja} />
        {ck > 0.01 && (
          <>
            <path d={`M${LX + CUTX} ${V1[0] - 12}V${A1[1] + 6}`} stroke="#FFD2B5" strokeWidth={2.5} opacity={ck} />
            <Chispa x={LX + CUTX} y={(V1[0] + V1[1]) / 2} k={0.9} op={ck} />
            {Array.from({length: 8}, (_, j) => {
              const u = (t - T_CUT) / 0.3;
              if (u <= 0 || u >= 1) return null;
              const a = (j / 8) * Math.PI * 2 + 0.3, v = 50 + 60 * rnd(j + 4);
              return <circle key={j} cx={LX + CUTX + Math.cos(a) * v * u} cy={110 + Math.sin(a) * v * u + 50 * u * u} r={2.2 * (1 - u)} fill="#FFB27F" />;
            })}
          </>
        )}
        {nOp > 0 && (
          <g transform={`translate(${nx} ${ny}) scale(${t > T_CUT - 0.03 && t < T_CUT + 0.07 ? 0.9 : 1.05}) rotate(-35) translate(0 -26)`} opacity={nOp}>
            <path d="M-16 -12h32v9a3 3 0 0 0 0 6v9h-32v-9a3 3 0 0 0 0-6z" fill={C.blanco} stroke={PANEL} strokeWidth={1.5} />
            <rect x={-9} y={-2.5} width={18} height={5} rx={2.5} fill={PANEL} />
            <path d="M0 14v12" stroke={C.blanco} strokeWidth={2} />
          </g>
        )}
        <Tilde x={LW - 30} y={56} t={t} t0={tt} color={nar ? C.naranja : C.blanco} />
      </Svg>
    </>
  );
};

// =====================================================================================
// CELULAR (250 x 480): reel corriendo y botón de lanzar (avión de papel)
// =====================================================================================
const Celu: React.FC<{t: number; nar: boolean; tt: number}> = ({t, nar, tt}) => {
  const cl = t - T_LANZ, fl = cl > 0 ? Math.exp(-cl / 0.25) : 0;
  const sub = Math.floor(t * 3.3);
  return (
    <>
      <div style={{position: "absolute", inset: 0, background: C.negro, borderRadius: 30, border: `3px solid ${BORDE}`}} />
      <Svg w={250} h={480}>
        <clipPath id="e3pant"><rect x={14} y={36} width={222} height={340} rx={16} /></clipPath>
        <g clipPath="url(#e3pant)">
          <rect x={14} y={36} width={222} height={340} fill="#23252F" />
          <circle cx={125 + 5 * Math.sin(t * 6)} cy={170 + 3 * Math.sin(t * 11)} r={38} fill="#8D90A0" />
          <path d={`M40 380Q${125 + 3 * Math.sin(t * 6)} 205 210 380Z`} fill="#6A6D7C" />
          <rect x={125 - (60 + 40 * rnd(sub)) } y={292} width={2 * (60 + 40 * rnd(sub))} height={11} rx={3} fill={C.blanco} opacity={0.92} />
          <rect x={125 - (40 + 30 * rnd(sub + 9))} y={310} width={2 * (40 + 30 * rnd(sub + 9))} height={11} rx={3} fill={C.blanco} opacity={0.92} />
          <rect x={24} y={362} width={202} height={4} rx={2} fill="#3A3D4C" />
          <rect x={24} y={362} width={202 * clamp01((t - 3.5) / 3.6)} height={4} rx={2} fill="#C9CCD8" />
        </g>
        <rect x={98} y={16} width={54} height={8} rx={4} fill="#1E2029" />
        <rect x={50} y={398} width={150} height={50} rx={25} fill={fl > 0.02 ? C.naranja : "#1E2029"} fillOpacity={fl > 0.02 ? 0.25 + 0.75 * fl : 1}
          stroke={cl > 0 ? C.naranja : "#4A4D5C"} strokeWidth={2} style={{filter: cl > 0 ? "drop-shadow(0 0 7px rgba(248,96,21,0.6))" : undefined}} />
        <path d="M108 425L142 410L131 441L124 428Z" fill={cl > 0 && fl > 0.3 ? "#FFF6EE" : "#A4A7B5"} />
        <path d="M108 425L124 428L142 410" fill="none" stroke={C.negro} strokeWidth={1.2} />
        {cl > 0 && cl < 0.3 && <circle cx={125} cy={423} r={26 + 60 * cl / 0.3} fill="none" stroke={C.naranja} strokeWidth={2} opacity={0.8 * (1 - cl / 0.3)} />}
        <Tilde x={218} y={60} t={t} t0={tt} color={nar ? C.naranja : C.blanco} />
      </Svg>
    </>
  );
};
// el anuncio que sale disparado hacia arriba al lanzar, con estela de luz
const Disparo: React.FC<{t: number}> = ({t}) => {
  const u = (t - T_LANZ - 0.02) / 0.36;
  if (u <= 0 || u >= 1) return null;
  const y = -760 * eIn(u), op = 1 - smooth(0.6, 0.9, u), dx = 300 * eIn(u);
  return (
    <Svg w={250} h={480}>
      <g transform={`translate(${dx} 0) rotate(${18 * eIn(u)} 125 ${y + 250})`}>
      <defs><linearGradient id="e3est" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={C.naranja} stopOpacity={0.9} /><stop offset="1" stopColor={C.naranja} stopOpacity={0} /></linearGradient></defs>
      <rect x={117} y={y + 250} width={16} height={Math.min(520, -y + 40)} fill="url(#e3est)" opacity={op} style={{filter: "blur(3px)"}} />
      <g opacity={op}>
        <rect x={70} y={y + 60} width={110} height={190} rx={12} fill="#23252F" stroke={C.naranja} strokeWidth={2.5} />
        <circle cx={125} cy={y + 130} r={22} fill="#8D90A0" />
        <path d={`M82 ${y + 248}Q125 ${y + 150} 168 ${y + 248}Z`} fill="#6A6D7C" />
      </g>
      <Chispa x={125} y={y + 250} k={0.8} op={op} />
      </g>
    </Svg>
  );
};

// =====================================================================================
// MUNDO
// =====================================================================================
const blanco: PasoC[] = [
  {p: aMundo(BASE[0], [170, 470, 60]), t: 3.55, clic: false},
  {p: aMundo(BASE[0], [40, 300, 60]), t: 3.86, clic: false},
  {p: aMundo(BASE[0], [140, -16, 60]), t: T_TH},
  {p: aMundo(BASE[1], [-280 + LX + CUTX, 200, 60]), t: T_CUT},
  {p: aMundo(BASE[1], [240, 146, 60]), t: T_TT},
  {p: aMundo(BASE[2], [0, 363, 60]), t: T_LANZ},
  {p: aMundo(BASE[2], [93, 0, 60]), t: T_TC},
  {p: [0, 230, 230], t: 5.46, clic: false},
  {p: [0, 230, 230], t: 6.2, clic: false},
];
const naranja: PasoC[] = [
  {p: [XC + 420, 420, 260], t: 6.1, clic: false},
  {p: [XC, 200, 220], t: T_YO},
  {p: aMundo(FILA[0], [60, 260, 80]), t: T_FILA[0]},
  {p: aMundo(FILA[1], [40, 280, 80]), t: T_FILA[1]},
  {p: aMundo(FILA[2], [20, 260, 80]), t: T_FILA[2]},
  {p: [XC, 470, 160], t: T_FIN},
  {p: [XC + 60, 500, 160], t: 7.1, clic: false},
];
// extremos locales de cada objeto (plano) y su base
const EXT = [{x0: -190, y0: -80, w: 380, h: 500}, {x0: -280, y0: 90, w: LW, h: LH}, {x0: -125, y0: -60, w: 250, h: 480}];
const YB = 420;

const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  const os = objetos(t);
  const sube = [0, 1, 2].map((k) => entra(t, 3.5 + k * 0.06, 0.42));
  const rotV = 1 - smooth(5.28, 5.36, t);
  const tu = 1 - smooth(5.65, 5.71, t);
  const cuerpos: Cuerpo[] = os.map((o, k) => ({o, x0: EXT[k].x0, x1: EXT[k].x0 + EXT[k].w, yb: YB, op: clamp01(sube[k] * 2) * (1 - 0.5 * clamp01(-o.y / 400))}));
  const enCris = (k: number) => t > T_FILA[k];
  const tt = (k: number, tc: number) => (t > T_VUELO ? T_FILA[k] + 0.03 : tc);
  // línea de luz por el piso que une la fila de Persona al final
  const filaPiso: Pt[] = FILA.map((o) => proy(c, [o.x, FY, o.z + 60]));
  const filaOk = FILA.every((o) => o.x - c.tx < 2400);
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} rango={[-2400, 4400, -6400, 2600]} marcas={[{o: BASE[1], t: 3.6}, {o: {x: XC, y: 0, z: -60, ry: 0}, t: 6.0}]} />
        <Sombras c={c} items={cuerpos} />
      </svg>
      <Escenario c={c}>
        <Mesa x={0} z={-100} w={1800} d={1000} t={t} t0={3.45} />
        <Mesa x={XC} z={-60} w={1700} d={900} t={t} t0={5.95} color="#6A3A1E" n0={0} />
        {os.map((o, k) => {
          const f = dof(c, o);
          const ex = bisagra(EXT[k].y0 + EXT[k].h, 82 * (1 - sube[k]));
          const op = clamp01(sube[k] * 3);
          const fl = pulso(t, T_FILA[k] + 0.02, 0.04, 0.24);
          return (
            <React.Fragment key={k}>
              <Capa o={o} x={EXT[k].x0} y={EXT[k].y0} w={EXT[k].w} h={EXT[k].h} extra={ex} filtro={f} op={op}>
                {k === 0 && <Hoja t={t} nar={enCris(0)} tt={tt(0, T_TH)} />}
                {k === 1 && <Linea t={t} nar={enCris(1)} tt={tt(1, T_TT)} />}
                {k === 2 && <Celu t={t} nar={enCris(2)} tt={tt(2, T_TC)} />}
                <Destello op={fl} />
              </Capa>
              <Capa o={o} x={EXT[k].x0} y={YB + 12} w={300} h={30} filtro={f} op={op}>
                <Svg w={300} h={30}><Num x={0} y={18} s={`fig. 0${k + 1}`} size={16} /></Svg>
              </Capa>
            </React.Fragment>
          );
        })}
        {/* la pieza cortada de la línea se levanta y se va */}
        {t >= T_CUT && t < T_CUT + 0.3 && (
          <Capa o={os[1]} x={-280 + LX + CUTX} y={90 + V1[0]} z={6 + 140 * eOut((t - T_CUT) / 0.3)} w={76} h={V1[1] - V1[0]} filtro={dof(c, os[1])}
            extra={`translateY(${-36 * eOut((t - T_CUT) / 0.3)}px) rotateZ(-6deg)`} op={1 - eInOut((t - T_CUT) / 0.3)}>
            <Svg w={76} h={80}><g transform={`translate(${-CUTX} ${-V1[0]})`}><Clip x={CUTX} w={76} m={1} />
              <rect x={CUTX} y={V1[0]} width={76} height={80} rx={4} fill="none" stroke={C.naranja} strokeWidth={2} /></g></Svg>
          </Capa>
        )}
        <Capa o={os[2]} x={-125} y={-60} z={24} w={250} h={480} filtro={dof(c, os[2])}><Disparo t={t} /></Capa>
        {/* verbos anclados a cada objeto (40 px delante) */}
        <Capa o={BASE[0]} x={-190} y={-210} z={40} w={700} h={110} filtro={dof(c, BASE[0])} op={rotV}><Verbo t={t} ws={WE} x={0} y={80} size={46} cursorHasta={4.2} /></Capa>
        <Capa o={BASE[1]} x={-280} y={-50} z={40} w={700} h={110} filtro={dof(c, BASE[1])} op={rotV}><Verbo t={t} ws={WD} x={0} y={80} size={46} cursorHasta={4.7} /></Capa>
        <Capa o={BASE[2]} x={-166} y={-230} z={40} w={700} h={110} filtro={dof(c, BASE[2])} op={rotV}><Verbo t={t} ws={WL} x={0} y={80} size={46} cursorHasta={5.3} /></Capa>
      </Escenario>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <CursorM c={c} t={t} pasos={blanco} t0={3.55} t1={6.2} temblor={t > 5.4 && t < 5.8 ? 9 : 0} />
        <CursorM c={c} t={t} pasos={naranja} t0={6.1} t1={7.2} color={C.naranja} />
        {filaOk && t > 6.78 && <TrazoLuz pts={filaPiso} t0={6.8} dur={0.24} w={3} k={0.7} />}
        {(() => {
          const p = proy(c, [XC, 470, 160]), q = pulso(t, T_FIN, 0.03, 0.2);
          return q > 0.02 ? <Chispa x={p[0]} y={p[1]} k={0.9} op={q} /> : null;
        })()}
      </svg>
      {/* TÚ, (golpe) y después "déjame hacerlos YO por ti." arriba, dentro de la zona */}
      {t > 5.3 && tu > 0.01 && <div style={{opacity: tu}}><Sust t={t} w={NTU} x={84} y={480} size={190} wdth={125} /></div>}
      {t > 5.66 && (
        <>
          <Verbo t={t} ws={WJ} x={92} y={340} size={54} cursorHasta={6.36} />
          <Sust t={t} w={NYO} x={84} y={560} size={190} wdth={125} caida />
          <Verbo t={t} ws={WP} x={92} y={655} size={54} cursorHasta={7.2} />
        </>
      )}
    </AbsoluteFill>
  );
};

export const E3: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc)} />;
};
