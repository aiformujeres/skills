// Subtítulo de Llamada partida (medido en Naza, 84 bloques): MAYÚSCULA, Arial/Helvetica regular, blanco #FEFCFF, sin
// contorno ni sombra, 2-3 palabras, cambio seco (sin pop ni color).
// Vertical (juez 1 de la prueba AREI): las ventanas grandes (950x630) no dejan franja libre entre ellas, así que el
// subtítulo va sobre la parte baja de la ventana de arriba en una caja oscura tipo "subtítulos de la llamada" (caja=true),
// como la caja del subtítulo de Naza en la pantalla compartida. Se apaga mientras hay una pantalla (nunca sobre un gráfico).
import React from "react";
import {useCurrentFrame, useVideoConfig} from "remotion";
import "./fuentes";

export type Palabra = {w: string; t: number; t1?: number};

const bloquesDe = (pal: Palabra[], maximo: number, pausa: number, letras: number) => {
  const b: Palabra[][] = [];
  pal.forEach((w, i) => {
    const ult = b[b.length - 1];
    const fin = pal[i - 1]?.t1 ?? pal[i - 1]?.t ?? 0;
    const largo = ult ? [...ult, w].map((x) => x.w).join(" ").length : 0;
    const cierra = /[.,?!]$/.test(pal[i - 1]?.w ?? "");
    if (!ult || ult.length >= maximo || w.t - fin > pausa || largo > letras || cierra) b.push([w]);
    else ult.push(w);
  });
  return b;
};

export const Subtitulos: React.FC<{
  palabras: Palabra[]; centroY: number; apagado: [number, number][]; px?: number; maximo?: number; pausa?: number;
  caja?: boolean;
}> = ({palabras, centroY, apagado, px = 44, maximo = 3, pausa = 0.35, caja = false}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const bloques = React.useMemo(() => bloquesDe(palabras, maximo, pausa, 22), [palabras, maximo, pausa]);
  const t = f / fps;
  if (apagado.some(([a, b]) => t >= a && t < b)) return null;
  const b = [...bloques].reverse().find((x) => x[0].t <= t + 0.02);
  if (!b) return null;
  const finB = b[b.length - 1].t1 ?? b[b.length - 1].t + 0.4;
  if (t > finB + 0.5) return null;
  const texto = b.map((w) => w.w.replace(/[,.;:¿?¡!]/g, "")).join(" ").toUpperCase();
  const alto = px * 1.24;
  return (
    <div style={{position: "absolute", top: centroY - alto / 2 - (caja ? 10 : 0), left: 65, width: 950, display: "flex",
      justifyContent: "center"}}>
      <div style={{fontFamily: "Arial", fontWeight: 400, fontSize: px, lineHeight: `${alto}px`, color: "#FEFCFF",
        textAlign: "center", ...(caja ? {background: "rgba(20,18,21,0.84)", borderRadius: 14, padding: "10px 26px"} : {})}}>
        {texto}
      </div>
    </div>
  );
};
