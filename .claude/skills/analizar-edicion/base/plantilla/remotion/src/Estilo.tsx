// Skill edicion-__NOMBRE__ (__CREADOR__), armada con la base común el __FECHA__ (analizar-edicion/base).
// Capa de imagen: cámara (camara.mp4 de base.py, ya encuadrada, HDR convertido) + recursos del creador + subtítulo.
// Lo propio del creador va en <Recursos>; datos.json lo escribe plan.py de cada video.
import React from "react";
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from "remotion";
import datos from "./datos.json";
import {Subtitulos, type Palabra} from "./Subtitulos";
import {bajoElMenton} from "./zona";
import "./fuentes";

type Recurso = {tipo: string; t0: number; t1: number; [k: string]: unknown};
const D = datos as unknown as {n: number; fps: number; barbilla: number; palabras: Palabra[]; clave: string[]; recursos: Recurso[]};

// ---------------------------------------------------------------- recursos del creador
// Uno por tipo de recurso firma (los 2-3 que están en la mayoría de sus videos, de referencia/estilo.md).
// Pegar cada entrada al cuadro con Math.round, nada de 1-4 cuadros sueltos, salida y entrada solapadas (LISTA_COMUN b4).
const Recurso: React.FC<{r: Recurso}> = ({r}) => {
  const f = useCurrentFrame();
  void f;
  switch (r.tipo) {
    // case "titulo": return <Titulo r={r} />;
    default:
      return null;
  }
};

export const Estilo: React.FC = () => {
  const F = (t: number) => Math.round(t * D.fps);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <OffthreadVideo src={staticFile("media/camara.mp4")} />
      {D.recursos.map((r, i) => (
        <Sequence key={i} from={F(r.t0)} durationInFrames={Math.max(1, F(r.t1) - F(r.t0))}>
          <Recurso r={r} />
        </Sequence>
      ))}
      <Subtitulos palabras={D.palabras} top={bajoElMenton(D.barbilla)} clave={D.clave} />
    </AbsoluteFill>
  );
};
