// T3 · E15 (vuelta 2): calendario vertical de 14 casillas en 7 filas de 2 (sin números; la última fila dice "DÍA 14"),
// tarjeta de vidrio con grosor inclinada rotateY -12° a la derecha de Persona, detrás del pelo. Cada fila es una etapa de la
// implementación (rótulo Poppins 23 px): al llenarse sus 2 casillas, el rótulo sube con máscara, destella y prende su punto.
// Así el hueco 552-591 ("implementar esta estrategia en tu negocio") tiene algo nuevo cada ~5 cuadros.
// Entra desde la derecha girando (-40° -> -12°) con desenfoque y un golpe de halo (luz local: el halo sube al entrar y
// asienta); en "14" late la fila DÍA 14; en "negocio" esa fila se da vuelta a "TU NEGOCIO" con tilde turquesa.
import React from "react";
import {interpolate} from "remotion";
import {C, INOUT, MONO, OUT, ss} from "../../comunes";
import {Particulas, Reflejo, vidrioOscuro} from "./PlanoCapas";

export type TiemposCalendario = {entra: number; late: number; casillas: number; mitad: number; negocio: number; sale: number};

export const AN_CAL = 355;
const PAD = 18;
const CAB = 74;
const CW = 62;
const RH = 76;
const GY = 12;
const GX = 9;
export const ALTO_CAL = PAD * 2 + CAB + 7 * RH + 6 * GY;
export const PASO_CAL = 2.6;
export const ETAPAS = ["ESTRATEGIA", "GUIONES", "CREATIVOS", "EDICIÓN", "CAMPAÑAS", "MEDICIÓN"];
const XL = PAD + 2 * CW + GX + 16; // rótulos
const fy = (k: number) => PAD + CAB + k * (RH + GY);
/** cuadro (relativo a t.casillas) en que la fila k termina de llenarse */
export const filaLista = (k: number) => (2 * k + 1) * PASO_CAL + 3;

const Tilde: React.FC<{f: number; t0: number; lado: number}> = ({f, t0, lado}) => {
  const u = interpolate(f, [t0, t0 + 4], [0, 1], {...C, easing: OUT});
  const pasa = 1 + 0.12 * Math.sin(Math.min(1, u) * Math.PI);
  const d = interpolate(f, [t0 + 2, t0 + 7], [0, 1], {...C, easing: OUT});
  if (f < t0) return null;
  return (
    <div style={{position: "absolute", width: lado, height: lado, borderRadius: "50%", transform: `scale(${(0.3 + 0.7 * u) * pasa})`, opacity: Math.min(1, u * 2), background: "radial-gradient(circle at 35% 30%, #8FF0D6 0%, #3FB69B 55%, #23806C 100%)", boxShadow: `inset 0 1.5px 0 rgba(255,255,255,0.55), 0 0 ${lado * 0.7}px rgba(63,182,155,0.85), 0 6px 14px rgba(0,0,0,0.5)`}}>
      <svg width={lado} height={lado} viewBox="0 0 40 40" style={{position: "absolute", left: 0, top: 0}}>
        <path d="M11 21 L18 28 L30 14" fill="none" stroke="#fff" strokeWidth={4.2} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
      </svg>
    </div>
  );
};

export const Calendario: React.FC<{f: number; t: TiemposCalendario; x: number; y: number}> = ({f, t, x, y}) => {
  if (f < t.entra || f > t.sale + 6) return null;
  const ue0 = Math.min(1, Math.max(0, (f - t.entra) / 7));
  const ue = 1 - (1 - ue0) * (1 - ue0) * (1 - ue0); // vuelta 3: 7 cuadros con freno suave (antes 5 con OUT: entraba en 2)
  // vuelta 5: sale a la derecha en 5 cuadros con outQuad (+220 px, -14° -> -40°, opacidad, desenfoque 12) mientras T3 se aleja
  const us0 = Math.min(1, Math.max(0, (f - t.sale) / 5));
  const us = 1 - (1 - us0) * (1 - us0);
  const giro = -40 + 28 * ue - 26 * us + Math.sin((f - t.entra) / 19) * 1.2;
  const dx = (1 - ue) * 300 + us * 220;
  const flota = Math.sin((f - t.entra) / 14) * 4;
  const llenas = Array.from({length: 14}, (_, i) => interpolate(f, [t.casillas + i * PASO_CAL, t.casillas + i * PASO_CAL + 4], [0, 1], {...C, easing: OUT}));
  const avance = llenas.reduce((a, b) => a + b, 0) / 14;
  const late = Math.exp(-Math.pow((f - t.late - 3) / 4, 2));
  const vuelta = interpolate(f, [t.negocio, t.negocio + 6], [0, 180], {...C, easing: INOUT});
  // luz local: el halo sube al entrar, asienta, vuelve a subir con cada etapa y al final
  const golpeLuz = Math.exp(-Math.pow((f - t.entra - 4) / 4, 2)) + 0.7 * Math.exp(-Math.pow((f - t.negocio - 5) / 5, 2));
  const halo = (0.55 + 0.25 * avance + 0.9 * golpeLuz) * (1 - us);
  return (
    <div style={{position: "absolute", left: x, top: y + flota, width: AN_CAL, height: ALTO_CAL, perspective: 1200, perspectiveOrigin: "-50% 40%", opacity: Math.min(1, (f - t.entra) / 3) * (1 - us), filter: `blur(${(1 - ue) * 10 + us * 12}px)`}}>
      {/* halo local en la pared, detrás de la tarjeta */}
      <div style={{position: "absolute", left: -90 + dx, top: -70, width: AN_CAL + 180, height: ALTO_CAL + 140, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(124,77,255,0.42), rgba(124,77,255,0) 64%)", opacity: Math.min(1, halo)}} />
      <div style={{position: "absolute", left: -120 + dx, top: -60, width: AN_CAL + 240, height: ALTO_CAL + 120}}>
        <Particulas f={f} zona={{x: 0, y: 0, w: AN_CAL + 240, h: ALTO_CAL + 120}} n={16} fuerza={(0.6 + 0.4 * golpeLuz) * (1 - us)} />
      </div>
      <div style={{position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `translateX(${dx}px) rotateY(${giro}deg) rotateX(3deg)`}}>
        {/* grosor: 6 capas detrás */}
        {Array.from({length: 6}, (_, i) => (
          <div key={i} style={{position: "absolute", inset: 0, borderRadius: 28, transform: `translateZ(${-2 - i * 2.4}px)`, background: "rgba(40,22,96,0.9)", border: "1.5px solid rgba(170,140,255,0.45)"}} />
        ))}
        <div style={{position: "absolute", inset: 0, ...vidrioOscuro(0.6 + 0.6 * golpeLuz, 28)}}>
          <Reflejo radio={28} />
          {/* cabecera */}
          <div style={{position: "absolute", left: PAD + 2, top: PAD, fontFamily: MONO, fontWeight: 700, fontSize: 22, letterSpacing: "0.16em", color: "#DCCFFF"}}>IMPLEMENTACIÓN</div>
          <div style={{position: "absolute", left: PAD, top: PAD + 40, width: AN_CAL - PAD * 2, height: 8, borderRadius: 4, background: "rgba(255,255,255,0.09)", overflow: "hidden"}}>
            <div style={{width: `${avance * 100}%`, height: "100%", borderRadius: 4, background: "linear-gradient(90deg, #6B53BA, #C9B3FF)", boxShadow: "0 0 12px rgba(183,156,255,0.95)"}} />
          </div>
          {/* filas */}
          {Array.from({length: 7}, (_, k) => {
            const ultima = k === 6;
            const tl = t.casillas + filaLista(k);
            const ul = interpolate(f, [tl, tl + 4], [0, 1], {...C, easing: OUT});
            const destello = Math.exp(-Math.pow((f - tl - 1.5) / 2.2, 2));
            const y0 = fy(k);
            const cara: React.CSSProperties = {position: "absolute", inset: 0, borderRadius: 14, backfaceVisibility: "hidden", display: "flex", alignItems: "center", paddingLeft: 14};
            return (
              <React.Fragment key={k}>
                {[0, 1].map((j) => {
                  const i = 2 * k + j;
                  const u = llenas[i];
                  const pasa = 1 + 0.1 * Math.sin(Math.min(1, u) * Math.PI);
                  const flash = interpolate(f, [t.casillas + i * PASO_CAL, t.casillas + i * PASO_CAL + 5], [0.9, 0], C) * (u > 0 ? 1 : 0);
                  return (
                    <div key={j} style={{position: "absolute", left: PAD + j * (CW + GX), top: y0 + (RH - CW) / 2, width: CW, height: CW, borderRadius: 14, transform: `scale(${pasa * (ultima ? 1 + 0.06 * late : 1)})`, border: `1px solid rgba(${ultima ? "225,212,255," + (0.45 + 0.5 * late) : "200,178,255,0.32"})`, background: u > 0 ? `linear-gradient(160deg, rgba(184,159,250,${u}) 0%, rgba(124,90,220,${u}) 52%, rgba(98,74,178,${u}) 100%)` : "rgba(255,255,255,0.04)", boxShadow: u > 0 ? `inset 0 1.5px 0 rgba(255,255,255,${0.5 * u}), 0 0 ${20 * u}px rgba(145,113,229,${0.75 * u})` : undefined}}>
                      <div style={{position: "absolute", left: 9, top: 9, width: 8, height: 8, borderRadius: "50%", background: u > 0.5 ? "#fff" : "rgba(205,189,245,0.4)"}} />
                      <div style={{position: "absolute", inset: 0, borderRadius: 14, background: "#fff", opacity: flash * 0.85}} />
                    </div>
                  );
                })}
                {/* rótulo de la etapa: renglón apagado hasta que la fila se llena; sube con máscara y destella */}
                {!ultima ? (
                  <div style={{position: "absolute", left: XL, top: y0, width: AN_CAL - XL - PAD + 6, height: RH, overflow: "hidden"}}>
                    <div style={{position: "absolute", left: 0, top: RH / 2 - 4, width: 120 - 30 * ul, height: 8, borderRadius: 4, background: "rgba(205,189,245,0.16)", opacity: 1 - ul}} />
                    <div style={{position: "absolute", left: 0, top: (1 - ul) * 34, height: RH, display: "flex", alignItems: "center", fontFamily: "Poppins", fontWeight: 700, fontSize: 23, letterSpacing: "0.01em", color: "#F5F0FF", whiteSpace: "nowrap", opacity: ul, textShadow: `0 0 ${8 + 18 * destello}px rgba(190,160,255,${0.55 + 0.45 * destello})`}}>{ETAPAS[k]}</div>
                  </div>
                ) : (
                  <div style={{position: "absolute", left: XL - 6, top: y0 + 6, width: AN_CAL - XL - PAD + 8, height: RH - 12, transformStyle: "preserve-3d", transform: `scale(${1 + 0.07 * late}) rotateX(${vuelta}deg)`}}>
                    <div style={{...cara, border: `1.5px solid rgba(225,212,255,${0.5 + 0.5 * late})`, background: "rgba(255,255,255,0.05)", boxShadow: `0 0 ${10 + 26 * late}px rgba(190,160,255,${0.35 + 0.6 * late})`, fontFamily: MONO, fontWeight: 700, fontSize: 23, letterSpacing: "0.14em", color: "#F1EBFF", textShadow: "0 0 10px rgba(170,130,255,0.8)"}}>DÍA 14</div>
                    <div style={{...cara, transform: "rotateX(180deg)", background: "linear-gradient(160deg, #B79CFF 0%, #8457F5 55%, #5A3BB0 100%)", border: "1.5px solid rgba(240,232,255,0.9)", boxShadow: "inset 0 1.5px 0 rgba(255,255,255,0.6), 0 0 30px rgba(160,120,255,0.95)", paddingLeft: 10}}>
                      <span style={{fontFamily: "Poppins", fontWeight: 700, fontSize: 22, color: "#fff", whiteSpace: "nowrap"}}>TU NEGOCIO</span>
                    </div>
                  </div>
                )}
                {/* punto de la fila: se prende con el rótulo */}
                {!ultima ? <div style={{position: "absolute", right: PAD - 2, top: y0 + RH / 2 - 5, width: 10, height: 10, borderRadius: "50%", background: ul > 0.5 ? "#3FB69B" : "rgba(205,189,245,0.3)", boxShadow: ul > 0.5 ? `0 0 ${8 + 14 * destello}px #3FB69B` : undefined}} /> : null}
              </React.Fragment>
            );
          })}
          {/* tilde turquesa, sobresale de la fila final */}
          <div style={{position: "absolute", left: AN_CAL - 40, top: fy(6) - 12, transform: "translateZ(8px)"}}>
            <Tilde f={f} t0={t.negocio + 4} lado={46} />
          </div>
        </div>
      </div>
      {/* destello de mitad de camino en la barra */}
      <div style={{position: "absolute", left: PAD + (AN_CAL - PAD * 2) * 0.5 - 34 + dx, top: PAD + 10, width: 68, height: 68, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,255,255,0.9), rgba(183,156,255,0) 65%)", opacity: Math.exp(-Math.pow((f - t.mitad - 1) / 2.5, 2)) * (1 - us)}} />
      {/* brillo que cruza la tarjeta al entrar y al terminar */}
      <div style={{position: "absolute", inset: 0, borderRadius: 28, overflow: "hidden", transform: `translateX(${dx}px)`, opacity: 1 - us}}>
        {[t.entra + 2, t.negocio + 2].map((a, i) => (
          <div key={i} style={{position: "absolute", top: -60, bottom: -60, width: 90, left: interpolate(f, [a, a + 12], [-140, AN_CAL + 50], C), transform: "rotate(14deg)", background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.26), rgba(255,255,255,0))", opacity: ss(interpolate(f, [a, a + 2], [0, 1], C)) * (1 - ss(interpolate(f, [a + 10, a + 12], [0, 1], C)))}} />
        ))}
      </div>
    </div>
  );
};
