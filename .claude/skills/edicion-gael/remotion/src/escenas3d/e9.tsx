// E9 (03/10/26): "Porque delegar la operación a un equipo de expertos" (25,133-27,833).
// Objeto real: la operación = una pila de tarjetas de tareas (guion, edición, campaña, estrategia, cada una con su
// ícono dibujado, sin letras) que se reparte a un equipo: un organigrama de expertos (avatares con la herramienta de
// cada uno) unidos por cables en el piso. Entra "abajo" (la cámara sube a la pila) y sale "izq".
import React, {useContext} from "react";
import {AbsoluteFill} from "remotion";
import {Chispa, Pt, TrazoLuz} from "../comp";
import {C, FPS, SERIF, clamp01, colorPal, eIn, eInOut, eOut, glowB, glowN, lerp, smooth} from "../sis";
import {
  BORDE, Cable, Cam, Capa, Cuerpo, Destello, Escena3D, Escenario, FY, Fase, LINEA, Num, Obj, PANEL, PAPEL, Piso, PropsEscena, Sombras, Sust,
  Svg, TINTA, TINTA2, TxtCtx, V3, Verbo, W, aCam, aMundo, bisagra, camA, camFases, dof, eLargo, entra, movDe, nar, proy, pulso, rnd, useTiempo,
} from "../kit3d";

// ---------- objetos ----------
const OP: Obj = {x: 0, y: 0, z: 0, ry: 12}; // la pila de tarjetas (raíz del organigrama)
const NX = [300, -300, 780, -780]; // tarjeta k -> experto k (la primera sale por la derecha, a la vista); los de afuera, lejos del borde de la zona
// los cuatro expertos en arco, mirando a la pila (los del medio más atrás)
const NODOS: Obj[] = NX.map((x, k) => ({x, y: 250, z: Math.abs(x) < 500 ? -1300 : -1150, ry: -x / 80}));
// ocho más chicos detrás (el equipo de cada experto)
const SUBS: Obj[] = NX.flatMap((x, k) => [-1, 1].map((s) => ({x: x + s * 150, y: 400, z: NODOS[k].z - 760, ry: -x / 80})));
const BUS = -640; // z del cable que reparte

// ---------- tiempos ----------
const T_ENT = 25.1;
const LEV = [25.56, 25.8, 25.9, 26.0]; // la tarjeta se levanta (se marca en naranja)
const SAL = [25.66, 25.88, 25.98, 26.08]; // sale volando por su cable
const LLEGA = [26.08, 26.18, 26.28, 26.38]; // llega a su experto (se enciende)
const T_NOD = 25.78; // los expertos se levantan del piso (de a uno, 0,06 s)
const T_SUB = 26.78; // el equipo de cada experto
const T_TILDE = 26.42;
const T_PULSO = 27.36; // la operación recorre la red otra vez

// ---------- palabras ----------
const WA: W[] = [{s: "Porque", t: 25.21, fin: 25.4}];
const NA: W = {s: "de·le·gar", t: 25.44, fin: 25.84};
const WB: W[] = [{s: "la", t: 25.86, fin: 26.0}];
const NB: W = {s: "OPERACIÓN", t: 26.0, fin: 26.45};
const WC: W[] = [{s: "a", t: 26.5, fin: 26.62}, {s: "un", t: 26.66, fin: 26.78}, {s: "equipo", t: 26.8, fin: 27.0}, {s: "de", t: 27.02, fin: 27.16}];
const NC: W = {s: "EXPERTOS", t: 27.18, fin: 27.7};

// ---------- cámara ----------
const CIN = camA(OP, 1760, 3, 12, 1.5, 330); // más abajo: al subir, el contenido baja (entrada "abajo")
const CP0 = camA(OP, 1500, 6, 6, 0, -200), CP1 = camA(OP, 1445, 8, 6.6, 0, -200);
const CR0: Cam = {tx: 0, ty: 40, tz: -660, D: 3250, yaw: 4, pitch: 17, roll: 0, P: 1500};
const CR1: Cam = {...CR0, D: 3150, yaw: 2.8};
// plano medio un poco más lejos y centrado: los expertos y el equipo de los extremos quedan lejos del borde de la zona
const CW0: Cam = {tx: -30, ty: 90, tz: -1000, D: 7000, yaw: -3, pitch: 27, roll: 0, P: 3000};
const CW1: Cam = {...CW0, D: 6780, yaw: -1.6, tx: 0};
const CSAL: Cam = {...CW1, tx: 330, yaw: -0.6}; // acompaña la salida a la izquierda (la cámara va a la derecha)
const lin = (x: number) => x;
const FASES: Fase[] = [
  {t0: T_ENT, t1: 25.4, a: CIN, b: CP0, e: eOut},
  {t0: 25.4, t1: 25.72, a: CP0, b: CP1, e: lin},
  // sigue a la primera tarjeta: sube y se abre al reparto. Curva suave (eLargo) y poco giro: el vuelo se ve sin barrido
  {t0: 25.72, t1: 26.16, a: CP1, b: CR0, e: eLargo, giro: -6, bache: 0.1, alabeo: 1.5},
  {t0: 26.16, t1: 26.46, a: CR0, b: CR1, e: lin},
  {t0: 26.46, t1: 27.3, a: CR1, b: CW0, e: eLargo},
  {t0: 27.3, t1: 27.6, a: CW0, b: CW1, e: lin},
  {t0: 27.6, t1: 27.84, a: CW1, b: CSAL, e: eIn},
];
export const camara = (t: number) => camFases(FASES, t);
const objetos = (t: number): Obj[] => [OP, NODOS[0], NODOS[3], ...(t > 26.5 ? [SUBS[0], SUBS[7]] : [])];

// =====================================================================================
// ÍCONOS dibujados (grilla de 24): pluma, tijera, deslizadores, gráfico
// =====================================================================================
const Icono: React.FC<{k: number; x: number; y: number; s: number; col: string; w?: number}> = ({k, x, y, s, col, w = 2}) => {
  const st = {fill: "none", stroke: col, strokeWidth: w, strokeLinecap: "round" as const, strokeLinejoin: "round" as const};
  return (
    <g transform={`translate(${x - 12 * s} ${y - 12 * s}) scale(${s})`}>
      {k === 0 && (<><path d="M4 20l1.2-4.6L16 4.6l3.4 3.4L8.6 18.8z" {...st} /><path d="M13.8 6.8l3.4 3.4M4 20h6" {...st} /></>)}
      {k === 1 && (<><circle cx={6} cy={6} r={3} {...st} /><circle cx={6} cy={18} r={3} {...st} /><path d="M8.4 7.8L20 18M8.4 16.2L20 6" {...st} /></>)}
      {k === 2 && (<><path d="M4 6h16M4 12h16M4 18h16" {...st} /><circle cx={9} cy={6} r={2.3} fill={col} /><circle cx={15} cy={12} r={2.3} fill={col} /><circle cx={7} cy={18} r={2.3} fill={col} /></>)}
      {k === 3 && (<><path d="M4 4v16h16" {...st} /><path d="M7.5 15.5l3.5-4 3 2.2 5-6.2" {...st} /><path d="M16 7.5h3v3" {...st} /></>)}
    </g>
  );
};

// =====================================================================================
// TARJETA de tarea (papel): ícono, título y renglones en barras, casilla y responsable
// =====================================================================================
const TW = 390, TH = 500;
const Tarjeta: React.FC<{k: number; t: number; marcada: number; llena: number}> = ({k, t, marcada, llena}) => {
  const barras: [number, number, number, number, string][] = [
    [34, 168, 200 + 40 * rnd(k), 15, TINTA], [34, 196, 130 + 50 * rnd(k + 3), 15, TINTA],
    [34, 240, 268, 8, TINTA2], [34, 260, 250, 8, TINTA2], [34, 280, 180 + 60 * rnd(k + 5), 8, TINTA2], [34, 300, 120, 8, "#8C8C94"],
  ];
  return (
    <div style={{position: "absolute", inset: 0, borderRadius: 14, overflow: "hidden",
      background: `linear-gradient(105deg, #F0ECE5 0%, ${PAPEL} 55%, #C9C4BC 100%)`,
      boxShadow: marcada > 0.02 ? `0 0 0 3px rgba(248,96,21,${marcada}), 0 0 ${26 * marcada}px rgba(248,96,21,${0.45 * marcada})` : undefined}}>
      <Svg w={TW} h={TH}>
        <rect x={0} y={0} width={10} height={TH} fill={marcada > 0.5 ? C.naranja : "#BDB7AE"} />
        <rect x={34} y={34} width={96} height={96} rx={18} fill="#DCD6CC" />
        <Icono k={k} x={82} y={82} s={2.6} col={TINTA} w={2.1} />
        <rect x={TW - 96} y={40} width={62} height={16} rx={8} fill={marcada > 0.5 ? C.naranja : "#B9B3AA"} />
        <Num x={TW - 34} y={118} s={`0${k + 1}`} size={18} color={TINTA2} al="end" w={600} />
        {barras.map(([x, y, w, h, col], j) => {
          // los renglones se llenan de izquierda a derecha (la tarea se escribe)
          const u = clamp01(llena * 6 - j);
          return u > 0 ? <rect key={j} x={x} y={y - h} width={w * u} height={h} rx={2} fill={col} /> : null;
        })}
        <path d={`M34 ${TH - 92}H${TW - 34}`} stroke="#CFC9C0" strokeWidth={1.2} />
        <rect x={34} y={TH - 66} width={30} height={30} rx={6} fill="none" stroke={TINTA} strokeWidth={2.2} />
        {marcada > 0.5 && <path d={`M41 ${TH - 51}l6 7 12-14`} fill="none" stroke={C.naranja} strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round"
          pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - clamp01((marcada - 0.5) * 2)} />}
        <rect x={80} y={TH - 56} width={110} height={10} rx={2} fill="#8C8C94" />
        <circle cx={TW - 52} cy={TH - 51} r={17} fill="#B3AEA6" />
        <circle cx={TW - 52} cy={TH - 56} r={6} fill="#7A7670" />
        <path d={`M${TW - 63} ${TH - 40}q11-12 22 0`} fill="#7A7670" />
      </Svg>
    </div>
  );
};

// estado de la tarjeta k: en la pila, levantada, volando por su cable o encajada en su experto
const DX = [0, 12, -10, 16], DY = [0, -10, 8, -14], RZ = [0, 3, -4, 6];
const tarjeta = (k: number, t: number) => {
  const ab = entra(t, 25.12, 0.45);
  const lev = eOut((t - LEV[k]) / 0.14);
  const u = clamp01((t - SAL[k]) / (LLEGA[k] - SAL[k])), e = eInOut(u);
  const S = aMundo(OP, [DX[k] * ab + 50 * lev, DY[k] * ab + 10 * lev, -20 * k + 100 * lev]);
  const N = NODOS[k], E = aMundo(N, [0, 128, 18]);
  const arco = -250 * Math.sin(Math.PI * e);
  const lado = Math.sign(N.x) * 300 * Math.sin(Math.PI * Math.min(1, e * 1.4));
  const o: Obj = {x: lerp(S[0], E[0], e) + lado, y: lerp(S[1], E[1], e) + arco, z: lerp(S[2], E[2], e), ry: lerp(OP.ry, N.ry, e)};
  const la = t - LLEGA[k];
  const rebote = la > 0 ? 0.28 * Math.sin(Math.min(1, la / 0.3) * Math.PI * 2) * Math.exp(-la / 0.12) : 0;
  const s = lerp(1, 0.245, e) * (1 + rebote);
  const rz = (RZ[k] * ab + 4 * lev) * (1 - e) + 10 * Math.sin(Math.PI * e) * (k % 2 ? 1 : -1);
  const rx = -22 * Math.sin(Math.PI * e);
  return {o, s, rz, rx, vuela: u > 0 && u < 1, u, lev};
};

// =====================================================================================
// EXPERTO: avatar con la herramienta de su especialidad y un hueco donde encaja su tarjeta
// =====================================================================================
const NW = 300, NH = 420;
const Experto: React.FC<{k: number; t: number; c: Cam}> = ({k, t, c}) => {
  const o = NODOS[k];
  const sube = entra(t, T_NOD + k * 0.06, 0.42);
  if (sube <= 0) return null;
  const extra = bisagra(NH, 82 * (1 - sube));
  const borde = eOut((t - T_NOD - k * 0.06) / 0.3);
  const on = smooth(LLEGA[k] - 0.01, LLEGA[k] + 0.05, t);
  const flash = pulso(t, LLEGA[k], 0.03, 0.22) + 0.8 * pulso(t, T_PULSO + 0.3 + k * 0.04, 0.03, 0.2);
  const lat = on > 0 ? ((t - LLEGA[k]) * 1.7) % 1 : 0; // late después de encenderse
  const onda = t > LLEGA[k] && t < LLEGA[k] + 0.3 ? (t - LLEGA[k]) / 0.3 : -1;
  const filtro = dof(c, o, 1);
  return (
    <>
      <Capa o={o} x={-NW / 2} y={-NH / 2} w={NW} h={NH} extra={extra} filtro={filtro} op={clamp01(sube * 2.5)}>
        <div style={{position: "absolute", inset: 0, background: PANEL, borderRadius: 18, opacity: borde}} />
        <Svg w={NW} h={NH}>
          <rect x={1} y={1} width={NW - 2} height={NH - 2} rx={18} fill="none" stroke={on > 0.5 ? "#6A4030" : BORDE} strokeWidth={1.5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - borde} />
          <g opacity={borde}>
            <clipPath id={`av${k}`}><circle cx={150} cy={118} r={72} /></clipPath>
            <circle cx={150} cy={118} r={72} fill="#1A1C26" />
            <g clipPath={`url(#av${k})`}>
              <circle cx={150} cy={102} r={27} fill={on > 0.5 ? "#D9DAE2" : "#4A4D5C"} />
              <path d="M92 196Q96 140 150 138Q204 140 208 196Z" fill={on > 0.5 ? "#A4A7B5" : "#3A3D4C"} />
            </g>
            <circle cx={150} cy={118} r={72} fill="none" stroke={on > 0.5 ? C.naranja : "#4A4D5C"} strokeWidth={on > 0.5 ? 3 : 2}
              style={{filter: on > 0.5 ? "drop-shadow(0 0 8px rgba(248,96,21,0.6))" : undefined}} />
            {lat > 0 && <circle cx={150} cy={118} r={74 + 30 * lat} fill="none" stroke={C.naranja} strokeWidth={2} opacity={0.5 * (1 - lat)} />}
            <circle cx={210} cy={172} r={27} fill={on > 0.5 ? C.naranja : "#22252F"} stroke={on > 0.5 ? C.naranja : "#4A4D5C"} strokeWidth={2}
              style={{filter: on > 0.5 ? "drop-shadow(0 0 7px rgba(248,96,21,0.7))" : undefined}} />
            <Icono k={k} x={210} y={172} s={1.45} col={on > 0.5 ? PANEL : "#8A8D9C"} w={2.2} />
            <rect x={75} y={224} width={150} height={11} rx={2} fill="#8A8D9C" />
            <rect x={100} y={244} width={100} height={7} rx={2} fill="#4A4D5C" />
            <rect x={83} y={268} width={134} height={140} rx={10} fill="#10121A" stroke={on > 0.5 ? C.naranja : LINEA} strokeWidth={1.6} strokeDasharray={on > 0.5 ? undefined : "6 5"} />
          </g>
          {onda >= 0 && <circle cx={150} cy={338} r={30 + 140 * onda} fill="none" stroke={C.naranja} strokeWidth={3} opacity={0.8 * (1 - onda)} />}
        </Svg>
        <Destello op={Math.min(1, flash)} />
      </Capa>
      <Capa o={o} x={-NW / 2} y={NH / 2 + 26} w={300} h={30} filtro={filtro} op={clamp01(sube * 2)}>
        <Svg w={300} h={30}><Num x={0} y={18} s={`fig. 0${k + 2}`} size={16} /></Svg>
      </Capa>
    </>
  );
};

// integrante del equipo de un experto (disco chico)
const Integrante: React.FC<{j: number; t: number; c: Cam}> = ({j, t, c}) => {
  const o = SUBS[j];
  const t0 = T_SUB + j * 0.04;
  const sube = entra(t, t0, 0.4);
  if (sube <= 0) return null;
  const on = smooth(t0 + 0.2, t0 + 0.26, t);
  return (
    <Capa o={o} x={-90} y={-90} w={180} h={180} extra={bisagra(180, 82 * (1 - sube))} filtro={dof(c, o, 1)} op={clamp01(sube * 2.5)}>
      <Svg w={180} h={180}>
        <clipPath id={`sb${j}`}><circle cx={90} cy={90} r={80} /></clipPath>
        <circle cx={90} cy={90} r={80} fill={PANEL} />
        <g clipPath={`url(#sb${j})`}>
          <circle cx={90} cy={74} r={28} fill={on > 0.5 ? "#C3C5D0" : "#4A4D5C"} />
          <path d="M30 172Q34 112 90 110Q146 112 150 172Z" fill={on > 0.5 ? "#8A8D9C" : "#3A3D4C"} />
        </g>
        <circle cx={90} cy={90} r={80} fill="none" stroke={on > 0.5 ? C.naranja : BORDE} strokeWidth={3} />
      </Svg>
    </Capa>
  );
};

// =====================================================================================
// PILA: bandeja (raíz) y las cuatro tarjetas
// =====================================================================================
const Pila: React.FC<{t: number; c: Cam; rot: number; rotP: number}> = ({t, c, rot, rotP}) => {
  const filtro = dof(c, OP, 1);
  const ap = entra(t, 25.06, 0.4);
  const tilde = clamp01((t - T_TILDE) / 0.2);
  const flash = pulso(t, T_TILDE + 0.12, 0.03, 0.22) + 0.8 * pulso(t, T_PULSO, 0.03, 0.2);
  // tarjetas: de atrás para adelante (la 0 es la de arriba de la pila)
  const orden = [3, 2, 1, 0];
  return (
    <>
      {/* bandeja: queda como raíz del organigrama */}
      <Capa o={OP} x={-225} y={-280} z={-90} w={450} h={560} filtro={filtro} op={clamp01(ap * 2)}>
        <div style={{position: "absolute", inset: 0, background: PANEL, borderRadius: 18, border: `1.5px solid ${BORDE}`}} />
        <Svg w={450} h={560}>
          {[0, 1, 2, 3].map((k) => <rect key={k} x={40} y={40 + k * 20} width={370} height={6} rx={3} fill={t > LLEGA[k] ? "#5A3424" : LINEA} />)}
          {tilde > 0 && <path d="M140 320l60 66 120-142" fill="none" stroke={C.naranja} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round"
            pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - eOut(tilde)} style={{filter: "drop-shadow(0 0 10px rgba(248,96,21,0.7))"}} />}
        </Svg>
        <Destello op={Math.min(1, flash)} />
      </Capa>
      {orden.map((k) => {
        const s = tarjeta(k, t);
        const marcada = smooth(LEV[k], LEV[k] + 0.08, t);
        const fT = s.u > 0 ? dof(c, s.o, 1) : filtro;
        return (
          <Capa key={k} o={s.o} x={0} y={0} w={TW} h={TH} filtro={fT} op={clamp01(ap * 2)}
            extra={`rotateX(${s.rx}deg) rotateZ(${s.rz}deg) scale(${s.s}) translate(${-TW / 2}px,${-TH / 2}px)`}>
            <Tarjeta k={k} t={t} marcada={marcada} llena={k === 0 ? clamp01((t - 25.14) / 0.42) : 1} />
          </Capa>
        );
      })}
      {/* "Porque de·le·gar": anclado a la pila, 40 px delante */}
      <Capa o={OP} x={-300} y={-636} z={40} w={900} h={380} filtro={filtro} op={rot}>
        <div style={{position: "absolute", inset: 0, opacity: rotP}}><Verbo t={t} ws={WA} x={0} y={64} size={50} cursorHasta={25.44} /></div>
        <SerifDib t={t} w={NA} x={-6} y={272} size={184} />
      </Capa>
      <Capa o={OP} x={-225} y={318} w={300} h={30} filtro={filtro} op={clamp01(ap * 2)}>
        <Svg w={300} h={30}><Num x={0} y={18} s="fig. 01" size={16} /></Svg>
      </Capa>
    </>
  );
};

// "de·le·gar" en serif: se dibuja de izquierda a derecha con una punta de luz (la única definición del anuncio)
const SerifDib: React.FC<{t: number; w: W; x: number; y: number; size: number}> = ({t, w, x, y, size}) => {
  const vis = useContext(TxtCtx);
  const t0 = w.t - 2 / FPS;
  const p = eInOut((t - t0) / 0.3);
  if (p <= 0) return null;
  const n = nar(t, w);
  return (
    <div style={{position: "absolute", left: x, top: y - 0.84 * size, opacity: vis < 1 ? vis : undefined}}>
      <div style={{position: "relative", display: "inline-block"}}>
        <div style={{fontFamily: SERIF, fontSize: size, lineHeight: `${size}px`, whiteSpace: "nowrap", color: colorPal(n, 0),
          textShadow: n > 0.02 ? glowN(size / 160, n) : glowB(size / 90, 0.9), clipPath: `inset(-30% ${(1 - p) * 100}% -40% -5%)`}}>{w.s}</div>
        {/* regla fina debajo, como en un diccionario */}
        <div style={{position: "absolute", left: 4, top: size * 1.04, height: 1.5, width: `calc(${p * 100}% - 4px)`, background: C.gris, opacity: 0.8}} />
        {p < 1 && (
          <div style={{position: "absolute", left: `${p * 100}%`, top: 0.5 * size, width: 0, height: 0}}>
            <svg width={10} height={10} style={{position: "absolute", left: 0, top: 0, overflow: "visible"}}><Chispa x={0} y={0} k={1.1} /></svg>
          </div>
        )}
      </div>
    </div>
  );
};

// =====================================================================================
// MUNDO
// =====================================================================================
const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  const rotA = 1 - smooth(25.8, 25.88, t);
  const rotP = 1 - smooth(25.71, 25.78, t); // "Porque" se va antes de que se tipee "la" (25,80)
  const visB = 1 - smooth(26.36, 26.42, t);
  const ok = (ps: V3[]) => ps.every((p) => aCam(c, p)[2] > 150);
  const cuerpos: Cuerpo[] = [
    {o: OP, x0: -225, x1: 225, yb: 280, op: clamp01(entra(t, 25.06, 0.4) * 2)},
    ...NODOS.map((o, k) => ({o, x0: -NW / 2, x1: NW / 2, yb: NH / 2, op: clamp01(entra(t, T_NOD + k * 0.06, 0.42) * 2)})),
    ...[0, 1, 2, 3].filter((k) => tarjeta(k, t).vuela).map((k) => {
      const s = tarjeta(k, t);
      return {o: {...s.o, ry: s.o.ry}, x0: -TW / 2 * s.s, x1: TW / 2 * s.s, yb: TH / 2 * s.s, op: 0.8};
    }),
  ];
  // cables: pila -> bus -> cada experto; experto -> su equipo
  const cables = NODOS.map((n) => [[OP.x, 280, OP.z - 40], [OP.x, FY, OP.z - 40], [OP.x, FY, BUS], [n.x, FY, BUS], [n.x, FY, n.z + 60]] as V3[]);
  const cablesSub = SUBS.map((s, j) => {
    const n = NODOS[Math.floor(j / 2)], zm = n.z - 420;
    return [[n.x, FY, n.z - 60], [n.x, FY, zm], [s.x, FY, zm], [s.x, FY, s.z + 40]] as V3[];
  });
  const subida = (o: Obj, yb: number) => [proy(c, [o.x, FY, o.z]), proy(c, aMundo(o, [0, yb, 0]))] as Pt[];
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} marcas={[{o: OP, t: 25.15}, ...NODOS.map((o, k) => ({o, t: T_NOD + 0.1 + k * 0.06}))]} rango={[-2400, 2400, -4200, 2200]} />
        <Sombras c={c} items={cuerpos} />
        {cables.map((ps, k) => (ok(ps) ? (
          <Cable key={k} t={t} pts={ps.map((p) => proy(c, p))} t0={T_NOD - 0.05} dib={[SAL[k] - 0.05, LLEGA[k] - SAL[k] + 0.02]} chispa={[SAL[k], LLEGA[k] - SAL[k]]} />
        ) : null))}
        {cables.map((ps, k) => (ok(ps) ? <TrazoLuz key={`s${k}`} pts={subida(NODOS[k], NH / 2)} t0={LLEGA[k] - 0.06} dur={0.08} w={2} k={0.5} /> : null))}
        {cablesSub.map((ps, j) => (ok(ps) ? (
          <Cable key={`b${j}`} t={t} pts={ps.map((p) => proy(c, p))} t0={T_SUB - 0.1} dib={[T_SUB + j * 0.04, 0.22]} chispa={[T_SUB + j * 0.04, 0.24]} k={0.7} />
        ) : null))}
        {/* la operación vuelve a recorrer la red */}
        {t > T_PULSO && cables.map((ps, k) => (ok(ps) ? (
          <TrazoLuz key={`p${k}`} pts={ps.map((p) => proy(c, p))} t0={T_PULSO + k * 0.04} dur={0.3} w={3} k={0.75} />
        ) : null))}
      </svg>
      <Escenario c={c}>
        {SUBS.map((_, j) => <Integrante key={j} j={j} t={t} c={c} />)}
        {NODOS.map((_, k) => <Experto key={k} k={k} t={t} c={c} />)}
        <Pila t={t} c={c} rot={rotA} rotP={rotP} />
      </Escenario>
      {/* texto de pantalla, arriba dentro de la zona */}
      {t > 25.7 && visB > 0 && (
        <div style={{position: "absolute", inset: 0, opacity: visB}}>
          <Verbo t={t} ws={WB} x={88} y={330} size={50} cursorHasta={26.0} />
          <Sust t={t} w={NB} x={82} y={468} size={120} wdth={112} />
        </div>
      )}
      {t > 26.4 && (
        <>
          <Verbo t={t} ws={WC} x={88} y={330} size={50} cursorHasta={27.18} />
          <Sust t={t} w={NC} x={82} y={474} size={130} wdth={118} caida />
          <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
            <TrazoLuz pts={[[86, 506], [994, 506]]} t0={27.24} dur={0.32} w={3} k={0.9} />
          </svg>
        </>
      )}
    </AbsoluteFill>
  );
};

export const E9: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc)} />;
};
