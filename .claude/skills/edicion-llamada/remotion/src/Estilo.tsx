// Skill edicion-llamada (Llamada partida, Naza Gamero), vertical 1080x1920 (propuesta del análisis DeVJG3uPDch).
// v2 (juez 1 de la prueba AREI, 6,5): ventanas grandes 950x630 (y 150-780 y 800-1430, caras dentro de y 270-1248),
// subtítulo en caja oscura sobre la parte baja de la ventana de arriba, título del hook donde va la segunda ventana.
// Placas que ACTÚAN la idea como las de Naza: figuras con halo naranja (persona que argumenta, flecha que se dibuja y
// conecta, documento, cámara, lamparita), un armado distinto por placa (lista / cadena en zigzag / evidencia / cierre),
// título y primer elemento juntos en el corte, movimiento continuo y suave (entrada escalonada con blur, deriva y zoom
// leve de toda la placa, halos y brillo que respiran, punto que recorre las flechas). Nada de rebote ni outBack.
// Todo con código (SVG y formas), sin IA. Sin efectos de sonido (Naza no usa). datos.json lo escribe plan.py.
import React from "react";
import {AbsoluteFill, Easing, interpolate, interpolateColors, OffthreadVideo, staticFile, useCurrentFrame,
  useVideoConfig} from "remotion";
import datos from "./datos.json";
import {Subtitulos, type Palabra} from "./Subtitulos";
import "./fuentes";

export const COLOR = {fondo: "#141215", hook: "#010002", ui: "#0B090C", tarjeta: "#19171A", borde: "#2C2A2D",
  bordeFig: "#3A383B", circulo: "#151316", naranja: "#EB651E", naranjaTitulo: "#B65425", gris: "#C2C0C4",
  apagado: "#5A585B", blanco: "#FEFCFF", crema: "#FFF7DE"};
// ventanas: 950x630 cada una; la cara de arriba queda en y ~300-610 y la de abajo en ~830-1240 (zona 270-1248)
export const VENTANA = {x: 65, w: 950, h: 630, yA: 150, yB: 800, radio: 14};
export const SUB_Y = 705;          // centro del subtítulo (caja sobre la parte baja de la ventana de arriba)
export const TITULO_HOOK_Y = 1024; // centro del título del hook (en el hook la segunda ventana no está)

type Icono = "persona" | "camara" | "habla" | "sube" | "idea" | "doc";
type Fila = {letra: string; texto: string; t: number};
type Nodo = {icono: Icono; lineas: string[]; t: number; naranja?: boolean};
type Tarjeta = {icono: Icono; sobre?: string; lineas: string[]; t: number; naranja?: boolean};
type Pildora = {texto: string; t: number; naranja?: boolean};
type Pantalla = {tipo: "lista" | "cadena" | "evidencia" | "cierre"; t0: number; t1: number; titulo: string; letra?: string;
  filas?: Fila[]; activa?: {letra: string; t: number; sub?: string; tSub?: number};
  nodos?: Nodo[]; doc?: {sobre: string; texto: string; t: number}; tarjetas?: Tarjeta[];
  naranjaTodas?: number; impacto?: number; pildoras?: Pildora[]; que_se_ve?: string};
type Datos = {n: number; fps: number; hookFin: number; nombres: {a: string; b: string}; palabras: Palabra[];
  titulo: {lineas: string[]; t0: number; t1: number}; pantallas: Pantalla[]};
const D = datos as unknown as Datos;
const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const OUT = Easing.bezier(0.16, 1, 0.3, 1);   // sale rápido y se asienta, sin pasarse de 1
const SUAVE = Easing.bezier(0.45, 0, 0.55, 1);
const LETRAS = ["A", "R", "E", "I"];

const useAhora = () => useCurrentFrame() / useVideoConfig().fps;
/** 0 -> 1 de una entrada; arranca 0,12 s antes de t para que en el cuadro del corte ya se vea a medias */
const ap = (ahora: number, t: number, dur = 0.42) => interpolate(ahora, [t - 0.12, t + dur], [0, 1], {...C, easing: OUT});
/** 0 -> 1 de un cambio de color o de estado */
const prende = (ahora: number, t: number | undefined, dur = 0.3) =>
  t === undefined ? 0 : interpolate(ahora, [t, t + dur], [0, 1], {...C, easing: SUAVE});
/** respiración continua 0..1 (período 2,4 s) */
const respira = (ahora: number, fase = 0) => 0.5 + 0.5 * Math.sin((ahora * 2 * Math.PI) / 2.4 + fase);

// ---------------------------------------------------------------- entrada escalonada: blur + subida + escala, sin pasarse
const Entra: React.FC<{t: number; dur?: number; dy?: number; style?: React.CSSProperties; children: React.ReactNode}> = (
  {t, dur = 0.42, dy = 28, style, children}) => {
  const ahora = useAhora();
  if (ahora < t - 0.12) return null;
  const p = ap(ahora, t, dur);
  return (
    <div style={{...style, opacity: p, filter: p < 0.999 ? `blur(${(1 - p) * 10}px)` : undefined,
      transform: `translateY(${(1 - p) * dy}px) scale(${0.94 + 0.06 * p})`}}>{children}</div>
  );
};

const Tipeo: React.FC<{texto: string; t: number; dur?: number}> = ({texto, t, dur = 0.6}) => {
  const ahora = useAhora();
  const n = Math.floor(interpolate(ahora, [t, t + dur], [0, texto.length], C));
  return <>{texto.slice(0, n)}</>;
};

// ---------------------------------------------------------------- íconos (tipo Lucide, trazo blanco)
const Glifo: React.FC<{tipo: Icono; size: number; color?: string}> = ({tipo, size, color = COLOR.blanco}) => (
  <svg width={size} height={size} viewBox="0 0 48 48" fill="none" stroke={color} strokeWidth="3" strokeLinecap="round"
    strokeLinejoin="round">
    {tipo === "persona" && <g fill={color} stroke="none"><circle cx="24" cy="16" r="8.5" /><path d="M8 41a16 13 0 0 1 32 0z" /></g>}
    {tipo === "camara" && <><rect x="4" y="13" width="28" height="22" rx="5" /><path d="M32 21l11-6v18l-11-6" />
      <circle cx="13" cy="20" r="2" fill={color} stroke="none" /></>}
    {tipo === "habla" && <><path d="M5 9h24a3 3 0 0 1 3 3v12a3 3 0 0 1-3 3H15l-7 6v-6H5a3 3 0 0 1-3-3V12a3 3 0 0 1 3-3z" />
      <path d="M36 18h7a3 3 0 0 1 3 3v11a3 3 0 0 1-3 3h-2v5l-6-5h-9" /></>}
    {tipo === "sube" && <><path d="M6 6v36h36" /><path d="M12 33l9-10 7 6 13-15" /><path d="M33 14h8v8" /></>}
    {tipo === "idea" && <><path d="M24 5a13 13 0 0 0-7.5 23.6c1.6 1.2 2.5 2.7 2.5 4.4v2h10v-2c0-1.7.9-3.2 2.5-4.4A13 13 0 0 0 24 5z" />
      <path d="M19 41h10M21 45h6" /></>}
    {tipo === "doc" && <><path d="M12 4h17l9 9v31H12z" /><path d="M29 4v9h9M18 22h14M18 29h14M18 36h9" /></>}
  </svg>
);

/** círculo oscuro con anillo; prendido = anillo naranja + halo que respira (como los íconos de persona de Naza) */
const Halo: React.FC<{cx: number; cy: number; d: number; icono: Icono; on: number; fase?: number; glifo?: number}> = (
  {cx, cy, d, icono, on, fase = 0, glifo = 0.5}) => {
  const ahora = useAhora();
  const r = respira(ahora, fase);
  const borde = interpolateColors(on, [0, 1], [COLOR.bordeFig, COLOR.naranja]);
  return (
    <div style={{position: "absolute", left: cx - d / 2, top: cy - d / 2, width: d, height: d}}>
      <div style={{position: "absolute", inset: -d * 0.55, borderRadius: "50%", opacity: on * (0.55 + 0.35 * r),
        background: "radial-gradient(circle, rgba(235,101,30,0.42) 0%, rgba(235,101,30,0.12) 42%, rgba(235,101,30,0) 70%)"}} />
      <div style={{position: "absolute", inset: 0, borderRadius: "50%", background: COLOR.circulo,
        border: `${Math.max(2.5, d / 60)}px solid ${borde}`,
        boxShadow: on > 0 ? `0 0 ${18 + 22 * r}px rgba(235,101,30,${on * (0.35 + 0.25 * r)})` : "none",
        display: "flex", alignItems: "center", justifyContent: "center"}}>
        <Glifo tipo={icono} size={d * glifo} />
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- ventanas de la llamada
const Indicador: React.FC<{habla: boolean}> = ({habla}) => {
  const f = useCurrentFrame();
  return (
    <div style={{position: "absolute", right: 16, top: 16, width: 42, height: 42, borderRadius: 21, background: "#1A73E8",
      display: "flex", alignItems: "center", justifyContent: "center", gap: 4}}>
      {[0, 1, 2].map((i) => {
        const h = habla ? 6 + 13 * Math.abs(Math.sin(f * 0.31 + i * 1.7)) * (i === 1 ? 1 : 0.7) : 5;
        return <div key={i} style={{width: 5, height: h, borderRadius: 3, background: "#fff"}} />;
      })}
    </div>
  );
};

const Ventana: React.FC<{src: string; y: number; nombre: string; habla?: boolean}> = ({src, y, nombre, habla}) => (
  <div style={{position: "absolute", left: VENTANA.x, top: y, width: VENTANA.w, height: VENTANA.h, borderRadius: VENTANA.radio,
    overflow: "hidden", background: "#000"}}>
    <OffthreadVideo src={staticFile(src)} style={{width: VENTANA.w, height: VENTANA.h}} muted />
    <div style={{position: "absolute", left: 18, bottom: 12, fontFamily: "Inter", fontWeight: 500, fontSize: 24, color: "#fff",
      textShadow: "0 1px 4px rgba(0,0,0,0.6)"}}>{nombre}</div>
    {habla !== undefined && <Indicador habla={habla} />}
  </div>
);

// ---------------------------------------------------------------- fondo de las pantallas (con luz que se mueve)
const FondoUI: React.FC<{letra?: string}> = ({letra}) => {
  const f = useCurrentFrame();
  const ahora = useAhora();
  const dx = 40 * Math.sin(ahora * 0.45), dy = 30 * Math.cos(ahora * 0.38);
  const r = respira(ahora, 1.3);
  return (
    <AbsoluteFill style={{background: [
      `radial-gradient(circle 720px at ${320 + dx}px ${420 + dy}px, rgba(31,29,32,1), rgba(11,9,12,0) 100%)`,
      `radial-gradient(ellipse 640px 560px at ${800 - dx}px ${1500 - dy}px, rgba(46,24,14,${0.75 + 0.25 * r}), rgba(11,9,12,0) 100%)`,
      `radial-gradient(ellipse 85% 70% at 50% 48%, ${COLOR.ui} 55%, #030104 100%)`].join(", ")}}>
      {letra && (
        <div style={{position: "absolute", left: 0, width: 1080, top: 1140, textAlign: "center", fontFamily: "Inter",
          fontWeight: 900, fontSize: 760, lineHeight: "760px", color: `rgba(255,247,222,${0.03 + 0.012 * r})`}}>{letra}</div>
      )}
      <AbsoluteFill style={{opacity: 0.05}}>
        <svg width="1080" height="1920" viewBox="0 0 1080 1920">
          <filter id={`g${f}`}>
            <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={f % 97} stitchTiles="stitch" />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <rect width="1080" height="1920" filter={`url(#g${f})`} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Titulo: React.FC<{p: Pantalla}> = ({p}) => (
  <Entra t={p.t0} dy={14} style={{position: "absolute", left: 65, top: 288, height: 58, borderLeft: `6px solid ${COLOR.naranja}`,
    paddingLeft: 22, fontFamily: "Inter", fontWeight: 600, fontSize: 40, letterSpacing: 6, lineHeight: "58px",
    color: COLOR.naranjaTitulo}}>{p.titulo}</Entra>
);

const caja = (on: number): React.CSSProperties => ({background: COLOR.tarjeta, borderRadius: 20,
  border: `1.5px solid ${interpolateColors(on, [0, 1], [COLOR.borde, COLOR.naranja])}`,
  boxShadow: on > 0 ? `0 0 30px rgba(235,101,30,${0.3 * on})` : "none"});

// ---------------------------------------------------------------- 1. lista: las 4 letras + una persona que argumenta
const Lista: React.FC<{p: Pantalla}> = ({p}) => {
  const ahora = useAhora();
  const act = p.activa;
  const kAct = prende(ahora, act?.t);
  return (
    <>
      {(p.filas ?? []).map((fl, i) => {
        const y = 382 + i * 146;
        const es = act && act.letra === fl.letra;
        const on = es ? kAct : 0;
        const apaga = act && !es ? kAct : 0;
        const colLetra = interpolateColors(apaga, [0, 1], [COLOR.blanco, COLOR.apagado]);
        return (
          <Entra key={i} t={fl.t} style={{position: "absolute", left: 65, top: y, width: 950, height: 128, display: "flex", gap: 20}}>
            <div style={{...caja(on), width: 128, height: 128, display: "flex", alignItems: "center", justifyContent: "center",
              fontFamily: "Inter", fontWeight: 800, fontSize: 84,
              color: interpolateColors(on, [0, 1], [colLetra, COLOR.naranja])}}>{fl.letra}</div>
            <div style={{...caja(0), width: 802, height: 128, padding: "0 36px", display: "flex", alignItems: "center",
              fontFamily: "Inter", fontWeight: 700, fontSize: 48, letterSpacing: 2, color: colLetra}}>{fl.texto}</div>
          </Entra>
        );
      })}
      {/* la persona que argumenta: globo "escribiendo" hasta que dice lo que opina */}
      <Entra t={p.t0 + 0.3} style={{position: "absolute", left: 0, top: 0, width: 1080, height: 1920}}>
        <Halo cx={160} cy={1116} d={176} icono="persona" on={kAct} />
        <div style={{...caja(kAct), position: "absolute", left: 290, top: 1044, width: 725, height: 144, borderRadius: 34,
          display: "flex", alignItems: "center", padding: "0 40px"}}>
          <div style={{position: "absolute", left: -13, top: 58, width: 24, height: 24, transform: "rotate(45deg)",
            background: COLOR.tarjeta, borderLeft: `1.5px solid ${interpolateColors(kAct, [0, 1], [COLOR.borde, COLOR.naranja])}`,
            borderBottom: `1.5px solid ${interpolateColors(kAct, [0, 1], [COLOR.borde, COLOR.naranja])}`}} />
          {act?.sub && act.tSub !== undefined && ahora >= act.tSub ? (
            <div style={{fontFamily: "Inter", fontWeight: 800, fontSize: 52, letterSpacing: 2, color: COLOR.blanco}}>
              <Tipeo texto={act.sub} t={act.tSub} />
            </div>
          ) : (
            <div style={{display: "flex", gap: 16}}>
              {[0, 1, 2].map((i) => (
                <div key={i} style={{width: 20, height: 20, borderRadius: 10, background: COLOR.gris,
                  opacity: 0.25 + 0.75 * respira(ahora * 1.6, -i * 1.1)}} />
              ))}
            </div>
          )}
        </div>
      </Entra>
    </>
  );
};

// ---------------------------------------------------------------- 2. cadena en zigzag: nodos con halo + flechas que se dibujan
type Pt = [number, number];
const bez = (a: Pt, b: Pt, c: Pt, d: Pt, u: number): Pt => {
  const v = 1 - u;
  return [v * v * v * a[0] + 3 * v * v * u * b[0] + 3 * v * u * u * c[0] + u * u * u * d[0],
    v * v * v * a[1] + 3 * v * v * u * b[1] + 3 * v * u * u * c[1] + u * u * u * d[1]];
};
const Flecha: React.FC<{pts: [Pt, Pt, Pt, Pt]; t0: number; t1: number}> = ({pts, t0, t1}) => {
  const ahora = useAhora();
  if (ahora < t0) return null;
  const p = interpolate(ahora, [t0, t1], [0, 1], {...C, easing: SUAVE});
  const [a, b, c, d] = pts;
  const ang = Math.atan2(d[1] - c[1], d[0] - c[0]);
  const punta = (s: number): Pt => [d[0] - 26 * Math.cos(ang + s), d[1] - 26 * Math.sin(ang + s)];
  const [p1, p2] = [punta(0.5), punta(-0.5)];
  const viaje = ((ahora - t1) / 1.5) % 1;          // un punto de luz recorre la flecha, continuo
  const [vx, vy] = bez(a, b, c, d, viaje < 0 ? 0 : viaje);
  return (
    <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{position: "absolute", left: 0, top: 0, overflow: "visible"}}>
      <g style={{filter: "drop-shadow(0 0 8px rgba(235,101,30,0.7))"}} fill="none" stroke={COLOR.naranja} strokeWidth="5"
        strokeLinecap="round" strokeLinejoin="round">
        <path d={`M${a} C${b} ${c} ${d}`} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} />
        {p > 0.96 && <path d={`M${p1} L${d} L${p2}`} opacity={(p - 0.96) / 0.04} />}
      </g>
      {ahora > t1 && <circle cx={vx} cy={vy} r={7} fill={COLOR.crema}
        opacity={0.9 * Math.sin(Math.PI * viaje)} style={{filter: "drop-shadow(0 0 10px rgba(235,101,30,0.9))"}} />}
    </svg>
  );
};

const NODOS = [
  {cx: 190, cy: 488, d: 180, lado: "der"},
  {cx: 888, cy: 790, d: 170, lado: "izq"},
  {cx: 190, cy: 1088, d: 190, lado: "der"},
] as const;
const FLECHAS: [Pt, Pt, Pt, Pt][] = [
  [[232, 592], [300, 700], [700, 610], [826, 712]],
  [[862, 888], [820, 990], [380, 920], [262, 1002]],
];

const Cadena: React.FC<{p: Pantalla}> = ({p}) => {
  const ahora = useAhora();
  const nodos = p.nodos ?? [];
  return (
    <>
      {nodos.slice(1).map((n, i) => (
        <Flecha key={`f${i}`} pts={FLECHAS[i]} t0={n.t - 0.5} t1={n.t - 0.02} />
      ))}
      {nodos.map((n, i) => {
        const g = NODOS[i];
        const px = n.lineas.length === 1 ? 58 : n.lineas.length === 2 ? 52 : 48;
        const izq = g.lado === "izq";
        const on = prende(ahora, n.t + 0.1);
        return (
          <Entra key={i} t={n.t} style={{position: "absolute", left: 0, top: 0, width: 1080, height: 1920}}>
            <Halo cx={g.cx} cy={g.cy} d={g.d} icono={n.icono} on={on} fase={i * 1.2} />
            <div style={{position: "absolute", top: g.cy - (px * 1.1 * n.lineas.length) / 2,
              ...(izq ? {left: 65, width: g.cx - g.d / 2 - 40 - 65, textAlign: "right" as const}
                : {left: g.cx + g.d / 2 + 40, width: 1015 - (g.cx + g.d / 2 + 40)}),
              fontFamily: "Inter", fontWeight: 800, fontSize: px, lineHeight: `${px * 1.1}px`, letterSpacing: 1,
              color: n.naranja ? COLOR.naranja : COLOR.blanco}}>
              {n.lineas.map((l, k) => <div key={k}>{l}</div>)}
            </div>
          </Entra>
        );
      })}
    </>
  );
};

// ---------------------------------------------------------------- 3. evidencia: documento que se dibuja + causa -> efecto
const Documento: React.FC<{t: number}> = ({t}) => {
  const ahora = useAhora();
  const trazo = (a: number, b: number) => interpolate(ahora, [t + a, t + b], [0, 1], {...C, easing: SUAVE});
  const r = respira(ahora, 0.6);
  return (
    <div style={{position: "absolute", left: 80, top: 370, width: 250, height: 300}}>
      <div style={{position: "absolute", left: -140, top: -110, width: 530, height: 520, borderRadius: "50%",
        opacity: 0.6 + 0.35 * r, background: "radial-gradient(circle, rgba(235,101,30,0.36) 0%, rgba(235,101,30,0.1) 40%, rgba(235,101,30,0) 68%)"}} />
      <svg width="250" height="300" viewBox="0 0 250 300" fill="none" strokeLinecap="round" strokeLinejoin="round"
        style={{position: "absolute", overflow: "visible", filter: "drop-shadow(0 0 10px rgba(235,101,30,0.45))"}}>
        <path d="M30 10h130l60 60v220H30z" fill={COLOR.tarjeta} stroke={COLOR.naranja} strokeWidth="5"
          pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - trazo(-0.1, 0.5)} />
        <path d="M160 10v60h60" stroke={COLOR.naranja} strokeWidth="5" pathLength={1} strokeDasharray="1 1"
          strokeDashoffset={1 - trazo(0.35, 0.6)} />
        {[0, 1, 2, 3].map((i) => (
          <path key={i} d={`M65 ${130 + i * 38}h${i === 3 ? 80 : 120}`} stroke={COLOR.gris} strokeWidth="9"
            pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - trazo(0.5 + i * 0.18, 0.8 + i * 0.18)} />
        ))}
      </svg>
    </div>
  );
};

const Evidencia: React.FC<{p: Pantalla}> = ({p}) => {
  const ahora = useAhora();
  const tj = p.tarjetas ?? [];
  return (
    <>
      {p.doc && (
        <Entra t={p.doc.t} style={{position: "absolute", left: 0, top: 0, width: 1080, height: 1920}}>
          <Documento t={p.doc.t} />
          <div style={{position: "absolute", left: 380, top: 418, fontFamily: "Inter", fontWeight: 500, fontSize: 40,
            letterSpacing: 6, color: COLOR.gris}}>{p.doc.sobre}</div>
          <div style={{position: "absolute", left: 370, top: 462, fontFamily: "Inter", fontWeight: 900, fontSize: 190,
            lineHeight: "190px", letterSpacing: 4, color: COLOR.blanco}}>{p.doc.texto}</div>
        </Entra>
      )}
      {tj[1] && (
        <Entra t={tj[1].t - 0.15} style={{position: "absolute", left: 512, top: 912, width: 56, height: 56}}>
          <svg width="56" height="56" viewBox="0 0 56 56" fill="none" stroke={COLOR.naranja} strokeWidth="6"
            strokeLinecap="round" strokeLinejoin="round" style={{filter: "drop-shadow(0 0 8px rgba(235,101,30,0.8))"}}>
            <path d="M8 28h38M32 14l14 14-14 14" />
          </svg>
        </Entra>
      )}
      {tj.map((c, i) => {
        const x = i === 0 ? 65 : 570;
        const on = c.naranja ? prende(ahora, c.t + 0.1) : 0;
        return (
          <Entra key={i} t={c.t} style={{...caja(on), position: "absolute", left: x, top: 724, width: 445, height: 450}}>
            <Halo cx={222} cy={122} d={168} icono={c.icono} on={c.naranja ? on : prende(ahora, c.t + 0.1) * 0.7} fase={i}
              glifo={0.48} />
            {c.sobre && <div style={{position: "absolute", left: 0, width: 445, top: 232, textAlign: "center", fontFamily: "Inter",
              fontWeight: 500, fontSize: 32, letterSpacing: 5, color: COLOR.gris}}>{c.sobre}</div>}
            <div style={{position: "absolute", left: 0, width: 445, top: 284, textAlign: "center", fontFamily: "Inter",
              fontWeight: 800, fontSize: 54, lineHeight: "62px", color: c.naranja ? COLOR.naranja : COLOR.blanco}}>
              {c.lineas.map((l, k) => <div key={k}>{l}</div>)}
            </div>
          </Entra>
        );
      })}
    </>
  );
};

// ---------------------------------------------------------------- 4. cierre: AREI grande + uno que habla y tres que escuchan
const Cierre: React.FC<{p: Pantalla}> = ({p}) => {
  const ahora = useAhora();
  const kImp = prende(ahora, p.impacto, 0.35);
  return (
    <>
      {LETRAS.map((l, i) => {
        const on = prende(ahora, p.naranjaTodas !== undefined ? p.naranjaTodas + i * 0.1 : undefined);
        return (
          <Entra key={l} t={p.t0 + i * 0.07} style={{...caja(on), position: "absolute", left: 65 + i * 245, top: 382,
            width: 215, height: 215, borderRadius: 24, display: "flex", alignItems: "center", justifyContent: "center",
            fontFamily: "Inter", fontWeight: 800, fontSize: 150,
            color: interpolateColors(on, [0, 1], [COLOR.blanco, COLOR.naranja])}}>{l}</Entra>
        );
      })}
      <Entra t={p.t0 + 0.3} style={{position: "absolute", left: 0, top: 0, width: 1080, height: 1920}}>
        <Halo cx={175} cy={812} d={180} icono="persona" on={1} />
        <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{position: "absolute", left: 0, top: 0}} fill="none"
          strokeLinecap="round">
          {[0, 1, 2].map((i) => {
            const ola = respira(ahora * 1.4, -i * 1.3);
            return <path key={i} d={`M${300 + i * 34} ${812 - 46 - i * 26} a${60 + i * 34} ${60 + i * 34} 0 0 1 0 ${92 + i * 52}`}
              stroke={interpolateColors(kImp, [0, 1], [COLOR.gris, COLOR.naranja])} strokeWidth="6"
              opacity={0.2 + 0.8 * ola} />;
          })}
        </svg>
      </Entra>
      {[0, 1, 2].map((i) => (
        <Entra key={`o${i}`} t={p.t0 + 0.45 + i * 0.08} style={{position: "absolute", left: 0, top: 0, width: 1080, height: 1920}}>
          <Halo cx={560 + i * 170} cy={812} d={132} icono="persona"
            on={p.impacto !== undefined ? prende(ahora, p.impacto + i * 0.1, 0.35) : 0} fase={i * 0.9} />
        </Entra>
      ))}
      {p.pildoras && (
        <div style={{position: "absolute", left: 65, width: 950, top: 1010, display: "flex", justifyContent: "center", gap: 30}}>
          {p.pildoras.map((pl, i) => (
            <Entra key={i} t={pl.t} style={{height: 108, padding: "0 46px", borderRadius: 54, display: "flex",
              alignItems: "center", fontFamily: "Inter", fontWeight: 800, fontSize: 48, letterSpacing: 3,
              background: pl.naranja ? COLOR.naranja : COLOR.tarjeta, color: pl.naranja ? COLOR.crema : COLOR.blanco,
              border: pl.naranja ? "none" : `1.5px solid ${COLOR.borde}`,
              boxShadow: pl.naranja ? `0 0 ${24 + 20 * respira(ahora)}px rgba(235,101,30,0.55)` : "none"}}>{pl.texto}</Entra>
          ))}
        </div>
      )}
    </>
  );
};

const Pantalla: React.FC<{p: Pantalla}> = ({p}) => {
  const ahora = useAhora();
  // deriva y zoom muy leves de toda la placa (movimiento continuo; Naza 0,15 de movimiento medio)
  const q = interpolate(ahora, [p.t0, p.t1], [0, 1], C);
  return (
    <AbsoluteFill>
      <FondoUI letra={p.tipo === "cierre" ? undefined : p.letra} />
      <AbsoluteFill style={{transform: `translateY(${-10 * q}px) scale(${1 + 0.035 * q})`, transformOrigin: "540px 760px"}}>
        <Titulo p={p} />
        {p.tipo === "lista" && <Lista p={p} />}
        {p.tipo === "cadena" && <Cadena p={p} />}
        {p.tipo === "evidencia" && <Evidencia p={p} />}
        {p.tipo === "cierre" && <Cierre p={p} />}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- video
const habla = (pal: Palabra[], t: number) => pal.some((w) => t >= w.t - 0.03 && t <= Math.min(w.t1 ?? w.t + 0.4, w.t + 0.6));

export const Estilo: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / D.fps;
  const enHook = t < D.hookFin;
  const pantalla = D.pantallas.find((p) => t >= p.t0 && t < p.t1);
  const fundido = interpolate(t, [D.titulo.t0, D.titulo.t0 + 9 / 60], [0, 1], C); // 9 cuadros de Naza (~0,15 s)
  return (
    <AbsoluteFill style={{backgroundColor: enHook ? COLOR.hook : COLOR.fondo}}>
      <Ventana src="media/manu.mp4" y={VENTANA.yA} nombre={D.nombres.a} habla={habla(D.palabras, t)} />
      {!enHook && <Ventana src="media/conductor.mp4" y={VENTANA.yB} nombre={D.nombres.b} />}
      {t >= D.titulo.t0 && t < D.titulo.t1 && (
        <div style={{position: "absolute", left: 65, width: 950, top: TITULO_HOOK_Y - 80, height: 160, display: "flex",
          flexDirection: "column", justifyContent: "center", alignItems: "center", opacity: fundido, fontFamily: "Arial",
          fontWeight: 400, fontSize: 60, lineHeight: "72px", color: "#FDFBFF"}}>
          {D.titulo.lineas.map((l, i) => <div key={i}>{l}</div>)}
        </div>
      )}
      <Subtitulos palabras={D.palabras} centroY={SUB_Y} px={46} caja
        apagado={D.pantallas.map((p) => [p.t0, p.t1] as [number, number])} />
      {pantalla && <Pantalla p={pantalla} />}
    </AbsoluteFill>
  );
};
