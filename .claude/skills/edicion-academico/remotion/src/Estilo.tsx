// Skill edicion-academico (Cachetada), armada con la base común el 2026-10-23 (analizar-edicion/base).
// Capa de imagen: cámara (camara.mp4 de base.py, ya encuadrada, HDR convertido) + recursos del creador + subtítulo.
// Recursos de Cachetada (cruce de 9 videos, _analisis/CRUCE formato A.md de la base):
//   grandes  palabras grandes blancas apiladas a la izquierda, una línea nueva por palabra dicha, la última amarilla itálica (9/9)
//   inserto  video de stock a pantalla completa ~1,2 s, corte seco en el sustantivo (8/9)
//   negro    pantalla negra con una palabra por vez, la clave amarilla itálica (6/9)
//   tarjeta  la toma chica al medio sobre negro, redondeada o rectangular (6/9)
//   marca    el nombre chico arriba al centro todo el video (9/9; Cachetada en y 122-167, acá adentro de la zona segura)
// Todo entra y sale con corte seco, sin fundidos ni zoom agregado. datos.json lo escribe plan.py de cada video.
import React from "react";
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from "remotion";
import datos from "./datos.json";
import {AMARILLO, Subtitulos, type Palabra} from "./Subtitulos";
import {ZONA} from "./zona";
import "./fuentes";

type Linea = {texto: string; t: number; clave?: boolean};
type Recurso = {tipo: string; t0: number; t1: number; [k: string]: unknown};
const D = datos as unknown as {n: number; fps: number; barbilla: number; palabras: Palabra[]; clave: string[];
  recursos: Recurso[]; marca?: string};

// ---------------------------------------------------------------- palabras grandes
// Medido en los 9 (23/10, grandes.py): la pila arranca a media altura (centro de las líneas y 1000-1080) y crece hacia
// abajo; mezcla MAYÚSCULA (hook, frases fuertes, 40 %) y minúscula (conceptos, listas con coma, 60 %); 4 de cada 10 son
// una sola palabra. Cada línea se escribe como se ve (el plan decide mayúscula o minúscula).
// r.alinear "repartida": cada línea a lo ancho de la zona segura (x 65-1015), una palabra en cada borde.
// r.modo "pila" (por defecto): una línea nueva por palabra dicha. "una": la palabra nueva reemplaza a la anterior en el
// mismo lugar (hook de 0326: TE / ASEGURO / QUE / VIVIR...). Amarilla itálica: la que tenga clave; si nadie la marca,
// la última de una pila de 2 o más (las palabras solas van blancas, como memoria / desgaste en 0326).
const ANCHO = 880, X = 112, ARRIBA = 900, ABAJO = 1230;
const Grandes: React.FC<{r: Recurso}> = ({r}) => {
  const f = useCurrentFrame();
  const t = r.t0 + f / D.fps;
  const todas = r.lineas as Linea[];
  const una = r.modo === "una";
  const repartida = r.alinear === "repartida"; // las palabras de cada línea a los dos bordes de la zona (6 de 11: "LA      TUYA")
  const marcadas = todas.some((l) => l.clave !== undefined);
  const esClave = (l: Linea, i: number) => (marcadas ? !!l.clave : todas.length > 1 && i === todas.length - 1);
  const ancho = (x: string) => x.length * (x === x.toUpperCase() ? 0.66 : 0.56);
  const px = Math.min(140, Math.floor(ANCHO / Math.max(...todas.map((l) => ancho(l.texto)))));
  const alto = Math.round(px * 0.86);
  const filas = una ? 1 : todas.length;
  const top = Math.min((r.y as number) ?? ARRIBA, ABAJO - alto * filas); // r.y: subir la pila si tapa algo que muestra
  const visibles = todas.map((l, i) => ({l, i})).filter(({l}) => t + 0.001 >= l.t);
  const mostrar = una ? visibles.slice(-1) : visibles; // cada palabra entra entera en su cuadro
  return (
    <AbsoluteFill>
      {mostrar.map(({l, i}) => {
        const clave = esClave(l, i);
        return (
          <div key={i} style={{position: "absolute", left: repartida ? 65 : X, top: top + (una ? 0 : i) * alto, height: alto,
            ...(repartida ? {width: 950, display: "flex", justifyContent: "space-between"} : {}),
            lineHeight: `${alto}px`, fontFamily: "Inter", fontWeight: 700, fontSize: px, letterSpacing: "-0.035em",
            whiteSpace: "nowrap", color: clave ? AMARILLO : "#fff", fontStyle: clave ? "italic" : "normal",
            textShadow: "0 4px 22px rgba(0,0,0,0.45)"}}>
            {repartida ? l.texto.split(" ").map((w, j) => <span key={j}>{w}</span>) : l.texto}
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- inserto a pantalla completa
// Cachetada usa tomas de cine oscuras y apagadas, no stock brillante (juez 23/10): se bajan color y brillo.
// r.bn = blanco y negro (mezcla color y blanco y negro en 8/9).
const Inserto: React.FC<{r: Recurso}> = ({r}) => (
  <AbsoluteFill>
    <OffthreadVideo src={staticFile(`media/${r.archivo as string}`)} muted
      style={{width: 1080, height: 1920, objectFit: "cover",
        filter: r.bn ? "grayscale(1) contrast(1.15) brightness(0.85)" : "saturate(0.7) contrast(1.1) brightness(0.82)"}} />
  </AbsoluteFill>
);

// ---------------------------------------------------------------- pantalla negra con una palabra por vez
// Ejemplo: altura de x 73 px (Inter Bold ~140), centro en y 972.
const Negro: React.FC<{r: Recurso}> = ({r}) => {
  const f = useCurrentFrame();
  const t = r.t0 + f / D.fps;
  const lineas = r.lineas as Linea[];
  const l = [...lineas].reverse().find((x) => x.t <= t + 0.001);
  const px = l ? Math.min(130, Math.floor(ANCHO / (l.texto.length * 0.56))) : 130;
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      {l && (
        <div style={{position: "absolute", top: 972 - px * 0.6, width: 1080, textAlign: "center", fontFamily: "Inter",
          fontWeight: 700, fontSize: px, letterSpacing: "-0.03em", color: l.clave ? AMARILLO : "#fff",
          fontStyle: l.clave ? "italic" : "normal"}}>
          {l.texto}
        </div>
      )}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- tarjeta: imagen sobre negro
// 6 de 9: la toma achicada al medio sobre negro, con la marca y el subtítulo encima (reloj de 1223, retrato de 0113).
// r.forma "redondeada" (bordes de ~110 px, 5 de 6) o "rectangular"; r.ancho en px (760-980 en los medidos).
const Tarjeta: React.FC<{r: Recurso}> = ({r}) => {
  const w = (r.ancho as number) ?? 860, h = Math.round(w * 1.12);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <div style={{position: "absolute", left: (1080 - w) / 2, top: 930 - h / 2, width: w, height: h, overflow: "hidden",
        borderRadius: r.forma === "rectangular" ? 0 : 110}}>
        <OffthreadVideo src={staticFile(`media/${r.archivo as string}`)} muted
          style={{width: w, height: h, objectFit: "cover",
            filter: r.bn ? "grayscale(1) contrast(1.15) brightness(0.9)" : "saturate(0.8) contrast(1.08) brightness(0.9)"}} />
      </div>
    </AbsoluteFill>
  );
};

const Recurso: React.FC<{r: Recurso}> = ({r}) => {
  switch (r.tipo) {
    case "grandes": return <Grandes r={r} />;
    case "inserto": return <Inserto r={r} />;
    case "negro": return <Negro r={r} />;
    case "tarjeta": return <Tarjeta r={r} />;
    default: return null;
  }
};

// la marca: Cachetada pone su nombre (mayúscula 45 px) arriba al centro todo el video, también sobre inserts y negros
const Marca: React.FC<{texto: string}> = ({texto}) => (
  <div style={{position: "absolute", top: ZONA.y0 + 8, width: 1080, textAlign: "center", fontFamily: "Inter", fontWeight: 700,
    fontSize: 42, letterSpacing: "0.16em", color: "#fff", textShadow: "0 2px 10px rgba(0,0,0,0.5)"}}>
    {texto}
  </div>
);

export const Estilo: React.FC = () => {
  const F = (t: number) => Math.round(t * D.fps);
  const tapan = D.recursos.filter((r) => r.tipo === "grandes" || r.tipo === "negro");
  const apagado = (t: number) => tapan.some((r) => t >= r.t0 - 0.001 && t < r.t1);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <OffthreadVideo src={staticFile("media/camara.mp4")} />
      {D.recursos.map((r, i) => (
        <Sequence key={i} from={F(r.t0)} durationInFrames={Math.max(1, F(r.t1) - F(r.t0))}>
          <Recurso r={r} />
        </Sequence>
      ))}
      <Subtitulos palabras={D.palabras} centroY={1090} clave={D.clave} apagado={apagado} />
      {D.marca && <Marca texto={D.marca} />}
    </AbsoluteFill>
  );
};
