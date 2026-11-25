// Comunes v2 · Subtítulos por palabra (bloques de hasta 3 palabras, corte en pausas de 0,35 s), Poppins 700 58 px en
// y 1160, la palabra entra en 2 cuadros; las palabras clave en lavanda. Van FUERA del <Desenfoque> y del <Look>.
// Uso: <Subtitulos f={f} f0={TRAMO.f0} dur={TRAMO.dur} clave={["escalar", "50"]} />  (f local; global: f0={0} dur={1205})
import React from "react";
import {interpolate} from "remotion";
import {PALABRAS} from "../../base";
import {C, FPS, OUT} from "./base";
import "./fuentes";

type P = (typeof PALABRAS)[number];
const bloquesDe = (f0: number, dur: number) => {
  const pal = PALABRAS.filter((w) => w.start * FPS >= f0 - 2 && w.start * FPS < f0 + dur);
  const b: P[][] = [];
  pal.forEach((w, i) => {
    const ult = b[b.length - 1];
    if (!ult || ult.length >= 3 || w.start - pal[i - 1].end > 0.35) b.push([w]);
    else ult.push(w);
  });
  return b;
};

export const Subtitulos: React.FC<{f: number; f0: number; dur: number; clave?: string[]; top?: number}> = ({f, f0, dur, clave = [], top = 1160}) => {
  const bloques = React.useMemo(() => bloquesDe(f0, dur), [f0, dur]);
  const cl = React.useMemo(() => new Set(clave), [clave]);
  const t = (f + f0) / FPS;
  const b = [...bloques].reverse().find((x) => x[0].start <= t + 0.02);
  if (!b) return null;
  return (
    <div style={{position: "absolute", top, width: 1080, textAlign: "center", fontFamily: "Poppins", fontWeight: 700, fontSize: 58, color: "#fff", textShadow: "0 3px 18px rgba(0,0,0,0.75)"}}>
      {b.map((w, i) => {
        const lf = (t - w.start) * FPS;
        const u = interpolate(lf, [0, 2], [0, 1], {...C, easing: OUT});
        const limpio = w.word.replace(/[,.]/g, "").toLowerCase();
        return (
          <span key={i} style={{display: "inline-block", margin: "0 9px", opacity: 0.3 + 0.7 * u, transform: `translateY(${(1 - u) * 14}px)`, color: cl.has(limpio) && u > 0 ? "#C2A7E1" : "#fff"}}>
            {w.word.replace(/[,.]/g, "")}
          </span>
        );
      })}
    </div>
  );
};
