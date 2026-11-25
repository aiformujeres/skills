// Subtítulo de Estudiar con Manu (spec.json "subtitulo", Vyaw 2026): MAYÚSCULAS blancas, Montserrat Black 70 px,
// 3 palabras por bloque, 1 línea centrada con el centro en y 904 (84 % del alto), sombra suave sin borde y SIN animación:
// el bloque cambia con corte seco. Se esconde mientras hay un título grande (sinSub, lo arma plan.py).
// Resaltado raro (~0,4/min): las palabras de `clave` en amarillo #F6D408.
import React from "react";
import {useCurrentFrame, useVideoConfig} from "remotion";
import {ANCHO} from "./zona";
import "./fuentes";

export type Palabra = {w: string; t: number; t1?: number};

const bloquesDe = (pal: Palabra[], maximo: number, pausa: number) => {
  const b: Palabra[][] = [];
  pal.forEach((w, i) => {
    const ult = b[b.length - 1];
    const fin = pal[i - 1]?.t1 ?? pal[i - 1]?.t ?? 0;
    const finFrase = /[.?!…]$/.test(pal[i - 1]?.w ?? "");
    if (!ult || ult.length >= maximo || w.t - fin > pausa || finFrase) b.push([w]);
    else ult.push(w);
  });
  return b;
};

export const Subtitulos: React.FC<{
  palabras: Palabra[]; top: number; clave?: string[]; sinSub?: number[][]; colorClave?: string; px?: number;
  maximo?: number; pausa?: number;
}> = ({palabras, top, clave = [], sinSub = [], colorClave = "#F6D408", px = 70, maximo = 3, pausa = 0.35}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const bloques = React.useMemo(() => bloquesDe(palabras, maximo, pausa), [palabras, maximo, pausa]);
  const cl = React.useMemo(() => new Set(clave.map((x) => x.toLowerCase())), [clave]);
  const t = f / fps;
  if (sinSub.some(([a, b]) => t >= a - 0.01 && t < b)) return null;
  const b = [...bloques].reverse().find((x) => x[0].t <= t + 0.02);
  if (!b) return null;
  const finB = b[b.length - 1].t1 ?? b[b.length - 1].t + 0.4;
  if (t > finB + 0.6) return null;
  return (
    <div style={{position: "absolute", top, left: 96, width: ANCHO - 192, textAlign: "center", height: px,
      fontFamily: "Montserrat", fontWeight: 900, fontSize: px, lineHeight: `${px}px`, color: "#fff",
      textTransform: "uppercase", whiteSpace: "nowrap", textShadow: "0 3px 10px rgba(0,0,0,0.6), 0 0 3px rgba(0,0,0,0.5)"}}>
      {b.map((w, i) => {
        const limpio = w.w.replace(/[,.¿?¡!]/g, "").toLowerCase();
        return (
          <span key={i} style={{margin: "0 10px", color: cl.has(limpio) ? colorClave : "#fff"}}>
            {w.w.replace(/[,.]/g, "")}
          </span>
        );
      })}
    </div>
  );
};
