// Compartidos v2 · PlacaFinal (C9, hecha en T5): la placa final de Tiago (02 40,93-42,16; 08 30,13-31,7; 10 27,03):
// su propia imagen desenfocada y teñida de violeta oscuro, el logo que viaja de arriba de la cabeza al centro, el lema y
// la flecha. El boom grave va en el .tramo.json (impacto_grave en `entra`, -6 dB).
//   - la `escena` (el plano con todo: Persona, píldora, etc.) se desenfoca 0 -> 24 px, se oscurece y se tiñe
//     #120A22 -> #24124A en 6 cuadros, con viñeta y halo violeta detrás del logo. Nunca negro: brillo medio ~0,1.
//   - el logo (LogoAgencia) viaja de `logoDesde` a `logoA` en 8 cuadros (sale de donde estaba arriba de la cabeza) y
//     queda con un brillo lento que lo cruza cada 30 cuadros.
//   - lema en `lemaEn` (entra + 6): 2 renglones, Poppins 700 de 40 px, el 2.º en lavanda; rótulo + flecha que late en
//     `rotuloEn` (entra + 9), fundido de 2 cuadros + sube 10 px.
// La escena va ADENTRO (se desenfoca acá); el logo de antes de `entra` lo dibuja el tramo (con las mismas props que
// `logo`), desde `entra` lo dibuja la placa. Todo por cuadro. Antes de `entra` devuelve la escena tal cual.
// Uso (T5, reloj global):
//   import {PlacaFinal} from "../compartidos/PlacaFinal";
//   <PlacaFinal f={g} entra={1182} escena={<>{plano}{pildora}</>} logo={{entra: 1131, brillo: 1149}} />
import React from "react";
import {AbsoluteFill, interpolate} from "remotion";
import {C, INOUT, MONO, OUT, ss} from "../../comunes";
import {LOGO_POS, LogoAgencia, LogoAgenciaProps, PROPORCION} from "./LogoAgencia";

type Pos = {x: number; y: number; ancho: number};

export type PlacaFinalProps = {
  f: number;
  entra: number;
  escena: React.ReactNode;
  /** props del logo de antes (entra, brillo, giroDesde, bajada...) para que empalme sin salto */
  logo?: Partial<LogoAgenciaProps>;
  logoDesde?: Pos;
  logoA?: Pos;
  lema?: [string, string];
  rotulo?: string;
  lemaEn?: number;
  rotuloEn?: number;
  /** desenfoque final en px */
  desenfoque?: number;
};

const Flecha: React.FC<{tam: number}> = ({tam}) => (
  <svg width={tam * 0.7} height={tam} viewBox="0 0 28 40" style={{display: "block", overflow: "visible"}}>
    <path d="M14 3 L14 34 M4 25 L14 36 L24 25" fill="none" stroke="#D9C9FF" strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export const PlacaFinal: React.FC<PlacaFinalProps> = ({
  f, entra, escena, logo = {}, logoDesde = LOGO_POS, logoA = {x: 540, y: 790, ancho: 700},
  lema = ["TÚ A TUS CLIENTES.", "NOSOTROS A TUS ANUNCIOS."], rotulo = "Agenda tu asesoría gratuita", lemaEn, rotuloEn, desenfoque = 24,
}) => {
  if (f < entra) return <>{escena}</>;
  const u = interpolate(f, [entra, entra + 6], [0, 1], {...C, easing: OUT});
  const v = INOUT(Math.min(1, Math.max(0, (f - entra) / 8)));
  const pos = {x: logoDesde.x + (logoA.x - logoDesde.x) * v, y: logoDesde.y + (logoA.y - logoDesde.y) * v, ancho: logoDesde.ancho + (logoA.ancho - logoDesde.ancho) * v};
  const le = lemaEn ?? entra + 6;
  const re = rotuloEn ?? entra + 9;
  const ul = interpolate(f, [le, le + 2], [0, 1], {...C, easing: OUT});
  const ur = interpolate(f, [re, re + 2], [0, 1], {...C, easing: OUT});
  // flecha que late (baja 8 px cada 12 cuadros)
  const kf = Math.max(0, f - re) % 12;
  const dy = kf < 3 ? 8 * ss(kf / 3) : kf < 7 ? 8 * (1 - ss((kf - 3) / 4)) : 0;
  const halo = 0.55 + 0.1 * Math.sin((f - entra) / 7);
  return (
    <AbsoluteFill style={{background: "#120A22", overflow: "hidden"}}>
      {/* la escena desenfocada, oscurecida y algo agrandada (los bordes del desenfoque no se ven) */}
      <AbsoluteFill style={{transform: `scale(${1 + 0.07 * u})`, transformOrigin: "540px 840px", filter: `blur(${desenfoque * u}px) brightness(${1 - 0.42 * u}) saturate(${1 - 0.45 * u})`}}>
        {escena}
      </AbsoluteFill>
      {/* teñido #120A22 -> #24124A */}
      <AbsoluteFill style={{background: "linear-gradient(180deg, #120A22 0%, #1B0E36 45%, #24124A 100%)", opacity: 0.62 * u}} />
      <AbsoluteFill style={{background: "#6A3FE0", mixBlendMode: "color", opacity: 0.55 * u}} />
      {/* halo violeta detrás del logo y viñeta */}
      <AbsoluteFill style={{background: `radial-gradient(ellipse 58% 26% at 50% ${(logoA.y / 1920) * 100}%, rgba(125,84,250,${halo * u}), rgba(125,84,250,0) 72%)`, mixBlendMode: "screen"}} />
      <AbsoluteFill style={{background: `radial-gradient(ellipse 78% 62% at 50% 46%, rgba(0,0,0,0) 45%, rgba(8,3,20,${0.6 * u}) 100%)`}} />
      <LogoAgencia f={f} entra={entra - 100} giroDesde={0} {...logo} sale={undefined} x={pos.x} y={pos.y} ancho={pos.ancho} brillo={entra + 8} brilloDur={16} brilloCada={30} />
      <div style={{position: "absolute", left: 140, width: 800, top: logoA.y + logoA.ancho * PROPORCION * 0.5 + 50, textAlign: "center", opacity: ul, transform: `translateY(${(1 - ul) * 10}px)`, fontFamily: "Poppins", fontWeight: 700, fontSize: 40, lineHeight: "52px", letterSpacing: "0.01em", textShadow: "0 2px 14px rgba(0,0,0,0.6)"}}>
        <div style={{color: "#FFFFFF"}}>{lema[0]}</div>
        <div style={{color: "#B9A0FF", textShadow: "0 0 18px rgba(125,84,250,0.6), 0 2px 14px rgba(0,0,0,0.6)"}}>{lema[1]}</div>
      </div>
      <div style={{position: "absolute", left: 140, width: 800, top: logoA.y + logoA.ancho * PROPORCION * 0.5 + 182, display: "flex", flexDirection: "column", alignItems: "center", gap: 14, opacity: ur, transform: `translateY(${(1 - ur) * 10}px)`}}>
        <div style={{fontFamily: MONO, fontWeight: 500, fontSize: 32, letterSpacing: "0.05em", color: "rgba(226,214,255,0.92)", textShadow: "0 2px 12px rgba(0,0,0,0.6)"}}>{rotulo}</div>
        <div style={{transform: `translateY(${dy}px)`, filter: "drop-shadow(0 0 10px rgba(160,120,255,0.8))"}}>
          <Flecha tam={54} />
        </div>
      </div>
    </AbsoluteFill>
  );
};
