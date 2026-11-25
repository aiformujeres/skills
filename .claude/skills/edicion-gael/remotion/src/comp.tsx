// Piezas comunes: tiempo por copia, grilla del mundo, palabra a palabra, letras, tecleo y decorado técnico.
import React, {createContext, useContext} from "react";
import {Cam, inv, viajeK} from "./camara";
import {
  ANTES, BASE, C, clamp01, colorPal, dropB, dropN, eInOut, eOut, ENTRADA, lerp, extru, finN, FPS, fv, glowB, glowN, GROT, MONO, P, SERIF, smooth, tw,
} from "./sis";

// cada copia del desenfoque de movimiento tiene su propio tiempo y su cámara
export const TCtx = createContext<{t: number; cam: Cam}>({t: 0, cam: {ax: 0, ay: 0, z: 1, rz: 0, tilt: 0}});
export const useT = () => useContext(TCtx);

// ---------- grilla del mundo: niveles de 16, 64, 256, 1024 (x4), trazo 1,2 px en pantalla ----------
export const Grilla: React.FC<{W: number; H: number}> = ({W, H}) => {
  const {cam: c, t} = useT();
  const gv = 1 + 0.9 * viajeK(t); // v2: la grilla sube x1,9 en el medio de los viajes (se lee el barrido)
  const pts = [[-W / 2, -H / 2], [W / 2, -H / 2], [-W / 2, H / 2], [W / 2, H / 2]].map(([x, y]) => inv(c, x, y));
  let x0 = Math.min(...pts.map((p) => p[0])), x1 = Math.max(...pts.map((p) => p[0]));
  let y0 = Math.min(...pts.map((p) => p[1])), y1 = Math.max(...pts.map((p) => p[1]));
  if (c.tilt > 0.5) {
    const e = 1 + c.tilt / 22, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    x0 = cx + (x0 - cx) * e; x1 = cx + (x1 - cx) * e; y0 = cy + (y0 - cy) * e * 1.4; y1 = cy + (y1 - cy) * e;
  }
  const niveles = [16, 64, 256, 1024].map((L) => {
    const S = L * c.z;
    if (S < 32) return null;
    const op = S < 64 ? 0.06 * ((S - 32) / 32) : Math.min(0.11, 0.06 + (0.05 * (S - 64)) / 192);
    let d = "";
    for (let x = Math.ceil(x0 / L) * L; x <= x1; x += L) d += `M${x} ${y0}V${y1}`;
    for (let y = Math.ceil(y0 / L) * L; y <= y1; y += L) d += `M${x0} ${y}H${x1}`;
    return <path key={L} d={d} stroke="#C9CCD8" strokeOpacity={op * gv} strokeWidth={1.2 / c.z} fill="none" />;
  });
  return (
    <svg width={x1 - x0} height={y1 - y0} viewBox={`${x0} ${y0} ${x1 - x0} ${y1 - y0}`}
      style={{position: "absolute", left: x0, top: y0, overflow: "visible"}}>
      {niveles}
    </svg>
  );
};

// ---------- lienzo SVG en coordenadas locales de la escena ----------
export const Lienzo: React.FC<{children: React.ReactNode; op?: number}> = ({children, op = 1}) => (
  <svg width={1600} height={2400} viewBox="-800 -1200 1600 2400"
    style={{position: "absolute", left: -800, top: -1200, overflow: "visible", opacity: op}}>
    {children}
  </svg>
);

// trazo que se dibuja de 0 a 1
export const Trazo: React.FC<{d: string; t0: number; dur?: number; color?: string; w?: number; op?: number; glow?: number; bri?: number; dash?: string; fill?: string}> = ({
  d, t0, dur = 8 / FPS, color = C.blanco, w = 2, op = 1, glow = 0, bri = 0, dash, fill = "none",
}) => {
  const {t} = useT();
  const p = eOut((t - t0) / dur);
  if (p <= 0) return null;
  return (
    <path d={d} fill={fill} stroke={color} strokeWidth={w} strokeOpacity={op} strokeLinecap="round" strokeLinejoin="round"
      pathLength={dash ? undefined : 1} strokeDasharray={dash ?? "1 1"} strokeDashoffset={dash ? 0 : 1 - p}
      style={{filter: glow > 0 ? dropN(glow, 1) : bri > 0 ? dropB(bri, 1) : undefined, opacity: dash ? p : 1}} />
  );
};

// ---------- palabra a palabra ----------
type Item = {i: number; s?: string};
const familia = (f: "g" | "m" | "s") => (f === "g" ? GROT : f === "m" ? MONO : SERIF);

export const Pal: React.FC<{i: number; s?: string; size: number; gris?: number; brillo?: number; color?: string; ext?: boolean}> = ({i, s, size, gris, brillo = 0, color, ext}) => {
  const {t} = useT();
  const a = (t - (tw(i) - ANTES)) / ENTRADA;
  const txt = s ?? P[i].w;
  if (a <= 0) return <span style={{display: "inline-block", opacity: 0}}>{txt}</span>;
  const e = eOut(a);
  const fin = finN(i);
  const n = 1 - smooth(fin, fin + 3 / FPS, t);
  const g = gris !== undefined ? smooth(gris, gris + 6 / FPS, t) : 0;
  const k = size / 90;
  const sh = [n > 0.02 ? glowN(k * 0.8, n * (1 - g)) : "", brillo > 0 && n < 0.98 ? glowB(k, brillo * (1 - n) * (1 - g)) : "", ext ? extru(size, n) : ""].filter(Boolean).join(", ");
  return (
    <span style={{display: "inline-block", opacity: e, transform: `translateY(${0.22 * size * (1 - e)}px)`,
      filter: a < 1 ? `blur(${6 * (1 - a)}px)` : undefined, color: colorPal(n, g, color), textShadow: sh || undefined}}>
      {txt}
    </span>
  );
};

export const Linea: React.FC<{x: number; y: number; size: number; items: Item[]; fam?: "g" | "m" | "s"; wdth?: number; wght?: number;
  al?: "l" | "c" | "r"; gris?: number; vis?: number; brillo?: number; color?: string; gap?: number}> = (p) => {
  const fam = p.fam ?? "g";
  const tx = p.al === "c" ? "-50%" : p.al === "r" ? "-100%" : "0";
  return (
    <div style={{position: "absolute", left: p.x, top: p.y - BASE[fam] * p.size, height: p.size, lineHeight: `${p.size}px`,
      fontSize: p.size, fontFamily: familia(fam), whiteSpace: "nowrap", display: "flex", gap: `${p.gap ?? 0.26}em`,
      fontVariationSettings: fam === "g" ? fv(p.wdth ?? 100, p.wght ?? 750) : fam === "m" ? `'wght' ${p.wght ?? 500}` : undefined,
      transform: `translateX(${tx})`, opacity: p.vis ?? 1}}>
      {p.items.map((it, j) => <Pal key={j} {...it} size={p.size} gris={p.gris} brillo={p.brillo} color={p.color} />)}
    </div>
  );
};

// gancho: letra por letra de izquierda a derecha en 6 cuadros
export const Letras: React.FC<{i: number; s: string; x: number; y: number; size: number; wdth: number; vis: number; gris?: number; ext?: boolean}> = ({i, s, x, y, size, wdth, vis, gris, ext}) => {
  const {t} = useT();
  const t0 = tw(i) - ANTES, n = s.length, dur = 6 / FPS;
  const fin = finN(i);
  const nar = 1 - smooth(fin, fin + 3 / FPS, t);
  const g = gris !== undefined ? smooth(gris, gris + 6 / FPS, t) : 0;
  const k = size / 90;
  return (
    <div style={{position: "absolute", left: x, top: y - BASE.g * size, fontFamily: GROT, fontSize: size, lineHeight: `${size}px`,
      fontVariationSettings: fv(wdth, 900), whiteSpace: "nowrap", color: colorPal(nar, g), opacity: vis,
      textShadow: [nar > 0.02 ? glowN(k * 0.7, nar) : ext ? glowB(k * 0.8, 1 - g) : "", ext ? extru(size, nar) : ""].filter(Boolean).join(", ") || undefined}}>
      {s.split("").map((ch, j) => (
        <span key={j} style={{opacity: clamp01((t - (t0 + (j / n) * dur)) / (2 / FPS))}}>{ch}</span>
      ))}
    </div>
  );
};

// verbo tecleado en mono: 1 letra por cuadro desde que entra la palabra, cursor naranja
export const Teclea: React.FC<{items: Item[]; x: number; y: number; size: number; vis: number; gris?: number; cursorHasta: number}> = ({items, x, y, size, vis, gris, cursorHasta}) => {
  const {t} = useT();
  const g = gris !== undefined ? smooth(gris, gris + 6 / FPS, t) : 0;
  let ultimo = -1;
  const partes = items.map((it, j) => {
    const txt = it.s ?? P[it.i].w;
    const t0 = tw(it.i) - ANTES;
    const nv = Math.max(0, Math.min(txt.length, Math.floor((t - t0) * FPS) + 1));
    if (nv > 0) ultimo = j;
    const fin = finN(it.i);
    const n = 1 - smooth(fin, fin + 3 / FPS, t);
    return (
      <span key={j} style={{color: colorPal(n, g), textShadow: n > 0.02 ? glowN(size / 140, n * (1 - g)) : undefined}}>
        {txt.slice(0, nv)}
        {j < items.length - 1 && nv === txt.length ? " " : ""}
      </span>
    );
  });
  const cursor = ultimo >= 0 && t < cursorHasta && Math.floor(t * 4) % 2 === 0;
  return (
    <div style={{position: "absolute", left: x, top: y - BASE.m * size, fontFamily: MONO, fontSize: size, lineHeight: `${size}px`,
      fontVariationSettings: "'wght' 500", whiteSpace: "pre", opacity: vis, display: "flex", alignItems: "center"}}>
      {partes}
      <span style={{display: "inline-block", width: 0.55 * size, height: 0.8 * size, marginLeft: 4, background: C.naranja,
        boxShadow: glowN(0.4, 1), opacity: cursor ? 1 : 0}} />
    </div>
  );
};

// ---------- decorado técnico (chico, gris, nunca dice nada) ----------
export const Rot: React.FC<{x: number; y: number; s: string; size?: number; color?: string; al?: "l" | "c" | "r"; op?: number}> = ({x, y, s, size = 16, color = C.gris, al = "l", op = 1}) => (
  <div style={{position: "absolute", left: x, top: y - BASE.m * size, fontFamily: MONO, fontSize: size, lineHeight: `${size}px`,
    fontVariationSettings: "'wght' 400", color, whiteSpace: "nowrap", opacity: op,     transform: `translateX(${al === "c" ? "-50%" : al === "r" ? "-100%" : "0"})`}}>
    {s}
  </div>
);

export const Tau: React.FC<{x: number; y: number; op?: number; al?: "l" | "r"}> = ({x, y, op = 1, al = "r"}) => {
  const {t} = useT();
  return <Rot x={x} y={y} s={`τ = ${t.toFixed(2)} s`} al={al} op={op} />;
};

// regla horizontal con rayitas y números
export const Regla: React.FC<{x0: number; x1: number; y: number; paso: number; cada: number; v0?: number; dv?: number; op?: number; t0: number}> = ({x0, x1, y, paso, cada, v0 = 0, dv, op = 1, t0}) => {
  const {t} = useT();
  const p = eOut((t - t0) / 0.5);
  if (p <= 0) return null;
  const n = Math.round((x1 - x0) / paso), ver = Math.floor(n * p);
  const rayas: React.ReactNode[] = [], nums: React.ReactNode[] = [];
  for (let k = 0; k <= ver; k++) {
    const x = x0 + k * paso, mayor = k % cada === 0;
    rayas.push(<path key={k} d={`M${x} ${y}v${mayor ? -12 : -6}`} stroke={C.gris} strokeWidth={1.2} />);
    if (mayor) nums.push(<Rot key={k} x={x} y={y + 20} s={`${v0 + (k / cada) * (dv ?? paso * cada)}`} size={14} al="c" op={op} />);
  }
  return (
    <>
      <Lienzo op={op}>
        <path d={`M${x0} ${y}H${x0 + (x1 - x0) * p}`} stroke={C.gris} strokeWidth={1.2} />
        {rayas}
      </Lienzo>
      {nums}
    </>
  );
};

export const Esquinas: React.FC<{x0: number; y0: number; x1: number; y1: number; l?: number; op?: number; color?: string}> = ({x0, y0, x1, y1, l = 20, op = 1, color = C.gris}) => (
  <Lienzo op={op}>
    <path d={`M${x0} ${y0 + l}V${y0}H${x0 + l} M${x1 - l} ${y0}H${x1}V${y0 + l} M${x1} ${y1 - l}V${y1}H${x1 - l} M${x0 + l} ${y1}H${x0}V${y1 - l}`}
      stroke={color} strokeWidth={1.5} fill="none" />
  </Lienzo>
);

// cruz de mira con coordenadas
export const Cruz: React.FC<{x: number; y: number; s: string; op?: number; color?: string; izq?: boolean; size?: number}> = ({x, y, s, op = 1, color = C.gris, izq, size = 14}) => (
  <>
    <Lienzo op={op}>
      <path d={`M${x - 10} ${y}H${x + 10}M${x} ${y - 10}V${y + 10}`} stroke={color} strokeWidth={color === C.naranja ? 2 : 1.4} />
    </Lienzo>
    <Rot x={izq ? x - 14 : x + 14} y={y - 10} s={s} size={size} op={op} color={color} al={izq ? "r" : "l"} />
  </>
);


// ---------- v3: luz local (efectos de Gael) ----------
export type Pt = [number, number];
const acum = (pts: Pt[]) => {
  const L = [0];
  for (let k = 1; k < pts.length; k++) L.push(L[k - 1] + Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]));
  return L;
};
// punto a la fracción p del largo de una polilínea
export const enPoli = (pts: Pt[], p: number): Pt => {
  const L = acum(pts), s = clamp01(p) * L[L.length - 1];
  for (let k = 1; k < pts.length; k++) {
    if (s <= L[k] || k === pts.length - 1) {
      const u = (s - L[k - 1]) / (L[k] - L[k - 1] || 1);
      return [lerp(pts[k - 1][0], pts[k][0], u), lerp(pts[k - 1][1], pts[k][1], u)];
    }
  }
  return pts[0];
};
export const dPoli = (pts: Pt[]) => pts.map((p, k) => `${k ? "L" : "M"}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join("");
// curva de Bézier cúbica como polilínea
export const bez = (a: Pt, b: Pt, c: Pt, d: Pt, n = 32): Pt[] =>
  Array.from({length: n + 1}, (_, k) => {
    const u = k / n, v = 1 - u;
    return [v * v * v * a[0] + 3 * v * v * u * b[0] + 3 * v * u * u * c[0] + u * u * u * d[0],
      v * v * v * a[1] + 3 * v * v * u * b[1] + 3 * v * u * u * c[1] + u * u * u * d[1]] as Pt;
  });

// el punto caliente: núcleo casi blanco, halo naranja chico y destello horizontal fino (va dentro de un Lienzo)
export const Chispa: React.FC<{x: number; y: number; k?: number; op?: number}> = ({x, y, k = 1, op = 1}) => {
  const {t} = useT();
  if (op <= 0.01) return null;
  const tit = 0.88 + 0.12 * Math.sin(t * 47 + x * 0.1); // titila apenas
  return (
    <g opacity={op * tit} transform={`translate(${x} ${y}) scale(${k})`}>
      <circle r={42} fill={C.naranja} opacity={0.55} style={{filter: "blur(18px)"}} />
      <circle r={13} fill="#FF8F4D" opacity={0.95} style={{filter: "blur(5px)"}} />
      <path d="M-70 0H70" stroke="#FFC7A0" strokeWidth={2.2} opacity={0.75} style={{filter: "blur(1px)"}} />
      <path d="M0 -20V20" stroke="#FFC7A0" strokeWidth={1.6} opacity={0.5} style={{filter: "blur(0.6px)"}} />
      <circle r={5} fill="#FFF8F0" />
    </g>
  );
};

// trazo que se dibuja con punta de luz (líneas guía, tachados, barras)
export const TrazoLuz: React.FC<{pts: Pt[]; t0: number; dur?: number; color?: string; w?: number; op?: number; k?: number}> = ({
  pts, t0, dur = 0.3, color = C.naranja, w = 3, op = 1, k = 0.8,
}) => {
  const {t} = useT();
  const u = (t - t0) / dur;
  if (u <= 0) return null;
  const p = eInOut(u);
  const [x, y] = enPoli(pts, p);
  const sop = u < 1 ? smooth(0, 0.08, u) : 1 - clamp01((t - t0 - dur) / 0.12);
  return (
    <>
      <path d={dPoli(pts)} fill="none" stroke={color} strokeWidth={w} strokeOpacity={op} strokeLinecap="round" strokeLinejoin="round"
        pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} />
      <Chispa x={x} y={y} k={k} op={sop} />
    </>
  );
};

// chispa que viaja por un conector, con una cola corta
export const ChispaViaje: React.FC<{pts: Pt[]; t0: number; dur?: number; k?: number; cola?: number}> = ({pts, t0, dur = 0.28, k = 0.75, cola = 0.3}) => {
  const {t} = useT();
  const u = (t - t0) / dur;
  if (u <= 0 || u >= 1.2) return null;
  const p = eInOut(Math.min(u, 1));
  const [x, y] = enPoli(pts, p);
  const op = u < 1 ? smooth(0, 0.1, u) : 1 - (u - 1) / 0.2;
  return (
    <>
      <path d={dPoli(pts)} fill="none" stroke="#FF7A33" strokeWidth={3} strokeLinecap="round" pathLength={1}
        strokeDasharray={`${cola} 3`} strokeDashoffset={-(p - cola)} opacity={op * 0.85} />
      <Chispa x={x} y={y} k={k} op={op} />
    </>
  );
};

// cursor de mouse (flecha blanca simple) que va de punto en punto y hace clic en cada uno
export const Cursor: React.FC<{pasos: {x: number; y: number; t: number; c?: boolean}[]; t0: number; t1: number; k?: number}> = ({pasos, t0, t1, k = 1.5}) => {
  const {t} = useT();
  const op = smooth(t0, t0 + 0.12, t) * (1 - smooth(t1 - 0.15, t1, t));
  if (op <= 0) return null;
  let x = pasos[0].x, y = pasos[0].y, clic = 9;
  for (let j = 1; j < pasos.length; j++) {
    const a = pasos[j - 1], b = pasos[j];
    if (t >= a.t) {
      const q = eInOut((t - a.t) / Math.max(0.05, b.t - a.t - 0.08));
      x = lerp(a.x, b.x, q); y = lerp(a.y, b.y, q);
    }
  }
  pasos.forEach((p, j) => { if (j > 0 && t >= p.t && p.c !== false) clic = (t - p.t) * FPS; });
  const s = clic < 3 ? 0.84 : 1;
  const r = clic < 7 ? clic / 7 : 2;
  return (
    <g opacity={op}>
      {r < 1 && <circle cx={x} cy={y} r={10 + 24 * r} fill="none" stroke={C.blanco} strokeWidth={2} opacity={0.7 * (1 - r)} />}
      <path d="M0 0L0 34L9 26L15.5 40L21.5 37.2L15 23.8L27 23.8Z" fill={C.blanco} stroke={C.fondo} strokeWidth={1.6} strokeLinejoin="round"
        transform={`translate(${x} ${y}) scale(${k * s})`} />
    </g>
  );
};
