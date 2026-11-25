// Gráficos de Heras (skill edicion-heras, remotion/src/Graficos.tsx) pasados a 24 cps y a las reglas de la tanda (03/10):
// - tiempos x0,8 con el ritmo común de movimiento.ts (entra 8, sale 5, escalón 2, cruce 5). Ningún movimiento de
//   entrada dura más de 8 cuadros: los que a 30 eran más largos quedan en 8 (los retrasos sí van x0,8).
// - curvas solo de CURVAS: los resortes de Heras (damping 10-15, rebotaban hasta 13 %) son CURVAS.resorte*, con
//   amortiguación crítica. La flecha usa CURVAS.flecha (la de Heras se pasaba).
// - solo se anima transform y opacidad: sin desenfoque (ni el de movimiento), el reflejo y el flotar van con translate,
//   el letterSpacing del título Anton es un translateX por letra y el brillo del contador es una capa con opacidad.
// - salida de 5 cuadros en todos (también la palabra gigante); 0 solo si el elemento termina justo en un corte.
// - viñeta y grano apagados: solo salen si se piden con vineta / grano = true.
// Tiempos de los elementos en segundos; x, y = centro en el cuadro de 1080x1920.
// Letras: las de LETRA de estilo.ts (gigante, titulo, serif, sans). Color de texto por defecto: COLOR.texto.
// Los tipos de TIPOS_PROPIOS (estilo.ts) se dibujan acá también, en su capa (pantallas.ts: capaDe).
import React from "react";
import {AbsoluteFill, Img, Sequence, interpolate, staticFile, useCurrentFrame} from "remotion";
import {CORTES, FPS, cuadro, de30} from "./base";
import {COLOR, LETRA, type Letra, type Pantalla} from "./estilo";
import {C, CURVAS, RITMO, salida as salidaFinal, salidaCruce, validarRitmo} from "./movimiento";
import {capaDe, propio} from "./pantallas";
import "./fuentes";

// ---------------------------------------------------------------- tipos (los de datos.ts de Heras)
export type Icono = "check" | "x";

export type Elemento =
  // detras: false = gigante fuera del plano abierto (escena en capas): va en la capa "frente", encima de todo
  | {tipo: "gigante"; ini: number; fin: number; txt: string; tam: number; pop: number; y: number; color?: string; detras?: boolean}
  | {tipo: "serif"; ini: number; fin: number; txt: string; x: number; y: number; tam: number; italica: boolean; color?: string}
  | {tipo: "anton"; ini: number; fin: number; txt: string; x: number; y: number; tam: number; color?: string}
  // palabra suelta, sin caja (LETRA.sans o la que se pase)
  | {tipo: "palabra"; ini: number; fin: number; txt: string; x: number; y: number; tam: number; color?: string; letra?: Letra}
  | {
      tipo: "pildora";
      ini: number;
      fin: number;
      txt: string;
      x: number;
      y: number;
      tam: number;
      alto: number;
      icono?: Icono;
      fondo?: string;
      rodarEntrada?: boolean;
      rodarSalida?: boolean;
    }
  | {
      tipo: "contador";
      ini: number;
      fin: number;
      x: number;
      y: number;
      tam: number;
      desde?: number;
      hasta: number;
      prefijo: string;
      sufijo: string;
      digitos: number;
      puntos: boolean;
      tContar: number;
      durContar: number;
      sub?: string;
      tamSub?: number;
      rodarEntrada?: boolean;
      rodarSalida?: boolean;
    }
  | {
      tipo: "circulo";
      ini: number;
      fin: number;
      src: string;
      x: number;
      y: number;
      ancho: number;
      flotar: boolean;
      circulo: boolean;
      rodarEntrada?: boolean;
      rodarSalida?: boolean;
    }
  | {tipo: "flecha"; ini: number; fin: number; y: number};

export type TipoElemento = Elemento["tipo"];
export type De<T extends TipoElemento> = Extract<Elemento, {tipo: T}>;

export type GraficosProps = {
  elementos: Pantalla[];
  /** brillo detrás de cifras, títulos e iconos (fijo; ya no trae desenfoque de movimiento) */
  premium?: boolean;
  /** "detras" = lo que va detrás de la persona, "frente" = escena (dentro de <Camara>), "pantalla" = fijo (fuera de
   *  <Camara>). Sin capa = todo. */
  capa?: "detras" | "frente" | "pantalla";
  /** apagados salvo que se pidan con true */
  vineta?: boolean;
  grano?: boolean;
};

// ---------------------------------------------------------------- ritmo
const ENTRA = RITMO.entra; // 8 (Heras: 12 a 30)
const SALE = RITMO.sale; // 5 (Heras: 7)
const ESCALON = RITMO.escalon; // 2 (Heras: 3)
const RODAR = RITMO.cruce; // 5 (Heras: 6)
validarRitmo(ENTRA, SALE, "graficos");

/** Tramo de entrada [a, b] pensado a 30 cps -> a 24: arranca en a·0,8 y dura (b - a)·0,8, como mucho ENTRA. */
const en = (a30: number, b30: number): [number, number] => {
  const a = de30(a30);
  return [a, a + Math.min(ENTRA, de30(b30 - a30))];
};

/** 0 -> 1 durante la salida: los últimos `sale` cuadros (0 = corta en seco, solo en un corte) o, rodando, un cruce de
 *  RODAR cuadros después del final con la pieza que entra en el mismo lugar. */
const salida = (lf: number, dur: number, sale: number, rodar?: boolean) =>
  rodar ? salidaCruce(lf, dur) : salidaFinal(lf, dur, sale);

// ---------------------------------------------------------------- look (igual que Heras)
// Mismo vidrio oscuro que las tarjetas PNG del original (relleno 27,29,36 al 65-73 %, borde gris de 2 px, sombra)
const VIDRIO: React.CSSProperties = {
  background: "linear-gradient(180deg, rgba(31,33,41,0.64) 0%, rgba(24,26,32,0.74) 50%, rgba(31,33,41,0.64) 100%)",
  border: "2px solid rgba(205,205,205,0.34)",
  boxShadow: "0 6px 30px rgba(0,0,0,0.36), inset 0 1px 0 rgba(255,255,255,0.10)",
  boxSizing: "border-box",
};
const SOMBRA_TXT = "0 4px 22px rgba(0,0,0,0.75), 0 2px 6px rgba(0,0,0,0.45)";
const Premium = React.createContext(false);
// sutil: con 0,45 tiraba a neón (30/09/26)
const BRILLO_PREMIUM = "0 0 30px rgba(255,255,255,0.24), 0 0 80px rgba(255,255,255,0.1), 0 6px 34px rgba(0,0,0,0.7)";

// Reflejo que cruza el vidrio una vez al entrar. Va con translate en % de su propio ancho (38 % del vidrio): el
// recorrido de Heras, de -60 % a 140 % del vidrio, es de -60/0,38 a 140/0,38 % del reflejo.
const ANCHO_BRILLO = 0.38;
const Brillo: React.FC<{lf: number; desde: number}> = ({lf, desde}) => (
  <div
    style={{
      position: "absolute",
      top: "-60%",
      bottom: "-60%",
      left: 0,
      width: `${ANCHO_BRILLO * 100}%`,
      rotate: "18deg",
      translate: `${interpolate(lf, [desde, desde + de30(16)], [-60 / ANCHO_BRILLO, 140 / ANCHO_BRILLO], {...C, easing: CURVAS.inOut})}% 0px`,
      background: "linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.2) 50%, rgba(255,255,255,0) 100%)",
    }}
  />
);

// Círculo verde con tilde o rojo con X: el círculo crece (sin rebote) y el trazo se dibuja
const IconoSvg: React.FC<{tipo: Icono; d: number; lf: number}> = ({tipo, d, lf}) => {
  const trazo = {
    stroke: "#fff",
    strokeWidth: 11,
    fill: "none",
    strokeLinecap: "round",
    strokeLinejoin: "round",
    pathLength: 1,
    strokeDasharray: 1,
  } as const;
  const dibujar = (a30: number, b30: number) => {
    const [a, b] = en(a30, b30);
    return {
      strokeDashoffset: interpolate(lf, [a, b], [1, 0], {...C, easing: CURVAS.entra}),
      opacity: interpolate(lf, [a, a + de30(1)], [0, 1], C),
    };
  };
  return (
    <svg
      width={d}
      height={d}
      viewBox="0 0 100 100"
      style={{
        flexShrink: 0,
        overflow: "visible",
        scale: interpolate(lf, en(2, 16), [0, 1], {...C, easing: CURVAS.resorte}),
      }}
    >
      <circle cx={50} cy={50} r={50} fill={tipo === "check" ? "#2ECC71" : "#E80018"} />
      {tipo === "check" ? (
        <path d="M27.5 51 L45 69 L75 32.5" {...trazo} {...dibujar(7, 15)} />
      ) : (
        <>
          <path d="M31 31 L69 69" {...trazo} {...dibujar(6, 11)} />
          <path d="M69 31 L31 69" {...trazo} {...dibujar(9, 14)} />
        </>
      )}
    </svg>
  );
};

type PropsDe<T extends TipoElemento> = {el: De<T>; dur: number; sale?: number};

// ---------------------------------------------------------------- píldora de vidrio (con ícono opcional)
export const Pildora: React.FC<PropsDe<"pildora">> = ({el, dur, sale = SALE}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur, sale, el.rodarSalida);
  const conIcono = Boolean(el.icono);
  const d0 = el.rodarEntrada ? de30(2) : 0;
  const sube = interpolate(lf, [d0, d0 + ENTRA], [el.rodarEntrada ? 64 : 38, 0], {...C, easing: CURVAS.resorte});
  return (
    <div
      style={{
        position: "absolute",
        left: el.x,
        top: el.y,
        height: el.alto,
        borderRadius: el.alto / 2,
        display: "flex",
        alignItems: "center",
        whiteSpace: "nowrap",
        overflow: "hidden",
        paddingLeft: conIcono ? 44 : 47,
        paddingRight: 47,
        ...VIDRIO,
        ...(el.fondo ? {background: el.fondo} : {}),
        translate: `-50% calc(-50% + ${sube + (el.rodarSalida ? -80 : -12) * sal}px)`,
        scale:
          interpolate(lf, [0, ENTRA], [0.82, 1], {...C, easing: CURVAS.resorte, output: "perceptual-scale"}) * (1 - 0.06 * sal),
        opacity: interpolate(lf, el.rodarEntrada ? en(2, 7) : en(0, 5), [0, 1], C) * (1 - sal),
      }}
    >
      {el.icono ? <IconoSvg tipo={el.icono} d={el.alto - 36} lf={lf} /> : null}
      <span
        style={{
          marginLeft: conIcono ? 21 : 0,
          fontFamily: LETRA.sans.familia,
          fontWeight: LETRA.sans.peso,
          fontSize: el.tam,
          letterSpacing: -1,
          lineHeight: 1,
          color: "#fff",
          translate: `${interpolate(lf, en(3, 14), [-18, 0], {...C, easing: CURVAS.entra})}px 2px`,
          opacity: interpolate(lf, en(3, 10), [0, 1], C),
        }}
      >
        {el.txt}
      </span>
      <Brillo lf={lf} desde={de30(6)} />
    </div>
  );
};

// ---------------------------------------------------------------- título en serif, palabra por palabra
export const TituloSerif: React.FC<PropsDe<"serif">> = ({el, dur, sale = SALE}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur, sale);
  const palabras = el.txt.split(" ");
  return (
    <div
      style={{
        position: "absolute",
        left: el.x,
        top: el.y,
        translate: `-50% calc(-50% + ${-10 * sal}px)`,
        whiteSpace: "nowrap",
        fontFamily: LETRA.serif.familia,
        fontWeight: LETRA.serif.peso,
        fontStyle: el.italica ? "italic" : "normal",
        fontSize: el.tam,
        lineHeight: 1,
        color: el.color ?? COLOR.texto,
        textShadow: SOMBRA_TXT,
        opacity: 1 - sal,
      }}
    >
      {palabras.map((p, i) => {
        const d = i * ESCALON;
        return (
          <React.Fragment key={i}>
            <span
              style={{
                display: "inline-block",
                translate: `0px ${interpolate(lf, [d, d + ENTRA], [34, 0], {...C, easing: CURVAS.entra})}px`,
                opacity: interpolate(lf, [d, d + de30(7)], [0, 1], C),
              }}
            >
              {p}
            </span>
            {i < palabras.length - 1 ? " " : null}
          </React.Fragment>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- título en Anton que cae y se cierra
// Heras animaba letterSpacing de tam·0,18 a 2 (recalcula el texto en cada cuadro). Acá el espacio queda fijo en 2 y
// cada letra se corre desde el centro lo que le sobraba: (i - medio)·extra. Mismo dibujo, solo transform.
export const TituloAnton: React.FC<PropsDe<"anton">> = ({el, dur, sale = SALE}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur, sale);
  const premium = React.useContext(Premium);
  const extra = interpolate(lf, [0, ENTRA], [el.tam * 0.18 - 2, 0], {...C, easing: CURVAS.entra});
  const letras = Array.from(el.txt);
  const medio = (letras.length - 1) / 2;
  return (
    <div
      style={{
        position: "absolute",
        left: el.x,
        top: el.y,
        translate: "-50% -50%",
        whiteSpace: "nowrap",
        fontFamily: LETRA.titulo.familia,
        fontWeight: LETRA.titulo.peso,
        fontSize: el.tam,
        lineHeight: 1,
        color: el.color ?? COLOR.texto,
        letterSpacing: 2,
        paddingLeft: 2,
        textShadow: premium ? BRILLO_PREMIUM : "0 0 32px rgba(255,255,255,0.35), 0 6px 34px rgba(0,0,0,0.7)",
        scale:
          interpolate(lf, [0, ENTRA], [1.45, 1], {...C, easing: CURVAS.resorte, output: "perceptual-scale"}) * (1 - 0.08 * sal),
        opacity: interpolate(lf, en(0, 3), [0, 1], C) * (1 - sal),
      }}
    >
      {letras.map((l, i) => (
        <span key={i} style={{display: "inline-block", whiteSpace: "pre", translate: `${(i - medio) * extra}px 0px`}}>
          {l}
        </span>
      ))}
    </div>
  );
};

// ---------------------------------------------------------------- palabra gigante del hook (ahora con salida)
export const Gigante: React.FC<PropsDe<"gigante">> = ({el, dur, sale = SALE}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur, sale);
  const premium = React.useContext(Premium);
  return (
    <div
      style={{
        position: "absolute",
        left: 540,
        top: el.y,
        translate: "-50% -50%",
        whiteSpace: "nowrap",
        fontFamily: LETRA.gigante.familia,
        fontWeight: LETRA.gigante.peso,
        fontSize: el.tam,
        lineHeight: 1,
        color: el.color ?? COLOR.texto,
        letterSpacing: 2,
        paddingLeft: 2,
        textShadow: premium ? BRILLO_PREMIUM : "0 8px 36px rgba(0,0,0,0.7), 0 0 26px rgba(255,255,255,0.18)",
        scale:
          interpolate(lf, [0, ENTRA], [el.pop + 0.22, 1], {...C, easing: CURVAS.resorteFirme, output: "perceptual-scale"}) *
          (1 - 0.06 * sal),
        rotate: `${interpolate(lf, [0, ENTRA], [-3.5, 0], {...C, easing: CURVAS.entra})}deg`,
        opacity: interpolate(lf, en(0, 2), [0.2, 1], C) * (1 - sal),
      }}
    >
      {el.txt}
    </div>
  );
};

// ---------------------------------------------------------------- palabra suelta (sin caja): sube 24 px y aparece
export const Palabra: React.FC<PropsDe<"palabra">> = ({el, dur, sale = SALE}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur, sale);
  const letra = el.letra ?? LETRA.sans;
  return (
    <div
      style={{
        position: "absolute",
        left: el.x,
        top: el.y,
        translate: `-50% calc(-50% + ${interpolate(lf, [0, ENTRA], [24, 0], {...C, easing: CURVAS.entra}) - 10 * sal}px)`,
        whiteSpace: "nowrap",
        fontFamily: letra.familia,
        fontWeight: letra.peso,
        fontSize: el.tam,
        lineHeight: 1,
        color: el.color ?? COLOR.texto,
        textShadow: SOMBRA_TXT,
        opacity: interpolate(lf, en(0, 6), [0, 1], C) * (1 - sal),
      }}
    >
      {el.txt}
    </div>
  );
};

// ---------------------------------------------------------------- contador tipo odómetro
// Cada dígito es una tira que rueda; al llegar late y brilla. El brillo es una segunda copia del número con letra
// transparente y sombra blanca fija: lo que se anima es la opacidad de esa capa (antes, el alfa del textShadow).
export const Contador: React.FC<PropsDe<"contador">> = ({el, dur, sale = SALE}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur, sale, el.rodarSalida);
  const t0 = cuadro(el.tContar) - cuadro(el.ini);
  const t1 = Math.max(t0 + 1, t0 + cuadro(el.durContar));
  const v = interpolate(lf, [t0, t1], [el.desde ?? 0, el.hasta], {...C, easing: CURVAS.entra});
  const late = interpolate(lf, [t1 - de30(1), t1 + de30(4), t1 + de30(16)], [1, 1.09, 1], {
    ...C,
    easing: [CURVAS.entra, CURVAS.inOut],
  });
  const premium = React.useContext(Premium);
  const brillo = interpolate(lf, [t1 - de30(1), t1 + de30(4), t1 + de30(24)], premium ? [0.35, 0.85, 0.4] : [0.3, 0.85, 0.35], C);
  const H = el.tam * 1.08;
  const celdas: React.ReactNode[] = [];
  for (let p = el.digitos - 1; p >= 0; p--) {
    const off = (v / Math.pow(10, p)) % 10;
    const cuenta = p === 0 ? 1 : interpolate(v, [Math.pow(10, p) * 0.5, Math.pow(10, p)], [0.28, 1], C);
    celdas.push(
      <span
        key={p}
        style={{
          display: "inline-block",
          position: "relative",
          width: "0.48em",
          height: H,
          verticalAlign: "top",
          // recorta arriba y abajo; el margen de los costados deja respirar el brillo del número
          overflow: "hidden",
          paddingLeft: 40,
          paddingRight: 40,
          marginLeft: -40,
          marginRight: -40,
          boxSizing: "content-box",
          opacity: cuenta,
        }}
      >
        <span
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: 0,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            translate: `0px ${-off * H}px`,
          }}
        >
          {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0].map((d, i) => (
            <span key={i} style={{height: H, lineHeight: `${H}px`}}>
              {d}
            </span>
          ))}
        </span>
      </span>,
    );
    if (el.puntos && p > 0 && p % 3 === 0) {
      celdas.push(
        <span key={`punto${p}`} style={{display: "inline-block", height: H, lineHeight: `${H}px`, verticalAlign: "top"}}>
          .
        </span>,
      );
    }
  }
  const numero = (capaBrillo: boolean) => (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        translate: "-50% -50%",
        whiteSpace: "nowrap",
        fontFamily: LETRA.titulo.familia,
        fontWeight: LETRA.titulo.peso,
        fontSize: el.tam,
        height: H,
        lineHeight: `${H}px`,
        color: capaBrillo ? "transparent" : COLOR.texto,
        textShadow: capaBrillo
          ? `0 0 34px rgba(255,255,255,1)${premium ? ", 0 0 90px rgba(255,255,255,0.4)" : ""}`
          : "0 8px 34px rgba(0,0,0,0.7)",
        opacity: capaBrillo ? brillo : 1,
      }}
    >
      <span style={{display: "inline-block", verticalAlign: "top"}}>{el.prefijo}</span>
      {celdas}
      <span style={{display: "inline-block", verticalAlign: "top"}}>{el.sufijo}</span>
    </div>
  );
  return (
    <div
      style={{
        position: "absolute",
        left: el.x,
        top: el.y,
        width: 0,
        height: 0,
        translate: `0px ${interpolate(lf, [0, ENTRA], [el.rodarEntrada ? 64 : 30, 0], {...C, easing: CURVAS.entra}) + (el.rodarSalida ? -64 : -10) * sal}px`,
        scale: interpolate(lf, en(0, 14), [0.86, 1], {...C, easing: CURVAS.resorte, output: "perceptual-scale"}) * late,
        opacity: interpolate(lf, en(0, 6), [0, 1], C) * (1 - sal),
      }}
    >
      {numero(false)}
      {numero(true)}
      {el.sub ? (
        <div
          style={{
            position: "absolute",
            left: 0,
            top: el.tam * 0.62,
            translate: `-50% calc(-50% + ${interpolate(lf, en(8, 20), [16, 0], {...C, easing: CURVAS.entra})}px)`,
            whiteSpace: "nowrap",
            fontFamily: LETRA.serif.familia,
            fontWeight: LETRA.serif.peso,
            fontSize: el.tamSub ?? 56,
            lineHeight: 1,
            color: "rgba(255,255,255,0.92)",
            textShadow: SOMBRA_TXT,
            opacity: interpolate(lf, en(8, 16), [0, 1], C),
          }}
        >
          {el.sub}
        </div>
      ) : null}
    </div>
  );
};

// ---------------------------------------------------------------- ícono 3D en círculo de vidrio
// El círculo crece, el ícono cae girando (sin rebote) y después flota (con translate).
export const Circulo: React.FC<PropsDe<"circulo">> = ({el, dur, sale = SALE}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur, sale, el.rodarSalida);
  const D = Math.round(el.ancho * 1.32);
  const flota = el.flotar ? 10 * Math.sin(2 * Math.PI * 0.45 * (lf / FPS)) : 0;
  const premium = React.useContext(Premium);
  return (
    <div
      style={{
        position: "absolute",
        left: el.x,
        top: el.y,
        width: 0,
        height: 0,
        translate: `0px ${flota}px`,
        opacity: 1 - sal,
        scale: 1 - 0.12 * sal,
      }}
    >
      {premium ? (
        <div
          style={{
            position: "absolute",
            width: D * 1.9,
            height: D * 1.9,
            left: -D * 0.95,
            top: -D * 0.95,
            borderRadius: "50%",
            background: "radial-gradient(circle, rgba(255,255,255,0.14) 0%, rgba(255,255,255,0.05) 38%, rgba(255,255,255,0) 70%)",
            opacity: interpolate(lf, en(2, 18), [0, 1], {...C, easing: CURVAS.entra}),
          }}
        />
      ) : null}
      <div
        style={{
          display: el.circulo ? "block" : "none",
          position: "absolute",
          width: D,
          height: D,
          left: -D / 2,
          top: -D / 2,
          borderRadius: "50%",
          overflow: "hidden",
          ...VIDRIO,
          scale: interpolate(lf, [0, ENTRA], [0.35, 1], {...C, easing: CURVAS.resorteBlando, output: "perceptual-scale"}),
          opacity: interpolate(lf, en(0, 4), [0, 1], C),
        }}
      >
        <Brillo lf={lf} desde={de30(13)} />
      </div>
      <Img
        src={staticFile(el.src)}
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: el.ancho,
          translate: `-50% calc(-50% + ${interpolate(lf, en(3, 18), [el.rodarEntrada ? -110 : -90, 0], {...C, easing: CURVAS.resorteBlando})}px)`,
          rotate: `${interpolate(lf, en(3, 18), [-16, 0], {...C, easing: CURVAS.resorteBlando})}deg`,
          opacity: interpolate(lf, en(3, 7), [0, 1], C),
          filter: "drop-shadow(0 10px 18px rgba(0,0,0,0.45))",
        }}
      />
    </div>
  );
};

// ---------------------------------------------------------------- flecha hacia el botón de Meta
// Se dibuja, late hacia abajo con CURVAS.flecha (sin pasarse) y deja un eco que baja.
export const Flecha: React.FC<PropsDe<"flecha">> = ({el, dur, sale = SALE}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur, sale);
  const P = Math.round(de30(19)); // 15 cuadros por latido (~0,63 s, como a 30)
  const fase = (lf % P) / P;
  const baja = interpolate(fase, [0, 0.42, 1], [0, 18, 0], {...C, easing: [CURVAS.sale, CURVAS.flecha]});
  const [d0, d1] = en(0, 9);
  const chevron = (extra: React.CSSProperties, dibujo: number) => (
    <svg
      width={140}
      height={140}
      viewBox="0 0 140 140"
      style={{position: "absolute", left: -70, top: -70, overflow: "visible", ...extra}}
    >
      <path
        d="M20 45 L70 95 L120 45"
        stroke="#fff"
        strokeWidth={16}
        fill="none"
        strokeLinecap="round"
        strokeLinejoin="round"
        pathLength={1}
        strokeDasharray={1}
        strokeDashoffset={dibujo}
      />
    </svg>
  );
  const dibujo = interpolate(lf, [d0, d1], [1, 0], {...C, easing: CURVAS.entra});
  return (
    <div
      style={{
        position: "absolute",
        left: 540,
        top: el.y,
        width: 0,
        height: 0,
        opacity: interpolate(lf, en(0, 3), [0, 1], C) * (1 - sal),
        filter: "drop-shadow(0 4px 10px rgba(0,0,0,0.6))",
      }}
    >
      {chevron(
        {
          translate: `0px ${baja + interpolate(fase, [0.3, 0.85], [0, 24], C)}px`,
          opacity: lf < d1 ? 0 : interpolate(fase, [0.3, 0.45, 0.85], [0, 0.4, 0], C),
        },
        0,
      )}
      {chevron({translate: `0px ${baja}px`}, dibujo)}
    </div>
  );
};

// ---------------------------------------------------------------- todo junto
const dibujar = (el: Pantalla, dur: number, sale: number) => {
  const p = propio(el);
  if (p) return <p.Componente el={el as never} dur={dur} sale={sale} />;
  const e = el as Elemento;
  switch (e.tipo) {
    case "gigante":
      return <Gigante el={e} dur={dur} sale={sale} />;
    case "serif":
      return <TituloSerif el={e} dur={dur} sale={sale} />;
    case "anton":
      return <TituloAnton el={e} dur={dur} sale={sale} />;
    case "pildora":
      return <Pildora el={e} dur={dur} sale={sale} />;
    case "contador":
      return <Contador el={e} dur={dur} sale={sale} />;
    case "circulo":
      return <Circulo el={e} dur={dur} sale={sale} />;
    case "flecha":
      return <Flecha el={e} dur={dur} sale={sale} />;
    case "palabra":
      return <Palabra el={e} dur={dur} sale={sale} />;
  }
};

// Viñeta: bordes apenas más oscuros (debajo de los gráficos). Apagada salvo vineta = true.
const Vineta: React.FC = () => (
  <AbsoluteFill style={{background: "radial-gradient(ellipse 78% 62% at 50% 46%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.3) 100%)"}} />
);

// Grano fino que cambia en cada cuadro, arriba de todo. Apagado salvo grano = true.
const Grano: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{opacity: 0.06}}>
      <svg width="1080" height="1920" viewBox="0 0 1080 1920">
        <filter id={`g${frame}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={frame % 97} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="1080" height="1920" filter={`url(#g${frame})`} />
      </svg>
    </AbsoluteFill>
  );
};

/** Cuadros que se ve un elemento y su salida (0 si termina justo en un corte). */
export const tiemposDe = (el: Pantalla) => {
  const ini = cuadro(el.ini);
  const fin = cuadro(el.fin);
  return {ini, dur: Math.max(1, fin - ini), sale: CORTES.includes(fin) ? 0 : SALE};
};

/** Gráficos con fondo transparente. Escena en capas: <Graficos capa="detras"/>, la persona recortada, <Graficos capa="frente"/>. */
export const Graficos: React.FC<GraficosProps> = ({elementos: todos, premium, capa, vineta, grano}) => {
  const elementos = capa ? todos.filter((e) => capaDe(e) === capa) : todos;
  const arriba = capa === undefined || capa === "frente";
  return (
    <Premium.Provider value={Boolean(premium)}>
      <AbsoluteFill>
        {arriba && vineta === true ? <Vineta /> : null}
        {elementos.map((el, i) => {
          const {ini, dur, sale} = tiemposDe(el);
          const extra = "rodarSalida" in el && el.rodarSalida ? RODAR : 0;
          return (
            <Sequence key={i} from={ini} durationInFrames={dur + extra} layout="none" name={`${i} ${el.tipo}`}>
              {dibujar(el, dur, sale)}
            </Sequence>
          );
        })}
        {arriba && grano === true ? <Grano /> : null}
      </AbsoluteFill>
    </Premium.Provider>
  );
};
