// Skill edicion-charla-infografias (charla con infografías, Nico Fernández Miranda), armada con la base común el 2026-10-19.
// Capa de imagen: dos planos de cámara (camara_ws / camara_cu de camara.py) + infografías sobre fondo azul + énfasis +
// píldoras + insertos + subtítulo. datos.json lo escribe plan.py de cada video (tiempos absolutos de la salida).
// Medido en la referencia (referencia/estilo.md): fondo #000719 a #03236E con luces #0B4C85 / #1751BD que cambian de
// lugar; cada infografía entra desde casi negro con blur + fundido + empuje en 6-12 cuadros ease-out, SIN rebote;
// sale en 3-6 cuadros de blur + fundido o al corte. Naranja #EA5C0E (píldoras #F05B09, medido hasta #FC6203).
import React from "react";
import {AbsoluteFill, Easing, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from "remotion";
import datos from "./datos.json";
import {Subtitulos, type Palabra} from "./Subtitulos";
import {ZONA} from "./zona";
import "./fuentes";

type R = {tipo: string; t0: number; t1: number; [k: string]: any};
const D = datos as unknown as {n: number; fps: number; palabras: Palabra[]; clave: string[]; recursos: R[];
  planos: {t0: number; t1: number; plano: string}[]; sub_y: number; ocultar_sub: number[][]};

export const COL = {fondo0: "#000719", fondo1: "#03236E", luz0: "#0B4C85", luz1: "#1751BD", naranja: "#EA5C0E",
  pildora: "#F05B09", navy: "#163240", navy2: "#12364C", claro: "#C2CDE5", claro2: "#D7DBDE", oscuro: "#103851",
  papel: "#FDF9F6", resaltado: "#F8BA89", blanco: "#FDFBFE"};
const FPS = 30;
const F = (t: number) => Math.round(t * FPS);
const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const OUT = Easing.bezier(0.16, 1, 0.3, 1);          // entra rápido y frena, sin pasarse (nada de rebote)
const SANS = "Montserrat";
const SERIF = "Instrument Serif";
const SOMBRA = "0 4px 22px rgba(0,0,0,0.55), 0 2px 6px rgba(0,0,0,0.35)";

/** 0 a 1 desde el segundo absoluto `t` (tiempo de salida), en `n` cuadros ease-out */
const useEntra = (r: R, t: number, n = 6) => {
  const f = useCurrentFrame();
  return interpolate(f - (F(t) - F(r.t0)), [0, n], [0, 1], {...C, easing: OUT});
};
/** estilo de entrada de la referencia: blur + fundido + empuje leve */
const entrada = (u: number, dy = 18, blur = 10): React.CSSProperties => ({
  opacity: u, filter: u < 1 ? `blur(${(1 - u) * blur}px)` : undefined, transform: `translateY(${(1 - u) * dy}px)`});

// ---------------------------------------------------------------- mundo azul de las infografías
const Mundo: React.FC<{r: R; children: React.ReactNode}> = ({r, children}) => {
  const f = useCurrentFrame();
  const dur = F(r.t1) - F(r.t0);
  const ent = r.entra ?? 9;                                          // 6-12 cuadros
  const e = interpolate(f, [0, ent], [0, 1], {...C, easing: OUT});
  const s = r.sale ? interpolate(f, [dur - 4, dur], [0, 1], C) : 0;  // 4 cuadros de blur + fundido, o al corte
  const sd = (r.semilla ?? 1) * 1.7;
  const lx = 30 + 25 * Math.sin(sd + f / 70), ly = 25 + 15 * Math.cos(sd * 1.3 + f / 90);
  const mx = 70 + 20 * Math.cos(sd * 0.7 + f / 80), my = 75 + 12 * Math.sin(sd + f / 60);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <AbsoluteFill style={{opacity: (0.08 + 0.92 * e) * (1 - s)}}>
        <AbsoluteFill style={{background: `radial-gradient(120% 90% at 50% 40%, ${COL.fondo1} 0%, ${COL.fondo0} 75%)`}} />
        <AbsoluteFill style={{background: `radial-gradient(45% 30% at ${lx}% ${ly}%, ${COL.luz1}aa 0%, transparent 70%)`}} />
        <AbsoluteFill style={{background: `radial-gradient(50% 32% at ${mx}% ${my}%, ${COL.luz0}bb 0%, transparent 70%)`}} />
      </AbsoluteFill>
      <AbsoluteFill style={{opacity: e * (1 - s), filter: e < 1 || s > 0 ? `blur(${(1 - e) * 12 + s * 10}px)` : undefined,
        transform: `scale(${1.05 - 0.05 * e + 0.03 * s})`}}>
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Titulo: React.FC<{texto: string; y: number; color?: string; px?: number; u?: number}> = ({texto, y, color = "#fff", px = 76, u = 1}) => (
  <div style={{position: "absolute", top: y, left: ZONA.x0, width: ZONA.x1 - ZONA.x0, textAlign: "center", fontFamily: SANS,
    fontWeight: 900, fontSize: px, color, letterSpacing: 1, lineHeight: 1.05, textShadow: SOMBRA, ...entrada(u)}}>{texto}</div>
);

// ---------------------------------------------------------------- tarjeta tipo paper 3D (referencia 7,5 y 60,5 s)
const Papel: React.FC<{r: R}> = ({r}) => {
  const f = useCurrentFrame();
  const dur = F(r.t1) - F(r.t0);
  const u = interpolate(f, [0, 12], [0, 1], {...C, easing: OUT});              // entra en 12 cuadros
  const crece = interpolate(f, [0, dur], [1, 1.1], C);                        // la ref crece ~18 % en 3 s; acá más lento
  // inclinada en perspectiva como el paper de la ref (7,5 y 60,5 s): borde izquierdo más chico, apenas tirada hacia atrás;
  // se endereza un poco mientras dura (sin rebote)
  const giro = interpolate(f, [0, dur], [-24, -13], {...C, easing: OUT});
  const inclina = interpolate(f, [0, dur], [11, 6], {...C, easing: OUT});
  const pil = useEntra(r, r.pildora.t, 4);
  const res = interpolate(f - (F(r.resaltado.t) - F(r.t0)), [0, F(r.resaltado.dur ?? 0.6)], [0, 1], {...C, easing: OUT});
  const linea = (w: number, k: number) => <div key={k} style={{height: 16, width: `${w}%`, background: "#D9D6D2", borderRadius: 8, margin: "18px 0"}} />;
  return (
    <AbsoluteFill style={{perspective: 1250, perspectiveOrigin: "50% 45%"}}>
      <div style={{position: "absolute", left: 110, top: 400, width: 730, height: 640, transformOrigin: "50% 50%",
        transform: `translate(${(1 - u) * 90}px, ${(1 - u) * -110}px) rotateX(${inclina}deg) rotateY(${giro}deg) rotateZ(${2.5 - 3 * (1 - u)}deg) scale(${crece})`,
        opacity: u, filter: u < 1 ? `blur(${(1 - u) * 12}px)` : undefined}}>
        <div style={{width: "100%", height: "100%", background: COL.papel, borderRadius: 14, padding: "64px 64px",
          boxSizing: "border-box", boxShadow: "0 40px 90px rgba(0,0,0,0.55)", fontFamily: SANS, color: COL.navy}}>
          <div style={{display: "flex", justifyContent: "space-between", fontSize: 30, fontWeight: 800, letterSpacing: 4, color: "#8A3A12",
            paddingBottom: 10, borderBottom: "3px solid #2B3A44"}}><span>{r.cabecera ?? r.rotulo}</span><span>{r.anio ?? ""}</span></div>
          <div style={{fontSize: 34, fontWeight: 700, letterSpacing: 6, color: "#7C8790", marginTop: 18}}>{r.rotulo}</div>
          <div style={{fontFamily: SERIF, fontStyle: "italic", fontSize: 88, lineHeight: 1.0, margin: "6px 0 18px"}}>{r.titulo}</div>
          {[92, 85, 96].map(linea)}
          <div style={{position: "relative", display: "inline-block", fontSize: 44, fontWeight: 700, margin: "12px 0"}}>
            <div style={{position: "absolute", left: -8, top: 4, bottom: 0, width: `calc(${res * 100}% + 16px)`,
              background: COL.resaltado, borderRadius: 6}} />
            <span style={{position: "relative"}}>{r.resaltado.texto}</span>
          </div>
          {[88].map(linea)}
        </div>
        <div style={{position: "absolute", left: 40, top: -44, padding: "18px 40px", background: COL.pildora, borderRadius: 60,
          color: "#fff", fontFamily: SANS, fontWeight: 800, fontSize: 44, letterSpacing: 1, boxShadow: "0 10px 30px rgba(0,0,0,0.4)",
          ...entrada(pil, 14, 8)}}>{r.pildora.texto}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- contador con hoja que se achica y barra (ref 40,05)
const Contador: React.FC<{r: R}> = ({r}) => {
  const f = useCurrentFrame();
  const cuenta = interpolate(f - (F(r.t_cuenta) - F(r.t0)), [0, 30], [0, 1], {...C, easing: OUT});   // 30 cuadros ease-out
  const v = Math.round(r.de + (r.a - r.de) * cuenta);
  const num = useEntra(r, r.t_numero ?? r.t0, 6);
  const alto = 40 + 480 * (v / r.max);
  const lineas = Math.max(1, Math.round(alto / 34));
  return (
    <AbsoluteFill>
      <div style={{position: "absolute", left: 300, top: 330 + (520 - alto) / 2, width: 480, height: alto, background: COL.papel,
        borderRadius: 12, boxShadow: "0 30px 70px rgba(0,0,0,0.5)", padding: "22px 40px", boxSizing: "border-box", overflow: "hidden",
        transform: `rotateZ(-2deg)`}}>
        {Array.from({length: lineas}).map((_, k) => (
          <div key={k} style={{height: 12, width: `${70 + ((k * 37) % 28)}%`, background: "#CFCBC6", borderRadius: 6, marginBottom: 22}} />
        ))}
      </div>
      <div style={{position: "absolute", top: 860, left: ZONA.x0, width: ZONA.x1 - ZONA.x0, textAlign: "center", fontFamily: SANS,
        fontWeight: 900, fontSize: 170, lineHeight: 1, color: "#fff", textShadow: SOMBRA, ...entrada(num)}}>{v}</div>
      <div style={{position: "absolute", top: 1045, left: 190, width: 680, height: 26, borderRadius: 13, background: "rgba(255,255,255,0.15)", opacity: num}}>
        <div style={{width: `${(v / r.max) * 100}%`, height: "100%", borderRadius: 13, background: COL.pildora}} />
      </div>
      <div style={{position: "absolute", top: 1085, left: ZONA.x0, width: ZONA.x1 - ZONA.x0, textAlign: "center", fontFamily: SANS,
        fontWeight: 700, fontSize: 44, letterSpacing: 6, color: COL.claro, opacity: num}}>{r.etiqueta}</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 3 claves: casilleros que entran de a uno y se llenan
const Claves: React.FC<{r: R}> = ({r}) => {
  const f = useCurrentFrame();
  const tit = useEntra(r, r.t_titulo ?? r.t0, 8);
  const sub = useEntra(r, r.t_sub ?? r.t0, 8);
  return (
    <AbsoluteFill>
      <Titulo texto={r.titulo} y={320} color={COL.naranja} px={92} u={tit} />
      {r.sub ? <div style={{position: "absolute", top: 430, width: 1080, textAlign: "center", fontFamily: SERIF, fontStyle: "italic",
        fontSize: 64, color: "#fff", textShadow: SOMBRA, ...entrada(sub)}}>{r.sub}</div> : null}
      {r.items.map((it: any, i: number) => {
        const e = interpolate(f - (F(it.t) - F(r.t0)), [0, 8], [0, 1], {...C, easing: OUT});
        const lleno = it.t_llena != null && f >= F(it.t_llena) - F(r.t0);
        const ll = it.t_llena != null ? interpolate(f - (F(it.t_llena) - F(r.t0)), [0, 6], [0, 1], {...C, easing: OUT}) : 0;
        const act = r.activo && r.activo.i === i ? interpolate(f - (F(r.activo.t) - F(r.t0)), [0, 6], [0, 1], {...C, easing: OUT}) : 0;
        const fondo = act > 0 ? COL.pildora : lleno ? COL.claro : COL.oscuro;
        return (
          <div key={i} style={{position: "absolute", left: 110, top: 560 + i * 170, width: 760, height: 140, borderRadius: 26,
            background: fondo, border: lleno || act ? "none" : "3px solid rgba(194,205,229,0.6)", boxSizing: "border-box",
            display: "flex", alignItems: "center", boxShadow: act ? "0 0 50px rgba(240,91,9,0.55)" : "0 20px 50px rgba(0,0,0,0.35)",
            transform: `scale(${1 + 0.04 * act})`, ...entrada(e, 30)}}>
            <div style={{width: 96, height: 96, marginLeft: 24, borderRadius: 48, background: act ? "#fff" : lleno ? COL.navy : "rgba(194,205,229,0.18)",
              color: act ? COL.pildora : "#fff", fontFamily: SANS, fontWeight: 900, fontSize: 56, display: "flex", alignItems: "center",
              justifyContent: "center"}}>{i + 1}</div>
            <div style={{position: "relative", marginLeft: 34, flex: 1, height: 70}}>
              {/* casillero todavía sin decir: dos rayas claras, así la lista se lee como lista desde el corte (no panel vacío) */}
              <div style={{position: "absolute", top: 12, width: "72%", height: 16, borderRadius: 8, background: "rgba(194,205,229,0.45)", opacity: 1 - ll}} />
              <div style={{position: "absolute", top: 42, width: "46%", height: 16, borderRadius: 8, background: "rgba(194,205,229,0.28)", opacity: 1 - ll}} />
              <div style={{position: "absolute", top: 2, fontFamily: SANS, fontWeight: 900, fontSize: 56, lineHeight: 1.1, whiteSpace: "nowrap",
                color: act ? "#fff" : COL.navy, letterSpacing: 1, ...entrada(ll, 0, 8)}}>{it.texto}</div>
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- hilo conductor: tarjetas de ideas sueltas que suben a
// escalones (jerarquía) y se unen con flechas (secuencia). Título y tarjetas entran con el corte: nunca panel vacío.
const Hilo: React.FC<{r: R}> = ({r}) => {
  const f = useCurrentFrame();
  const tit = useEntra(r, r.t_titulo ?? r.t0, 8);
  const jer = useEntra(r, r.t_jerarquia, 12);                 // sueltas -> escalones, 12 cuadros ease-out
  const sec = useEntra(r, r.t_secuencia, 8);
  const fl = interpolate(f - (F(r.t_orden) - F(r.t0)), [0, 18], [0, 1], {...C, easing: OUT});  // flechas se dibujan
  const n = 4, cw = 180, ch = 150, base = 1120;
  const sueltas = [[210, 640, -9], [700, 600, 7], [470, 860, -4], [190, 960, 10]];  // esquina sup. izq. y giro
  const esc = (i: number) => [110 + i * 195, 580 + i * 120];                       // escalones: x 110-875, y 580-1090
  return (
    <AbsoluteFill>
      <div style={{position: "absolute", top: 330, width: 1080, display: "flex", justifyContent: "center", alignItems: "center", gap: 24, ...entrada(tit)}}>
        <div style={{width: 92, height: 92, borderRadius: 46, background: COL.pildora, color: "#fff", fontFamily: SANS, fontWeight: 900,
          fontSize: 58, display: "flex", alignItems: "center", justifyContent: "center"}}>{r.numero}</div>
        <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 76, color: "#fff", textShadow: SOMBRA}}>{r.titulo}</div>
      </div>
      <div style={{position: "absolute", top: 452, width: 1080, textAlign: "center", fontFamily: SERIF, fontStyle: "italic", fontSize: 72,
        color: "#fff", textShadow: SOMBRA, ...entrada(jer)}}>{r.jerarquia}</div>
      {Array.from({length: n}).map((_, i) => {
        const [ex, ey] = esc(i);
        const alto = (base - (ey + ch)) * jer;                                   // escalón que crece desde abajo
        return <div key={`e${i}`} style={{position: "absolute", left: ex, top: base - alto, width: cw, height: alto,
          background: "linear-gradient(180deg, rgba(23,81,189,0.55), rgba(3,35,110,0.25))", borderTop: "3px solid rgba(194,205,229,0.5)",
          opacity: jer}} />;
      })}
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        {Array.from({length: n - 1}).map((_, i) => {
          const [ax, ay] = esc(i), [bx, by] = esc(i + 1);
          // arco de la tarjeta i (borde derecho) a la siguiente (arriba al centro), punta hacia abajo
          const x1 = ax + cw + 6, y1 = ay + 55, x2 = bx + cw / 2, y2 = by - 8;
          const d = `M ${x1} ${y1} Q ${x2} ${y1} ${x2} ${y2 - 4}`;
          const u = interpolate(fl, [i * 0.25, i * 0.25 + 0.5], [0, 1], C);
          return <g key={i} opacity={u > 0 ? 1 : 0}>
            <path d={d} fill="none" stroke={COL.pildora} strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray={1}
              strokeDashoffset={1 - u} />
            <path d={`M ${x2 - 15} ${y2 - 18} L ${x2} ${y2} L ${x2 + 15} ${y2 - 18}`} fill="none" stroke={COL.pildora} strokeWidth={7}
              strokeLinecap="round" strokeLinejoin="round" opacity={u > 0.9 ? 1 : 0} />
          </g>;
        })}
      </svg>
      {Array.from({length: n}).map((_, i) => {
        const [sx, sy, sg] = sueltas[i];
        const [ex, ey] = esc(i);
        const e = interpolate(f, [2 + i * 2, 10 + i * 2], [0, 1], {...C, easing: OUT});   // entran con el corte, de a una
        const x = sx + (ex - sx) * jer, y = sy + (ey - sy) * jer, g = sg * (1 - jer);
        const naranja = i === 0 && jer > 0.5;
        return (
          <div key={i} style={{position: "absolute", left: x, top: y, width: cw, height: ch, borderRadius: 18, boxSizing: "border-box",
            background: naranja ? COL.pildora : COL.papel, boxShadow: "0 18px 40px rgba(0,0,0,0.45)", padding: "18px 20px",
            transform: `rotate(${g}deg) translateY(${(1 - e) * 24}px)`, opacity: e, filter: e < 1 ? `blur(${(1 - e) * 8}px)` : undefined}}>
            <div style={{display: "flex", alignItems: "center", gap: 12}}>
              <div style={{width: 48, height: 48, borderRadius: 24, background: naranja ? "#fff" : COL.navy, color: naranja ? COL.pildora : "#fff",
                fontFamily: SANS, fontWeight: 900, fontSize: 30, display: "flex", alignItems: "center", justifyContent: "center",
                opacity: jer}}>{i + 1}</div>
              <div style={{fontFamily: SANS, fontWeight: 900, fontSize: 30, letterSpacing: 2, color: naranja ? "#fff" : COL.navy}}>IDEA</div>
            </div>
            {[86, 62].map((w, k) => <div key={k} style={{height: 12, width: `${w}%`, borderRadius: 6, marginTop: 16,
              background: naranja ? "rgba(255,255,255,0.6)" : "#D9D6D2"}} />)}
          </div>
        );
      })}
      <div style={{position: "absolute", top: 640, left: 520, width: 480, textAlign: "center", fontFamily: SANS, fontWeight: 900, fontSize: 60,
        letterSpacing: 4, color: COL.naranja, textShadow: SOMBRA, ...entrada(sec)}}>{r.secuencia}</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- énfasis: serif cursiva chica + sans negra gigante
const Enfasis: React.FC<{r: R}> = ({r}) => {
  const f = useCurrentFrame();
  const u = interpolate(f, [0, 4], [0, 1], {...C, easing: OUT});                    // blur + fundido en 4 cuadros
  // ancho medido de Montserrat 900 en mayúsculas: ~0,7 px por px de letra; hasta 740 px centrado en x 500 (130-870),
  // así no pisa la columna de botones (x 888 debajo de y 845)
  const px = Math.min(r.px ?? 160, Math.floor(740 / (Math.max(3, r.palabra.length) * 0.7)));
  return (
    <AbsoluteFill style={{opacity: u, filter: u < 1 ? `blur(${(1 - u) * 10}px)` : undefined, transform: `scale(${1.05 - 0.05 * u})`}}>
      {r.serif ? <div style={{position: "absolute", top: 1215 - px - 86, width: 1000, textAlign: "center", fontFamily: SERIF,
        fontStyle: "italic", fontSize: 66, color: "#fff", textShadow: SOMBRA}}>{r.serif}</div> : null}
      <div style={{position: "absolute", top: 1225 - px, width: 1000, textAlign: "center", fontFamily: SANS, fontWeight: 900,
        fontSize: px, lineHeight: 1, color: r.naranja ? COL.naranja : "#fff", textShadow: SOMBRA, letterSpacing: 1}}>{r.palabra}</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- lista de píldoras blancas que entran con su palabra
const Pildoras: React.FC<{r: R}> = ({r}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      {r.items.map((it: any, i: number) => {
        const e = interpolate(f - (F(it.t) - F(r.t0)), [0, 6], [0, 1], {...C, easing: OUT});
        return (
          <div key={i} style={{position: "absolute", top: (r.y ?? 780) + i * 104, width: 1080, display: "flex", justifyContent: "center"}}>
            <div style={{padding: "16px 44px", background: COL.blanco, borderRadius: 60, color: COL.navy, fontFamily: SANS, fontWeight: 800,
              fontSize: 46, boxShadow: "0 12px 34px rgba(0,0,0,0.45)", ...entrada(e, 22)}}>{it.texto}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- inserto: 16:9 con borde blanco sobre sí mismo desenfocado
const Inserto: React.FC<{r: R}> = ({r}) => {
  const f = useCurrentFrame();
  const u = interpolate(f, [0, 6], [0, 1], {...C, easing: OUT});
  const desde = F(r.desde ?? 0);
  if (r.vertical) {
    return <AbsoluteFill style={{opacity: u}}><OffthreadVideo src={staticFile(r.src)} startFrom={desde} muted
      style={{width: 1080, height: 1920, objectFit: "cover", transform: `scale(${1.04 + 0.03 * f / 60})`}} /></AbsoluteFill>;
  }
  const w = 934, h = Math.round(w * 9 / 16);   // con el borde de 8: x 65-1015
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <OffthreadVideo src={staticFile(r.src)} startFrom={desde} muted
        style={{width: 1080, height: 1920, objectFit: "cover", filter: "blur(36px) brightness(0.55)", transform: "scale(1.15)"}} />
      <div style={{position: "absolute", left: (1080 - w) / 2, top: r.y ?? 300, width: w, height: h, border: "8px solid #fff",
        boxSizing: "content-box", marginLeft: -8, overflow: "hidden", boxShadow: "0 30px 80px rgba(0,0,0,0.6)",
        ...entrada(u, 26, 12), transform: `translateY(${(1 - u) * 26}px) scale(${1 + 0.03 * f / 60})`}}>
        <OffthreadVideo src={staticFile(r.src)} startFrom={desde} muted style={{width: w, height: h, objectFit: "cover"}} />
      </div>
    </AbsoluteFill>
  );
};

const Recurso: React.FC<{r: R}> = ({r}) => {
  switch (r.tipo) {
    case "papel": return <Mundo r={r}><Papel r={r} /></Mundo>;
    case "contador": return <Mundo r={r}><Contador r={r} /></Mundo>;
    case "claves": return <Mundo r={r}><Claves r={r} /></Mundo>;
    case "hilo": return <Mundo r={r}><Hilo r={r} /></Mundo>;
    case "enfasis": return <Enfasis r={r} />;
    case "pildoras": return <Pildoras r={r} />;
    case "inserto": return <Inserto r={r} />;
    default: return null;
  }
};

// orden de capas: cámara, insertos y mundos, después píldoras y énfasis, arriba el subtítulo
const CAPA: Record<string, number> = {inserto: 1, papel: 1, contador: 1, claves: 1, hilo: 1, pildoras: 2, enfasis: 3};

export const Estilo: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: "#000"}}>
    {D.planos.map((p, i) => (
      <Sequence key={`p${i}`} from={F(p.t0)} durationInFrames={Math.max(1, F(p.t1) - F(p.t0))}>
        <OffthreadVideo src={staticFile(`media/camara_${p.plano}.mp4`)} startFrom={F(p.t0)} muted />
      </Sequence>
    ))}
    {[...D.recursos].sort((a, b) => (CAPA[a.tipo] ?? 1) - (CAPA[b.tipo] ?? 1)).map((r, i) => (
      <Sequence key={i} from={F(r.t0)} durationInFrames={Math.max(1, F(r.t1) - F(r.t0))}>
        <Recurso r={r} />
      </Sequence>
    ))}
    <Subtitulos palabras={D.palabras} top={D.sub_y} clave={D.clave} familia={SANS} peso={700} px={54} subir={0}
      colorClave={COL.naranja} ocultar={D.ocultar_sub} />
  </AbsoluteFill>
);
