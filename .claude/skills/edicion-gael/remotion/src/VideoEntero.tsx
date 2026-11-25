// VideoEntero: el video entero, las escenas de escenas3d/indice.ts unidas por un viaje CONTINUO (el ensamble aprobado).
// En cada corte las dos escenas se ven juntas durante el viaje, una al lado de la otra como dos lugares del mismo mundo,
// y la cámara las recorre con una curva suave (seno: arranca y frena en 0). Un corte seco con barrido corto se siente
// "todo super acelerado más que algo fluido".
// Cada escena es una caja de 1080 x 1920 con su fondo; la de salida y la de entrada quedan pegadas por el borde (con un
// fundido corto en la costura). "adentro"/"afuera": la siguiente nace del centro / la anterior se achica dentro de ella.
// Fuera de su tiempo, cada escena queda quieta en su primer (o último) cuadro. Las escenas reciben entra/sale "nada".
import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import {C, FPS, clamp01, smooth} from "./sis";
import {Dir, SinVinetaCtx, TiempoCtx, Vineta} from "./kit3d";
import {ESCENAS, Escena, VINETA_BAJA} from "./escenas3d/indice";

const MEDIO = {h: 8, v: 10, z: 8}; // cuadros a cada lado del corte que dura el viaje (16 / 20 / 16 en total)
const ZOOM = 4;
const COSTURA = 70; // px del fundido en el borde que da a la otra escena
const W = 1080, H = 1920, OX = 540, OY = 759;
const eSeno = (u: number) => 0.5 - 0.5 * Math.cos(Math.PI * clamp01(u));
const VEC: Record<string, [number, number]> = {izq: [-1, 0], der: [1, 0], arriba: [0, -1], abajo: [0, 1]};
const medioDe = (d: Dir) => (d === "adentro" || d === "afuera" ? MEDIO.z : VEC[d] && VEC[d][0] ? MEDIO.h : MEDIO.v);

// máscara con fundido solo en el lado que da a la otra escena (lado = vector hacia la otra escena)
const mascara = (lado: [number, number]) => {
  const ang = lado[0] > 0 ? "to right" : lado[0] < 0 ? "to left" : lado[1] > 0 ? "to bottom" : "to top";
  const largo = lado[0] ? W : H;
  const p = (100 * (largo - COSTURA)) / largo;
  return `linear-gradient(${ang}, #000 0%, #000 ${p.toFixed(2)}%, transparent 100%)`;
};

const Caja: React.FC<{e: Escena; t: number; estilo?: React.CSSProperties; blur?: [number, number]; id: string}> = ({e, t, estilo, blur, id}) => {
  const conBlur = blur && blur[0] + blur[1] > 0.5;
  return (
    <AbsoluteFill style={{...estilo, filter: conBlur ? `url(#${id})` : undefined, transformOrigin: `${OX}px ${OY}px`}}>
      {conBlur && (
        <svg width={0} height={0} style={{position: "absolute"}}>
          <filter id={id} x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation={`${blur![0].toFixed(1)} ${blur![1].toFixed(1)}`} /></filter>
        </svg>
      )}
      <TiempoCtx.Provider value={t}>
        <e.comp ini={e.ini} fin={e.fin} entra="nada" sale="nada" />
      </TiempoCtx.Provider>
    </AbsoluteFill>
  );
};

// borde suave de la capa chica (k = 1: sin máscara, ocupa toda la pantalla)
const borde = (k: number) => {
  const g = 0.7 + 2.5 * k * k;
  return `radial-gradient(ellipse ${(W * g).toFixed(0)}px ${(H * g).toFixed(0)}px at ${OX}px ${OY}px, #000 0%, #000 60%, transparent 100%)`;
};
// fondo, una sola viñeta encima de todo; en los tramos de VINETA_BAJA (indice.ts) baja (rampa por defecto: 0,15 s de cada lado)
const opVineta = (t: number) =>
  VINETA_BAJA.reduce((op, v) => {
    const [ra, rb] = v.rampa ?? [0.15, 0.15];
    return op * (1 - v.k * smooth(v.desde, v.desde + ra, t) * (1 - smooth(v.hasta - rb, v.hasta, t)));
  }, 1);
const Marco: React.FC<{t: number; children: React.ReactNode}> = ({t, children}) => (
  <AbsoluteFill style={{background: C.fondo, overflow: "hidden"}}>
    <SinVinetaCtx.Provider value={true}>{children}</SinVinetaCtx.Provider>
    <AbsoluteFill style={{opacity: opVineta(t)}}><Vineta /></AbsoluteFill>
  </AbsoluteFill>
);

export const VideoEntero: React.FC = () => {
  const F = useCurrentFrame();
  const t = F / FPS;
  // ¿estamos en el viaje de algún corte?
  for (let i = 0; i < ESCENAS.length - 1; i++) {
    const a = ESCENAS[i], b = ESCENAS[i + 1], c = b.desde, d = a.sale, m = medioDe(d);
    if (F < c - m || F >= c + m) continue;
    const u = (F - (c - m) + 0.5) / (2 * m);
    const k = eSeno(u);
    const vel = (eSeno(u + 0.5 / (2 * m)) - eSeno(u - 0.5 / (2 * m))); // fracción del viaje en un cuadro
    const tA = Math.min(t, a.fin - 1 / FPS), tB = Math.max(t, b.ini);
    if (d === "adentro" || d === "afuera") {
      // adentro: la cámara entra en A y B nace del centro (encima). afuera: A se achica dentro de B (A encima)
      const sA = d === "adentro" ? Math.pow(ZOOM, k) : Math.pow(ZOOM, -k);
      const sB = d === "adentro" ? Math.pow(ZOOM, k - 1) : Math.pow(ZOOM, 1 - k);
      const bz = Math.min(10, vel * 2 * m * 2.2);
      const opB = d === "adentro" ? smooth(0.2, 0.62, u) : 1;
      const opA = d === "adentro" ? 1 - smooth(0.45, 0.85, u) : 1 - smooth(0.38, 0.8, u);
      const mz = d === "adentro" ? {maskImage: borde(k), WebkitMaskImage: borde(k)} : {};
      const ma = d === "afuera" ? {maskImage: borde(1 - k), WebkitMaskImage: borde(1 - k)} : {};
      const capaA = <Caja key="a" id="pzA" e={a} t={tA} estilo={{transform: `scale(${sA})`, opacity: opA, ...ma}} blur={[bz, bz]} />;
      const capaB = <Caja key="b" id="pzB" e={b} t={tB} estilo={{transform: `scale(${sB})`, opacity: opB, ...mz}} blur={[bz, bz]} />;
      return <Marco t={t}>{d === "adentro" ? [capaA, capaB] : [capaB, capaA]}</Marco>;
    }
    const v = VEC[d];
    const L = v[0] ? W : H;
    const xA = v[0] * L * k, yA = v[1] * L * k;
    const xB = v[0] * L * (k - 1), yB = v[1] * L * (k - 1);
    const px = vel * L; // px por cuadro
    const bl: [number, number] = [Math.min(36, Math.abs(v[0]) * px * 0.16), Math.min(36, Math.abs(v[1]) * px * 0.16)];
    const mA = mascara([-v[0], -v[1]] as [number, number]); // B queda del lado contrario al movimiento
    const mB = mascara([v[0], v[1]] as [number, number]);
    return (
      <Marco t={t}>
        <Caja id="pA" e={a} t={tA} blur={bl} estilo={{transform: `translate(${xA}px,${yA}px)`, maskImage: mA, WebkitMaskImage: mA}} />
        <Caja id="pB" e={b} t={tB} blur={bl} estilo={{transform: `translate(${xB}px,${yB}px)`, maskImage: mB, WebkitMaskImage: mB}} />
      </Marco>
    );
  }
  const e = ESCENAS.find((q) => F < q.hasta) ?? ESCENAS[ESCENAS.length - 1];
  return (
    <Marco t={t}>
      <Caja id="p0" e={e} t={t} />
    </Marco>
  );
};
