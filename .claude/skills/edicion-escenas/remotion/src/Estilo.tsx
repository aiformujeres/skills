// Skill edicion-escenas: charla de podcast con escenas (Deh 20261015_DehFC9VRxyr + Loidi 20250930_DPOhO1Kjc5b), 19/10/26.
// Capa de imagen: cámara (camara.mp4 de base.py) + escenas a lo ancho con franjas negras + título en cajas + tipeos +
// subtítulo encima de todo en el mismo lugar. datos.json lo escribe plan.py de cada video.
import React from "react";
import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from "remotion";
import datos from "./datos.json";
import {Subtitulos, type Palabra} from "./Subtitulos";
import "./fuentes";

type Recurso = {tipo: string; t0: number; t1: number; [k: string]: unknown};
const D = datos as unknown as {n: number; fps: number; barbilla: number; barra: number; palabras: Palabra[];
  clave: string[]; recursos: Recurso[]; fundido?: number; contraste?: number; sub_entero?: boolean};
const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const FUNDIDO = D.fundido ?? 0;   // 0 = corte seco como Deh (por defecto); 6 = fundido, solo si el cliente lo pide
const CONTRASTE = D.contraste ?? 1;   // filtro de la cámara (estilo.json camara.contraste)
const BLANCO = "#F8F7F3";          // blanco del subtítulo de Deh
const SUB_TOP = 965;          // subtítulo centrado en y ~1005 como Deh, debajo del mentón (barbilla 758)

// escena: video libre o propio (ya cortado a 1080 x alto por plan.py) o foto real con paneo lineal (64-145 px/s)
const Escena: React.FC<{r: Recurso; dur: number}> = ({r, dur}) => {
  const f = useCurrentFrame();
  const op = FUNDIDO > 0 && dur > 2 * FUNDIDO ? interpolate(f, [0, FUNDIDO, dur - FUNDIDO, dur], [0, 1, 1, 0], C) : 1;
  const alto = 1920 - 2 * D.barra;
  let img: React.ReactNode;
  if (r.foto) {
    const x = (r.x0 as number) * (alto * 4608 / 3456) + (r.pan as number) * (f / D.fps);   // lineal, sin easing
    img = <Img src={staticFile(r.src as string)} style={{position: "absolute", height: alto, left: -x, top: 0}} />;
  } else {
    img = <OffthreadVideo src={staticFile(r.src as string)} muted style={{width: 1080, height: alto}} />;
  }
  return (
    <AbsoluteFill style={{opacity: op, backgroundColor: "#000"}}>
      <div style={{position: "absolute", top: D.barra, left: 0, width: 1080, height: alto, overflow: "hidden"}}>{img}</div>
    </AbsoluteFill>
  );
};

// título en 2 líneas, letra blanca con sombra y sin caja (como el subtítulo de Deh); la segunda línea entra 0,5 s después
const Titulo: React.FC<{r: Recurso; dur: number}> = ({r, dur}) => {
  const f = useCurrentFrame();
  const sale = interpolate(f, [dur - 4, dur], [1, 0], C);
  const caja = (txt: string, desde: number, top: number) => {
    const u = interpolate(f - desde, [0, 4], [0, 1], C);
    return (
      <div style={{position: "absolute", top, width: 1080, display: "flex", justifyContent: "center", opacity: u * sale}}>
        <div style={{color: BLANCO, fontFamily: "Poppins", fontWeight: 700, fontSize: 60, lineHeight: 1.2,
          textShadow: "0 3px 18px rgba(0,0,0,0.75)", transform: `scale(${0.92 + 0.08 * u})`}}>{txt}</div>
      </div>
    );
  };
  return <AbsoluteFill>{caja(r.l1 as string, 0, 1078)}{caja(r.l2 as string, 15, 1160)}</AbsoluteFill>;
};

// frase tipeada letra por letra con cursor, en mayúscula, en el lugar del subtítulo (lo reemplaza mientras dura)
const Tipeo: React.FC<{r: Recurso; dur: number}> = ({r}) => {
  const f = useCurrentFrame();
  const txt = r.texto as string;
  const n = Math.min(txt.length, Math.floor(f / 0.6));          // ~50 letras por segundo: entra en 0,3-0,5 s
  const cursor = Math.floor(f / 8) % 2 === 0 ? "_" : " ";
  return (
    <div style={{position: "absolute", top: SUB_TOP - 6, width: 1080, textAlign: "center", fontFamily: "Poppins",
      fontWeight: 700, fontSize: 70, letterSpacing: -1, color: BLANCO, textShadow: "0 3px 18px rgba(0,0,0,0.75)"}}>
      {txt.slice(0, n)}{cursor}
    </div>
  );
};

const Recurso: React.FC<{r: Recurso; dur: number}> = ({r, dur}) => {
  switch (r.tipo) {
    case "escena": return <Escena r={r} dur={dur} />;
    case "titulo": return <Titulo r={r} dur={dur} />;
    case "tipeo": return <Tipeo r={r} dur={dur} />;
    default: return null;
  }
};

export const Estilo: React.FC = () => {
  const F = (t: number) => Math.round(t * D.fps);
  const f = useCurrentFrame();
  const tipeando = D.recursos.some((r) => r.tipo === "tipeo" && f >= F(r.t0) && f < F(r.t1));
  const orden = (r: Recurso) => (r.tipo === "escena" ? 0 : 1);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <OffthreadVideo src={staticFile("media/camara.mp4")} style={CONTRASTE !== 1 ? {filter: `contrast(${CONTRASTE})`} : undefined} />
      {[...D.recursos].sort((a, b) => orden(a) - orden(b)).map((r, i) => {
        const dur = Math.max(1, F(r.t1) - F(r.t0));
        return (
          <Sequence key={i} from={F(r.t0)} durationInFrames={dur}>
            <Recurso r={r} dur={dur} />
          </Sequence>
        );
      })}
      {tipeando ? null : <Subtitulos palabras={D.palabras} top={SUB_TOP} clave={D.clave} px={56} color={BLANCO}
        entero={D.sub_entero ?? true} />}
    </AbsoluteFill>
  );
};
