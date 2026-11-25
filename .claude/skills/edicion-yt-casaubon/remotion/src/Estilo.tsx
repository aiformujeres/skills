// Skill edicion-yt-casaubon (Manuel Casaubon, YouTube horizontal 16:9). Base común 16:9 (analizar-edicion/base/plantilla-16x9).
// Capa de imagen: cámara a pantalla completa (tmp/cortado.mp4) que casi nunca queda quieta (zoom curva/empuje/punch),
// subtítulo propio en 2 pesos (fina + negrita, palabra por palabra, posición libre, no siempre) y los recursos firma:
// tarjeta lisa (oscura #2A2524 o crema #E4CCB9, 3 letras), cámara oscura 45 % + desenfoque con frase MAYÚS,
// título detrás de la cabeza (recorte de la persona encima) y destello naranja a blanco de 0,5 s.
// Valores medidos: ~/Claude-bases/2026-10-19 analisis edicion formatos YouTube Manu/casaubon/spec.json.
// datos.json lo escribe plan.py de cada video (tiempos en segundos de salida; tamaños y lugares ya calculados ahí).
import React from "react";
import {AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from "remotion";
import datos from "./datos.json";
import {ALTO, ANCHO} from "./zona";
import "./fuentes";

type Pal = {w: string; t: number};
type Linea = {peso: "fina" | "negrita" | "serif"; px: number; palabras?: Pal[]; texto?: string; t?: number; color?: string};
type Recurso = {tipo: string; t0: number; t1: number; [k: string]: unknown};
type Zoom = {t0: number; t1: number; z: number; modo: "punch" | "suave" | "curva" | "empuje"; entra?: number};
type Sub = {t0: number; t1: number; x: number; y: number; ancho: number; alin: "left" | "right" | "center"; lineas: Linea[]};
const D = datos as unknown as {
  n: number; fps: number; recursos: Recurso[]; zoom: Zoom[]; subs: Sub[]; cara: {x: number; y: number};
};
const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const F = (t: number) => Math.round(t * D.fps);
const SUAVE = Easing.inOut(Easing.sin);
const SALE = Easing.bezier(0.16, 1, 0.3, 1);
const ENTRA = 8;      // 0,25 s: entrada y salida de cada palabra (fundido + desenfoque 12 -> 0 px)
const INTER: React.CSSProperties = {fontFamily: "Inter", fontVariationSettings: "'opsz' 32"};
const SERIF: React.CSSProperties = {fontFamily: "Instrument Serif", fontStyle: "italic", fontWeight: 400};
const PESO: Record<string, React.CSSProperties> = {
  fina: {...INTER, fontWeight: 300, letterSpacing: "-0.02em"},
  negrita: {...INTER, fontWeight: 800, letterSpacing: "-0.045em"},
  serif: {...SERIF, letterSpacing: "-0.01em"},
};

// ---------------------------------------------------------------- cámara
// curva: 1 -> z en `entra` s (seno), sostiene y vuelve a 1 en 3,2 s terminando en t1 (spec camara.ida_y_vuelta).
// empuje: 1 -> z lineal en todo el tramo (1,5-1,9 %/s) y vuelve a 1 con el corte de t1.
// suave: 1 -> z con seno en todo el tramo. punch: z fijo (t0 y t1 en cortes).
const escala = (f: number) => {
  const z = D.zoom.find((q) => f >= F(q.t0) && f < F(q.t1));
  if (!z) return 1;
  const a = F(z.t0), b = F(z.t1);
  if (z.modo === "punch") return z.z;
  if (z.modo === "empuje") return interpolate(f, [a, b], [1, z.z], C);
  if (z.modo === "suave") return interpolate(f, [a, b], [1, z.z], {...C, easing: SUAVE});
  const ent = Math.max(2, F(z.entra ?? 0.5));
  const vuelta = Math.min(F(3.2), Math.max(F(0.6), b - a - ent - F(0.3)));
  if (f < a + ent) return interpolate(f, [a, a + ent], [1, z.z], {...C, easing: SUAVE});
  if (f >= b - vuelta) return interpolate(f, [b - vuelta, b], [z.z, 1], {...C, easing: SUAVE});
  return z.z;
};

// cámara oscura: brillo 45 % + desenfoque 6 px mientras hay un recurso "oscura" (entra y sale en 0,2 s)
const oscuridad = (f: number) => {
  let v = 0;
  for (const r of D.recursos) {
    if (r.tipo !== "oscura") continue;
    const a = F(r.t0), b = F(r.t1);
    const entra = a === 0 ? 1 : interpolate(f, [a, a + 6], [0, 1], C);   // si abre el video, oscura desde el 1.er cuadro
    v = Math.max(v, Math.min(entra, interpolate(f, [b - 6, b], [1, 0], C)));
  }
  return v;
};

// palabra que entra con fundido + desenfoque y un halo blanco breve
const Palabra: React.FC<{p: Pal; f: number; style: React.CSSProperties; halo?: boolean}> = ({p, f, style, halo = true}) => {
  const k = interpolate(f, [F(p.t), F(p.t) + ENTRA], [0, 1], {...C, easing: SALE});
  const brillo = halo ? interpolate(f, [F(p.t), F(p.t) + 4, F(p.t) + 14], [0, 0.85, 0], C) : 0;
  return (
    <span style={{...style, opacity: k, filter: `blur(${(1 - k) * 12}px)`, display: "inline-block",
      textShadow: `0 0 ${18 + 30 * brillo}px rgba(255,255,255,${brillo}), 0 3px 22px rgba(0,0,0,0.35)`}}>{p.w}</span>
  );
};

const palabras = (l: Linea, f: number, extra: React.CSSProperties = {}, halo = true) =>
  (l.palabras ?? []).map((p, i) => (
    <React.Fragment key={i}>{i > 0 ? " " : null}<Palabra p={p} f={f} style={extra} halo={halo} /></React.Fragment>
  ));

// título detrás de la cabeza (hook): MAYÚS en perspectiva y el recorte de la persona encima, dentro del mismo zoom
const Titulo3d: React.FC<{r: Recurso; f: number}> = ({r, f}) => {
  const a = F(r.t0), b = F(r.t1);
  // cada línea es un renglón; "junto": true la pone en el renglón anterior (ej. "LA" celeste + "RESISTENCIA" blanco)
  const filas: {texto: string; color?: string}[][] = [];
  for (const l of r.lineas as {texto: string; color?: string; junto?: boolean}[]) {
    if (l.junto && filas.length) filas[filas.length - 1].push(l); else filas.push([l]);
  }
  const pos = r.pos as {x: number; y: number};
  const px = Number(r.px ?? 220);
  const sale = interpolate(f, [b - ENTRA, b], [1, 0], C);
  let k = 0;
  return (
    <div style={{position: "absolute", left: pos.x, top: pos.y, perspective: 1400, opacity: sale}}>
      <div style={{transform: "rotateY(-20deg) rotateX(6deg)", transformOrigin: "left center"}}>
        {filas.map((fila, i) => (
          <div key={i} style={{...INTER, fontWeight: 900, fontSize: px, lineHeight: 0.86, letterSpacing: "-0.045em",
            whiteSpace: "nowrap"}}>
            {fila.flatMap((l) => l.texto.split(" ").map((w) => ({w, color: l.color}))).map(({w, color}, j) => {
              const e = interpolate(f, [a + 3 * k, a + 3 * k + 10], [0, 1], {...C, easing: SALE});
              k++;
              return (
                <span key={j} style={{display: "inline-block", marginRight: "0.18em", opacity: e, color: color ?? "#FFFFFF",
                  filter: `blur(${(1 - e) * 14}px)`, transform: `scale(${1.15 - 0.15 * e})`,
                  textShadow: "0 8px 40px rgba(0,0,0,0.35)"}}>{w}</span>
              );
            })}
          </div>
        ))}
      </div>
    </div>
  );
};

const Persona: React.FC<{r: Recurso; f: number}> = ({r, f}) => {
  const p = r.persona as {desde: number; hasta: number; caja: number[]};
  const n = Math.min(p.hasta, Math.max(p.desde, f));
  const [x0, y0, x1, y1] = p.caja;
  return <Img src={staticFile(`media/persona/${String(n).padStart(5, "0")}.webp`)}
    style={{position: "absolute", left: x0, top: y0, width: x1 - x0, height: y1 - y0}} />;
};

const Camara: React.FC = () => {
  const f = useCurrentFrame();
  const o = oscuridad(f);
  const tit = D.recursos.find((r) => r.tipo === "titulo3d" && f >= F(r.t0) && f < F(r.t1));
  return (
    <AbsoluteFill style={{transform: `scale(${escala(f)})`, transformOrigin: `${D.cara.x}px ${D.cara.y}px`}}>
      <OffthreadVideo src={staticFile("media/cortado.mp4")} muted
        style={{width: ANCHO, height: ALTO, objectFit: "cover",
          filter: o > 0 ? `brightness(${1 - 0.55 * o}) blur(${6 * o}px)` : undefined}} />
      {tit ? <><Titulo3d r={tit} f={f} /><Persona r={tit} f={f} /></> : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- subtítulo en 2 pesos
// Bloque de 1-2 líneas (fina arriba, negrita abajo), lugar izq/der/abajo ya resuelto en plan.py (x, y, ancho, alin).
const Subtitulo: React.FC<{s: Sub}> = ({s}) => {
  const f = useCurrentFrame() + F(s.t0);   // cuadro global: las palabras traen segundos de salida
  const b = F(s.t1);
  const k = interpolate(f, [b - ENTRA, b], [1, 0], C);
  return (
    <div style={{position: "absolute", left: s.x, top: s.y, width: s.ancho, textAlign: s.alin, color: "#FFFFFF",
      opacity: k, filter: k < 1 ? `blur(${(1 - k) * 12}px)` : undefined}}>
      {s.lineas.map((l, i) => (
        <div key={i} style={{...PESO[l.peso], fontSize: l.px, lineHeight: l.peso === "negrita" ? 0.98 : 1.08,
          whiteSpace: "nowrap"}}>{palabras(l, f)}</div>
      ))}
    </div>
  );
};

// ---------------------------------------------------------------- recursos
// tarjeta lisa a pantalla completa (corte seco): cada línea entra a su segundo; empuje 1,00 -> 1,03.
const Tarjeta: React.FC<{r: Recurso}> = ({r}) => {
  const f = useCurrentFrame() + F(r.t0);
  const crema = r.fondo === "crema";
  const col = {fina: crema ? "#2A2524" : "#E4CCB9", negrita: crema ? "#2A2524" : "#FFFFFF",
    serif: crema ? "#2A2524" : "#8E8680"} as Record<string, string>;
  const z = interpolate(f, [F(r.t0), F(r.t1)], [1, 1.03], C);
  const al = {fina: "left", negrita: "center", serif: "right"} as const;
  return (
    <AbsoluteFill style={{background: crema ? "#E4CCB9" : "#2A2524", alignItems: "center", justifyContent: "center"}}>
      <div style={{transform: `scale(${z})`, display: "inline-block"}}>
        {(r.lineas as Linea[]).map((l, i) => {
          const e = interpolate(f, [F(l.t ?? r.t0), F(l.t ?? r.t0) + ENTRA], [0, 1], {...C, easing: SALE});
          return (
            <div key={i} style={{...PESO[l.peso], fontSize: l.px, color: col[l.peso], textAlign: al[l.peso],
              lineHeight: l.peso === "negrita" ? 0.92 : 0.95, whiteSpace: "nowrap", opacity: e,
              filter: `blur(${(1 - e) * 12}px)`, transform: `translateY(${(1 - e) * 14}px)`,
              marginTop: l.peso === "serif" ? "-0.12em" : 0,
              textTransform: l.peso === "negrita" ? "uppercase" : undefined}}>{l.texto}</div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// frase MAYÚS al centro sobre la cámara oscura, palabra por palabra
const Oscura: React.FC<{r: Recurso}> = ({r}) => {
  const f = useCurrentFrame() + F(r.t0);
  const sale = interpolate(f, [F(r.t1) - 6, F(r.t1)], [1, 0], C);
  return (
    <AbsoluteFill style={{alignItems: "center", justifyContent: "center", opacity: sale}}>
      <div style={{textAlign: "center", color: "#FFFFFF"}}>
        {(r.lineas as Linea[]).map((l, i) => (
          <div key={i} style={{...PESO.negrita, fontSize: l.px, lineHeight: 0.98, whiteSpace: "nowrap",
            textTransform: "uppercase"}}>{palabras(l, f, {}, false)}</div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// destello de luz de 0,5 s (spec transiciones.destello_luz): tinte cálido 0,08 s -> lavado durazno #E68B6B -> #FDC588
// 0,17 s -> 2 cuadros blanco -> velo #B06B49 desde el borde derecho que se apaga en 0,25 s. Mezcla screen.
const Destello: React.FC<{r: Recurso}> = ({r}) => {
  const f = useCurrentFrame();
  const t = f / D.fps;
  let capa: React.ReactNode = null;
  if (t < 0.08) {
    capa = <AbsoluteFill style={{background: "radial-gradient(circle at 85% 50%, #E68B6B, #E68B6B00 75%)",
      mixBlendMode: "screen", opacity: interpolate(t, [0, 0.08], [0.2, 0.55], C)}} />;
  } else if (t < 0.25) {
    const k = interpolate(t, [0.08, 0.25], [0, 1], C);
    capa = <AbsoluteFill style={{mixBlendMode: "screen", opacity: 0.55 + 0.45 * k,
      background: `linear-gradient(90deg, ${k < 0.5 ? "#E68B6B" : "#F2A879"}, #FDC588)`}} />;
  } else if (t < 0.25 + 2 / D.fps) {
    capa = <AbsoluteFill style={{background: "#FFFFFF"}} />;
  } else {
    capa = <AbsoluteFill style={{mixBlendMode: "screen", opacity: interpolate(t, [0.317, 0.5], [0.9, 0], C),
      background: "linear-gradient(270deg, #B06B49 0%, #B06B49AA 25%, #B06B4900 60%)"}} />;
  }
  return <>{capa}</>;
};

const Recurso: React.FC<{r: Recurso}> = ({r}) => {
  switch (r.tipo) {
    case "tarjeta": return <Tarjeta r={r} />;
    case "oscura": return <Oscura r={r} />;
    case "destello": return <Destello r={r} />;
    default: return null;   // titulo3d va dentro de la cámara
  }
};

const orden = (r: Recurso) => (r.tipo === "destello" ? 2 : 1);

export const Estilo: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: "#000"}}>
    <Camara />
    {D.subs.map((s, i) => (
      <Sequence key={`s${i}`} from={F(s.t0)} durationInFrames={Math.max(1, F(s.t1) - F(s.t0))} layout="none">
        <Subtitulo s={s} />
      </Sequence>
    ))}
    {[...D.recursos].sort((a, b) => orden(a) - orden(b)).map((r, i) => (
      <Sequence key={i} from={F(r.t0)} durationInFrames={Math.max(1, F(r.t1) - F(r.t0))}>
        <Recurso r={r} />
      </Sequence>
    ))}
  </AbsoluteFill>
);

