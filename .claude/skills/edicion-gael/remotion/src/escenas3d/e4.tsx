// E4 (03/10/26, tanda 2): "tú dedícate a tus clientes y yo me voy a dedicar a poder".
// Dos mesas en el piso. A la izquierda, la del cliente: una videollamada 2x2 con sus clientes (el borde naranja de quien
// habla salta de un recuadro a otro, ondas de audio). Un camino de luz por el piso lleva a la derecha, a la mesa de Persona:
// un lienzo de trabajo vacío donde el cursor naranja arrastra un marco punteado del tamaño de la hoja de E5; la cámara
// empuja hacia el marco y la salida "adentro" cae en el guion de E5. Tiempo: segundos de la voz.
import React from "react";
import {AbsoluteFill} from "remotion";
import {Chispa, Pt, TrazoLuz} from "../comp";
import {C, clamp01, eInOut, eOut, eViaje, smooth} from "../sis";
import {
  BORDE, Cam, Capa, Cuerpo, Destello, Escena3D, Escenario, FY, Fase, Num, Obj, PANEL, Piso, PropsEscena, Sombras, Sust, Svg, V3, Verbo, W,
  aCam, aMundo, bisagra, camA, camFases, dof, enPant, entra, movDe, proy, pulso, res, rnd, sacudon, useTiempo,
} from "../kit3d";
import {CursorM, Mesa, PasoC} from "./e3_objetos";

// ---------- objetos: videollamada del cliente (izquierda, adelante) y lienzo de Persona (derecha, atrás) ----------
const OT: Obj = {x: -400, y: 0, z: 0, ry: 12};
const OC: Obj = {x: 1500, y: -60, z: -1100, ry: -10};
const objetos = (_t: number) => [OT, OC];

// ---------- tiempos ----------
const T_SUBE_T = 6.98; // la videollamada se levanta del piso (a mitad de camino en el primer cuadro)
const T_REC = 7.08; // los recuadros entran de a uno
const HABLA: [number, number][] = [[7.14, 0], [7.3, 1], [7.56, 3], [7.92, 2], [8.14, 0]]; // (segundo, recuadro que habla)
const T_CLI = 7.9; // CLIENTES: destello en los cuatro recuadros
const T_VIAJE = 8.18, T_LLEGA = 8.48;
const T_CAM0 = 8.08, D_CAM = 0.38; // la luz recorre el camino del piso
const T_SUBE_C = 8.3; // el lienzo de Persona se levanta
const T_YO = 8.56;
const T_PRESS = 9.0, T_SUELTA = 9.36; // el cursor arrastra el marco
const T_EMPUJE = 9.58;

// ---------- cámara ----------
const CT0 = camA(OT, 1580, 5, 6, 0, -190), CT1 = camA(OT, 1530, 7, 6.6, 0, -190);
// entra "der": la cámara viene de la derecha (el contenido se mueve a la derecha, como la salida de E3)
const CIN: Cam = {...camA(OT, 1700, 2, 7, 1.5, -190), tx: OT.x + 430};
const CC0 = camA(OC, 1800, -5, 6, 0, -110), CC1 = camA(OC, 1750, -7, 6.5, 0, -110);
// empuje final: casi de frente al marco y con su centro en el centro de la zona (el zoom de la salida crece desde ahí)
const CP = camA(OC, 940, 3, 1.5, 0, 0);
const FASES: Fase[] = [
  {t0: 7.067, t1: 7.36, a: CIN, b: CT0, e: eOut},
  {t0: 7.36, t1: T_VIAJE, a: CT0, b: CT1, e: (x) => x},
  {t0: T_VIAJE, t1: T_LLEGA, a: CT1, b: CC0, e: eViaje, giro: -15, bache: 0.5, alabeo: 2.5},
  {t0: T_LLEGA, t1: T_EMPUJE, a: CC0, b: CC1, e: (x) => x},
  {t0: T_EMPUJE, t1: 9.967, a: CC1, b: CP, e: (x) => x * x},
];
const camara = (t: number) => {
  const c = camFases(FASES, t);
  c.ty += sacudon(t, T_YO, 8);
  return c;
};

// ---------- palabras (medidas en la voz: "tú" suena 7,14; "clientes" 7,88-8,18; "y" 8,24; "yo" 8,56; "poder" 9,58) ----------
const NTU: W = {s: "TÚ", t: 7.14, fin: 7.24};
const WDT: W[] = [{s: "dedícate", t: 7.22, fin: 7.56}, {s: "a", t: 7.58, fin: 7.66}, {s: "tus", t: 7.68, fin: 7.84}];
const NCL: W = {s: "CLIENTES", t: 7.88, fin: 8.18};
const WY: W[] = [{s: "y", t: 8.24, fin: 8.34}];
const NYO: W = {s: "YO", t: 8.56, fin: 8.72};
const WME: W[] = [
  {s: "me", t: 8.74, fin: 8.82}, {s: "voy", t: 8.82, fin: 8.9}, {s: "a", t: 8.9, fin: 8.94}, {s: "dedicar", t: 8.94, fin: 9.18},
  {s: "a", t: 9.2, fin: 9.32}, {s: "poder", t: 9.58, fin: 9.92},
];

// =====================================================================================
// VIDEOLLAMADA: 2x2 recuadros con siluetas; el borde naranja de quien habla salta; ondas de audio
// =====================================================================================
const LW = 820, LH = 560, TW = 386, TH = 204;
const TILES: Pt[] = [[18, 56], [416, 56], [18, 272], [416, 272]];
const FONDOS = ["#1C1F2B", "#221F2B", "#1A2029", "#23222D"];
const quien = (t: number) => {
  let q = HABLA[0];
  for (const h of HABLA) if (t >= h[0]) q = h;
  return q;
};

const Recuadro: React.FC<{t: number; j: number}> = ({t, j}) => {
  const t0 = T_REC + 0.045 * j;
  if (t < t0) return null;
  const s = res((t - t0) / 0.3), op = clamp01((t - t0) / 0.06);
  const [th, k] = quien(t);
  const habla = k === j && t >= HABLA[0][0];
  const [x, y] = TILES[j];
  const cx = TW / 2 + (rnd(j + 3) - 0.5) * 50, cy = 82 + rnd(j + 7) * 10, r = 31 + rnd(j + 11) * 6;
  const resp = Math.sin(t * 2.6 + j * 1.7) * 2.5; // respiran
  const sil = habla ? "#4C5168" : "#373B4D";
  const fl = t > T_CLI - 0.2 ? pulso(t, T_CLI + 0.04 * j, 0.04, 0.24) : 0;
  const salto = habla ? pulso(t, th + 0.03, 0.03, 0.16) : 0;
  const ab = habla ? eOut((t - th) / 0.1) : 0;
  return (
    <g opacity={op} transform={`translate(${x + TW / 2} ${y + TH / 2}) scale(${s}) translate(${-TW / 2} ${-TH / 2})`}>
      <rect width={TW} height={TH} rx={7} fill={FONDOS[j]} />
      {/* ondas de audio desde la cabeza de quien habla */}
      {habla && [0, 1, 2].map((m) => {
        const ph = (((t - th) / 0.42 + m / 3) % 1 + 1) % 1;
        return <circle key={m} cx={cx} cy={cy + resp} r={r + 6 + 40 * ph} fill="none" stroke={C.naranja} strokeWidth={2.5} opacity={0.5 * (1 - ph) * ab} />;
      })}
      <g transform={`translate(0 ${resp})`}>
        <circle cx={cx} cy={cy} r={r} fill={sil} />
        <path d={`M${cx - 88} ${TH}C${cx - 88} ${cy + 66} ${cx - 50} ${cy + 46} ${cx} ${cy + 46}C${cx + 50} ${cy + 46} ${cx + 88} ${cy + 66} ${cx + 88} ${TH}Z`} fill={sil} />
      </g>
      {/* nombre: barra gris; micrófono: barras naranja que suben y bajan si habla */}
      <rect x={10} y={TH - 32} width={92 + rnd(j + 19) * 50} height={22} rx={11} fill="rgba(8,9,14,0.55)" />
      <rect x={22} y={TH - 26} width={66 + rnd(j + 19) * 50} height={10} rx={5} fill="#8A8D9C" opacity={0.75} />
      {habla
        ? [0, 1, 2, 3].map((i) => {
          const h = 6 + 16 * Math.abs(Math.sin(t * 17 + i * 1.3 + j));
          return <rect key={i} x={TW - 48 + i * 8} y={34 - h} width={5} height={h} rx={2} fill={C.naranja} style={{filter: "drop-shadow(0 0 4px rgba(248,96,21,0.8))"}} />;
        })
        : <g opacity={0.8}>
          <rect x={TW - 36} y={14} width={8} height={14} rx={4} fill="#6F7282" />
          <path d={`M${TW - 41} 24a9 9 0 0 0 18 0M${TW - 32} 33v4`} fill="none" stroke="#6F7282" strokeWidth={2} />
        </g>}
      {/* borde de quien habla (salta con un destello) y destello de CLIENTES en los cuatro */}
      {habla && <rect x={2} y={2} width={TW - 4} height={TH - 4} rx={6} fill="none" stroke={C.naranja} strokeWidth={4 + 3 * salto}
        opacity={ab} style={{filter: `drop-shadow(0 0 ${6 + 10 * salto}px rgba(248,96,21,0.85))`}} />}
      {fl > 0.01 && <rect x={1} y={1} width={TW - 2} height={TH - 2} rx={7} fill={C.naranja} fillOpacity={0.14 * fl} stroke="#FFD9C0" strokeWidth={3}
        opacity={fl} style={{filter: "drop-shadow(0 0 10px rgba(248,96,21,0.9))"}} />}
    </g>
  );
};

const Llamada: React.FC<{t: number}> = ({t}) => {
  const vivo = 0.55 + 0.45 * Math.sin(t * 9);
  return (
    <>
      <div style={{position: "absolute", inset: 0, background: PANEL, border: `2px solid ${BORDE}`, borderRadius: 10}} />
      <Svg w={LW} h={LH}>
        {[22, 42, 62].map((x, j) => <circle key={j} cx={x} cy={28} r={6} fill="#3A3D4C" />)}
        <rect x={96} y={23} width={150} height={10} rx={5} fill="#4A4D5C" />
        <circle cx={LW - 136} cy={28} r={5} fill="#C9CCD8" opacity={vivo} />
        <rect x={LW - 122} y={23} width={46} height={10} rx={5} fill="#4A4D5C" />
        <rect x={LW - 66} y={23} width={46} height={10} rx={5} fill="#4A4D5C" />
        {TILES.map((_, j) => <Recuadro key={j} t={t} j={j} />)}
        {/* controles: micrófono, cámara, compartir, más, colgar (dibujos, sin letras) */}
        {[0, 1, 2, 3, 4].map((i) => {
          const x = LW / 2 + (i - 2) * 58, y = 520;
          const op = clamp01((t - (T_REC + 0.2 + 0.03 * i)) / 0.1);
          return (
            <g key={i} opacity={op} transform={`translate(${x} ${y})`}>
              <circle r={20} fill={i === 4 ? "#3A2A22" : "#232634"} stroke={BORDE} strokeWidth={2} />
              {i === 0 && <><rect x={-4} y={-10} width={8} height={13} rx={4} fill="#8A8D9C" /><path d="M-8 0a8 8 0 0 0 16 0M0 8v4" fill="none" stroke="#8A8D9C" strokeWidth={2} /></>}
              {i === 1 && <><rect x={-10} y={-6} width={13} height={12} rx={2} fill="#8A8D9C" /><path d="M4 -1L10 -5V5L4 1Z" fill="#8A8D9C" /></>}
              {i === 2 && <><rect x={-10} y={-7} width={20} height={14} rx={2} fill="none" stroke="#8A8D9C" strokeWidth={2} /><path d="M0 4V-3M-3 0L0 -3L3 0" fill="none" stroke="#8A8D9C" strokeWidth={2} /></>}
              {i === 3 && [-6, 0, 6].map((d) => <circle key={d} cx={d} cy={0} r={2.2} fill="#8A8D9C" />)}
              {i === 4 && <rect x={-10} y={-3} width={20} height={6} rx={3} fill="#C98A6A" />}
            </g>
          );
        })}
      </Svg>
    </>
  );
};

const Videollamada: React.FC<{t: number; filtro?: string; rot: number}> = ({t, filtro, rot}) => {
  const sube = entra(t, T_SUBE_T, 0.42);
  const levanta = bisagra(LH, 82 * (1 - sube));
  return (
    <>
      <Capa o={OT} x={-LW / 2 + 22} y={-LH / 2 - 18} z={-26} w={LW} h={LH} extra={levanta} filtro={filtro} op={clamp01(sube * 3)}>
        <div style={{position: "absolute", inset: 0, background: "#1A1C26", border: `2px solid ${BORDE}`, borderRadius: 10, opacity: 0.7}} />
      </Capa>
      <Capa o={OT} x={-LW / 2} y={-LH / 2} w={LW} h={LH} extra={levanta} filtro={filtro} op={clamp01(sube * 3)}>
        <Llamada t={t} />
        <Destello op={pulso(t, T_CLI, 0.04, 0.22) * 0.6} />
      </Capa>
      {/* rótulo anclado: TÚ dedícate a tus / CLIENTES */}
      <Capa o={OT} x={-410} y={-620} z={40} w={900} h={330} filtro={filtro} op={rot}>
        <Sust t={t} w={NTU} x={-3} y={150} size={150} wdth={120} />
        <Verbo t={t} ws={WDT} x={262} y={150} size={52} cursorHasta={7.86} />
        <Sust t={t} w={NCL} x={-3} y={296} size={128} wdth={112} />
      </Capa>
      <Capa o={OT} x={-LW / 2} y={LH / 2 + 18} w={300} h={30} filtro={filtro} op={clamp01(sube * 2)}>
        <Svg w={300} h={30}><Num x={0} y={18} s="fig. 01" size={16} /></Svg>
      </Capa>
    </>
  );
};

// =====================================================================================
// LIENZO DE PERSONA: plano de trabajo vacío con reglas; el cursor naranja arrastra un marco punteado de 540 x 700
// =====================================================================================
const KW = 720, KH = 890, KY = -470; // lienzo: x local -360..360, y local -470..420
const MX0 = 90, MY0 = 120, MX1 = 630, MY1 = 820; // marco (en coordenadas del lienzo): centro = centro del objeto
const enLienzo = (x: number, y: number): V3 => aMundo(OC, [x - KW / 2, y + KY, 4]);
const PASOS: PasoC[] = [
  {p: enLienzo(560, 640), t: 8.62},
  {p: enLienzo(MX0, MY0), t: T_PRESS},
  {p: enLienzo(MX1, MY1), t: T_SUELTA},
  {p: enLienzo(MX1 + 70, MY1 + 40), t: 9.64, clic: false},
];
const uArr = (t: number) => (t < T_PRESS ? 0 : eInOut((t - T_PRESS) / (T_SUELTA - T_PRESS - 0.04)));

const Lienzo: React.FC<{t: number}> = ({t}) => {
  const u = uArr(t);
  const cx = MX0 + (MX1 - MX0) * u, cy = MY0 + (MY1 - MY0) * u;
  const arrastra = t >= T_PRESS && t < T_SUELTA;
  const suelto = t >= T_SUELTA - 0.04;
  const flash = pulso(t, T_SUELTA, 0.03, 0.22);
  const emp = smooth(T_EMPUJE - 0.04, T_EMPUJE + 0.2, t);
  const nar = arrastra ? 1 : Math.max(flash, emp);
  const col = nar > 0.5 ? C.naranja : "#F3EFEA";
  const manijas: Pt[] = [[MX0, MY0], [(MX0 + MX1) / 2, MY0], [MX1, MY0], [MX1, (MY0 + MY1) / 2], [MX1, MY1], [(MX0 + MX1) / 2, MY1], [MX0, MY1], [MX0, (MY0 + MY1) / 2]];
  const reg = "#181A23";
  return (
    <>
      <div style={{position: "absolute", inset: 0, background: PANEL, border: `2px solid ${BORDE}`, borderRadius: 8,
        backgroundImage: "radial-gradient(circle, #2F3244 1.5px, rgba(0,0,0,0) 1.9px)", backgroundSize: "30px 30px", backgroundPosition: "15px 15px"}} />
      <Svg w={KW} h={KH}>
        {/* reglas: izquierda y abajo, con el cero en la esquina del marco */}
        <rect x={0} y={0} width={30} height={KH} fill={reg} />
        <rect x={0} y={KH - 30} width={KW} height={30} fill={reg} />
        {Array.from({length: 87}, (_, k) => {
          const v = -110 + k * 10, y = MY0 + v;
          if (y < 4 || y > KH - 34) return null;
          const L = v % 100 === 0 ? 14 : v % 50 === 0 ? 9 : 5;
          return (
            <g key={`v${k}`}>
              <path d={`M${30 - L} ${y}H30`} stroke="#6F7282" strokeWidth={1.2} />
              {v % 100 === 0 && <Num x={3} y={y + 13} s={String(v)} size={11} />}
            </g>
          );
        })}
        {Array.from({length: 70}, (_, k) => {
          const v = -80 + k * 10, x = MX0 + v;
          if (x < 34 || x > KW - 4) return null;
          const L = v % 100 === 0 ? 14 : v % 50 === 0 ? 9 : 5;
          return (
            <g key={`h${k}`}>
              <path d={`M${x} ${KH - 30}v${L}`} stroke="#6F7282" strokeWidth={1.2} />
              {v % 100 === 0 && <Num x={x + 3} y={KH - 6} s={String(v)} size={11} />}
            </g>
          );
        })}
        {t >= T_PRESS && (
          <>
            {/* las reglas marcan lo que mide el marco */}
            <rect x={0} y={MY0} width={30} height={cy - MY0} fill={C.naranja} opacity={0.3} />
            <rect x={MX0} y={KH - 30} width={cx - MX0} height={30} fill={C.naranja} opacity={0.3} />
            <path d={`M0 ${cy}H30M${cx} ${KH - 30}V${KH}`} stroke={C.naranja} strokeWidth={2} />
            {/* el marco punteado: hormigas que corren */}
            <rect x={MX0} y={MY0} width={cx - MX0} height={cy - MY0} fill={C.naranja} fillOpacity={0.035} />
            <rect x={MX0} y={MY0} width={cx - MX0} height={cy - MY0} fill="none" stroke={col} strokeWidth={3 + 1.5 * emp} strokeDasharray="16 10"
              strokeDashoffset={-t * 70} style={{filter: nar > 0.5 ? `drop-shadow(0 0 ${5 + 8 * Math.max(flash, emp)}px rgba(248,96,21,0.85))` : "drop-shadow(0 0 3px rgba(255,248,240,0.25))"}} />
            <Num x={cx - 6} y={cy + 30} s={`${Math.round(cx - MX0)} × ${Math.round(cy - MY0)}`} size={18} al="end" color={arrastra ? C.naranja : C.gris} w={500} />
            {arrastra && <Chispa x={cx} y={cy} k={0.55} />}
          </>
        )}
        {suelto && manijas.map(([x, y], j) => {
          const s = res((t - T_SUELTA - 0.02 * j) / 0.25);
          return s > 0 ? <rect key={j} x={x - 7 * s} y={y - 7 * s} width={14 * s} height={14 * s} fill="#F3EFEA" stroke={C.naranja} strokeWidth={2} /> : null;
        })}
      </Svg>
    </>
  );
};

const MesaCris: React.FC<{t: number; filtro?: string}> = ({t, filtro}) => {
  const sube = entra(t, T_SUBE_C, 0.42);
  const levanta = bisagra(KH, 82 * (1 - sube));
  const llega = pulso(t, T_LLEGA + 0.08, 0.04, 0.22);
  return (
    <>
      <Capa o={OC} x={-KW / 2 - 20} y={KY - 16} z={-24} w={KW} h={KH} extra={levanta} filtro={filtro} op={clamp01(sube * 3)}>
        <div style={{position: "absolute", inset: 0, background: "#1A1C26", border: `2px solid ${BORDE}`, borderRadius: 8, opacity: 0.7}} />
      </Capa>
      <Capa o={OC} x={-KW / 2} y={KY} w={KW} h={KH} extra={levanta} filtro={filtro} op={clamp01(sube * 3)}>
        <Lienzo t={t} />
        <Destello op={llega * 0.8} />
      </Capa>
      {/* rótulo anclado: y YO / me voy a dedicar a poder */}
      <Capa o={OC} x={-330} y={-700} z={40} w={900} h={330} filtro={filtro}>
        <Verbo t={t} ws={WY} x={0} y={200} size={52} cursorHasta={8.5} />
        <Sust t={t} w={NYO} x={74} y={200} size={150} wdth={120} caida />
        <Verbo t={t} ws={WME} x={0} y={300} size={52} cursorHasta={9.8} />
      </Capa>
      <Capa o={OC} x={-KW / 2} y={KY + KH + 18} w={300} h={30} filtro={filtro} op={clamp01(sube * 2)}>
        <Svg w={300} h={30}><Num x={0} y={18} s="fig. 02" size={16} /></Svg>
      </Capa>
    </>
  );
};

// =====================================================================================
// CAMINO por el piso de una mesa a la otra: se enciende con una chispa que va delante de la cámara
// =====================================================================================
const BAJO_C = aMundo({...OC, y: FY}, [-KW / 2, 0, 0]); // piso bajo la esquina izquierda del lienzo
const CAMINO: V3[] = [[250, FY, 120], [620, FY, 120], [620, FY, BAJO_C[2]], [BAJO_C[0], FY, BAJO_C[2]]];
const MUESTRAS: {p: V3; s: number}[] = (() => {
  const L = [0];
  for (let k = 1; k < CAMINO.length; k++) L.push(L[k - 1] + Math.hypot(CAMINO[k][0] - CAMINO[k - 1][0], CAMINO[k][2] - CAMINO[k - 1][2]));
  const tot = L[L.length - 1], N = 90, out: {p: V3; s: number}[] = [];
  for (let i = 0; i <= N; i++) {
    const d = (i / N) * tot;
    let k = 1;
    while (k < L.length - 1 && d > L[k]) k++;
    const u = (d - L[k - 1]) / (L[k] - L[k - 1]);
    const a = CAMINO[k - 1], b = CAMINO[k];
    out.push({p: [a[0] + (b[0] - a[0]) * u, FY, a[2] + (b[2] - a[2]) * u], s: i / N});
  }
  return out;
})();
const camD = (c: Cam, hasta: number) => {
  let d = "", ant = false;
  for (const m of MUESTRAS) {
    if (m.s > hasta) break;
    const q = aCam(c, m.p);
    if (q[2] < 150) { ant = false; continue; }
    const [x, y] = enPant(q, c.P);
    d += `${ant ? "L" : "M"}${x.toFixed(1)} ${y.toFixed(1)}`;
    ant = true;
  }
  return d;
};
const CaminoLuz: React.FC<{c: Cam; t: number}> = ({c, t}) => {
  const ap = clamp01((t - 7.95) / 0.2);
  if (ap <= 0) return null;
  const p = eInOut((t - T_CAM0) / D_CAM);
  const brillo = 1 - 0.4 * smooth(T_CAM0 + D_CAM + 0.1, T_CAM0 + D_CAM + 0.6, t);
  const dl = p > 0 ? camD(c, p) : "";
  const tip = MUESTRAS[Math.min(MUESTRAS.length - 1, Math.round(p * (MUESTRAS.length - 1)))].p;
  const qt = aCam(c, tip);
  return (
    <>
      <path d={camD(c, 1)} fill="none" stroke="#3A2A22" strokeWidth={6} opacity={ap} />
      {dl && <path d={dl} fill="none" stroke={C.naranja} strokeWidth={10} opacity={0.25 * brillo} style={{filter: "blur(6px)"}} />}
      {dl && <path d={dl} fill="none" stroke={C.naranja} strokeWidth={2.8} opacity={brillo} strokeLinejoin="round" />}
      {p > 0 && p < 1 && qt[2] > 150 && <Chispa x={enPant(qt, c.P)[0]} y={enPant(qt, c.P)[1]} k={0.8} />}
    </>
  );
};

// =====================================================================================
// MUNDO
// =====================================================================================
const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  // la videollamada se oscurece cuando la cámara se va (no deja manchón) y su rótulo se apaga antes de que entre "y"
  const vi = smooth(T_VIAJE, T_VIAJE + 0.1, t);
  const fT = [dof(c, OT), vi > 0.01 ? `brightness(${(1 - 0.55 * vi).toFixed(3)})` : ""].filter(Boolean).join(" ") || undefined;
  const rotT = 1 - smooth(T_VIAJE + 0.02, T_VIAJE + 0.12, t);
  const subeT = entra(t, T_SUBE_T, 0.42), subeC = entra(t, T_SUBE_C, 0.42);
  const cuerpos: Cuerpo[] = [
    {o: OT, x0: -LW / 2, x1: LW / 2, yb: LH / 2, op: clamp01(subeT * 2)},
    {o: OC, x0: -KW / 2, x1: KW / 2, yb: KY + KH, op: clamp01(subeC * 2)},
  ];
  const sube = (t > T_LLEGA - 0.1) ? [proy(c, BAJO_C), proy(c, aMundo(OC, [-KW / 2, KY + KH, 0]))] as Pt[] : null;
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} marcas={[{o: OT, t: 7.0}, {o: OC, t: 8.3}]} />
        <Sombras c={c} items={cuerpos} />
        <CaminoLuz c={c} t={t} />
        {sube && <TrazoLuz pts={sube} t0={T_LLEGA - 0.04} dur={0.12} w={2.2} k={0.55} />}
      </svg>
      <Escenario c={c}>
        <Mesa x={OT.x} z={OT.z + 40} w={1300} d={760} t={t} t0={6.95} />
        <Mesa x={OC.x} z={OC.z} w={1200} d={760} t={t} t0={8.16} color="#6A3A1E" />
        <Videollamada t={t} filtro={fT} rot={rotT} />
        <MesaCris t={t} filtro={dof(c, OC)} />
      </Escenario>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <CursorM c={c} t={t} pasos={PASOS} t0={8.62} t1={9.76} color={C.naranja} />
      </svg>
    </AbsoluteFill>
  );
};

export const E4: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc)} />;
};
