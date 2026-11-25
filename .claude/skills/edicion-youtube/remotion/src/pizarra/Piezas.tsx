import React from "react";
import tema from "../tema.json";
import {C, FAM_T, FT, FX, PESO_T, T, clamp, entra, eOut} from "../anim";
import {ancho} from "../medir";
import type {Palabra} from "../tipos";

const P = tema.pizarra;

// fila de arriba: canal a la izquierda, tema a la derecha (aparece con la pizarra)
export const Encabezado: React.FC<{p: number}> = ({p}) => {
  const o = clamp((p - 0.35) / 0.65);
  const st: React.CSSProperties = {position: "absolute", top: P.encabezado_y, fontFamily: FX, fontWeight: 600, fontSize: T.decorativo,
    letterSpacing: 2.8, color: C.tenue, textTransform: "uppercase", opacity: o, whiteSpace: "nowrap"};
  return (
    <>
      {tema.textos.canal && <div style={{...st, left: P.izq}}>{tema.textos.canal}</div>}
      {tema.textos.tema && <div style={{...st, right: 1920 - (tema.marco.x + tema.marco.w)}}>{tema.textos.tema}</div>}
    </>
  );
};

export const Kicker: React.FC<{texto: string; f: number; f0: number}> = ({texto, f, f0}) => {
  const a = entra(f, f0, 16);
  return (
    <div style={{position: "absolute", left: P.izq, top: P.kicker_y, display: "flex", alignItems: "center", gap: 16, opacity: a}}>
      <div style={{width: 40 * a, height: 3, background: C.acento}} />
      <div style={{fontFamily: FX, fontWeight: 700, fontSize: T.etiqueta, letterSpacing: 3.4, color: C.acento,
        textTransform: "uppercase", transform: `translateX(${(1 - a) * -12}px)`, whiteSpace: "nowrap"}}>{texto}</div>
    </div>
  );
};

// titulo en una o dos lineas: la ultima en acento; cada linea sube desde una mascara
export const Titulo: React.FC<{lineas: string[]; f: number; f0: number; tam: number}> = ({lineas, f, f0, tam}) => (
  <div style={{position: "absolute", left: P.izq, top: P.titulo_y}}>
    {lineas.map((l, i) => {
      const a = entra(f, f0 + i * 6, 18);
      return (
        <div key={i} style={{overflow: "hidden", height: tam * 1.04}}>
          <div style={{fontFamily: FT, fontWeight: PESO_T, fontSize: tam, lineHeight: 1.04, textTransform: "uppercase",
            letterSpacing: 0.5, color: i === lineas.length - 1 && lineas.length > 1 ? C.acento : C.tinta, whiteSpace: "nowrap",
            transform: `translateY(${(1 - a) * tam * 1.05}px)`}}>{l}</div>
        </div>
      );
    })}
  </div>
);

// iconos de linea (trazo tinta, detalle en acento) que se dibujan con a = 0..1
export const ICONOS = ["monedas", "sube", "baja", "ciclo", "check", "cruz", "reloj", "idea", "meta", "persona", "alerta",
  "dinero", "calendario", "libro", "barras"];
export const Icono: React.FC<{nombre: string; a: number; tam?: number}> = ({nombre, a, tam = 72}) => {
  const k = {fill: "none", stroke: C.tinta, strokeWidth: 2.6, strokeLinecap: "round" as const, strokeLinejoin: "round" as const,
    pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - a};
  const ac = {...k, stroke: C.acento};
  return (
    <svg width={tam} height={tam} viewBox="0 0 56 56">
      {nombre === "monedas" && (
        <>
          <ellipse cx={24} cy={40} rx={15} ry={5.5} {...k} />
          <path d="M9 40v-7c0 3 6.7 5.5 15 5.5S39 36 39 33v7" {...k} />
          <ellipse cx={24} cy={26} rx={15} ry={5.5} {...k} />
          <path d="M9 26v-7c0 3 6.7 5.5 15 5.5S39 22 39 19v7" {...k} />
          <ellipse cx={24} cy={19} rx={15} ry={5.5} {...ac} />
          <path d="M45 12v14M41 16l4-4 4 4" {...ac} />
        </>
      )}
      {nombre === "sube" && (
        <>
          <path d="M8 46h40" {...k} stroke={C.linea} />
          <path d="M10 38l11-11 8 7 15-16" {...ac} strokeWidth={3} />
          <path d="M35 18h9v9" {...ac} strokeWidth={3} />
        </>
      )}
      {nombre === "baja" && (
        <>
          <path d="M8 46h40" {...k} stroke={C.linea} />
          <path d="M10 14l11 11 8-7 15 16" {...ac} strokeWidth={3} />
          <path d="M35 34h9v-9" {...ac} strokeWidth={3} />
        </>
      )}
      {nombre === "ciclo" && (
        <>
          <path d="M44 24a17 17 0 0 0-31-6" {...k} />
          <path d="M13 9v9h9" {...k} />
          <path d="M12 32a17 17 0 0 0 31 6" {...ac} />
          <path d="M43 47v-9h-9" {...ac} />
        </>
      )}
      {nombre === "check" && (
        <>
          <circle cx={28} cy={28} r={20} {...k} />
          <path d="M19 29l6 6 12-13" {...ac} strokeWidth={3.2} />
        </>
      )}
      {nombre === "cruz" && (
        <>
          <circle cx={28} cy={28} r={20} {...k} />
          <path d="M21 21l14 14M35 21L21 35" {...ac} strokeWidth={3.2} />
        </>
      )}
      {nombre === "reloj" && (
        <>
          <circle cx={28} cy={29} r={20} {...k} />
          <path d="M28 18v11l8 5" {...ac} strokeWidth={3} />
          <path d="M22 5h12" {...k} />
        </>
      )}
      {nombre === "idea" && (
        <>
          <path d="M28 7a13 13 0 0 0-7.5 23.6V37h15v-6.4A13 13 0 0 0 28 7z" {...k} />
          <path d="M22 42h12M24 47h8" {...k} />
          <path d="M28 16v8M24 20h8" {...ac} />
        </>
      )}
      {nombre === "meta" && (
        <>
          <circle cx={26} cy={30} r={19} {...k} />
          <circle cx={26} cy={30} r={11} {...k} />
          <circle cx={26} cy={30} r={3.5} {...ac} />
          <path d="M26 30L47 9M40 9h7v7" {...ac} />
        </>
      )}
      {nombre === "persona" && (
        <>
          <circle cx={28} cy={18} r={9} {...k} />
          <path d="M11 48c0-10 7.6-16 17-16s17 6 17 16" {...ac} />
        </>
      )}
      {nombre === "alerta" && (
        <>
          <path d="M28 8L50 46H6z" {...k} />
          <path d="M28 22v11M28 39v1" {...ac} strokeWidth={3.4} />
        </>
      )}
      {nombre === "dinero" && (
        <>
          <rect x={6} y={15} width={44} height={27} rx={4} {...k} />
          <circle cx={28} cy={28.5} r={6.5} {...ac} />
          <path d="M12 22v1M44 35v1" {...k} strokeWidth={3.4} />
        </>
      )}
      {nombre === "calendario" && (
        <>
          <rect x={8} y={12} width={40} height={36} rx={5} {...k} />
          <path d="M8 22h40M19 7v9M37 7v9" {...k} />
          <path d="M20 33l5 5 11-11" {...ac} strokeWidth={3} />
        </>
      )}
      {nombre === "libro" && (
        <>
          <path d="M28 15c-6-4-13-4-19-2v30c6-2 13-2 19 2 6-4 13-4 19-2V13c-6-2-13-2-19 2z" {...k} />
          <path d="M28 15v30" {...ac} />
        </>
      )}
      {nombre === "barras" && (
        <>
          <path d="M8 47h40" {...k} />
          <path d="M15 41V31M26 41V21" {...k} strokeWidth={6} />
          <path d="M37 41V10" {...ac} strokeWidth={6} />
        </>
      )}
    </svg>
  );
};

// flecha que se dibuja (a = 0..1) con punta al final; punta = [x, y, angulo]
export const Flecha: React.FC<{d: string; a: number; punta: [number, number, number]; color?: string; ancho?: number}> = ({d, a, punta, color = C.acento, ancho: an = 3.2}) => {
  const [px, py, ang] = punta;
  if (a <= 0.001) return null;
  return (
    <g>
      <path d={d} fill="none" stroke={color} strokeWidth={an} strokeLinecap="round" pathLength={1}
        strokeDasharray={1} strokeDashoffset={1 - a} />
      {a > 0.92 && (
        <path d="M-11 -8 L0 0 L-11 8" fill="none" stroke={color} strokeWidth={an} strokeLinecap="round" strokeLinejoin="round"
          transform={`translate(${px} ${py}) rotate(${ang})`} opacity={(a - 0.92) / 0.08} />
      )}
    </g>
  );
};

export const Pildora: React.FC<{x: number; y: number; texto: string; a: number; tam?: number; lleno?: boolean}> = ({x, y, texto, a, tam = T.secundario_min, lleno}) => (
  a <= 0.001 ? null : (
    <div style={{position: "absolute", left: x, top: y, transform: `translate(-50%, -50%) scale(${0.9 + 0.1 * a})`, opacity: a,
      background: lleno ? C.acento : C.fondo, padding: `${tam * 0.2}px ${tam * 0.55}px`, borderRadius: tam, border: `2px solid ${C.acento}`,
      fontFamily: FX, fontWeight: 650, fontSize: tam, lineHeight: 1.15, color: lleno ? "#fff" : C.acento, whiteSpace: "nowrap"}}>{texto}</div>
  )
);

// frase palabra por palabra en lineas ya medidas (medirFrase). Desde acento_desde, en acento; al final, subrayado
// en el color secundario (el unico uso del secundario).
export const Frase: React.FC<{palabras: Palabra[]; lineas: number[][]; acento_desde?: number; x: number; y: number; tam: number; f: number;
  subrayar?: boolean}> = ({palabras, lineas, acento_desde, x, y, tam, f, subrayar = true}) => {
  const ultimo = palabras.length ? palabras[palabras.length - 1][1] : 0;
  const sub = subrayar ? eOut((f - ultimo - 4) / 16) : 0;
  const ac = acento_desde ?? palabras.length;
  const hueco = tam * 0.28;
  return (
    <div style={{position: "absolute", left: x, top: y}}>
      {lineas.map((l, li) => (
        <div key={li} style={{position: "relative", display: "flex", gap: hueco, height: tam * 1.12}}>
          {l.map((i) => {
            const [w, fw] = palabras[i];
            const a = entra(f, fw - 2, 10);
            const enAcento = i >= ac;
            const wpx = enAcento && sub > 0 ? ancho(w, {familia: FAM_T, peso: PESO_T, tam, mayus: true}) : 0;
            return (
              <div key={i} style={{position: "relative", opacity: a, transform: `translateY(${(1 - a) * tam * 0.3}px)`}}>
                {enAcento && sub > 0 && (
                  <div style={{position: "absolute", left: -hueco / 2, bottom: tam * 0.1, height: tam * 0.26,
                    width: (wpx + hueco) * sub, background: C.secundario, opacity: 0.38 * Math.min(1, sub * 4), borderRadius: 4}} />
                )}
                <span style={{position: "relative", fontFamily: FT, fontWeight: PESO_T, fontSize: tam, lineHeight: 1.12,
                  textTransform: "uppercase", color: enAcento ? C.acento : C.tinta, whiteSpace: "nowrap"}}>{w}</span>
              </div>
            );
          })}
        </div>
      ))}
    </div>
  );
};
