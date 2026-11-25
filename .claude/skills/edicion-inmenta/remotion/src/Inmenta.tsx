// Estilo inmenta (v8 del 06 aprobada el 03/10/26): la oficina de la IA con la persona real encima (cuadros/ y persona/
// de persona_real.py), texto entre la pared y la persona o delante, cámara con un plano por corte.
// Todo lo del video sale de datos.ts (lo escribe plan.py): FPS, DUR, CAMARA, GRIS, BLOQUES.
// Tipos de bloque:
// - titulo: complemento en serif fina arriba (palabra por palabra) y la clave grande en grotesca abajo (inmenta 08).
// - recortado: la serif muerde la clave con un contorno de 15 px y deja ver la escena (inmenta 10).
// - mano: cada palabra sale de un punto de la mano de la IA y sube a su lugar en 4 cuadros (inmenta 09).
// - libre: elementos sueltos (grotesca, serif o manuscrita) con su x, y y tamaño; con detras: true va entre la pared y
//   la persona (el hook y el 50 partido por la cabeza del 06).
import React from "react";
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from "remotion";
import {BLOQUES, CAMARA, FPS, GRIS} from "./datos";

// sobre la pared clara de la IA el amarillo del 01 da contraste 1,0-1,8: rojo profundo del 09 de inmenta (3,2-5,9);
// en el blanco y negro va en negro y vuelve a rojo con el color (como el naranja del 09)
const ROJO = "#b30d14";
let TINTA = ROJO;
const GROT = "Archivo Black";
const SERIF = "Instrument Serif";
const MANUS = "Sacramento";
const CAP = 0.71; // Archivo Black
const SCAP = 0.74; // Instrument Serif: alto de mayúscula / tamaño
const pad = (n: number) => String(n).padStart(4, "0");
const desde = (t: number, t0: number) => (t >= t0 - 1e-6 ? 1 : 0);
const easeOut = (x: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
const suave = (x: number) => {
  const u = Math.min(1, Math.max(0, x));
  return u * u * (3 - 2 * u);
};

// ---------------------------------------------------------------- cámara
// Un plano por corte del crudo, alternando abierto y cerrado (x1,3 o más sobre cómo terminó el anterior), anclado
// arriba de la frente (la cabeza crece hacia abajo y no sube al texto), con una deriva lenta adentro de cada plano
// (inmenta 3,6 %/s). golpe: acercamiento en 3 cuadros (el blanco y negro, como el zoom del 08). acercar: [cuánto,
// segundos] en vez de deriva (el hook se acerca 6 % en 1,8 s contra el texto quieto). abierto: escala del plano abierto
// (1,07 si la IA es oscura abajo).
type Plano = {f: number; cerrado: boolean; ojos: [number, number]; golpe?: boolean; deriva?: number; abierto?: number; acercar?: [number, number]};
const PLANOS = CAMARA.planos as Plano[];
const DERIVA: number = CAMARA.deriva;
const SALTO: number = CAMARA.salto;
const ESCALAS: number[] = [];
const planoDe = (f: number) => {
  let i = 0;
  while (i + 1 < PLANOS.length && PLANOS[i + 1].f <= f) i++;
  return i;
};
const escala = (f: number): number => {
  if (f < 0) return 1;
  if (ESCALAS[f] !== undefined) return ESCALAS[f];
  const i = planoDe(f);
  const p = PLANOS[i];
  let s: number;
  if (p.acercar) s = (p.abierto ?? 1) * (1 + p.acercar[0] * suave((f - p.f) / FPS / p.acercar[1]));
  else {
    const antes = escala(p.f - 1);
    const s0 = p.cerrado ? Math.max(SALTO, SALTO * antes) : p.abierto ?? 1;
    const d = 1 + (p.deriva ?? DERIVA) * (f - p.f) / FPS;
    s = p.golpe ? (antes + (s0 - antes) * easeOut((f - p.f + 1) / 3)) * d : s0 * d;
  }
  ESCALAS[f] = s;
  return s;
};
const camara = (f: number) => {
  const p = PLANOS[planoDe(f)];
  return {s: escala(f), ax: p.ojos[0], ay: p.ojos[1]};
};
const transformar = (f: number) => {
  const {s, ax, ay} = camara(f);
  return `translate(${ax}px, ${ay}px) scale(${s}) translate(${-ax}px, ${-ay}px)`;
};
const aPantalla = (x: number, y: number, f: number) => {
  const {s, ax, ay} = camara(f);
  return {x: ax + (x - ax) * s, y: ay + (y - ay) * s};
};
// blanco y negro de GRIS.ini a GRIS.fin (cuadros); el color vuelve en 4 cuadros
const gris = (f: number) => {
  if (!GRIS) return 0;
  const c = GRIS.fin;
  if (f < GRIS.ini || f >= c + 3) return 0;
  if (f < c - 1) return 1;
  return Math.max(0, (c + 3 - f) / 4);
};

// ---------------------------------------------------------------- letras
type Ancla = "start" | "middle" | "end";
const Grot: React.FC<{x: number; top: number; cap: number; anchor?: Ancla; ls?: number; op?: number; children: React.ReactNode}> = ({x, top, cap, anchor = "middle", ls = 0, op = 1, children}) => (
  <text x={x} y={top + cap} fontFamily={GROT} fontSize={cap / CAP} fill={TINTA} textAnchor={anchor} letterSpacing={ls} opacity={op}>
    {children}
  </text>
);
const Serif: React.FC<{x: number; base: number; size: number; anchor?: Ancla; op?: number; children: React.ReactNode}> = ({x, base, size, anchor = "middle", op = 1, children}) => (
  <text x={x} y={base} fontFamily={SERIF} fontStyle="italic" fontSize={size} fill={TINTA} textAnchor={anchor} opacity={op}>
    {children}
  </text>
);
const Svg: React.FC<{children: React.ReactNode}> = ({children}) => (
  <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: "absolute", left: 0, top: 0, overflow: "visible"}}>
    <defs>
      {[1, 2, 3, 4].map((b) => (
        <filter key={b} id={`mov${b}`} x="-30%" y="-80%" width="160%" height="260%">
          <feGaussianBlur stdDeviation={b * 1.6} />
        </filter>
      ))}
    </defs>
    {children}
  </svg>
);
type Palabra = {txt: string; t: number};
// cada palabra aparece por corte cuando se dice; si se dijo antes de que arranque el bloque, con el bloque
const Partes: React.FC<{p: Palabra[]; ini: number; t: number}> = ({p, ini, t}) => (
  <>
    {p.map((w, i) => (
      <tspan key={i} opacity={desde(t, Math.max(w.t, ini))}>{(i ? " " : "") + w.txt}</tspan>
    ))}
  </>
);

type Bloque = Record<string, any> & {tipo: string; ini: number; fin: number; detras?: boolean};
const activos = (t: number, detras: boolean): Bloque[] =>
  (BLOQUES as Bloque[]).filter((b) => t >= b.ini - 1e-6 && t < b.fin - 1e-6 && !!b.detras === detras);

const Titulo: React.FC<{b: Bloque; t: number}> = ({b, t}) => {
  const size = Math.max(70, b.cap * 0.9); // minúscula de 37 px o más: el complemento del 08 mide ~40
  const base = (b.techo ?? 440) + size * SCAP;
  return (
    <Svg>
      <Serif x={540} base={base} size={size}>
        <Partes p={b.serif} ini={b.ini} t={t} />
      </Serif>
      <Grot x={540} top={base + 16} cap={b.cap} ls={2} op={desde(t, Math.max(b.clave.t, b.ini))}>{b.clave.txt}</Grot>
    </Svg>
  );
};

const Recortado: React.FC<{b: Bloque; t: number}> = ({b, t}) => {
  const size = b.size ?? 80;
  const base = b.base ?? 540;
  const serif = (corte: boolean) => (
    <text x={540} y={base} fontFamily={SERIF} fontStyle="italic" fontSize={size} textAnchor="middle" fill={corte ? "black" : TINTA}
      stroke={corte ? "black" : undefined} strokeWidth={corte ? 30 : undefined} strokeLinejoin="round">
      <Partes p={b.serif} ini={b.ini} t={t} />
    </text>
  );
  const id = `corte${Math.round(b.ini * 1000)}`;
  return (
    <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
      <defs>
        <mask id={id} maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920">
          <rect x="0" y="0" width="1080" height="1920" fill="white" />
          {serif(true)}
        </mask>
      </defs>
      <g mask={`url(#${id})`}>
        <Grot x={540} top={base - 1} cap={b.cap} ls={2} op={desde(t, b.clave.t)}>{b.clave.txt}</Grot>
      </g>
      {serif(false)}
    </svg>
  );
};

const Mano: React.FC<{b: Bloque; f: number}> = ({b, f}) => {
  const cap: number = b.cap ?? 74;
  const fs = cap / CAP;
  return (
    <Svg>
      {b.palabras.map((m: any) => {
        if (f < m.cuadro) return null;
        const e = easeOut((f - m.cuadro) / 3);
        const o = aPantalla(m.desde[0], m.desde[1], f);
        const dst = {x: m.x, y: m.top + cap / 2};
        const x = o.x + (dst.x - o.x) * e;
        const y = o.y + (dst.y - o.y) * e;
        const sc = 0.22 + 0.78 * e;
        const n = f - m.cuadro;
        const desen = n === 0 ? 4 : n === 1 ? 3 : n === 2 ? 1 : 0;
        return (
          <g key={m.txt} transform={`translate(${x} ${y}) scale(${sc})`} filter={desen ? `url(#mov${desen})` : undefined} opacity={n === 0 ? 0.7 : 1}>
            <text x={0} y={cap / 2} fontFamily={GROT} fontSize={fs} fill={TINTA} textAnchor="middle" letterSpacing={m.ls ?? 3}>{m.txt}</text>
          </g>
        );
      })}
    </Svg>
  );
};

// elemento libre: grotesca con y = arriba de la mayúscula y tam = alto de mayúscula; serif y manuscrita con y = línea
// de base y tam = tamaño de letra
const Libre: React.FC<{b: Bloque; t: number}> = ({b, t}) => (
  <Svg>
    {b.elementos.map((e: any, i: number) => {
      const p = <Partes p={e.partes} ini={b.ini} t={t} />;
      const anchor: Ancla = e.anchor ?? "middle";
      if (e.letra === "grot") return <Grot key={i} x={e.x} top={e.y} cap={e.tam} anchor={anchor} ls={e.ls ?? 0}>{p}</Grot>;
      return (
        <text key={i} x={e.x} y={e.y} fontFamily={e.letra === "manus" ? MANUS : SERIF} fontStyle={e.letra === "manus" ? undefined : "italic"}
          fontSize={e.tam} fill={TINTA} textAnchor={anchor}>
          {p}
        </text>
      );
    })}
  </Svg>
);

const Capa: React.FC<{t: number; f: number; detras: boolean}> = ({t, f, detras}) => (
  <>
    {activos(t, detras).map((b, i) => {
      if (b.tipo === "titulo") return <Titulo key={i} b={b} t={t} />;
      if (b.tipo === "recortado") return <Recortado key={i} b={b} t={t} />;
      if (b.tipo === "mano") return <Mano key={i} b={b} f={f} />;
      if (b.tipo === "libre") return <Libre key={i} b={b} t={t} />;
      return null;
    })}
  </>
);

export const Inmenta: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const fondo = staticFile(`cuadros/${pad(f + 1)}.jpg`);
  const per = staticFile(`persona/${pad(f + 1)}.webp`);
  const g = gris(f);
  TINTA = g > 0.5 ? "#141414" : ROJO;
  const filtro = g > 0 ? `grayscale(${g})` : undefined;
  const capa: React.CSSProperties = {position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "0 0", transform: transformar(f)};
  const geo: React.CSSProperties = {position: "absolute", left: 0, top: 0, width: 1080, height: 1920};
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <div style={capa}>
        <Img src={fondo} style={{...geo, filter: filtro}} />
      </div>
      <Capa t={t} f={f} detras />
      <div style={capa}>
        <Img src={per} style={{...geo, filter: filtro}} />
      </div>
      <Capa t={t} f={f} detras={false} />
    </AbsoluteFill>
  );
};
