// E6 (03/10/26): "que me ha permitido escalar a más de 50 negocios de servicios, coaching y consultoría".
// Objetos: un contador mecánico de rodillos (cerca de cámara) que gira hasta 50 y, detrás, la pared de 50 pantallitas
// (una por negocio, e6_pantallas.tsx) que se enciende en ola. Después la cámara recorre los tres grupos de izquierda a
// derecha: servicios (columnas 1-4), coaching (5-7) y consultoría (8-10); cada uno se adelanta con borde naranja.
// Tiempo: segundos de la voz. Escena del video entero: indice.ts (14,600-19,333; entra izq, sale arriba).
import React from "react";
import {AbsoluteFill} from "remotion";
import {C, FPS, GROT, clamp01, colorPal, eOut, eViaje, fv, lerp, smooth} from "../sis";
import {
  BORDE, Cable, Capa, Chispa, Cuerpo, Destello, Escena3D, Escenario, FY, Fase, Num, Obj, Piso, PropsEscena, Pt, Rotulo, Sombras, Sust, Svg,
  TrazoLuz, V3, Verbo, W, aCam, aMundo, bisagra, camA, camFases, dof, eLargo, entra, movDe, nar, proy, pulso, rnd, sacudon, useTiempo,
} from "../kit3d";
import {EstP, Muro, PY, SH, celda} from "./e6_pantallas";

// ---------- objetos ----------
const OC: Obj = {x: 330, y: 150, z: 0, ry: -12}; // contador
const OW: Obj = {x: -160, y: 90, z: -2300, ry: 8}; // pared de pantallas
// grupos de columnas: servicios 1-4, coaching 5-7, consultoría 8-10
const GX = [-540, 90, 630], GW = [700, 520, 520];
const grupo = (c: number) => (c <= 3 ? 0 : c <= 6 ? 1 : 2);
const TG = [17.05, 17.94, 18.51];
const GC: Obj[] = GX.map((x) => ({...pto(OW, [x, 0, 0]), ry: OW.ry}));
function pto(o: Obj, l: V3) {
  const p = aMundo(o, l);
  return {x: p[0], y: p[1], z: p[2]};
}

// ---------- cámara ----------
const CC0 = camA(OC, 1350, -6, 6, 0, -150), CC1 = camA(OC, 1300, -9, 6.6, 0, -150);
const CIN = {...CC0, tx: CC0.tx - 420, D: 1500, yaw: -2}; // entra izq: la cámara viene corriéndose a la derecha
const CW0 = {tx: 0, ty: -50, tz: -1100, D: 4500, yaw: -6, pitch: 6, roll: 0, P: 2800};
const CW1 = {...CW0, D: CW0.D * 0.975, yaw: CW0.yaw + 0.6};
const camG = (g: number, D: number, yaw: number, pitch: number, dx = 0) => ({...camA(GC[g], D, yaw, pitch, 0, -140), tx: GC[g].x + dx, tz: GC[g].z + 110});
const CG1a = camG(0, 1750, 12, 6, -20), CG1b = camG(0, 1700, 13.5, 6.5, 25);
const CG2a = camG(1, 1750, 11, 6, -20), CG2b = camG(1, 1700, 12.5, 6.5, 20);
const CG3a = camG(2, 1750, 10, 6, -20), CG3b = camG(2, 1690, 12, 6.6, 25);
const CG3c = {...CG3b, ty: CG3b.ty + 130, pitch: CG3b.pitch + 2}; // sale arriba: la cámara baja y el contenido sube
const FASES: Fase[] = [
  {t0: 14.6, t1: 14.89, a: CIN, b: CC0, e: eOut},
  {t0: 14.89, t1: 15.99, a: CC0, b: CC1, e: (x) => x},
  {t0: 15.99, t1: 16.5, a: CC1, b: CW0, e: eLargo},
  {t0: 16.5, t1: 16.8, a: CW0, b: CW1, e: (x) => x},
  {t0: 16.8, t1: 17.1, a: CW1, b: CG1a, e: eViaje, giro: -10, bache: 0.3, alabeo: 2.5},
  {t0: 17.1, t1: 17.48, a: CG1a, b: CG1b, e: (x) => x},
  {t0: 17.48, t1: 17.75, a: CG1b, b: CG2a, e: eViaje, giro: -8, bache: 0.2, alabeo: -2.5},
  {t0: 17.75, t1: 18.18, a: CG2a, b: CG2b, e: (x) => x},
  {t0: 18.18, t1: 18.45, a: CG2b, b: CG3a, e: eViaje, giro: -8, bache: 0.2, alabeo: 2.5},
  {t0: 18.45, t1: 19.07, a: CG3a, b: CG3b, e: (x) => x},
  {t0: 19.07, t1: 19.34, a: CG3b, b: CG3c, e: (x) => x * x},
];
export const camara = (t: number) => {
  const c = camFases(FASES, t);
  c.ty += sacudon(t, 15.97, 11);
  return c;
};
const objetos = (t: number): Obj[] => [OC, ...GC.map((g, i) => ({...g, z: g.z + dzG(t, i)}))];

// ---------- palabras ----------
const W1: W[] = [{s: "me", t: 14.84, fin: 14.93}, {s: "ha", t: 14.93, fin: 15.0}, {s: "permitido", t: 15.0, fin: 15.37}];
const W2: W[] = [{s: "escalar", t: 15.37, fin: 15.67}, {s: "a", t: 15.67, fin: 15.79}, {s: "más", t: 15.79, fin: 15.89}, {s: "de", t: 15.89, fin: 15.97}];
const W50: W = {s: "50", t: 15.97, fin: 16.45};
const WN: W = {s: "NEGOCIOS", t: 16.48, fin: 16.95};
const RG: {ws: W[]; n: W; dx: number}[] = [
  {ws: [{s: "de", t: 16.97, fin: 17.05}], n: {s: "SERVICIOS,", t: 17.05, fin: 17.62}, dx: -370},
  {ws: [], n: {s: "COACHING", t: 17.94, fin: 18.26}, dx: -315},
  {ws: [{s: "y", t: 18.29, fin: 18.5}], n: {s: "CONSULTORÍA", t: 18.51, fin: 19.22}, dx: -410},
];

// ---------- pared: ola de encendido y grupos ----------
// cada rótulo se apaga antes de que entre el siguiente (el 1 antes de salir de la zona)
const FIN_ROT = [17.6, 18.13, 99];
// la chispa entra por la pata izquierda y la ola corre de izquierda a derecha, de abajo hacia arriba (lo que se ve
// primero mientras la cámara se aleja; el centro queda detrás del contador hasta ~16,35)
const T_OLA = 16.16, DUR_OLA = 0.3;
const tLuz = (k: number) => {
  const {c, r} = celda(k);
  return T_OLA + 0.03 * c + 0.012 * (4 - r) + 0.008 * rnd(k);
};
const DZ = 170;
const dzG = (t: number, g: number) => DZ * entra(t, TG[g] - 0.04, 0.42);
// el grupo que suena queda encendido; los otros se apagan un poco (se lee la selección)
const activo = (g: number, t: number) => smooth(TG[g] - 0.08, TG[g] + 0.05, t) * (g < 2 ? 1 - smooth(TG[g + 1] - 0.08, TG[g + 1] + 0.05, t) : 1);
const dimG = (g: number, t: number) => 0.5 * smooth(TG[0] - 0.1, TG[0] + 0.05, t) * (1 - activo(g, t));
const estE6 = (t: number) => (k: number): EstP => {
  const {c} = celda(k), g = grupo(c);
  const tg = TG[g] - 0.04 + 0.03 * (c - (g === 0 ? 0 : g === 1 ? 4 : 7));
  return {
    tl: tLuz(k),
    dz: DZ * entra(t, tg, 0.42),
    dim: dimG(g, t),
    sel: 0,
    nar: t > TG[g] - 0.05 ? nar(t, RG[g].n) : 0,
    alto: 1 + 0.25 * eOut((t - TG[g]) / 0.3),
  };
};

// =====================================================================================
// CONTADOR mecánico de dos rodillos
// =====================================================================================
const KW = 640, KH = 440;
const VEN = [{x: 92, y: 62}, {x: 328, y: 62}];
const VW = 220, VH = 300, SP = 340;
const T_ARR = 15.37, T_50 = 15.97, T_PAL = 15.33;
const META = [15, 40]; // decenas: vuelta y media; unidades: cuatro vueltas
const posRod = (t: number, j: number) => {
  let p = META[j] * eLargo((t - T_ARR) / (T_50 - T_ARR));
  if (t > T_50) p += 0.09 * Math.exp(-(t - T_50) / 0.06) * Math.sin((t - T_50) * 70);
  return p;
};

const Contador: React.FC<{t: number; o: Obj; filtro?: string; op: number}> = ({t, o, filtro, op}) => {
  const sube = entra(t, 14.46, 0.42);
  const lev = bisagra(KH, 82 * (1 - sube));
  const borde = eOut((t - 14.62) / 0.35);
  const n = t > T_50 - 2 / FPS ? nar(t, W50) : 0;
  const golpe = pulso(t, T_50, 0.03, 0.25);
  const pal = entra(t, T_PAL, 0.25);
  const ang = posRod(t, 1) * 30 + t * 25; // engranaje
  const o1 = clamp01(sube * 3) * op;
  return (
    <>
      {/* espesor del cuerpo */}
      <Capa o={o} x={-KW / 2 + 10} y={-KH / 2 + 10} z={-30} w={KW} h={KH} extra={lev} filtro={filtro} op={o1}>
        <div style={{position: "absolute", inset: 0, borderRadius: 18, background: "#08090D", border: "2px solid #1E2029"}} />
      </Capa>
      {/* cuerpo */}
      <Capa o={o} x={-KW / 2} y={-KH / 2} w={KW} h={KH} extra={lev} filtro={filtro} op={o1}>
        <div style={{position: "absolute", inset: 0, borderRadius: 16, background: "linear-gradient(160deg, #1F2230 0%, #151720 55%, #0F1017 100%)"}} />
      </Capa>
      {/* rodillos */}
      <Capa o={o} x={-KW / 2} y={-KH / 2} z={4} w={KW} h={KH} extra={lev} filtro={filtro} op={o1}>
        <Svg w={KW} h={KH}>
          {VEN.map((w, j) => {
            const p = posRod(t, j);
            const v = (posRod(t + 0.5 / FPS, j) - posRod(t - 0.5 / FPS, j)) * SP;
            const bl = Math.min(42, Math.abs(v) * 0.16);
            const id = `e6r${j}_${Math.round(t * 3000)}`;
            const dig: React.ReactNode[] = [];
            for (let i = Math.floor(p) - 1; i <= Math.floor(p) + 2; i++) {
              const d = ((i % 10) + 10) % 10, yc = w.y + VH / 2 + (i - p) * SP;
              if (yc < w.y - SP / 2 - 100 || yc > w.y + VH + SP / 2 + 100) continue;
              dig.push(
                <g key={i}>
                  <path d={`M${w.x} ${yc - SP / 2}H${w.x + VW}`} stroke="#2A2D3A" strokeWidth={3} />
                  <text x={w.x + VW / 2} y={yc + 90} textAnchor="middle" fontFamily={GROT} fontSize={252} style={{fontVariationSettings: fv(100, 900)}}
                    fill={n > 0 ? colorPal(n, 0) : "#D8D9E1"}>{d}</text>
                </g>,
              );
            }
            return (
              <g key={j}>
                <clipPath id={`${id}c`}><rect x={w.x} y={w.y} width={VW} height={VH} rx={8} /></clipPath>
                {bl > 0.6 && <filter id={`${id}f`} x="-10%" y="-60%" width="120%" height="220%"><feGaussianBlur stdDeviation={`0 ${bl.toFixed(1)}`} /></filter>}
                <g clipPath={`url(#${id}c)`}>
                  <rect x={w.x} y={w.y} width={VW} height={VH} fill="#13141B" />
                  <g filter={bl > 0.6 ? `url(#${id}f)` : undefined} style={{filter: n > 0.02 ? `drop-shadow(0 0 ${14 * n}px rgba(248,96,21,${0.8 * n}))` : undefined}}>{dig}</g>
                </g>
              </g>
            );
          })}
        </Svg>
      </Capa>
      {/* sombreado de tambor: oscuro arriba y abajo, brillo en el medio */}
      <Capa o={o} x={-KW / 2} y={-KH / 2} z={8} w={KW} h={KH} extra={lev} filtro={filtro} op={o1}>
        {VEN.map((w, j) => (
          <div key={j} style={{position: "absolute", left: w.x, top: w.y, width: VW, height: VH, borderRadius: 8,
            background: "linear-gradient(180deg, rgba(0,0,0,0.92) 0%, rgba(0,0,0,0.4) 17%, rgba(255,255,255,0.06) 47%, rgba(0,0,0,0.0) 60%, rgba(0,0,0,0.45) 84%, rgba(0,0,0,0.94) 100%)"}} />
        ))}
      </Capa>
      {/* frente: bisel con ventanas, tornillos, regla, engranaje y palanca */}
      <Capa o={o} x={-KW / 2} y={-KH / 2} z={14} w={KW} h={KH} extra={lev} filtro={filtro} op={o1}>
        <Svg w={KW} h={KH}>
          <defs>
            <linearGradient id="e6bisel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#2C2F3D" /><stop offset="0.5" stopColor="#1C1E28" /><stop offset="1" stopColor="#14151D" /></linearGradient>
          </defs>
          <path fillRule="evenodd" fill="url(#e6bisel)" opacity={borde}
            d={`M16 0H${KW - 16}Q${KW} 0 ${KW} 16V${KH - 16}Q${KW} ${KH} ${KW - 16} ${KH}H16Q0 ${KH} 0 ${KH - 16}V16Q0 0 16 0Z${VEN.map((w) => `M${w.x} ${w.y}H${w.x + VW}V${w.y + VH}H${w.x}Z`).join("")}`} />
          <rect x={1} y={1} width={KW - 2} height={KH - 2} rx={16} fill="none" stroke={BORDE} strokeWidth={2} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - borde} />
          {VEN.map((w, j) => (
            <g key={j} opacity={borde}>
              <path d={`M${w.x - 2} ${w.y + VH}V${w.y - 2}H${w.x + VW + 2}`} stroke="#0A0B10" strokeWidth={4} fill="none" />
              <path d={`M${w.x + VW + 2} ${w.y - 2}V${w.y + VH + 2}H${w.x - 2}`} stroke="#3C3F50" strokeWidth={2} fill="none" />
              {/* ranura de lectura: marcas a los costados del centro */}
              <path d={`M${w.x - 14} ${w.y + VH / 2}h8M${w.x + VW + 6} ${w.y + VH / 2}h8`} stroke={n > 0.05 ? C.naranja : C.gris} strokeWidth={3} />
            </g>
          ))}
          {/* tornillos */}
          {[[26, 26], [KW - 26, 26], [26, KH - 26], [KW - 26, KH - 26]].map(([x, y], j) => (
            <g key={j} opacity={borde} transform={`translate(${x} ${y}) rotate(${20 + j * 50 + 160 * eOut((t - 14.75 - j * 0.05) / 0.3)})`}>
              <circle r={9} fill="#232633" stroke="#4A4D5C" strokeWidth={1.4} />
              <path d="M-5 0H5" stroke="#0E0F15" strokeWidth={2.4} />
            </g>
          ))}
          {/* escala vertical a la izquierda y regla abajo (decorado) */}
          {Array.from({length: 11}, (_, k) => {
            const ap = eOut((t - 14.78 - k * 0.025) / 0.2);
            const y = VEN[0].y + 10 + k * 28;
            return <path key={k} d={`M${54 + (k % 5 === 0 ? 0 : 10)} ${y}H74`} stroke={C.gris} strokeWidth={1.4} opacity={ap} />;
          })}
          {Array.from({length: 24}, (_, k) => {
            const ap = eOut((t - 14.86 - k * 0.018) / 0.2);
            const x = VEN[0].x + k * 20, may = k % 5 === 0;
            return (
              <g key={k} opacity={ap}>
                <path d={`M${x} ${KH - 58}v${may ? 14 : 7}`} stroke={C.gris} strokeWidth={1.4} />
                {may && <Num x={x} y={KH - 24} s={String(k * 2)} size={16} al="middle" />}
              </g>
            );
          })}
          {/* engranaje que gira con los rodillos */}
          <g transform={`translate(${KW - 46} 132) rotate(${ang})`} opacity={borde}>
            <path d={Array.from({length: 12}, (_, k) => {
              const a0 = (k / 12) * Math.PI * 2, a1 = a0 + Math.PI / 12;
              const p = (a: number, r: number) => `${(Math.cos(a) * r).toFixed(1)} ${(Math.sin(a) * r).toFixed(1)}`;
              return `${k ? "L" : "M"}${p(a0, 28)}L${p(a0 + 0.08, 34)}L${p(a1 - 0.08, 34)}L${p(a1, 28)}`;
            }).join("") + "Z"} fill="#2A2D3A" stroke="#55586A" strokeWidth={1.4} />
            <circle r={9} fill="#14151D" stroke="#55586A" strokeWidth={1.4} />
            <path d="M0 -9V-26" stroke={t > T_ARR && t < T_50 + 0.1 ? C.naranja : "#55586A"} strokeWidth={3} />
          </g>
          {/* palanca: baja en "escalar" y arranca los rodillos */}
          <g transform={`translate(${KW - 46} 300) rotate(${lerp(-38, 32, pal)})`} opacity={borde}>
            <path d="M0 0V-74" stroke="#55586A" strokeWidth={8} strokeLinecap="round" />
            <circle cy={-78} r={14} fill={t > T_PAL && t < T_50 + 0.3 ? C.naranja : "#C9CCD8"}
              style={{filter: t > T_PAL && t < T_50 + 0.3 ? "drop-shadow(0 0 8px rgba(248,96,21,0.6))" : undefined}} />
            <circle r={12} fill="#1E2029" stroke="#55586A" strokeWidth={2} />
          </g>
          {/* chispa del golpe en la junta de los rodillos */}
          {golpe > 0.01 && (
            <>
              <Chispa x={KW / 2 - 4} y={VEN[0].y + VH / 2} k={1.25} op={golpe} />
              {Array.from({length: 12}, (_, j) => {
                const u = (t - T_50) / 0.34;
                if (u <= 0 || u >= 1) return null;
                const a = (j / 12) * Math.PI * 2 + 0.3, v = 90 + 110 * rnd(j + 4);
                return <circle key={j} cx={KW / 2 - 4 + Math.cos(a) * v * u} cy={VEN[0].y + VH / 2 + Math.sin(a) * v * u + 80 * u * u} r={3 * (1 - u)} fill="#FFB27F" />;
              })}
            </>
          )}
        </Svg>
        <Destello op={golpe} />
      </Capa>
      {/* vidrio */}
      <Capa o={o} x={-KW / 2} y={-KH / 2} z={18} w={KW} h={KH} extra={lev} filtro={filtro} op={o1 * borde}>
        {VEN.map((w, j) => (
          <div key={j} style={{position: "absolute", left: w.x, top: w.y, width: VW, height: VH, borderRadius: 8,
            background: "linear-gradient(115deg, rgba(255,255,255,0) 30%, rgba(255,255,255,0.07) 38%, rgba(255,255,255,0) 52%)"}} />
        ))}
      </Capa>
      <Capa o={o} x={-KW / 2} y={KH / 2 + 26} w={300} h={30} filtro={filtro} op={clamp01(sube * 2) * op}>
        <Svg w={300} h={30}><Num x={0} y={18} s="fig. 01" size={16} /></Svg>
      </Capa>
    </>
  );
};

// marco naranja que se dibuja alrededor de un grupo (en una Capa del grupo)
const MarcoG: React.FC<{t: number; g: number; filtro?: string}> = ({t, g, filtro}) => {
  const tg = TG[g];
  if (t < tg - 0.02) return null;
  const w = GW[g] + 36, h = 5 * PY - 20 + 36;
  const x0 = GX[g] - w / 2, y0 = -264 - SH / 2 - 18;
  const pts: Pt[] = [[w / 2, 0], [w, 0], [w, h], [0, h], [0, 0], [w / 2, 0]];
  const fl = pulso(t, tg + 0.3, 0.05, 0.3);
  return (
    <Capa o={OW} x={x0} y={y0} z={dzG(t, g) + 6} w={w} h={h} filtro={filtro}>
      <Svg w={w} h={h}>
        <TrazoLuz pts={pts} t0={tg} dur={0.3} w={3} k={0.7} />
        {fl > 0.02 && <rect x={0} y={0} width={w} height={h} fill="none" stroke={C.naranja} strokeWidth={5} opacity={fl * 0.6} style={{filter: "blur(4px)"}} />}
        {[[0, 0], [w, 0], [0, h], [w, h]].map(([x, y], j) => (
          <path key={j} d={`M${x + (x ? -22 : 22)} ${y}H${x}V${y + (y ? -22 : 22)}`} stroke={C.naranja} strokeWidth={5} fill="none" opacity={smooth(tg + 0.2, tg + 0.3, t)} />
        ))}
      </Svg>
    </Capa>
  );
};

// barrido de luz cálida detrás de las pantallas: acompaña el frente de la ola (se ve entre pantalla y pantalla)
const Barrido: React.FC<{t: number; filtro?: string}> = ({t, filtro}) => {
  const u = (t - T_OLA) / DUR_OLA;
  const xb = lerp(0, 1840 + 40, clamp01(u));
  const op = smooth(-0.15, 0.05, u) * (1 - smooth(0.95, 1.5, u));
  return (
    <Capa o={OW} x={-920} y={-350} z={-10} w={1840} h={700} filtro={filtro} op={op}>
      <div style={{position: "absolute", inset: 0, overflow: "hidden"}}>
      <div style={{position: "absolute", left: xb - 240, top: 0, width: 260, height: 700,
        background: "linear-gradient(90deg, rgba(255,120,50,0) 0%, rgba(255,140,70,0.55) 70%, rgba(255,214,184,0.9) 92%, rgba(255,140,70,0) 100%)", filter: "blur(10px)"}} />
      <div style={{position: "absolute", left: 0, top: 0, width: Math.max(0, xb - 220), height: 700,
        background: "rgba(255,140,70,0.08)", filter: "blur(6px)"}} />
      </div>
    </Capa>
  );
};

// =====================================================================================
// MUNDO
// =====================================================================================
const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  // el contador se apaga cuando la cámara se va a la pared (no deja manchón al pasar al lado)
  const opC = 1 - smooth(16.86, 17.0, t);
  // cambio de foco: mientras la cámara se aleja, el foco pasa del contador a la pared (la ola se ve nítida y brillante)
  const OWc = {...OW, x: GC[1].x, z: GC[1].z};
  const rk = smooth(16.08, 16.36, t) * (1 - smooth(16.8, 17.0, t));
  const kF = lerp(1, (0.94 * aCam(c, [OWc.x, OWc.y, OWc.z])[2]) / c.D, rk);
  const fC = [dof(c, OC, kF), `brightness(${(1 - 0.55 * smooth(16.8, 16.9, t)).toFixed(3)})`].filter(Boolean).join(" ");
  const fW = dof(c, OWc, kF);
  const finFrase = smooth(16.8, 16.9, t); // lo de la primera mitad se apaga antes de "de servicios"
  const est = estE6(t);
  // cable del contador a la pared
  const wc = pto(OW, [0, 0, 0]);
  const wa = aMundo(OW, [-880, FY - OW.y, 250]), wb = aMundo(OW, [-880, FY - OW.y, 70]);
  const cam1: V3[] = [[OC.x, FY, OC.z - 60], [OC.x, FY, wa[2]], [wa[0], FY, wa[2]], wb];
  const ok1 = cam1.every((p) => aCam(c, p)[2] > 150);
  // cable por delante de la pared, de grupo en grupo, y subida al grupo 3
  const yl = FY - OW.y;
  const cam2: V3[] = [aMundo(OW, [GX[0], yl, 90]), aMundo(OW, [GX[1], yl, 90]), aMundo(OW, [GX[2], yl, 90])];
  const ok2 = cam2.every((p) => aCam(c, p)[2] > 150);
  const subidas = GX.map((x, g) => [proy(c, aMundo(OW, [x, yl, 90])), proy(c, aMundo(OW, [x, 264 + SH / 2, dzG(t, g)]))] as Pt[]);
  const cuerpos: Cuerpo[] = [
    {o: OC, x0: -KW / 2, x1: KW / 2, yb: KH / 2, op: clamp01(entra(t, 14.46, 0.42) * 2) * opC},
    {o: OW, x0: -920, x1: 920, yb: 264 + SH / 2, op: 1},
  ];
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} marcas={[{o: OC, t: 14.66}, {o: {...OW, x: wc.x, z: wc.z}, t: 16.1}]} />
        <Sombras c={c} items={cuerpos} />
        {ok1 && <Cable t={t} pts={cam1.map((p) => proy(c, p))} t0={15.9} dib={[15.96, 0.16]} chispa={[15.99, T_OLA - 15.99]} />}
        {ok2 && <Cable t={t} pts={cam2.map((p) => proy(c, p))} t0={18.58} dib={[18.6, 0.26]} chispa={[18.7, 0.3]} />}
        {t > 18.7 && subidas.map((s, g) => <TrazoLuz key={g} pts={s} t0={18.76 + g * 0.11} dur={0.1} w={2.2} k={0.5} />)}
      </svg>
      <Escenario c={c}>
        {t > T_OLA - 0.05 && t < T_OLA + DUR_OLA + 0.3 && <Barrido t={t} filtro={fW} />}
        <Muro t={t} o={OW} filtro={fW} est={est} fig="fig. 02" />
        {[0, 1, 2].map((g) => <MarcoG key={g} t={t} g={g} filtro={fW} />)}
        {RG.map((r, g) => (
          <Capa key={g} o={OW} x={GX[g] + r.dx} y={-264 - SH / 2 - 290} z={dzG(t, g) + 40} w={1000} h={260} filtro={fW}
            op={t > r.n.t - 0.6 ? 1 - smooth(FIN_ROT[g], FIN_ROT[g] + 0.08, t) : 0}>
            <Rotulo t={t} ws={r.ws} n={r.n} cursorHasta={r.n.t} nSize={84} vSize={56} yv={70} yn={200} />
          </Capa>
        ))}
        {opC > 0.004 && <Contador t={t} o={OC} filtro={fC} op={opC} />}
      </Escenario>
      {/* "me ha permitido / escalar a más de" y NEGOCIOS: arriba, dentro de la zona segura */}
      {finFrase < 1 && (
        <div style={{position: "absolute", inset: 0, opacity: 1 - finFrase}}>
          <Verbo t={t} ws={W1} x={88} y={334} size={50} cursorHasta={15.35} />
          <Verbo t={t} ws={W2} x={88} y={400} size={50} cursorHasta={15.97} />
          {t > WN.t - 0.1 && <Sust t={t} w={WN} x={82} y={548} size={132} wdth={112} />}
        </div>
      )}
    </AbsoluteFill>
  );
};

export const E6: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc)} />;
};
