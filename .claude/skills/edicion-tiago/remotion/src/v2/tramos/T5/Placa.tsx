// T5 · variante de compartidos/PlacaFinal (vuelta 3, fluidez): misma placa de Tiago (02 40,93-42,16; 08 30,13-31,7),
// con 3 cambios (PlacaFinal queda igual para quien la use):
//   - más oscura y menos violeta, como la de Tiago (brillo medio ~0,08-0,1; nunca < 0,05)
//   - la escena pasa a placa en 8 cuadros con curva que arranca y termina a ~40 % de la velocidad pico (regla 1 de FLUIDEZ)
//   - lema y rótulo en 6 cuadros con subida de 26 px y escala 0,96 -> 1
//   - vuelta 5 (crítica 48, arreglo 10): con `logo={false}` no dibuja su logo; T5 trae el de arriba de la cabeza (vuelve en
//     1131) viajando al centro en 8 cuadros, fuera del desenfoque de la placa. Sin la prop, el logo entra en el centro
//     como antes (entra + 4, 6 cuadros, subiendo 50 px).
import React from "react";
import {AbsoluteFill, interpolate} from "remotion";
import {C, INOUT, MONO, OUT, ss} from "../../comunes";
import {LogoAgencia, PROPORCION} from "../compartidos/LogoAgencia";

type Pos = {x: number; y: number; ancho: number};
const FL = (t: number) => {
  const u = Math.min(1, Math.max(0, t));
  return 0.6 * u + 0.4 * INOUT(u);
};

const Flecha: React.FC<{tam: number}> = ({tam}) => (
  <svg width={tam * 0.7} height={tam} viewBox="0 0 28 40" style={{display: "block", overflow: "visible"}}>
    <path d="M14 3 L14 34 M4 25 L14 36 L24 25" fill="none" stroke="#D9C9FF" strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

// máscara de abajo (vuelta 7): el borde de abajo corta lo que sube; a los costados y arriba deja pasar el brillo
const mascara = (v: number): React.CSSProperties => (v < 1 ? {clipPath: "inset(-40px -80px 0px -80px)", paddingBottom: 0} : {});
const sube = (v: number, alto: number): React.CSSProperties => ({opacity: Math.min(1, v * 3), transform: `translateY(${(1 - v) * alto}px)`, filter: v < 1 ? `blur(${(1 - v) * 6}px)` : undefined});

export const LOGO_PLACA: Pos = {x: 540, y: 790, ancho: 700};

export const PlacaT5: React.FC<{f: number; entra: number; escena: React.ReactNode; logoA?: Pos; logo?: boolean; lemaEn?: number; rotuloEn?: number; lema?: [string, string]; rotulo?: string; pulsoDesde?: number}> = ({
  f, entra, escena, logoA = LOGO_PLACA, logo = true, lemaEn, rotuloEn, pulsoDesde,
  lema = ["TÚ A TUS CLIENTES.", "NOSOTROS A TUS ANUNCIOS."], rotulo = "Agenda tu asesoría gratuita",
}) => {
  if (f < entra) return <>{escena}</>;
  const u = FL((f - entra) / 8);
  const le = lemaEn ?? entra + 6;
  const re = rotuloEn ?? entra + 9;
  const ul = interpolate(f, [le, le + 6], [0, 1], {...C, easing: OUT});
  const ur = interpolate(f, [re, re + 6], [0, 1], {...C, easing: OUT});
  // el logo entra 4 cuadros después (con el fondo ya a medio desenfocar: así no pasa sobre los ojos nítidos)
  const el = entra + 4;
  const ue = interpolate(f, [el, el + 6], [0, 1], {...C, easing: OUT});
  // vuelta 7 (crítica 48 v6, arreglo 4): rótulo y flecha entran con máscara de abajo en 5 cuadros (OUT), la flecha 1 después;
  // el salto de la flecha arranca cuando asienta (re + 6)
  const ur2 = interpolate(f, [re + 1, re + 6], [0, 1], {...C, easing: OUT});
  const kf = Math.max(0, f - re - 6) % 12;
  const dy = kf < 3 ? 8 * ss(kf / 3) : kf < 7 ? 8 * (1 - ss((kf - 3) / 4)) : 0;
  // vuelta 6 (arreglo 8): con `pulsoDesde`, el halo late suave con período de 24 cuadros: 0,8 en el aterrizaje del logo ->
  // 1 doce cuadros después -> vuelve (sobre 0,6; es continuo también antes, mientras la placa entra). Sin la prop, como antes.
  const halo = pulsoDesde === undefined ? 0.5 + 0.1 * Math.sin((f - entra) / 7) : 0.6 * (0.9 - 0.1 * Math.cos((2 * Math.PI * (f - pulsoDesde)) / 24));
  const ent = (v: number): React.CSSProperties => ({opacity: Math.min(1, v * 2), transform: `translateY(${(1 - v) * 26}px) scale(${0.96 + 0.04 * v})`, filter: v < 1 ? `blur(${(1 - v) * 5}px)` : undefined});
  return (
    <AbsoluteFill style={{background: "#0E0819", overflow: "hidden"}}>
      <AbsoluteFill style={{transform: `scale(${1 + 0.07 * u})`, transformOrigin: "540px 840px", filter: `blur(${24 * u}px) brightness(${1 - 0.6 * u}) saturate(${1 - 0.5 * u})`}}>
        {escena}
      </AbsoluteFill>
      <AbsoluteFill style={{background: "linear-gradient(180deg, #0E0819 0%, #150B29 45%, #1C0F3A 100%)", opacity: 0.66 * u}} />
      <AbsoluteFill style={{background: "#5B37C8", mixBlendMode: "color", opacity: 0.4 * u}} />
      <AbsoluteFill style={{background: `radial-gradient(ellipse 54% 22% at 50% ${(logoA.y / 1920) * 100}%, rgba(125,84,250,${halo * u}), rgba(125,84,250,0) 72%)`, mixBlendMode: "screen"}} />
      <AbsoluteFill style={{background: `radial-gradient(ellipse 78% 62% at 50% 46%, rgba(0,0,0,0) 40%, rgba(6,2,15,${0.7 * u}) 100%)`}} />
      {logo ? (
        <div style={{position: "absolute", inset: 0, transform: `translateY(${(1 - ue) * 50}px)`}}>
          <LogoAgencia f={f} entra={el} durEntra={6} giroDesde={-20} x={logoA.x} y={logoA.y} ancho={logoA.ancho} brillo={el + 8} brilloDur={16} brilloCada={30} />
        </div>
      ) : null}
      <div style={{position: "absolute", left: 140, width: 800, top: logoA.y + logoA.ancho * PROPORCION * 0.5 + 50, textAlign: "center", ...ent(ul), fontFamily: "Poppins", fontWeight: 700, fontSize: 40, lineHeight: "52px", letterSpacing: "0.01em", textShadow: "0 2px 14px rgba(0,0,0,0.6)"}}>
        <div style={{color: "#FFFFFF"}}>{lema[0]}</div>
        <div style={{color: "#B9A0FF", textShadow: "0 0 18px rgba(125,84,250,0.6), 0 2px 14px rgba(0,0,0,0.6)"}}>{lema[1]}</div>
      </div>
      <div style={{position: "absolute", left: 140, width: 800, top: logoA.y + logoA.ancho * PROPORCION * 0.5 + 182, display: "flex", flexDirection: "column", alignItems: "center", gap: 14}}>
        <div style={mascara(ur)}>
          <div style={{...sube(ur, 46), fontFamily: MONO, fontWeight: 500, fontSize: 32, lineHeight: "46px", letterSpacing: "0.05em", color: "rgba(226,214,255,0.92)", textShadow: "0 2px 12px rgba(0,0,0,0.6)"}}>{rotulo}</div>
        </div>
        <div style={mascara(ur2)}>
          <div style={sube(ur2, 60)}>
            <div style={{transform: `translateY(${dy}px)`, filter: "drop-shadow(0 0 10px rgba(160,120,255,0.8))"}}>
              <Flecha tam={54} />
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
