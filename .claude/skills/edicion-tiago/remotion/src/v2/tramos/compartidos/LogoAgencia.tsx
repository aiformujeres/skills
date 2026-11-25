// Compartidos v2 · LogoAgencia (C9, hecho en T5): wordmark AGENCIA PROVISORIO en 3D (Heroe3D de comunes: Anton extruido,
// cara clara con clearcoat, lados violeta metal, luz real) arriba de la cabeza, como el logo MÁQUINA DE EDIÇÃO IA de
// Tiago (02 30,40; 08 28,2-30,13; 10 25,73-27,03). Reemplazar el texto por el logo real de Persona cuando llegue.
//   - entra en `durEntra` cuadros (6): desenfoque 8 -> 0, giro rotateY `giroDesde` -> 0 (grados), escala 0,9 -> 1, fundido
//   - un brillo (luz blanca de three) lo cruza de izquierda a derecha en `brilloDur` cuadros desde `brillo`
//   - halo violeta detrás, línea mono `bajada` debajo (null = sin), vaivén lento del giro (flota)
//   - sale en 4 cuadros desde `sale`: desenfoque 0 -> 12, sube 14 px, crece 6 %, fundido
// Se monta SOLO cuando se ve (cada muestra del <Desenfoque> abre un WebGL): ponelo FUERA del <Desenfoque> (encima de
// Persona; el desenfoque de la entrada ya es CSS). Render con --gl=angle.
// Posición por defecto LOGO_POS = (540, 372, ancho 580). Medido en render (T5, 2026-10-03): las letras 3D miden
// ~1,08 × ancho de largo y PROPORCION (0,32) × ancho de alto -> x ~227-853, y ~279-465 (dentro de la zona segura
// y >= 270 aun con el golpe de cámara de T5), bajada mono en ~475-495, justo sobre la coronilla del plano abierto
// (y ~490-500). T4 y T5 usan la misma, así el logo de T4 (E20, entra 845) sigue igual en el corte 924.
// Uso:
//   import {LogoAgencia} from "../compartidos/LogoAgencia";
//   <LogoAgencia f={g} entra={845} brillo={851} />                         // T4 E20 (queda puesto; T5 lo saca en 973)
//   <LogoAgencia f={g} entra={1131} durEntra={5} giroDesde={-20} brillo={1149} escala={1 + 0.6 * empuje} />  // T5 E25
//   x, y, ancho por props: PlacaFinal los anima para llevarlo al centro.
import React from "react";
import {interpolate} from "remotion";
import {C, MONO, OUT, ss} from "../../comunes";
import {Heroe3D} from "../../comunes/Heroe3D";

export type LogoAgenciaProps = {
  f: number;
  /** empieza a entrar (sin animación si ya pasó hace más de durEntra) */
  entra: number;
  /** sale en 4 cuadros desde acá */
  sale?: number;
  /** cuadro en que el brillo empieza a cruzar (por defecto entra + 6) */
  brillo?: number;
  brilloDur?: number;
  /** cada cuántos cuadros vuelve a cruzar (0 = una vez) */
  brilloCada?: number;
  /** centro de las letras, en px de pantalla */
  x?: number;
  y?: number;
  /** ancho nominal en px (580: las letras miden ~626 x 186; con la bajada el bloque mide ~216 px de alto) */
  ancho?: number;
  durEntra?: number;
  /** grados de rotateY al entrar (25 en T4, -20 cuando vuelve en T5) */
  giroDesde?: number;
  bajada?: string | null;
  /** escala extra alrededor de su centro (p. ej. el golpe de cámara) */
  escala?: number;
  /** origen de `escala` (por defecto su centro) */
  origen?: {x: number; y: number};
  texto?: string;
  flota?: boolean;
};

const ESP = "   "; // espaciado del wordmark (3 espacios finos de Anton entre letras)
export const WORDMARK = "AGENCIA".split("").join(ESP);
/** alto real de las letras 3D / `ancho` (medido en render: 209 px con ancho 635, 220 px con 700) */
export const PROPORCION = 0.32;
/** posición por defecto (arriba de la cabeza en el plano abierto); PlacaFinal arranca de acá */
export const LOGO_POS = {x: 540, y: 372, ancho: 580};

export const LogoAgencia: React.FC<LogoAgenciaProps> = ({
  f, entra, sale, brillo, brilloDur = 10, brilloCada = 0, x = LOGO_POS.x, y = LOGO_POS.y, ancho = LOGO_POS.ancho, durEntra = 6, giroDesde = 25,
  bajada = "AGENCIA DE ANUNCIOS", escala = 1, origen, texto = WORDMARK, flota = true,
}) => {
  if (f < entra) return null;
  const vs = sale === undefined ? 0 : interpolate(f, [sale, sale + 4], [0, 1], C);
  if (vs >= 1) return null;
  const e = interpolate(f, [entra, entra + durEntra], [0, 1], {...C, easing: OUT});
  // lienzo: las letras ocupan el 86 % del ancho; alto con aire para el giro y el bisel
  const W = Math.round(ancho / 0.86);
  const H = Math.round(W * 0.36);
  // brillo: cruza de 0,3 a 1,15 en brilloDur; después vuelve despacio a 0,3 (la luz de reposo, apenas a la izquierda)
  const b0 = brillo ?? entra + 6;
  let d = f - b0;
  if (brilloCada > 0 && d > brilloCada) d = d % brilloCada;
  let barrido = 0.3 + 0.04 * Math.sin(f / 17);
  if (d >= 0 && d <= brilloDur) barrido = 0.3 + 0.85 * ss(d / brilloDur);
  else if (d > brilloDur && d <= brilloDur + 16) barrido = 1.15 - 0.85 * ss((d - brilloDur) / 16);
  const giroY = ((giroDesde * (1 - e)) * Math.PI) / 180 + (flota ? 0.07 * Math.sin(f / 19) : 0);
  const giroX = -0.06 + (flota ? 0.035 * Math.sin(f / 27 + 1) : 0);
  const blur = 8 * (1 - e) + 12 * vs;
  const op = Math.min(1, e * 2) * (1 - vs);
  const k = escala * (1 + 0.06 * ss(vs));
  const o = origen ?? {x, y};
  // halo: se prende con la entrada y late con el brillo
  const pb = d >= 0 && d <= brilloDur + 6 ? Math.sin((Math.PI * d) / (brilloDur + 6)) : 0;
  const altoLetras = ancho * PROPORCION;
  return (
    <div style={{position: "absolute", inset: 0, pointerEvents: "none", transform: `translateY(${-14 * vs}px) scale(${k})`, transformOrigin: `${o.x}px ${o.y}px`, opacity: op, filter: blur > 0.05 ? `blur(${blur}px)` : undefined}}>
      <div style={{position: "absolute", left: x - ancho * 0.62, top: y - altoLetras * 1.1, width: ancho * 1.24, height: altoLetras * 2.2, borderRadius: "50%", background: "radial-gradient(ellipse at 50% 50%, rgba(139,92,255,0.42), rgba(139,92,255,0) 68%)", opacity: 0.75 + 0.25 * pb}} />
      <Heroe3D texto={texto} ancho={W} alto={H} giroY={giroY} giroX={giroX} barrido={barrido} entrada={0.75 + 0.25 * e} ocupa={0.86} profundidad={0.36} cara="#F1EBFF" lado="#7B4DFF"
        style={{position: "absolute", left: x - W / 2, top: y - H / 2}} />
      {bajada ? (
        <div style={{position: "absolute", left: x - 400, width: 800, top: y + altoLetras * 0.5 + 10, textAlign: "center", fontFamily: MONO, fontWeight: 500, fontSize: Math.round(ancho * 0.034), letterSpacing: "0.42em", paddingLeft: "0.42em", color: "rgba(214,198,255,0.92)", textShadow: "0 0 14px rgba(139,92,255,0.75), 0 2px 8px rgba(0,0,0,0.7)", opacity: interpolate(f, [entra + 2, entra + durEntra + 2], [0, 1], C)}}>
          {bajada}
        </div>
      ) : null}
    </div>
  );
};
