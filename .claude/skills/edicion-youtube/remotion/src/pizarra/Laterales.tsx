import React from "react";
import tema from "../tema.json";
import {C, FAM_T, FAM_X, FT, FX, PESO_T, T, TR, alfa, aterriza, eInOut, entra, lerp} from "../anim";
import {ancho} from "../medir";
import type {GrupoLat, Pz} from "../tipos";

// Laterales: datos chicos que no merecen pizarra, en tarjetas a la izquierda con el presentador en pantalla completa.
// Si la pizarra siguiente tiene encabezado "laterales", viajan a su fila de arriba (primero se corren a la derecha y
// despues suben, para no pisarse) y pierden la tarjeta. Si no, se van antes de que se mueva la camara.
// Las posiciones de la fila se miden con el texto real (nada de x fijas).
const L = tema.laterales, P = tema.pizarra;
const TAM = Math.round(T.dato * 0.75), SUB = T.secundario;

export const Laterales: React.FC<{grupos: GrupoLat[]; pizarras: Pz[]; f: number}> = ({grupos, f}) => (
  <>
    {grupos.map((g, gi) => <Grupo key={gi} g={g} f={f} />)}
  </>
);

const Grupo: React.FC<{g: GrupoLat; f: number}> = ({g, f}) => {
  if (!g.items.length || f < g.items[0].f - 1) return null;
  if (!g.viaja && f > g.fin + 2) return null;
  const R = L.relleno;
  const D = TR + 4;
  const qx = g.viaja ? eInOut((f - g.fin) / (D * 0.7)) : 0;
  const qy = g.viaja ? eInOut((f - g.fin - D * 0.3) / (D * 0.7)) : 0;
  const q = g.viaja ? eInOut((f - g.fin) / D) : 0;
  const sale = g.viaja ? 1 : 1 - entra(f, g.fin - 10, 10);
  const sep = g.viaja ? entra(f, g.fin + TR + 2, 12) : 0;
  const altoTarjeta = 2 * R + TAM * 0.95 + 8 + SUB * 1.2;
  const anchos = g.items.map((it) => Math.max(ancho(it.texto, {familia: FAM_T, peso: PESO_T, tam: TAM}),
    ancho(it.sub ?? "", {familia: FAM_X, peso: 500, tam: SUB})));
  const s1 = L.fila_escala;
  const filaX: number[] = [];
  let x = P.izq;
  anchos.forEach((w) => {
    filaX.push(x);
    x += w * s1 + 2 * L.fila_hueco;
  });
  return (
    <>
      {g.items.map((it, i) => {
        if (f < it.f - 1) return null;
        const a = aterriza(f, it.f), o = entra(f, it.f, 8) * sale;
        const s = lerp(1, s1, q);
        const x0 = L.x + R + (1 - a) * -300, y0 = L.y + i * (altoTarjeta + L.separacion) + R;
        const cx = lerp(x0, filaX[i], qx), cy = lerp(y0, P.titulo_y, qy);
        return (
          <div key={i} style={{position: "absolute", left: cx - R * s, top: cy - R * s, opacity: o, transformOrigin: "0 0",
            transform: `scale(${s})`, padding: R, borderRadius: 22, background: alfa(C.fondo, 0.96 * (1 - q)),
            boxShadow: `0 16px 40px rgba(20,22,26,${0.3 * (1 - q)})`}}>
            <div style={{fontFamily: FT, fontWeight: PESO_T, fontSize: TAM, lineHeight: 0.95, color: C.tinta, whiteSpace: "nowrap"}}>{it.texto}</div>
            {it.sub && <div style={{fontFamily: FX, fontWeight: 500, fontSize: SUB, lineHeight: 1.2, color: C.tenue, marginTop: 8, whiteSpace: "nowrap"}}>{it.sub}</div>}
          </div>
        );
      })}
      {sep > 0.001 && filaX.slice(1).map((fx, i) => (
        <div key={`s${i}`} style={{position: "absolute", left: fx - L.fila_hueco, top: P.titulo_y + 6, width: 2,
          height: (L.fila_alto - 16) * sep, background: C.linea, opacity: sep}} />
      ))}
    </>
  );
};
