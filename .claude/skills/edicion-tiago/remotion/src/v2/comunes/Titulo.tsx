// Comunes v2 · Título gigante (1 o 2 líneas en Anton) con rótulo mono arriba.
// Entra: cada línea sube dentro de una máscara en 4 cuadros (desenfoque 10 -> 0, la 2.ª línea 2 cuadros después) y el
// rótulo aparece en 4 cuadros. Va con empujon(f, entra) como empuje del <PlanoAbierto> (golpe de cámara de 8 cuadros).
// Sale (si se da `sale`): se disuelve letra por letra con desenfoque (22 px), sube y se agranda, en 7 cuadros; para tapar
// un corte, sale = corte - 3 (el pico del desenfoque cae en el corte).
// Ancho: si no se da `tamano`, el cuerpo se calcula con anchos.json para que la línea más larga ocupe `ancho` (0,95 =
// 95 % de 1080) a escala 1; dentro del plano abierto lo de detrás se agranda 1 + 0,6 x empuje.
// Uso: <PlanoAbierto ... empuje={empujon(f, 16)} detras={<TituloGigante f={f} entra={16} sale={36} rotulo="ME HA PERMITIDO" lineas={["ESCALAR"]} />} />
import React from "react";
import {Easing, interpolate} from "remotion";
import anchos from "../../anchos.json";
import {C, ss} from "./base";
import {MONO} from "./fuentes";

/** entrada pareja (cuadrática): la más rápida de las OUT de base.ts dejaba el título entero en 1-2 cuadros (crítico 04/10) */
const SUAVE = Easing.bezier(0.5, 1, 0.89, 1);

const ANTON = (anchos as unknown as Record<string, Record<string, number>>)["Anton 400"];
/** ancho en px de un texto en Anton (sin kerning) */
export const anchoAnton = (txt: string, tamano: number, espaciado = 0) => [...txt].reduce((a, ch) => a + (ANTON[ch] ?? 0.5) * tamano + espaciado, 0);

/** empujón de cámara del título: golpe de `golpe` en 8 cuadros desde `entra` + deriva lenta de `deriva` desde `derivaDesde` */
export const empujon = (f: number, entra: number, {golpe = 0.045, deriva = 0.025, derivaDesde = 0, derivaDur = 46} = {}) =>
  interpolate(f, [entra, entra + 8], [0, golpe], {...C, easing: SUAVE}) + deriva * ss(Math.min(1, Math.max(0, (f - derivaDesde) / derivaDur)));

export type TituloProps = {
  f: number;
  entra: number;
  sale?: number;
  rotulo?: string;
  lineas: string[];
  /** borde de arriba de la 1.ª línea (px) */
  top?: number;
  tamano?: number;
  ancho?: number;
  espaciado?: number;
  /** fuente del rótulo: "mono" (JetBrains Mono) o "poppins" (la de la v2) */
  rotuloFuente?: "mono" | "poppins";
  degrade?: string;
};

const DEGRADE = "linear-gradient(180deg, #FFFFFF 0%, #EDE6FA 38%, #C2A7E1 78%, rgba(160,130,215,0.55) 100%)";

export const TituloGigante: React.FC<TituloProps> = ({f, entra, sale, rotulo, lineas, top = 340, tamano, ancho = 0.95, espaciado = 4, rotuloFuente = "mono", degrade = DEGRADE}) => {
  if (f < entra) return null;
  const larga = lineas.reduce((a, l) => (anchoAnton(l, 100, espaciado) > anchoAnton(a, 100, espaciado) ? l : a), lineas[0]);
  const t = tamano ?? Math.floor((1080 * ancho - espaciado * larga.length) / (anchoAnton(larga, 100) / 100));
  const alto = Math.round(t * (262 / 284));
  const vs = sale === undefined ? 0 : interpolate(f, [sale, sale + 7], [0, 1], C);
  if (vs >= 1) return null;
  const rot: React.CSSProperties =
    rotuloFuente === "mono"
      ? {fontFamily: MONO, fontWeight: 500, fontSize: 28, letterSpacing: "0.34em", color: "rgba(222,210,248,0.9)"}
      : {fontFamily: "Poppins", fontWeight: 600, fontSize: 26, letterSpacing: "0.32em", color: "rgba(214,202,240,0.85)"};
  const letra: React.CSSProperties = {fontFamily: "Anton", fontSize: t, lineHeight: `${alto}px`, letterSpacing: espaciado, display: "inline-block", background: degrade, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent"};
  return (
    <>
      {rotulo ? (
        <div style={{position: "absolute", top: top - 40, width: 1080, textAlign: "center", ...rot, opacity: interpolate(f, [entra + 2, entra + 6], [0, 1], C) * (1 - interpolate(vs, [0, 0.4], [0, 1], C)), filter: vs > 0 ? `blur(${vs * 10}px)` : undefined}}>
          {rotulo}
        </div>
      ) : null}
      {lineas.map((linea, li) => {
        const u = interpolate(f, [entra + li * 2, entra + li * 2 + 5], [0, 1], {...C, easing: SUAVE});
        return (
          <div key={li} style={{position: "absolute", top: top + li * alto * 0.96, left: 0, width: 1080, height: alto, overflow: sale === undefined ? "hidden" : u < 1 ? "hidden" : "visible"}}>
            <div style={{transform: `translateY(${(1 - u) * alto}px) scale(${1.06 - 0.06 * u})`, filter: `blur(${(1 - u) * 12}px) drop-shadow(0 0 28px rgba(170,130,255,${0.45 * (1 - vs)}))`, textAlign: "center"}}>
              {sale === undefined ? (
                <span style={letra}>{linea}</span>
              ) : (
                [...linea].map((ch, i) => {
                  // se disuelve de los bordes hacia el centro, 2 cuadros de escalonado
                  const n = linea.length;
                  const d = (1 - Math.abs(i - (n - 1) / 2) / ((n - 1) / 2 || 1)) * 2 + li;
                  const v = ss(interpolate(f, [sale + d, sale + d + 5], [0, 1], C));
                  return (
                    <span key={i} style={{...letra, opacity: 1 - v, filter: v > 0 ? `blur(${v * 22}px)` : undefined, transform: v > 0 ? `translateY(${-v * 36}px) scale(${1 + 0.28 * v})` : undefined}}>
                      {ch}
                    </span>
                  );
                })
              )}
            </div>
          </div>
        );
      })}
    </>
  );
};
