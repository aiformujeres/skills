// T3 · E14: mapa del mundo en puntos sobre una lámina de vidrio en perspectiva, arriba de la cabeza (va en `detras`).
// El mapa sale de polígonos aproximados de los continentes escritos acá (sin imágenes con derechos) y una grilla de
// puntos; se proyecta a mano (rotateX + perspectiva) para que los arcos suban de verdad sobre la lámina y los alfileres
// queden parados. Se despliega (rotateX 90° -> 50° en 6 cuadros), gira 0 -> 4°, cada alfiler cae en 3 cuadros con onda en
// el piso y enciende su región en ola, los arcos se dibujan en 5 cuadros con un cometa en la punta y sale plegándose.
// Vuelta 2: lámina menos inclinada (42°) y puntos de todos los continentes más grandes y claros (se leen todos);
// halo local que sube al desplegarse y en "conecta".
import React from "react";
import {interpolate} from "remotion";
import {C, INOUT, MONO, OUT, ss} from "../../comunes";

type LL = [number, number][];
// [lon, lat] aproximados
const NA: LL = [[-168, 66], [-162, 70], [-156, 71], [-140, 70], [-128, 70], [-115, 68], [-95, 72], [-85, 70], [-80, 64], [-75, 62], [-65, 60], [-60, 55], [-56, 52], [-60, 47], [-66, 45], [-70, 42], [-74, 40], [-76, 36], [-80, 32], [-81, 27], [-80, 25], [-82, 26], [-84, 30], [-90, 29], [-94, 29], [-97, 26], [-97, 22], [-95, 19], [-91, 19], [-88, 21], [-87, 16], [-84, 15], [-83, 10], [-79, 9], [-77, 8], [-80, 7], [-83, 8], [-86, 11], [-88, 13], [-92, 14], [-96, 16], [-100, 17], [-105, 20], [-106, 23], [-110, 24], [-112, 29], [-115, 30], [-114, 31], [-117, 32], [-121, 35], [-124, 40], [-124, 46], [-123, 49], [-130, 54], [-135, 58], [-140, 60], [-147, 61], [-152, 59], [-158, 57], [-163, 55], [-160, 59], [-165, 62]];
const GROEN: LL = [[-55, 60], [-44, 60], [-40, 65], [-22, 70], [-20, 76], [-18, 81], [-35, 83], [-60, 82], [-72, 78], [-68, 76], [-58, 75], [-55, 70], [-52, 66]];
const SA: LL = [[-80, 10], [-75, 11], [-72, 12], [-63, 11], [-60, 8], [-52, 5], [-50, 1], [-44, -2], [-35, -5], [-35, -9], [-39, -15], [-41, -22], [-48, -26], [-53, -34], [-58, -38], [-62, -40], [-65, -45], [-67, -50], [-69, -55], [-73, -53], [-75, -47], [-73, -38], [-71, -30], [-70, -18], [-76, -14], [-81, -6], [-80, -2], [-78, 2], [-77, 7]];
const EU: LL = [[-10, 36], [-9, 43], [-2, 44], [-1, 46], [-5, 48], [-2, 49], [2, 51], [5, 53], [8, 55], [8, 57], [11, 58], [5, 59], [5, 62], [12, 66], [18, 70], [25, 71], [31, 70], [40, 67], [45, 68], [55, 68], [60, 67], [60, 55], [50, 47], [42, 42], [40, 41], [29, 41], [26, 40], [23, 37], [21, 39], [19, 42], [14, 45], [13, 44], [17, 41], [16, 38], [12, 38], [12, 42], [10, 44], [7, 43], [3, 43], [3, 41], [0, 39], [-2, 37], [-6, 36]];
const UK: LL = [[-5, 50], [1, 51], [2, 53], [-1, 55], [-2, 57], [-5, 58.5], [-6.5, 56], [-5, 54], [-3, 53], [-5, 52]];
const IRL: LL = [[-10, 51.5], [-6, 52], [-6, 55], [-8, 55.3], [-10, 54]];
const ISL: LL = [[-24, 63.5], [-14, 64], [-13.5, 66], [-22, 66.6]];
const AF: LL = [[-17, 21], [-16, 28], [-10, 30], [-9, 33], [-6, 36], [10, 37], [11, 33], [20, 31], [25, 32], [32, 31], [34, 28], [38, 22], [43, 12], [51, 12], [48, 5], [40, -3], [40, -10], [35, -20], [33, -26], [28, -33], [20, -35], [18, -32], [12, -18], [13, -10], [9, -1], [9, 4], [4, 6], [-4, 5], [-8, 4], [-13, 8], [-17, 14]];
const MADA: LL = [[44, -25], [47, -25], [50, -15], [49, -12], [44, -17]];
const AS: LL = [[60, 55], [60, 67], [70, 73], [80, 73], [100, 77], [115, 74], [130, 72], [140, 72], [160, 70], [180, 68], [190, 66], [180, 64], [170, 60], [163, 58], [160, 52], [156, 57], [150, 59], [142, 59], [135, 55], [140, 50], [135, 43], [130, 42], [127, 38], [126, 35], [122, 37], [122, 31], [120, 25], [110, 21], [107, 17], [109, 12], [105, 9], [103, 11], [100, 13], [100, 7], [103, 2], [99, 7], [98, 15], [94, 17], [92, 22], [87, 22], [80, 15], [77, 8], [73, 17], [73, 22], [67, 25], [61, 25], [57, 26], [56, 24], [59, 22], [52, 17], [44, 12], [42, 17], [35, 28], [35, 33], [36, 36], [30, 36], [27, 37], [26, 40], [29, 41], [40, 41], [42, 42], [50, 47]];
const JAP: LL = [[130, 31], [132, 34], [135, 34], [140, 35], [141, 38], [142, 42], [145, 44], [141, 45], [139, 40], [136, 37], [133, 35]];
const SUM: LL = [[95, 5], [98, 4], [104, -2], [106, -6], [102, -4]];
const BOR: LL = [[109, 1], [110, -3], [116, -4], [119, 1], [117, 7], [115, 5]];
const NG: LL = [[131, -1], [141, -3], [150, -10], [143, -9], [138, -7]];
const FIL: LL = [[120, 18], [122, 18.5], [126, 7], [122, 7], [120, 14]];
const AUS: LL = [[114, -22], [114, -34], [118, -35], [124, -33], [132, -31], [138, -35], [141, -38], [147, -38], [150, -37], [153, -31], [153, -25], [146, -19], [142, -11], [136, -12], [136, -15], [130, -12], [126, -14], [122, -18]];
const NZ: LL = [[172, -34], [175, -37], [178, -38], [174, -41], [171, -44], [167, -46], [170, -42]];
const TIERRA = [NA, GROEN, SA, EU, UK, IRL, ISL, AF, MADA, AS, JAP, SUM, BOR, NG, FIL, AUS, NZ];

const dentro = (lon: number, lat: number, pol: LL) => {
  let c = false;
  for (let i = 0, j = pol.length - 1; i < pol.length; j = i++) {
    const [xi, yi] = pol[i];
    const [xj, yj] = pol[j];
    if (yi > lat !== yj > lat && lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
};

// región: 0 nada, 1 LATAM, 2 EUROPA, 3 EE. UU.
const region = (lon: number, lat: number): number => {
  if (dentro(lon, lat, SA)) return 1;
  if (dentro(lon, lat, EU) || dentro(lon, lat, UK) || dentro(lon, lat, IRL) || dentro(lon, lat, ISL)) return 2;
  if (dentro(lon, lat, NA)) {
    if (lon < -141) return lat > 54 ? 3 : 0; // Alaska
    if (lat > 49.2) return 0; // Canadá
    if (lon > -90) return lat >= 25 ? 3 : 1;
    return lat >= 31.5 - Math.max(0, lon + 117) * 0.27 ? 3 : 1; // EE. UU. / México y Centroamérica
  }
  return 0;
};

// lámina: longitudes -205..155 (centro -25), latitudes 82..-56
const LONC = -25;
const LATC = 13;
const ESC = 2.24; // px por grado sobre la lámina (2,36 se salía 30 px de la zona segura)
const ANCHO = 360 * ESC;
const FONDO_L = 138 * ESC;
const PASO = 3.9;
type Punto = {u: number; v: number; r: number};
const PUNTOS: Punto[] = (() => {
  const out: Punto[] = [];
  for (let lat = 80; lat >= -56; lat -= PASO) {
    for (let lon = LONC - 180 + PASO / 2; lon < LONC + 180; lon += PASO) {
      const l = lon < -180 ? lon + 360 : lon;
      if (TIERRA.some((p) => dentro(l, lat, p))) out.push({u: (lon - LONC) * ESC, v: (LATC - lat) * ESC, r: region(l, lat)});
    }
  }
  return out;
})();
const pl = (lon: number, lat: number) => ({u: (lon - LONC) * ESC, v: (LATC - lat) * ESC});
export const PINES = [
  {nombre: "LATAM", ...pl(-58, -12), lado: -1},
  {nombre: "EUROPA", ...pl(12, 49), lado: 1},
  {nombre: "EE. UU.", ...pl(-98, 39), lado: -1},
];

type Cam = {th: number; phi: number; cx: number; cy: number; P: number};
const proy = (u: number, v: number, h: number, c: Cam) => {
  const cp = Math.cos(c.phi);
  const sp = Math.sin(c.phi);
  const uu = u * cp - v * sp;
  const vv = u * sp + v * cp;
  const X = uu;
  const Y = vv * Math.cos(c.th) - h * Math.sin(c.th);
  const Z = vv * Math.sin(c.th) + h * Math.cos(c.th);
  const k = c.P / (c.P - Z);
  return {x: c.cx + X * k, y: c.cy + Y * k, k};
};

export type TiemposMapa = {mapa: number; pin: number[]; conecta: number; sale: number};

const ASN = (u: number) => { const x = Math.min(1, Math.max(0, u)); return 1 - (1 - x) * (1 - x); };

export const Mapa: React.FC<{f: number; t: TiemposMapa; cy?: number}> = ({f, t, cy = 412}) => {
  if (f < t.mapa || f > t.sale + 6) return null;
  const ud = ASN((f - t.mapa) / 8); // vuelta 3: se despliega en 8 cuadros con freno suave
  const us = interpolate(f, [t.sale, t.sale + 5], [0, 1], {...C, easing: INOUT});
  const th = ((90 - 48 * ud + 28 * us) * Math.PI) / 180;
  const phi = ((4 * ss(interpolate(f, [t.mapa, t.sale + 5], [0, 1], C)) - 1.5) * Math.PI) / 180;
  const cam: Cam = {th, phi, cx: 540, cy: cy - 70 * us, P: 1300};
  const alfa = (1 - us) * Math.min(1, (f - t.mapa) / 3);
  const cosT = Math.cos(th);

  // lámina (con grosor: un borde de abajo corrido por la normal)
  const esq = [[-ANCHO / 2 - 18, -FONDO_L / 2 - 16], [ANCHO / 2 + 18, -FONDO_L / 2 - 16], [ANCHO / 2 + 18, FONDO_L / 2 + 16], [-ANCHO / 2 - 18, FONDO_L / 2 + 16]];
  const poli = (h: number) => esq.map(([u, v]) => proy(u, v, h, cam)).map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
  // grilla de meridianos y paralelos cada 30°
  const grilla: string[] = [];
  for (let lon = -180; lon <= 150; lon += 30) {
    const pts = [];
    for (let lat = 82; lat >= -56; lat -= 23) pts.push(proy((lon - LONC) * ESC, (LATC - lat) * ESC, 0, cam));
    grilla.push("M" + pts.map((p) => `${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" L"));
  }
  for (let lat = 60; lat >= -40; lat -= 30) {
    const a = proy(-ANCHO / 2, (LATC - lat) * ESC, 0, cam);
    const b = proy(ANCHO / 2, (LATC - lat) * ESC, 0, cam);
    grilla.push(`M${a.x.toFixed(1)} ${a.y.toFixed(1)} L${b.x.toFixed(1)} ${b.y.toFixed(1)}`);
  }

  // encendido de cada región: ola desde su alfiler
  const enc = (p: Punto) => {
    if (!p.r) return 0;
    const pin = PINES[p.r - 1];
    const d = Math.hypot(p.u - pin.u, p.v - pin.v);
    const t0 = t.pin[p.r - 1] + 2 + d / 26;
    return ss(interpolate(f, [t0, t0 + 4], [0, 1], C));
  };
  const pulso = Math.exp(-Math.pow((f - t.conecta - 2) / 3, 2));

  // arcos: LATAM -> EUROPA (antes del 2.º alfiler) y EUROPA -> EE. UU. (antes del 3.º)
  const arcos = [[0, 1, t.pin[1] - 4], [1, 2, t.pin[2] - 4]].map(([a, b, t0]) => {
    const A = PINES[a];
    const B = PINES[b];
    const H = Math.hypot(A.u - B.u, A.v - B.v) * 0.42;
    const pts = Array.from({length: 41}, (_, i) => {
      const s = i / 40;
      return proy(A.u + (B.u - A.u) * s, A.v + (B.v - A.v) * s, 30 + H * Math.sin(Math.PI * s), cam);
    });
    const u = interpolate(f, [t0, t0 + 5], [0, 1], {...C, easing: OUT});
    const d = "M" + pts.map((p) => `${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" L");
    const cabeza = pts[Math.round(u * 40)];
    // el pulso de "conecta" corre por el arco
    const up = interpolate(f, [t.conecta - 2, t.conecta + 6], [0, 1], C);
    const pp = pts[Math.round(up * 40)];
    return {d, u, cabeza, pp, up};
  });

  return (
    <div style={{position: "absolute", inset: 0, opacity: alfa, pointerEvents: "none"}}>
      {/* halo violeta detrás de la lámina */}
      <div style={{position: "absolute", left: 90, top: cam.cy - 170, width: 900, height: 330, borderRadius: "50%", background: "radial-gradient(ellipse at 50% 50%, rgba(124,77,255,0.4), rgba(124,77,255,0) 68%)", opacity: ud * (0.75 + 0.6 * Math.exp(-Math.pow((f - t.mapa - 4) / 4, 2)) + 0.35 * pulso)}} />
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0, overflow: "visible"}}>
        <defs>
          <linearGradient id="t3lam" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="rgba(40,24,98,0.30)" />
            <stop offset="1" stopColor="rgba(62,36,140,0.55)" />
          </linearGradient>
          <linearGradient id="t3borde" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="rgba(214,196,255,0.35)" />
            <stop offset={0.3 + 0.4 * ss(interpolate(f, [t.mapa, t.sale], [0, 1], C))} stopColor="rgba(255,255,255,0.95)" />
            <stop offset="1" stopColor="rgba(190,160,255,0.45)" />
          </linearGradient>
          <filter id="t3brillo" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="5" result="b" />
            <feMerge>
              <feMergeNode in="b" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>
        {/* grosor del vidrio y lámina */}
        <polygon points={poli(-9)} fill="rgba(18,10,44,0.55)" stroke="rgba(160,130,240,0.35)" strokeWidth={1} />
        <polygon points={poli(0)} fill="url(#t3lam)" stroke="url(#t3borde)" strokeWidth={2} />
        <path d={grilla.join(" ")} fill="none" stroke="rgba(200,180,255,0.10)" strokeWidth={1} />
        {/* puntos */}
        <g>
          {PUNTOS.map((p, i) => {
            const q = proy(p.u, p.v, 0, cam);
            const e = enc(p);
            const r = (2.9 + 0.4 * e) * q.k;
            const a = 0.6 + 0.38 * e + pulso * (p.r ? 0.2 : 0.08);
            return <ellipse key={i} cx={q.x} cy={q.y} rx={r} ry={Math.max(0.6, r * cosT)} fill={e > 0.05 ? `rgba(${Math.round(196 + 40 * e)},${Math.round(176 + 40 * e)},255,${a})` : `rgba(192,174,252,${a})`} />;
          })}
        </g>
        {/* regiones encendidas: brillo encima */}
        <g filter="url(#t3brillo)">
          {PUNTOS.map((p, i) => {
            if (!p.r) return null;
            const e = enc(p);
            if (e < 0.05) return null;
            const q = proy(p.u, p.v, 0, cam);
            const r = 2.4 * q.k;
            return <ellipse key={i} cx={q.x} cy={q.y} rx={r} ry={Math.max(0.6, r * cosT)} fill={`rgba(236,226,255,${0.75 * e})`} />;
          })}
        </g>
        {/* arcos que se dibujan */}
        {arcos.map((a, i) =>
          a.u > 0 ? (
            <g key={i}>
              <path d={a.d} fill="none" stroke="rgba(183,156,255,0.55)" strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - a.u} filter="url(#t3brillo)" opacity={0.6} />
              <path d={a.d} fill="none" stroke="#E6DAFF" strokeWidth={2.4} strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - a.u} />
              {a.u < 1 ? <circle cx={a.cabeza.x} cy={a.cabeza.y} r={7} fill="#fff" filter="url(#t3brillo)" /> : null}
              {a.up > 0 && a.up < 1 ? <circle cx={a.pp.x} cy={a.pp.y} r={6} fill="#fff" filter="url(#t3brillo)" /> : null}
            </g>
          ) : null,
        )}
      </svg>
      {/* alfileres */}
      {PINES.map((p, i) => {
        const t0 = t.pin[i];
        if (f < t0) return null;
        const u0 = (f - t0) / 6;
        const u = ASN(u0); // cae en 6 cuadros con freno suave
        const op = Math.min(1, (f - t0) / 3);
        const sc = u0 < 0.7 ? 0.6 + 0.48 * ASN(u0 / 0.7) : 1.08 - 0.08 * ss(Math.min(1, (u0 - 0.7) / 0.3));
        const base = proy(p.u, p.v, 0, cam);
        const altura = 44 + 110 * (1 - u);
        const cab = proy(p.u, p.v, altura, cam);
        const k = cab.k;
        const lado = 48 * k * sc;
        const onda = interpolate(f, [t0 + 4, t0 + 16], [0, 1], C);
        const ul = ASN((f - t0 - 3) / 6); // rótulo: 3 cuadros después del alfiler, máscara de abajo en 6
        const ol = Math.min(1, Math.max(0, (f - t0 - 3) / 3));
        const ss2 = 1 + 0.9 * (1 - u); // la sombra arranca grande y se achica al apoyar
        return (
          <React.Fragment key={i}>
            {/* sombra de contacto y onda en el piso */}
            <div style={{position: "absolute", left: base.x - 22 * base.k * ss2, top: base.y - 22 * base.k * cosT * ss2, width: 44 * base.k * ss2, height: 44 * base.k * cosT * ss2, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(0,0,0,0.65), rgba(0,0,0,0) 70%)", opacity: op * (0.35 + 0.65 * u)}} />
            {onda > 0 && onda < 1 ? <div style={{position: "absolute", left: base.x - 90 * onda * base.k, top: base.y - 90 * onda * base.k * cosT, width: 180 * onda * base.k, height: 180 * onda * base.k * cosT, borderRadius: "50%", border: "2px solid rgba(220,205,255,0.9)", boxShadow: "0 0 14px rgba(170,130,255,0.9)", opacity: 1 - onda}} /> : null}
            {/* palito */}
            <div style={{position: "absolute", left: base.x - 1.5, top: cab.y, width: 3, height: Math.max(0, base.y - cab.y), background: "linear-gradient(180deg, rgba(235,225,255,0.95), rgba(170,140,255,0.5))", opacity: op, filter: `blur(${(1 - u) * 3}px)`}} />
            {/* cabeza de vidrio */}
            <div style={{position: "absolute", left: cab.x - lado / 2, top: cab.y - lado / 2, width: lado, height: lado, borderRadius: "50%", background: "radial-gradient(circle at 34% 30%, #F2EAFF 0%, #C3A8FF 18%, #8457F5 52%, #3D1B9C 100%)", boxShadow: `inset 0 -${4 * k}px ${8 * k}px rgba(25,0,70,0.6), inset 0 0 0 1.5px rgba(235,225,255,0.55), 0 0 ${26 * k}px rgba(150,100,255,0.85)`, opacity: op, filter: `blur(${(1 - u) * 5}px)`}}>
              <div style={{position: "absolute", left: "22%", top: "14%", width: "36%", height: "26%", borderRadius: "50%", background: "rgba(255,255,255,0.75)", filter: "blur(1.5px)"}} />
            </div>
            {/* rótulo */}
            <div style={{position: "absolute", top: cab.y - 20, left: p.lado > 0 ? cab.x + lado / 2 + 10 : undefined, right: p.lado < 0 ? 1080 - (cab.x - lado / 2 - 10) : undefined, overflow: "hidden", height: 40}}>
              <div style={{transform: `translate(${(1 - ul) * -p.lado * 18}px, ${(1 - ul) * 40}px)`, opacity: ol, fontFamily: MONO, fontWeight: 700, fontSize: 24, letterSpacing: "0.12em", color: "#F3EDFF", padding: "5px 12px", borderRadius: 10, background: "rgba(25,16,62,0.78)", border: "1px solid rgba(200,178,255,0.6)", whiteSpace: "nowrap", textShadow: "0 0 10px rgba(170,130,255,0.7)"}}>{p.nombre}</div>
            </div>
          </React.Fragment>
        );
      })}
    </div>
  );
};
