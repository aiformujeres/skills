import React from "react";
import {C, FAM_T, FT, FX, PESO_T, T, entra} from "../anim";
import {medirFrase} from "../medir";
import type {Area, Grafico, Palabra} from "../tipos";
import {Frase} from "./Piezas";

// Frase destacada: palabra por palabra, grande, ocupando la pizarra. Desde acento_desde en acento con subrayado.
type G = {palabras: Palabra[]; acento_desde?: number; autor?: string; f_autor?: number};

export const Cita: React.FC<{g: Grafico; f: number; A: Area}> = ({g: gg, f, A}) => {
  const g = gg as unknown as G;
  const COMILLA = 96, AUT = g.autor ? 70 : 0;
  const m = medirFrase(g.palabras.map((p) => p[0]), A.w - 10, {familia: FAM_T, peso: PESO_T, mayus: true}, T.cita, T.cita_min, 4,
    A.h - COMILLA - AUT);
  const alto = m.lineas.length * m.tam * 1.12;
  const y = A.y + (A.h - (COMILLA + alto + AUT)) / 2;
  const f0 = g.palabras.length ? g.palabras[0][1] : 0;
  const ult = g.palabras.length ? g.palabras[g.palabras.length - 1][1] : 0;
  const aC = entra(f, f0 - 8, 14), aA = entra(f, g.f_autor ?? ult + 10, 14);
  return (
    <>
      <div style={{position: "absolute", left: A.x - 6, top: y - 30, opacity: aC, fontFamily: FT, fontWeight: PESO_T, fontSize: 210,
        lineHeight: 1, color: C.acento_suave}}>“</div>
      <Frase palabras={g.palabras} lineas={m.lineas} acento_desde={g.acento_desde} x={A.x} y={y + COMILLA} tam={m.tam} f={f} />
      {g.autor && (
        <div style={{position: "absolute", left: A.x, top: y + COMILLA + alto + 26, opacity: aA, display: "flex", alignItems: "center",
          gap: 16, fontFamily: FX, fontWeight: 600, fontSize: T.secundario_min, color: C.tenue}}>
          <div style={{width: 40, height: 3, background: C.acento}} />{g.autor}
        </div>
      )}
    </>
  );
};
