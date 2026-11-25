// Comunes v2 · Ícono de vidrio violeta (cuadrado redondeado con brillo arriba, borde claro y halo) con un glifo
// blanco plano y nítido en SVG (trazos tipo Lucide, ISC). `icono` = el PNG duotono de la v2 (se empasta; solo técnica v2).
// <IconoEnPalabra> lo hace entrar en su palabra: escala 0,35 -> 1 con giro y subida en 5 cuadros, desenfoque 8 -> 0,
// flota, se abre en arco hacia su lado y sale (achica + desenfoque) en 4 cuadros desde `sale`.
// Uso: <Vidrio lado={240} glifo="maletin" />
//      <IconoEnPalabra f={f} entra={62} sale={106} x={190} y={540} lado={225} gy={20} glifo="maletin" texto="SERVICIOS" i={0} />
// Glifos: maletin, diana, foco, crecimiento, trofeo, usuarios, cohete, check, reloj, dinero, chat, mundo.
import React from "react";
import {Easing, Img, interpolate, staticFile} from "remotion";
import {C, OUT} from "./base";
import "./fuentes";


export const GLIFOS: Record<string, React.ReactNode> = {
  maletin: [<rect key="a" x="2" y="7" width="20" height="14" rx="2" />, <path key="b" d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16" />],
  diana: [<circle key="a" cx="12" cy="12" r="10" />, <circle key="b" cx="12" cy="12" r="6" />, <circle key="c" cx="12" cy="12" r="2" />],
  foco: [<path key="a" d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5" />, <path key="b" d="M9 18h6" />, <path key="c" d="M10 22h4" />],
  crecimiento: [<polyline key="a" points="22 7 13.5 15.5 8.5 10.5 2 17" />, <polyline key="b" points="16 7 22 7 22 13" />],
  trofeo: [
    <path key="a" d="M6 9H4.5a2.5 2.5 0 0 1 0-5H6" />, <path key="b" d="M18 9h1.5a2.5 2.5 0 0 0 0-5H18" />, <path key="c" d="M4 22h16" />,
    <path key="d" d="M10 14.66V17c0 .55-.47.98-.97 1.21C7.85 18.75 7 20.24 7 22" />, <path key="e" d="M14 14.66V17c0 .55.47.98.97 1.21C16.15 18.75 17 20.24 17 22" />,
    <path key="f" d="M18 2H6v7a6 6 0 0 0 12 0V2Z" />,
  ],
  usuarios: [<path key="a" d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" />, <circle key="b" cx="9" cy="7" r="4" />, <path key="c" d="M22 21v-2a4 4 0 0 0-3-3.87" />, <path key="d" d="M16 3.13a4 4 0 0 1 0 7.75" />],
  cohete: [
    <path key="a" d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z" />,
    <path key="b" d="m12 15-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z" />,
    <path key="c" d="M9 12H4s.55-3.03 2-4c1.62-1.08 5 0 5 0" />, <path key="d" d="M12 15v5s3.03-.55 4-2c1.08-1.62 0-5 0-5" />,
  ],
  check: [<path key="a" d="M20 6 9 17l-5-5" />],
  reloj: [<circle key="a" cx="12" cy="12" r="10" />, <polyline key="b" points="12 6 12 12 16 14" />],
  dinero: [<line key="a" x1="12" x2="12" y1="2" y2="22" />, <path key="b" d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" />],
  chat: [<path key="a" d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z" />],
  mundo: [<circle key="a" cx="12" cy="12" r="10" />, <path key="b" d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20" />, <path key="c" d="M2 12h20" />],
};

/** glifo blanco plano en SVG; trazo 2 en 24 (a 240 px de vidrio queda de ~11 px) */
export const Glifo: React.FC<{nombre: string; lado: number; trazo?: number; color?: string}> = ({nombre, lado, trazo = 2.1, color = "#FFFFFF"}) => (
  <svg width={lado} height={lado} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={trazo} strokeLinecap="round" strokeLinejoin="round" style={{display: "block", overflow: "visible"}}>
    {GLIFOS[nombre] ?? GLIFOS.check}
  </svg>
);

export const Vidrio: React.FC<{lado: number; glifo?: string; icono?: string}> = ({lado, glifo, icono}) => (
  <div style={{width: lado, height: lado, borderRadius: lado * 0.27, position: "relative", background: "linear-gradient(145deg, #C3A8FF 0%, #8457F5 42%, #4B22B5 100%)", boxShadow: `inset 0 ${lado * 0.02}px 0 rgba(255,255,255,0.6), inset 0 -${lado * 0.05}px ${lado * 0.1}px rgba(25,0,70,0.55), inset 0 0 0 2px rgba(225,210,255,0.35), 0 0 ${lado * 0.35}px rgba(140,92,255,0.6), 0 ${lado * 0.14}px ${lado * 0.22}px rgba(0,0,0,0.55)`}}>
    <div style={{position: "absolute", left: "8%", top: "6%", width: "60%", height: "38%", borderRadius: "50%", background: "radial-gradient(ellipse at 40% 35%, rgba(255,255,255,0.55), rgba(255,255,255,0) 70%)"}} />
    {glifo ? (
      <div style={{position: "absolute", left: "23%", top: "23%", filter: `drop-shadow(0 ${lado * 0.012}px ${lado * 0.02}px rgba(35,5,95,0.55))`}}>
        <Glifo nombre={glifo} lado={lado * 0.54} />
      </div>
    ) : icono ? (
      <Img src={staticFile(`v2/iconos/${icono}.png`)} style={{position: "absolute", left: "17%", top: "15%", width: "66%", height: "66%", objectFit: "contain", filter: "drop-shadow(0 4px 8px rgba(30,0,80,0.5))"}} />
    ) : null}
  </div>
);

export type IconoEnPalabraProps = {f: number; entra: number; sale: number; x: number; y: number; lado: number; gy?: number; glifo?: string; icono?: string; texto?: string; i?: number};

export const IconoEnPalabra: React.FC<IconoEnPalabraProps> = ({f, entra, sale, x, y, lado, gy = 0, glifo, icono, texto, i = 0}) => {
  if (f < entra || f >= sale + 4) return null;
  const u = interpolate(f, [entra, entra + 5], [0, 1], {...C, easing: OUT});
  const s = interpolate(f, [sale, sale + 4], [1, 0], {...C, easing: Easing.in(Easing.cubic)});
  const flota = Math.sin((f - entra) / 9 + i * 2) * 8;
  const arco = (f - entra) * 0.6 * (x < 540 ? -1 : 1);
  return (
    <div style={{position: "absolute", left: x + arco, top: y + (1 - u) * 60 + flota, transform: `translate(-50%,-50%) perspective(900px) rotateY(${gy + Math.sin(f / 11 + i) * 5}deg) rotateX(6deg) scale(${(0.35 + 0.65 * u) * (0.6 + 0.4 * s)}) rotate(${(1 - u) * -16 + Math.sin(f / 14 + i) * 3}deg)`, opacity: Math.min(u * 2, 1) * s, filter: `blur(${(1 - u) * 8 + (1 - s) * 8}px)`, display: "flex", flexDirection: "column", alignItems: "center", gap: 18}}>
      <Vidrio lado={lado} glifo={glifo} icono={icono} />
      {texto ? <div style={{fontFamily: "Poppins", fontWeight: 700, fontSize: 30, letterSpacing: "0.2em", color: "#fff", textShadow: "0 2px 12px rgba(0,0,0,0.8)"}}>{texto}</div> : null}
    </div>
  );
};
