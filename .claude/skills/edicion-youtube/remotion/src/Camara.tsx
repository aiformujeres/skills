import React from "react";
import {OffthreadVideo, staticFile} from "remotion";
import tema from "./tema.json";
import {C, FX, T, clamp, lerp} from "./anim";

const W = 1920, H = 1080;
const M = tema.marco;
const IMG = tema.imagen;

// Camara: c = [cx_completa, cy_completa, zoom, cx_marco, cy_marco, escala_marco, p] (lo calcula armar.py por cuadro).
// p = 0 pantalla completa, 1 marco a la derecha. Se interpola el rectangulo de destino y la escala (en log), asi la
// cara viaja sin deformarse desde su lugar en pantalla completa hasta el marco.
// Si la cara esta muy cerca de camara, armar.py achica la escala del marco para dejar aire arriba: el recorte queda
// mas alto que la fuente, la imagen se apoya abajo y arriba se ve el color del fondo del crudo (relleno) con un fundido.
export const Camara: React.FC<{c: number[]; video: string; relleno: string}> = ({c, video, relleno}) => {
  const [fx, fy, z, mx, my, ms, p] = c;
  const dx = lerp(0, M.x, p), dy = lerp(0, M.y, p), dw = lerp(W, M.w, p), dh = lerp(H, M.h, p);
  const s = Math.exp(lerp(Math.log(z), Math.log(ms), p));
  const cw = dw / s, ch = dh / s;
  const cx = cw <= W ? clamp(lerp(fx, mx, p), cw / 2, W - cw / 2) : W / 2;
  const cy = ch <= H ? clamp(lerp(fy, my, p), ch / 2, H - ch / 2) : H - ch / 2;
  const top = dh / 2 - cy * s;
  const fundido = top > 0.5 ? `linear-gradient(to bottom, transparent 0px, black ${Math.round(Math.min(110, 50 + top))}px)` : undefined;
  const nombre = clamp((p - 0.85) / 0.15);
  return (
    <div
      style={{
        position: "absolute", left: dx, top: dy, width: dw, height: dh, overflow: "hidden", background: relleno,
        borderRadius: lerp(0, M.radio, p),
        boxShadow: p > 0.001 ? `0 ${28 * p}px ${70 * p}px rgba(35,39,46,${0.26 * p})` : "none",
      }}
    >
      <OffthreadVideo
        src={staticFile(video)}
        muted
        style={{
          position: "absolute", width: W * s, height: H * s, left: dw / 2 - cx * s, top,
          filter: `brightness(${IMG.brillo}) contrast(${IMG.contraste}) saturate(${IMG.saturacion})`,
          WebkitMaskImage: fundido, maskImage: fundido,
        }}
      />
      {nombre > 0 && tema.textos.nombre && (
        <div style={{position: "absolute", left: 0, right: 0, bottom: 0, height: 130, opacity: nombre,
          background: "linear-gradient(to top, rgba(20,22,26,0.6), rgba(20,22,26,0))"}}>
          <div style={{position: "absolute", left: 30, bottom: 26, display: "flex", alignItems: "center", gap: 12,
            fontFamily: FX, fontWeight: 650, fontSize: T.decorativo, letterSpacing: 2.6, color: "#fff", textTransform: "uppercase"}}>
            <div style={{width: 10, height: 10, borderRadius: 5, background: C.acento_suave}} />
            {tema.textos.nombre}
          </div>
        </div>
      )}
    </div>
  );
};
