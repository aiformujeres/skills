// Persona: el cuadro real de la base 24 (base24/cuadros_base, ya con base.cube) con la cámara de camara.tsx.
// - <Persona>: el cuadro y, si estilo.ts > FONDO.tinte, el tinte del fondo en UNA sola capa: canvas del color con
//   alfa = (255 - máscara) · opacidad (la máscara es blanca en Persona: la cara y la ropa no se tiñen).
// - <CrisRecortada>: solo Persona (alfa = máscara), para poner encima de lo que va "detrás de la cabeza".
// Los canvas se rearman en cada cuadro (key={f}) y retienen el render (delayRender) hasta terminar de dibujar.
import React, {useEffect, useRef, useState} from "react";
import {Img, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame} from "remotion";
import {CRIS_H, CRIS_W, archivo} from "./base";
import {CamaraCris} from "./camara";
import {FONDO} from "./estilo";

export const cuadroCris = (f: number) => staticFile(`base24/cuadros_base/${archivo(f)}.jpg`);
export const mascaraCris = (f: number) => staticFile(`base24/mascaras/${archivo(f)}.png`);

const LLENO: React.CSSProperties = {position: "absolute", left: 0, top: 0, width: CRIS_W, height: CRIS_H};

// ---------------------------------------------------------------- imágenes (pocas en memoria: tinte y recorte comparten)
const cache = new Map<string, Promise<HTMLImageElement>>();
const cargar = (src: string): Promise<HTMLImageElement> => {
  const ya = cache.get(src);
  if (ya) return ya;
  const p = new Promise<HTMLImageElement>((ok, mal) => {
    const im = new Image();
    im.onload = () => ok(im);
    im.onerror = () => mal(new Error(`persona: no carga ${src}`));
    im.src = src;
  });
  cache.set(src, p);
  if (cache.size > 12) cache.delete(cache.keys().next().value as string);
  return p;
};
const pixeles = (im: HTMLImageElement) => {
  const c = document.createElement("canvas");
  c.width = CRIS_W;
  c.height = CRIS_H;
  const ctx = c.getContext("2d", {willReadFrequently: true})!;
  ctx.drawImage(im, 0, 0, CRIS_W, CRIS_H);
  return ctx.getImageData(0, 0, CRIS_W, CRIS_H);
};

// ---------------------------------------------------------------- un canvas que retiene el render hasta dibujar
type Dibujar = (ctx: CanvasRenderingContext2D) => Promise<void>;
const Lienzo: React.FC<{dibujar: Dibujar; nombre: string; estilo?: React.CSSProperties}> = ({dibujar, nombre, estilo}) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [espera] = useState(() => delayRender(nombre));
  useEffect(() => {
    let listo = false;
    const soltar = () => {
      if (listo) return;
      listo = true;
      continueRender(espera);
    };
    const ctx = ref.current?.getContext("2d", {willReadFrequently: true});
    if (!ctx) {
      soltar();
      return;
    }
    dibujar(ctx).then(
      () => soltar(),
      (e) => {
        if (!listo) cancelRender(e);
      },
    );
    return soltar;
  }, [dibujar, espera]);
  return <canvas ref={ref} width={CRIS_W} height={CRIS_H} style={{...LLENO, ...estilo}} />;
};

// ---------------------------------------------------------------- tinte del fondo
const Tinte: React.FC<{f: number; color: string; opacidad: number; mezcla: "normal" | "multiply"}> = ({f, color, opacidad, mezcla}) => {
  const [dibujar] = useState<Dibujar>(() => async (ctx: CanvasRenderingContext2D) => {
    const m = pixeles(await cargar(mascaraCris(f)));
    // el color tal cual lo entiende el navegador (cualquier color CSS), en todo el lienzo
    ctx.fillStyle = color;
    ctx.fillRect(0, 0, CRIS_W, CRIS_H);
    const img = ctx.getImageData(0, 0, CRIS_W, CRIS_H);
    const d = img.data;
    const k = opacidad / 255;
    for (let i = 0; i < d.length; i += 4) d[i + 3] = (255 - m.data[i]) * d[i + 3] * k;
    ctx.putImageData(img, 0, 0);
  });
  return <Lienzo dibujar={dibujar} nombre={`tinte ${f}`} estilo={{mixBlendMode: mezcla}} />;
};

/** El cuadro de Persona con la cámara (y el tinte del fondo si el estilo lo pide). */
export const Persona: React.FC = () => {
  const f = useCurrentFrame();
  const t = FONDO.tinte;
  return (
    <CamaraCris>
      <Img src={cuadroCris(f)} style={LLENO} />
      {t && t.opacidad > 0 ? (
        <Tinte key={f} f={f} color={t.color} opacidad={Math.min(1, t.opacidad)} mezcla={t.mezcla} />
      ) : null}
    </CamaraCris>
  );
};

// ---------------------------------------------------------------- Persona sola, para ir encima
const Recorte: React.FC<{f: number}> = ({f}) => {
  const [dibujar] = useState<Dibujar>(() => async (ctx: CanvasRenderingContext2D) => {
    const [cuadro, mascara] = await Promise.all([cargar(cuadroCris(f)), cargar(mascaraCris(f))]);
    const img = pixeles(cuadro);
    const m = pixeles(mascara);
    for (let i = 0; i < img.data.length; i += 4) img.data[i + 3] = m.data[i];
    ctx.putImageData(img, 0, 0);
  });
  return <Lienzo dibujar={dibujar} nombre={`recorte ${f}`} />;
};

/** Solo Persona (alfa = máscara) con la cámara: va encima de lo que queda "detrás de la cabeza". */
export const CrisRecortada: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <CamaraCris>
      <Recorte key={f} f={f} />
    </CamaraCris>
  );
};
