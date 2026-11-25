// Compartidos v2 · Láminas de vidrio (C7): la escena separada en capas (de atrás hacia adelante) sobre láminas de vidrio
// en translateZ dentro de un contenedor girado (22° en Y, 6° en X), cada una con su rótulo mono "CAPA 0X · NOMBRE".
// Abiertas derivan con paralaje (cada capa con su factor); al cerrarse (10 cuadros) giro, separación y marco vuelven a
// cero y la lámina crece hasta ser el cuadro entero: queda la escena plana, sin salto.
// Cada capa recibe el contenido en coordenadas de PANTALLA (1080x1920): lo que se ve cerrada es exactamente eso.
// Todo por cuadro (f con decimales): va dentro de <Desenfoque> (marcá [cierra[0], cierra[1] + 1] como rápido).
// Uso (T1 E01, reloj global; arranca abriéndose antes del cuadro 0 para que el 0 ya esté en acción):
//   <Laminas f={g} abre={[-8, 10]} cierra={[30, 39]} capas={[
//     {rotulo: "SET", contenido: <CapaSet .../>, paralaje: 1},
//     {rotulo: "PERSONA", contenido: <CapaCris .../>, paralaje: 1.2},
//     {rotulo: "ÍCONOS", contenido: <Iconos .../>, paralaje: 1.6, vidrio: 0.5},
//     {rotulo: "TEXTO", contenido: <Subtitulo .../>, paralaje: 1.35, vidrio: 0.5}]} />
//   laminasAbiertas(f, abre, cierra) = 0-1 (para sincronizar otra cosa con la apertura).
import React from "react";
import {AbsoluteFill, Easing} from "remotion";
import {MONO} from "../../comunes/fuentes";

const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const CIERRE = Easing.bezier(0.6, 0, 0.25, 1);
const cl = (x: number) => Math.min(1, Math.max(0, x));
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;

export type Capa = {
  rotulo: string;
  contenido: React.ReactNode;
  /** cuánto deriva respecto del set (1 = igual) */
  paralaje?: number;
  /** tinte del vidrio de la lámina 0-1 (1 = #19103E al 35 % en los bordes); la de atrás suele ir en 0 */
  vidrio?: number;
};
export type Marco = {x: number; y: number; w: number; h: number; radio?: number};

/** 0 = cerradas (escena plana), 1 = abiertas */
export const laminasAbiertas = (f: number, abre?: [number, number], cierra?: [number, number]) => {
  let u = abre ? OUT(cl((f - abre[0]) / (abre[1] - abre[0]))) : 1;
  if (cierra) u *= 1 - CIERRE(cl((f - cierra[0]) / (cierra[1] - cierra[0])));
  return u;
};

const PARTIC = Array.from({length: 34}, (_, i) => ({x: (i * 397 + 53) % 1080, y: (i * 691 + 211) % 1920, r: 1.5 + (i % 4) * 0.9, v: 4 + (i % 5) * 2.5, m: i % 3 === 0}));

/** fondo negro violeta con retícula de puntos y partículas que suben (lo que se ve alrededor de las láminas) */
export const FondoLaminas: React.FC<{f: number}> = ({f}) => (
  <AbsoluteFill style={{background: "radial-gradient(ellipse 80% 45% at 50% 40%, rgba(110,66,235,0.42), rgba(0,0,0,0) 70%), radial-gradient(ellipse 50% 30% at 88% 78%, rgba(210,60,190,0.22), rgba(0,0,0,0) 70%), linear-gradient(180deg, #170C38 0%, #0E0722 55%, #06030D 100%)"}}>
    <div style={{position: "absolute", left: -30, top: -60, width: 1140, height: 2100, backgroundImage: "radial-gradient(circle, rgba(205,185,255,0.22) 1.5px, rgba(0,0,0,0) 2.2px)", backgroundSize: "34px 34px", transform: `translateY(${-(f % 200) * 0.17}px)`, WebkitMaskImage: "radial-gradient(ellipse 70% 55% at 50% 42%, #000 20%, rgba(0,0,0,0) 85%)"}} />
    {PARTIC.map((p, i) => {
      const y = ((p.y - f * p.v) % 1920 + 1920) % 1920;
      return <div key={i} style={{position: "absolute", left: p.x + Math.sin(f / 17 + i) * 10, top: y, width: p.r * 2, height: p.r * 2, borderRadius: "50%", background: p.m ? "#F08BE6" : "#C9B4FF", opacity: 0.35 + 0.3 * Math.sin(f / 7 + i * 1.7), boxShadow: `0 0 ${p.r * 6}px ${p.m ? "#D04FC4" : "#7C4DFF"}`}} />;
    })}
  </AbsoluteFill>
);

export type LaminasProps = {
  f: number;
  capas: Capa[];
  /** lámina abierta, en px de pantalla */
  marco?: Marco;
  abre?: [number, number];
  cierra?: [number, number];
  giro?: {y: number; x: number};
  /** px en Z entre láminas */
  separacion?: number;
  /** el contenido se achica a esto dentro de la lámina abierta, alrededor de `centro` */
  escalaAbierta?: number;
  centro?: {x: number; y: number};
  perspectiva?: number;
  /** cuánto derivan las láminas abiertas (px) */
  deriva?: number;
  fondo?: React.ReactNode;
  /** el cuadro crece al cerrarse y asienta (como el 02 de Tiago): pico al cerrar, asienta en `dur` cuadros */
  pasada?: {pico: number; asienta: number; dur?: number};
};

export const Laminas: React.FC<LaminasProps> = ({f, capas, marco = {x: 65, y: 300, w: 950, h: 940, radio: 36}, abre, cierra, giro = {y: 22, x: 6}, separacion = 150, escalaAbierta = 0.9, centro, perspectiva = 2300, deriva = 1, fondo, pasada}) => {
  const u = laminasAbiertas(f, abre, cierra);
  const cx = centro?.x ?? marco.x + marco.w / 2;
  const cy = centro?.y ?? marco.y + marco.h / 2;
  let k = lerp(1, escalaAbierta, u);
  if (pasada && cierra) {
    const a = cl((f - cierra[0]) / (cierra[1] - cierra[0]));
    const b = cl((f - cierra[1]) / (pasada.dur ?? 6));
    k *= f < cierra[1] ? lerp(1, pasada.pico, CIERRE(a)) : lerp(pasada.pico, pasada.asienta, OUT(b));
  }
  // cerradas del todo: la escena plana, sin 3D
  if (u <= 0.0005) {
    return (
      <AbsoluteFill>
        {capas.map((c, i) => (
          <AbsoluteFill key={i} style={{transform: `scale(${k})`, transformOrigin: `${cx}px ${cy}px`}}>
            {c.contenido}
          </AbsoluteFill>
        ))}
      </AbsoluteFill>
    );
  }
  const r = {x: lerp(0, marco.x, u), y: lerp(0, marco.y, u), w: lerp(1080, marco.w, u), h: lerp(1920, marco.h, u), radio: (marco.radio ?? 36) * u};
  const n = capas.length;
  const ry = giro.y * u + Math.sin(f / 23) * 2.2 * u * deriva;
  const rxg = giro.x * u + Math.cos(f / 29) * 1.2 * u * deriva;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{opacity: Math.min(1, u * 1.6)}}>{fondo ?? <FondoLaminas f={f} />}</AbsoluteFill>
      <AbsoluteFill style={{perspective: perspectiva, perspectiveOrigin: `${cx}px ${cy}px`}}>
        <AbsoluteFill style={{transformStyle: "preserve-3d", transformOrigin: `${cx}px ${cy}px`, transform: `rotateX(${rxg}deg) rotateY(${-ry}deg)`}}>
          {capas.map((c, i) => {
            const p = c.paralaje ?? 1;
            const z = (i - (n - 1) / 2) * separacion * u;
            const dx = Math.sin(f / 19 + i * 0.7) * 9 * p * u * deriva;
            const dy = Math.cos(f / 23 + i * 0.5) * 7 * p * u * deriva;
            const vd = c.vidrio ?? (i === 0 ? 0 : 0.6);
            const borde = 0.85 * u;
            return (
              <div key={i} style={{position: "absolute", left: r.x, top: r.y, width: r.w, height: r.h, transform: `translate3d(${dx}px, ${dy}px, ${z}px)`, transformStyle: "preserve-3d"}}>
                {/* la lámina: vidrio oscuro + contenido recortado */}
                <div style={{position: "absolute", inset: 0, borderRadius: r.radio, overflow: "hidden", background: vd > 0 ? `radial-gradient(ellipse 75% 70% at 50% 45%, rgba(25,16,62,${0.08 * vd * u}), rgba(25,16,62,${0.35 * vd * u}) 100%)` : undefined}}>
                  <div style={{position: "absolute", left: -r.x - dx * 0, top: -r.y, width: 1080, height: 1920, transform: `scale(${k})`, transformOrigin: `${cx}px ${cy}px`}}>{c.contenido}</div>
                  {/* brillo especular que cruza en diagonal */}
                  <div style={{position: "absolute", inset: 0, opacity: u * (vd > 0 ? 1 : 0.5), background: `linear-gradient(115deg, rgba(255,255,255,0) ${18 + ((f * 1.3 + i * 22) % 120) - 40}%, rgba(255,255,255,0.10) ${24 + ((f * 1.3 + i * 22) % 120) - 40}%, rgba(255,255,255,0) ${32 + ((f * 1.3 + i * 22) % 120) - 40}%)`}} />
                </div>
                {/* borde lila de 2 px con brillo y bisel */}
                <div style={{position: "absolute", inset: 0, borderRadius: r.radio, border: `2px solid rgba(200,178,255,${borde})`, boxShadow: `0 0 18px rgba(150,110,255,${0.55 * u}), inset 0 0 22px rgba(150,110,255,${0.22 * u}), inset 0 2px 0 rgba(255,255,255,${0.35 * u})`}} />
                {/* rótulo mono */}
                <div style={{position: "absolute", left: 22, top: 18, opacity: interpolate01(u, 0.55, 1), display: "flex", alignItems: "center", gap: 10, fontFamily: MONO, fontWeight: 700, fontSize: 20, letterSpacing: "0.22em", color: "rgba(226,214,255,0.95)", textShadow: "0 0 10px rgba(150,110,255,0.8)", whiteSpace: "nowrap"}}>
                  <span style={{width: 9, height: 9, borderRadius: 5, background: i === n - 1 ? "#F08BE6" : "#B79CFF", boxShadow: "0 0 10px #9B7BFF"}} />
                  {`CAPA 0${i + 1} · ${c.rotulo}`}
                </div>
              </div>
            );
          })}
        </AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const interpolate01 = (u: number, a: number, b: number) => cl((u - a) / (b - a));
