// Comunes v2 · Tarjeta 3D (CSS 3D): la imagen entera se achica a tarjeta con borde violeta, gira 360° mostrando un
// dorso y vuelve a pantalla completa. Detrás: fondo violeta con partículas y un rótulo mono; abajo, charco de luz.
// Tiempos (cuadros, mismo reloj que f): achica (entra en 7 c.), gira -> giraFin (360°), vuelve -> vuelveFin.
// pausa [a, b] opcional: el giro se frena con el dorso de frente entre a y b (deriva 172° -> 188°) para leerlo.
// Cambio de plano oculto: usá dorsoAlFrente(f, t) para cambiar lo que muestra el frente cuando el dorso da a cámara.
// Uso: <Tarjeta3D f={f} t={{achica: 31, gira: 39, giraFin: 52, vuelve: 55, vuelveFin: 62}} rotulo="MÁS DE 50 · NEGOCIOS"
//        frente={(x) => (x < mitadGiro(t) ? <PlanoAbierto .../> : <PlanoCompleto .../>)} dorso={(x) => <Dorso f={x} />} />
import React from "react";
import {AbsoluteFill, interpolate} from "remotion";
import {C, INOUT, OUT} from "./base";
import {MONO} from "./fuentes";

export type TiemposTarjeta = {achica: number; gira: number; giraFin: number; vuelve: number; vuelveFin: number; pausa?: [number, number]};

/** ángulo del giro en grados (0 -> 360) */
export const angulo = (f: number, t: TiemposTarjeta) => {
  if (!t.pausa) return interpolate(f, [t.gira, t.giraFin], [0, 360], {...C, easing: INOUT});
  const [a, b] = t.pausa;
  if (f < a) return interpolate(f, [t.gira, a], [0, 172], {...C, easing: OUT});
  if (f < b) return interpolate(f, [a, b], [172, 188], C);
  return interpolate(f, [b, t.giraFin], [188, 360], {...C, easing: INOUT});
};
/** el cuadro en que el dorso está de frente (ahí se puede cambiar el plano del frente sin que se vea) */
export const mitadGiro = (t: TiemposTarjeta) => (t.pausa ? (t.pausa[0] + t.pausa[1]) / 2 : (t.gira + t.giraFin) / 2);

const PUNTOS = Array.from({length: 70}, (_, i) => {
  const r = (n: number) => ((Math.sin(i * 127.1 + n * 311.7) * 43758.5453) % 1 + 1) % 1;
  return {x: r(1) * 1080, y: r(2) * 1920, s: 1.5 + r(3) * 3, o: 0.25 + r(4) * 0.6, v: 0.3 + r(5)};
});
/** fondo detrás de la tarjeta: violeta oscuro, partículas que suben y rótulo */
export const FondoTarjeta: React.FC<{f: number; a: number; rotulo?: string; rotuloFuente?: "mono" | "poppins"}> = ({f, a, rotulo, rotuloFuente = "mono"}) => (
  <AbsoluteFill style={{opacity: Math.min(1, a * 1.6), background: "radial-gradient(ellipse at 50% 55%, #2a1458 0%, #12082b 50%, #05030c 100%)"}}>
    {PUNTOS.map((p, i) => (
      <div key={i} style={{position: "absolute", left: p.x, top: (p.y - f * p.v * 1.5 + 1920) % 1920, width: p.s, height: p.s, borderRadius: "50%", background: "#d9c8ff", opacity: p.o}} />
    ))}
    {rotulo ? (
      <div style={{position: "absolute", top: 205, width: 1080, textAlign: "center", ...(rotuloFuente === "mono" ? {fontFamily: MONO, fontWeight: 500, fontSize: 26} : {fontFamily: "Poppins", fontWeight: 600, fontSize: 24}), letterSpacing: "0.4em", color: "rgba(214,202,240,0.8)"}}>{rotulo}</div>
    ) : null}
  </AbsoluteFill>
);

export type Tarjeta3DProps = {
  f: number;
  t: TiemposTarjeta;
  frente: (f: number) => React.ReactNode;
  dorso?: (f: number) => React.ReactNode;
  rotulo?: string;
  rotuloFuente?: "mono" | "poppins";
  /** cuánto se achica (0,34 = queda al 66 %) */
  achique?: number;
};

/** cuánto está achicada la tarjeta (0 = pantalla completa, 1 = tarjeta): sirve para mover subtítulos u otras capas */
export const cuantoAchica = (f: number, t: TiemposTarjeta) =>
  interpolate(f, [t.achica, t.achica + 7], [0, 1], {...C, easing: OUT}) * (1 - interpolate(f, [t.vuelve, t.vuelveFin], [0, 1], {...C, easing: INOUT}));

export const Tarjeta3D: React.FC<Tarjeta3DProps> = ({f, t, frente, dorso, rotulo, rotuloFuente = "mono", achique = 0.34}) => {
  const ach = cuantoAchica(f, t);
  const k = 1 - achique * ach;
  const ang = angulo(f, t);
  const inclina = (1 - interpolate(f, [t.achica, t.achica + 7], [0, 1], C)) * 8 * (f >= t.achica ? 1 : 0) + Math.sin((ang * Math.PI) / 180) * 4;
  const r = 70 * ach;
  const plano = ach > 0.001;
  const caras: React.CSSProperties = {position: "absolute", inset: 0, borderRadius: r, backfaceVisibility: "hidden", WebkitBackfaceVisibility: "hidden"};
  const borde = `0 0 0 ${3 / k}px rgba(176,140,255,${0.9 * ach}), 0 0 ${60 * ach}px rgba(140,92,255,${0.55 * ach})`;
  return (
    <AbsoluteFill style={{perspective: 1500, perspectiveOrigin: "540px 900px"}}>
      {plano ? <FondoTarjeta f={f} a={ach} rotulo={rotulo} rotuloFuente={rotuloFuente} /> : null}
      {plano ? (
        <div style={{position: "absolute", left: 540 - 300 * ach, width: 600 * ach, top: 1585, height: 90, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(150,100,255,0.75), rgba(90,40,200,0.25) 45%, rgba(0,0,0,0) 70%)", filter: "blur(14px)", transform: `scaleX(${0.55 + 0.45 * Math.abs(Math.cos((ang * Math.PI) / 180))})`}} />
      ) : null}
      <div style={{position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `translateY(${-40 * ach}px) scale(${k}) rotateY(${ang + inclina}deg) rotateX(${2 * ach}deg)`}}>
        {plano
          ? Array.from({length: 7}, (_, i) => (
              <div key={i} style={{position: "absolute", inset: 0, borderRadius: r, background: i === 0 || i === 6 ? "#2a1460" : "#4a2a9a", transform: `translateZ(${-(i + 1) * 4}px)`, boxShadow: `0 0 0 2px rgba(150,110,255,0.6)`}} />
            ))
          : null}
        <div style={{...caras, overflow: "hidden", boxShadow: borde}}>{frente(f)}</div>
        {plano && dorso ? (
          <div style={{...caras, transform: "translateZ(-32px) rotateY(180deg)", background: "radial-gradient(ellipse at 50% 35%, #3c1f86 0%, #1c0d45 60%, #0d0624 100%)", boxShadow: borde, overflow: "hidden"}}>{dorso(f)}</div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
