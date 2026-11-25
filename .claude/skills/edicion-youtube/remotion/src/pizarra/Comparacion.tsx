import React from "react";
import {C, FAM_T, FT, FX, PESO_T, T, aterriza, entra, eOut, pulso} from "../anim";
import {ajustar} from "../medir";
import type {Area, Grafico} from "../tipos";
import {Icono} from "./Piezas";

// Comparacion A vs B: dos columnas con titulo, sub e items que entran con la voz. "ganador" resalta un lado
// (borde y sello en acento) y apaga el otro.
type Lado = {titulo: string; sub?: string; icono?: string; f: number; f_sub?: number; f_pulso?: number; items?: {texto: string; f: number}[]};
type G = {a: Lado; b: Lado; ganador?: {lado: "a" | "b"; f: number; texto?: string}};

export const Comparacion: React.FC<{g: Grafico; f: number; A: Area}> = ({g: gg, f, A}) => {
  const g = gg as unknown as G;
  const VS = 100, PAD = 34;
  const CW = (A.w - VS) / 2;
  const nIt = Math.max(g.a.items?.length ?? 0, g.b.items?.length ?? 0);
  const CH = Math.min(A.h, 250 + nIt * 108);
  const y = A.y + (A.h - CH) / 2;
  const tamT = ajustar([g.a.titulo, g.b.titulo], CW - 2 * PAD - (g.a.icono || g.b.icono ? 80 : 0),
    {familia: FAM_T, peso: PESO_T, mayus: true, espaciado: 0.4}, T.principal, T.principal_min);
  const gan = g.ganador ? eOut((f - g.ganador.f) / 16) : 0;
  const lado = (L: Lado, k: "a" | "b", x: number) => {
    const a = aterriza(f, L.f), o = entra(f, L.f, 10), pu = pulso(f, L.f_pulso);
    const esGan = g.ganador?.lado === k;
    const apaga = g.ganador && !esGan ? 1 - 0.45 * gan : 1;
    const acento = k === "b";
    return (
      <div key={k} style={{position: "absolute", left: x, top: y, width: CW, height: CH, opacity: o * apaga,
        transform: `translateY(${(1 - a) * 30}px) scale(${0.95 + 0.05 * a + 0.03 * pu + (esGan ? 0.02 * gan : 0)})`,
        background: C.tarjeta, borderRadius: 26, border: `${esGan ? 2 + 2 * gan : 2}px solid ${esGan && gan > 0.05 ? C.acento : C.linea}`,
        boxShadow: `0 16px 38px rgba(35,39,46,${0.08 + (esGan ? 0.08 * gan : 0)})`, padding: PAD, boxSizing: "border-box"}}>
        <div style={{display: "flex", alignItems: "center", gap: 16}}>
          {L.icono && <Icono nombre={L.icono} a={eOut((f - L.f - 3) / 18)} tam={64} />}
          <div style={{fontFamily: FT, fontWeight: PESO_T, fontSize: tamT, lineHeight: 1.04, textTransform: "uppercase",
            color: acento ? C.acento : C.tinta, whiteSpace: "nowrap"}}>{L.titulo}</div>
        </div>
        {L.sub && <div style={{fontFamily: FX, fontWeight: 500, fontSize: T.secundario, color: C.tenue, marginTop: 8,
          opacity: L.f_sub !== undefined ? entra(f, L.f_sub, 12) : 1}}>{L.sub}</div>}
        <div style={{height: 2, background: C.linea, margin: "24px 0 10px"}} />
        {(L.items ?? []).map((it, i) => {
          const ai = entra(f, it.f, 12);
          return (
            <div key={i} style={{display: "flex", gap: 16, alignItems: "flex-start", marginTop: 18, opacity: ai,
              transform: `translateX(${(1 - ai) * -20}px)`}}>
              <div style={{width: 14, height: 14, borderRadius: 7, marginTop: T.secundario * 0.42, flexShrink: 0,
                background: acento ? C.acento : C.tenue}} />
              <div style={{fontFamily: FX, fontWeight: 600, fontSize: T.secundario + 2, lineHeight: 1.22, color: C.tinta}}>{it.texto}</div>
            </div>
          );
        })}
      </div>
    );
  };
  const aVs = entra(f, g.b.f, 12);
  return (
    <>
      {lado(g.a, "a", A.x)}
      {lado(g.b, "b", A.x + CW + VS)}
      <div style={{position: "absolute", left: A.x + CW + VS / 2, top: y + CH / 2, width: 84, height: 84, borderRadius: 42,
        transform: `translate(-50%, -50%) scale(${0.8 + 0.2 * aVs})`, opacity: aVs, background: C.fondo, border: `2px solid ${C.linea}`,
        display: "flex", alignItems: "center", justifyContent: "center", fontFamily: FT, fontWeight: PESO_T, fontSize: 34, color: C.tenue}}>VS</div>
      {g.ganador && gan > 0.001 && (
        <div style={{position: "absolute", left: (g.ganador.lado === "a" ? A.x : A.x + CW + VS) + CW / 2, top: y,
          transform: `translate(-50%, -50%) scale(${0.85 + 0.15 * gan})`, opacity: gan, background: C.acento, color: "#fff",
          padding: "8px 24px", borderRadius: 30, fontFamily: FX, fontWeight: 750, fontSize: T.secundario_min, whiteSpace: "nowrap"}}>
          {g.ganador.texto ?? "✓"}</div>
      )}
    </>
  );
};
