// Skill edicion-podcast-multicam (formato A de Manu: podcast multicámara, referencias Darle Forma y Tengo un Plan).
// Capa de imagen: cámara (camara.mp4 de multicam.py camara: un recorte del 4K por plano, ya cortada en quien habla)
// + recursos firma + subtítulo. datos.json lo escribe plan.py de cada video.
// Recursos firma (referencia/estilo.md):
//   titulo   título de tesis de 2 líneas justificadas (blanco chico + palabra fuerte grande en color), sobre el pecho,
//            ya en el cuadro 0, sale con fundido de 8 cuadros cuando entra el primer subtítulo (Tengo un Plan).
//   marca    nombre del invitado en texto al 50 % arriba (no hay logo de Manu).
//   destello golpe de color de 2 cuadros (coral a rojo, brillo <= 0,6) en el corte a la placa (el flash rojo de Darle
//            Forma 50,50, corto). El de 8 cuadros cálido con eco se leía como "fundido a blanco lavado" (juez prueba 02).
//   placa    el último plano desenfocado y oscuro + nombre + la tesis dicha (Tengo un Plan, sin miniatura de YouTube).
//            Entra al corte (sin fundido de la cámara): corte limpio.
//   enfasis  palabra gigante dicha ("NATY" de Darle Forma 61,87): mayúscula ~95 px, blanca, resplandor suave, centrada
//            dentro de x 65-1015, bajo el mentón (en estos planos y 783-877 tapa la boca). Entra con la palabra: el
//            espaciado se cierra (lo que deja la zona: r.esp) y se enfoca y sube la opacidad en 7 cuadros (sin rebote); sale con fundido de 6. El subtítulo
//            baja debajo de ella y, si dice solo esa palabra, no se muestra.
// Subtítulo del formato (lo común de las dos referencias): chico, blanco, sombra suave, sin caja ni color ni animación
// (cambia en un cuadro), 1 línea de hasta 4 palabras, minúscula de oración, justo debajo del mentón de cada plano.
import React from "react";
import {AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame, interpolate, Easing} from "remotion";
import datos from "./datos.json";
import {ZONA} from "./zona";
import "./fuentes";

type Palabra = {w: string; t: number; t1: number};
type Plano = {t0: number; t1: number; barbilla: number; cara: number; quien: string; tipo: string};
type Recurso = {tipo: string; t0: number; t1: number; [k: string]: any};
const limpio = (x: string) => x.toLowerCase().normalize("NFD").replace(/[^a-zñ ]/g, "").trim();
const D = datos as unknown as {
  n: number; fps: number; voz_dur: number; palabras: Palabra[]; planos: Plano[]; recursos: Recurso[];
};
const F = (t: number) => Math.round(t * D.fps);
const CL = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const titulo = D.recursos.find((r) => r.tipo === "titulo");
const enfasis = D.recursos.filter((r) => r.tipo === "enfasis");

// ---------------------------------------------------------------- subtítulo
const MAX_PAL = 4, MAX_CAR = 24, PAUSA = 0.35;
const bloques = (() => {
  const desde = titulo ? titulo.hook ?? 0 : 0; // lo que dice el hook ya lo muestra el título
  const pal = D.palabras.filter((w) => w.t >= desde - 0.01);
  const b: Palabra[][] = [];
  pal.forEach((w, i) => {
    const ult = b[b.length - 1];
    const prev = pal[i - 1];
    const largo = ult ? ult.map((x) => x.w).join(" ").length + 1 + w.w.length : 0;
    const finFrase = prev && /[.?!…]$/.test(prev.w);
    const coma = prev && /,$/.test(prev.w) && ult && ult.length >= 2;
    if (!ult || ult.length >= MAX_PAL || largo > MAX_CAR || finFrase || coma || w.t - (prev?.t1 ?? 0) > PAUSA) b.push([w]);
    else ult.push(w);
  });
  return b.map((x, i) => ({
    txt: x.map((w) => w.w).join(" "),
    a: Math.max(0, F(x[0].t) - 1),
    z: Math.min(F(x[x.length - 1].t1 + 0.5), b[i + 1] ? F(b[i + 1][0].t) - 1 : Infinity, F(D.voz_dur)),
  }));
})();

const Subtitulo: React.FC = () => {
  const f = useCurrentFrame();
  const b = bloques.find((x) => f >= x.a && f < x.z);
  if (!b) return null;
  const p = D.planos.find((q) => f >= F(q.t0) && f < F(q.t1)) ?? D.planos[D.planos.length - 1];
  // la caja de cara de Vision termina en la boca: bajar un cuarto de cara más para quedar bajo el mentón
  let top = Math.min(Math.max(p.barbilla + 0.28 * p.cara + 20, ZONA.y0), ZONA.y1 - 90);
  const e = enfasis.find((r) => f >= F(r.t0) && f < F(r.t1));
  if (e) {
    if (limpio(b.txt) === limpio(e.texto)) return null;   // la palabra gigante ya lo dice
    top = Math.min(Math.max(top, e.y + e.alto + 34), ZONA.y1 - 90);
  }
  return (
    <div style={{position: "absolute", top, width: 1080, textAlign: "center", fontFamily: "Poppins", fontWeight: 600,
      fontSize: 56, lineHeight: 1.2, color: "#fff", whiteSpace: "nowrap",
      textShadow: "0 2px 10px rgba(0,0,0,0.55), 0 0 3px rgba(0,0,0,0.35)"}}>
      {b.txt}
    </div>
  );
};

// ---------------------------------------------------------------- recursos firma
const Titulo: React.FC<{r: Recurso}> = ({r}) => {
  const f = useCurrentFrame();
  const fin = F(r.t1) - F(r.t0);
  const o = interpolate(f, [fin - 8, fin], [1, 0], {...CL, easing: Easing.in(Easing.quad)});
  return (
    <div style={{position: "absolute", left: (1080 - r.ancho) / 2, top: r.y, width: r.ancho, opacity: o,
      fontFamily: "Poppins", fontWeight: 700, color: "#fff", textShadow: "0 3px 16px rgba(0,0,0,0.35)"}}>
      <div style={{fontSize: r.px1, lineHeight: 1, whiteSpace: "nowrap"}}>{r.l1}</div>
      <div style={{fontSize: r.px2, lineHeight: 0.86, marginTop: 8, color: r.color, whiteSpace: "nowrap"}}>{r.l2}</div>
    </div>
  );
};

const Marca: React.FC<{r: Recurso}> = ({r}) => (
  <div style={{position: "absolute", top: 292, width: 1080, textAlign: "center", fontFamily: "Poppins", fontWeight: 600,
    fontSize: 40, letterSpacing: 2, color: "rgba(255,255,255,0.5)", textShadow: "0 1px 6px rgba(0,0,0,0.3)"}}>
    {r.texto}
  </div>
);

// destello: 2 cuadros de color (control.md §6: transición de 1-2 cuadros, brillo <= 0,6). Mezcla normal, no "screen":
// con screen sobre una pared clara quema a blanco. Coral #FF5A4E (luminancia 0,48) a rojo: tope medido < 0,6.
const PERFIL = [0.8, 0.45];
const Destello: React.FC<{r: Recurso}> = ({r}) => {
  const f = useCurrentFrame();
  const a = PERFIL[f] ?? 0;
  if (!a) return null;
  return (
    <AbsoluteFill style={{opacity: a,
      background: `radial-gradient(ellipse 85% 65% at 40% 35%, ${r.color ?? "#FF5A4E"} 0%, #e2362b 55%, #8c1410 100%)`}} />
  );
};

// palabra gigante (Darle Forma "NATY"): r.texto, r.y (arriba de la mayúscula), r.px, r.alto (mayúscula), r.dy (de la
// caja de línea al alto de mayúscula, en em), r.x y r.ancho medidos con PIL en plan.py (fuera de los botones: x <= 888)
const Enfasis: React.FC<{r: Recurso}> = ({r}) => {
  const f = useCurrentFrame();
  const fin = F(r.t1) - F(r.t0);
  const ent = interpolate(f, [0, 7], [0, 1], {...CL, easing: Easing.out(Easing.cubic)});
  const sal = interpolate(f, [fin - 6, fin], [1, 0], CL);
  return (
    <div style={{position: "absolute", top: r.y - r.px * r.dy, left: r.x, width: r.ancho, textAlign: "center",
      fontFamily: "Poppins", fontWeight: 900, fontSize: r.px, lineHeight: 1, color: "#fbf8fa", whiteSpace: "nowrap",
      letterSpacing: `${(r.esp ?? 0) * (1 - ent)}em`, opacity: (0.25 + 0.75 * ent) * sal, filter: `blur(${5 * (1 - ent)}px)`,
      textShadow: "0 0 18px rgba(255,255,255,0.45), 0 0 42px rgba(255,255,255,0.28), 0 3px 10px rgba(0,0,0,0.35)"}}>
      {r.texto}
    </div>
  );
};

const Placa: React.FC<{r: Recurso}> = ({r}) => {
  const f = useCurrentFrame();
  const e = interpolate(f, [0, 3], [0, 1], {...CL, easing: Easing.out(Easing.cubic)});
  return (
    <AbsoluteFill style={{opacity: e}}>
      <div style={{position: "absolute", top: 640, width: 1080, textAlign: "center", fontFamily: "Poppins", fontWeight: 700,
        fontSize: 72, color: "#fff"}}>{r.nombre}</div>
      <div style={{position: "absolute", top: 770, left: 140, width: 800, height: 3, background: r.color, opacity: 0.8}} />
      <div style={{position: "absolute", top: 820, width: 1080, textAlign: "center", fontFamily: "Poppins", fontWeight: 600,
        fontSize: 52, color: "#fff"}}>{r.tesis}</div>
      <div style={{position: "absolute", top: 895, width: 1080, textAlign: "center", fontFamily: "Poppins", fontWeight: 700,
        fontSize: 58, color: r.color}}>{r.tesis2}</div>
    </AbsoluteFill>
  );
};

const Recurso: React.FC<{r: Recurso}> = ({r}) => {
  switch (r.tipo) {
    case "titulo": return <Titulo r={r} />;
    case "marca": return <Marca r={r} />;
    case "destello": return <Destello r={r} />;
    case "placa": return <Placa r={r} />;
    case "enfasis": return <Enfasis r={r} />;
    default: return null;
  }
};

// ---------------------------------------------------------------- composición
export const Estilo: React.FC = () => {
  const f = useCurrentFrame();
  const vd = F(D.voz_dur);
  // en la placa la cámara (cuadro quieto) entra ya desenfocada y oscura, al corte (Tengo un Plan: luminancia 12-22)
  const k = f >= vd ? 1 : 0;
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <AbsoluteFill style={{filter: k ? `blur(${24 * k}px) brightness(${1 - 0.75 * k})` : undefined,
        transform: k ? `scale(${1 + 0.06 * k})` : undefined}}>
        <OffthreadVideo src={staticFile("media/camara.mp4")} muted />
      </AbsoluteFill>
      {D.recursos.map((r, i) => (
        <Sequence key={i} from={F(r.t0)} durationInFrames={Math.max(1, F(r.t1) - F(r.t0))}>
          <Recurso r={r} />
        </Sequence>
      ))}
      <Subtitulo />
    </AbsoluteFill>
  );
};
