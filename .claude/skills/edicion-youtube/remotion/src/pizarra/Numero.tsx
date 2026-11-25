import React from "react";
import {C, FAM_T, FT, FX, PESO_T, T, entra, eOut, miles, pulso} from "../anim";
import {ajustar, ancho} from "../medir";
import type {Area, Grafico} from "../tipos";

// Dato grande: un numero que cuenta hasta su valor (con prefijo/sufijo) y una linea de contexto debajo.
type G = {valor: number; desde?: number; prefijo?: string; sufijo?: string; decimales?: number; f: number; dur_s?: number;
  texto?: string; f_texto?: number; f_pulso?: number};

export const Numero: React.FC<{g: Grafico; f: number; A: Area}> = ({g: gg, f, A}) => {
  const g = gg as unknown as G;
  const dec = g.decimales ?? 0;
  const txt = (v: number) => `${g.prefijo ?? ""}${miles(v, dec)}${g.sufijo ?? ""}`;
  const final = txt(g.valor);
  const tam = ajustar([final], A.w, {familia: FAM_T, peso: PESO_T}, T.numero, T.numero_min);
  const wNum = ancho(final, {familia: FAM_T, peso: PESO_T, tam});
  const dur = Math.round((g.dur_s ?? 1.1) * 30);
  const q = f < g.f ? 0 : eOut((f - g.f) / dur);
  const v = (g.desde ?? 0) + (g.valor - (g.desde ?? 0)) * q;
  const a = entra(f, g.f, 10), pu = pulso(f, g.f_pulso);
  const tamX = Math.round(T.principal * 0.8);
  const altoTxt = g.texto ? 36 + tamX * 1.25 * 2 : 0;
  const y = A.y + (A.h - (tam * 0.98 + 26 + altoTxt)) / 2;
  const aT = entra(f, g.f_texto ?? g.f + dur, 14);
  return (
    <>
      <div style={{position: "absolute", left: A.x, top: y, opacity: a, transform: `translateY(${(1 - a) * 30}px) scale(${1 + 0.04 * pu})`,
        transformOrigin: "0 50%", fontFamily: FT, fontWeight: PESO_T, fontSize: tam, lineHeight: 0.98, color: C.tinta,
        whiteSpace: "nowrap", fontVariantNumeric: "tabular-nums"}}>
        {q > 0.995 ? final : txt(v)}
      </div>
      <div style={{position: "absolute", left: A.x, top: y + tam * 0.98 + 10, height: 12, borderRadius: 6, background: C.acento,
        width: wNum * q, opacity: a}} />
      {g.texto && (
        <div style={{position: "absolute", left: A.x, top: y + tam * 0.98 + 26 + 36, width: A.w, opacity: aT,
          transform: `translateY(${(1 - aT) * 16}px)`, fontFamily: FX, fontWeight: 600, fontSize: tamX, lineHeight: 1.25,
          color: C.tinta}}>{g.texto}</div>
      )}
    </>
  );
};
