import React from "react";
import {C, FAM_T, FAM_X, FT, FX, PESO_T, T, aterriza, clamp, entra, eOut, pulso} from "../anim";
import {ajustar, ancho} from "../medir";
import type {Area, Grafico} from "../tipos";
import {Flecha, Icono, Pildora} from "./Piezas";

// Flujo de pasos: tarjetas numeradas unidas por flechas. En fila (2-3 pasos) admite "grupo" (llave bajo varios pasos con
// una pildora y flecha al paso siguiente) y "vuelta" (flecha del ultimo al primero: un ciclo). En columna (4-6 pasos),
// filas con numero, titulo y sub. En fila, el sub puede ocupar 2 lineas (la tarjeta es angosta).
type Paso = {titulo: string; sub?: string; icono?: string; f: number; f_pulso?: number};
type G = {pasos: Paso[]; disposicion?: "fila" | "columna"; grupo?: {desde: number; hasta: number; texto: string; f: number};
  vuelta?: {texto: string; f: number}};

export const Flujo: React.FC<{g: Grafico; f: number; A: Area}> = ({g: gg, f, A}) => {
  const g = gg as unknown as G;
  const col = (g.disposicion ?? (g.pasos.length >= 4 ? "columna" : "fila")) === "columna";
  return col ? <Columna g={g} f={f} A={A} /> : <Fila g={g} f={f} A={A} />;
};

const Fila: React.FC<{g: G; f: number; A: Area}> = ({g, f, A}) => {
  const ps = g.pasos, n = ps.length;
  const GAP = 72;
  const TW = (A.w - (n - 1) * GAP) / n;
  // margen lateral 28; si un titulo no entra ni al minimo (ej. RENDIMIENTO en 3 tarjetas), baja hasta 18 en todas
  // para que no se coma el borde de un solo lado. armar.py avisa solo si tampoco entra con 18.
  const wT = Math.max(...ps.map((p) => ancho(p.titulo, {familia: FAM_T, peso: PESO_T, tam: T.principal_min, mayus: true, espaciado: 0.4})));
  const PAD = clamp((TW - wT) / 2, 18, 28);
  const arriba = g.vuelta ? 128 : 0, abajo = g.grupo ? 116 : 0;
  // si algun sub va en 2 lineas, la tarjeta necesita mas alto: se achica el icono y se come parte del aire de vuelta/grupo
  const dos = ps.some((p) => p.sub && ancho(p.sub, {familia: FAM_X, peso: 500, tam: T.secundario_min}) > TW - 2 * PAD);
  const libre = A.h - arriba - abajo;
  const TH = clamp(libre, dos ? 250 : 230, 330);
  const ICO = libre < 260 ? 56 : 76, PADV = libre < 260 ? 22 : PAD;
  const TY = A.y + arriba + (A.h - arriba - abajo - TH) / 2;
  const tx = (i: number) => A.x + i * (TW + GAP);
  const cx = (i: number) => tx(i) + TW / 2;
  const tamT = ajustar(ps.map((p) => p.titulo), TW - 2 * PAD, {familia: FAM_T, peso: PESO_T, mayus: true, espaciado: 0.4},
    T.principal, T.principal_min);
  const tamS = ajustar(ps.map((p) => p.sub ?? ""), TW - 2 * PAD, {familia: FAM_X, peso: 500}, T.secundario, T.secundario_min);
  const gr = g.grupo;
  const sig = gr && gr.hasta + 1 < n ? gr.hasta + 1 : -1;      // paso al que llega la flecha del grupo
  const aGr = gr ? eOut((f - gr.f) / 16) : 0;
  const aSig = sig >= 0 ? eOut((f - (ps[sig].f - 8)) / 12) : 0;
  const aV = g.vuelta ? eOut((f - g.vuelta.f) / 22) : 0;
  const yL = TY + TH + 22, yL2 = TY + TH + 38;
  return (
    <>
      <svg width={1920} height={1080} style={{position: "absolute", left: 0, top: 0}}>
        {ps.slice(1).map((p, j) => {
          const i = j + 1;
          if (i === sig) return null;                                   // a ese paso se llega por la llave
          const a = eOut((f - (p.f - 4)) / 10);
          return <Flecha key={i} d={`M${tx(i - 1) + TW + 14} ${TY + TH / 2} H${tx(i) - 16}`} a={a} punta={[tx(i) - 16, TY + TH / 2, 0]} />;
        })}
        {gr && (
          <path d={`M${tx(gr.desde) + 6} ${yL} V${yL2} H${tx(gr.hasta) + TW - 6} V${yL}`} fill="none" stroke={C.acento}
            strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - aGr} />
        )}
        {gr && sig >= 0 && (
          <Flecha d={`M${tx(gr.hasta) + TW - 6} ${yL2} H${cx(sig)} V${TY + TH + 14}`} a={aSig} punta={[cx(sig), TY + TH + 14, -90]} />
        )}
        {g.vuelta && (
          <Flecha d={`M${cx(n - 1)} ${TY - 12} C${cx(n - 1)} ${TY - 96}, ${cx(0)} ${TY - 96}, ${cx(0)} ${TY - 14}`} a={aV}
            punta={[cx(0), TY - 14, 90]} />
        )}
      </svg>
      {gr && <Pildora x={(tx(gr.desde) + tx(gr.hasta) + TW) / 2} y={yL2} texto={gr.texto} a={eOut((f - gr.f - 6) / 12)} />}
      {g.vuelta && <Pildora x={(cx(0) + cx(n - 1)) / 2} y={TY - 74} texto={g.vuelta.texto} a={eOut((f - g.vuelta.f - 12) / 12)} />}
      {ps.map((s, i) => {
        const a = aterriza(f, s.f), o = entra(f, s.f, 10), pu = pulso(f, s.f_pulso);
        return (
          <div key={i} style={{position: "absolute", left: tx(i), top: TY, width: TW, height: TH, opacity: o,
            transform: `translateY(${(1 - a) * 28}px) scale(${0.94 + 0.06 * a + 0.035 * pu})`,
            background: C.tarjeta, borderRadius: 24, border: `2px solid ${pu > 0.05 ? C.acento : C.linea}`,
            boxShadow: `0 14px 34px rgba(35,39,46,${0.08 + 0.08 * pu})`, padding: `${PADV}px ${PAD}px`, boxSizing: "border-box",
            display: "flex", flexDirection: "column", justifyContent: "space-between"}}>
            <div style={{display: "flex", justifyContent: "space-between", alignItems: "flex-start"}}>
              {s.icono ? <Icono nombre={s.icono} a={eOut((f - s.f - 3) / 18)} tam={ICO} /> : <div />}
              <div style={{fontFamily: FX, fontWeight: 650, fontSize: T.decorativo, letterSpacing: 2, color: C.tenue}}>
                {String(i + 1).padStart(2, "0")}</div>
            </div>
            <div>
              <div style={{fontFamily: FT, fontWeight: PESO_T, fontSize: tamT, lineHeight: 1.04, textTransform: "uppercase",
                color: C.tinta, letterSpacing: 0.4, whiteSpace: "nowrap"}}>{s.titulo}</div>
              {s.sub && <div style={{fontFamily: FX, fontWeight: 500, fontSize: tamS, lineHeight: 1.2, color: C.tenue, marginTop: 6,
                maxHeight: tamS * 1.2 * 2, minHeight: dos ? tamS * 1.2 * 2 : undefined, overflow: "hidden"}}>{s.sub}</div>}
            </div>
          </div>
        );
      })}
    </>
  );
};

const Columna: React.FC<{g: G; f: number; A: Area}> = ({g, f, A}) => {
  const ps = g.pasos, n = ps.length;
  const GAP = 30;
  const RH = Math.min(150, (A.h - (n - 1) * GAP) / n);
  const y0 = A.y + (A.h - (n * RH + (n - 1) * GAP)) / 2;
  const D = Math.min(84, RH * 0.66);
  const tx0 = A.x + 28 + D + 30;
  const anchoTxt = A.w - (tx0 - A.x) - 28 - (ps.some((p) => p.icono) ? 90 : 0);
  const hay2 = ps.some((p) => p.sub);
  const tamT = ajustar(ps.map((p) => p.titulo), anchoTxt, {familia: FAM_T, peso: PESO_T, mayus: true, espaciado: 0.4},
    Math.min(T.principal, RH * (hay2 ? 0.42 : 0.6)), T.principal_min);
  const tamS = ajustar(ps.map((p) => p.sub ?? ""), anchoTxt, {familia: FAM_X, peso: 500}, T.secundario, T.secundario_min);
  return (
    <>
      <svg width={1920} height={1080} style={{position: "absolute", left: 0, top: 0}}>
        {ps.slice(1).map((p, j) => {
          const i = j + 1, x = A.x + 28 + D / 2, ya = y0 + i * (RH + GAP) - GAP + 4, yb = y0 + i * (RH + GAP) - 6;
          return <Flecha key={i} d={`M${x} ${ya} V${yb}`} a={eOut((f - (p.f - 4)) / 8)} punta={[x, yb, 90]} ancho={3} />;
        })}
      </svg>
      {ps.map((s, i) => {
        const a = aterriza(f, s.f), o = entra(f, s.f, 10), pu = pulso(f, s.f_pulso);
        const y = y0 + i * (RH + GAP);
        return (
          <div key={i} style={{position: "absolute", left: A.x, top: y, width: A.w, height: RH, opacity: o,
            transform: `translateX(${(1 - a) * -40}px) scale(${1 + 0.02 * pu})`, background: C.tarjeta, borderRadius: 22,
            border: `2px solid ${pu > 0.05 ? C.acento : C.linea}`, boxShadow: "0 12px 30px rgba(35,39,46,0.07)",
            boxSizing: "border-box", display: "flex", alignItems: "center", padding: "0 28px", gap: 30}}>
            <div style={{width: D, height: D, borderRadius: D / 2, background: C.acento, color: "#fff", flexShrink: 0,
              display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FT, fontWeight: PESO_T, fontSize: D * 0.48}}>
              {i + 1}</div>
            <div style={{flex: 1, minWidth: 0}}>
              <div style={{fontFamily: FT, fontWeight: PESO_T, fontSize: tamT, lineHeight: 1.05, textTransform: "uppercase",
                color: C.tinta, whiteSpace: "nowrap"}}>{s.titulo}</div>
              {s.sub && <div style={{fontFamily: FX, fontWeight: 500, fontSize: tamS, color: C.tenue, marginTop: 4, whiteSpace: "nowrap"}}>{s.sub}</div>}
            </div>
            {s.icono && <Icono nombre={s.icono} a={eOut((f - s.f - 3) / 18)} tam={70} />}
          </div>
        );
      })}
    </>
  );
};
