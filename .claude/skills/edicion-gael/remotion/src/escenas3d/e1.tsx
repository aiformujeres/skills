// E1 (03/10/26): "Coach, consultor, infoproductor,". El gancho. Tres puestos de trabajo parados en escalera sobre el
// piso (aro de luz con micrófono y escenario; pizarra con barras y puntero; laptop con el reproductor de un curso). Cada
// uno se dibuja con trazos de luz cuando suena su palabra; la cámara los pasa en un travelling sin cortes y a 1,15 se
// abre. Las tres palabras arman la pila justificada del gancho arriba de la zona.
import React from "react";
import {AbsoluteFill} from "remotion";
import {Chispa, Pt, TrazoLuz} from "../comp";
import {C, clamp01, eInOut, eOut, eViaje} from "../sis";
import {
  BORDE, Capa, Cuerpo, Escena3D, Escenario, Fase, Num, Obj, PANEL, Piso, PropsEscena, Sombras, Sust, Svg, W, bisagra, camA, camFases, dof,
  eLargo, entra, movDe, pulso, res, useTiempo,
} from "../kit3d";

const OA: Obj = {x: -120, y: 0, z: 0, ry: 16};
const OB: Obj = {x: 420, y: -60, z: -900, ry: -14};
const OC: Obj = {x: -60, y: -120, z: -1800, ry: 12};
const objetos = () => [OA, OB, OC];
const PW = 600, PH = 460, Y0 = 100; // plano de cada puesto: x -300..300, y 100..560 (base 80 sobre el piso)
const DY = 200; // el objetivo de la cámara va arriba del centro: los puestos quedan abajo y la pila arriba

const CIN = camA(OA, 2050, -14, 10, -3, DY);
const CA1 = camA(OA, 1500, 4, 6, 0, DY);
const CB0 = camA(OB, 1500, -4, 6, 0, DY), CB1 = camA(OB, 1460, -6, 6.4, 0, DY);
const CC0 = camA(OC, 1500, 4, 6, 0, DY), CC1 = camA(OC, 1460, 6, 6.4, 0, DY);
const CF = {tx: 120, ty: -60, tz: -900, D: 5600, yaw: -6, pitch: 5, roll: 0, P: 3000};
const CF2 = {...CF, tx: 260, D: CF.D * 1.02, yaw: CF.yaw + 0.8}; // se corre a la derecha: el contenido ya va a la izquierda
const FASES: Fase[] = [
  {t0: 0, t1: 0.27, a: CIN, b: CA1, e: eOut},
  {t0: 0.27, t1: 0.53, a: CA1, b: CB0, e: eViaje, giro: -14, bache: 0.35, alabeo: 2.5},
  {t0: 0.53, t1: 0.66, a: CB0, b: CB1, e: (x) => x},
  {t0: 0.66, t1: 0.92, a: CB1, b: CC0, e: eViaje, giro: 14, bache: 0.3, alabeo: -2.5},
  {t0: 0.92, t1: 1.15, a: CC0, b: CC1, e: (x) => x},
  {t0: 1.15, t1: 1.5, a: CC1, b: CF, e: eLargo},
  {t0: 1.5, t1: 1.62, a: CF, b: CF2, e: (x) => x},
];
const camara = (t: number) => camFases(FASES, t);

const W1: W = {s: "COACH,", t: 0.05, fin: 0.42};
const W2: W = {s: "CONSULTOR,", t: 0.43, fin: 0.84};
const W3: W = {s: "INFOPRODUCTOR,", t: 0.85, fin: 1.5};

// ---------- trazos: [puntos, t0, dur, naranja] ----------
type Tr = [Pt[], number, number, boolean?];
const circ = (cx: number, cy: number, r: number, a0 = -90): Pt[] =>
  Array.from({length: 49}, (_, k) => [cx + r * Math.cos((a0 + k * 7.5) * Math.PI / 180), cy + r * Math.sin((a0 + k * 7.5) * Math.PI / 180)] as Pt);
const rect = (x: number, y: number, w: number, h: number): Pt[] => [[x, y], [x + w, y], [x + w, y + h], [x, y + h], [x, y]];
const Trazos: React.FC<{ts: Tr[]}> = ({ts}) => (
  <>{ts.map(([pts, t0, dur, n], k) => <TrazoLuz key={k} pts={pts} t0={t0} dur={dur} color={n ? C.naranja : C.blanco} w={n ? 4 : 2.6} k={n ? 0.7 : 0.32} />)}</>
);

// marco del puesto: panel oscuro que se levanta del piso, borde que se dibuja, fig. abajo
const Marco: React.FC<{t: number; o: Obj; t0: number; fig: string; filtro?: string; children: React.ReactNode; flash: number}> = ({t, o, t0, fig, filtro, children, flash}) => {
  const sube = entra(t, t0, 0.42);
  if (t < t0) return null;
  const ex = bisagra(PH, 70 * (1 - sube));
  const borde = eOut((t - t0) / 0.3);
  return (
    <>
      <Capa o={o} x={-PW / 2} y={Y0} z={-10} w={PW} h={PH} extra={ex} filtro={filtro} op={clamp01(sube * 3)}>
        <div style={{position: "absolute", inset: 0, background: PANEL, opacity: 0.82 * borde, borderRadius: 10}} />
        <Svg w={PW} h={PH}>
          <rect x={1} y={1} width={PW - 2} height={PH - 2} rx={10} fill="none" stroke={BORDE} strokeWidth={1.5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - borde} />
          {[0, 1, 2, 3, 4, 5].map((k) => <path key={k} d={`M${24 + k * 110} ${PH - 14}v-8`} stroke="#3A3D4C" strokeWidth={1.2} opacity={borde} />)}
        </Svg>
        {flash > 0.01 && <div style={{position: "absolute", inset: -3, border: `3px solid ${C.naranja}`, opacity: flash, borderRadius: 10}} />}
      </Capa>
      <Capa o={o} x={-PW / 2} y={Y0} z={8} w={PW} h={PH} extra={ex} filtro={filtro} op={clamp01(sube * 3)}>
        <Svg w={PW} h={PH}>{children}</Svg>
      </Capa>
      <Capa o={o} x={-PW / 2} y={Y0 + PH + 14} w={200} h={24} filtro={filtro} op={clamp01(sube * 2)}>
        <Svg w={200} h={24}><Num x={0} y={17} s={fig} size={16} /></Svg>
      </Capa>
    </>
  );
};

// 1) coach: aro de luz con micrófono, escenario chico y la silueta en el centro del aro
const Coach: React.FC<{t: number}> = ({t}) => {
  const tit = 0.75 + 0.25 * Math.sin(t * 38) * Math.sin(t * 11);
  const lleno = clamp01((t - 0.12) / 0.15);
  const ts: Tr[] = [
    [circ(250, 170, 120), -0.12, 0.36, true],
    [[[250, 290], [250, 420], [190, 440]], -0.06, 0.18],
    [[[250, 420], [310, 440]], 0.12, 0.1],
    [[[60, 440], [540, 440], [520, 410], [80, 410], [60, 440]], -0.02, 0.28],
    [rect(452, 210, 34, 64), 0.16, 0.16],
    [[[469, 274], [469, 300], [430, 330], [430, 410]], 0.22, 0.14],
  ];
  return (
    <>
      <circle cx={250} cy={170} r={104} fill="none" stroke="#FFE6D6" strokeWidth={14} opacity={0.12 * lleno * tit} style={{filter: "blur(8px)"}} />
      <circle cx={250} cy={170} r={95} fill="#1E2029" opacity={lleno} />
      <g opacity={lleno * 0.9}>
        <ellipse cx={250} cy={152} rx={30} ry={36} fill="#8D90A0" />
        <path d="M180 265Q250 175 320 265Z" fill="#6A6D7C" />
      </g>
      <Trazos ts={ts} />
      <circle cx={250} cy={170} r={120} fill="none" stroke={C.naranja} strokeWidth={4} opacity={t > 0.27 ? 0.55 + 0.45 * tit : 0} style={{filter: "drop-shadow(0 0 8px rgba(248,96,21,0.8))"}} />
      {[0, 1, 2, 3, 4].map((k) => <rect key={k} x={459} y={220 + k * 10} width={20} height={3} rx={1.5} fill="#8A8D9C" opacity={clamp01((t - 0.3) / 0.1)} />)}
    </>
  );
};

// 2) consultor: pizarra con un gráfico de barras que crece y un puntero que lo señala
const Consultor: React.FC<{t: number}> = ({t}) => {
  const B = [0.32, 0.5, 0.44, 0.86];
  const pv = eInOut((t - 0.62) / 0.22);
  const px = 300 + 150 * pv + 6 * Math.sin(t * 9), py = 380 - 210 * pv;
  const ts: Tr[] = [
    [rect(40, 30, 520, 330), 0.4, 0.3],
    [[[110, 360], [80, 440]], 0.5, 0.1], [[[490, 360], [520, 440]], 0.52, 0.1],
    [[[90, 70], [90, 320], [520, 320]], 0.48, 0.2],
  ];
  return (
    <>
      <rect x={40} y={30} width={520} height={330} fill="#1B1D26" opacity={clamp01((t - 0.55) / 0.15)} />
      <Trazos ts={ts} />
      {B.map((b, k) => {
        const h = 230 * b * res((t - 0.55 - k * 0.045) / 0.32);
        return <rect key={k} x={130 + k * 100} y={320 - h} width={62} height={Math.max(0, h)} rx={3} fill={k === 3 ? C.naranja : "#4A4D5C"}
          style={{filter: k === 3 ? "drop-shadow(0 0 8px rgba(248,96,21,0.6))" : undefined}} />;
      })}
      {[1, 2, 3, 4].map((k) => <Num key={k} x={80} y={325 - k * 60} s={String(k * 25)} size={13} al="end" />)}
      {t > 0.6 && (
        <g opacity={clamp01((t - 0.6) / 0.06)}>
          <path d={`M560 440L${px} ${py}`} stroke={C.blanco} strokeWidth={4} strokeLinecap="round" />
          <circle cx={px} cy={py} r={6} fill={C.naranja} />
        </g>
      )}
      <Chispa x={px} y={py} k={0.6} op={pulso(t, 0.86, 0.04, 0.2)} />
    </>
  );
};

// 3) infoproductor: laptop con el reproductor de un curso (video, lista de capítulos, barra de progreso)
const Info: React.FC<{t: number}> = ({t}) => {
  const ap = clamp01((t - 0.98) / 0.12);
  const play = 1.05, pr = clamp01((t - play) / 0.5);
  const cap = t < 1.25 ? 1 : 2;
  const ts: Tr[] = [
    [rect(70, 20, 460, 290), 0.82, 0.3],
    [[[70, 310], [20, 360], [580, 360], [530, 310]], 0.9, 0.22],
    [[[250, 336], [350, 336]], 1.0, 0.08],
  ];
  return (
    <>
      <rect x={70} y={20} width={460} height={290} fill="#1B1D26" opacity={clamp01((t - 0.95) / 0.12)} />
      <g opacity={ap}>
        <rect x={88} y={40} width={290} height={180} rx={4} fill="#262935" />
        <ellipse cx={233} cy={112} rx={26} ry={30} fill="#8D90A0" />
        <path d="M168 220Q233 140 298 220Z" fill="#6A6D7C" />
        <rect x={88} y={232} width={290} height={5} fill="#3A3D4C" />
        <rect x={88} y={232} width={290 * (0.18 + 0.5 * eOut(pr))} height={5} fill={C.naranja} style={{filter: "drop-shadow(0 0 5px rgba(248,96,21,0.8))"}} />
        <rect x={88} y={252} width={170} height={10} rx={3} fill="#8A8D9C" />
        <rect x={88} y={272} width={110} height={8} rx={3} fill="#4A4D5C" />
        {[0, 1, 2, 3, 4].map((k) => (
          <g key={k} opacity={clamp01((t - 1.0 - k * 0.045) / 0.1)}>
            <rect x={392} y={44 + k * 50} width={124} height={40} rx={4} fill={k === cap ? "#2E2420" : "#1F212B"} stroke={k === cap ? C.naranja : "#2E3140"} strokeWidth={1.4} />
            <circle cx={408} cy={64 + k * 50} r={6} fill={k < cap ? "#8A8D9C" : k === cap ? C.naranja : "none"} stroke="#6F7282" strokeWidth={1.2} />
            <rect x={422} y={58 + k * 50} width={[70, 56, 80, 62, 48][k]} height={6} rx={2} fill="#8A8D9C" />
            <rect x={422} y={70 + k * 50} width={40} height={4} rx={2} fill="#4A4D5C" />
          </g>
        ))}
        {/* play que se aprieta y pasa a pausa */}
        <g transform={`translate(233 130) scale(${t > play && t < play + 0.1 ? 0.84 : 1})`} opacity={t < play + 0.3 ? 1 : 0.35}>
          <circle r={30} fill="rgba(12,12,17,0.6)" stroke="#C3C5D0" strokeWidth={2} />
          {t < play ? <path d="M-9 -14L16 0L-9 14Z" fill={C.blanco} /> : <path d="M-9 -12h6v24h-6zM4 -12h6v24h-6z" fill={C.blanco} />}
        </g>
        {t > play && t < play + 0.25 && <circle cx={233} cy={130} r={30 + 60 * (t - play) / 0.25} fill="none" stroke={C.naranja} strokeWidth={2.5} opacity={1 - (t - play) / 0.25} />}
      </g>
      <Trazos ts={ts} />
    </>
  );
};

const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  const foco = t > 1.2 ? 0.92 : 1;
  // lo que queda atrás de la cámara en un viaje se oscurece (no deja manchón)
  const osc = (o: Obj, a: number, b: number) => [dof(c, o, foco), t > a && t < b ? "brightness(0.45)" : ""].filter(Boolean).join(" ") || undefined;
  const cu = (o: Obj, t0: number): Cuerpo => ({o, x0: -PW / 2, x1: PW / 2, yb: Y0 + PH, op: clamp01(entra(t, t0, 0.42) * 2)});
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} marcas={[{o: OA, t: 0.05}, {o: OB, t: 0.45}, {o: OC, t: 0.87}]} />
        <Sombras c={c} items={[cu(OA, -0.3), cu(OB, 0.36), cu(OC, 0.76)]} />
      </svg>
      <Escenario c={c}>
        <Marco t={t} o={OC} t0={0.76} fig="fig. 03" filtro={osc(OC, 9, 9)} flash={pulso(t, 0.87, 0.04, 0.22)}><Info t={t} /></Marco>
        <Marco t={t} o={OB} t0={0.36} fig="fig. 02" filtro={osc(OB, 0.8, 1.2)} flash={pulso(t, 0.45, 0.04, 0.22)}><Consultor t={t} /></Marco>
        <Marco t={t} o={OA} t0={-0.3} fig="fig. 01" filtro={osc(OA, 0.36, 1.2)} flash={pulso(t, 0.07, 0.04, 0.22)}><Coach t={t} /></Marco>
      </Escenario>
      {/* la pila del gancho: COACH, / CONSULTOR, / INFOPRODUCTOR, justificada a ~860 px */}
      <Sust t={t} w={W1} x={108} y={452} size={164} wdth={125} caida />
      <Sust t={t} w={W2} x={108} y={566} size={107} wdth={112} />
      <Sust t={t} w={W3} x={108} y={664} size={88} wdth={100} />
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <TrazoLuz pts={[[110, 700], [970, 700]]} t0={1.2} dur={0.3} w={3} k={0.8} />
      </svg>
    </AbsoluteFill>
  );
};

export const E1: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc)} />;
};
