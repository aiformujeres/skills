import React from "react";
import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, Easing, staticFile, useCurrentFrame} from "remotion";
import datos from "./datos.json";

// Estilo Jonatan Loidi (análisis 2026-10-15). Tiempos en cuadros a 60 fps, salen de scripts/datos.py (plan.py del video).
type Sub = {a: number; b: number; txt: string; color: string; y?: number};
type Tipeo = {a: number; b: number; txt: string; y?: number};
type Plano = {a: number; b: number; s: number; oy: number; desde: number};
type Palabra = {txt: string; f: number};
type Broll = {a: number; b: number; src: string; tipo: string; desde: number; z0: number; z1: number; fx: number; fy: number; entra: string; luz: number};

const SUB_Y = datos.sub_y; // centro del subtítulo (Loidi: 750-865)
const SUB_PX = 63; // Montserrat: mayúscula de 44 px
const TIPEO_PX = 108; // Oswald: mayúscula de ~84 px (Loidi 69-89, llega a 2 renglones hasta x 1015)
const ZOOM_S = 0.02, ZOOM_MAX = 1.1; // empuje lento dentro de cada plano de Manu (v5 con 0,026 midió 6,8 %/s; Loidi 4-6)
const LETRAS_POR_CUADRO = 0.5; // 30 letras por segundo

const GRANDE_PX = 150; // Oswald: mayúscula de ~121 px (Dac3cisRJ2X "TU VALOR." 124)
const ENF_PX = [76, 106]; // énfasis en 2 renglones, el segundo x1,4 (DaXwezaRq-x 49 / 70 px de mayúscula)

const GRADO = "saturate(0.85) contrast(0.92)"; // b-roll: menos saturado, como el escenario oscuro de Loidi
const sombra = "0 2px 4px rgba(0,0,0,0.6), 0 0 16px rgba(0,0,0,0.55), 0 0 2px rgba(0,0,0,0.5)"; // más oscura que en París: la remera blanca de Manu queda detrás del subtítulo

const Subtitulo: React.FC<{s: Sub}> = ({s}) => (
  <AbsoluteFill>
    <div
      style={{
        position: "absolute", left: 65, right: 65, top: (s.y ?? SUB_Y) - SUB_PX * 0.6, textAlign: "center",
        fontFamily: "Montserrat", fontWeight: 700, fontSize: SUB_PX, lineHeight: 1.2, color: s.color,
        textShadow: sombra, whiteSpace: "nowrap",
      }}
    >
      {s.txt}
    </div>
  </AbsoluteFill>
);

const Tipeado: React.FC<{t: Tipeo}> = ({t}) => {
  const f = useCurrentFrame();
  const n = Math.min(t.txt.length, Math.floor(f * LETRAS_POR_CUADRO) + 1);
  const cursorVisible = n < t.txt.length || Math.floor(f / 15) % 2 === 0;
  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute", left: 65, right: 65, top: (t.y ?? SUB_Y) - TIPEO_PX * 0.62, textAlign: "center",
          fontFamily: "Oswald", fontWeight: 700, fontSize: TIPEO_PX, lineHeight: 1.08, color: "#FBFBFD",
          textShadow: sombra, letterSpacing: 1,
        }}
      >
        {t.txt.slice(0, n)}
        <span
          style={{
            display: "inline-block", width: TIPEO_PX * 0.42, height: TIPEO_PX * 0.82, marginLeft: 6,
            verticalAlign: "-0.06em", background: "#FBFBFD", opacity: cursorVisible ? 1 : 0, boxShadow: sombra,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};

// Plano de la persona: recorte digital (s) anclado arriba según la cámara (oy) + empuje lento
const PlanoVideo: React.FC<{p: Plano}> = ({p}) => {
  const f = useCurrentFrame();
  const dur = p.b - p.a;
  const z = Math.min(1 + ZOOM_S * (dur / 60), ZOOM_MAX);
  const escala = p.s * interpolate(f, [0, dur], [1, z], {extrapolateRight: "clamp"});
  return (
    <AbsoluteFill style={{transform: `scale(${escala})`, transformOrigin: `50% ${p.oy * 100}%`}}>
      <OffthreadVideo src={staticFile("base_color.mp4")} startFrom={p.desde} muted />
    </AbsoluteFill>
  );
};

const Persona: React.FC = () => (
  <>
    {(datos.planos as Plano[]).map((p, i) => (
      <Sequence key={`p${i}`} from={p.a} durationInFrames={p.b - p.a}>
        <PlanoVideo p={p} />
      </Sequence>
    ))}
  </>
);

// Palabra remate sola, grande, en el lugar del subtítulo: entra con escala y opacidad en 6 cuadros, sin rebote (control.md §10)
const Grande: React.FC<{txt: string}> = ({txt}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, 6], [0, 1], {extrapolateRight: "clamp", easing: Easing.out(Easing.cubic)});
  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute", left: 65, right: 65, top: SUB_Y - GRANDE_PX * 0.62, textAlign: "center",
          fontFamily: "Oswald", fontWeight: 700, fontSize: GRANDE_PX, lineHeight: 1.08, color: "#FBFBFD",
          textShadow: sombra, letterSpacing: 1, opacity: p, transform: `scale(${0.84 + 0.16 * p})`,
        }}
      >
        {txt}
      </div>
    </AbsoluteFill>
  );
};

// Énfasis: mayúscula condensada que aparece palabra por palabra con la voz, 2 renglones (el segundo más grande)
const Enfasis: React.FC<{renglones: Palabra[][]}> = ({renglones}) => {
  const f = useCurrentFrame();
  const alto = ENF_PX[0] * 1.05 + ENF_PX[1] * 1.05;
  return (
    <AbsoluteFill>
      <div style={{position: "absolute", left: 65, right: 65, top: SUB_Y - alto / 2, textAlign: "center"}}>
        {renglones.map((r, k) => (
          <div key={k} style={{fontFamily: "Oswald", fontWeight: 700, fontSize: ENF_PX[k], lineHeight: 1.05, color: "#FBFBFD", textShadow: sombra, letterSpacing: 1}}>
            {r.map((w, j) => (
              <span key={j} style={{opacity: f >= w.f ? 1 : 0}}>{(j ? " " : "") + w.txt}</span>
            ))}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// v3 (2026-10-19): imagen con fundido corto y empuje lento. Entra en F cuadros desde a; sale en F cuadros desde b
// (debajo ya está la toma siguiente). Si la sigue otra imagen, se queda entera y la nueva entra encima.
const F = (datos as {fundido?: number}).fundido ?? 8;
const SALIDA = 4; // la imagen se va en 4 cuadros: casi seco, sin Manu transparente encima (juez v3, 43 s)
const Imagen: React.FC<{p: Broll; dur: number; sale: boolean}> = ({p, dur, sale}) => {
  const f = useCurrentFrame();
  const op = Math.min(
    interpolate(f, [0, F], [0, 1], {extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.quad)}),
    sale ? interpolate(f, [dur - F, dur - F + SALIDA], [1, 0], {extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.quad)}) : 1,
  );
  const escala = interpolate(f, [0, dur], [p.z0, p.z1], {extrapolateRight: "clamp"});
  return (
    <AbsoluteFill style={{opacity: op}}>
      <AbsoluteFill style={{transform: `scale(${escala})`, transformOrigin: `${p.fx * 100}% ${p.fy * 100}%`, filter: `brightness(${p.luz * 0.9}) ${GRADO}`}}>
        <Img src={staticFile(p.src)} style={{width: 1080, height: 1920, objectFit: "cover"}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Loidi: React.FC = () => {
  const brolls = datos.broll as Broll[];
  const g = datos.grande as {a: number; b: number; txt: string} | null; // null si plan.py no tiene GRANDE
  const e = datos.enfasis as {a: number; b: number; renglones: Palabra[][]} | null; // null si no tiene ENF
  return (
    <AbsoluteFill style={{backgroundColor: "black"}}>
      <Persona />
      {(datos.oscuro as {a: number; b: number; luz: number}[]).map((o, i) => (
        <Sequence key={`o${i}`} from={o.a} durationInFrames={o.b - o.a}>
          <AbsoluteFill style={{backgroundColor: "black", opacity: 1 - o.luz}} />
        </Sequence>
      ))}
      {brolls.map((p, i) => {
        const sig = brolls[i + 1];
        const pegada = sig && sig.a === p.b;
        const dur = p.b - p.a + F;
        return (
          <Sequence key={i} from={p.a} durationInFrames={dur}>
            <Imagen p={p} dur={dur} sale={!pegada} />
          </Sequence>
        );
      })}
      {(datos.subs as Sub[]).map((s, i) => (
        <Sequence key={`s${i}`} from={s.a} durationInFrames={s.b - s.a}>
          <Subtitulo s={s} />
        </Sequence>
      ))}
      {(datos.tipeos as Tipeo[]).map((t, i) => (
        <Sequence key={`t${i}`} from={t.a} durationInFrames={t.b - t.a}>
          <Tipeado t={t} />
        </Sequence>
      ))}
      {g && (
        <Sequence from={g.a} durationInFrames={g.b - g.a}>
          <Grande txt={g.txt} />
        </Sequence>
      )}
      {e && (
        <Sequence from={e.a} durationInFrames={e.b - e.a}>
          <Enfasis renglones={e.renglones} />
        </Sequence>
      )}
    </AbsoluteFill>
  );
};
