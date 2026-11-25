// Comunes v2 · Planos de Persona. Look natural (03/10, Leandro: "la piel y la iluminación no se ve natural"):
// el cuarto es el CUADRO REAL (cuadro/NNNN.jpg de v2_prep.py) y se mueve JUNTO con Persona, como una sola cámara.
// Nada de cuarto rellenado, nada de paralaje entre cuarto y Persona, nada de luces pintadas.
// <PlanoAbierto>: el cuadro entero más chico (escala 1,07 sobre 1080x1620), apoyado abajo; la franja de arriba que
//   falta (y < ~190, fuera de la zona segura) son las primeras filas del mismo cuadro estiradas y desenfocadas.
//   Con `detras` (el gigante): va encima del cuadro y debajo de Persona recortada (persona/NNNN.webp), que lleva EXACTAMENTE
//   la misma caja y el mismo zoom que el cuadro (alineada al píxel). Sin `detras` no se dibuja el recorte.
//   <PlanoAbierto f={f} f0={0} empuje={empujon(f, 16)} detras={<TituloGigante .../>} />
// <PlanoCompleto>: el cuadro a pantalla completa con zoom.   <PlanoCompleto f={f} f0={0} zoom={1.06} origen={{x: 540, y: 760}} />
// Props viejas que ya no hacen nada (quedan para no romper los tramos): fondo, paralaje.fondo, luces.
// f = cuadro (local al tramo si f0 = su inicio, o global con f0 = 0). Todo por cuadro: sirve dentro de <Desenfoque>.
// DERIVA (03/10, fluidez): cuadro + Persona se acercan solos 1,5 %/s (como Tiago), según el cuadro GLOBAL (f0 + f), y la
//   deriva vuelve a 0 en VUELTAS_DERIVA. Escala alrededor de un punto de la IMAGEN (los ojos, PUNTO_DERIVA), no de la
//   pantalla: dos planos que muestran el mismo cuadro igual siguen iguales con deriva (empalmes 356|357, 668|669, 923|924).
//   No toca `detras` ni `delante` (los gráficos no derivan). Antes de 204 (T1) vale 0. Prop `deriva={false}` la apaga.
import React from "react";
import {AbsoluteFill, Img, staticFile} from "remotion";
import {INOUT, SN, n4} from "./base";

/** deriva de cámara: 1,5 %/s = 0,0625 % por cuadro (24 cps) */
export const DERIVA = 0.015 / 24;
/** [a, b] en cuadros globales: la deriva acumulada vuelve a 0 entre a y b (curva INOUT) mientras la nueva arranca en a.
 *  a = b: vuelve de golpe (solo donde el plano cambia de encuadre o no se ve). Las ventanas largas van sobre un
 *  movimiento propio del tramo (salida del panel, salida de T3, golpes de T4, barridos), así no se nota la vuelta.
 *  Nunca una vuelta de golpe en un empalme (357, 669, 924): ahí la deriva sigue de un tramo al otro. */
export const VUELTAS_DERIVA: [number, number][] = [
  [204, 204], [350, 356], [404, 404], [464, 464], [512, 512], [603, 603], [660, 668], [702, 710], [752, 758], [802, 809],
  [837, 845], [869, 875], [924, 930], [948, 956], [1020, 1020], [1131, 1131],
];
/** punto de la imagen (cuadro de 1080x1620) alrededor del que deriva: los ojos de Persona */
export const PUNTO_DERIVA = {x: 540, y: 615};

/** cuánto más cerca está la cámara por la deriva en el cuadro global g (0 = nada; 0,03 = 3 %) */
export const derivaCamara = (g: number): number => {
  let d0 = 0; // deriva que quedaba al empezar la ventana actual
  let a0 = -1;
  let b0 = -1;
  const valor = (x: number) => (a0 < 0 ? 0 : DERIVA * (x - a0) + (b0 > a0 ? d0 * (1 - INOUT(Math.min(1, Math.max(0, (x - a0) / (b0 - a0))))) : 0));
  for (const [a, b] of VUELTAS_DERIVA) {
    if (g < a) break;
    d0 = valor(a - 1e-6);
    a0 = a;
    b0 = b;
  }
  return valor(g);
};

/** estilo que aplica la deriva a una capa con la imagen en `caja` (escala alrededor de PUNTO_DERIVA de la imagen) */
const estiloDeriva = (d: number, caja: Caja): React.CSSProperties => ({
  position: "absolute", inset: 0, transform: `scale(${1 + d})`,
  transformOrigin: `${caja.left + (PUNTO_DERIVA.x * caja.width) / 1080}px ${caja.top + (PUNTO_DERIVA.y * caja.height) / 1620}px`,
});

const CAJA: React.CSSProperties = {position: "absolute", left: (1080 - 1080 * SN) / 2, top: 0, width: 1080 * SN, height: 1920};

/** Bokeh del set: APAGADO (03/10, Leandro: "no se ve natural"). Queda la firma para no romper los tramos que lo usan. */
export const Luces: React.FC<{f: number; fuerza?: number; zoomLejos?: number; zoomCerca?: number; origen?: {x: number; y: number}}> = () => null;

export type Caja = {left: number; top: number; width: number; height: number};

/** dónde cae el cuadro (1080x1620) en el plano abierto: centrado y apoyado abajo (nunca queda hueco abajo).
 *  escala 1,07 -> top 187, ojos en y ~845. Con escala SN y top 0 es igual a pantalla completa. */
export const cajaAbierta = (escala: number, top: number): Caja => ({
  left: 540 - 540 * escala,
  top: Math.max(top, 1920 - 1620 * escala),
  width: 1080 * escala,
  height: 1620 * escala,
});

/** franja de arriba (0 .. caja.top): las primeras FILAS filas del mismo cuadro estiradas hacia arriba y desenfocadas,
 *  con un fundido sobre el borde de arriba del cuadro real. Va en el mismo contenedor (mismo zoom) que el cuadro. */
const FILAS = 44;
const Techo: React.FC<{src: string; caja: Caja}> = ({src, caja}) => {
  if (caja.top <= 0.5) return null;
  const e = caja.width / 1080;
  const filas = FILAS * e; // alto en pantalla de esas filas sin estirar
  const sobra = 60; // la imagen arranca más arriba de y 0: el desenfoque no oscurece el borde de arriba
  const k = (caja.top + sobra + filas) / filas; // estiramiento vertical
  const alto = caja.top + filas;
  return (
    <div style={{position: "absolute", left: caja.left, top: 0, width: caja.width, height: alto, overflow: "hidden",
      WebkitMaskImage: `linear-gradient(180deg, #000 0px, #000 ${Math.max(0, caja.top - 12)}px, rgba(0,0,0,0) ${alto}px)`}}>
      <Img src={src} style={{position: "absolute", left: 0, top: -sobra, width: caja.width, height: caja.height * k, filter: "blur(16px)"}} />
    </div>
  );
};

export type PlanoAbiertoProps = {
  f: number;
  f0: number;
  /** ya no se usa (el cuarto es el cuadro real); queda por compatibilidad */
  fondo?: string;
  /** empujón de cámara (0 = quieto; 0,07 = 7 % más cerca). Ver empujon() en Titulo.tsx. Mueve cuarto y Persona juntos. */
  empuje?: number;
  /** tamaño del cuadro (1,07 = plano abierto de la técnica; SN = pantalla completa) y su borde de arriba
   *  (si deja hueco abajo, se baja hasta apoyarlo: ver cajaAbierta) */
  escala?: number;
  top?: number;
  /** centro del empujón (los ojos en el plano abierto) */
  ojo?: {x: number; y: number};
  /** paralaje.detras: cuánto del empujón sigue la capa `detras` (gráfico). paralaje.fondo ya no se usa: el cuarto va con Persona */
  paralaje?: {fondo: number; detras: number};
  /** apagado (03/10): no hace nada */
  luces?: boolean | number;
  detras?: React.ReactNode;
  delante?: React.ReactNode;
  /** deriva de cámara (ver derivaCamara): true por defecto; false la apaga en este plano */
  deriva?: boolean;
};

export const PlanoAbierto: React.FC<PlanoAbiertoProps> = ({f, f0, empuje = 0, escala = 1.07, top = 180, ojo = {x: 540, y: 840}, paralaje = {fondo: 1, detras: 0.6}, detras, delante, deriva = true}) => {
  const n = n4(f0, f);
  const src = staticFile(`v2/cuadro/${n}.jpg`);
  const caja = cajaAbierta(escala, top);
  const der = estiloDeriva(deriva ? derivaCamara(f0 + f) : 0, caja);
  const k = 1 + empuje;
  const kT = 1 + empuje * paralaje.detras;
  const zoom = (z: number): React.CSSProperties => ({position: "absolute", inset: 0, transform: `scale(${z})`, transformOrigin: `${ojo.x}px ${ojo.y}px`});
  return (
    <AbsoluteFill style={{background: "#000"}}>
      <div style={zoom(k)}>
        <div style={der}>
          <Img src={src} style={{position: "absolute", ...caja}} />
          <Techo src={src} caja={caja} />
        </div>
      </div>
      {detras ? (
        <>
          <div style={zoom(kT)}>{detras}</div>
          <div style={zoom(k)}>
            <div style={der}>
              <Img src={staticFile(`v2/persona/${n}.webp`)} style={{position: "absolute", left: caja.left, top: caja.top, width: caja.width, height: (caja.height * 1780) / 1620}} />
            </div>
          </div>
        </>
      ) : null}
      {delante}
    </AbsoluteFill>
  );
};

const CAJA_COMPLETA: Caja = {left: (1080 - 1080 * SN) / 2, top: 0, width: 1080 * SN, height: 1920};

/** luces: apagado (03/10), no hace nada. deriva: como en PlanoAbierto */
export const PlanoCompleto: React.FC<{f: number; f0: number; zoom?: number; origen?: {x: number; y: number}; luces?: boolean | number; delante?: React.ReactNode; deriva?: boolean}> = ({f, f0, zoom = 1, origen = {x: 540, y: 760}, delante, deriva = true}) => (
  <AbsoluteFill style={{background: "#000"}}>
    <div style={{position: "absolute", inset: 0, transform: `scale(${zoom})`, transformOrigin: `${origen.x}px ${origen.y}px`}}>
      <div style={estiloDeriva(deriva ? derivaCamara(f0 + f) : 0, CAJA_COMPLETA)}>
        <Img src={staticFile(`v2/cuadro/${n4(f0, f)}.jpg`)} style={CAJA} />
      </div>
    </div>
    {delante}
  </AbsoluteFill>
);
