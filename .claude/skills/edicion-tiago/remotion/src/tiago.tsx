// Tipos propios del estilo Tiago Lemos (ME.IA) para el 06 de Persona. Ver PLAN.md §3.
// - marco: tarjeta-marco (Persona achicado en un cuadro con borde violeta) o placa de la agencia (panel con vista previa,
//   filas por hacer y barra de avance). Tapa el plano completo (tapa.ts): entra achicando el cuadro y sale creciendo.
// - rotulo, titulo: textos de arriba de la tarjeta (capa pantalla). detras: título detrás de la cabeza (capa detras).
// - pedido (lo que dice Persona, tipeado), fila (tarea con tilde), lateral (tarjeta de la oferta detrás de la cabeza).
// Sin imports de estilo.ts ni camara.tsx (estilo.ts importa este archivo): la cámara viene de tapa.ts.
import React from "react";
import {Img, staticFile, useCurrentFrame} from "remotion";
import {CRIS_H, CRIS_W, FPS, archivo, cuadro} from "./base";
import {entrada, salida, tramo} from "./movimiento";
import type {PropsPropio} from "./propios";
import {camBase, camVista, componer, css, invertir, matCam, matTarjeta, pesoTapa, tapaEn, type DefTapa} from "./tapa";

export const VIOLETA = {fondo0: "#120A22", fondo1: "#24124A", borde: "rgba(139,108,240,0.6)", clave: "#B79CFF", linea: "#F1ECFF",
  rotulo: "#CDBDF5", detras: "#EEE8FF", caja: "#7C4DFF"};
const SOMBRA = "0 6px 26px rgba(10,0,30,0.65), 0 2px 6px rgba(0,0,0,0.4)";
/** Entrada de los textos de Tiago: 5 cuadros (el piso de la plantilla; Tiago 4), salida 3. */
export const ENTRA = 5;
export const SALE = 3;
const abs = (el: {ini: number}, lf: number) => cuadro(el.ini) + lf;
const persona = (f: number) => staticFile(`base24/cuadros_base/${archivo(f)}.jpg`);
const mascara = (f: number) => staticFile(`base24/mascaras/${archivo(f)}.png`);

// ---------------------------------------------------------------- marco: tarjeta o placa
export type Rect = {x0: number; y0: number; x1: number; y1: number};
/** Persona en la tarjeta: 0,915 del crudo = 75 % del plano completo (1,22); cara ~23 % del alto, como Tiago. */
export const TARJETA = {k: 0.915, dx: 46, dy: 285, ax: 508, ay: 880, ventana: {x0: 65, y0: 285, x1: 1015, y1: 1767}, radio: 36};
/** Placa: panel con barra de ventana, vista previa a la izquierda (cara ~18 %), pedido y filas a la derecha. */
export const PLACA = {k: 0.69, dx: -88, dy: 178, ax: 260, ay: 696, ventana: {x0: 85, y0: 352, x1: 485, y1: 1040}, radio: 22,
  panel: {x0: 65, y0: 290, x1: 1015, y1: 1140}, barra: {x0: 515, x1: 995, y: 1090}};
export type MarcoP = {
  ini: number; fin: number; modo: "tarjeta" | "placa";
  /** cuadros que tarda en achicarse (0 = ya está) y en volver al plano completo */
  ent: number; sal: number;
  /** px que sube Persona adentro de la tarjeta (sin achicarla: sigue al 75 %); deja lugar al subtítulo bajo el pelo */
  sube?: number;
  empujes?: {t0: number; t1: number; de: number; a: number}[];
  /** placa: filas por hacer que entran (s) en y */
  filas?: {t: number; y: number}[];
  /** placa: la barra de avance se llena de t0 a t1 (s) */
  avance?: {t0: number; t1: number};
};
const geo = (el: MarcoP) => (el.modo === "tarjeta" ? TARJETA : PLACA);
export const tapaMarco = (el: MarcoP): DefTapa => {
  const g = geo(el);
  return {k: g.k, dx: g.dx, dy: g.dy - (el.sube ?? 0), ax: g.ax, ay: g.ay, ent: el.ent, sal: el.sal, empujes: el.empujes};
};
const FONDO_VIOLETA =
  `radial-gradient(ellipse 90% 45% at 50% 0%, rgba(150,95,255,0.38), rgba(150,95,255,0) 70%), ` +
  `radial-gradient(ellipse 70% 35% at 50% 100%, rgba(110,60,220,0.22), rgba(110,60,220,0) 70%), ` +
  `linear-gradient(180deg, ${VIOLETA.fondo0} 0%, ${VIOLETA.fondo1} 100%)`;

export const Marco: React.FC<PropsPropio<MarcoP>> = ({el, dur}) => {
  const lf = useCurrentFrame();
  const f = abs(el, lf);
  const g = geo(el);
  const t = tapaEn(f);
  const w = t ? pesoTapa(t, f) : 1;
  const base = matCam(camBase(f));
  const tar = matTarjeta(tapaMarco(el), f);
  // todo el bloque (ventana + Persona adentro) va rígido de la tarjeta al plano completo: M = mezcla(I, B·T⁻¹)
  const X = componer(base, invertir(tar));
  const I = {a: 1, b: 0, c: 0, d: 1, e: 0, f: 0};
  const M = {a: X.a + (I.a - X.a) * w, b: X.b * (1 - w), c: X.c * (1 - w), d: X.d + (I.d - X.d) * w, e: X.e * (1 - w), f: X.f * (1 - w)};
  const v = g.ventana;
  const placa = el.modo === "placa" ? PLACA : null;
  const s = f / FPS;
  return (
    <div style={{position: "absolute", inset: 0}}>
      <div style={{position: "absolute", inset: 0, background: FONDO_VIOLETA, opacity: w}} />
      {placa ? (
        <div style={{opacity: w}}>
          <div style={{position: "absolute", left: placa.panel.x0, top: placa.panel.y0, width: placa.panel.x1 - placa.panel.x0,
            height: placa.panel.y1 - placa.panel.y0, borderRadius: 28, background: "linear-gradient(180deg, rgba(34,20,66,0.92), rgba(22,12,46,0.94))",
            border: `2px solid ${VIOLETA.borde}`, boxShadow: "0 20px 60px rgba(10,0,30,0.6), inset 0 1px 0 rgba(255,255,255,0.08)"}} />
          {[0, 1, 2].map((i) => (
            <div key={i} style={{position: "absolute", left: placa.panel.x0 + 30 + i * 30, top: placa.panel.y0 + 22, width: 16, height: 16,
              borderRadius: 8, background: ["#8B6CF0", "#B79CFF", "#5B3FC4"][i]}} />
          ))}
          <div style={{position: "absolute", left: placa.panel.x0, top: placa.panel.y0 + 58, width: placa.panel.x1 - placa.panel.x0, height: 1,
            background: "rgba(205,189,245,0.18)"}} />
          {(el.filas ?? []).map((r, i) => {
            const p = entrada(f - cuadro(r.t), ENTRA, "entra");
            return (
              <div key={i} style={{position: "absolute", left: 515, top: r.y - 40, width: 480, height: 80, borderRadius: 18,
                background: "rgba(255,255,255,0.055)", border: "1px solid rgba(205,189,245,0.14)", opacity: p,
                transform: `translateX(${(1 - p) * 24}px)`}}>
                <div style={{position: "absolute", left: 21, top: 14, width: 52, height: 52, borderRadius: 26,
                  border: "3px solid rgba(205,189,245,0.35)", boxSizing: "border-box"}} />
              </div>
            );
          })}
          {el.avance ? (
            <div style={{position: "absolute", left: placa.barra.x0, top: placa.barra.y - 11, width: placa.barra.x1 - placa.barra.x0, height: 22,
              borderRadius: 11, background: "rgba(255,255,255,0.08)", overflow: "hidden"}}>
              <div style={{position: "absolute", inset: 0, borderRadius: 11, background: "linear-gradient(90deg, #7C4DFF, #B79CFF)",
                transformOrigin: "0 50%", transform: `scaleX(${tramo(s, el.avance.t0, el.avance.t1, 0, 1, "suave")})`}} />
            </div>
          ) : null}
        </div>
      ) : null}
      <div style={{position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "0 0", transform: css(M)}}>
        <div style={{position: "absolute", left: v.x0, top: v.y0, width: v.x1 - v.x0, height: v.y1 - v.y0, borderRadius: g.radio * w,
          overflow: "hidden", boxShadow: w > 0.02 ? `0 18px 60px rgba(8,0,24,${0.6 * w})` : undefined}}>
          <Img src={persona(f)} style={{position: "absolute", left: -v.x0, top: -v.y0, width: CRIS_W, height: CRIS_H, transformOrigin: "0 0",
            transform: css(tar)}} />
          <div style={{position: "absolute", inset: 0, borderRadius: g.radio * w, border: `3px solid ${VIOLETA.borde}`, opacity: w}} />
        </div>
      </div>
      {/* dur se usa para cortar la secuencia; la salida es el peso de la tapa */}
      <span style={{display: "none"}}>{dur}</span>
    </div>
  );
};

// ---------------------------------------------------------------- textos de la tarjeta (pantalla)
export type RotuloP = {ini: number; fin: number; txt: string; x: number; y: number; tam: number};
export const ESPACIADO_ROTULO = 0.12;
export const Rotulo: React.FC<PropsPropio<RotuloP>> = ({el, dur, sale}) => {
  const lf = useCurrentFrame();
  const e = entrada(lf, ENTRA, "entra");
  const sl = salida(lf, dur, sale ? SALE : 0, "sale");
  return (
    <div style={{position: "absolute", left: el.x, top: el.y, translate: "-50% -50%", whiteSpace: "nowrap", fontFamily: "Poppins", fontWeight: 600,
      fontSize: el.tam, lineHeight: 1, letterSpacing: `${ESPACIADO_ROTULO}em`, color: VIOLETA.rotulo, textShadow: SOMBRA,
      opacity: e * (1 - sl), transform: `translateY(${(1 - e) * 14}px)`}}>
      {el.txt}
    </div>
  );
};

export type TituloP = {ini: number; fin: number; txt: string; x: number; y: number; tam: number; letra: "anton" | "poppins"; clave?: boolean};
export const letraTitulo = (el: {letra: "anton" | "poppins"}) =>
  el.letra === "anton" ? {familia: "Anton", peso: 400} : {familia: "Poppins", peso: 700};
const Titulo0: React.FC<{el: TituloP; dur: number; sale: number; color: string}> = ({el, dur, sale, color}) => {
  const lf = useCurrentFrame();
  const e = entrada(lf, ENTRA, "entra");
  const sl = salida(lf, dur, sale ? SALE : 0, "sale");
  const l = letraTitulo(el);
  return (
    <div style={{position: "absolute", left: el.x, top: el.y, translate: "-50% -50%", whiteSpace: "nowrap", fontFamily: l.familia, fontWeight: l.peso,
      fontSize: el.tam, lineHeight: 1, letterSpacing: el.letra === "anton" ? 1 : -1, color, textShadow: SOMBRA, opacity: e * (1 - sl),
      transform: `translateY(${(1 - e) * 18}px) scale(${1.06 - 0.06 * e - 0.04 * sl})`}}>
      {el.txt}
    </div>
  );
};
export const Titulo: React.FC<PropsPropio<TituloP>> = ({el, dur, sale}) => (
  <Titulo0 el={el} dur={dur} sale={sale} color={el.clave ? VIOLETA.clave : VIOLETA.linea} />
);
/** Detrás de la cabeza (capa detras): Anton lavanda, la cabeza tapa 10-25 % (h.detrasDeLaCabeza). */
export const Detras: React.FC<PropsPropio<TituloP>> = ({el, dur, sale}) => <Titulo0 el={el} dur={dur} sale={sale} color={VIOLETA.detras} />;

// ---------------------------------------------------------------- placa: pedido tipeado y filas con tilde
export type PedidoP = {ini: number; fin: number; txt: string; x0: number; y: number; tam: number; sinSalida?: boolean};
export const Pedido: React.FC<PropsPropio<PedidoP>> = ({el, dur}) => {
  const lf = useCurrentFrame();
  const n = Array.from(el.txt).length;
  const ver = Math.min(n, Math.floor((lf + 1) * Math.max(1, n / 5)));
  const sl = el.sinSalida ? 0 : salida(lf, dur, SALE, "sale");
  return (
    <div style={{position: "absolute", left: el.x0, top: el.y, translate: "0 -50%", whiteSpace: "nowrap", fontFamily: "Poppins", fontWeight: 600,
      fontSize: el.tam, lineHeight: 1, color: VIOLETA.linea, opacity: 1 - sl}}>
      {Array.from(el.txt).map((c, i) => (
        <span key={i} style={{opacity: i < ver ? 1 : 0}}>{c}</span>
      ))}
    </div>
  );
};

export type FilaP = {ini: number; fin: number; txt: string; x0: number; y: number; tam: number};
/** Tarea hecha: el texto entra con su palabra y el círculo de la fila se llena con la tilde (x0 = izquierda del texto). */
export const Fila: React.FC<PropsPropio<FilaP>> = ({el, dur}) => {
  const lf = useCurrentFrame();
  const e = entrada(lf, ENTRA, "entra");
  const tilde = entrada(lf, 4, "entra", 1);
  const sl = salida(lf, dur, 0, "sale");
  return (
    <div style={{opacity: 1 - sl}}>
      <div style={{position: "absolute", left: 536, top: el.y - 26, width: 52, height: 52, borderRadius: 26, background: "linear-gradient(135deg, #8B6CF0, #6A3FE6)",
        opacity: tilde, transform: `scale(${0.6 + 0.4 * tilde})`, boxShadow: "0 0 22px rgba(139,108,240,0.55)"}}>
        <svg width={52} height={52} viewBox="0 0 52 52" style={{position: "absolute", left: 0, top: 0}}>
          <path d="M15 27 L23 35 L38 18" fill="none" stroke="#FFFFFF" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </div>
      <div style={{position: "absolute", left: el.x0, top: el.y, translate: "0 -50%", whiteSpace: "nowrap", fontFamily: "Poppins", fontWeight: 700,
        fontSize: el.tam, lineHeight: 1, color: "#FFFFFF", opacity: e, transform: `translateX(${(1 - e) * 16}px)`}}>
        {el.txt}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- oferta: tarjeta al costado, detrás de la cabeza
export type LateralP = {ini: number; fin: number; txt: string; lado: "izq" | "der"; ty: number; tam: number; icono?: string; sinEntrada?: boolean};
export const LATERAL = {izq: {x0: 65, x1: 455}, der: {x0: 625, x1: 1015}, y0: 300, y1: 700};
export const Lateral: React.FC<PropsPropio<LateralP>> = ({el, dur, sale}) => {
  const lf = useCurrentFrame();
  const f = abs(el, lf);
  const L = LATERAL[el.lado];
  const W = L.x1 - L.x0;
  const H = LATERAL.y1 - LATERAL.y0;
  const e = el.sinEntrada ? 1 : entrada(lf, 6, "entra");
  const te = entrada(lf, ENTRA, "entra");
  const sl = salida(lf, dur, sale ? 4 : 0, "sale");
  const m = camVista(f, camBase(f));
  const hacia = el.lado === "izq" ? 1 : -1;
  return (
    <div style={{position: "absolute", inset: 0}}>
      {/* la tarjeta sale de detrás de la cabeza (hacia afuera) */}
      <div style={{position: "absolute", left: L.x0, top: LATERAL.y0, width: W, height: H, borderRadius: 26, opacity: e * (1 - sl),
        transform: `translateX(${(1 - e) * 90 * hacia}px) rotate(${(el.lado === "izq" ? -3 : 3) * (1 - e)}deg)`,
        background: "linear-gradient(160deg, rgba(58,34,112,0.96), rgba(26,14,54,0.97))", border: `2px solid ${VIOLETA.borde}`,
        boxShadow: "0 16px 44px rgba(8,0,24,0.6), inset 0 1px 0 rgba(255,255,255,0.1)"}}>
        {el.icono ? <Img src={staticFile(el.icono)} style={{position: "absolute", left: (W - 110) / 2, top: 40, width: 110, height: 110}} /> : null}
      </div>
      <div style={{position: "absolute", left: (L.x0 + L.x1) / 2, top: el.ty, translate: "-50% -50%", whiteSpace: "nowrap", fontFamily: "Poppins",
        fontWeight: 700, fontSize: el.tam, lineHeight: 1, color: "#FFFFFF", opacity: te * (1 - sl), transform: `translateY(${(1 - te) * 14}px)`}}>
        {el.txt}
      </div>
      {/* Persona recortado encima, solo en el lugar de la tarjeta: la cabeza tapa su esquina */}
      <div style={{position: "absolute", left: L.x0 - 30, top: LATERAL.y0 - 30, width: W + 60, height: H + 60, overflow: "hidden"}}>
        <div style={{position: "absolute", left: -(L.x0 - 30), top: -(LATERAL.y0 - 30), width: CRIS_W, height: CRIS_H, transformOrigin: "0 0",
          transform: `translate(0px, 0px) ${css(m)}`, backgroundImage: `url(${persona(f)})`, backgroundSize: `${CRIS_W}px ${CRIS_H}px`,
          maskImage: `url(${mascara(f)})`, WebkitMaskImage: `url(${mascara(f)})`, maskMode: "luminance", maskSize: `${CRIS_W}px ${CRIS_H}px`,
          WebkitMaskSize: `${CRIS_W}px ${CRIS_H}px`}} />
      </div>
    </div>
  );
};
