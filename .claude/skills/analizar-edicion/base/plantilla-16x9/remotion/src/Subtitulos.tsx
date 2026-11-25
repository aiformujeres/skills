// Subtítulo de la base común en 16:9 (plantilla-16x9, 19/10/26): el de la vertical (bloques, corte en pausas de 0,35 s,
// cada palabra entra en 2 cuadros, las clave en otro color; además corta en fin de frase) con medidas de 1920x1080: Poppins 700 54 px, hasta 5
// palabras, abajo-centro, ancho máximo 70 % (1344 px). La altura la decide plan.py (debajo de la boca aun con zoom).
// Va FUERA de cualquier zoom, desenfoque o look. Si el creador subtitula distinto, cambiar acá y anotarlo en SKILL.md.
import React from "react";
import {interpolate, useCurrentFrame, useVideoConfig, Easing} from "remotion";
import {ANCHO} from "./zona";
import "./fuentes";

export type Palabra = {w: string; t: number; t1?: number};
const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const OUT = Easing.bezier(0.16, 1, 0.3, 1);

const bloquesDe = (pal: Palabra[], maximo: number, pausa: number) => {
  const b: Palabra[][] = [];
  pal.forEach((w, i) => {
    const ult = b[b.length - 1];
    const fin = pal[i - 1]?.t1 ?? pal[i - 1]?.t ?? 0;
    const finFrase = /[.?!…]$/.test(pal[i - 1]?.w ?? ""); // 16:9: un bloque no junta el final de una frase con la otra
    if (!ult || ult.length >= maximo || w.t - fin > pausa || finFrase) b.push([w]);
    else ult.push(w);
  });
  return b;
};

export const Subtitulos: React.FC<{
  palabras: Palabra[]; top: number; clave?: string[]; colorClave?: string; px?: number; maximo?: number; pausa?: number;
  anchoMax?: number;
}> = ({palabras, top, clave = [], colorClave = "#FFD84D", px = 54, maximo = 5, pausa = 0.35, anchoMax = 1344}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const bloques = React.useMemo(() => bloquesDe(palabras, maximo, pausa), [palabras, maximo, pausa]);
  const cl = React.useMemo(() => new Set(clave.map((x) => x.toLowerCase())), [clave]);
  const t = f / fps;
  const b = [...bloques].reverse().find((x) => x[0].t <= t + 0.02);
  if (!b) return null;
  const finB = b[b.length - 1].t1 ?? b[b.length - 1].t + 0.4;
  if (t > finB + 0.6) return null; // no queda colgado en un silencio largo
  return (
    <div style={{position: "absolute", top, left: (ANCHO - anchoMax) / 2, width: anchoMax, textAlign: "center",
      fontFamily: "Poppins", fontWeight: 700, fontSize: px, lineHeight: 1.25, color: "#fff",
      textShadow: "0 3px 16px rgba(0,0,0,0.8), 0 0 4px rgba(0,0,0,0.6)"}}>
      {b.map((w, i) => {
        const u = interpolate((t - w.t) * fps, [0, 2], [0, 1], {...C, easing: OUT});
        const limpio = w.w.replace(/[,.¿?¡!]/g, "").toLowerCase();
        return (
          <span key={i} style={{display: "inline-block", margin: "0 8px", opacity: 0.3 + 0.7 * u,
            transform: `translateY(${(1 - u) * 12}px)`, color: cl.has(limpio) && u > 0 ? colorClave : "#fff"}}>
            {w.w.replace(/[,.]/g, "")}
          </span>
        );
      })}
    </div>
  );
};
