// T3 · variantes locales de comunes (anotadas en LEEME.md):
// <PlanoCompletoCapas>: como <PlanoCompleto> pero con una capa `detras` entre el cuadro y Persona recortada, con
//   paralaje propio (`paralaje` 0-1 del zoom), para poner algo detrás del pelo a pantalla completa (el calendario de E15).
//   Look natural (03/10): sin luces (el prop `luces` no hace nada); cuadro y Persona con el mismo zoom (alineados al píxel).
// <Particulas>: polvo de luz lila y magenta local a un gráfico (`zona`), que deriva y titila.
// vidrioOscuro(): el vidrio #19103E con borde lila con brillo, bisel, halo y sombra (el del panel de T2).
// GLIFO_TAREA: glifos de guion, edición, campaña y estrategia (los mismos trazos que el panel de T2).
import React from "react";
import {AbsoluteFill, Img, staticFile} from "remotion";
import {SN, n4} from "../../comunes";

const CAJA: React.CSSProperties = {position: "absolute", left: (1080 - 1080 * SN) / 2, top: 0, width: 1080 * SN, height: 1920};

export const PlanoCompletoCapas: React.FC<{f: number; f0: number; zoom?: number; origen?: {x: number; y: number}; luces?: number; paralaje?: number; detras?: React.ReactNode; delante?: React.ReactNode; deriva?: number}> = ({f, f0, zoom = 1, origen = {x: 540, y: 760}, paralaje = 0.6, detras, delante, deriva = 0}) => {
  // vuelta 3: deriva (derivaCamara de comunes) como en PlanoCompleto: escala alrededor de los ojos de la IMAGEN (540,615)
  const der: React.CSSProperties = {position: "absolute", inset: 0, transform: `scale(${1 + deriva})`, transformOrigin: `540px ${615 * SN}px`};
  const n = n4(f0, f);
  const o = `${origen.x}px ${origen.y}px`;
  const kT = 1 + (zoom - 1) * paralaje;
  return (
    <AbsoluteFill style={{background: "#000"}}>
      <div style={{position: "absolute", inset: 0, transform: `scale(${zoom})`, transformOrigin: o}}>
        <div style={der}><Img src={staticFile(`v2/cuadro/${n}.jpg`)} style={CAJA} /></div>
      </div>
      <div style={{position: "absolute", inset: 0, transform: `scale(${kT})`, transformOrigin: o}}>{detras}</div>
      <div style={{position: "absolute", inset: 0, transform: `scale(${zoom})`, transformOrigin: o}}>
        <div style={der}><Img src={staticFile(`v2/persona/${n}.webp`)} style={{...CAJA, height: 1780 * SN}} /></div>
      </div>
      {delante}
    </AbsoluteFill>
  );
};

// polvo de luz LOCAL (vuelta 2, look natural): solo alrededor del gráfico que lo lleva (`zona` en px del contenedor),
// más denso cerca del centro de la zona y apagado en los bordes; nunca parejo sobre el cuarto.
const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
export const Particulas: React.FC<{f: number; zona: {x: number; y: number; w: number; h: number}; n?: number; fuerza?: number}> = ({f, zona, n = 14, fuerza = 1}) => (
  <div style={{position: "absolute", left: 0, top: 0, pointerEvents: "none"}}>
    {Array.from({length: n}, (_, i) => {
      const v = 0.3 + rnd(i + 7) * 0.6;
      const r = 1.4 + rnd(i + 90) * 2.6;
      const fase = rnd(i + 13) * 6.28;
      const px = rnd(i) * zona.w;
      const py = ((rnd(i + 50) * zona.h - f * v * 1.2) % zona.h + zona.h) % zona.h;
      const borde = Math.sin((Math.PI * px) / zona.w) * Math.sin((Math.PI * py) / zona.h);
      const tit = 0.35 + 0.65 * Math.max(0, Math.sin(f / (5 + v * 4) + fase));
      const col = rnd(i + 21) > 0.65 ? "255,150,230" : "206,184,255";
      return <div key={i} style={{position: "absolute", left: zona.x + px + Math.sin(f / 23 + fase) * 8, top: zona.y + py, width: r * 2, height: r * 2, borderRadius: "50%", background: `rgba(${col},0.95)`, boxShadow: `0 0 ${r * 4}px rgba(${col},0.8)`, opacity: tit * fuerza * 0.85 * borde}} />;
    })}
  </div>
);

/** vidrio oscuro con borde lila con brillo, bisel, halo y sombra; `fuerza` escala halo y sombra */
export const vidrioOscuro = (fuerza = 1, radio = 22): React.CSSProperties => ({
  borderRadius: radio,
  background: "linear-gradient(160deg, rgba(64,40,138,0.93) 0%, rgba(36,22,82,0.94) 52%, rgba(22,13,50,0.96) 100%)",
  border: "1.5px solid rgba(200,178,255,0.66)",
  boxShadow: `inset 0 1.5px 0 rgba(255,255,255,0.34), inset 0 -3px 6px rgba(0,0,0,0.4), inset 0 0 18px rgba(150,110,255,0.18), 0 0 ${46 * fuerza}px rgba(124,77,255,${0.42 * fuerza}), 0 ${26 * fuerza}px ${56 * fuerza}px rgba(0,0,0,0.6)`,
});

/** reflejo del borde de arriba del vidrio (va como hijo absoluto) */
export const Reflejo: React.FC<{radio?: number}> = ({radio = 22}) => (
  <div style={{position: "absolute", inset: 0, borderRadius: radio, background: "linear-gradient(175deg, rgba(255,255,255,0.16) 0%, rgba(255,255,255,0.04) 26%, rgba(255,255,255,0) 45%)", pointerEvents: "none"}} />
);

export const GLIFO_TAREA = [
  "M7 3h7l5 5v13H7z M14 3v5h5 M10 12h6 M10 16h6",
  "M6 6m-3 0a3 3 0 1 0 6 0a3 3 0 1 0 -6 0 M6 18m-3 0a3 3 0 1 0 6 0a3 3 0 1 0 -6 0 M8.6 7.6 L20 18 M8.6 16.4 L20 6",
  "M3 10v4h4l6 4V6L7 10z M16 9a4 4 0 0 1 0 6 M18.5 7a7 7 0 0 1 0 10",
  "M5 6m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M19 6m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M12 18m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M7 6h10 M6 8l5 8 M18 8l-5 8",
];
export const GlifoTarea: React.FC<{k: number; tam: number; color?: string; trazo?: number}> = ({k, tam, color = "#fff", trazo = 1.9}) => (
  <svg width={tam} height={tam} viewBox="0 0 24 24" style={{display: "block", overflow: "visible"}}>
    <path d={GLIFO_TAREA[k]} fill="none" stroke={color} strokeWidth={trazo} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);
