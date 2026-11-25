// Subtítulo chico de Cachetada (9 de 9 videos, medido en el ejemplo 20260326_DWXRfNpBpTh): 1 o 2 palabras en minúscula,
// centrado en y 56-59 %, Poppins SemiBold, blanco con sombra suave y la palabra clave en amarillo #FDB317 itálica.
// Entra con corte seco en la palabra (sin animación). Sigue encima de los inserts; Estilo.tsx lo apaga mientras hay
// palabras grandes o pantalla negra. Cachetada mide 42-58 px; acá 50 (Leandro: letra >= 40).
import React from "react";
import {useCurrentFrame, useVideoConfig} from "remotion";
import "./fuentes";

export type Palabra = {w: string; t: number; t1?: number};
export const AMARILLO = "#FDB317";

const bloquesDe = (pal: Palabra[], maximo: number, pausa: number) => {
  const b: Palabra[][] = [];
  pal.forEach((w, i) => {
    const ult = b[b.length - 1];
    const fin = pal[i - 1]?.t1 ?? pal[i - 1]?.t ?? 0;
    const cierra = /[.,?!]$/.test(pal[i - 1]?.w ?? "");
    if (!ult || ult.length >= maximo || w.t - fin > pausa || cierra) b.push([w]);
    else ult.push(w);
  });
  return b;
};

export const limpio = (w: string) => w.replace(/[,.¿?¡!]/g, "").toLowerCase();

export const Subtitulos: React.FC<{
  palabras: Palabra[]; centroY: number; clave?: string[]; apagado?: (t: number) => boolean; px?: number; maximo?: number;
  pausa?: number;
}> = ({palabras, centroY, clave = [], apagado = () => false, px = 50, maximo = 2, pausa = 0.3}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const bloques = React.useMemo(() => bloquesDe(palabras, maximo, pausa), [palabras, maximo, pausa]);
  const cl = React.useMemo(() => new Set(clave.map((x) => x.toLowerCase())), [clave]);
  const t = f / fps;
  if (apagado(t)) return null;
  const b = [...bloques].reverse().find((x) => x[0].t <= t + 0.02);
  if (!b) return null;
  const finB = b[b.length - 1].t1 ?? b[b.length - 1].t + 0.4;
  if (t > finB + 0.4) return null; // no queda colgado en un silencio
  return (
    <div style={{position: "absolute", top: centroY - px * 0.75, width: 1080, textAlign: "center", fontFamily: "Poppins",
      fontWeight: 600, fontSize: px, lineHeight: 1.5, color: "#fff", textShadow: "0 3px 7px rgba(0,0,0,0.55)"}}>
      {b.map((w, i) => {
        const esClave = cl.has(limpio(w.w));
        return (
          <span key={i} style={{margin: "0 0.14em", color: esClave ? AMARILLO : "#fff", fontStyle: esClave ? "italic" : "normal"}}>
            {w.w.replace(/[,.]/g, "").toLowerCase()}
          </span>
        );
      })}
    </div>
  );
};
