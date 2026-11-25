import React from "react";
import {C, FAM_T, FT, FX, PESO_T, T, aterriza, entra, pulso} from "../anim";
import {ajustar} from "../medir";
import type {Area, Grafico} from "../tipos";

// Fichas de datos dentro de la pizarra: 2 a 4 tarjetas con un numero o palabra grande y un sub.
type Item = {texto: string; sub?: string; f: number; f_pulso?: number};
type G = {items: Item[]};

export const Fichas: React.FC<{g: Grafico; f: number; A: Area}> = ({g: gg, f, A}) => {
  const g = gg as unknown as G;
  const n = g.items.length;
  const cols = n === 4 ? 2 : n, filas = n === 4 ? 2 : 1;
  const GAP = 30, PAD = 32;
  const CW = (A.w - (cols - 1) * GAP) / cols;
  const CH = Math.min(n === 4 ? 250 : 300, (A.h - (filas - 1) * GAP) / filas);
  const y0 = A.y + (A.h - (filas * CH + (filas - 1) * GAP)) / 2;
  const tam = ajustar(g.items.map((i) => i.texto), CW - 2 * PAD, {familia: FAM_T, peso: PESO_T}, T.dato, T.dato_min);
  return (
    <>
      {g.items.map((it, i) => {
        const a = aterriza(f, it.f), o = entra(f, it.f, 10), pu = pulso(f, it.f_pulso);
        const c = i % cols, r = Math.floor(i / cols);
        return (
          <div key={i} style={{position: "absolute", left: A.x + c * (CW + GAP), top: y0 + r * (CH + GAP), width: CW, height: CH,
            opacity: o, transform: `translateY(${(1 - a) * 30}px) scale(${0.95 + 0.05 * a + 0.03 * pu})`, background: C.tarjeta,
            borderRadius: 24, border: `2px solid ${pu > 0.05 ? C.acento : C.linea}`, boxShadow: "0 14px 34px rgba(35,39,46,0.08)",
            padding: PAD, boxSizing: "border-box", display: "flex", flexDirection: "column", justifyContent: "center"}}>
            <div style={{width: 44, height: 6, borderRadius: 3, background: C.acento, marginBottom: 18}} />
            <div style={{fontFamily: FT, fontWeight: PESO_T, fontSize: tam, lineHeight: 1, color: C.tinta, whiteSpace: "nowrap"}}>{it.texto}</div>
            {it.sub && <div style={{fontFamily: FX, fontWeight: 500, fontSize: T.secundario, lineHeight: 1.2, color: C.tenue, marginTop: 12}}>{it.sub}</div>}
          </div>
        );
      })}
    </>
  );
};
