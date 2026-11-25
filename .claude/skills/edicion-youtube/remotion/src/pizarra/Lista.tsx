import React from "react";
import {C, FAM_X, FT, FX, PESO_T, T, entra, eOut, pulso} from "../anim";
import {ajustar} from "../medir";
import type {Area, Grafico} from "../tipos";

// Lista de 2 a 6 items que entran de a uno. marca: "numeros" (default), "check" o "puntos".
// f_sub: el sub entra con su palabra (si no, con el item). foco: los items anteriores se apagan cuando entra uno nuevo. f_tachar: tacha un item (algo que no va).
type Item = {texto: string; sub?: string; f: number; f_sub?: number; f_pulso?: number; f_tachar?: number};
type G = {items: Item[]; marca?: "numeros" | "check" | "puntos"; foco?: boolean};

export const Lista: React.FC<{g: Grafico; f: number; A: Area}> = ({g: gg, f, A}) => {
  const g = gg as unknown as G;
  const n = g.items.length, marca = g.marca ?? "numeros";
  const hay2 = g.items.some((i) => i.sub);
  const GAP = 22;
  const RH = Math.min(hay2 ? 156 : 124, (A.h - (n - 1) * GAP) / n);
  const y0 = A.y + (A.h - (n * RH + (n - 1) * GAP)) / 2;
  const D = Math.min(70, RH * 0.6);
  const anchoTxt = A.w - 28 - D - 30 - 28;
  const tamT = ajustar(g.items.map((i) => i.texto), anchoTxt, {familia: FAM_X, peso: 700},
    Math.min(T.principal, RH * (hay2 ? 0.4 : 0.5)), T.principal_min);
  const tamS = ajustar(g.items.map((i) => i.sub ?? ""), anchoTxt, {familia: FAM_X, peso: 500}, T.secundario, T.secundario_min);
  return (
    <>
      {g.items.map((it, i) => {
        const a = entra(f, it.f, 14), pu = pulso(f, it.f_pulso);
        const sig = g.items[i + 1]?.f;
        const apaga = g.foco ? 1 - 0.45 * entra(f, sig, 12) : 1;
        const tach = it.f_tachar !== undefined ? eOut((f - it.f_tachar) / 12) : 0;
        return (
          <div key={i} style={{position: "absolute", left: A.x, top: y0 + i * (RH + GAP), width: A.w, height: RH,
            opacity: a * apaga, transform: `translateX(${(1 - a) * -46}px) scale(${1 + 0.02 * pu})`, transformOrigin: "0 50%",
            background: C.tarjeta, borderRadius: 22, border: `2px solid ${pu > 0.05 ? C.acento : C.linea}`,
            boxShadow: "0 12px 30px rgba(35,39,46,0.07)", boxSizing: "border-box", display: "flex", alignItems: "center",
            padding: "0 28px", gap: 30}}>
            <div style={{width: D, height: D, borderRadius: D / 2, flexShrink: 0, display: "flex", alignItems: "center",
              justifyContent: "center", background: marca === "numeros" ? C.acento : "transparent",
              border: marca === "check" ? `3px solid ${C.acento}` : "none"}}>
              {marca === "numeros" && <span style={{fontFamily: FT, fontWeight: PESO_T, fontSize: D * 0.5, color: "#fff"}}>{i + 1}</span>}
              {marca === "check" && (
                <svg width={D * 0.6} height={D * 0.6} viewBox="0 0 24 24">
                  <path d="M4 12.5l5 5L20 6" fill="none" stroke={C.acento} strokeWidth={3.2} strokeLinecap="round" strokeLinejoin="round"
                    pathLength={1} strokeDasharray={1} strokeDashoffset={1 - eOut((f - it.f - 4) / 12)} />
                </svg>
              )}
              {marca === "puntos" && <div style={{width: D * 0.3, height: D * 0.3, borderRadius: D, background: C.acento}} />}
            </div>
            <div style={{flex: 1, minWidth: 0}}>
              <div style={{position: "relative", display: "inline-block", fontFamily: FX, fontWeight: 700, fontSize: tamT, lineHeight: 1.12,
                color: tach > 0.5 ? C.tenue : C.tinta, whiteSpace: "nowrap", letterSpacing: -0.3}}>
                {it.texto}
                {tach > 0 && <div style={{position: "absolute", left: -4, top: "54%", height: 5, borderRadius: 3, background: C.tinta,
                  width: `calc(${tach * 100}% + 8px)`}} />}
              </div>
              {it.sub && <div style={{fontFamily: FX, fontWeight: 500, fontSize: tamS, color: C.tenue, marginTop: 4, whiteSpace: "nowrap",
                opacity: it.f_sub !== undefined ? entra(f, it.f_sub, 12) : 1}}>{it.sub}</div>}
            </div>
          </div>
        );
      })}
    </>
  );
};
