// Subtítulo de la base común (el de edicion-tiago/remotion/src/v2/comunes/Subtitulos.tsx, aprobado): bloques de hasta 3
// palabras, corte en pausas de 0,35 s, Poppins 700 58 px, cada palabra entra en 2 cuadros; las clave en otro color.
// Va FUERA de cualquier desenfoque o look. Si el creador subtitula distinto, cambiar acá y anotarlo en SKILL.md.
// entero=true (Deh, edicion-escenas 19/10/26): el bloque aparece entero de una, todo en `color`, sin gris en la palabra
// que viene; cambia seco de un bloque al otro.
import React from "react";
import {interpolate, useCurrentFrame, useVideoConfig, Easing} from "remotion";
import "./fuentes";

export type Palabra = {w: string; t: number; t1?: number};
const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const OUT = Easing.bezier(0.16, 1, 0.3, 1);

const bloquesDe = (pal: Palabra[], maximo: number, pausa: number, puntuacion = false) => {
  const b: Palabra[][] = [];
  pal.forEach((w, i) => {
    const ult = b[b.length - 1];
    const fin = pal[i - 1]?.t1 ?? pal[i - 1]?.t ?? 0;
    // entero: corta también después de , . ? ! (Deh: "que más difícil la tiene," y el bloque siguiente aparte)
    const signo = puntuacion && /[,.?!]$/.test(pal[i - 1]?.w ?? "");
    if (!ult || ult.length >= maximo || w.t - fin > pausa || signo) b.push([w]);
    else ult.push(w);
  });
  return b;
};

export const Subtitulos: React.FC<{
  palabras: Palabra[]; top: number; clave?: string[]; colorClave?: string; px?: number; maximo?: number; pausa?: number;
  color?: string; entero?: boolean;
}> = ({palabras, top, clave = [], colorClave = "#C2A7E1", px = 58, maximo = 3, pausa = 0.35, color = "#fff",
  entero = false}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const bloques = React.useMemo(() => bloquesDe(palabras, maximo, pausa, entero), [palabras, maximo, pausa, entero]);
  const cl = React.useMemo(() => new Set(clave.map((x) => x.toLowerCase())), [clave]);
  const t = f / fps;
  const b = [...bloques].reverse().find((x) => x[0].t <= t + 0.02);
  if (!b) return null;
  const finB = b[b.length - 1].t1 ?? b[b.length - 1].t + 0.4;
  if (t > finB + 0.6) return null; // no queda colgado en un silencio largo
  return (
    <div style={{position: "absolute", top, width: 1080, textAlign: "center", fontFamily: "Poppins", fontWeight: 700,
      fontSize: px, color, textShadow: "0 3px 18px rgba(0,0,0,0.75)"}}>
      {b.map((w, i) => {
        const u = entero ? 1 : interpolate((t - w.t) * fps, [0, 2], [0, 1], {...C, easing: OUT});   // Deh: cambio seco
        const limpio = w.w.replace(/[,.¿?¡!]/g, "").toLowerCase();
        return (
          <span key={i} style={{display: "inline-block", margin: "0 9px", opacity: entero ? u : 0.3 + 0.7 * u,
            transform: `translateY(${(1 - u) * (entero ? 6 : 14)}px)`, color: cl.has(limpio) && u > 0 ? colorClave : color}}>
            {w.w.replace(/[,.]/g, "")}
          </span>
        );
      })}
    </div>
  );
};
