import React from "react";
import {AbsoluteFill, Img, OffthreadVideo, staticFile, useCurrentFrame} from "remotion";
import datos from "./datos.json";
import "./fuentes";

// Leandro "Recaída y acción" estilo Mitxel Gonzalez (De4FxgKubnm), 31/10/26. Base copiada de Sergio.tsx.
// - 1080x1920, fondo negro, la charla en un 4:3 de 1080x810 centrado (y 555-1365), como De4F subido a Reels.
// - Dentro del 4:3: la cámara (camara.py: plano fijo oscuro) y, en las 4 ráfagas, las imágenes de rafagas.json
//   cuadro a cuadro EN LUGAR de la cámara. Al volver de cada ráfaga, 4 cuadros de doble exposición de la última
//   imagen sobre la cámara (fusión "screen", opacidad que baja).
// - Subtítulo De4F: Title Case, 1-4 palabras, bloque centrado armado con todas sus palabras (las que faltan ocupan
//   lugar sin verse, por eso la primera aparece corrida a la izquierda), chicas Inter Regular, clave Inter Bold
//   Italic al doble que cierra el bloque. Chica: de invisible a blanco en 3 cuadros. Clave: de gris tenue a blanco
//   en 7 cuadros con un leve crecimiento. El bloque se va de golpe. Fusión "difference" como De4F (si datos.sub.fusion
//   es "normal", blanco liso). Va encima de todo, también de las imágenes.
// - Todo sale de datos.json (lo escribe armar.py en cada corrida: toma rafagas.json apenas existe; si no, marcador gris).

type Palabra = {txt: string; f: number; clave: boolean; px: number};
type Sub = {f0: number; f1: number; maxpx: number; palabras: Palabra[]};
type Item = {src: string | null; f0: number; d: number; clave: boolean; palabra: string | null};
type Rafaga = {id: string; f0: number; f1: number; items: Item[]};

const D: any = datos;
const C = D.caja as {y: number; w: number; h: number};
const S = D.sub;
const BASE_EN_LINEA = 0.8633; // Inter: (1 - 1,2109)/2 + 0,96875 em, la línea de base desde arriba con lineHeight 1

const caja: React.CSSProperties = {position: "absolute", left: 0, top: C.y, width: C.w, height: C.h};

const Imagen: React.FC<{it: Item; rid: string; idx: number; style?: React.CSSProperties; f?: number}> = ({it, rid, idx, style, f}) => {
  if (it.src) {
    // v4 (juez v3): la imagen de la palabra clave no queda fija, se acerca lento (1 -> 1,08) mientras dura
    const z = it.clave && f !== undefined ? 1 + 0.08 * Math.min(1, Math.max(0, (f - it.f0) / it.d)) : 1;
    return (
      <div style={{...caja, overflow: "hidden", ...style}}>
        <Img src={staticFile(it.src)} style={{width: C.w, height: C.h, objectFit: "cover", transform: z !== 1 ? `scale(${z.toFixed(4)})` : undefined}} />
      </div>
    );
  }
  // marcador de prueba mientras no llega rafagas.json
  return (
    <div
      style={{
        ...caja, background: idx % 2 ? "#7a7a7a" : "#5c5c5c", color: "#d8d8d8", fontFamily: "Inter Mitxel",
        fontSize: 34, display: "flex", alignItems: "flex-start", justifyContent: "flex-start", padding: 24,
        boxSizing: "border-box", ...style,
      }}
    >
      {rid} · {idx + 1}{it.clave && it.palabra ? ` · ${it.palabra}` : ""}
    </div>
  );
};

const itemEn = (r: Rafaga, f: number): [Item, number] | null => {
  for (let i = 0; i < r.items.length; i++) {
    const it = r.items[i];
    if (f >= it.f0 && f < it.f0 + it.d) return [it, i];
  }
  // si las imágenes no llegan al final de la ráfaga, queda la última
  if (f >= r.f0 && f < r.f1 && r.items.length) return [r.items[r.items.length - 1], r.items.length - 1];
  return null;
};

const Subtitulo: React.FC<{s: Sub; f: number}> = ({s, f}) => (
  <div
    style={{
      position: "absolute", left: 0, width: 1080, top: S.base - BASE_EN_LINEA * s.maxpx, display: "flex",
      justifyContent: "center", alignItems: "baseline", whiteSpace: "pre", mixBlendMode: S.fusion,
    }}
  >
    {s.palabras.map((p, i) => {
      const k = f - p.f;
      let op = 0;
      let esc = 1;
      if (k >= 0) {
        if (p.clave) {
          const a = Math.min(1, k / (S.f_clave - 1));
          const e = 1 - (1 - a) * (1 - a); // sale rápido y se asienta
          op = S.gris + (1 - S.gris) * e;
          esc = 0.96 + 0.04 * e;
        } else {
          op = Math.min(1, (k + 1) / S.f_chica);
        }
      }
      return (
        <span
          key={i}
          style={{
            fontFamily: "Inter Mitxel", fontSize: p.px, lineHeight: 1, opacity: op,
            fontStyle: p.clave ? "italic" : "normal", fontWeight: p.clave ? S.peso_clave : S.peso_chica,
            fontVariationSettings: `'opsz' 32, 'wght' ${p.clave ? S.peso_clave : S.peso_chica}`,
            color: p.clave ? S.color_clave : S.color_chica, letterSpacing: p.clave ? "-0.01em" : "0em",
            transform: esc !== 1 ? `scale(${esc})` : undefined, transformOrigin: "50% 70%", display: "inline-block",
            marginLeft: i ? S.espacio : 0,
          }}
        >
          {p.txt}
        </span>
      );
    })}
  </div>
);

// Cierre como De4F (44-57 s: primer plano más cerrado y cálido, deriva lenta): desde que termina la última ráfaga
// el plano se cierra 1,25 desde arriba (no corta el pelo), se entibia y deriva ~40 px en los segundos finales
const cierre = (f: number): React.CSSProperties => {
  const r4 = (D.rafagas as Rafaga[]).reduce((m, x) => Math.max(m, x.f1), 0);
  if (f < r4) {
    // v4 (juez v3, movimiento 1,3 contra 2,6): deriva lenta de cámara en la charla, como De4F (~60-90 px en 13 s)
    const x = 22 * Math.sin((2 * Math.PI * f) / (30 * 15));
    const y = 9 * Math.sin((2 * Math.PI * f) / (30 * 10) + 1);
    return {transform: `scale(1.06) translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`, transformOrigin: "50% 30%"};
  }
  const t = (f - r4) / Math.max(1, D.n - r4);
  return {transform: `scale(1.25) translateX(${(-16 + 32 * t).toFixed(1)}px)`, transformOrigin: "44% 2%",
    filter: "sepia(0.28) saturate(1.1) brightness(1.06)"};
};

export const Mitxel: React.FC = () => {
  const f = useCurrentFrame();
  const rafagas = D.rafagas as Rafaga[];
  const r = rafagas.find((x) => f >= x.f0 && f < x.f1);
  const enR = r ? itemEn(r, f) : null;
  // doble exposición al volver: la última imagen de la ráfaga sobre la cámara, unos cuadros
  const rd = rafagas.find((x) => f >= x.f1 && f < x.f1 + D.doble.opac.length);
  const sub = (D.subs as Sub[]).find((s) => f >= s.f0 && f < s.f1);
  return (
    <AbsoluteFill style={{background: "#000"}}>
      <div style={{...caja, overflow: "hidden"}}>
        <OffthreadVideo src={staticFile("media/camara.mp4")} muted style={{width: C.w, height: C.h, ...cierre(f)}} />
      </div>
      {r && enR && <Imagen it={enR[0]} rid={r.id} idx={enR[1]} f={f} />}
      {rd && rd.items.length > 0 && (
        <Imagen
          it={rd.items[rd.items.length - 1]} rid={rd.id} idx={rd.items.length - 1}
          style={{opacity: D.doble.opac[f - rd.f1], mixBlendMode: D.doble.modo}}
        />
      )}
      {sub && <Subtitulo s={sub} f={f} />}
    </AbsoluteFill>
  );
};
