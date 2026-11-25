// T5 · piezas propias del tramo (todo en cuadro global x, sirve dentro de <Desenfoque>):
//   VidrioCaja (tarjeta de vidrio violeta con grosor, bisel, halo, brillo y sombra de contacto, en CSS 3D),
//   TarjetasT4Salen (las 2 tarjetas con anuncios reales de T4 E20 salen en 924), Reserva (E21, agenda con 6 turnos y
//   el cursor TÚ que reserva), Llamadas + LineaLlamada (E23), Plan (E24, anuncio real 02 + filas con resaltador y
//   tildes), PlanoCompletoDetras (variante de PlanoCompleto de comunes con una capa DETRÁS de Persona).
import React from "react";
import {AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile} from "remotion";
import {C, Glifo, MONO, OUT, PUNTO_DERIVA, SN, derivaCamara, n4, ss} from "../../comunes";
const cl = (a: number, b: number, x: number) => Math.min(1, Math.max(0, (x - a) / (b - a)));

const IN = Easing.in(Easing.cubic);
const TURQ = "#3FB69B";

// ---------------------------------------------------------------- vidrio con grosor
type CajaProps = {
  x: number; y: number; w: number; h: number;
  ry?: number; rx?: number; rz?: number; tx?: number; ty?: number; escala?: number; op?: number; blur?: number;
  /** -1 = sin brillo; 0 -> 1 = una banda de luz cruza de izquierda a derecha */
  brillo?: number;
  /** 0-1: halo extra (tarjeta "encendida") */
  luz?: number;
  radio?: number;
  children?: React.ReactNode;
};

export const VidrioCaja: React.FC<CajaProps> = ({x, y, w, h, ry = 0, rx = 4, rz = 0, tx = 0, ty = 0, escala = 1, op = 1, blur = 0, brillo = -1, luz = 0, radio = 26, children}) => {
  if (op <= 0.002) return null;
  const capas = [7, 6, 5, 4, 3, 2, 1];
  return (
    <div style={{position: "absolute", left: x, top: y, width: w, height: h, perspective: 1100, opacity: op, filter: blur > 0.05 ? `blur(${blur}px)` : undefined}}>
      {/* sombra de contacto */}
      <div style={{position: "absolute", left: w * 0.1 + tx, width: w * 0.8, top: h * 0.94 + ty, height: 44, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(8,2,24,0.75), rgba(8,2,24,0) 70%)", filter: "blur(8px)"}} />
      <div style={{position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `translate(${tx}px, ${ty}px) rotateY(${ry}deg) rotateX(${rx}deg) rotateZ(${rz}deg) scale(${escala})`}}>
        {/* grosor: capas violeta oscuro detrás */}
        {capas.map((k) => (
          <div key={k} style={{position: "absolute", inset: 0, borderRadius: radio, transform: `translateZ(${-k * 1.6}px)`, background: k === 7 ? "#1A0D44" : "#3B2390", border: "1px solid rgba(150,120,255,0.35)"}} />
        ))}
        <div
          style={{
            position: "absolute", inset: 0, borderRadius: radio, overflow: "hidden",
            background: "linear-gradient(158deg, rgba(74,48,150,0.94) 0%, rgba(38,22,92,0.95) 46%, rgba(22,13,58,0.97) 100%)",
            border: "1.5px solid rgba(206,188,255,0.62)",
            boxShadow: `inset 0 2px 0 rgba(255,255,255,0.35), inset 0 0 0 1px rgba(255,255,255,0.06), inset 0 -18px 30px rgba(10,4,40,0.55), 0 0 ${36 + 40 * luz}px rgba(125,84,250,${0.45 + 0.45 * luz}), 0 24px 46px rgba(0,0,0,0.55)`,
          }}
        >
          {/* bisel de arriba y reflejo */}
          <div style={{position: "absolute", left: 0, right: 0, top: 0, height: "38%", background: "linear-gradient(180deg, rgba(255,255,255,0.13), rgba(255,255,255,0))"}} />
          <div style={{position: "absolute", left: -w * 0.2, top: -h * 0.25, width: w * 0.9, height: h * 0.55, borderRadius: "50%", background: "radial-gradient(ellipse at 40% 40%, rgba(190,160,255,0.22), rgba(190,160,255,0) 70%)"}} />
          {children}
          {brillo >= 0 && brillo <= 1 ? (
            <div style={{position: "absolute", top: -h * 0.2, height: h * 1.4, width: w * 0.32, left: -w * 0.45 + brillo * w * 1.6, transform: "skewX(-18deg)", background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.28), rgba(255,255,255,0))", mixBlendMode: "screen"}} />
          ) : null}
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- vuelta 2: vidrio claro con luz propia (solo T5)
// VidrioCaja queda igual (la usa T4 y el empalme 923/924). Las tarjetas nuevas de T5 usan VidrioLuz: relleno más claro,
// borde de luz (degradé fijo + un destello que recorre el borde), halo al entrar y halo tenso en el canto.
type LuzProps = CajaProps & {
  /** 0-1: halo de entrada (fuerte al entrar, después baja) */
  halo?: number;
  /** cuadro (para el destello que recorre el borde); sin `f` no hay destello */
  f?: number;
};

const ANILLO: React.CSSProperties = {
  position: "absolute", inset: 0, padding: 2.5,
  WebkitMask: "linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0)", WebkitMaskComposite: "xor", maskComposite: "exclude",
};

export const VidrioLuz: React.FC<LuzProps> = ({x, y, w, h, ry = 0, rx = 4, rz = 0, tx = 0, ty = 0, escala = 1, op = 1, blur = 0, brillo = -1, luz = 0, radio = 26, halo = 0, f, children}) => {
  if (op <= 0.002) return null;
  const capas = [7, 6, 5, 4, 3, 2, 1];
  const a = Math.max(luz, halo);
  const giro = f === undefined ? null : (f * 7) % 360;
  return (
    <div style={{position: "absolute", left: x, top: y, width: w, height: h, perspective: 1100, opacity: op, filter: blur > 0.05 ? `blur(${blur}px)` : undefined}}>
      <div style={{position: "absolute", left: w * 0.1 + tx, width: w * 0.8, top: h * 0.94 + ty, height: 44, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(8,2,24,0.6), rgba(8,2,24,0) 70%)", filter: "blur(8px)"}} />
      <div style={{position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `translate(${tx}px, ${ty}px) rotateY(${ry}deg) rotateX(${rx}deg) rotateZ(${rz}deg) scale(${escala})`}}>
        {capas.map((k) => (
          <div key={k} style={{position: "absolute", inset: 0, borderRadius: radio, transform: `translateZ(${-k * 1.6}px)`, background: k === 7 ? "#2B1A6E" : "#5B3FC0", border: "1px solid rgba(190,170,255,0.45)"}} />
        ))}
        <div
          style={{
            position: "absolute", inset: 0, borderRadius: radio, overflow: "hidden",
            background: "linear-gradient(158deg, rgba(138,110,236,0.93) 0%, rgba(98,70,198,0.92) 44%, rgba(66,44,152,0.94) 100%)",
            boxShadow: `inset 0 3px 0 rgba(255,255,255,0.5), inset 0 -16px 28px rgba(24,10,70,0.38), 0 0 ${8 + 10 * a}px rgba(226,214,255,${0.45 + 0.35 * a}), 0 0 ${18 + 16 * a}px rgba(150,112,255,${0.35 + 0.3 * a}), 0 22px 44px rgba(0,0,0,0.45)`,
          }}
        >
          {/* bisel de arriba y reflejo */}
          <div style={{position: "absolute", left: 0, right: 0, top: 0, height: "34%", background: "linear-gradient(180deg, rgba(255,255,255,0.2), rgba(255,255,255,0))"}} />
          <div style={{position: "absolute", left: -w * 0.2, top: -h * 0.25, width: w * 0.9, height: h * 0.55, borderRadius: "50%", background: "radial-gradient(ellipse at 40% 40%, rgba(220,200,255,0.3), rgba(220,200,255,0) 70%)"}} />
          {children}
          {brillo >= 0 && brillo <= 1 ? (
            <div style={{position: "absolute", top: -h * 0.2, height: h * 1.4, width: w * 0.32, left: -w * 0.45 + brillo * w * 1.6, transform: "skewX(-18deg)", background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.32), rgba(255,255,255,0))", mixBlendMode: "screen"}} />
          ) : null}
        </div>
        {/* borde de luz: degradé fijo (más claro arriba a la izquierda) + destello que recorre el borde */}
        <div style={{...ANILLO, borderRadius: radio, background: "linear-gradient(140deg, rgba(255,255,255,0.95) 0%, rgba(214,198,255,0.55) 35%, rgba(170,140,255,0.4) 65%, rgba(240,232,255,0.85) 100%)"}} />
        {giro !== null ? (
          <div style={{...ANILLO, borderRadius: radio, padding: 3, background: `conic-gradient(from ${giro}deg, rgba(255,255,255,0) 0deg, rgba(255,255,255,1) 22deg, rgba(255,255,255,0) 60deg, rgba(255,255,255,0) 360deg)`, filter: "drop-shadow(0 0 6px rgba(230,220,255,0.9))"}} />
        ) : null}
      </div>
    </div>
  );
};

// luz local DETRÁS del gráfico (va en la capa `detras`, entre el cuarto y Persona: nunca pinta la piel)
// halo sobre la pared + partículas que suben alrededor de la tarjeta (más en el lado de afuera, no parejas)
const azar = (i: number, k: number) => {
  const s = Math.sin(i * 127.1 + k * 311.7) * 43758.5453;
  return s - Math.floor(s);
};

export const LuzLocal: React.FC<{x: number; cx: number; cy: number; w: number; h: number; entra: number; sale: number; afuera?: -1 | 1; n?: number; semilla?: number; pulsos?: number[]}> = ({x, cx, cy, w, h, entra, sale, afuera = 1, n = 30, semilla = 1, pulsos = []}) => {
  if (x < entra || x >= sale + 6) return null;
  const s = interpolate(x, [sale, sale + 5], [1, 0], C);
  const pulso = Math.max(0, ...pulsos.map((p) => interpolate(x, [p, p + 2, p + 14], [0, 0.6, 0], C)));
  const a = Math.min(1.3, interpolate(x, [entra, entra + 3, entra + 16], [0, 1.2, 0.6], C) + pulso) * s;
  const nace = interpolate(x, [entra, entra + 8], [0, 1], C);
  return (
    <>
      <div style={{position: "absolute", left: cx - w * 0.95, top: cy - h * 0.8, width: w * 1.9, height: h * 1.6, borderRadius: "50%", opacity: a,
        background: "radial-gradient(ellipse, rgba(170,134,255,0.62) 0%, rgba(130,92,245,0.3) 40%, rgba(90,50,200,0) 70%)", mixBlendMode: "screen"}} />
      {Array.from({length: n}, (_, i) => {
        const r1 = azar(i, semilla), r2 = azar(i, semilla + 7), r3 = azar(i, semilla + 13), r4 = azar(i, semilla + 19);
        // pegadas al contorno de la tarjeta, por lado: arriba 38 %, abajo 30 %, afuera 17 %, adentro 15 % (no parejas)
        const m = 10 + 95 * r2 * r2;
        const lado = r4 < 0.38 ? 0 : r4 < 0.68 ? 1 : r4 < 0.85 ? 2 : 3;
        const a1 = r1 - 0.5;
        const bx = lado < 2 ? a1 * (w + 2 * m) : (lado === 2 ? afuera : -afuera) * (w / 2 + m);
        const by = lado === 0 ? -(h / 2 + m) : lado === 1 ? h / 2 + m : a1 * (h + 2 * m);
        const vida = 34 + 22 * r3;
        const t = (x - entra + r1 * vida) % vida;
        const u = t / vida;
        const px = cx + bx + Math.sin((x + i * 9) / 11) * 6;
        const py = cy + by - u * (30 + 44 * r2);
        const lad = 3 + 6 * r3 * r3;
        const alfa = Math.min(1, Math.sin(Math.PI * u) * 1.3) * (0.7 + 0.3 * Math.sin(x * 0.6 + i * 2.1)) * s * (i / n < nace ? 1 : 0);
        if (alfa <= 0.02) return null;
        return <div key={i} style={{position: "absolute", left: px - lad / 2, top: py - lad / 2, width: lad, height: lad, borderRadius: "50%", opacity: alfa,
          background: r2 > 0.5 ? "#FFFFFF" : "#D9CBFF", boxShadow: `0 0 ${5 + 2 * lad}px rgba(200,170,255,1), 0 0 2px #fff`}} />;
      })}
    </>
  );
};

const Rotulo: React.FC<{children: React.ReactNode; color?: string; tam?: number; esp?: number}> = ({children, color = "rgba(240,234,255,0.95)", tam = 20, esp = 0.12}) => (
  <div style={{fontFamily: MONO, fontWeight: 700, fontSize: tam, letterSpacing: `${esp}em`, color, whiteSpace: "nowrap", textShadow: "0 1px 4px rgba(20,8,60,0.6)"}}>{children}</div>
);

const Tilde: React.FC<{f: number; en: number; lado?: number}> = ({f, en, lado = 30}) => {
  if (f < en) return <div style={{width: lado, height: lado, borderRadius: "50%", border: "2px solid rgba(236,228,255,0.6)", background: "rgba(255,255,255,0.08)"}} />;
  const u = interpolate(f, [en, en + 2], [0.4, 1.18], {...C, easing: OUT}) - interpolate(f, [en + 2, en + 5], [0, 0.18], C);
  const halo = interpolate(f, [en, en + 12], [1, 0.25], C);
  return (
    <div style={{width: lado, height: lado, borderRadius: "50%", background: `radial-gradient(circle at 40% 35%, #6FE0C3, ${TURQ} 60%, #2A8C74)`, transform: `scale(${u})`, boxShadow: `0 0 ${10 + 22 * halo}px rgba(63,182,155,${0.5 + 0.5 * halo})`, display: "flex", alignItems: "center", justifyContent: "center"}}>
      <svg width={lado * 0.6} height={lado * 0.6} viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round">
        <path d="M5 12.5 L10 17 L19 7.5" strokeDasharray={24} strokeDashoffset={24 * (1 - interpolate(f, [en, en + 3], [0, 1], C))} />
      </svg>
    </div>
  );
};

// ---------------------------------------------------------------- T4 E20: las 2 tarjetas con anuncios reales salen
export const TarjetasT4Salen: React.FC<{x: number; t0: number}> = ({x, t0}) => {
  const u = interpolate(x, [t0, t0 + 5], [0, 1], {...C, easing: IN});
  if (u >= 1) return null;
  const tarjeta = (lado: -1 | 1, src: string) => (
    <VidrioCaja x={lado < 0 ? 65 : 775} y={560} w={240} h={427} ry={-lado * (10 + 38 * u)} rz={lado * 6 * u} tx={lado * 470 * u} ty={-40 * u} op={1 - u * u} radio={22}>
      <div style={{position: "absolute", inset: 8, borderRadius: 16, overflow: "hidden"}}>
        <OffthreadVideo src={staticFile(src)} trimBefore={150} muted style={{width: "100%", height: "100%", objectFit: "cover"}} />
      </div>
    </VidrioCaja>
  );
  return (
    <>
      {tarjeta(-1, "trabajo/01.mp4")}
      {tarjeta(1, "trabajo/06.mp4")}
    </>
  );
};

// ---------------------------------------------------------------- E21: reserva de turno
export const RESERVA = {x: 740, y: 505, w: 255, h: 410, turno: 2, escala: 1.15};
/** centro del turno elegido (para la punta del cursor) */
export const PUNTA_TURNO = {x: 806, y: 720};
const DIAS = ["LUN", "MAR", "MIÉ", "JUE", "VIE", "SÁB"];

export const Reserva: React.FC<{x: number; entra: number; clic: number; sale: number}> = ({x, entra, clic, sale}) => {
  if (x < entra || x >= sale + 6) return null;
  const e = interpolate(x, [entra, entra + 5], [0, 1], {...C, easing: OUT});
  const s = interpolate(x, [sale, sale + 6], [0, 1], {...C, easing: IN});
  const hecho = interpolate(x, [clic, clic + 3], [0, 1], {...C, easing: OUT});
  const chip = interpolate(x, [clic + 3, clic + 6], [0, 1], {...C, easing: OUT});
  const {w, h} = RESERVA;
  const sw = (w - 36 - 12) / 2;
  return (
    <VidrioLuz x={RESERVA.x} y={RESERVA.y} w={w} h={h} ry={-12 - 40 * (1 - e)} rz={6 * (1 - e)} tx={360 * (1 - e) + 70 * s} escala={(0.9 + 0.1 * e) * (1 + 0.05 * s) * RESERVA.escala} op={Math.min(1, e * 2.5) * (1 - s)} blur={10 * s}
      brillo={x >= clic + 1 && x <= clic + 10 ? (x - clic - 1) / 9 : -1} luz={hecho * interpolate(x, [clic, clic + 14], [1, 0.3], C)}
      halo={interpolate(x, [entra, entra + 3, entra + 14], [0, 1, 0.25], C)} f={x}>
      <div style={{position: "absolute", left: 18, right: 18, top: 16}}>
        <div style={{display: "flex", justifyContent: "space-between", alignItems: "center"}}>
          <Rotulo tam={20} esp={0.2}>AGENDA</Rotulo>
          <div style={{width: 12, height: 12, borderRadius: "50%", background: hecho > 0.5 ? TURQ : "#E2D6FF", boxShadow: `0 0 12px ${hecho > 0.5 ? TURQ : "#B79FFF"}`}} />
        </div>
        <div style={{fontFamily: "Poppins", fontWeight: 700, fontSize: 32, color: "#fff", marginTop: 6, lineHeight: "38px", textShadow: "0 2px 8px rgba(30,10,80,0.5)"}}>Asesoría</div>
        <div style={{marginTop: 4}}><Rotulo tam={19} esp={0.06} color={hecho > 0.5 ? "#C9FFF0" : "rgba(236,228,255,0.92)"}>{hecho > 0.5 ? "TURNO ELEGIDO" : "ELIGE UN TURNO"}</Rotulo></div>
      </div>
      {Array.from({length: 6}, (_, i) => {
        const col = i % 2;
        const fila = Math.floor(i / 2);
        const ap = interpolate(x, [entra + 2 + i, entra + 5 + i], [0, 1], {...C, easing: OUT});
        const elegido = i === RESERVA.turno;
        const sobre = elegido ? interpolate(x, [clic - 3, clic], [0, 1], C) : 0;
        const k = elegido ? hecho : 0;
        const pres = elegido && x >= clic && x < clic + 4 ? 1 - 0.06 * Math.sin((Math.PI * (x - clic)) / 4) : 1;
        return (
          <div key={i} style={{position: "absolute", left: 18 + col * (sw + 12), top: 128 + fila * 62, width: sw, height: 50, borderRadius: 14, opacity: ap, transform: `translateY(${(1 - ap) * 10}px) scale(${pres})`,
            background: k > 0 ? `linear-gradient(180deg, rgba(196,172,255,${k}) 0%, rgba(140,100,255,${k}) 100%)` : "rgba(255,255,255,0.12)",
            border: `2px ${k > 0 ? "solid" : "dashed"} rgba(${215 + 40 * sobre},${200 + 55 * sobre},255,${0.55 + 0.45 * Math.max(sobre, k)})`,
            boxShadow: k > 0 ? `0 0 ${24 * k}px rgba(150,110,255,0.95), inset 0 1px 0 rgba(255,255,255,0.6)` : "none", display: "flex", alignItems: "center", justifyContent: "center", gap: 8}}>
            {k > 0.4 ? <Tilde f={x} en={clic + 1} lado={24} /> : null}
            <Rotulo tam={20} esp={0.08} color={k > 0.4 ? "#FFFFFF" : "rgba(240,234,255,0.9)"}>{DIAS[i]}</Rotulo>
          </div>
        );
      })}
      <div style={{position: "absolute", left: 16, right: 16, top: 330, height: 58, borderRadius: 29, display: "flex", alignItems: "center", justifyContent: "center", gap: 10, opacity: chip, transform: `scale(${0.7 + 0.3 * chip})`,
        background: "linear-gradient(180deg, rgba(63,182,155,0.5), rgba(63,182,155,0.26))", border: "2px solid rgba(140,236,210,0.9)", boxShadow: `0 0 ${22 * chip}px rgba(63,182,155,0.7)`}}>
        <Tilde f={x} en={clic + 3} lado={28} />
        <Rotulo color="#FFFFFF" tam={21} esp={0.1}>RESERVADA</Rotulo>
      </div>
    </VidrioLuz>
  );
};

// ---------------------------------------------------------------- E23: videollamadas
const Silueta: React.FC<{lado: number}> = ({lado}) => (
  <svg width={lado} height={lado} viewBox="0 0 100 100" style={{display: "block"}}>
    <defs>
      <linearGradient id="sil" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#F2ECFF" />
        <stop offset="1" stopColor="#B9A2F5" />
      </linearGradient>
    </defs>
    <circle cx="50" cy="38" r="17" fill="url(#sil)" />
    <path d="M18 92 C20 68 34 60 50 60 C66 60 80 68 82 92 Z" fill="url(#sil)" />
  </svg>
);

const Boton: React.FC<{tipo: "mic" | "cam" | "fin"; on?: boolean}> = ({tipo, on}) => (
  <div style={{width: 40, height: 40, borderRadius: "50%", background: tipo === "fin" ? "linear-gradient(180deg,#F26B7A,#C93A4C)" : on ? "rgba(150,110,255,0.95)" : "rgba(255,255,255,0.2)", border: "1px solid rgba(255,255,255,0.3)", display: "flex", alignItems: "center", justifyContent: "center"}}>
    <svg width={18} height={18} viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round">
      {tipo === "mic" ? <><rect x="9" y="3" width="6" height="11" rx="3" /><path d="M5 11a7 7 0 0 0 14 0M12 18v3" /></> : tipo === "cam" ? <><rect x="3" y="7" width="12" height="10" rx="2" /><path d="M15 11l6-3v8l-6-3" /></> : <path d="M4 14c4-4 12-4 16 0l-2 3-3-1v-2c-2-.6-4-.6-6 0v2l-3 1z" />}
    </svg>
  </div>
);

export const LLAMADA = {y: 322, w: 240, h: 300, izq: 85, der: 755, escala: 1.18};

const Llamada: React.FC<{x: number; lado: -1 | 1; entra: number; conecta: number; sale: number}> = ({x, lado, entra, conecta, sale}) => {
  if (x < entra || x >= sale + 6) return null;
  const e = interpolate(x, [entra, entra + 6], [0, 1], {...C, easing: OUT});
  const t = interpolate(x, [conecta, conecta + 6], [0, 1], {...C, easing: OUT});
  const yo = lado < 0;
  // vuelta 6 (arreglo 7): TÚ ya no se apaga en 1 cuadro; sale antes, en 5 cuadros (sale-2 -> sale+3, 1063-1068): escala
  // 1 -> 0,9, 60 px a la izquierda y desenfoque 0 -> 10 con out-quad, fundido lineal (con out-quad en 4 cuadros quedaba al
  // 25 % en 1065 con el plan todavía invisible: otra vez el hueco). Se cruza con el plan en 1066-1067 (40 % y 20 %).
  // AGENCIA sigue saliendo como antes (sale -> sale+6 hacia la derecha).
  const uy = yo ? cl(sale - 2, sale + 3, x) : 0;
  const sy = 1 - (1 - uy) * (1 - uy);
  const s = yo ? 0 : interpolate(x, [sale, sale + 6], [0, 1], {...C, easing: IN});
  const on = x >= conecta;
  const habla = on ? Math.abs(Math.sin((x - conecta) / 2.2 + (lado > 0 ? 1.3 : 0))) : 0;
  const puntos = ".".repeat(1 + (Math.floor(x / 4) % 3));
  const {w, h} = LLAMADA;
  return (
    <VidrioLuz x={yo ? LLAMADA.izq : LLAMADA.der} y={LLAMADA.y} w={w} h={h} ry={-lado * (10 + 10 * t + 40 * (1 - e))} rz={lado * 8 * (1 - e)} tx={lado * (380 * (1 - e) + 440 * s + 60 * sy)} ty={-20 * s} escala={(0.92 + 0.08 * e) * (1 - 0.1 * sy) * LLAMADA.escala} op={Math.min(1, e * 2) * (1 - s * s) * (1 - uy)} blur={9 * (1 - e) + 8 * s + 10 * sy}
      luz={on ? 0.35 + 0.35 * interpolate(x, [conecta, conecta + 10], [1, 0], C) : 0} brillo={on ? interpolate(x, [conecta, conecta + 9], [0, 1], C) : -1}
      halo={interpolate(x, [entra, entra + 3, entra + 14], [0, 1, 0.25], C)} f={x + (yo ? 0 : 25)}>
      <div style={{position: "absolute", left: 16, right: 16, top: 14, display: "flex", justifyContent: "space-between", alignItems: "center"}}>
        <Rotulo tam={19} esp={0.06}>VIDEOLLAMADA</Rotulo>
        <div style={{width: 12, height: 12, borderRadius: "50%", background: on ? TURQ : "#F26B7A", boxShadow: `0 0 8px ${on ? TURQ : "#F26B7A"}`, opacity: on ? 1 : 0.55 + 0.45 * Math.sin(x / 2)}} />
      </div>
      <div style={{position: "absolute", left: 0, right: 0, top: 48, height: 120, display: "flex", alignItems: "center", justifyContent: "center"}}>
        {/* anillo que late cuando habla */}
        <div style={{position: "absolute", width: yo ? 116 : 196, height: 116, borderRadius: yo ? "50%" : 30, border: `2px solid rgba(111,224,195,${0.85 * habla})`, boxShadow: `0 0 ${16 * habla}px rgba(63,182,155,0.7)`, transform: `scale(${1.04 + 0.06 * habla})`}} />
        {yo ? (
          <div style={{width: 104, height: 104, borderRadius: "50%", overflow: "hidden", background: "linear-gradient(160deg, #7D54FA, #3A1E8C)", border: "1.5px solid rgba(230,220,255,0.6)"}}>
            <div style={{marginTop: 8}}><Silueta lado={104} /></div>
          </div>
        ) : (
          <div style={{width: 184, height: 104, borderRadius: 26, background: "linear-gradient(160deg, #2A1666, #140B36)", border: "1.5px solid rgba(230,220,255,0.6)", display: "flex", alignItems: "center", justifyContent: "center"}}>
            <span style={{fontFamily: "Anton", fontSize: 50, letterSpacing: "0.08em", paddingLeft: "0.08em", background: "linear-gradient(180deg, #FFFFFF 0%, #E4DAFF 55%, #A98BFF 100%)", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", filter: "drop-shadow(0 0 10px rgba(139,92,255,0.8))"}}>AGENCIA</span>
          </div>
        )}
      </div>
      <div style={{position: "absolute", left: 0, right: 0, top: 174, textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center"}}>
        <div style={{fontFamily: "Poppins", fontWeight: 700, fontSize: 32, color: "#fff", lineHeight: "36px", textShadow: "0 2px 8px rgba(30,10,80,0.5)"}}>{yo ? "TÚ" : "AGENCIA"}</div>
        <div style={{marginTop: 4}}><Rotulo tam={19} esp={0.06} color={on ? "#C9FFF0" : "rgba(240,234,255,0.92)"}>{on ? "CONECTADOS" : `CONECTANDO${puntos}`}</Rotulo></div>
      </div>
      <div style={{position: "absolute", left: 0, right: 0, bottom: 12, display: "flex", justifyContent: "center", gap: 10}}>
        <Boton tipo="mic" on={on} />
        <Boton tipo="cam" on={on} />
        <Boton tipo="fin" />
      </div>
    </VidrioLuz>
  );
};

export const Llamadas: React.FC<{x: number; entra: [number, number]; conecta: number; sale: number}> = ({x, entra, conecta, sale}) => (
  <>
    <Llamada x={x} lado={-1} entra={entra[0]} conecta={conecta} sale={sale} />
    <Llamada x={x} lado={1} entra={entra[1]} conecta={conecta} sale={sale} />
  </>
);

/** la línea que une las llamadas, por ARRIBA y DETRÁS de la cabeza (va en `detras` de PlanoCompletoDetras) */
const P0 = {x: 340, y: 440};
const P1 = {x: 540, y: 270};
const P2 = {x: 740, y: 440};
const bez = (u: number) => ({x: (1 - u) ** 2 * P0.x + 2 * (1 - u) * u * P1.x + u * u * P2.x, y: (1 - u) ** 2 * P0.y + 2 * (1 - u) * u * P1.y + u * u * P2.y});

export const LineaLlamada: React.FC<{x: number; dibuja: number; conecta: number; sale: number}> = ({x, dibuja, conecta, sale}) => {
  if (x < dibuja || x >= sale + 6) return null;
  const u = interpolate(x, [dibuja, dibuja + 6], [0, 1], {...C, easing: OUT});
  const c = interpolate(x, [conecta, conecta + 4], [0, 1], C);
  const s = interpolate(x, [sale, sale + 6], [1, 0], {...C, easing: Easing.in(Easing.quad)});
  const d = `M ${P0.x} ${P0.y} Q ${P1.x} ${P1.y} ${P2.x} ${P2.y}`;
  const L = 640;
  const pulso = x >= conecta ? ((x - conecta) / 12) % 1 : -1;
  const pp = pulso >= 0 ? bez(pulso) : null;
  return (
    <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0, opacity: s, overflow: "visible"}}>
      <defs>
        <mask id="dibuja">
          <path d={d} fill="none" stroke="#fff" strokeWidth={30} strokeDasharray={L} strokeDashoffset={L * (1 - u)} />
        </mask>
        <filter id="halo" x="-20%" y="-50%" width="140%" height="200%">
          <feGaussianBlur stdDeviation={8} />
        </filter>
      </defs>
      <g mask="url(#dibuja)">
        <path d={d} fill="none" stroke="#C9B4FF" strokeWidth={4} strokeDasharray="10 12" strokeLinecap="round" opacity={1 - c} />
        <path d={d} fill="none" stroke="#9B7BFF" strokeWidth={14} opacity={0.8 * c} filter="url(#halo)" />
        <path d={d} fill="none" stroke="#F2ECFF" strokeWidth={4.5} strokeLinecap="round" opacity={c} />
      </g>
      {[P0, P2].map((p, i) => (
        <circle key={i} cx={p.x} cy={p.y} r={7 + 3 * c} fill={c > 0.5 ? "#F2ECFF" : "#B79FFF"} opacity={u} style={{filter: `drop-shadow(0 0 ${6 + 10 * c}px rgba(155,123,255,0.95))`}} />
      ))}
      {pp ? <circle cx={pp.x} cy={pp.y} r={9} fill="#FFFFFF" style={{filter: "drop-shadow(0 0 14px rgba(200,180,255,1))"}} /> : null}
    </svg>
  );
};

// ---------------------------------------------------------------- E24: plan para tus campañas
/** a la IZQUIERDA (lado -1): en E24 Persona se inclina a la derecha y a la derecha la tarjeta le tapaba un ojo.
 *  Ancho tope ~310 (la cara arranca en x ~380 y el empuje de E24 la corre a la izquierda). */
export const PLAN = {x: 66, y: 318, w: 296, h: 616, lado: -1};
const FILAS = [
  {texto: "OBJETIVO", glifo: "diana"},
  {texto: "PÚBLICO", glifo: "usuarios"},
  {texto: "CREATIVO", glifo: "foco"},
];

export const Plan: React.FC<{x: number; entra: number; filas: number[]; sale: number; inicio: number}> = ({x, entra, filas, sale, inicio}) => {
  if (x < entra || x >= sale + 6) return null;
  const e = interpolate(x, [entra, entra + 5], [0, 1], {...C, easing: OUT});
  // vuelta 5: sale con barrido hacia su lado que arranca en movimiento (0,35·u + 0,65·u², 460 px), desenfoque con la
  // velocidad y fundido recién en la 2.ª mitad (antes 130 px con IN cúbica: se leía como fundido)
  const us = cl(sale, sale + 6, x);
  const s = 0.35 * us + 0.65 * us * us;
  const brilla = filas[2];
  const listo = x >= brilla + 3;
  const luz = interpolate(x, [brilla, brilla + 3, brilla + 16], [0, 1, 0.35], C);
  const {w, h} = PLAN;
  const prog = interpolate(x, [entra, sale], [0.05, 0.95], C);
  const vw = 176, vh = 300;
  return (
    <VidrioLuz x={PLAN.x} y={PLAN.y} w={w} h={h} ry={-PLAN.lado * (12 + 42 * (1 - e))} rz={PLAN.lado * 5 * (1 - e)} tx={PLAN.lado * (400 * (1 - e) + 460 * s)} escala={(0.9 + 0.1 * e) * (1 + 0.04 * s)} op={Math.min(1, e * 2.5) * (1 - ss(cl(0.4, 1, us)))} blur={12 * us}
      luz={luz} brillo={x >= brilla ? interpolate(x, [brilla, brilla + 10], [0, 1], C) : -1}
      halo={interpolate(x, [entra, entra + 3, entra + 14], [0, 1, 0.25], C)} f={x + 12}>
      <div style={{position: "absolute", left: 18, right: 18, top: 16, display: "flex", justifyContent: "space-between", alignItems: "center"}}>
        <Rotulo tam={20} esp={0.12}>PLAN PARA</Rotulo>
        <div style={{display: "flex", alignItems: "center", gap: 7}}>
          <div style={{width: 12, height: 12, borderRadius: "50%", background: listo ? TURQ : "#E2D6FF", boxShadow: `0 0 ${listo ? 14 : 8}px ${listo ? TURQ : "#B79FFF"}`, opacity: listo ? 1 : 0.55 + 0.45 * Math.sin(x / 2)}} />
          {listo ? <Rotulo tam={20} esp={0.08} color="#C9FFF0">LISTO</Rotulo> : null}
        </div>
      </div>
      <div style={{position: "absolute", left: 18, top: 44, fontFamily: "Poppins", fontWeight: 700, fontSize: 34, lineHeight: "40px", color: "#fff", textShadow: "0 2px 8px rgba(30,10,80,0.5)"}}>Tus campañas</div>
      {/* anuncio real de la agencia (02, 8,0-10,7 s: guiones, edición, campañas; sin números) */}
      <div style={{position: "absolute", left: (w - vw) / 2, top: 96, width: vw, height: vh, borderRadius: 14, overflow: "hidden", border: "2px solid rgba(236,226,255,0.8)", boxShadow: "0 10px 24px rgba(0,0,0,0.45), 0 0 20px rgba(150,110,255,0.55)", background: "#0B0718"}}>
        <Sequence from={entra - inicio} layout="none">
          <OffthreadVideo src={staticFile("trabajo/02.mp4")} trimBefore={192} muted style={{width: vw, height: vh, objectFit: "cover"}} />
        </Sequence>
        <div style={{position: "absolute", left: 8, top: 8, padding: "4px 9px", borderRadius: 9, background: "rgba(12,6,30,0.72)"}}><Rotulo tam={17} esp={0.08} color="#F2ECFF">▶ ANUNCIO</Rotulo></div>
        <div style={{position: "absolute", left: 0, bottom: 0, height: 5, width: `${prog * 100}%`, background: "linear-gradient(90deg,#9B7BFF,#E9E1FF)", boxShadow: "0 0 8px #9B7BFF"}} />
      </div>
      {FILAS.map((fi, i) => {
        const p = interpolate(x, [filas[i], filas[i] + 5], [0, 1], {...C, easing: OUT});
        const ap = interpolate(x, [entra + 3 + 2 * i, entra + 7 + 2 * i], [0, 1], {...C, easing: OUT});
        return (
          <div key={i} style={{position: "absolute", left: 12, right: 12, top: 414 + i * 64, height: 56, opacity: ap, transform: `translateX(${(1 - ap) * 24}px)`}}>
            {/* resaltador lavanda que pinta la fila */}
            <div style={{position: "absolute", left: 2, top: 5, height: 46, width: `${p * 98}%`, borderRadius: 10, background: "linear-gradient(90deg, rgba(214,192,255,0.72), rgba(190,162,255,0.6))", transform: "rotate(-1.2deg)", boxShadow: p > 0 ? "0 0 16px rgba(190,162,255,0.55)" : "none"}} />
            <div style={{position: "absolute", inset: 0, display: "flex", alignItems: "center", gap: 10, paddingLeft: 8}}>
              <div style={{width: 38, height: 38, borderRadius: 11, background: "linear-gradient(145deg, #D3BDFF 0%, #9468FF 45%, #5A2FD0 100%)", boxShadow: "inset 0 1px 0 rgba(255,255,255,0.7), 0 0 12px rgba(160,112,255,0.7)", display: "flex", alignItems: "center", justifyContent: "center"}}>
                <Glifo nombre={fi.glifo} lado={22} trazo={2.4} />
              </div>
              <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 22, letterSpacing: "0.06em", color: "#FFFFFF", flex: 1, textShadow: "0 1px 6px rgba(40,10,110,0.85)"}}>{fi.texto}</div>
              <div style={{marginRight: 6}}><Tilde f={x} en={filas[i] + 3} lado={30} /></div>
            </div>
          </div>
        );
      })}
    </VidrioLuz>
  );
};

// ---------------------------------------------------------------- variante de PlanoCompleto con capa detrás de Persona
const CAJA: React.CSSProperties = {position: "absolute", left: (1080 - 1080 * SN) / 2, top: 0, width: 1080 * SN, height: 1920};

/** Igual que PlanoCompleto de comunes + `detras`: va entre el cuadro y Persona recortada (look natural 03/10: sin luces, el
 *  prop `luces` no hace nada),
 *  dentro del mismo zoom (así la línea de E23 pasa por detrás de la cabeza). */
export const PlanoCompletoDetras: React.FC<{f: number; f0: number; zoom?: number; origen?: {x: number; y: number}; luces?: number; detras?: React.ReactNode; delante?: React.ReactNode; deriva?: boolean}> = ({f, f0, zoom = 1, origen = {x: 540, y: 760}, detras, delante, deriva = true}) => {
  const n = n4(f0, f);
  // deriva de cámara de comunes (1,5 %/s alrededor de los ojos de la imagen); no mueve `detras` ni `delante`
  const d = deriva ? derivaCamara(f0 + f) : 0;
  const der: React.CSSProperties = {position: "absolute", inset: 0, transform: `scale(${1 + d})`, transformOrigin: `${(1080 - 1080 * SN) / 2 + PUNTO_DERIVA.x * SN}px ${(PUNTO_DERIVA.y * 1920) / 1620}px`};
  return (
    <AbsoluteFill style={{background: "#000"}}>
      <div style={{position: "absolute", inset: 0, transform: `scale(${zoom})`, transformOrigin: `${origen.x}px ${origen.y}px`}}>
        <div style={der}>
          <Img src={staticFile(`v2/cuadro/${n}.jpg`)} style={CAJA} />
        </div>
        {detras}
        <div style={der}>
          <Img src={staticFile(`v2/persona/${n}.webp`)} style={{...CAJA, height: 1780 * SN}} />
        </div>
      </div>
      {delante}
    </AbsoluteFill>
  );
};

