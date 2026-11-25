import React from "react";
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame, interpolate} from "remotion";
import datos from "./datos.json";
import "./fuentes";

type Pal = {w: string; t: number; cifra?: boolean};
type Bloque = {tipo: "texto" | "serif"; t0: number; t1: number; lado: "izq" | "der" | "centro"; antes?: Pal[]; grande?: Pal | null; cola?: Pal[]; palabras?: Pal[]};
const D = datos as unknown as {
  n: number; fps: number; cuadros_camara: number;
  franja: {y: number; alto: number; ventana_x: number; ventana_ancho: number; escala: number; desplaza_y: number; ancla: [number, number]};
  columna: {izq: [number, number]; der: [number, number]; centro: [number, number]; top: number; alto: number; top_tarjeta: number; alto_tarjeta: number; top_centro: number; alto_centro: number};
  tarjeta_y: number;
  bloques: Bloque[]; piezas: {t0: number; t1: number; zoom: number}[];
  insertos: {tipo: "doc" | "timeline" | "ads"; t0: number; t1: number}[];
  tarjeta: {t0: number; t1: number; items: Pal[]}; placa: {t0: number; t1: number; bold: string; regular: string};
};
const F = (t: number) => Math.round(t * D.fps);
const BLANCO = "#F8F8F4";
const SANS = "Montserrat, sans-serif";
const SERIF = "InstrumentSerif, serif";
const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const CHICO = 48;   // caja del OCR >= 40 px en todas las palabras (regla de Leandro); Toni va a ~37 px en 1920

// Cámara: franja 1080x790 con el crudo al 73 % en una ventana de 788 px; a los lados, el mismo crudo desenfocado y levantado
// (fondo.mp4) para que lea como la misma pared y no como negro. Punch-in seco por pieza (3 tamaños) + empuje lento del 0,8 %.
// Color hacia Toni: más contraste y saturación (46 / 41 contra 32 / 24 del crudo), sin tocar el tono de la piel.
const GRADING = "contrast(1.12) saturate(1.32) brightness(1.06)";
const Camara: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / D.fps;
  const Fr = D.franja;
  const p = D.piezas.find((q) => t >= q.t0 && t < q.t1) ?? D.piezas[D.piezas.length - 1];
  const u = Math.min(1, (t - p.t0) / Math.max(0.1, p.t1 - p.t0));
  const s = p.zoom * (1 + 0.008 * u);
  const alto = Math.round(D.franja.ventana_ancho * 1.5);
  return (
    <div style={{position: "absolute", left: 0, top: Fr.y, width: 1080, height: Fr.alto, overflow: "hidden", background: "#07090c"}}>
      <OffthreadVideo src={staticFile("media/fondo.mp4")} muted
        style={{position: "absolute", left: 0, top: 0, width: 1080, height: Fr.alto, filter: "brightness(2.3) saturate(1.5) contrast(0.95)"}} />
      <div style={{position: "absolute", left: Fr.ventana_x, top: 0, width: Fr.ventana_ancho, height: Fr.alto, overflow: "hidden",
        WebkitMaskImage: "linear-gradient(to right, transparent 0, #000 36px, #000 calc(100% - 36px), transparent 100%)", maskImage: "linear-gradient(to right, transparent 0, #000 36px, #000 calc(100% - 36px), transparent 100%)"}}>
        <div style={{position: "absolute", left: 0, top: -Fr.desplaza_y, width: Fr.ventana_ancho, height: alto,
          transformOrigin: `${Fr.ancla[0]}px ${Fr.ancla[1] + Fr.desplaza_y}px`, transform: `scale(${s})`, filter: GRADING}}>
          <OffthreadVideo src={staticFile("media/camara.mp4")} muted style={{width: "100%", height: "100%"}} />
        </div>
      </div>
    </div>
  );
};

// Pantallas rehechas (Toni O2: Google rehecho): UI oscura dentro de la franja, sin texto inventado (barras y formas),
// lo que se mueve va a la derecha para que la columna de texto y la lista queden a la izquierda.
const UI_BG = "#121318", UI_PANEL = "#1b1c23", UI_LINEA = "rgba(255,255,255,0.09)", TEAL = "#3BC9B5", AZUL = "#4E7DFF", LILA = "#9B7BFF";
const Barra: React.FC<{x: number; y: number; w: number; h: number; color?: string; r?: number; o?: number}> = ({x, y, w, h, color = "rgba(255,255,255,0.22)", r = 6, o = 1}) => (
  <div style={{position: "absolute", left: x, top: y, width: w, height: h, background: color, borderRadius: r, opacity: o}} />
);
const Ventana: React.FC<{children: React.ReactNode}> = ({children}) => (
  <div style={{position: "absolute", left: 430, top: 62, width: 740, height: 690, background: UI_PANEL, borderRadius: 22,
    border: `1px solid ${UI_LINEA}`, boxShadow: "0 30px 80px rgba(0,0,0,0.55)", overflow: "hidden", transform: "scale(0.82)", transformOrigin: "0 0"}}>
    <div style={{position: "absolute", left: 0, top: 0, width: "100%", height: 52, background: "rgba(255,255,255,0.04)", borderBottom: `1px solid ${UI_LINEA}`}}>
      {[0, 1, 2].map((i) => <div key={i} style={{position: "absolute", left: 20 + i * 24, top: 19, width: 14, height: 14, borderRadius: 7, background: "rgba(255,255,255,0.16)"}} />)}
    </div>
    {children}
  </div>
);
const Doc: React.FC<{k: number}> = ({k}) => {
  const anchos = [560, 470, 610, 380, 520, 590, 300, 450];
  return (
    <Ventana>
      <Barra x={48} y={92} w={300} h={26} color="rgba(255,255,255,0.4)" r={8} />
      {anchos.map((w, i) => {
        const a = interpolate(k - 4 - i * 3, [0, 7], [0, w], clamp);   // se va escribiendo línea por línea
        return <Barra key={i} x={48} y={150 + i * 50} w={a} h={16} r={5} />;
      })}
      {(() => { const i = Math.min(anchos.length - 1, Math.max(0, Math.floor((k - 4) / 3))); const a = interpolate(k - 4 - i * 3, [0, 7], [0, anchos[i]], clamp);
        return <Barra x={52 + a} y={146} w={3} h={24} color={BLANCO} r={1} o={Math.floor(k / 8) % 2 === 0 ? 1 : 0.2} />; })()}
    </Ventana>
  );
};
const Timeline: React.FC<{k: number; dur: number}> = ({k, dur}) => {
  const u = Math.min(1, k / dur);
  const clips = [
    [TEAL, 30, 150], [TEAL, 190, 120], [TEAL, 320, 210], [TEAL, 540, 140],
    [AZUL, 30, 300], [AZUL, 340, 340],
    [LILA, 80, 90], [LILA, 420, 70], [LILA, 560, 110],
  ] as const;
  return (
    <Ventana>
      <div style={{position: "absolute", left: 48, top: 76, width: 644, height: 300, borderRadius: 14, overflow: "hidden", background: "#000"}}>
        <OffthreadVideo src={staticFile("media/camara.mp4")} muted style={{position: "absolute", left: -148, top: -210, width: 940, height: 1410, filter: GRADING}} />
      </div>
      {[0, 1, 2].map((r) => <Barra key={r} x={48} y={420 + r * 76} w={644} h={60} color="rgba(255,255,255,0.05)" r={10} />)}
      {clips.map(([c, x, w], i) => {
        const fila = c === TEAL ? 0 : c === AZUL ? 1 : 2;
        return <Barra key={i} x={48 + x} y={426 + fila * 76} w={w} h={48} color={c} r={8} o={0.85} />;
      })}
      <Barra x={48 + 40 + 560 * u} y={404} w={3} h={300} color={BLANCO} r={1} />
    </Ventana>
  );
};
const Ads: React.FC<{k: number}> = ({k}) => {
  const d = interpolate(k, [2, 26], [0, 1], clamp);
  const on = interpolate(k, [10, 16], [0, 1], clamp);
  const pts = [[0, 200], [80, 180], [160, 190], [240, 140], [320, 150], [400, 90], [480, 100], [560, 40], [600, 20]];
  const path = pts.map(([x, y], i) => `${i ? "L" : "M"}${x} ${y}`).join(" ");
  const largo = 720;
  return (
    <Ventana>
      <Barra x={48} y={84} w={220} h={22} color="rgba(255,255,255,0.4)" r={7} />
      <div style={{position: "absolute", left: 600, top: 78, width: 92, height: 36, borderRadius: 18, background: on > 0.5 ? TEAL : "rgba(255,255,255,0.16)"}}>
        <div style={{position: "absolute", left: 4 + 52 * on, top: 4, width: 28, height: 28, borderRadius: 14, background: BLANCO}} />
      </div>
      {[0, 1, 2].map((i) => (
        <div key={i} style={{position: "absolute", left: 48 + i * 220, top: 140, width: 204, height: 110, borderRadius: 14, background: "rgba(255,255,255,0.05)", border: `1px solid ${UI_LINEA}`}}>
          <Barra x={18} y={18} w={90} h={12} r={4} />
          <Barra x={18} y={48} w={interpolate(k - 6 - i * 4, [0, 10], [0, 70 + i * 40], clamp)} h={34} color={[TEAL, AZUL, LILA][i]} r={6} o={0.9} />
        </div>
      ))}
      <svg width={620} height={240} viewBox="-10 -10 620 240" style={{position: "absolute", left: 58, top: 290}}>
        {[0, 60, 120, 180].map((y) => <line key={y} x1={0} y1={y + 20} x2={600} y2={y + 20} stroke={UI_LINEA} strokeWidth={1} />)}
        <path d={path} fill="none" stroke={TEAL} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round"
          strokeDasharray={largo} strokeDashoffset={largo * (1 - d)} />
      </svg>
      {[0, 1, 2, 3, 4].map((i) => <Barra key={i} x={48 + i * 130} y={580} w={100} h={12} r={4} o={0.6} />)}
    </Ventana>
  );
};
const Insertos: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / D.fps;
  const ins = D.insertos.find((q) => t >= q.t0 && t < q.t1);
  if (!ins) return null;
  const k = f - F(ins.t0);
  const dur = F(ins.t1) - F(ins.t0);
  return (
    <div style={{position: "absolute", left: 0, top: D.franja.y, width: 1080, height: D.franja.alto, overflow: "hidden", background: UI_BG}}>
      {ins.tipo === "doc" ? <Doc k={k} /> : ins.tipo === "timeline" ? <Timeline k={k} dur={dur} /> : <Ads k={k} />}
    </div>
  );
};

// Letra: nunca menos de 40 px (regla de Leandro); la grande se achica para entrar en la columna, como hace Toni con las largas.
const ajustar = (txt: string, max: number, ancho: number, factor: number, min: number) =>
  Math.max(min, Math.min(max, ancho / (factor * Math.max(1, txt.length))));

const PalabraChica: React.FC<{p: Pal; f: number}> = ({p, f}) => {
  const o = interpolate(f - F(p.t), [0, 4], [0, 1], clamp);
  return <span style={{opacity: o, marginRight: "0.28em"}}>{p.w}</span>;
};

const Chico: React.FC<{pal: Pal[]; f: number; ancho: number; alinear: "left" | "right"}> = ({pal, f, ancho, alinear}) => (
  <div style={{width: ancho, fontFamily: SANS, fontWeight: 500, fontSize: CHICO, lineHeight: 1.1, color: BLANCO, textAlign: alinear,
    display: "flex", flexWrap: "wrap", justifyContent: alinear === "left" ? "flex-start" : "flex-end",
    textShadow: "0 2px 14px rgba(0,0,0,0.55)"}}>
    {pal.map((p, i) => <PalabraChica key={i} p={p} f={f} />)}
  </div>
);

const Grande: React.FC<{p: Pal; f: number; ancho: number; alinear: "left" | "right"}> = ({p, f, ancho, alinear}) => {
  const f0 = F(p.t) + 2;                                   // entra 2 cuadros después de la palabra (Toni: 0 a +2)
  const o = interpolate(f - f0, [0, 6], [0, 1], clamp);
  const blur = interpolate(f - f0, [0, 6], [8, 0], clamp);
  const dy = interpolate(f - f0, [0, 6], [10, 0], clamp);
  const size = p.cifra ? ajustar(p.w, 110, ancho, 0.64, 56) : ajustar(p.w, 100, ancho, 0.60, 48);
  return (
    <div style={{width: ancho, fontFamily: SANS, fontWeight: 700, fontSize: size, lineHeight: 1.05, color: BLANCO, textAlign: alinear,
      opacity: o, filter: `blur(${blur}px)`, transform: `translateY(${dy}px)`, marginTop: 2, marginBottom: 2, marginLeft: alinear === "left" ? -5 : 0, letterSpacing: "-0.015em",
      textShadow: "0 2px 16px rgba(0,0,0,0.55)", whiteSpace: "nowrap"}}>
      {p.w}
    </div>
  );
};

const Serif: React.FC<{pal: Pal[]; f: number; ancho: number; alinear: "left" | "right" | "center"; size?: number}> = ({pal, f, ancho, alinear, size = 96}) => {
  // escrita palabra por palabra: cada palabra se teclea en 5 cuadros desde que se dice (Toni la escribe en 8-13 cuadros)
  const texto = pal.map((p) => {
    const k = Math.round(interpolate(f - F(p.t), [0, 5], [0, p.w.length], clamp));
    return p.w.slice(0, k);
  });
  return (
    <div style={{width: ancho, fontFamily: SERIF, fontStyle: "italic", fontWeight: 400, fontSize: size, lineHeight: 0.98, whiteSpace: alinear === "center" ? "nowrap" : "normal", color: BLANCO,
      textAlign: alinear, textShadow: "0 2px 18px rgba(0,0,0,0.7)"}}>
      {texto.join(" ")}
    </div>
  );
};

const Bloques: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / D.fps;
  const b = D.bloques.find((q) => t >= q.t0 && t < q.t1);
  if (!b) return null;
  const enTarjeta = t >= D.tarjeta.t0 - 0.2 && t < D.tarjeta.t1;
  if (b.tipo === "serif" && b.lado === "centro") {
    const col = D.columna.centro;
    return (
      <div style={{position: "absolute", left: col[0], top: D.columna.top_centro, width: col[1] - col[0], height: D.columna.alto_centro,
        display: "flex", flexDirection: "column", justifyContent: "center"}}>
        <Serif pal={b.palabras!} f={f} ancho={col[1] - col[0]} alinear="center" size={84} />
      </div>
    );
  }
  const col = b.lado === "der" ? D.columna.der : D.columna.izq;
  const ancho = col[1] - col[0];
  const alinear = b.lado === "der" ? "right" : "left";
  return (
    <div style={{position: "absolute", left: col[0], top: enTarjeta ? D.columna.top_tarjeta : D.columna.top, width: ancho,
      height: enTarjeta ? D.columna.alto_tarjeta : D.columna.alto,
      display: "flex", flexDirection: "column", justifyContent: "center"}}>
      {b.tipo === "serif" ? <Serif pal={b.palabras!} f={f} ancho={ancho} alinear={alinear} /> : (
        <>
          {b.antes!.length > 0 && <Chico pal={b.antes!} f={f} ancho={ancho} alinear={alinear} />}
          {b.grande && <Grande p={b.grande} f={f} ancho={ancho} alinear={alinear} />}
          {b.cola!.length > 0 && <Chico pal={b.cola!} f={f} ancho={ancho} alinear={alinear === "left" ? "right" : "left"} />}
        </>
      )}
    </div>
  );
};
// Tarjeta UI: pastillas que se van tildando con un cursor cuando se dice cada palabra (como las de Toni y la de "Mis hábitos").
const Tarjeta: React.FC = () => {
  const f = useCurrentFrame();
  const T = D.tarjeta;
  const col = D.columna.izq;
  const ancho = col[1] - col[0];
  const f0 = F(T.t0) - 3;
  const fin = F(T.t1);
  if (f < f0 || f >= fin) return null;
  const ent = interpolate(f - f0, [0, 6], [0, 1], clamp);
  const sal = interpolate(f - (fin - 5), [0, 5], [1, 0], clamp);
  const alto = 44, gap = 8, pad = 14;
  const activo = T.items.filter((it) => f >= F(it.t)).length;
  // cursor: va de pastilla en pastilla; llega 3 cuadros antes del tilde
  const k = Math.min(T.items.length - 1, Math.max(0, activo - 1 + (f >= F(T.items[Math.min(activo, T.items.length - 1)].t) - 3 ? 1 : 0)));
  const cy = pad + k * (alto + gap) + alto / 2;
  return (
    <div style={{position: "absolute", left: col[0], top: D.tarjeta_y, width: ancho, padding: pad, boxSizing: "border-box",
      background: "rgba(16,16,18,0.86)", border: "1px solid rgba(255,255,255,0.14)", borderRadius: 17,
      opacity: ent * sal, transform: `scale(${0.96 + 0.04 * ent})`, filter: `blur(${(1 - ent) * 6}px)`}}>
      {T.items.filter((it) => f >= F(it.t) - 3).map((it, i) => {
        const on = f >= F(it.t);
        const pop = interpolate(f - F(it.t), [0, 4], [0, 1], clamp);
        return (
          <div key={i} style={{height: alto, marginBottom: i < T.items.filter((q) => f >= F(q.t) - 3).length - 1 ? gap : 0, borderRadius: 12,
            background: on ? "rgba(248,248,244,0.14)" : "rgba(248,248,244,0.08)", display: "flex", alignItems: "center",
            paddingLeft: 12, gap: 10, fontFamily: SANS, fontWeight: 600, fontSize: 42, lineHeight: 1, color: BLANCO,
            opacity: on ? 1 : 0.45}}>
            <div style={{width: 24, height: 24, borderRadius: 12, border: `2px solid ${BLANCO}`, background: on ? BLANCO : "transparent",
              transform: `scale(${on ? 0.9 + 0.1 * pop : 1})`, display: "flex", alignItems: "center", justifyContent: "center"}}>
              {on && <div style={{width: 10, height: 6, borderLeft: "3px solid #141416", borderBottom: "3px solid #141416",
                transform: "rotate(-45deg) translate(1px,-1px)"}} />}
            </div>
            <span style={{opacity: on ? 1 : 0.0, position: "relative", transform: `translateY(${(1 - pop) * 6}px)`}}>{it.w}</span>
          </div>
        );
      })}
      <svg width={26} height={32} viewBox="0 0 26 32" style={{position: "absolute", left: ancho - 52, top: cy - 4, transition: "none"}}>
        <path d="M2 2 L2 26 L8 20 L13 30 L17 28 L12 18 L20 18 Z" fill={BLANCO} stroke="#141416" strokeWidth={1.5} />
      </svg>
    </div>
  );
};

// Placa final: fondo #F1EFF2, CTA con las palabras que dice ("haz clic acá abajo"), bold + regular, palabra por palabra.
const Placa: React.FC = () => {
  const f = useCurrentFrame();
  const P = D.placa;
  const f0 = F(P.t0);
  if (f < f0) return null;
  const pal = (P.bold + " " + P.regular).split(" ");
  const nb = P.bold.split(" ").length;
  return (
    <AbsoluteFill style={{background: "#EFEDF1", justifyContent: "center", alignItems: "center"}}>
      <div style={{fontFamily: SANS, fontSize: 60, lineHeight: 1.1, color: "#121013", display: "flex", gap: "0.3em"}}>
        {pal.map((w, i) => (
          <span key={i} style={{fontWeight: i < nb ? 700 : 400, opacity: interpolate(f - (f0 + 2 * i), [0, 4], [0, 1], clamp)}}>{w}</span>
        ))}
      </div>
    </AbsoluteFill>
  );
};

export const Estilo: React.FC = () => (
  <AbsoluteFill style={{background: "#000"}}>
    <Sequence from={0} durationInFrames={D.cuadros_camara} layout="none">
      <Camara />
    </Sequence>
    <Insertos />
    <Bloques />
    <Tarjeta />
    <Placa />
  </AbsoluteFill>
);
