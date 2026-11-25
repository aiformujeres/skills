// Kit 3D del 06 (03/10/26): todo lo común de las escenas hechas con el método de E5 (objetos reales en planos CSS 3D
// sobre un piso de grilla, cámara que viaja entre ellos). Reglas de uso: trabajo/SISTEMA_3D.md. Ejemplo completo:
// src/escenas3d/e5.tsx. NO editar desde las escenas: lo que falte va en el archivo de la escena.
import React, {createContext, useContext} from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import {Chispa, ChispaViaje, Cursor, Pt, TCtx, TrazoLuz, bez, dPoli, enPoli} from "./comp";
import {BASE, C, FPS, GROT, MONO, clamp01, colorPal, eOut, extru, fv, glowB, glowN, lerp, smooth} from "./sis";

// luz local y trazos (viven en comp.tsx; se usan dentro de un <svg> de pantalla o de una Capa)
export {Chispa, ChispaViaje, Cursor, TrazoLuz, bez, dPoli, enPoli};
export type {Pt};

// ---------- constantes del escenario ----------
export const PP = 1500; // perspectiva (distancia del ojo): un plano a PP del ojo se ve a escala 1
export const OX = 540, OY = 759; // centro de la zona segura = punto de fuga
export const FY = 640; // altura del piso (y hacia abajo)
export const RAD = Math.PI / 180;
// colores de los objetos (el resto está en C de sis.ts)
export const PAPEL = "#E6E1D9", TINTA = "#1C1D24", TINTA2 = "#55565F";
export const PANEL = "#14161E", BORDE = "#343748", LINEA = "#262938";

// ---------- utilidades de tiempo ----------
export const rnd = (s: number) => {
  const x = Math.sin(s * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
// llegada: v4 era un resorte con rebote (≈12 %, 1 - e^-6x cos 9x); v5 (fluido) llega suave sin rebote
export const res = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.pow(1 - x, 3));
export const entra = (t: number, t0: number, d: number) => res((t - t0) / d);
// rápido al principio y cola larga (pico de velocidad a 1/3), velocidad 0 en los dos extremos
export const eLargo = (x: number) => {
  const k = clamp01(x);
  return 1 - Math.pow(1 - k, 3) * (1 + 3 * k);
};
// destello: sube rápido hasta tp y se apaga con cola b
// v5 (fluido): sube 2,2 veces y baja 1,5 veces más lento que lo que pida cada escena
export const pulso = (t: number, tp: number, a0 = 0.06, b0 = 0.25, a = a0 * 2.2, b = b0 * 1.5) => (t < tp ? Math.exp(-Math.pow((tp - t) / a, 2)) : Math.exp(-(t - tp) / b));

// =====================================================================================
// CÁMARA en órbita: objetivo (tx, ty, tz), distancia D, giro (yaw), inclinación (pitch), alabeo (roll), lente P
// =====================================================================================
export type Cam = {tx: number; ty: number; tz: number; D: number; yaw: number; pitch: number; roll: number; P: number};
export type V3 = [number, number, number];
export const camPos = (c: Cam): V3 => {
  const y = c.yaw * RAD, p = c.pitch * RAD;
  return [c.tx - c.D * Math.cos(p) * Math.sin(y), c.ty - c.D * Math.sin(p), c.tz + c.D * Math.cos(p) * Math.cos(y)];
};
// mundo -> cámara (x, y, profundidad); mismas operaciones que el transform CSS de la cámara
export const aCam = (c: Cam, p: V3): V3 => {
  const P = camPos(c);
  let x = p[0] - P[0], y = p[1] - P[1], z = p[2] - P[2];
  const cy = Math.cos(c.yaw * RAD), sy = Math.sin(c.yaw * RAD);
  [x, z] = [x * cy + z * sy, -x * sy + z * cy];
  const cp = Math.cos(-c.pitch * RAD), sp = Math.sin(-c.pitch * RAD);
  [y, z] = [y * cp - z * sp, y * sp + z * cp];
  const cr = Math.cos(c.roll * RAD), sr = Math.sin(c.roll * RAD);
  [x, y] = [x * cr - y * sr, x * sr + y * cr];
  return [x, y, -z];
};
export const enPant = (v: V3, P: number): Pt => [OX + (v[0] * P) / v[2], OY + (v[1] * P) / v[2]];
export const proy = (c: Cam, p: V3) => enPant(aCam(c, p), c.P);
export const camCSS = (c: Cam) => {
  const P = camPos(c);
  return `translateZ(${c.P}px) rotateZ(${c.roll}deg) rotateX(${-c.pitch}deg) rotateY(${c.yaw}deg) translate3d(${-P[0]}px,${-P[1]}px,${-P[2]}px)`;
};

// objeto en el mundo: centro del grupo y giro propio sobre el eje vertical
export type Obj = {x: number; y: number; z: number; ry: number};
export const aMundo = (o: Obj, l: V3): V3 => {
  const c = Math.cos(o.ry * RAD), s = Math.sin(o.ry * RAD);
  return [o.x + l[0] * c + l[2] * s, o.y + l[1], o.z - l[0] * s + l[2] * c];
};
// cámara mirando a un objeto (dy corre el objetivo hacia arriba o abajo)
export const camA = (o: Obj, D: number, yaw: number, pitch: number, roll = 0, dy = 0, P = PP): Cam => ({tx: o.x, ty: o.y + dy, tz: o.z, D, yaw, pitch, roll, P});
export const mezCam = (a: Cam, b: Cam, k: number): Cam => ({
  tx: lerp(a.tx, b.tx, k), ty: lerp(a.ty, b.ty, k), tz: lerp(a.tz, b.tz, k), D: Math.exp(lerp(Math.log(a.D), Math.log(b.D), k)),
  yaw: lerp(a.yaw, b.yaw, k), pitch: lerp(a.pitch, b.pitch, k), roll: lerp(a.roll, b.roll, k), P: Math.exp(lerp(Math.log(a.P), Math.log(b.P), k)),
});
// tramos de cámara: viaje (curva eViaje, con giro/bache/alabeo que suben y bajan en el medio) o deriva lineal (x) => x
export type Fase = {t0: number; t1: number; a: Cam; b: Cam; e: (x: number) => number; giro?: number; bache?: number; alabeo?: number};
export const camFases = (fases: Fase[], t: number): Cam => {
  const f = fases.find((q) => t < q.t1) ?? fases[fases.length - 1];
  const u = clamp01((t - f.t0) / (f.t1 - f.t0)), k = f.e(u), s = Math.sin(Math.PI * k);
  const c = mezCam(f.a, f.b, k);
  c.yaw += (f.giro ?? 0) * s;
  c.D *= 1 + (f.bache ?? 0) * s;
  c.roll += (f.alabeo ?? 0) * s;
  return c;
};
// sacudón corto de un golpe (sumarlo a c.ty): amplitud en unidades del mundo
// v5 (fluido): 25 % de la amplitud y más lento (era el golpe que hacía sentir todo acelerado)
export const sacudon = (t: number, t0: number, amp = 9, dur = 0.3) =>
  t > t0 && t < t0 + dur ? 0.25 * amp * Math.exp(-(t - t0) / 0.08) * Math.sin((t - t0) * 40) : 0;

// profundidad de campo por objeto: lo que está más cerca que el foco se desenfoca y oscurece fuerte; lo de atrás, suave
export const dof = (c: Cam, o: Obj, kFoco = 1) => {
  const d = aCam(c, [o.x, o.y, o.z])[2];
  const F = c.D * kFoco;
  const r = (d - F) / F;
  const b = r > 0 ? Math.min(2.6, 3.4 * Math.max(0, r - 0.12)) : Math.min(7, 12 * Math.max(0, -r - 0.12));
  const br = r > 0 ? 1 - 0.42 * clamp01(r / 1.1) : 1 - 0.62 * clamp01((-r - 0.1) / 0.4);
  return b < 0.05 && br > 0.995 ? undefined : `blur(${b.toFixed(2)}px) brightness(${br.toFixed(3)})`;
};

// =====================================================================================
// ESCENARIO y PLANOS
// =====================================================================================
// contenedor 3D: perspectiva con fuga en el centro de la zona y la cámara aplicada; adentro van las Capas
export const Escenario: React.FC<{c: Cam; children: React.ReactNode}> = ({c, children}) => (
  <div style={{position: "absolute", inset: 0, perspective: c.P, perspectiveOrigin: `${OX}px ${OY}px`}}>
    <div style={{position: "absolute", left: OX, top: OY, width: 0, height: 0, transformStyle: "preserve-3d", transformOrigin: "0 0", transform: camCSS(c)}}>
      {children}
    </div>
  </div>
);
// plano en el mundo anclado a un objeto: (x, y, z) local, tamaño w x h; extra = transform local (bisagras, rebotes)
export const Capa: React.FC<{o: Obj; x: number; y: number; z?: number; w: number; h: number; extra?: string; filtro?: string; op?: number; children?: React.ReactNode}> = ({
  o, x, y, z = 0, w, h, extra = "", filtro, op = 1, children,
}) => (op <= 0.004 ? null : (
  <div style={{position: "absolute", left: 0, top: 0, width: w, height: h, transformOrigin: "0 0", opacity: op,
    filter: filtro, transform: `translate3d(${o.x}px,${o.y}px,${o.z}px) rotateY(${o.ry}deg) translate3d(${x}px,${y}px,${z}px) ${extra}`}}>
    {children}
  </div>
));
// bisagra: el plano se levanta girando sobre su borde de abajo (ang 82 = acostado, 0 = parado). Usar en `extra`.
export const bisagra = (h: number, ang: number) => `translate3d(0px,${h}px,0px) rotateX(${ang}deg) translate3d(0px,${-h}px,0px)`;
export const Svg: React.FC<{w: number; h: number; children: React.ReactNode}> = ({w, h, children}) => (
  <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{position: "absolute", left: 0, top: 0, overflow: "visible"}}>{children}</svg>
);
// número o rótulo de decorado (mono): solo números, coordenadas, "fig. 0N"
export const Num: React.FC<{x: number; y: number; s: string; size?: number; color?: string; al?: "start" | "middle" | "end"; w?: number}> = ({x, y, s, size = 13, color = C.gris, al = "start", w = 400}) => (
  <text x={x} y={y} fontFamily="JBMono" fontSize={size} fill={color} textAnchor={al} style={{fontVariationSettings: `'wght' ${w}`}}>{s}</text>
);
// borde naranja que destella sobre un plano (op = pulso(t, tp, 0.04, 0.22))
export const Destello: React.FC<{op: number}> = ({op}) =>
  op > 0.01 ? <div style={{position: "absolute", inset: -3, border: `3px solid ${C.naranja}`, opacity: op, boxShadow: glowN(1, op)}} /> : null;

// =====================================================================================
// PISO de grilla en perspectiva (proyectado a mano: líneas nítidas que se apagan con la distancia)
// =====================================================================================
export type Marca = {o: Obj; t: number}; // cruz con coordenadas en el piso bajo un objeto, desde t
export const Piso: React.FC<{c: Cam; t: number; marcas?: Marca[]; fy?: number; rango?: [number, number, number, number]; niebla?: [number, number]}> = ({
  c, t, marcas = [], fy = FY, rango = [-2400, 3000, -6400, 2600], niebla = [1400, 6500],
}) => {
  const L = 200, N = 8;
  const [x0, x1, z0, z1] = rango;
  const capas: string[][] = [Array.from({length: N}, () => ""), Array.from({length: N}, () => "")];
  const linea = (a: V3, b: V3, may: number) => {
    const S = 12;
    for (let s = 0; s < S; s++) {
      let A = aCam(c, [lerp(a[0], b[0], s / S), fy, lerp(a[2], b[2], s / S)]);
      let B = aCam(c, [lerp(a[0], b[0], (s + 1) / S), fy, lerp(a[2], b[2], (s + 1) / S)]);
      const near = 80;
      if (A[2] < near && B[2] < near) continue;
      if (A[2] < near) { const k = (near - A[2]) / (B[2] - A[2]); A = [lerp(A[0], B[0], k), lerp(A[1], B[1], k), near]; }
      if (B[2] < near) { const k = (near - B[2]) / (A[2] - B[2]); B = [lerp(B[0], A[0], k), lerp(B[1], A[1], k), near]; }
      const dm = (A[2] + B[2]) / 2;
      const nb = clamp01(1 - (dm - niebla[0]) / niebla[1]) * clamp01(dm / 500);
      const q = Math.round(nb * (N - 1));
      if (q <= 0) continue;
      const pa = enPant(A, c.P), pb = enPant(B, c.P);
      capas[may][q] += `M${pa[0].toFixed(1)} ${pa[1].toFixed(1)}L${pb[0].toFixed(1)} ${pb[1].toFixed(1)}`;
    }
  };
  for (let x = x0; x <= x1; x += L) linea([x, fy, z0], [x, fy, z1], x % 800 === 0 ? 1 : 0);
  for (let z = z0; z <= z1; z += L) linea([x0, fy, z], [x1, fy, z], z % 800 === 0 ? 1 : 0);
  return (
    <>
      {capas.map((cs, may) => cs.map((d, q) => (d ? <path key={`${may}-${q}`} d={d} stroke="#C9CCD8" strokeOpacity={(may ? 0.3 : 0.15) * (q / (N - 1))} strokeWidth={1.2} fill="none" /> : null)))}
      {marcas.map(({o, t: ta}, k) => {
        if (t < ta) return null;
        const p = aCam(c, [o.x, fy, o.z]);
        if (p[2] < 200) return null;
        const s = enPant(p, c.P), e = c.P / p[2];
        return (
          <g key={k} opacity={clamp01((t - ta) / 0.3) * clamp01(1 - (p[2] - 2500) / 6000)}>
            <path d={`M${s[0] - 16 * e} ${s[1]}H${s[0] + 16 * e}M${s[0]} ${s[1] - 9 * e}V${s[1] + 9 * e}`} stroke={C.gris} strokeWidth={1.4} />
            <text x={s[0] + 20 * e} y={s[1] - 8 * e} fontFamily="JBMono" fontSize={15} fill={C.gris}>{`(${Math.round(o.x)}, ${Math.round(o.z)})`}</text>
          </g>
        );
      })}
    </>
  );
};
// sombra de un cuerpo en el piso (rectángulo x0-x1 por ±70 de fondo) y líneas de caída desde la base del cuerpo (yb local)
export type Cuerpo = {o: Obj; x0: number; x1: number; yb: number; op: number};
export const Sombras: React.FC<{c: Cam; items: Cuerpo[]; fy?: number}> = ({c, items, fy = FY}) => (
  <>
    {items.map((it, k) => {
      if (it.op <= 0) return null;
      const esq = [[it.x0, -70], [it.x1, -70], [it.x1, 70], [it.x0, 70]].map(([x, z]) => aCam(c, aMundo({...it.o, y: fy}, [x, 0, z])));
      if (esq.some((p) => p[2] < 150)) return null;
      const pts = esq.map((p) => enPant(p, c.P));
      const caida = [it.x0, it.x1].map((x) => [proy(c, aMundo(it.o, [x, it.yb, 0])), proy(c, aMundo({...it.o, y: fy}, [x, 0, 0]))]);
      return (
        <g key={k} opacity={it.op}>
          <path d={`${dPoli(pts)}Z`} fill="#000" opacity={0.6} style={{filter: "blur(14px)"}} />
          {caida.map(([a, b], j) => <path key={j} d={`M${a[0]} ${a[1]}L${b[0]} ${b[1]}`} stroke={C.gris} strokeWidth={1.2} strokeDasharray="4 5" opacity={0.6} />)}
        </g>
      );
    })}
  </>
);
// cable por el piso (puntos ya proyectados a pantalla): aparece oscuro en t0, se dibuja con punta de luz, brilla y
// lo recorre una chispa
export const Cable: React.FC<{t: number; pts: Pt[]; t0: number; dib: [number, number]; chispa: [number, number]; k?: number; cola?: number}> = ({
  t, pts, t0, dib, chispa, k = 1.05, cola = 0.18,
}) => (t <= t0 || pts.length < 2 ? null : (
  <>
    <path d={dPoli(pts)} fill="none" stroke="#3A2A22" strokeWidth={6} opacity={clamp01((t - t0) / 0.2)} />
    <path d={dPoli(pts)} fill="none" stroke={C.naranja} strokeWidth={9} opacity={0.22 * clamp01((t - (chispa[0] - 0.04)) / 0.15)} style={{filter: "blur(6px)"}} />
    <TrazoLuz pts={pts} t0={dib[0]} dur={dib[1]} w={2.5} k={0.8} />
    <ChispaViaje pts={pts} t0={chispa[0]} dur={chispa[1]} k={k} cola={cola} />
  </>
));

// =====================================================================================
// PALABRAS: verbo en mono tecleado y sustantivo grande (Archivo 900), naranja mientras suena y después blanco
// =====================================================================================
// visibilidad del texto legible (la pone Escena3D: se apaga al salir y se prende al terminar de entrar)
export const TxtCtx = createContext(1);
export type W = {s: string; t: number; fin: number}; // palabra, segundo en que suena, segundo en que termina
// naranja de 1 a 0: dura hasta el fin de la palabra (mínimo 0,2 s) y se apaga en 3 cuadros
export const nar = (t: number, w: W) => 1 - smooth(Math.max(w.fin, w.t + 0.2), Math.max(w.fin, w.t + 0.2) + 3 / FPS, t);
// verbo tecleado: cada palabra entra letra a letra desde 2 cuadros antes de sonar, con cursor naranja que titila
export const Verbo: React.FC<{t: number; ws: W[]; x: number; y: number; size: number; cursorHasta: number}> = ({t, ws, x, y, size, cursorHasta}) => {
  const vis = useContext(TxtCtx);
  let ult = -1;
  const partes = ws.map((w, j) => {
    const nv = Math.max(0, Math.min(w.s.length, Math.floor((t - (w.t - 2 / FPS)) * FPS) + 1));
    if (nv > 0) ult = j;
    const n = nar(t, w);
    return (
      <span key={j} style={{color: colorPal(n, 0), textShadow: n > 0.02 ? glowN(size / 150, n) : undefined}}>
        {w.s.slice(0, nv)}{j < ws.length - 1 && nv === w.s.length ? " " : ""}
      </span>
    );
  });
  const cur = ult >= 0 && t < cursorHasta && Math.floor(t * 5) % 2 === 0;
  return (
    <div style={{position: "absolute", left: x, top: y - BASE.m * size, fontFamily: MONO, fontSize: size, lineHeight: `${size}px`,
      fontVariationSettings: "'wght' 500", whiteSpace: "pre", display: "flex", alignItems: "center", opacity: vis < 1 ? vis : undefined}}>
      {partes}
      <span style={{display: "inline-block", width: 0.55 * size, height: 0.78 * size, marginLeft: 3, background: C.naranja, opacity: cur ? 1 : 0}} />
    </div>
  );
};
// sustantivo: letra por letra de izquierda a derecha (6 cuadros), sube con inercia; caida = cae letra por letra en 3D
export const Sust: React.FC<{t: number; w: W; x: number; y: number; size: number; wdth: number; gris?: number; caida?: boolean}> = ({t, w, x, y, size, wdth, gris = 0, caida}) => {
  const vis = useContext(TxtCtx);
  const n = nar(t, w), t0 = w.t - 2 / FPS, L = w.s.length;
  const k = size / 90;
  const sombra = [n > 0.02 ? glowN(k * 0.7, n) : glowB(k, 0.8), n < 0.98 ? extru(size, n) : ""].filter(Boolean).join(", ");
  return (
    <div style={{position: "absolute", left: x, top: y - BASE.g * size, fontFamily: GROT, fontSize: size, lineHeight: `${size}px`,
      fontVariationSettings: fv(wdth, 900), whiteSpace: "nowrap", color: colorPal(n, gris), textShadow: sombra,
      perspective: caida ? 700 : undefined, opacity: vis < 1 ? vis : undefined}}>
      {w.s.split("").map((ch, j) => {
        const tj = t0 + (j / L) * (caida ? 8 : 6) / FPS;
        const a = (t - tj) / (caida ? 0.34 : 0.2);
        const e = caida ? res(a) : eOut(a);
        const op = clamp01((t - tj) / (2 / FPS));
        const tr = caida
          ? `translateY(${-0.55 * size * (1 - e)}px) translateZ(${260 * (1 - e)}px) rotateX(${-75 * (1 - e)}deg)`
          : `translateY(${0.2 * size * (1 - e)}px)`;
        return <span key={j} style={{display: "inline-block", opacity: op, transform: tr, transformOrigin: "50% 80%",
          filter: a < 1 && a > 0 ? `blur(${5 * (1 - clamp01(a))}px)` : undefined}}>{ch}</span>;
      })}
    </div>
  );
};
// rótulo de un objeto: verbo (mono 50) arriba y sustantivo (Archivo 900, 120) abajo; va en una Capa del objeto,
// 40 px delante del cuerpo (en E5: <Capa o={o} x={-390} y={-470} z={40} w={900} h={260} op={rot}>)
export const Rotulo: React.FC<{t: number; ws: W[]; n: W; cursorHasta: number; vSize?: number; nSize?: number; wdth?: number; yv?: number; yn?: number}> = ({
  t, ws, n, cursorHasta, vSize = 50, nSize = 120, wdth = 112, yv = 64, yn = 205,
}) => (
  <div style={{position: "absolute", inset: 0}}>
    <Verbo t={t} ws={ws} x={0} y={yv} size={vSize} cursorHasta={cursorHasta} />
    <Sust t={t} w={n} x={-3} y={yn} size={nSize} wdth={wdth} />
  </div>
);

// =====================================================================================
// FONDO, VIÑETA, MOVIMIENTO
// =====================================================================================
export const Fondo3D: React.FC = () => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse 760px 980px at 540px 700px, #1C1E2A 0%, ${C.fondo} 58%, #0A0B10 100%)`}} />
);
export const Vineta: React.FC = () => (
  <AbsoluteFill style={{background: "radial-gradient(ellipse 880px 1260px at 540px 830px, rgba(0,0,0,0) 0%, rgba(0,0,0,0) 56%, rgba(0,0,0,0.45) 82%, rgba(0,0,0,0.88) 100%)", pointerEvents: "none"}} />
);
// cuánto se mueve la imagen en un cuadro (px de pantalla), mirando dos esquinas de cada objeto
export const movDe = (camara: (t: number) => Cam, objetos: (t: number) => Obj[], t: number, esq: V3[] = [[-400, -400, 0], [400, 400, 0]]) => {
  const a = camara(t - 0.5 / FPS), b = camara(t + 0.5 / FPS);
  const oa = objetos(t - 0.5 / FPS), ob = objetos(t + 0.5 / FPS);
  let m = 0;
  for (let i = 0; i < oa.length; i++) {
    for (const l of esq) {
      const pa = aCam(a, aMundo(oa[i], l)), pb = aCam(b, aMundo(ob[i], l));
      if (pa[2] < 300 || pb[2] < 300) continue;
      const sa = enPant(pa, a.P), sb = enPant(pb, b.P);
      if (sa[0] < -600 || sa[0] > 1700 || sa[1] < -600 || sa[1] > 2500) continue;
      m = Math.max(m, Math.hypot(sb[0] - sa[0], sb[1] - sa[1]));
    }
  }
  return m;
};

// =====================================================================================
// ENTRADA Y SALIDA de cada escena (5 cuadros cada una). Dir = hacia dónde se mueve el CONTENIDO en pantalla en el
// corte; la salida de una escena y la entrada de la siguiente usan la misma, así el corte seco cae en el medio de un
// solo viaje. "adentro" = empuje (el contenido crece), "afuera" = la cámara se aleja (se achica), "nada" = sin viaje.
// =====================================================================================
export type Dir = "izq" | "der" | "arriba" | "abajo" | "adentro" | "afuera" | "nada";
export const DERIVA = 0.04;
export const TRANS = 9 / FPS; // v4: 5 cuadros (barrido seco); v5: 9, viaje más largo y suave
const LARGO = {h: 400, v: 520}, ZOOM = 3, BACHE = 0.08, ALABEO = 1.4;
type Paso = {dx: number; dy: number; s: number; rz: number; vis: number};
const paso1 = (dir: Dir, h: number, lado: 1 | -1): Paso => {
  // h: 0 lejos del corte, 1 en el corte. lado: -1 = entrada (viene de atrás), +1 = salida (se va adelante)
  const p: Paso = {dx: 0, dy: 0, s: 1, rz: 0, vis: 1};
  if (dir === "nada") return p;
  if (dir === "adentro" || dir === "afuera") {
    p.s = Math.pow(ZOOM, (dir === "adentro" ? 1 : -1) * lado * h);
    return p;
  }
  const v = {izq: [-1, 0], der: [1, 0], arriba: [0, -1], abajo: [0, 1]}[dir];
  const L = v[0] ? LARGO.h : LARGO.v;
  p.dx = lado * L * h * v[0]; p.dy = lado * L * h * v[1];
  p.s = 1 - BACHE * h;
  p.rz = ALABEO * h * (v[0] || v[1]);
  return p;
};
// paso de pantalla a tiempo t para una escena [ini, fin)
export const paso = (t: number, ini: number, fin: number, entra: Dir, sale: Dir): Paso => {
  const u = (t - ini) / TRANS, w = (t - (fin - TRANS)) / TRANS;
  if (u < 1 && entra !== "nada") {
    const p = paso1(entra, Math.pow(clamp01(1 - u), 2), -1); // (1-u)^2: velocidad máxima en el corte
    p.vis = smooth(0.55, 1, u);
    return p;
  }
  if (w > 0 && sale !== "nada") {
    const p = paso1(sale, Math.pow(Math.min(1, w), 2), 1);
    p.vis = 1 - smooth(0, 0.45, w);
    return p;
  }
  return {dx: 0, dy: 0, s: 1, rz: 0, vis: 1};
};
// velocidad del paso en px de pantalla por cuadro (para el desenfoque)
const velPaso = (t: number, ini: number, fin: number, entra: Dir, sale: Dir) => {
  const a = paso(t - 0.5 / FPS, ini, fin, entra, sale), b = paso(t + 0.5 / FPS, ini, fin, entra, sale);
  return {vx: b.dx - a.dx, vy: b.dy - a.dy, vs: Math.abs(Math.log(b.s / a.s)) * 900};
};

// =====================================================================================
// TIEMPO de la escena (segundos de la voz) y ESCENA3D: copias para el desenfoque, doble imagen, entrada/salida, viñeta
// =====================================================================================
export type PropsEscena = {ini: number; fin: number; entra: Dir; sale: Dir};
export const SinVinetaCtx = createContext(false); // VideoEntero pone una sola viñeta encima de las dos escenas del viaje
export const TiempoCtx = createContext<number | null>(null); // lo usa Muestras3D para mostrar segundos sueltos
export const useTiempo = (ini: number) => {
  const f = useCurrentFrame();
  const fijo = useContext(TiempoCtx);
  return fijo ?? ini + f / FPS;
};
// mundo(t): la escena entera a tiempo t SIN fondo (lo pone Escena3D). mov(t): px que se mueve la imagen en un cuadro
// por la cámara y los objetos (movDe). vineta(t): fuerza de la viñeta de 0 a 1 (E10 la baja en la pantalla naranja).
export const Escena3D: React.FC<PropsEscena & {t: number; mundo: (t: number) => React.ReactNode; mov?: (t: number) => number; vineta?: (t: number) => number}> = ({
  t, ini, fin, entra, sale, mundo, mov, vineta,
}) => {
  const sinV = useContext(SinVinetaCtx);
  const vp = velPaso(t, ini, fin, entra, sale);
  const vPaso = Math.max(Math.hypot(vp.vx, vp.vy), vp.vs);
  const m = (mov ? mov(t) : 0) + vPaso;
  const K = Math.max(1, Math.min(9, Math.ceil(m / 14)));
  const copias = Array.from({length: K}, (_, k) => (K === 1 ? t : t + (k / (K - 1) - 0.5) * (0.5 / FPS)));
  const doble = clamp01((m - 80) / 120);
  // desenfoque direccional solo en la entrada y la salida (los viajes internos usan copias)
  const bx = Math.min(40, Math.abs(vp.vx) * 0.14), by = Math.min(40, Math.abs(vp.vy) * 0.14), bz = Math.min(12, vp.vs * 0.012);
  const conDir = bx + by > 0.5;
  const capa = (tc: number, key: string | number, extra: React.CSSProperties = {}) => {
    const p = paso(tc, ini, fin, entra, sale);
    // v5 (fluido): empuje lento y constante de toda la escena, así la imagen nunca queda quieta entre un golpe y otro
    const der = 1 + DERIVA * clamp01((tc - ini) / Math.max(0.5, fin - ini));
    const tr = `translate(${p.dx}px,${p.dy}px) rotate(${p.rz}deg) scale(${p.s * der})`;
    const filtro = conDir ? "url(#k3dDir)" : bz > 0.3 ? `blur(${bz.toFixed(1)}px)` : undefined;
    return (
      <AbsoluteFill key={key} style={extra}>
        <Fondo3D />
        <AbsoluteFill style={{transform: tr, transformOrigin: `${OX}px ${OY}px`, filter: filtro}}>
          <TxtCtx.Provider value={p.vis}>
            <TCtx.Provider value={{t: tc, cam: {ax: 0, ay: 0, z: 1, rz: 0, tilt: 0}}}>{mundo(tc)}</TCtx.Provider>
          </TxtCtx.Provider>
        </AbsoluteFill>
      </AbsoluteFill>
    );
  };
  return (
    <AbsoluteFill style={{background: C.fondo, overflow: "hidden"}}>
      {conDir && (
        <svg width={0} height={0} style={{position: "absolute"}}>
          <filter id="k3dDir" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation={`${bx.toFixed(1)} ${by.toFixed(1)}`} /></filter>
        </svg>
      )}
      {copias.map((tc, k) => capa(tc, k, {opacity: 1 / (k + 1)}))}
      {doble > 0.02 && capa(t - 1.6 / FPS, "doble", {opacity: 0.22 * doble, mixBlendMode: "lighten"})}
      {!sinV && (vineta ? vineta(t) : 1) > 0.01 && <AbsoluteFill style={{opacity: vineta ? vineta(t) : 1}}><Vineta /></AbsoluteFill>}
    </AbsoluteFill>
  );
};

// escena que todavía no existe: fondo y el nombre chico (cada agente reemplaza su archivo e<n>.tsx)
const RotProv: React.FC<{s: string}> = ({s}) => (
  <AbsoluteFill style={{alignItems: "center", justifyContent: "center"}}>
    <div style={{fontFamily: MONO, fontSize: 44, color: C.gris, fontVariationSettings: "'wght' 500", opacity: useContext(TxtCtx)}}>{s}</div>
  </AbsoluteFill>
);
export const Provisorio: React.FC<PropsEscena & {nombre: string}> = ({ini, fin, entra, sale, nombre}) => {
  const t = useTiempo(ini);
  return <Escena3D t={t} ini={ini} fin={fin} entra={entra} sale={sale} mundo={(tc) => <RotProv s={`${nombre} · ${tc.toFixed(2)}`} />} />;
};
