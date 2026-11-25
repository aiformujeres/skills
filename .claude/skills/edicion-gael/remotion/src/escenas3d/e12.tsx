// E12 (03/10/26): "Y si tú también quieres escalar con una agencia que se dedique 100 % a escalar tus anuncios,".
// Vuelve el celular de E2 (mismo dibujo). En "agencia" viaje a la mesa de trabajo: hoja, línea de tiempo y panel de
// campaña, cada uno con su cursor trabajando a la vez (el equipo), y una barra de progreso que en "100 %" llega al tope
// con chispa. En "tus anuncios" vuelta al celular, que crece con el reel más rápido y la barra en naranja. Sale arriba.
import React from "react";
import {AbsoluteFill} from "remotion";
import {Chispa, Cursor, Pt, TrazoLuz, bez} from "../comp";
import {C, clamp01, eInOut, eOut, eViaje, smooth} from "../sis";
import {
  BORDE, Capa, Cuerpo, Destello, Escena3D, Escenario, Fase, LINEA, Num, Obj, PANEL, PAPEL, Piso, PropsEscena, Sombras, Sust, Svg, TINTA, TINTA2, Verbo, W,
  bisagra, camA, camFases, dof, eLargo, entra, movDe, pulso, res, rnd, sacudon, useTiempo,
} from "../kit3d";
import {CH, CW, Celular} from "./e2_celular";

const OP: Obj = {x: -40, y: 0, z: 0, ry: -8};
const OM: Obj = {x: 820, y: -40, z: -1500, ry: -14};
const objetos = () => [OP, OM];
const YC = 640 - 40 - CH / 2; // centro del celular (como en E2)
const MY = 560; // superficie de la mesa (y local de OM)
const T100 = 36.04, T_VUELTA = 36.9;

const CIN = camA(OP, 2900, -12, 11, -3, YC - 150);
const CP0 = camA(OP, 1900, -4, 7, 0, YC - 150), CP1 = camA(OP, 1840, -6, 7.4, 0, YC - 150);
const CM0 = camA(OM, 1700, 6, 10, 0, 265), CM1 = camA(OM, 1650, 8, 10.5, 0.4, 265);
const CQ0 = camA(OP, 1700, -6, 6, 0, 175), CQ1 = camA(OP, 1640, -4, 6, 0, 175);
const CQ2 = camA(OP, 1330, -2, 5, 0, 173);
const CQ3 = {...CQ2, ty: CQ2.ty + 120, D: CQ2.D * 0.98}; // baja: el contenido sale hacia arriba
const FASES: Fase[] = [
  {t0: 33.433, t1: 33.73, a: CIN, b: CP0, e: eOut},
  {t0: 33.73, t1: 34.78, a: CP0, b: CP1, e: (x) => x},
  {t0: 34.78, t1: 35.06, a: CP1, b: CM0, e: eViaje, giro: -15, bache: 0.5, alabeo: 2.5},
  {t0: 35.06, t1: T_VUELTA, a: CM0, b: CM1, e: (x) => x},
  {t0: T_VUELTA, t1: 37.18, a: CM1, b: CQ0, e: eViaje, giro: 15, bache: 0.4, alabeo: -2.5},
  {t0: 37.18, t1: 37.78, a: CQ0, b: CQ1, e: (x) => x},
  {t0: 37.78, t1: 38.3, a: CQ1, b: CQ2, e: eLargo},
  {t0: 38.3, t1: 38.52, a: CQ2, b: CQ3, e: (x) => x * x},
];
const camara = (t: number) => {
  const c = camFases(FASES, t);
  c.ty += sacudon(t, T100 + 0.02, 10);
  return c;
};

// ---------- palabras: cuatro frases, cada una se apaga antes de que entre la siguiente ----------
const G1: W[] = [{s: "Y", t: 33.52, fin: 33.6}, {s: "si", t: 33.6, fin: 33.65}, {s: "tú", t: 33.65, fin: 33.74}, {s: "también", t: 33.74, fin: 34.12}, {s: "quieres", t: 34.12, fin: 34.32}];
const N1: W = {s: "ESCALAR", t: 34.32, fin: 34.62};
const G2: W[] = [{s: "con", t: 34.65, fin: 34.78}, {s: "una", t: 35.0, fin: 35.2}];
const N2: W = {s: "AGENCIA", t: 35.2, fin: 35.44};
const G3: W[] = [{s: "que", t: 35.44, fin: 35.6}, {s: "se", t: 35.6, fin: 35.76}, {s: "dedique", t: 35.76, fin: 36.04}];
const N3: W = {s: "100%", t: T100, fin: 36.8};
const G4: W[] = [{s: "a", t: 36.84, fin: 37.32}, {s: "escalar", t: 37.32, fin: 37.58}, {s: "tus", t: 37.58, fin: 37.78}];
const N4: W = {s: "ANUNCIOS,", t: 37.78, fin: 38.4};
const vis = (t: number, a: number, b: number) => (t < a - 0.1 ? 0 : 1 - smooth(b - 0.07, b, t));

// =====================================================================================
// MESA DE LA AGENCIA: tres objetos de E5 en chico, cada uno con su cursor
// =====================================================================================
const HW = 300, HH = 380, LW = 330, LH = 230, KW = 330, KH = 260;
const Hoja: React.FC<{t: number}> = ({t}) => {
  const filas = Array.from({length: 13}, (_, k) => {
    const y = 56 + k * 24 + (k > 5 ? 18 : 0), t0 = 35.0 + k * 0.13, u = clamp01((t - t0) / 0.12);
    const w = (k % 6 === 0 ? 120 : 160 + 70 * rnd(k)) * u;
    return {y, w, k, u, x: k % 6 === 3 ? 90 : 34};
  });
  const ult = filas.filter((f) => f.u > 0).pop();
  const sel = clamp01((t - 35.32) / 0.15);
  return (
    <div style={{position: "absolute", inset: 0, background: `linear-gradient(100deg, #EFEBE4 0%, ${PAPEL} 55%, #C9C4BC 100%)`}}>
      <Svg w={HW} h={HH}>
        {sel > 0 && <rect x={28} y={filas[3].y - 13} width={180 * eInOut(sel)} height={18} fill={C.naranja} opacity={0.35} />}
        {filas.map((f) => <rect key={f.k} x={f.x} y={f.y - 9} width={f.w} height={f.k % 6 === 0 ? 10 : 7} rx={1} fill={f.k % 6 === 0 ? TINTA : TINTA2} />)}
        {ult && <rect x={ult.x + ult.w + 3} y={ult.y - 12} width={7} height={14} fill={C.naranja} />}
        <Num x={HW - 24} y={30} s="1." size={13} color={TINTA2} al="end" />
      </Svg>
    </div>
  );
};
const Linea: React.FC<{t: number}> = ({t}) => {
  const ph = 50 + ((t - 35.0) * 120) % 260;
  const arr = eInOut((t - 35.45) / 0.25) * 70;
  const clips = [[0, 70, 0], [74, 60, 0], [138, 90, 0], [20, 110, 1], [140, 70, 1], [0, 200, 2]];
  return (
    <div style={{position: "absolute", inset: 0, background: PANEL, border: `1.5px solid ${BORDE}`, borderRadius: 10}}>
      <Svg w={LW} h={LH}>
        {[0, 1, 2].map((k) => <circle key={k} cx={16 + k * 12} cy={14} r={3.5} fill={k ? "#2E3140" : "#4A4D5C"} />)}
        <path d={`M0 28H${LW}M44 28V${LH - 14}`} stroke={LINEA} strokeWidth={1.2} />
        {[0, 1, 2].map((k) => <path key={k} d={`M44 ${92 + k * 50}H${LW - 10}`} stroke={LINEA} />)}
        {clips.map(([x, w, p], k) => {
          const mueve = k === 4 ? arr : 0;
          return <rect key={k} x={52 + x + mueve} y={50 + p * 50} width={w} height={p === 2 ? 26 : 36} rx={4} fill={p === 2 ? "#3A3D4C" : k === 4 ? "#3A2C26" : "#2B2E3A"}
            stroke={k === 4 && t > 35.4 ? C.naranja : "#454858"} strokeWidth={1.2} />;
        })}
        <path d={`M${ph} 34V${LH - 18}`} stroke={C.naranja} strokeWidth={2} />
        <path d={`M${ph - 6} 30h12v8l-6 6l-6-6z`} fill={C.naranja} />
      </Svg>
    </div>
  );
};
const CURVA: Pt[] = bez([180, 220], [250, 214], [270, 120], [312, 96], 24);
const Panel: React.FC<{t: number}> = ({t}) => (
  <div style={{position: "absolute", inset: 0, background: PANEL, border: `1.5px solid ${BORDE}`, borderRadius: 10}}>
    <Svg w={KW} h={KH}>
      <path d={`M0 28H${KW}M164 28V${KH - 12}`} stroke={LINEA} strokeWidth={1.2} />
      {[0, 1, 2].map((k) => {
        const on = res((t - [35.15, 35.6, 36.2][k]) / 0.2), y = 66 + k * 52;
        return (
          <g key={k}>
            <rect x={18} y={y - 6} width={[80, 64, 90][k]} height={7} rx={2} fill="#8A8D9C" />
            <rect x={18} y={y + 8} width={50} height={5} rx={2} fill="#4A4D5C" />
            <rect x={110} y={y - 10} width={44} height={24} rx={12} fill={on > 0.5 ? C.naranja : "#1E2029"} stroke={on > 0.5 ? C.naranja : "#4A4D5C"} strokeWidth={1.4} />
            <circle cx={122 + 20 * on} cy={y + 2} r={8.5} fill={on > 0.5 ? "#FFF6EE" : "#6F7282"} />
          </g>
        );
      })}
      <path d="M180 220H316" stroke="#4A4D5C" strokeWidth={1.2} />
      <TrazoLuz pts={CURVA} t0={35.65} dur={0.4} w={3} k={0.5} />
    </Svg>
  </div>
);

// barra de progreso de la agencia: avanza despacio y en "dedique" se llena hasta el tope (100)
const BW = 900, BH = 96, BX0 = 40, BX1 = 860;
const llenado = (t: number) => 0.06 + 0.24 * clamp01((t - 35.0) / 0.76) + 0.7 * eInOut((t - 35.76) / 0.28);
const Barra: React.FC<{t: number}> = ({t}) => {
  const f = llenado(t), x = BX0 + (BX1 - BX0) * f, top = pulso(t, T100, 0.03, 0.3);
  return (
    <div style={{position: "absolute", inset: 0, background: PANEL, border: `1.5px solid ${BORDE}`, borderRadius: 12}}>
      <Svg w={BW} h={BH}>
        <path d={`M${BX0} 40H${BX1}`} stroke="#2E3140" strokeWidth={14} strokeLinecap="round" />
        <path d={`M${BX0} 40H${x}`} stroke={C.naranja} strokeWidth={14} strokeLinecap="round" style={{filter: "drop-shadow(0 0 8px rgba(248,96,21,0.7))"}} />
        {[0, 25, 50, 75, 100].map((n, j) => (
          <g key={j}>
            <path d={`M${BX0 + j * 205} 56v8`} stroke={C.gris} strokeWidth={1.3} />
            <Num x={BX0 + j * 205} y={84} s={String(n)} size={15} al="middle" color={f >= n / 100 - 0.001 && t > 35.0 ? C.grisClaro : C.gris} />
          </g>
        ))}
        <Chispa x={x} y={40} k={0.55 + 0.7 * top} op={t > 35.0 && t < 36.6 ? 0.55 + 0.45 * top : 0} />
        {t > T100 && t < T100 + 0.35 && <circle cx={BX1} cy={40} r={14 + 120 * (t - T100) / 0.35} fill="none" stroke={C.naranja} strokeWidth={3} opacity={1 - (t - T100) / 0.35} />}
      </Svg>
      <Destello op={top} />
    </div>
  );
};

const Mesa: React.FC<{t: number; filtro?: string}> = ({t, filtro}) => {
  if (t < 34.8) return null;
  const tapa = eOut((t - 34.82) / 0.3);
  const sub = [entra(t, 34.92, 0.42), entra(t, 34.97, 0.42), entra(t, 35.02, 0.42)];
  const obj = [
    {x: -400, w: HW, h: HH, el: <Hoja t={t} />, pasos: [{x: 260, y: 300, t: 35.0}, {x: 60, y: 120, t: 35.3}, {x: 200, y: 200, t: 35.8}, {x: 120, y: 260, t: 36.3}, {x: 230, y: 160, t: 36.8}]},
    {x: -LW / 2, w: LW, h: LH, el: <Linea t={t} />, pasos: [{x: 300, y: 200, t: 35.0}, {x: 252, y: 156, t: 35.45}, {x: 322, y: 156, t: 35.72, c: false}, {x: 200, y: 80, t: 36.2}, {x: 150, y: 110, t: 36.7}]},
    {x: 400 - KW, w: KW, h: KH, el: <Panel t={t} />, pasos: [{x: 280, y: 240, t: 35.0}, {x: 132, y: 68, t: 35.15}, {x: 132, y: 120, t: 35.6}, {x: 260, y: 150, t: 35.95}, {x: 132, y: 172, t: 36.2}, {x: 240, y: 200, t: 36.8}]},
  ];
  return (
    <>
      {/* tablero de la mesa, acostado */}
      <Capa o={OM} x={-470} y={MY} z={-150} w={940} h={420} extra="rotateX(90deg)" filtro={filtro} op={tapa}>
        <div style={{position: "absolute", inset: 0, background: "linear-gradient(180deg, #1A1C26, #232633)", border: `1.5px solid ${BORDE}`, borderRadius: 8}} />
        <Svg w={940} h={420}>{Array.from({length: 9}, (_, k) => <path key={k} d={`M${30 + k * 110} 404v-10`} stroke="#3A3D4C" />)}</Svg>
      </Capa>
      {obj.map((q, k) => {
        if (sub[k] <= 0) return null;
        const ex = bisagra(q.h, 80 * (1 - sub[k]));
        return (
          <React.Fragment key={k}>
            <Capa o={OM} x={q.x} y={MY - q.h} z={-30} w={q.w} h={q.h} extra={ex} filtro={filtro} op={clamp01(sub[k] * 3)}>{q.el}</Capa>
            <Capa o={OM} x={q.x} y={MY - q.h} z={10} w={q.w} h={q.h} extra={ex} filtro={filtro} op={clamp01(sub[k] * 3)}>
              <Svg w={q.w} h={q.h}><Cursor t0={35.02 + k * 0.05} t1={T_VUELTA + 0.1} k={1.15} pasos={q.pasos} /></Svg>
            </Capa>
          </React.Fragment>
        );
      })}
      <Capa o={OM} x={-BW / 2} y={MY + 20} z={300} w={BW} h={BH} extra={bisagra(BH, 70 * (1 - entra(t, 35.0, 0.42)))} filtro={filtro} op={clamp01((t - 35.0) / 0.1)}>
        <Barra t={t} />
      </Capa>
      <Capa o={OM} x={-470} y={MY + 130} z={300} w={200} h={24} filtro={filtro} op={tapa}>
        <Svg w={200} h={24}><Num x={0} y={17} s="fig. 02" size={16} /></Svg>
      </Capa>
    </>
  );
};

const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  const vuelta = t > T_VUELTA;
  const rapido = vuelta ? 1 + 1.6 * clamp01((t - 37.78) / 0.3) : 1;
  const tr = vuelta ? 37 + (t - T_VUELTA) * 1.3 * rapido : t;
  const prog = vuelta ? 0.08 + 0.9 * eInOut((t - 37.8) / 0.6) : ((t - 33.4) * 0.3 + 0.35) % 1;
  // el celular se oscurece mientras la cámara está en la mesa (no deja manchón al pasar)
  const fP = [dof(c, OP), t > 34.9 && t < 37.0 ? "brightness(0.35)" : ""].filter(Boolean).join(" ") || undefined;
  const cuerpos: Cuerpo[] = [
    {o: OP, x0: -CW / 2, x1: CW / 2, yb: YC + CH / 2, op: 1},
    {o: OM, x0: -470, x1: 470, yb: MY, op: eOut((t - 34.82) / 0.3)},
  ];
  const v1 = vis(t, 33.5, 34.57), v2 = vis(t, 34.58, 35.37), v3 = vis(t, 35.37, 36.77), v4 = vis(t, 36.77, 99);
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} marcas={[{o: OP, t: 33.45}, {o: OM, t: 34.9}]} />
        <Sombras c={c} items={cuerpos} />
      </svg>
      <Escenario c={c}>
        <Mesa t={t} filtro={dof(c, OM)} />
        <Celular t={t} o={OP} y={YC - CH / 2} tr={tr} m={0} prog={prog} nar={vuelta ? 1 : 0} filtro={fP}
          flash={pulso(t, 34.34, 0.04, 0.22) + pulso(t, 37.8, 0.04, 0.25)} like={clamp01((t - 37.9) / 0.25)} />
        <Capa o={OP} x={-CW / 2} y={YC + CH / 2 + 18} w={200} h={24} filtro={fP}>
          <Svg w={200} h={24}><Num x={0} y={17} s="fig. 01" size={16} /></Svg>
        </Capa>
        {/* en ESCALAR y en ANUNCIOS una línea de luz sube por el borde del celular */}
        <Capa o={OP} x={-CW / 2} y={YC - CH / 2} z={12} w={CW} h={CH} filtro={fP}>
          <Svg w={CW} h={CH}>
            <TrazoLuz pts={[[CW + 14, CH - 40], [CW + 14, 40]]} t0={34.3} dur={0.3} w={3} k={0.6} />
            <TrazoLuz pts={[[-14, CH - 40], [-14, 40]]} t0={37.8} dur={0.36} w={3} k={0.6} />
          </Svg>
        </Capa>
      </Escenario>
      {v1 > 0 && <div style={{position: "absolute", inset: 0, opacity: v1}}>
        <Verbo t={t} ws={G1} x={88} y={330} size={50} cursorHasta={N1.t} />
        <Sust t={t} w={N1} x={82} y={482} size={140} wdth={112} />
      </div>}
      {v2 > 0 && <div style={{position: "absolute", inset: 0, opacity: v2}}>
        <Verbo t={t} ws={G2} x={88} y={330} size={50} cursorHasta={N2.t} />
        <Sust t={t} w={N2} x={82} y={482} size={140} wdth={112} />
      </div>}
      {v3 > 0 && <div style={{position: "absolute", inset: 0, opacity: v3}}>
        <Verbo t={t} ws={G3} x={88} y={330} size={50} cursorHasta={T100} />
        <Sust t={t} w={N3} x={74} y={590} size={250} wdth={112} caida />
      </div>}
      {v4 > 0 && <div style={{position: "absolute", inset: 0, opacity: v4}}>
        <Verbo t={t} ws={G4} x={88} y={330} size={50} cursorHasta={N4.t} />
        <Sust t={t} w={N4} x={82} y={478} size={128} wdth={112} caida />
      </div>}
    </AbsoluteFill>
  );
};

export const E12: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc)} />;
};
