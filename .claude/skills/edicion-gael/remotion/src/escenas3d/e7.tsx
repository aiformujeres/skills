// E7 (03/10/26): "en Latinoamérica, Europa y Estados Unidos." El piso de grilla se vuelve un mapa (contornos de América,
// Europa y África, meridianos y paralelos); tres alfileres se levantan y arcos de luz los unen. La cámara mira el piso
// desde arriba (entra desde `arriba`), barre de Latinoamérica a Europa siguiendo la chispa y se aleja para mostrar el
// triángulo con la chispa corriendo. Tiempo en segundos de la voz (de 19,333 a 21,367).
import React from "react";
import {AbsoluteFill} from "remotion";
import {C, clamp01, eOut, eViaje, lerp} from "../sis";
import {
  Cam, Capa, Chispa, ChispaViaje, Escena3D, Escenario, FY, Fase, Num, Obj, Piso, PropsEscena, Pt, Sust, Svg, TrazoLuz, V3, Verbo, W,
  aCam, bisagra, camFases, dPoli, dof, eLargo, enPant, entra, movDe, pulso, useTiempo,
} from "../kit3d";

// ---------- mapa: lon/lat -> piso (x al este, z al sur) ----------
const K = 13;
const geo = (lon: number, lat: number): V3 => [(lon + 45) * K, FY, -(lat - 12) * K];
const pol = (s: string): V3[] => s.trim().split(/\s+/).map((q) => { const [a, b] = q.split(",").map(Number); return geo(a, b); });
const COSTAS: {p: V3[]; t0: number}[] = [
  {t0: 19.3, p: pol("-77,8 -72,12 -63,10.5 -60,8 -52,5 -50,0 -44,-2.5 -35,-6 -35,-9 -39,-15 -40,-22 -48,-26 -53,-34 -58,-38 -62,-39 -65,-42 -65,-47 -68,-51 -69,-55 -72,-53 -75,-48 -73,-40 -71,-30 -70,-18 -76,-14 -81,-6 -80,-1 -78,2 -77,8")},
  {t0: 19.36, p: pol("-165,65 -160,70 -140,70 -125,70 -110,73 -95,72 -85,70 -80,63 -90,58 -95,60 -85,55 -80,52 -78,58 -70,60 -62,58 -56,52 -60,47 -66,44 -70,42 -74,40 -76,35 -81,31 -80,25 -82,27 -85,30 -90,29.5 -95,29 -97,26 -97,22 -95,19 -91,18.5 -87,21 -88,16 -84,15 -83,10 -79,9 -77,8 -78,7 -80,7.5 -85,10 -87,13 -92,14.5 -96,16 -105,20 -110,24 -115,30 -117,33 -121,35 -124,40 -124,46 -123,49 -130,54 -135,58 -140,60 -150,61 -155,58 -162,58 -165,62 -165,65")},
  {t0: 19.42, p: pol("-73,78 -60,82 -35,83 -20,80 -20,72 -30,68 -40,65 -44,60 -50,62 -54,67 -58,75 -73,78")},
  {t0: 19.44, p: pol("-9,43 -9,37 -6,36 -2,37 0,39 3,42 5,43.3 8,44 10,44 12.5,42 16,38 16.5,40 18.5,40 14,45.5 19,42 20,40 23,37 24,40 26,40.5 29,41 28,44 30,46 34,45 38,47 40,48 40,66 33,70 25,71 16,69 10,63 5,61 5,58 8,58 11,59 12,56 16,56 19,60 17,62 21,65 25,65 22,60.5 29,60 24,58 21,57 21,55 14,54 10,54.5 9,57 8,55 7,53.5 4,52 2,51 -1.5,49.5 -4.5,48.5 -1.5,46 -1.5,44 -9,43")},
  {t0: 19.5, p: pol("-5,50 1.5,51 1.7,53 -0.5,54 -2,56 -2,57.6 -5,58.6 -6,57 -5,55 -3,54 -4.5,53 -5,51.5 -5,50")},
  {t0: 19.52, p: pol("-10,51.5 -6,52 -6,54.5 -8,55.3 -10,54 -10,51.5")},
  {t0: 19.46, p: pol("-17,21 -17,15 -12,8 -8,4.5 0,5.5 9,4 9.5,-1 12,-5 13.5,-12 12,-17 15,-27 18,-34.5 22,-34 28,-33 32.5,-28 35,-20 40,-15 40,-10 39,-5 42,0 48,5 51,11 43,11.5 39,17 35,24 33,29 32,31 30,31 20,31 11,33 10,37 0,36 -6,36 -10,30 -16,28 -17,21")},
];
const MERID = [-150, -135, -120, -105, -90, -75, -60, -45, -30, -15, 0, 15, 30, 45];
const PARAL = [-45, -30, -15, 0, 15, 30, 45, 60, 75];
const rango = (a: number, b: number, d: number) => Array.from({length: Math.round((b - a) / d) + 1}, (_, k) => a + k * d);

// ---------- alfileres (Latinoamérica, Europa, Estados Unidos) ----------
const HP = 170; // alto del alfiler
const PL = geo(-60, -8), PE = geo(6, 47), PU = geo(-97, 38);
const ob = (p: V3): Obj => ({x: p[0], y: FY, z: p[2], ry: 0});
const OL = ob(PL), OE = ob(PE), OU = ob(PU);
const T_PIN = [19.5, 20.3, 20.64];
const COORD = ["8°S 60°W", "47°N 6°E", "38°N 97°W"];
const cabeza = (p: V3): V3 => [p[0], FY - HP, p[2]];
// arco de luz levantado entre dos cabezas de alfiler
const arco = (a: V3, b: V3, n = 40): V3[] => {
  const d = Math.hypot(b[0] - a[0], b[2] - a[2]);
  return Array.from({length: n + 1}, (_, k) => {
    const u = k / n;
    return [lerp(a[0], b[0], u), FY - HP - 4 * u * (1 - u) * 0.42 * d, lerp(a[2], b[2], u)] as V3;
  });
};
const ARCOS = [
  {p: arco(cabeza(PL), cabeza(PE)), t0: 19.98, dur: 0.32},
  {p: arco(cabeza(PE), cabeza(PU)), t0: 20.4, dur: 0.26},
  {p: arco(cabeza(PU), cabeza(PL)), t0: 20.9, dur: 0.28},
];
// la chispa sigue corriendo por el triángulo
const VUELTAS = [{a: 0, t: 20.52}, {a: 1, t: 20.98}, {a: 0, t: 21.08}, {a: 2, t: 21.2}, {a: 1, t: 21.26}];

// ---------- cámara: mira el piso desde arriba ----------
const CF: Cam = {tx: -100, ty: 600, tz: -330, D: 2500, yaw: 0, pitch: 40, roll: 0, P: 1500};
const CL0: Cam = {...CF, tz: -70, D: 2450, yaw: -3};
const CL1: Cam = {...CL0, tz: -85, D: 2390, yaw: -1.6};
const CIN: Cam = {...CL0, pitch: 22, D: 2750, yaw: -6, ty: 680};
const CE0: Cam = {...CF, tx: 230, tz: -470, D: 2320, yaw: 4, pitch: 39};
const CE1: Cam = {...CE0, D: 2280, yaw: 5};
const CF2: Cam = {...CF, D: CF.D * 1.03, yaw: 1.2};
const CX: Cam = {...CF2, tx: CF2.tx + 70, yaw: 2.4};
const FASES: Fase[] = [
  {t0: 19.333, t1: 19.62, a: CIN, b: CL0, e: eOut},
  {t0: 19.62, t1: 19.98, a: CL0, b: CL1, e: (x) => x},
  {t0: 19.98, t1: 20.32, a: CL1, b: CE0, e: eViaje, giro: 8, bache: 0.12, alabeo: 2},
  {t0: 20.32, t1: 20.44, a: CE0, b: CE1, e: (x) => x},
  {t0: 20.44, t1: 20.92, a: CE1, b: CF, e: eLargo},
  {t0: 20.92, t1: 21.25, a: CF, b: CF2, e: (x) => x},
  {t0: 21.25, t1: 21.37, a: CF2, b: CX, e: (x) => x * x},
];
export const camara = (t: number) => camFases(FASES, t);
const objetos = () => [OL, OE, OU];

// ---------- palabras ----------
const WEN: W[] = [{s: "en", t: 19.43, fin: 19.52}];
const NL: W = {s: "LATINOAMÉRICA,", t: 19.52, fin: 20.24};
const NE: W = {s: "EUROPA", t: 20.31, fin: 20.56};
const WY: W[] = [{s: "y", t: 20.58, fin: 20.65}];
const NU1: W = {s: "ESTADOS", t: 20.66, fin: 20.84};
const NU2: W = {s: "UNIDOS.", t: 20.88, fin: 21.12};

// proyección de una polilínea del mundo (null si algo queda detrás de la cámara)
const lin = (c: Cam, pts: V3[]): Pt[] | null => {
  const r: Pt[] = [];
  for (const p of pts) { const q = aCam(c, p); if (q[2] < 120) return null; r.push(enPant(q, c.P)); }
  return r;
};
const circ = (p: V3, r: number, n = 28): V3[] => Array.from({length: n + 1}, (_, k) => [p[0] + r * Math.cos((k / n) * 2 * Math.PI), FY, p[2] + r * Math.sin((k / n) * 2 * Math.PI)] as V3);

// ---------- alfiler: se levanta del piso con rebote ----------
const Alfiler: React.FC<{t: number; o: Obj; t0: number; filtro?: string}> = ({t, o, t0, filtro}) => {
  const s = entra(t, t0 - 0.06, 0.42);
  if (s <= 0) return null;
  const H = HP + 26;
  const fl = pulso(t, t0 + 0.08, 0.03, 0.3);
  return (
    <Capa o={o} x={-26} y={-H} w={52} h={H} extra={bisagra(H, 82 * (1 - s))} filtro={filtro}>
      <Svg w={52} h={H}>
        <path d={`M26 26V${H}`} stroke="#D9DAE2" strokeWidth={3} strokeLinecap="round" />
        <circle cx={26} cy={26} r={25} fill={C.naranja} style={{filter: `drop-shadow(0 0 ${6 + 14 * fl}px rgba(248,96,21,0.8))`}} />
        <circle cx={18} cy={18} r={7} fill="#FFD9C2" opacity={0.85} />
      </Svg>
    </Capa>
  );
};

// rótulo parado sobre el alfiler, inclinado hacia la cámara
const Cartel: React.FC<{o: Obj; x: number; h: number; filtro?: string; children: React.ReactNode}> = ({o, x, h, filtro, children}) => (
  <Capa o={o} x={x} y={-HP - 40 - h} w={1500} h={h} extra={bisagra(h, 28)} filtro={filtro}>{children}</Capa>
);

const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  const P = (p: V3) => { const q = aCam(c, p); return q[2] > 120 ? enPant(q, c.P) : null; };
  const esc = (p: V3) => c.P / Math.max(200, aCam(c, p)[2]);
  const ret = clamp01((t - 19.333) / 0.25); // la retícula ya se mueve en el primer cuadro (la cámara baja)
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} rango={[-2600, 2800, -3400, 3000]} />
        {/* meridianos y paralelos */}
        <g opacity={0.2 + 0.25 * ret}>
          {MERID.map((lo) => { const l = lin(c, rango(-55, 80, 5).map((la) => geo(lo, la))); return l ? <path key={lo} d={dPoli(l)} stroke="#8A8D9C" strokeWidth={1} fill="none" opacity={lo === 0 ? 0.7 : 0.4} /> : null; })}
          {PARAL.map((la) => { const l = lin(c, rango(-165, 50, 5).map((lo) => geo(lo, la))); return l ? <path key={la} d={dPoli(l)} stroke="#8A8D9C" strokeWidth={1} fill="none" opacity={la === 0 ? 0.7 : 0.4} /> : null; })}
        </g>
        {/* coordenadas sobre el meridiano 30°W y el ecuador */}
        {PARAL.slice(1, 7).map((la, k) => { const q = P(geo(-30, la)); return q ? <g key={la} opacity={clamp01((t - 19.36 - k * 0.04) / 0.2)}><Num x={q[0] + 6} y={q[1] - 6} s={la === 0 ? "0°" : `${Math.abs(la)}°${la > 0 ? "N" : "S"}`} size={15} /></g> : null; })}
        {[-120, -90, -60, 0, 30].map((lo, k) => { const q = P(geo(lo, 0)); return q ? <g key={lo} opacity={clamp01((t - 19.4 - k * 0.04) / 0.2)}><Num x={q[0] + 6} y={q[1] + 18} s={lo === 0 ? "0°" : `${Math.abs(lo)}°${lo < 0 ? "W" : "E"}`} size={15} /></g> : null; })}
        {/* costas que se dibujan */}
        {COSTAS.map((k, j) => {
          const l = lin(c, k.p);
          if (!l) return null;
          const u = eOut((t - k.t0) / 0.5);
          return (
            <g key={j}>
              <path d={`${dPoli(l)}Z`} fill="#C9CCD8" opacity={0.06 * clamp01((t - k.t0 - 0.3) / 0.3)} />
              <path d={dPoli(l)} fill="none" stroke="#C9CCD8" strokeWidth={1.7} strokeLinejoin="round" opacity={0.8} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - u} />
            </g>
          );
        })}
        {/* luz local, ondas y coordenadas en cada alfiler */}
        {[PL, PE, PU].map((p, k) => {
          const t0 = T_PIN[k];
          if (t < t0 - 0.05) return null;
          const q = P(p);
          if (!q) return null;
          const e = esc(p);
          const late = 0.55 + 0.45 * pulso(t, t0, 0.04, 0.35);
          return (
            <g key={k}>
              <ellipse cx={q[0]} cy={q[1]} rx={190 * e} ry={190 * e * 0.62} fill={C.naranja} opacity={0.22 * late} style={{filter: "blur(18px)"}} />
              {[0, 1, 2, 3].map((j) => {
                const u = (t - t0 - j * 0.42) / 0.75;
                if (u <= 0 || u >= 1) return null;
                const l = lin(c, circ(p, 30 + 300 * eOut(u)));
                return l ? <path key={j} d={dPoli(l)} fill="none" stroke={j === 0 ? C.naranja : "#C98A66"} strokeWidth={j === 0 ? 2.5 : 1.5} opacity={(j === 0 ? 0.9 : 0.5) * (1 - u)} /> : null;
              })}
              <g opacity={clamp01((t - t0 - 0.1) / 0.2)}>
                <path d={`M${q[0] - 14 * e} ${q[1]}H${q[0] + 14 * e}M${q[0]} ${q[1] - 8 * e}V${q[1] + 8 * e}`} stroke={C.gris} strokeWidth={1.4} />
                <Num x={q[0] + 22} y={q[1] + 24} s={COORD[k]} size={16} />
              </g>
            </g>
          );
        })}
        {/* arcos: huella en el piso, líneas de caída, brillo y trazo con punta de luz */}
        {ARCOS.map((a, k) => {
          if (t < a.t0) return null;
          const l = lin(c, a.p);
          const h = lin(c, a.p.map((q) => [q[0], FY, q[2]] as V3));
          if (!l || !h) return null;
          const lleno = clamp01((t - a.t0 - a.dur) / 0.15);
          const m = a.p[20];
          const am = P(m), bm = P([m[0], FY, m[2]]);
          return (
            <g key={k}>
              <path d={dPoli(h)} fill="none" stroke={C.gris} strokeWidth={1.2} strokeDasharray="5 6" opacity={0.6 * clamp01((t - a.t0) / 0.3)} />
              {am && bm && <path d={`M${am[0]} ${am[1]}L${bm[0]} ${bm[1]}`} stroke={C.gris} strokeWidth={1.2} strokeDasharray="4 5" opacity={0.5 * lleno} />}
              <path d={dPoli(l)} fill="none" stroke={C.naranja} strokeWidth={10} opacity={0.2 * lleno} style={{filter: "blur(7px)"}} />
              <TrazoLuz pts={l} t0={a.t0} dur={a.dur} w={3} k={0.75} />
            </g>
          );
        })}
        {VUELTAS.map((v, k) => { const l = lin(c, ARCOS[v.a].p); return l ? <ChispaViaje key={k} pts={l} t0={v.t} dur={0.32} k={0.6} cola={0.22} /> : null; })}
        {/* chispa en la cabeza del alfiler cuando aterriza */}
        {[PL, PE, PU].map((p, k) => { const q = P(cabeza(p)); return q ? <Chispa key={k} x={q[0]} y={q[1]} k={0.8} op={pulso(t, T_PIN[k] + 0.06, 0.03, 0.2)} /> : null; })}
      </svg>
      <Escenario c={c}>
        <Alfiler t={t} o={OL} t0={T_PIN[0]} filtro={dof(c, OL)} />
        <Alfiler t={t} o={OE} t0={T_PIN[1]} filtro={dof(c, OE)} />
        <Alfiler t={t} o={OU} t0={T_PIN[2]} filtro={dof(c, OU)} />
        <Cartel o={OL} x={-480} h={260} filtro={dof(c, OL)}>
          <Verbo t={t} ws={WEN} x={0} y={70} size={80} cursorHasta={19.52} />
          <Sust t={t} w={NL} x={-3} y={232} size={108} wdth={112} />
        </Cartel>
        <Cartel o={OE} x={-590} h={180} filtro={dof(c, OE)}>
          <Sust t={t} w={NE} x={-3} y={162} size={130} wdth={112} />
        </Cartel>
        <Cartel o={OU} x={-125} h={400} filtro={dof(c, OU)}>
          <Verbo t={t} ws={WY} x={0} y={72} size={80} cursorHasta={20.66} />
          <Sust t={t} w={NU1} x={-3} y={230} size={130} wdth={112} />
          <Sust t={t} w={NU2} x={-3} y={372} size={130} wdth={112} />
        </Cartel>
      </Escenario>
    </AbsoluteFill>
  );
};

export const E7: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc)} />;
};
