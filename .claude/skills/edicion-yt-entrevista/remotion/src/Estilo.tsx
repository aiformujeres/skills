// Skill edicion-yt-entrevista: entrevista por videollamada de Manu Casaubon con el rediseño A "Grafito" (19/10/26).
// Valores: Claude-bases/2026-10-19 analisis edicion formatos YouTube Manu/entrevista/rediseno/REDISENO.md.
// Una sola fuente de imagen: media/cortado.mp4 = el maestro cortado (cámara de Manu a la izquierda y la del invitado a
// la derecha, o lo que digan las cajas). Cada tarjeta recorta su cámara con su caja. datos.json lo escribe plan.py.
// Planos: intro (Manu a cámara, pantalla completa) | doble | solo | placa | broll. Entre planos, corte seco
// (entre placas seguidas cambia solo la frase: ver Placa).
import React from "react";
import {AbsoluteFill, Easing, Freeze, interpolate, OffthreadVideo, staticFile, useCurrentFrame} from "remotion";
import datos from "./datos.json";
import "./fuentes";

type Caja = [number, number, number, number];
type Plano = {
  tipo: "intro" | "doble" | "solo" | "placa" | "broll"; t0: number; t1: number; quien?: "manu" | "invitado";
  cajas?: Record<string, Caja>; foco?: Record<string, [number, number]>; texto?: string; etiqueta?: string;
  fondo?: string; fondo_desde?: number; congelar?: [number, number]; congelar_desde?: number; entra?: boolean;
};
const D = datos as unknown as {
  n: number; fps: number; maestro: {src: string; ancho: number; alto: number}; tema: string; bajada: string;
  rotulos: Record<string, [string, string]>; planos: Plano[]; rotulo_desde: Record<string, number>;
};

// ---------------------------------------------------------------- A · Grafito
export const A = {
  fondo: "#0E1014", sup: "#1A1D23", texto: "#F4F5F7", sec: "#8E95A3", acento: "#7DE6DB", rol: "#C9CED6",
  borde: "1px solid rgba(255,255,255,.07)", sombra: "0 30px 60px -24px rgba(0,0,0,.65)", radio: 28,
  doble: {manu: {x: 100, y: 180, w: 840, h: 735}, invitado: {x: 980, y: 180, w: 840, h: 735}},
  solo: {x: 366, y: 180, w: 1188, h: 760},
};
const curva = Easing.bezier(0.22, 1, 0.36, 1);   // sale rápido, frena suave
const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;
const F = (t: number) => Math.round(t * D.fps);
const fam = "Inter, sans-serif";

// ---------------------------------------------------------------- cámara recortada a la tarjeta
// Recorta de la caja (px del maestro) el rectángulo más grande con el aspecto de la tarjeta, centrado en el foco
// (fracción de la caja) sin salirse de la caja: nunca hay bordes negros ni se ve la otra cámara.
const Camara: React.FC<{caja: Caja; foco?: [number, number]; w: number; h: number; congelar?: [number, number];
  congelarDesde?: number}> = ({caja, foco = [0.5, 0.45], w, h, congelar, congelarDesde}) => {
  const f = useCurrentFrame();
  const [bx, by, bw, bh] = caja;
  const a = w / h;
  const [cw, ch] = bw / bh > a ? [bh * a, bh] : [bw, bw / a];
  const x0 = Math.min(Math.max(bx + foco[0] * bw - cw / 2, bx), bx + bw - cw);
  const y0 = Math.min(Math.max(by + foco[1] * bh - ch / 2, by), by + bh - ch);
  const s = w / cw;
  const video = (
    <OffthreadVideo src={staticFile(D.maestro.src)} muted
      style={{position: "absolute", left: -x0 * s, top: -y0 * s, width: D.maestro.ancho * s,
        height: D.maestro.alto * s, maxWidth: "none", objectFit: "fill"}} />
  );
  // congelar: tapa un pedazo roto de la cámara mostrando un cuadro fijo (la tarjeta igual anima encima)
  if (congelar && f < F(congelar[0])) return <Freeze frame={F(congelar[1])}>{video}</Freeze>;
  // congelar_desde: desde ese segundo la cámara queda en ese cuadro hasta que termina el plano (tapa una cola rota,
  // por ejemplo el desenfoque con que la referencia salía de la intro: Leandro 19/10/26 "se ve medio raro")
  if (congelarDesde !== undefined && f >= F(congelarDesde)) return <Freeze frame={F(congelarDesde)}>{video}</Freeze>;
  return video;
};

// ---------------------------------------------------------------- rótulo dentro de la tarjeta, abajo a la izquierda
// Entra 0,5 s después del primer plano de cada persona: sube 12 px + opacidad en 0,3 s. Después queda fijo.
const Rotulo: React.FC<{quien: string}> = ({quien}) => {
  const f = useCurrentFrame();
  const r = D.rotulos[quien];
  const desde = D.rotulo_desde[quien];
  if (!r || desde === undefined) return null;
  const p = interpolate(f, [F(desde), F(desde) + 9], [0, 1], {...C, easing: curva});
  return (
    <div style={{position: "absolute", left: 24, bottom: 24, padding: "12px 20px", borderRadius: 16,
      background: "rgba(14,16,20,.62)", backdropFilter: "blur(14px)", WebkitBackdropFilter: "blur(14px)",
      opacity: p, transform: `translateY(${(1 - p) * 12}px)`, fontFamily: fam}}>
      <div style={{fontWeight: 600, fontSize: 32, lineHeight: 1.15, letterSpacing: "-0.01em", color: "#fff"}}>{r[0]}</div>
      <div style={{fontWeight: 400, fontSize: 28, lineHeight: 1.2, color: A.rol}}>{r[1]}</div>
    </div>
  );
};

// ---------------------------------------------------------------- tarjeta (radio 28, sin barra de Mac)
const Tarjeta: React.FC<{x: number; y: number; w: number; h: number; p: number; quien: string; q: Plano}> = (
  {x, y, w, h, p, quien, q}) => (
  <div style={{position: "absolute", left: x, top: y, width: w, height: h, borderRadius: A.radio, overflow: "hidden",
    background: A.sup, boxShadow: A.sombra, outline: A.borde, outlineOffset: -1, opacity: p,
    transform: `translateY(${(1 - p) * 24}px) scale(${0.96 + 0.04 * p})`}}>
    <Camara caja={q.cajas![quien]} foco={q.foco?.[quien]} w={w} h={h} congelar={q.congelar} congelarDesde={q.congelar_desde} />
    <Rotulo quien={quien} />
  </div>
);

// entrada a la llamada (reemplaza el zoom con desenfoque de 0,7 s del original): las tarjetas suben 24 px, opacidad
// 0 a 1 y escala 0,96 a 1 en 0,45 s (14 cuadros), la segunda 0,08 s después. Sin entra: corte seco (p = 1).
const entrada = (lf: number, k: number, entra?: boolean) =>
  entra ? interpolate(lf, [k * Math.round(0.08 * D.fps), k * Math.round(0.08 * D.fps) + 14], [0, 1], {...C, easing: curva}) : 1;

// ---------------------------------------------------------------- pastilla del tema (fija en doble, solo y placa)
const Tema: React.FC<{p?: number}> = ({p = 1}) => (
  <div style={{position: "absolute", left: 0, right: 0, top: 54, display: "flex", justifyContent: "center", opacity: p}}>
    <div style={{background: A.sup, borderRadius: 999, padding: "14px 30px", display: "flex", gap: 16,
      alignItems: "baseline", outline: A.borde, outlineOffset: -1, fontFamily: fam, lineHeight: 1}}>
      <span style={{fontWeight: 650, fontSize: 40, letterSpacing: "-0.02em", color: A.texto}}>{D.tema}</span>
      <span style={{fontWeight: 400, fontSize: 32, color: A.sec}}>{D.bajada}</span>
    </div>
  </div>
);

// ---------------------------------------------------------------- placa de pregunta
// Frase normal, Inter 700 112 px, palabra clave (entre *asteriscos* en plan.py) en menta. Entra por corte; cada palabra
// sube 32 px + opacidad en 0,35 s, 0,05 s entre palabras. Sale con fundido de 0,25 s. Fondo liso (diseño A). El b-roll
// oscurecido detrás solo llega si Manu lo pidió ("fondo_pedido" en plan.py; planos.py lo saca si no).
// Placas seguidas (una por pregunta, siguen la voz de Manu; Leandro 19/10/26): la frase vieja se va en 4 cuadros
// (0,13 s) y la nueva entra palabra por palabra; cada pregunta lleva su número (Pregunta 1, 2, 3...): la etiqueta
// vieja se va con la frase y la nueva entra con la primera palabra (si fuera la misma, queda fija sin parpadear).
const vecinas = (q: Plano) => {
  const i = D.planos.findIndex((p) => p.t0 === q.t0 && p.tipo === q.tipo);
  const ant = D.planos[i - 1], sig = D.planos[i + 1];
  return {viene: ant?.tipo === "placa" && Math.abs(ant.t1 - q.t0) < 0.02 ? ant : undefined,
          sigue: sig?.tipo === "placa" && Math.abs(sig.t0 - q.t1) < 0.02 ? sig : undefined};
};
const Placa: React.FC<{q: Plano; lf: number; dur: number}> = ({q, lf, dur}) => {
  const fpal = Math.round(0.35 * D.fps), entre = 0.05 * D.fps;
  const {viene, sigue} = vecinas(q);
  const sale = interpolate(lf, [dur - (sigue ? 4 : Math.round(0.25 * D.fps)), dur], [1, 0], C);
  const etiq = (viene?.etiqueta === q.etiqueta ? 1 : interpolate(lf, [0, fpal], [0, 1], {...C, easing: curva})) *
    (sigue?.etiqueta === q.etiqueta ? 1 : sale);
  // palabras: lo que va entre *asteriscos* es la clave; la puntuación pegada ("*data analytics*?") viaja con su palabra
  const grupos: {w: string; clave: boolean}[][] = [];
  let espacio = true;
  (q.texto ?? "").split("*").forEach((seg, i) => {
    for (const parte of seg.split(/(\s+)/)) {
      if (!parte) continue;
      if (/^\s+$/.test(parte)) { espacio = true; continue; }
      if (espacio || !grupos.length) grupos.push([]);
      grupos[grupos.length - 1].push({w: parte, clave: i % 2 === 1});
      espacio = false;
    }
  });
  return (
    <AbsoluteFill style={{background: A.fondo}}>
      {q.fondo ? (
        <AbsoluteFill style={{filter: "brightness(0.42) saturate(0.85) blur(6px)", transform: "scale(1.04)"}}>
          <OffthreadVideo src={staticFile(q.fondo)} muted startFrom={F(q.fondo_desde ?? 0)}
            style={{width: 1920, height: 1080, objectFit: "cover"}} />
        </AbsoluteFill>
      ) : null}
      {q.fondo ? <AbsoluteFill style={{background: "rgba(14,16,20,.45)"}} /> : null}
      <Tema />
      <div style={{position: "absolute", left: 210, right: 210, top: 0, bottom: 0, display: "flex",
        flexDirection: "column", justifyContent: "center", alignItems: "center", textAlign: "center", gap: 36,
        fontFamily: fam}}>
        <div style={{fontWeight: 500, fontSize: 32, color: A.sec, opacity: etiq}}>{q.etiqueta}</div>
        <div style={{fontWeight: 700, fontSize: 112, lineHeight: 1.04, letterSpacing: "-0.035em", color: A.texto,
          maxWidth: 1500, textWrap: "balance", opacity: sale} as React.CSSProperties}>
          {grupos.map((g, k) => {
            const p = interpolate(lf, [k * entre, k * entre + fpal], [0, 1], {...C, easing: curva});
            return (
              <React.Fragment key={k}>
                <span style={{display: "inline-block", opacity: p, transform: `translateY(${(1 - p) * 32}px)`}}>
                  {g.map((t, j) => <span key={j} style={{color: t.clave ? A.acento : undefined}}>{t.w}</span>)}
                </span>{" "}
              </React.Fragment>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- plano de cada momento
const PlanoActual: React.FC<{q: Plano}> = ({q}) => {
  const f = useCurrentFrame();
  const lf = f - F(q.t0), dur = F(q.t1) - F(q.t0);
  switch (q.tipo) {
    case "intro":
      return (
        <AbsoluteFill style={{overflow: "hidden"}}>
          <Camara caja={q.cajas!.intro} foco={q.foco?.intro} w={1920} h={1080} congelar={q.congelar} congelarDesde={q.congelar_desde} />
        </AbsoluteFill>
      );
    case "doble":
      return (
        <AbsoluteFill style={{background: A.fondo}}>
          <Tema p={q.entra ? interpolate(lf, [0, 6], [0, 1], C) : 1} />
          {(["manu", "invitado"] as const).map((k, i) => (
            <Tarjeta key={k} {...A.doble[k]} p={entrada(lf, i, q.entra)} quien={k} q={q} />
          ))}
        </AbsoluteFill>
      );
    case "solo":
      return (
        <AbsoluteFill style={{background: A.fondo}}>
          <Tema p={q.entra ? interpolate(lf, [0, 6], [0, 1], C) : 1} />
          <Tarjeta {...A.solo} p={entrada(lf, 0, q.entra)} quien={q.quien ?? "invitado"} q={q} />
        </AbsoluteFill>
      );
    case "placa":
      return <Placa q={q} lf={lf} dur={dur} />;
    case "broll":   // b-roll sin texto a pantalla completa, por corte (stock de Pexels o capturas reales)
      return (
        <AbsoluteFill style={{background: A.fondo}}>
          <OffthreadVideo src={staticFile(q.fondo!)} muted startFrom={F(q.fondo_desde ?? 0)}
            style={{width: 1920, height: 1080, objectFit: "cover"}} />
        </AbsoluteFill>
      );
    default:
      return null;
  }
};

export const Estilo: React.FC = () => {
  const f = useCurrentFrame();
  const q = D.planos.find((p) => f >= F(p.t0) && f < F(p.t1)) ?? D.planos[D.planos.length - 1];
  return (
    <AbsoluteFill style={{backgroundColor: A.fondo}}>
      <PlanoActual key={`${q.tipo}-${q.t0}`} q={q} />
    </AbsoluteFill>
  );
};
