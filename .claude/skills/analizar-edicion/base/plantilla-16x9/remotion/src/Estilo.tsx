// Skill edicion-__NOMBRE__ (__CREADOR__), armada con la base común 16:9 el __FECHA__ (analizar-edicion/base/plantilla-16x9).
// Capa de imagen de YouTube horizontal: cámara a pantalla completa (tmp/cortado.mp4 de edicion-youtube/cortar.py, sin
// recorte vertical) con punch-in o zoom suave opcional por tramo + recursos del creador + subtítulo.
// Lo propio del creador va en <Recurso>; datos.json lo escribe plan.py de cada video.
import React from "react";
import {AbsoluteFill, Easing, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from "remotion";
import datos from "./datos.json";
import {Subtitulos, type Palabra} from "./Subtitulos";
import {ALTO, ANCHO, ZONA, subtituloArriba} from "./zona";
import "./fuentes";

type Recurso = {tipo: string; t0: number; t1: number; [k: string]: unknown};
type Zoom = {t0: number; t1: number; z: number; modo: "punch" | "suave"};
const D = datos as unknown as {
  n: number; fps: number; palabras: Palabra[]; clave: string[]; recursos: Recurso[]; zoom: Zoom[];
  cara: {x: number; y: number}; sub_top: number;
};
const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const F = (t: number) => Math.round(t * D.fps);

// ---------------------------------------------------------------- cámara
// punch: salto seco a z durante el tramo (poner t0 y t1 en un corte: el salto se esconde en la unión).
// suave: va de 1 a z a lo largo del tramo (empuje lento); al terminar vuelve a 1 de golpe, así que t1 también en un corte.
// El zoom crece desde el centro de la cara (datos.cara): la cara no se va de cuadro y nunca aparecen bordes negros.
const escala = (f: number) => {
  const z = D.zoom.find((q) => f >= F(q.t0) && f < F(q.t1));
  if (!z) return 1;
  if (z.modo === "punch") return z.z;
  return interpolate(f, [F(z.t0), F(z.t1)], [1, z.z], {...C, easing: Easing.inOut(Easing.sin)});
};

const Camara: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{transform: `scale(${escala(f)})`, transformOrigin: `${D.cara.x}px ${D.cara.y}px`}}>
      <OffthreadVideo src={staticFile("media/cortado.mp4")} muted
        style={{width: ANCHO, height: ALTO, objectFit: "cover"}} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- recursos del creador
// Uno por tipo de recurso firma (los 2-3 que están en la mayoría de sus videos, de referencia/estilo.md).
// Pegar cada entrada al cuadro con Math.round, nada de 1-4 cuadros sueltos, salida y entrada solapadas (LISTA_COMUN b4).
// Todo adentro de ZONA (zona.ts) y fuera de la esquina inferior derecha.

// Ejemplo (borrar o adaptar): tarjeta con texto arriba a un costado. lugar "izq" | "der"; texto y sub los dice la voz.
const Tarjeta: React.FC<{r: Recurso}> = ({r}) => {
  const f = useCurrentFrame();
  const dur = F(r.t1) - F(r.t0);
  const entra = interpolate(f, [0, 8], [0, 1], {...C, easing: Easing.bezier(0.16, 1, 0.3, 1)});
  const sale = interpolate(f, [dur - 6, dur], [1, 0], C);
  const der = r.lugar === "der";
  return (
    <div style={{position: "absolute", top: ZONA.y0 + 24, [der ? "right" : "left"]: der ? ANCHO - ZONA.x1 : ZONA.x0,
      maxWidth: 760, padding: "22px 30px", borderRadius: 14, background: "rgba(12,12,16,0.82)",
      borderLeft: der ? undefined : "8px solid #FFD84D", borderRight: der ? "8px solid #FFD84D" : undefined,
      opacity: entra * sale, transform: `translateX(${(1 - entra) * (der ? 40 : -40)}px)`,
      fontFamily: "Poppins", color: "#fff", textAlign: der ? "right" : "left"}}>
      <div style={{fontWeight: 700, fontSize: 56, lineHeight: 1.12}}>{String(r.texto ?? "")}</div>
      {r.sub ? <div style={{fontWeight: 600, fontSize: 34, marginTop: 8, opacity: 0.85}}>{String(r.sub)}</div> : null}
    </div>
  );
};

const Recurso: React.FC<{r: Recurso}> = ({r}) => {
  switch (r.tipo) {
    case "tarjeta":
      return <Tarjeta r={r} />;
    // case "<recurso firma>": return <SuComponente r={r} />;
    default:
      return null;
  }
};

export const Estilo: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: "#000"}}>
    <Camara />
    {D.recursos.map((r, i) => (
      <Sequence key={i} from={F(r.t0)} durationInFrames={Math.max(1, F(r.t1) - F(r.t0))}>
        <Recurso r={r} />
      </Sequence>
    ))}
    <Subtitulos palabras={D.palabras} top={subtituloArriba(D.sub_top)} clave={D.clave} />
  </AbsoluteFill>
);
