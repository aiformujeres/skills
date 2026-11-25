// Subtítulo de la base común (el de edicion-tiago/remotion/src/v2/comunes/Subtitulos.tsx, aprobado): bloques de hasta 3
// palabras, corte en pausas de 0,35 s, Poppins 700 58 px, cada palabra entra en 2 cuadros; las clave en otro color.
// Va FUERA de cualquier desenfoque o look. Si el creador subtitula distinto, cambiar acá y anotarlo en SKILL.md.
import React from "react";
import {interpolate, useCurrentFrame, useVideoConfig, Easing} from "remotion";
import "./fuentes";

export type Palabra = {w: string; t: number; t1?: number};
const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const OUT = Easing.bezier(0.16, 1, 0.3, 1);
// sombra que se lee sobre pared y remera blancas (juez 19/10/26): borde oscuro corto + halo; las palabras que vienen al 60 %
const SOMBRA_SUB = "0 0 3px rgba(0,0,0,0.85), 0 2px 5px rgba(0,0,0,0.8), 0 4px 22px rgba(0,0,0,0.7)";

const bloquesDe = (pal: Palabra[], maximo: number, pausa: number) => {
  const b: Palabra[][] = [];
  pal.forEach((w, i) => {
    const ult = b[b.length - 1];
    const fin = pal[i - 1]?.t1 ?? pal[i - 1]?.t ?? 0;
    if (!ult || ult.length >= maximo || w.t - fin > pausa) b.push([w]);
    else ult.push(w);
  });
  return b;
};

export const Subtitulos: React.FC<{
  palabras: Palabra[]; top: number; clave?: string[]; colorClave?: string; px?: number; maximo?: number; pausa?: number;
  familia?: string; peso?: number; subir?: number; ocultar?: number[][];
}> = ({palabras, top, clave = [], colorClave = "#C2A7E1", px = 58, maximo = 3, pausa = 0.35, familia = "Poppins", peso = 700,
  subir = 14, ocultar = []}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const bloques = React.useMemo(() => bloquesDe(palabras, maximo, pausa), [palabras, maximo, pausa]);
  const cl = React.useMemo(() => new Set(clave.map((x) => x.toLowerCase())), [clave]);
  const t = f / fps;
  if (ocultar.some(([a, b]) => t >= a && t < b)) return null; // el énfasis o una pantalla reemplazan al subtítulo
  const b = [...bloques].reverse().find((x) => x[0].t <= t + 0.02);
  if (!b) return null;
  const finB = b[b.length - 1].t1 ?? b[b.length - 1].t + 0.4;
  if (t > finB + 0.6) return null; // no queda colgado en un silencio largo
  return (
    <div style={{position: "absolute", top, width: 1080, textAlign: "center", fontFamily: familia, fontWeight: peso,
      fontSize: px, color: "#fff", textShadow: SOMBRA_SUB}}>
      {b.map((w, i) => {
        const u = interpolate((t - w.t) * fps, [0, 2], [0, 1], {...C, easing: OUT});
        const limpio = w.w.replace(/[,.¿?¡!]/g, "").toLowerCase();
        return (
          <span key={i} style={{display: "inline-block", margin: "0 9px", opacity: 0.6 + 0.4 * u,
            transform: `translateY(${(1 - u) * subir}px)`, color: cl.has(limpio) && u > 0 ? colorClave : "#fff"}}>
            {w.w.replace(/[,.]/g, "")}
          </span>
        );
      })}
    </div>
  );
};
