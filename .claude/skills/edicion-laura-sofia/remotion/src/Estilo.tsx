// Skill edicion-laura-sofia (Laura Sofía Aristizábal), armada con la base común el 2026-10-19 (analizar-edicion/base).
// Capa de imagen: cámara (camara.mp4 de base.py, ya encuadrada, HDR convertido) + recursos del creador + subtítulo.
// Lo propio de Laura (8 reels del formato A, 19/10/26): la voz sigue sobre b-roll a pantalla llena, placas de color con
// el texto que se arma palabra por palabra en tamaños distintos, logos y gráficos con íconos, y una sola palabra de
// subtítulo al centro. Todo corte seco, nada de transiciones. datos.json lo escribe plan.py de cada video.
import React from "react";
import {AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from "remotion";
import datos from "./datos.json";
import "./fuentes";

type Palabra = {w: string; t: number; t1?: number};
type Token = {w: string; t: number; s?: "g" | "m" | "c"};
type Recurso = {tipo: string; t0: number; t1: number; [k: string]: unknown};
const D = datos as unknown as {
  n: number; fps: number; palabras: Palabra[]; recursos: Recurso[];
  colores: {placa: string; blanco: string; oscuro: string; acento: string};
};
const COL = D.colores;
const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const LETRA = "HelveticaNeue";

// tiempo del video (s) dentro de una Sequence que empieza en r.t0
const useT = (r: Recurso) => {
  const f = useCurrentFrame();
  return {f, t: r.t0 + f / D.fps};
};
// entra en 3 cuadros (sin transición larga: Laura corta seco y lo nuevo aparece entero)
const entra = (t: number, t0: number) => interpolate((t - t0) * D.fps, [0, 3], [0, 1], {...C, easing: OUT});

// ---------------------------------------------------------------- b-roll a pantalla llena (ya recortado a 1080x1920)
const Broll: React.FC<{r: Recurso}> = ({r}) => {
  const {f} = useT(r);
  const n = Math.max(1, (r.t1 - r.t0) * D.fps);
  const z = interpolate(f, [0, n], [1.0, (r.zoom as number) ?? 1.04], C);
  return (
    <AbsoluteFill style={{backgroundColor: "#000", overflow: "hidden"}}>
      <OffthreadVideo src={staticFile(`media/${r.src}`)} muted style={{width: 1080, height: 1920, objectFit: "cover",
        transform: `scale(${z})`}} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- ráfaga: una foto distinta cada 2 cuadros
// Laura (7 de 10 reels, 19/10/26): 1 a 3 ráfagas por minuto, de 0,5 a 1,5 s, muchas en el hook, con el subtítulo encima.
const Rafaga: React.FC<{r: Recurso}> = ({r}) => {
  const {f} = useT(r);
  const fotos = r.fotos as string[];
  const k = Math.floor(f / ((r.cada as number) ?? 2)) % fotos.length;
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <Img src={staticFile(`media/${fotos[k]}`)} style={{width: 1080, height: 1920, objectFit: "cover"}} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- placa de color con texto que se arma por palabras
// 19/10/26: g 132 -> 176 (el juez: la palabra clave de Laura llega casi al ancho útil, "tiendas." de O3)
const PX = {g: 176, m: 120, c: 64};
// 19/10/26 (v2): la línea con palabra grande se estira hasta 880 px (zona segura 950); g queda entre 176 y 300.
// Con 176 fijo, "decide" medía 510 px de 1080: el juez la vio chica contra O1 y O3. Ancho de cada letra en em, medido
// con fontTools en HelveticaNeueBold.ttf y ya con el -0,045em de espaciado (mayúsculas y números: 0,62).
const EM: Record<string, number> = {"a":0.529,"b":0.566,"c":0.529,"d":0.566,"e":0.529,"f":0.288,"g":0.566,"h":0.548,"i":0.213,"j":0.233,"k":0.529,"l":0.213,"m":0.861,"n":0.548,"o":0.566,"p":0.566,"q":0.566,"r":0.344,"s":0.492,"t":0.307,"u":0.548,"v":0.475,"w":0.769,"x":0.492,"y":0.474,"z":0.474,"á":0.529,"é":0.529,"í":0.213,"ó":0.566,"ú":0.548,"ñ":0.548,".":0.233,",":0.233,":":0.233,"?":0.511,"¿":0.511,"!":0.233,"¡":0.233,"%":0.955};
const ancho = (w: string, px: number) => [...w].reduce((a, c) => a + (EM[c] ?? 0.62), 0) * px;
const ANCHO_G = 880;
const tamG = (tokens: Token[]): number => {
  const g = tokens.filter((k) => k.s === "g");
  if (!g.length) return PX.g;
  const fijo = tokens.filter((k) => k.s !== "g").reduce((a, k) => a + ancho(k.w, PX[k.s ?? "m"]) + 14, 0);
  const em = g.reduce((a, k) => a + ancho(k.w, 1), 0);
  return Math.max(PX.g, Math.min(300, (ANCHO_G - fijo - 14 * (g.length - 1)) / em));
};
const Placa: React.FC<{r: Recurso}> = ({r}) => {
  const {t} = useT(r);
  const lineas = r.lineas as {tokens: Token[]; sangria?: number}[];
  // alterna: el fondo cambia coral <-> blanco con cada palabra que entra (Laura, O1 29,9-30,6)
  const dichas = lineas.flatMap((l) => l.tokens).filter((k) => t >= k.t).length;
  const blanca = (r.fondo === "blanco") !== (Boolean(r.alterna) && dichas > 0 && dichas % 2 === 0);
  return (
    <AbsoluteFill style={{backgroundColor: blanca ? COL.blanco : COL.placa, justifyContent: "center", alignItems: "center"}}>
      <div style={{display: "flex", flexDirection: "column", alignItems: (r.alinear as string) ?? "center",
        marginTop: (r.y as number) ?? 0}}>
        {lineas.map((l, i) => (
          <div key={i} style={{display: "flex", alignItems: "baseline", gap: 14, marginLeft: l.sangria ?? 0,
            lineHeight: 0.98}}>
            {l.tokens.map((k, j) => {
              const u = k.t <= r.t0 + 0.02 ? 1 : entra(t, k.t);   // la primera palabra llega con la placa
              return (
                <span key={j} style={{fontFamily: LETRA, fontWeight: 700, fontSize: k.s === "g" ? tamG(l.tokens) : PX[k.s ?? "m"],
                  letterSpacing: "-0.045em", color: blanca ? COL.placa : "#fff", opacity: u,
                  transform: `translateY(${(1 - u) * 10}px)`}}>
                  {k.w}
                </span>
              );
            })}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- logo real de la app (pedido de las clientas)
const Logo: React.FC<{r: Recurso}> = ({r}) => {
  const {t} = useT(r);
  const u = entra(t, r.t0);
  return (
    <AbsoluteFill style={{backgroundColor: COL.blanco, justifyContent: "center", alignItems: "center"}}>
      <div style={{display: "flex", flexDirection: "column", alignItems: "center", gap: 46, marginTop: -60,
        transform: `scale(${0.9 + 0.1 * u})`}}>
        <Img src={staticFile(`media/logo_${r.app}.png`)} style={{width: 300, height: 300, borderRadius: 68,
          boxShadow: "0 18px 50px rgba(0,0,0,0.16)"}} />
        <div style={{fontFamily: LETRA, fontWeight: 700, fontSize: 76, letterSpacing: "-0.04em", color: "#111"}}>
          {r.nombre as string}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- chat sin texto: le pedís algo y la IA lo hace
const Barra: React.FC<{w: number; c: string}> = ({w, c}) => (
  <div style={{width: w, height: 22, borderRadius: 11, backgroundColor: c, margin: "10px 0"}} />
);
const Chat: React.FC<{r: Recurso}> = ({r}) => {
  const {t} = useT(r);
  const tp = r.t_pide as number, th = r.t_hace as number;
  const u1 = entra(t, tp), u2 = entra(t, th);
  const escribe = t >= tp + 0.35 && t < th;
  const punto = (k: number) => 0.35 + 0.65 * Math.abs(Math.sin((t * 6 - k * 0.7)));
  return (
    <AbsoluteFill style={{backgroundColor: COL.oscuro}}>
      <div style={{position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transform: "scale(1.25)",
        transformOrigin: "50% 36%"}}>
      <div style={{position: "absolute", left: 160, right: 160, top: 330, display: "flex", alignItems: "center", gap: 22}}>
        <div style={{width: 64, height: 64, borderRadius: 32, background: `linear-gradient(135deg, ${COL.placa}, ${COL.acento})`}} />
        <Barra w={220} c="#2A3A40" />
      </div>
      <div style={{position: "absolute", right: 160, top: 520, padding: "26px 34px", borderRadius: 40,
        borderBottomRightRadius: 10, backgroundColor: COL.placa, opacity: u1, transform: `translateY(${(1 - u1) * 30}px)`,
        boxShadow: "0 24px 60px rgba(0,0,0,0.55)"}}>
        <Barra w={420} c="rgba(255,255,255,0.9)" />
        <Barra w={260} c="rgba(255,255,255,0.9)" />
      </div>
      {escribe && (
        <div style={{position: "absolute", left: 160, top: 760, padding: "30px 36px", borderRadius: 40,
          borderBottomLeftRadius: 10, backgroundColor: "#1D262B", display: "flex", gap: 16}}>
          {[0, 1, 2].map((k) => (
            <div key={k} style={{width: 24, height: 24, borderRadius: 12, backgroundColor: "#B5BFC5", opacity: punto(k)}} />
          ))}
        </div>
      )}
      {t >= th && (
        <div style={{position: "absolute", left: 160, top: 760, padding: "28px 34px", borderRadius: 40,
          borderBottomLeftRadius: 10, backgroundColor: "#1D262B", opacity: u2, transform: `translateY(${(1 - u2) * 30}px)`,
          boxShadow: "0 24px 60px rgba(0,0,0,0.55)",
          display: "flex", alignItems: "center", gap: 28}}>
          <div style={{width: 84, height: 84, borderRadius: 42, backgroundColor: COL.acento, display: "flex",
            justifyContent: "center", alignItems: "center", color: "#0B1114", fontSize: 54, fontWeight: 700,
            fontFamily: LETRA, transform: `scale(${0.6 + 0.4 * u2})`}}>✓</div>
          <div>
            <Barra w={440} c="#B5BFC5" />
            <Barra w={340} c="#B5BFC5" />
            <Barra w={220} c="#B5BFC5" />
          </div>
        </div>
      )}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- herramientas: íconos que entran y la IA elige
const Herramientas: React.FC<{r: Recurso}> = ({r}) => {
  const {t} = useT(r);
  const apps = r.apps as string[];
  const elegidas = new Set(r.elegidas as string[]);
  const ts = r.t_elige as number;
  const e = entra(t, ts);
  const LADO = 230, GAP = 70;
  return (
    <AbsoluteFill style={{backgroundColor: COL.blanco}}>
      <div style={{position: "absolute", top: 690, left: 0, width: 1080, display: "flex", flexWrap: "wrap",
        justifyContent: "center", gap: GAP, padding: "0 230px"}}>
        {apps.map((a, i) => {
          const u = entra(t, r.t0 + i * 0.12);
          const si = elegidas.has(a);
          return (
            <div key={a} style={{width: LADO, height: LADO, borderRadius: 54, opacity: u * (si ? 1 : 1 - 0.65 * e),
              transform: `scale(${(0.8 + 0.2 * u) * (si ? 1 + 0.08 * e : 1)})`,
              boxShadow: si ? `0 0 0 ${10 * e}px ${COL.placa}, 0 16px 40px rgba(0,0,0,0.15)` : "0 16px 40px rgba(0,0,0,0.12)"}}>
              <Img src={staticFile(`media/logo_${a}.png`)} style={{width: LADO, height: LADO, borderRadius: 54}} />
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- flujo: nodos que se conectan uno por uno
const Flujo: React.FC<{r: Recurso}> = ({r}) => {
  const {t} = useT(r);
  const P = [[250, 430], [790, 560], [290, 720], [800, 870], [540, 1250]];   // fuera de la franja del subtítulo (1000-1090)
  const dur = r.t1 - r.t0;
  const paso = (dur * 0.8) / (P.length - 1);
  return (
    <AbsoluteFill style={{backgroundColor: COL.oscuro}}>
      <svg width={1080} height={1920}>
        {P.slice(1).map((p, i) => {
          const a = P[i];
          const k = interpolate(t, [r.t0 + i * paso, r.t0 + (i + 1) * paso], [0, 1], {...C, easing: OUT});
          return <line key={i} x1={a[0]} y1={a[1]} x2={a[0] + (p[0] - a[0]) * k} y2={a[1] + (p[1] - a[1]) * k}
            stroke={COL.acento} strokeWidth={8} strokeLinecap="round" opacity={0.85} />;
        })}
        {P.map((p, i) => {
          const u = entra(t, r.t0 + i * paso);
          return (
            <g key={i} opacity={u}>
              <circle cx={p[0]} cy={p[1]} r={70 * (0.7 + 0.3 * u)} fill={i === P.length - 1 ? COL.placa : "#1D262B"}
                stroke={i === P.length - 1 ? COL.placa : COL.acento} strokeWidth={6} />
              <circle cx={p[0]} cy={p[1]} r={16} fill={i === P.length - 1 ? "#fff" : COL.acento} />
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

// 19/10/26 (juez v1 y v2): chat, herramientas y flujo se veían planos al lado de los objetos 3D de O2. Entran
// inclinados en perspectiva (12° -> 0 en 8 cuadros), se acercan despacio (1 -> 1,06) y llevan viñeta suave.
const Volumen: React.FC<{r: Recurso; children: React.ReactNode}> = ({r, children}) => {
  const {f, t} = useT(r);
  const e = interpolate(f, [0, 8], [0, 1], {...C, easing: OUT});
  const z = interpolate(t, [r.t0, r.t1], [1, 1.06], C);
  const claro = r.tipo === "herramientas";
  return (
    <AbsoluteFill style={{perspective: 1600, backgroundColor: claro ? COL.blanco : COL.oscuro}}>
      <AbsoluteFill style={{transform: `rotateX(${12 * (1 - e)}deg) scale(${z * (0.94 + 0.06 * e)})`,
        transformOrigin: "50% 60%"}}>{children}</AbsoluteFill>
      <AbsoluteFill style={{pointerEvents: "none", background: claro
        ? "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.10) 100%)"
        : "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.45) 100%)"}} />
    </AbsoluteFill>
  );
};

const Recurso: React.FC<{r: Recurso}> = ({r}) => {
  switch (r.tipo) {
    case "broll": return <Broll r={r} />;
    case "rafaga": return <Rafaga r={r} />;
    case "placa": return <Placa r={r} />;
    case "logo": return <Logo r={r} />;
    case "chat": return <Volumen r={r}><Chat r={r} /></Volumen>;
    case "herramientas": return <Volumen r={r}><Herramientas r={r} /></Volumen>;
    case "flujo": return <Volumen r={r}><Flujo r={r} /></Volumen>;
    default: return null;
  }
};

// ---------------------------------------------------------------- subtítulo: una palabra por vez, al centro
// Laura: Helvetica Neue Bold blanca, mediana 62 px (56-71 en 10 reels), entre el 52 y el 56 % del alto, sombra suave; no sale sobre placas ni logos.
const SIN_SUB = new Set(["placa", "logo", "herramientas"]);   // fondos claros: Laura no pone subtítulo encima
const Subtitulo: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / D.fps;
  const tapado = D.recursos.some((r) => SIN_SUB.has(r.tipo) && t >= r.t0 && t < r.t1);
  if (tapado) return null;
  const P = D.palabras;
  let i = -1;
  for (let k = 0; k < P.length; k++) if (P[k].t <= t + 0.01) i = k;
  if (i < 0) return null;
  const fin = Math.min(P[i + 1]?.t ?? Infinity, (P[i].t1 ?? P[i].t + 0.4) + 0.5);
  if (t >= fin) return null;
  const u = interpolate((t - P[i].t) * D.fps, [0, 2], [0.4, 1], C);
  return (
    <div style={{position: "absolute", top: 1040 - 34, width: 1080, textAlign: "center", fontFamily: LETRA, fontWeight: 700,
      fontSize: 62, letterSpacing: "-0.03em", color: "#fff", opacity: u,
      textShadow: "0 2px 14px rgba(0,0,0,0.6), 0 0 3px rgba(0,0,0,0.55), 0 0 1px rgba(0,0,0,0.6)"}}>
      {P[i].w}
    </div>
  );
};

export const Estilo: React.FC = () => {
  const F = (t: number) => Math.round(t * D.fps);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      {/* la cámara de base.py termina en y 1865 (fin_imagen): 3 % más grande desde arriba tapa la franja de abajo */}
      <OffthreadVideo src={staticFile("media/camara.mp4")} muted style={{transform: "scale(1.03)", transformOrigin: "50% 0%"}} />
      {D.recursos.map((r, i) => (
        <Sequence key={i} from={F(r.t0)} durationInFrames={Math.max(1, F(r.t1) - F(r.t0))}>
          <Recurso r={r} />
        </Sequence>
      ))}
      <Subtitulo />
    </AbsoluteFill>
  );
};
