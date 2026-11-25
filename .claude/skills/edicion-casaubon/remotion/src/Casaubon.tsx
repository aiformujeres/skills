import React from "react";
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from "remotion";
import datos from "./datos.json";
import "./fuentes";

// Skill edicion-casaubon: un crudo a cámara editado como los reels "comunicadores" de Manuel Casaubon.
// Medidas en ~/.claude/skills/edicion-casaubon/referencia/estilo.md; datos en datos.json (plan.py del video, hecho con
// scripts/casaubon.py). Todo dentro de la zona segura de anuncios (x 65-1015, y 270-1248). Probado el 30/09/26 con el
// 06 de Persona ("está increíble").

const FPS = datos.fps;
const cl = (x: number) => Math.max(0, Math.min(1, x));
const outCubic = (x: number) => 1 - Math.pow(1 - cl(x), 3);
const F = (t: number) => Math.round(t * FPS);
const FAM: Record<string, string> = {light: "Sequel Light", semi: "Sequel Semi"};
const BASE = 0.89; // con line-height 1, la línea de base cae a 0,89 em del borde de arriba (ascent 0,98, descent 0,2)
const CARA = (datos as any).cara ?? {x: 540, y: 590}; // centro de la cara en camara.mp4 (base.py): el zoom sale de ahí

type Linea = {txt: string; t: number; peso: string; px: number; track: number; color?: string};
type Bloque = {t0: number; t1: number; lineas: Linea[]; zona: string; cta?: any};

// ---------------------------------------------------------------- texto
// Entrada medida en los 4 reels: fundido de ~6 cuadros con un desenfoque de 3 px que se va en los primeros 4, sin escala.
// El CTA entra con el "dese opa" del Loom (desenfoque + opacidad, 21 cuadros).
const Texto: React.FC<{l: Linea; y: number; x?: number; align?: "center" | "left"; color: string; sombra?: string; lento?: boolean}> = ({
  l, y, x = 540, align = "center", color, sombra, lento,
}) => {
  const f = useCurrentFrame();
  const d = f - F(l.t);
  if (d < 0) return null;
  const dur = lento ? 21 : 6;
  const op = outCubic(d / dur);
  const blur = lento ? 14 * (1 - outCubic(d / dur)) : 3 * (1 - cl(d / 4));
  return (
    <div
      style={{
        position: "absolute",
        top: y - BASE * l.px,
        left: align === "center" ? x - 540 : x,
        width: align === "center" ? 1080 : 1080 - x - 40,
        textAlign: align,
        fontFamily: FAM[l.peso],
        fontSize: l.px,
        lineHeight: 1,
        letterSpacing: `${l.track}em`,
        color: l.color ?? color,
        whiteSpace: "nowrap",
        opacity: op,
        filter: blur > 0.05 ? `blur(${blur}px)` : undefined,
        textShadow: sombra,
      }}
    >
      {l.txt}
    </div>
  );
};

// bases de cada línea: se apilan con la altura de mayúscula de la que viene y se anclan según la zona
const bases = (ls: {peso: string; px: number}[], zona: string): number[] => {
  const ys: number[] = [0];
  for (let i = 1; i < ls.length; i++) {
    const a = ls[i - 1], b = ls[i];
    // +16 antes de la palabra fija del CTA (118 px): sin eso la "j" de "abajo" tocaba las comillas (07)
    const extra = (b.peso === "semi" ? 8 : a.peso === "semi" ? 4 : 14) + (b.px >= 118 && a.px < 96 ? 16 : 0);
    ys.push(ys[i - 1] + 0.72 * b.px + extra);
  }
  const ult = ls[ls.length - 1];
  const alto = ys[ys.length - 1] + 0.72 * ls[0].px; // de la mayúscula de la primera a la base de la última
  let ancla: number;
  if (zona === "cam") ancla = ult.peso === "semi" ? 1186 : 1200;
  else if (zona === "titulo") ancla = 500;
  else if (zona === "arriba") return ys.map((y) => y + 440); // la primera línea con base en 440 (b-roll de Nico)
  else if (zona === "franja") ancla = 692 + alto / 2; // centrado en la franja negra (y 578-807)
  else ancla = 960 + alto / 2; // centro
  const off = ancla - ys[ys.length - 1];
  return ys.map((y) => y + off);
};

const BloqueTexto: React.FC<{b: Bloque; color: string; sombra?: string}> = ({b, color, sombra}) => {
  const f = useCurrentFrame();
  if (f < F(b.t0) || f >= F(b.t1)) return null;
  const ls = [...b.lineas];
  const cta = b.cta ? (b.cta === "sigue" ? CTA_ACTUAL.l : b.cta) : null;
  const todas = cta ? [...ls, {peso: "semi", px: cta.px}] : ls;
  const ys = bases(todas, b.zona);
  return (
    <>
      {ls.map((l, i) => (
        <Texto key={i} l={l} y={ys[i]} color={color} sombra={sombra} />
      ))}
    </>
  );
};

// la palabra del CTA queda fija entre bloques: se dibuja aparte, desde que entra hasta el último bloque que la sigue
const CTA_ACTUAL: {l: any; t0: number; t1: number; zona: string} = {l: null, t0: 0, t1: 0, zona: "cam"};
for (const p of datos.pantallas as any[]) {
  for (const b of (p.bloques ?? []) as Bloque[]) {
    if (b.cta && b.cta !== "sigue") {
      CTA_ACTUAL.l = {txt: b.cta.txt, t: b.cta.t, peso: "semi", px: b.cta.px, track: -0.05};
      CTA_ACTUAL.t0 = b.t0;
      CTA_ACTUAL.zona = b.zona;
    }
    if (b.cta) CTA_ACTUAL.t1 = b.t1;
  }
}
const CtaFija: React.FC = () => {
  const f = useCurrentFrame();
  if (!CTA_ACTUAL.l || f < F(CTA_ACTUAL.t0) || f >= F(CTA_ACTUAL.t1)) return null;
  const ys = bases([{peso: "light", px: 74}, {peso: "semi", px: CTA_ACTUAL.l.px}], CTA_ACTUAL.zona);
  return <Texto l={CTA_ACTUAL.l} y={ys[1]} color="#ffffff" sombra={SOMBRA_CAM} lento />;
};

const SOMBRA_CAM = "0 2px 18px rgba(0,0,0,0.35)";
const SOMBRA_TIT = "0 0 16px rgba(0,0,0,0.35)";

// ---------------------------------------------------------------- cámara
// Zoom medido: empuje lineal 3,5-7 %/s, o arranca en 1,3 después del destello y se aleja frenando en ~0,9 s. En cada corte
// de toma alterna dos encuadres a 7,5 % (Rolón), así el salto de toma se lee como un cambio de plano.
const zoomCam = (p: any, t: number): number => {
  const u = t - p.t0;
  let z = 1;
  if (p.zoom === "empuje") z = 1 + Math.min(0.2, 0.035 * u);
  else if (p.zoom === "aleja") z = u < 0.9 ? 1.3 - 0.3 * outCubic(u / 0.9) : 1 + 0.015 * (u - 0.9);
  else if (p.zoom === "cta") z = 1 + Math.min(0.22, 0.025 * u);
  const k = (p.tomas ?? []).filter((c: number) => c <= t + 1e-6).length;
  return z * (k % 2 === 1 ? 1.075 : 1);
};

const Camara: React.FC<{p: any; dy?: number}> = ({p, dy = 0}) => {
  const f = useCurrentFrame(); // dentro de la Sequence
  const t = p.t0 + f / FPS;
  const z = zoomCam(p, t);
  return (
    <AbsoluteFill style={{transform: `translateY(${dy}px)`}}>
      <AbsoluteFill style={{transformOrigin: `${CARA.x}px ${CARA.y}px`, transform: `scale(${z})`}}>
        <OffthreadVideo src={staticFile("media/camara.mp4")} startFrom={F(p.t0)} muted style={{width: 1080, height: 1920}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- medios en tarjeta
const esVideo = (s: string) => /\.(mp4|mov|m4v|webm)$/i.test(s); // un .MOV de iPhone con <Img> aborta el render
const Medio: React.FC<{src: string; w: number; h: number; encaje?: string; pos?: string; extra?: React.CSSProperties}> = ({
  src, w, h, encaje = "cover", pos = "50% 50%", extra,
}) => {
  const st: React.CSSProperties = {width: w, height: h, objectFit: encaje as any, objectPosition: pos, ...extra};
  return esVideo(src) ? <OffthreadVideo src={staticFile(src)} muted style={st} /> : <Img src={staticFile(src)} style={st} />;
};

// tarjeta horizontal de las pantallas de color: 880x600, radio 56, borde nítido; crece 5 % lineal mientras está
const Tarjeta: React.FC<{c: any; w?: number; h?: number; y?: number; radio?: number}> = ({c, w = 880, h = 620, y = 580, radio = 56}) => {
  const f = useCurrentFrame();
  const dur = F(c.t1) - F(c.t0);
  const s = 1 + 0.05 * cl(f / Math.max(1, dur));
  return (
    <div
      style={{
        position: "absolute",
        left: 540 - w / 2,
        top: y,
        width: w,
        height: h,
        borderRadius: radio,
        overflow: "hidden",
        transform: `scale(${s})`,
        transformOrigin: "50% 50%",
        boxShadow: "0 10px 40px rgba(0,0,0,0.25)",
      }}
    >
      {c.encaje === "contain" ? (
        // la imagen entera (capturas de perfil, fotos que no se pueden cortar) sobre ella misma desenfocada
        <>
          <div style={{position: "absolute", inset: 0}}>
            <Medio src={c.src} w={w} h={h} extra={{filter: "blur(28px) brightness(0.65)", transform: "scale(1.15)"}} />
          </div>
          <div style={{position: "absolute", inset: 0}}>
            <Medio src={c.src} w={w} h={h} encaje="contain" />
          </div>
        </>
      ) : (
        <Medio src={c.src} w={w} h={h} pos={c.pos} />
      )}
    </div>
  );
};

// viñeta (Rolón): en los fondos claros las esquinas bajan poco y cálidas (#f2e9e1 -> #d4cbc0), en los oscuros bastante
const claro = (hex: string) => parseInt(hex.slice(1, 3), 16) > 200;
const fondoViñeta = (hex: string) =>
  `radial-gradient(ellipse 85% 70% at 50% 45%, ${hex} 0%, ${hex} 45%, ${claro(hex) ? oscuro(hex, 0.86, 1.02) : oscuro(hex, 0.55)} 100%)`;
const oscuro = (hex: string, k: number, calido = 1) => {
  const n = parseInt(hex.slice(1), 16);
  const r = Math.min(255, Math.round(((n >> 16) & 255) * k * calido)), g = Math.round(((n >> 8) & 255) * k),
    b = Math.round((n & 255) * k / calido);
  return `rgb(${r},${g},${b})`;
};

// ---------------------------------------------------------------- pantallas
const Pantalla: React.FC<{p: any}> = ({p}) => {
  const rel = (b: Bloque): Bloque => ({...b, t0: b.t0 - p.t0, t1: b.t1 - p.t0, lineas: b.lineas.map((l) => ({...l, t: l.t - p.t0}))});
  const bl: Bloque[] = (p.bloques ?? []).map(rel);

  if (p.tipo === "camara")
    return (
      <AbsoluteFill>
        <Camara p={p} />
        {bl.map((b, i) => (
          <BloqueTexto key={i} b={b} color="#ffffff" sombra={SOMBRA_CAM} />
        ))}
      </AbsoluteFill>
    );

  if (p.tipo === "split")
    return (
      <AbsoluteFill style={{backgroundColor: "#000"}}>
        <div style={{position: "absolute", left: 0, top: 808, width: 1080, height: 1112, overflow: "hidden"}}>
          <div style={{position: "absolute", left: 0, top: 1100 - CARA.y - 808, width: 1080, height: 1920}}>
            <Camara p={{...p, zoom: "ninguno", tomas: []}} />
          </div>
        </div>
        <div style={{position: "absolute", left: 0, top: 0, width: 1080, height: 578, overflow: "hidden"}}>
          <Medio src={p.arriba} w={1080} h={578} />
        </div>
        {bl.map((b, i) => (
          <BloqueTexto key={i} b={b} color="#ffffff" />
        ))}
      </AbsoluteFill>
    );

  if (p.tipo === "color")
    return (
      <AbsoluteFill style={{background: fondoViñeta(p.fondo)}}>
        {p.tarjetas.map((c: any, i: number) => (
          <Sequence key={i} from={F(c.t0) - F(p.t0)} durationInFrames={F(c.t1) - F(c.t0)} layout="none">
            <Tarjeta c={c} />
          </Sequence>
        ))}
        {bl.map((b, i) => (
          <BloqueTexto key={i} b={b} color="#ffffff" sombra={SOMBRA_TIT} />
        ))}
      </AbsoluteFill>
    );

  if (p.tipo === "palabra")
    return (
      <AbsoluteFill style={{background: fondoViñeta(p.fondo)}}>
        {bl.map((b, i) => (
          <BloqueTexto key={i} b={b} color={p.texto} />
        ))}
      </AbsoluteFill>
    );

  if (p.tipo === "lista")
    return (
      <AbsoluteFill style={{backgroundColor: p.fondo}}>
        {p.items.map((it: any, i: number) => (
          <Sequence key={i} from={F(it.t0) - F(p.t0)} durationInFrames={F(it.t1) - F(it.t0)} layout="none">
            <ItemLista it={{...it, lineas: it.lineas.map((l: Linea) => ({...l, t: l.t - it.t0}))}} color={p.texto} />
          </Sequence>
        ))}
      </AbsoluteFill>
    );

  if (p.tipo === "broll")
    return (
      <AbsoluteFill>
        <BrollLleno src={p.src} dur={F(p.t1) - F(p.t0)} bn={p.bn} />
        {bl.map((b, i) => (
          <BloqueTexto key={i} b={b} color="#ffffff" sombra={p.bn ? undefined : SOMBRA_CAM} />
        ))}
      </AbsoluteFill>
    );
  return null;
};

const BrollLleno: React.FC<{src: string; dur: number; bn?: boolean}> = ({src, dur, bn}) => {
  const f = useCurrentFrame();
  const s = 1 + 0.06 * cl(f / dur);
  if (bn)
    return (
      <AbsoluteFill style={{transform: `scale(${s})`, filter: "grayscale(1) contrast(1.25) brightness(0.9)"}}>
        <Medio src={src} w={1080} h={1920} />
        <AbsoluteFill style={{background: "linear-gradient(180deg, rgba(0,0,0,0.55) 10%, rgba(0,0,0,0.35) 30%, rgba(0,0,0,0) 45%)"}} />
      </AbsoluteFill>
    );
  return (
    <AbsoluteFill style={{transform: `scale(${s})`}}>
      <Medio src={src} w={1080} h={1920} />
      <AbsoluteFill style={{background: "linear-gradient(180deg, rgba(0,0,0,0.05) 35%, rgba(0,0,0,0.62) 55%, rgba(0,0,0,0.62) 66%, rgba(0,0,0,0.25) 85%)"}} />
    </AbsoluteFill>
  );
};

// lista (Nico): número gigante a la izquierda, frase al lado, tarjeta abajo. El número entra por opacidad en ~10 cuadros.
const ItemLista: React.FC<{it: any; color: string}> = ({it, color}) => {
  const f = useCurrentFrame();
  const num = {txt: it.num, t: 0, peso: "semi", px: 270, track: -0.04};
  const ys = bases(it.lineas, "titulo").map((y) => y + 10);
  const opN = outCubic(f / 10);
  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute", top: 520 - BASE * 270, left: 100, fontFamily: FAM.semi, fontSize: 270, lineHeight: 1,
          letterSpacing: "-0.04em", color, opacity: opN,
        }}
      >
        {num.txt}
      </div>
      {it.lineas.map((l: Linea, i: number) => (
        <Texto key={i} l={l} y={ys[i]} x={345} align="left" color={color} />
      ))}
      <Tarjeta c={{...it, t0: 0, t1: it.t1 - it.t0}} w={820} h={600} y={600} radio={30} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- destello (luz cálida de 4 o 6 cuadros en el corte)
const PERFIL: Record<number, number[]> = {4: [0.55, 1, 0.8, 0.3], 6: [0.3, 0.7, 1, 0.95, 0.6, 0.25]};
const Destello: React.FC = () => {
  const f = useCurrentFrame();
  for (const [k, d] of (datos.destellos as any[]).entries()) {
    const c = F(d.t);
    const i = f - (c - d.cuadros / 2);
    if (i < 0 || i >= d.cuadros) continue;
    const a = PERFIL[d.cuadros][i];
    const x = 30 + ((k * 37) % 50), y = 25 + ((k * 53) % 45);
    return (
      <>
        <AbsoluteFill
          style={{
            opacity: 0.92 * a,
            background: `radial-gradient(ellipse 85% 70% at ${x}% ${y}%, #fffbe6 0%, #fde98a 35%, #fbd865 60%, #f0a445 85%, #c9662a 100%)`,
          }}
        />
        <AbsoluteFill style={{mixBlendMode: "screen", opacity: a}}>
          <AbsoluteFill style={{background: `linear-gradient(${110 + k * 23}deg, rgba(255,240,200,0) 25%, rgba(255,246,215,0.95) 48%, rgba(255,240,200,0) 70%)`}} />
          <AbsoluteFill style={{background: `radial-gradient(circle at ${100 - x}% ${90 - y}%, rgba(255,250,230,0.9) 0%, rgba(255,220,140,0) 30%)`}} />
        </AbsoluteFill>
      </>
    );
  }
  return null;
};

// ---------------------------------------------------------------- composición
export const Casaubon: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: "#000"}}>
    {(datos.pantallas as any[]).map((p, i) => (
      <Sequence key={i} from={F(p.t0)} durationInFrames={F(p.t1) - F(p.t0)}>
        <Pantalla p={p} />
      </Sequence>
    ))}
    <CtaFija />
    <Destello />
  </AbsoluteFill>
);
