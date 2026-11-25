// T1 · plano natural (vuelta 2, 03/10, tras el 6 de Leandro: "la piel y la iluminación no se ven naturales").
// Usa el PlanoAbierto de comunes: el CUADRO REAL entero (cuarto + Persona, una sola cámara, sin cuarto rellenado ni luces).
// Partido en capas solo para las láminas de E01 y para lo que va detrás del pelo:
//   CapaSet  = PlanoAbierto de comunes (cuadro real + techo) con escala/empuje propios + lo de DETRÁS (paralaje 0,6).
//              Solo mientras las láminas están abiertas (E01) se ve el cuarto sin Persona (fondo_0_204) en la lámina SET,
//              para que no haya una Persona fantasma corrida; al cerrar (f39) vuelve el cuadro real.
//   CapaCris = persona/NNNN.webp con EXACTAMENTE la caja (cajaAbierta) y el zoom del cuadro: alineada al píxel.
//              Se dibuja solo cuando hace falta (láminas abiertas o algo detrás de la cabeza).
// B/N (E02-E03) = desaturar el cuadro real (saturate 1-0,88·bn), el mismo filtro en las dos capas. Nada de oscurecer,
// pintar luz, grano, bokeh ni paralaje entre cuarto y Persona. Z = cámara (1 = quieta), centro OJO.
import React from "react";
import {AbsoluteFill, Img, staticFile} from "remotion";
import {PlanoAbierto, SN, cajaAbierta, n4} from "../../comunes";

export const OJO = {x: 520, y: 790};
export const CAJA: React.CSSProperties = {position: "absolute", left: (1080 - 1080 * SN) / 2, top: 0, width: 1080 * SN, height: 1920};
export const zoom = (k: number): React.CSSProperties => ({position: "absolute", inset: 0, transform: `scale(${k})`, transformOrigin: `${OJO.x}px ${OJO.y}px`});
const bnFiltro = (bn: number) => (bn > 0.001 ? `saturate(${1 - 0.88 * bn})` : undefined); // vuelta 2: 0,72 -> 0,88 (Tiago 06 es B/N casi pleno)

/** S = escala del cuadro (SN = pantalla completa, 1,07 = abierto; cajaAbierta lo apoya abajo). relleno = 0-1 cuánto se ve
 *  el cuarto sin Persona (solo con las láminas abiertas). */
export const CapaSet: React.FC<{g: number; Z: number; S: number; bn: number; relleno?: number; detras?: React.ReactNode}> = ({g, Z, S, bn, relleno = 0, detras}) => {
  const kT = 1 + 0.6 * (Z - 1);
  const caja = cajaAbierta(S, 0);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{filter: bnFiltro(bn)}}>
        <PlanoAbierto f={g} f0={0} escala={S} top={0} empuje={Z - 1} ojo={OJO} deriva={false} />
        {relleno > 0.001 ? (
          <div style={{...zoom(Z), opacity: relleno}}>
            <Img src={staticFile("v2/fondo_0_204.jpg")} style={{position: "absolute", ...caja}} />
          </div>
        ) : null}
      </AbsoluteFill>
      <div style={zoom(kT)}>{detras}</div>
    </AbsoluteFill>
  );
};

export const CapaCris: React.FC<{g: number; Z: number; S: number; bn: number; ver: boolean}> = ({g, Z, S, bn, ver}) => {
  if (!ver) return null;
  const caja = cajaAbierta(S, 0);
  return (
    <AbsoluteFill style={{filter: bnFiltro(bn)}}>
      <div style={zoom(Z)}>
        <Img src={staticFile(`v2/persona/${n4(0, g)}.webp`)} style={{position: "absolute", left: caja.left, top: caja.top, width: caja.width, height: (caja.height * 1780) / 1620}} />
      </div>
    </AbsoluteFill>
  );
};

/** el cuadro entero (para empalmar con el plano completo del cuadro 204) */
export const CuadroEntero: React.FC<{g: number}> = ({g}) => <Img src={staticFile(`v2/cuadro/${n4(0, g)}.jpg`)} style={CAJA} />;
