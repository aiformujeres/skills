// T3 · E16 "porque delegar... un equipo de expertos": todo va en `detras` del <PlanoAbierto> (Persona recortada encima).
// Vuelta 2: más grande y legible en el celular (rótulos >= 22 px), chips al lado de la cabeza (no arriba como barra).
// <Baldosas>: 4 vidrios de 150 px (vuelta 4; antes 124) con las tareas (GUION, EDICIÓN, CAMPAÑA, ESTRATEGIA, mono 24 px) cruzan detrás de la
//   cabeza en arco, de izquierda a derecha: lentas a los lados (donde se leen) y rápidas detrás de la cabeza.
// <Chips>: GUIONISTA / EDITOR / TRAFFICKER / ESTRATEGA (268x84, Poppins 27 px) en arco alrededor de la coronilla:
//   entran como cuadrado de vidrio que escala 0,4 -> 1 en 6 cuadros viajando desde la cabeza (vuelta 4), se abren hacia
//   el centro en 5 y asientan; en
//   "expertos" cada uno suma "EXPERTO" (mono 22 px) con punto turquesa; salen hacia afuera con desenfoque.
//   Luz local: cada chip trae su halo que sube al entrar y asienta.
// <Arco>: línea lila que une los 4 chips pasando por arriba de la cabeza, se dibuja con un cometa en la punta.
import React from "react";
import {interpolate} from "remotion";
import {C, INOUT, MONO, ss, Vidrio} from "../../comunes";
import {GlifoTarea, Reflejo, vidrioOscuro} from "./PlanoCapas";

const TAREAS = ["GUION", "EDICIÓN", "CAMPAÑA", "ESTRATEGIA"];
const LB = 150;

// vuelta 4: más grandes (150 px, glifo 78, rótulo 24 px) y más lentas (30 cuadros, escalonadas 4; a los lados ~20 px por
// cuadro, detrás de la cabeza ~45 con el desenfoque de la técnica). Arco más bajo (lados y 870, arriba y 690, detrás de
// la cara) para no rozar el pie de DELEGAR (~y 570). Entran y salen en ~4 cuadros creciendo (0,6 -> 1). Rótulos
// alternados abajo / arriba para que no se pisen; la que va adelante queda encima.
const qo = (u: number) => {
  const x = Math.min(1, Math.max(0, u));
  return 1 - (1 - x) * (1 - x);
};
export const Baldosas: React.FC<{f: number; t0: number; cada?: number; dur?: number}> = ({f, t0, cada = 4, dur = 30}) => (
  <>
    {[3, 2, 1, 0].map((i) => {
      const u = (f - (t0 + i * cada)) / dur;
      if (u < 0 || u > 1) return null;
      const s = Math.sin(Math.PI * u);
      const x = 50 + 980 * (u - 0.06 * Math.sin(2 * Math.PI * u));
      const vis = ss(Math.min(1, u / 0.14, (1 - u) / 0.14));
      const y = 870 - 180 * s;
      const k = 1 - 0.16 * s;
      const rot = -14 + 28 * u;
      const luz = Math.exp(-Math.pow((u - 0.18) / 0.12, 2)) + Math.exp(-Math.pow((u - 0.82) / 0.12, 2));
      const arriba = i % 2 === 1;
      return (
        <div key={i} style={{position: "absolute", left: x - LB / 2, top: y - LB / 2, width: LB, height: LB, transform: `scale(${k * (0.6 + 0.4 * vis)}) rotate(${rot}deg)`, opacity: vis, filter: vis < 1 ? `blur(${(1 - vis) * 8}px)` : undefined}}>
          <div style={{position: "absolute", left: -60, top: -60, width: LB + 120, height: LB + 120, borderRadius: "50%", background: "radial-gradient(circle, rgba(140,100,255,0.5), rgba(140,100,255,0) 65%)", opacity: 0.5 + 0.5 * luz}} />
          <Vidrio lado={LB} />
          <div style={{position: "absolute", left: 36, top: 32, filter: "drop-shadow(0 2px 3px rgba(35,5,95,0.6))"}}>
            <GlifoTarea k={i} tam={78} trazo={2.2} />
          </div>
          <div style={{position: "absolute", left: LB / 2, top: arriba ? -46 : LB + 10, transform: `translateX(-50%) rotate(${-rot}deg)`, fontFamily: MONO, fontWeight: 700, fontSize: 24, letterSpacing: "0.08em", color: "#F1EBFF", whiteSpace: "nowrap", padding: "4px 10px", borderRadius: 9, background: "rgba(25,16,62,0.8)", border: "1px solid rgba(200,178,255,0.55)", textShadow: "0 0 10px rgba(170,130,255,0.7)"}}>{TAREAS[i]}</div>
        </div>
      );
    })}
  </>
);

const CW = 268;
const CHh = 84;
const CU = 64; // cuadradito con el glifo
export const CHIPS = [
  {texto: "GUIONISTA", x: 65, y: 520},
  {texto: "EDITOR", x: 1015 - CW, y: 520},
  {texto: "TRAFFICKER", x: 150, y: 318},
  {texto: "ESTRATEGA", x: 930 - CW, y: 318},
];

export const Chips: React.FC<{f: number; entra: number[]; expertos: number; sale: number}> = ({f, entra, expertos, sale}) => (
  <>
    {CHIPS.map((c, i) => {
      const e = entra[i];
      if (f < e) return null;
      // vuelta 4: entra en 6 cuadros (antes 3) con freno parejo: crece 0,4 -> 1 y viaja 90 px desde la cabeza hacia su
      // lugar subiendo 26 px; opacidad en 3 cuadros; se abre en 5 (desde e+4) y asienta en e+7..e+13
      const lin = Math.min(1, Math.max(0, (f - e) / 6));
      const ue = qo(lin);
      const uo = qo((f - e - 4) / 5);
      const asienta = 1 + 0.06 * Math.sin(Math.PI * interpolate(f, [e + 7, e + 13], [0, 1], C));
      const izq = c.x < 540;
      const us = ss(interpolate(f, [sale + i * 0.5, sale + 5 + i * 0.5], [0, 1], C));
      const w = CHh + (CW - CHh) * uo;
      const left = izq ? c.x : c.x + CW - w; // se abren hacia el centro; el cuadradito queda del lado de afuera
      const ux = qo((f - expertos - i) / 5);
      const flota = Math.sin((f - e) / 11 + i) * 4;
      const luz = Math.exp(-Math.pow((f - e - 5) / 4, 2)) + 0.6 * Math.exp(-Math.pow((f - expertos - i - 3) / 4, 2));
      const g = 10;
      return (
        <div key={i} style={{position: "absolute", left: left + (izq ? -1 : 1) * 300 * us + (izq ? 1 : -1) * 90 * (1 - ue), top: c.y + flota + 26 * (1 - ue), width: w, height: CHh, transform: `scale(${(0.4 + 0.6 * ue) * asienta})`, transformOrigin: izq ? `${CHh / 2}px ${CHh / 2}px` : `${w - CHh / 2}px ${CHh / 2}px`, opacity: Math.min(1, lin * 2) * (1 - us), filter: `blur(${(1 - ue) * 4 + us * 14}px)`}}>
          {/* halo local del chip */}
          <div style={{position: "absolute", left: -60, top: -50, width: w + 120, height: CHh + 100, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(130,90,255,0.55), rgba(130,90,255,0) 66%)", opacity: 0.45 + 0.55 * luz}} />
          {/* rótulo EXPERTO con punto turquesa, arriba del chip */}
          <div style={{position: "absolute", left: izq ? 6 : undefined, right: izq ? undefined : 6, top: -36 + (1 - ux) * 8, display: "flex", flexDirection: izq ? "row" : "row-reverse", alignItems: "center", gap: 9, opacity: ux, whiteSpace: "nowrap"}}>
            <div style={{width: 11, height: 11, borderRadius: "50%", background: "#3FB69B", boxShadow: "0 0 12px #3FB69B, 0 0 4px #8FF0D6"}} />
            <span style={{fontFamily: MONO, fontWeight: 700, fontSize: 22, letterSpacing: "0.24em", color: "#E2D7FF", textShadow: "0 2px 8px rgba(0,0,0,0.85)"}}>EXPERTO</span>
          </div>
          <div style={{position: "absolute", inset: 0, ...vidrioOscuro(0.7 + 0.6 * luz, 20), overflow: "hidden"}}>
            <Reflejo radio={20} />
            <div style={{position: "absolute", left: izq ? CU + g * 2 + 2 : undefined, right: izq ? undefined : CU + g * 2 + 2, top: 0, height: CHh, display: "flex", alignItems: "center", fontFamily: "Poppins", fontWeight: 700, fontSize: 27, letterSpacing: "0.01em", color: "#F7F2FF", whiteSpace: "nowrap", opacity: interpolate(uo, [0.3, 1], [0, 1], C), transform: `translateX(${(1 - uo) * (izq ? -14 : 14)}px)`, textShadow: "0 0 12px rgba(170,130,255,0.55)"}}>{c.texto}</div>
          </div>
          {/* cuadradito de vidrio con el glifo, del lado de afuera */}
          <div style={{position: "absolute", left: izq ? g : w - g - CU, top: g}}>
            <Vidrio lado={CU} />
            <div style={{position: "absolute", left: 15, top: 15}}>
              <GlifoTarea k={i} tam={34} trazo={2.2} />
            </div>
          </div>
        </div>
      );
    })}
  </>
);

// arco: sube por la izquierda (TRAFFICKER -> GUIONISTA), pasa por arriba de la cabeza y baja por la derecha
// (EDITOR -> ESTRATEGA); los tramos que caen debajo de los chips quedan tapados por ellos
const XI = 65 + CW / 2;
const XD = 1015 - CW / 2;
const YB = 520;
const SEG: [number, number][][] = [
  [[XI, YB], [XI, 470], [284, 450], [284, 402]],
  [[284, 402], [300, 250], [780, 250], [796, 402]],
  [[796, 402], [796, 450], [XD, 470], [XD, YB]],
];
const PESO = [0.2, 0.6, 0.2];
const bez = (p: [number, number][], t: number): [number, number] => {
  const m = 1 - t;
  const a = m * m * m, b = 3 * m * m * t, c = 3 * m * t * t, d = t * t * t;
  return [a * p[0][0] + b * p[1][0] + c * p[2][0] + d * p[3][0], a * p[0][1] + b * p[1][1] + c * p[2][1] + d * p[3][1]];
};
const N = 100;
const PUNTOS = Array.from({length: N + 1}, (_, k) => {
  let q = k / N;
  for (let s = 0; s < 3; s++) {
    if (q <= PESO[s] + 1e-9 || s === 2) return bez(SEG[s], Math.min(1, q / PESO[s]));
    q -= PESO[s];
  }
  return bez(SEG[2], 1);
});

export const Arco: React.FC<{f: number; entra: number; sale: number; dur?: number}> = ({f, entra, sale, dur = 8}) => {
  if (f < entra) return null;
  const p = interpolate(f, [entra, entra + dur], [0, 1], {...C, easing: INOUT});
  const vs = interpolate(f, [sale, sale + 5], [0, 1], C);
  if (vs >= 1) return null;
  const n = Math.max(1, Math.round(p * N));
  const pts = PUNTOS.slice(0, n + 1).map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
  const [cx, cy] = PUNTOS[n];
  const cometa = p < 1 ? 1 : Math.max(0, 1 - (f - entra - dur) / 4);
  return (
    <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0, opacity: 1 - vs, filter: vs > 0 ? `blur(${vs * 8}px)` : undefined}}>
      <polyline points={pts} fill="none" stroke="rgba(185,160,255,0.4)" strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" style={{filter: "blur(6px)"}} />
      <polyline points={pts} fill="none" stroke="#D2C2FF" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" strokeDasharray="12 8" />
      <circle cx={XI} cy={YB} r={7} fill="#E7DDFF" style={{filter: "drop-shadow(0 0 6px #B79CFF)"}} />
      {p >= 1 ? <circle cx={XD} cy={YB} r={7} fill="#E7DDFF" style={{filter: "drop-shadow(0 0 6px #B79CFF)"}} /> : null}
      <circle cx={cx} cy={cy} r={24} fill="rgba(200,170,255,0.4)" opacity={cometa} style={{filter: "blur(8px)"}} />
      <circle cx={cx} cy={cy} r={8} fill="#FFFFFF" opacity={cometa} style={{filter: "drop-shadow(0 0 10px #D8C8FF)"}} />
    </svg>
  );
};
