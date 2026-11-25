// Compartidos v2 · Pildora (C9, hecha en T5): la píldora CTA violeta de Tiago ("Toque em Saiba mais ↓", 02 36,53;
// 08 26,5-30,13; 10 22,73), acá "HAZ CLIC ACÁ ABAJO ↓", EN LUGAR del subtítulo (apagá el subtítulo mientras está).
//   - #7D54FA con centro más claro (degradé radial), borde lila con brillo arriba, halo violeta y sombra de contacto
//   - Poppins 700 de 40 px (no hay Poppins 800 en public/fuentes), flecha SVG que late (baja 8 px cada `lateCada`)
//   - entra en 2 cuadros: fundido + escala 0,9 -> 1 + destello del halo; un brillo la cruza desde entra + 2 (9 cuadros)
//   - sale (si hay `sale`) en 3 cuadros: escala 0,94, desenfoque 0 -> 8, fundido. En la placa final no hace falta
//     `sale`: si va dentro de la `escena` de <PlacaFinal> se desenfoca con todo, como en Tiago.
// Por defecto: x 260-820, y 1150-1238 (560 x 88). Va FUERA del <Desenfoque> (no lo necesita).
// Uso:
//   import {Pildora} from "../compartidos/Pildora";
//   <Pildora f={g} entra={924} sale={946} />
//   <Pildora f={g} entra={1159} texto="HAZ CLIC ACÁ ABAJO" />
import React from "react";
import {interpolate} from "remotion";
import {C, OUT, ss} from "../../comunes";

export type PildoraProps = {
  f: number;
  entra: number;
  sale?: number;
  texto?: string;
  /** borde izquierdo y de arriba, en px */
  x?: number;
  y?: number;
  ancho?: number;
  alto?: number;
  tamano?: number;
  /** la flecha baja y vuelve cada tantos cuadros (0 = quieta) */
  lateCada?: number;
  /** cada cuántos cuadros vuelve a pasar el brillo (0 = una vez) */
  brilloCada?: number;
};

const Flecha: React.FC<{tam: number}> = ({tam}) => (
  <svg width={tam * 0.7} height={tam} viewBox="0 0 28 40" style={{display: "block", overflow: "visible"}}>
    <path d="M14 3 L14 34 M4 25 L14 36 L24 25" fill="none" stroke="#FFFFFF" strokeWidth={4.6} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export const Pildora: React.FC<PildoraProps> = ({f, entra, sale, texto = "HAZ CLIC ACÁ ABAJO", x = 260, y = 1150, ancho = 560, alto = 88, tamano = 40, lateCada = 12, brilloCada = 40}) => {
  if (f < entra) return null;
  const vs = sale === undefined ? 0 : interpolate(f, [sale, sale + 3], [0, 1], C);
  if (vs >= 1) return null;
  const u = interpolate(f, [entra, entra + 2], [0, 1], {...C, easing: OUT});
  const flash = interpolate(f, [entra + 1, entra + 7], [1, 0], C);
  // latido de la flecha: baja 8 px en 3 cuadros y vuelve en 4
  let dy = 0;
  if (lateCada > 0 && f >= entra + 4) {
    const k = (f - entra - 4) % lateCada;
    dy = k < 3 ? 8 * ss(k / 3) : k < 7 ? 8 * (1 - ss((k - 3) / 4)) : 0;
  }
  // brillo que cruza
  let d = f - (entra + 2);
  if (brilloCada > 0 && d > brilloCada) d = d % brilloCada;
  const pb = d >= 0 && d <= 9 ? d / 9 : -1;
  const k = (0.9 + 0.1 * u) * (1 - 0.06 * vs);
  return (
    <div style={{position: "absolute", left: x, top: y, width: ancho, height: alto, opacity: u * (1 - vs), transform: `scale(${k})`, filter: vs > 0 ? `blur(${8 * vs}px)` : undefined, pointerEvents: "none"}}>
      {/* sombra de contacto */}
      <div style={{position: "absolute", left: ancho * 0.08, right: ancho * 0.08, top: alto * 0.72, height: alto * 0.6, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(10,2,30,0.7), rgba(10,2,30,0) 70%)", filter: "blur(6px)"}} />
      <div
        style={{
          position: "absolute", inset: 0, borderRadius: alto / 2, overflow: "hidden",
          background: "radial-gradient(ellipse 62% 90% at 50% 38%, #B79FFF 0%, #9A78FE 34%, #7D54FA 66%, #6638EC 100%)",
          border: "1.5px solid rgba(236,226,255,0.6)",
          boxShadow: `inset 0 2px 0 rgba(255,255,255,0.55), inset 0 -6px 14px rgba(40,8,120,0.45), 0 0 ${30 + 30 * flash}px rgba(125,84,250,${0.85 + 0.15 * flash}), 0 0 ${80 + 60 * flash}px rgba(125,84,250,0.45)`,
        }}
      >
        {/* reflejo de arriba */}
        <div style={{position: "absolute", left: "6%", right: "6%", top: 3, height: alto * 0.38, borderRadius: alto, background: "linear-gradient(180deg, rgba(255,255,255,0.32), rgba(255,255,255,0))"}} />
        {pb >= 0 ? (
          <div style={{position: "absolute", top: -20, bottom: -20, width: ancho * 0.22, left: -ancho * 0.3 + pb * ancho * 1.4, transform: "skewX(-20deg)", background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.45), rgba(255,255,255,0))", mixBlendMode: "screen"}} />
        ) : null}
        <div style={{position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", gap: tamano * 0.42}}>
          <span style={{fontFamily: "Poppins", fontWeight: 700, fontSize: tamano, letterSpacing: "0.015em", color: "#FFFFFF", whiteSpace: "nowrap", textShadow: "0 1px 0 rgba(60,20,150,0.5), 0 0 14px rgba(255,255,255,0.35)", marginTop: tamano * 0.06}}>{texto}</span>
          <div style={{transform: `translateY(${dy - 2}px)`, filter: "drop-shadow(0 0 8px rgba(255,255,255,0.55))"}}>
            <Flecha tam={tamano * 0.95} />
          </div>
        </div>
      </div>
    </div>
  );
};
