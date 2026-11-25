// T1 · variante de TituloGigante (comunes/Titulo.tsx) para CLIENTES. Vuelta 5 (crítica final 48, arreglo 4: el título
// aparecía entero en 1-2 cuadros, f189,5 -> f190,5). La salida es la misma de comunes (letras que se disuelven de los bordes
// al centro); cambia solo la entrada:
//   - máscara de abajo hacia arriba (borde con 28 px de degradé), no un deslizamiento de todo el alto;
//   - la palabra sube 40 px y su desenfoque VERTICAL baja de 12 a 0 px (filtro SVG feGaussianBlur "0 s");
//   - el rótulo mono entra 2 cuadros después, subiendo 14 px con opacidad (no solo transparencia).
// Vuelta 8 (crítica final48 v7, arreglo 3: "CLIENTES sube en 4-5 cuadros a 48"): la máscara recorría la caja entera
// (letra + 70 px arriba y abajo + pluma + subida) y la letra solo ocupaba u 0,11-0,80: se veía en c48 380-383. Ahora el
// borde va del pie de la letra (ya bajada los 40 px) a 30 px sobre su tope (el brillo), medido con las métricas de Anton,
// con la curva SUAVE de comunes en 6 cuadros (primer render de prueba con 5 y borde en el pie: se veía de c48 380 a 385,
// 6 cuadros, porque el pie de la letra es oscuro y va desenfocado). Ahora el borde arranca con el 20 % de abajo de la
// letra ya destapado (0,12 en la 2.ª prueba: igual se veía recién en 380): se destapa de c48 379 (el golpe de sonido es 189 = c48 378,5) a c48 386 y asienta subida y
// desenfoque hasta 195. El rótulo entra en 191-195. El empujón +4 % de la cámara arranca en 189 (T1.tsx).
// Si comunes suma estas opciones a TituloGigante, esta variante se puede borrar (anotado en ESTADO_v2.md).
import React from "react";
import {Easing, interpolate} from "remotion";
import {anchoAnton} from "../../comunes/Titulo";
import {C, ss} from "../../comunes/base";
import {MONO} from "../../comunes/fuentes";

const DEGRADE = "linear-gradient(180deg, #FFFFFF 0%, #EDE6FA 38%, #C2A7E1 78%, rgba(160,130,215,0.55) 100%)";
const cl = (x: number) => Math.min(1, Math.max(0, x));
/** la misma curva de comunes/Titulo.tsx (no está exportada): OUT pareja, casi cuadrática */
const SUAVE = Easing.bezier(0.5, 1, 0.89, 1);
const ENTRA_C = 6; // cuadros (de 24) de la curva: la letra se destapa de c48 379 a 386 (u 0,88) y asienta hasta 390
const ROT_C = 4; // cuadros del rótulo (191-195): queda quieto antes de que empiece la salida (196)
const ARRANQUE = 0.2; // parte de la letra que ya toca el borde en u 0: se ve una franja en c48 379, con el golpe (el pie es oscuro y está desenfocado; con 0,12 recién se veía en 380)
const SUBE = 40; // px que sube la palabra
const BLUR_V = 12; // desenfoque vertical inicial (px)
const PLUMA = 28; // degradé del borde de la máscara (px)
const PAD = 70; // margen de la caja de la máscara (para el desenfoque, el brillo y la subida)
const BRILLO = 30; // px sobre el tope de la letra que la máscara también destapa (drop-shadow de 28 px)
// métricas de Anton-Regular (2048 unidades): ascendente 2409, descendente 674, alto de mayúscula 1760, sobrepaso 16
const ASC = 2409 / 2048;
const DESC = 674 / 2048;
const CAP = 1760 / 2048;
const SOBRE = 16 / 2048;

export const TituloGiganteMascara: React.FC<{f: number; entra: number; sale?: number; rotulo?: string; lineas: string[]; top?: number; tamano?: number; ancho?: number; espaciado?: number}> = ({
  f, entra, sale, rotulo, lineas, top = 340, tamano, ancho = 0.95, espaciado = 4,
}) => {
  if (f < entra) return null;
  const larga = lineas.reduce((a, l) => (anchoAnton(l, 100, espaciado) > anchoAnton(a, 100, espaciado) ? l : a), lineas[0]);
  const t = tamano ?? Math.floor((1080 * ancho - espaciado * larga.length) / (anchoAnton(larga, 100) / 100));
  const alto = Math.round(t * (262 / 284));
  const vs = sale === undefined ? 0 : interpolate(f, [sale, sale + 7], [0, 1], C);
  if (vs >= 1) return null;
  const rot: React.CSSProperties = {fontFamily: MONO, fontWeight: 500, fontSize: 28, letterSpacing: "0.34em", color: "rgba(222,210,248,0.9)"};
  const letra: React.CSSProperties = {fontFamily: "Anton", fontSize: t, lineHeight: `${alto}px`, letterSpacing: espaciado, display: "inline-block", background: DEGRADE, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent"};
  const ur = SUAVE(cl((f - entra - 2) / ROT_C));
  return (
    <>
      {rotulo ? (
        <div style={{position: "absolute", top: top - 40, width: 1080, textAlign: "center", ...rot, opacity: ur * (1 - interpolate(vs, [0, 0.4], [0, 1], C)),
          transform: ur < 1 ? `translateY(${14 * (1 - ur)}px)` : undefined, filter: vs > 0 ? `blur(${vs * 10}px)` : undefined}}>
          {rotulo}
        </div>
      ) : null}
      {lineas.map((linea, li) => {
        const u = SUAVE(cl((f - entra - li * 2) / ENTRA_C));
        if (u <= 0) return null;
        const alto2 = alto + 2 * PAD;
        // letra dentro de la caja (y desde arriba): base y tope de mayúscula según la caja de línea de `alto` px
        const base = (alto - t * (ASC + DESC)) / 2 + t * ASC;
        const yTope = PAD + base - t * (CAP + SOBRE);
        const yPie = PAD + base + t * SOBRE;
        // borde transparente de la máscara (y desde arriba): del pie de la letra bajada SUBE (u 0, no se ve nada) a BRILLO px
        // sobre el tope menos la pluma (u 1, todo destapado); hv = el mismo borde medido desde abajo de la caja
        const e0 = yPie + SUBE - ARRANQUE * (yPie - yTope);
        const e1 = Math.max(-PLUMA, yTope - BRILLO - PLUMA);
        const hv = alto2 - (e0 + (e1 - e0) * u);
        const mascara = u < 1 ? `linear-gradient(to top, #000 ${hv - PLUMA}px, rgba(0,0,0,0) ${hv}px)` : undefined;
        const sv = BLUR_V * (1 - u);
        // id único por muestra (el Desenfoque pinta la escena 8 veces con cuadros distintos)
        const id = `t1vb-${li}-${Math.round(f * 1000)}`;
        return (
          <div key={li} style={{position: "absolute", top: top + li * alto * 0.96 - PAD, left: 0, width: 1080, height: alto2, WebkitMaskImage: mascara, maskImage: mascara}}>
            {sv > 0.05 ? (
              <svg width={0} height={0} style={{position: "absolute"}}>
                <defs>
                  <filter id={id} x="-5%" y="-40%" width="110%" height="180%" colorInterpolationFilters="sRGB">
                    <feGaussianBlur stdDeviation={`0 ${sv}`} />
                  </filter>
                </defs>
              </svg>
            ) : null}
            <div style={{position: "absolute", left: 0, top: PAD, width: 1080, height: alto, transform: u < 1 ? `translateY(${SUBE * (1 - u)}px)` : undefined, textAlign: "center",
              filter: `${sv > 0.05 ? `url(#${id}) ` : ""}drop-shadow(0 0 28px rgba(170,130,255,${0.45 * (1 - vs)}))`}}>
              {sale === undefined ? (
                <span style={letra}>{linea}</span>
              ) : (
                [...linea].map((ch, i) => {
                  // salida igual a comunes: se disuelve de los bordes hacia el centro, 2 cuadros de escalonado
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
