// Skill edicion-estudiar-con-manu (Manu Casaubon, Estudiar con Manu), base común 16:9 (2026-10-19).
// Cámara a pantalla completa (tmp/cortado.mp4) con punch-in 1,0/1,2 por tramo + recursos firma + subtítulo.
// Recursos firma (referencia/estilo.md, valores de spec.json):
//   broll   stock a pantalla completa, corte seco; con título (línea chica blanca + palabra gigante en color que entra
//           con la voz + remate amarillo) o frase de 2 líneas. Es el recurso del hook (una pregunta por plano).
//   palabra palabra gigante en color sobre el set, DEBAJO del mentón (amarilla #FFCC00; roja solo sobre stock).
//   apilado texto gigante apilado de 2023 (CO55): 2-4 líneas blancas, la última en celeste #41DCDD, debajo del mentón.
//   palabra y apilado usan r.top (plan.py: mentón del tramo con el zoom + 24 px) y se achican hasta ZONA.y1, para no
//   tapar boca ni nariz (juez 19/10/26). Título y frase de stock se esconden en titulo.hasta / frase.hasta.
// Look: ajuste suave del spec solo en la cámara (contraste y saturación +5 %, un poco más cálido), no en el stock.
// Planos con corte seco, como en Vyaw. Textos palabra por palabra con la voz; la palabra gigante entra con un pop de
// 3 cuadros (2023: "entra con zoom") y todo sale seco apenas termina la frase (titulo.hasta, lo pone plan.py).
// Hook (Leandro 19/10/26, "más dinámico"): en el hook (t0 < hook_fin) ningún texto queda más de tope_pregunta (1,5 s)
// desde su primera palabra, aunque `hasta` diga otra cosa. Todo adentro de ZONA (zona.ts).
import React from "react";
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import datos from "./datos.json";
import {Subtitulos, type Palabra} from "./Subtitulos";
import {ALTO, ANCHO, ZONA, subtituloArriba} from "./zona";
import "./fuentes";

type Titulo = {chica?: string; chica_t?: number[]; grande?: string; grande_t?: number | number[]; color?: string;
  remate?: string; remate_t?: number; remate_color?: string; hasta?: number};
type Recurso = {tipo: string; t0: number; t1: number; src?: string; titulo?: Titulo; top?: number;
  frase?: {lineas: string[]; t: number[]; hasta?: number}; texto?: string; color?: string; lineas?: string[]; t?: number[]};
type Zoom = {t0: number; t1: number; z: number; modo: "punch" | "suave"};
const D = datos as unknown as {
  n: number; fps: number; palabras: Palabra[]; clave: string[]; recursos: Recurso[]; zoom: Zoom[];
  cara: {x: number; y: number}; sub_top: number; sin_sub: number[][]; hook_fin?: number; tope_pregunta?: number;
};
const HOOK_FIN = D.hook_fin ?? 30;
const TOPE = D.tope_pregunta ?? 1.5;
// pop de entrada: 3 cuadros de 1,12 a 1,0 (ease out)
const pop = (t: number, t0: number) => {
  const k = Math.min(1, Math.max(0, (t - t0) / (3 / D.fps)));
  return 1 + 0.12 * (1 - k) * (1 - k);
};
const F = (t: number) => Math.round(t * D.fps);

// paleta de spec.json
const COL: Record<string, string> = {amarillo: "#F6D408", amarillo2: "#FFCC00", celeste: "#A0FFF6",
  celeste23: "#41DCDD", rojo: "#9F0000", lima: "#D9F655", blanco: "#FFFFFF"};
const SOMBRA = "drop-shadow(0 4px 14px rgba(0,0,0,0.65)) drop-shadow(0 0 3px rgba(0,0,0,0.5))";
const ANCHO_UTIL = ZONA.x1 - ZONA.x0 - 80; // 1648 px
// Montserrat Black en mayúsculas: ~0,80 em por letra. Achica el cuerpo si la línea no entra.
const ajustar = (txt: string, px: number, ancho = ANCHO_UTIL) => Math.min(px, Math.floor(ancho / (txt.length * 0.8)));
// spec color.ajuste_crudo: el crudo (living, luz neutra) hacia el set cálido de Vyaw. Solo la cámara.
const LOOK = "contrast(1.05) saturate(1.05) sepia(0.06)";

// ---------------------------------------------------------------- cámara
const escala = (f: number) => {
  const z = D.zoom.find((q) => f >= F(q.t0) && f < F(q.t1));
  return z ? z.z : 1;
};
const Camara: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{transform: `scale(${escala(f)})`, transformOrigin: `${D.cara.x}px ${D.cara.y}px`, filter: LOOK}}>
      <OffthreadVideo src={staticFile("media/cortado.mp4")} muted style={{width: ANCHO, height: ALTO, objectFit: "cover"}} />
    </AbsoluteFill>
  );
};

// segundos absolutos del video (los recursos viven en un Sequence que arranca en t0)
const useT = (r: Recurso) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return F(r.t0) / D.fps + f / fps;
};

// ---------------------------------------------------------------- título sobre stock (Vyaw 2 s)
const TituloStock: React.FC<{r: Recurso; ti: Titulo}> = ({r, ti}) => {
  const t = useT(r);
  const pal = (ti.chica ?? "").split(" ").filter(Boolean);
  const color = COL[ti.color ?? "celeste"] ?? ti.color;
  const gPx = ti.grande ? ajustar(ti.grande, 175) : 0;
  const degrade = (ti.color ?? "celeste") === "celeste";
  // grande_t: un número (toda la palabra junta) o una lista (palabra por palabra con la voz)
  const gPal = (ti.grande ?? "").split(" ").filter(Boolean);
  const gT = Array.isArray(ti.grande_t) ? ti.grande_t : gPal.map(() => (ti.grande_t as number | undefined) ?? r.t0);
  return (
    <AbsoluteFill style={{justifyContent: "center", alignItems: "center", flexDirection: "column", filter: SOMBRA,
      fontFamily: "Montserrat", fontWeight: 900, textTransform: "uppercase", textAlign: "center"}}>
      {pal.length ? (
        <div style={{fontSize: ajustar(ti.chica ?? "", ti.grande ? 83 : 120), lineHeight: 1.05, color: "#fff", whiteSpace: "nowrap"}}>
          {pal.map((w, i) => (
            <span key={i} style={{visibility: t >= (ti.chica_t?.[i] ?? r.t0) - 0.02 ? "visible" : "hidden"}}>
              {w}{i < pal.length - 1 ? " " : ""}
            </span>
          ))}
        </div>
      ) : null}
      {ti.grande ? (
        <div style={{fontSize: gPx, lineHeight: 1.0, whiteSpace: "nowrap", marginTop: 4,
          visibility: t >= gT[0] - 0.02 ? "visible" : "hidden"}}>
          {/* el color (o el degradé) va en cada palabra: con el pop, el recorte del degradé del padre no las alcanza */}
          {gPal.map((w, i) => (
            <span key={i} style={{display: "inline-block", whiteSpace: "pre",
              ...(degrade
                ? {backgroundImage: `linear-gradient(180deg, ${color} 30%, #FFFFFF 100%)`, WebkitBackgroundClip: "text",
                    backgroundClip: "text", color: "transparent"}
                : ti.color === "rojo"
                  ? {color, WebkitTextStroke: "6px #1a0000", paintOrder: "stroke fill"}
                  : {color}),
              transform: `scale(${pop(t, gT[Math.min(i, gT.length - 1)])})`,
              visibility: t >= gT[Math.min(i, gT.length - 1)] - 0.02 ? "visible" : "hidden"}}>
              {w}{i < gPal.length - 1 ? " " : ""}
            </span>
          ))}
        </div>
      ) : null}
      {ti.remate ? (
        <div style={{fontSize: ajustar(ti.remate, 80), lineHeight: 1.1, marginTop: 6, whiteSpace: "nowrap",
          color: COL[ti.remate_color ?? "amarillo"] ?? ti.remate_color,
          visibility: t >= (ti.remate_t ?? r.t0) - 0.02 ? "visible" : "hidden"}}>
          {ti.remate}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- frase de 2 líneas sobre stock (Vyaw 180 s)
const Frase: React.FC<{r: Recurso}> = ({r}) => {
  const t = useT(r);
  const fr = r.frase!;
  const px = Math.min(...fr.lineas.map((l) => ajustar(l, 100)));
  return (
    <AbsoluteFill style={{justifyContent: "center", alignItems: "center", flexDirection: "column", filter: SOMBRA,
      fontFamily: "Montserrat", fontWeight: 900, fontSize: px, lineHeight: 1.12, color: "#fff", textAlign: "center"}}>
      {fr.lineas.map((l, i) => (
        <div key={i} style={{whiteSpace: "nowrap", visibility: t >= fr.t[i] - 0.02 ? "visible" : "hidden"}}>{l}</div>
      ))}
    </AbsoluteFill>
  );
};

const Broll: React.FC<{r: Recurso}> = ({r}) => {
  const t = useT(r);
  const tx = r.titulo ?? r.frase;
  const ini = Math.min(...(r.titulo?.chica_t ?? []), ...(r.frase?.t ?? []),
    ...(r.titulo?.grande_t === undefined ? [] : ([] as number[]).concat(r.titulo.grande_t)), r.t1);
  const tope = r.t0 < HOOK_FIN ? ini + TOPE + 0.05 : Infinity;   // hook: el texto nunca más de TOPE s
  const ver = t < Math.min(tx?.hasta ?? r.t1 + 1, tope);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <OffthreadVideo src={staticFile(r.src!)} muted style={{width: ANCHO, height: ALTO, objectFit: "cover"}} />
      {(r.titulo || r.frase) && ver ? (
        <AbsoluteFill style={{background: "radial-gradient(ellipse at center, rgba(0,0,0,0.38) 0%, rgba(0,0,0,0.12) 75%)"}} />
      ) : null}
      {r.titulo && ver ? <TituloStock r={r} ti={r.titulo} /> : null}
      {r.frase && ver ? <Frase r={r} /> : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- palabra gigante sobre el set (Vyaw 880 s, 6 s)
const PalabraSet: React.FC<{r: Recurso}> = ({r}) => {
  const rojo = r.color === "rojo";
  const top = r.top ?? 760;
  const px = Math.min(ajustar(r.texto ?? "", 170), Math.floor(ZONA.y1 - top));
  return (
    <div style={{position: "absolute", left: ZONA.x0, width: ZONA.x1 - ZONA.x0, top, textAlign: "center",
      fontFamily: "Montserrat", fontWeight: 900, fontSize: px, lineHeight: 1, whiteSpace: "nowrap",
      color: COL[r.color === "amarillo" ? "amarillo2" : r.color ?? "amarillo2"] ?? r.color, filter: SOMBRA,
      ...(rojo ? {WebkitTextStroke: "7px #1a0000", paintOrder: "stroke fill"} : {})}}>
      {r.texto}
    </div>
  );
};

// ---------------------------------------------------------------- texto gigante apilado de 2023 (CO55 171 s)
const Apilado: React.FC<{r: Recurso}> = ({r}) => {
  const t = useT(r);
  const ls = r.lineas ?? [];
  const top = r.top ?? 720;
  // interlineado 1,08 (CO55 usa 210/180, pero debajo del mentón no entra): achica hasta que entre en ZONA.y1
  const px = Math.min(...ls.map((l) => ajustar(l, 180)), Math.floor((ZONA.y1 - top) / (ls.length * 1.08)));
  const inter = Math.round(px * 1.08);
  return (
    <div style={{position: "absolute", left: ZONA.x0, width: ZONA.x1 - ZONA.x0, top,
      textAlign: "center", fontFamily: "Montserrat", fontWeight: 900, fontSize: px, lineHeight: `${inter}px`,
      filter: SOMBRA}}>
      {ls.map((l, i) => (
        <div key={i} style={{whiteSpace: "nowrap", color: i === ls.length - 1 ? COL.celeste23 : "#fff",
          visibility: t >= (r.t?.[i] ?? r.t0) - 0.02 ? "visible" : "hidden"}}>{l}</div>
      ))}
    </div>
  );
};

const Recurso: React.FC<{r: Recurso}> = ({r}) => {
  switch (r.tipo) {
    case "broll": return <Broll r={r} />;
    case "palabra": return <PalabraSet r={r} />;
    case "apilado": return <Apilado r={r} />;
    default: return null;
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
    <Subtitulos palabras={D.palabras} top={subtituloArriba(D.sub_top, 70)} clave={D.clave} sinSub={D.sin_sub} />
  </AbsoluteFill>
);
