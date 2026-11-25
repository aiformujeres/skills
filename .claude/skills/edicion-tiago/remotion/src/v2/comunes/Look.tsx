// Comunes v2 · Look. Look natural (03/10, Leandro: "la piel y la iluminación no se ve natural"): el color viene
// HORNEADO en los cuadros por scripts/v2_prep.py (base.cube + look_tiago.cube del sistema de color aprobado + un levante
// chico y parejo). Acá no se suma nada sobre Persona:
// - Grano: apagado (los props `grano` quedan por compatibilidad y no hacen nada).
// - Viñeta: apagada. Medido (esquinas / centro, luma): Tiago 06 0,16 · 08 0,50 · 02 0,32; Persona graduada 0,19 (la pared
//   azul ya es oscura). Oscurecer más las esquinas la aleja de Tiago, no la acerca. El prop `vineta` no hace nada.
// Uso igual que antes: <Look f={f} vineta={0.55} grano={0.07}>{escena}</Look>. Sueltos: <Vineta fuerza />, <Grano f fuerza />
// (solo si alguien los pide a mano: neutros, sin tinte violeta).
import React from "react";
import {AbsoluteFill, staticFile} from "remotion";

/** viñeta neutra (negra, sin tinte). Look no la usa. */
export const Vineta: React.FC<{fuerza?: number}> = ({fuerza = 0.3}) => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse 80% 64% at 50% 44%, rgba(0,0,0,0) 52%, rgba(0,0,0,${fuerza}) 100%)`, pointerEvents: "none"}} />
);

/** grano fino: ruido gris (public/v2/grano.png, 512 px) en overlay. Look no lo usa. */
export const Grano: React.FC<{f: number; fuerza?: number}> = ({f, fuerza = 0}) => {
  if (fuerza <= 0) return null;
  const k = Math.round(f);
  const x = ((k * 197) % 512) - 512;
  const y = ((k * 331) % 512) - 512;
  return (
    <AbsoluteFill style={{backgroundImage: `url(${staticFile("v2/grano.png")})`, backgroundSize: "512px 512px", backgroundPosition: `${x}px ${y}px`, mixBlendMode: "overlay", opacity: fuerza, pointerEvents: "none"}} />
  );
};

/** vineta y grano: apagados (03/10), quedan en la firma para no romper los tramos */
export const Look: React.FC<{f: number; vineta?: number; grano?: number; children: React.ReactNode}> = ({children}) => (
  <AbsoluteFill style={{background: "#000"}}>{children}</AbsoluteFill>
);
