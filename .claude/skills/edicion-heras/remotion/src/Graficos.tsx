import React from "react";
import {AbsoluteFill, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame} from "remotion";
import {CameraMotionBlur} from "@remotion/motion-blur";
import {Elemento, Icono, Props, Subtitulo as Sub} from "./datos";
import "./fuentes";

export const FPS = 30;
const f = (s: number) => Math.round(s * FPS);
const C = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;

// Cuadros que dura el cruce cuando una pieza reemplaza a otra en el mismo lugar (sale mientras entra la nueva)
const RODAR = 6;
// Un mismo ritmo para todo (30/09/26; constantes del video que edito Anthropic, pasadas a 30 fps): entrada 12
// cuadros con la misma curva, salida mas rapida (7), escalonado de 3 cuadros
const ENTRA = 12;
const SALE_CUADROS = 7;
const ESCALON = 3;

const SUAVE = Easing.bezier(0.16, 1, 0.3, 1); // entra rapido y frena
const SALE = Easing.bezier(0.55, 0, 0.9, 0.35); // arranca lento y se va rapido

// Mismo vidrio oscuro que las tarjetas PNG del original (relleno 27,29,36 al 65-73 %, borde gris de 2 px, sombra)
const VIDRIO: React.CSSProperties = {
  background:
    "linear-gradient(180deg, rgba(31,33,41,0.64) 0%, rgba(24,26,32,0.74) 50%, rgba(31,33,41,0.64) 100%)",
  border: "2px solid rgba(205,205,205,0.34)",
  boxShadow: "0 6px 30px rgba(0,0,0,0.36), inset 0 1px 0 rgba(255,255,255,0.10)",
  boxSizing: "border-box",
};
const SOMBRA_TXT = "0 4px 22px rgba(0,0,0,0.75), 0 2px 6px rgba(0,0,0,0.45)";
// premium (30/09/26): brillo detras de cifras, titulos e iconos (Heras lo usa en 26 de 31 reels)
const Premium = React.createContext(false);
// sutil: con 0,45 tiraba a neon, que el descarto para este look (30/09/26)
const BRILLO_PREMIUM = "0 0 30px rgba(255,255,255,0.24), 0 0 80px rgba(255,255,255,0.1), 0 6px 34px rgba(0,0,0,0.7)";

// 0 -> 1 durante la salida. Normal: los ultimos 6 cuadros. Rodando: RODAR cuadros despues del final,
// cruzandose con la pieza que entra en el mismo lugar.
const salida = (lf: number, dur: number, rodar?: boolean) =>
  rodar
    ? interpolate(lf, [dur, dur + RODAR], [0, 1], {...C, easing: SALE})
    : interpolate(lf, [dur - SALE_CUADROS, dur], [0, 1], {...C, easing: SALE});

// Reflejo que cruza el vidrio una vez al entrar
const Brillo: React.FC<{lf: number; desde: number}> = ({lf, desde}) => (
  <div
    style={{
      position: "absolute",
      top: "-60%",
      bottom: "-60%",
      width: "38%",
      left: `${interpolate(lf, [desde, desde + 16], [-60, 140], {...C, easing: Easing.bezier(0.45, 0, 0.25, 1)})}%`,
      rotate: "18deg",
      background:
        "linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.2) 50%, rgba(255,255,255,0) 100%)",
    }}
  />
);

// Circulo verde con tilde o rojo con X; el circulo rebota y el trazo se dibuja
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
  const dibujar = (a: number, b: number) => ({
    strokeDashoffset: interpolate(lf, [a, b], [1, 0], {...C, easing: SUAVE}),
    opacity: interpolate(lf, [a, a + 1], [0, 1], C),
  });
  return (
    <svg
      width={d}
      height={d}
      viewBox="0 0 100 100"
      style={{
        flexShrink: 0,
        overflow: "visible",
        scale: interpolate(lf, [2, 16], [0, 1], {...C, easing: Easing.spring({damping: 13, stiffness: 190})}),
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

type De<T extends Elemento["tipo"]> = Extract<Elemento, {tipo: T}>;

const Pildora: React.FC<{el: De<"pildora">; dur: number}> = ({el, dur}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur, el.rodarSalida);
  const conIcono = Boolean(el.icono);
  const sube = interpolate(lf, el.rodarEntrada ? [2, 2 + ENTRA] : [0, ENTRA], [el.rodarEntrada ? 64 : 38, 0], {
    ...C,
    easing: Easing.spring({damping: 15, stiffness: 170}),
  });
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
          interpolate(lf, [0, ENTRA], [0.82, 1], {
            ...C,
            easing: Easing.spring({damping: 13, stiffness: 180}),
            output: "perceptual-scale",
          }) *
          (1 - 0.06 * sal),
        opacity: interpolate(lf, el.rodarEntrada ? [2, 7] : [0, 5], [0, 1], C) * (1 - sal),
        filter: `blur(${interpolate(lf, [0, 7], [9, 0], C) + (el.rodarSalida ? 10 : 7) * sal}px)`,
      }}
    >
      {el.icono ? <IconoSvg tipo={el.icono} d={el.alto - 36} lf={lf} /> : null}
      <span
        style={{
          marginLeft: conIcono ? 21 : 0,
          fontFamily: "Poppins",
          fontWeight: 600,
          fontSize: el.tam,
          letterSpacing: -1,
          lineHeight: 1,
          color: "#fff",
          translate: `${interpolate(lf, [3, 14], [-18, 0], {...C, easing: SUAVE})}px 2px`,
          opacity: interpolate(lf, [3, 10], [0, 1], C),
        }}
      >
        {el.txt}
      </span>
      <Brillo lf={lf} desde={6} />
    </div>
  );
};

// Titulo en serif que se arma palabra por palabra
const TituloSerif: React.FC<{el: De<"serif">; dur: number}> = ({el, dur}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur);
  const palabras = el.txt.split(" ");
  return (
    <div
      style={{
        position: "absolute",
        left: el.x,
        top: el.y,
        translate: `-50% calc(-50% + ${-10 * sal}px)`,
        whiteSpace: "nowrap",
        fontFamily: "Instrument Serif",
        fontStyle: el.italica ? "italic" : "normal",
        fontSize: el.tam,
        lineHeight: 1,
        color: el.color ?? "#fff",
        textShadow: SOMBRA_TXT,
        opacity: 1 - sal,
        filter: `blur(${8 * sal}px)`,
      }}
    >
      {palabras.map((p, i) => {
        const d = i * ESCALON;
        return (
          <React.Fragment key={i}>
            <span
              style={{
                display: "inline-block",
                translate: `0px ${interpolate(lf, [d, d + 14], [34, 0], {...C, easing: SUAVE})}px`,
                opacity: interpolate(lf, [d, d + 7], [0, 1], C),
                filter: `blur(${interpolate(lf, [d, d + 10], [10, 0], C)}px)`,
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

// Titulo en Anton que cae de golpe: entra grande y abierto, se cierra y asienta con un pequeno rebote
const TituloAnton: React.FC<{el: De<"anton">; dur: number}> = ({el, dur}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur);
  const ls = interpolate(lf, [0, 12], [el.tam * 0.18, 2], {...C, easing: SUAVE});
  return (
    <div
      style={{
        position: "absolute",
        left: el.x,
        top: el.y,
        translate: "-50% -50%",
        whiteSpace: "nowrap",
        fontFamily: "Anton",
        fontSize: el.tam,
        lineHeight: 1,
        color: el.color ?? "#fff",
        letterSpacing: ls,
        paddingLeft: ls,
        textShadow: React.useContext(Premium) ? BRILLO_PREMIUM : "0 0 32px rgba(255,255,255,0.35), 0 6px 34px rgba(0,0,0,0.7)",
        scale:
          interpolate(lf, [0, 12], [1.45, 1], {
            ...C,
            easing: Easing.spring({damping: 14, stiffness: 170}),
            output: "perceptual-scale",
          }) *
          (1 - 0.08 * sal),
        opacity: interpolate(lf, [0, 3], [0, 1], C) * (1 - sal),
        filter: `blur(${interpolate(lf, [0, 6], [10, 0], C) + 8 * sal}px)`,
      }}
    >
      {el.txt}
    </div>
  );
};

// Palabra gigante del hook: golpe con rebote, desenfoque de movimiento y un leve giro
const Gigante: React.FC<{el: De<"gigante">}> = ({el}) => {
  const lf = useCurrentFrame();
  return (
    <div
      style={{
        position: "absolute",
        left: 540,
        top: el.y,
        translate: "-50% -50%",
        whiteSpace: "nowrap",
        fontFamily: "Anton",
        fontSize: el.tam,
        lineHeight: 1,
        color: el.color ?? "#fff",
        letterSpacing: 2,
        paddingLeft: 2,
        textShadow: React.useContext(Premium) ? BRILLO_PREMIUM : "0 8px 36px rgba(0,0,0,0.7), 0 0 26px rgba(255,255,255,0.18)",
        scale: interpolate(lf, [0, 10], [el.pop + 0.22, 1], {
          ...C,
          easing: Easing.spring({damping: 15, stiffness: 230}),
          output: "perceptual-scale",
        }),
        rotate: `${interpolate(lf, [0, 10], [-3.5, 0], {...C, easing: SUAVE})}deg`,
        filter: `blur(${interpolate(lf, [0, 5], [14, 0], C)}px)`,
        opacity: interpolate(lf, [0, 2], [0.2, 1], C),
      }}
    >
      {el.txt}
    </div>
  );
};

// Contador tipo odometro: cada digito es una tira que rueda; al llegar late y brilla
const Contador: React.FC<{el: De<"contador">; dur: number}> = ({el, dur}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur, el.rodarSalida);
  const t0 = f(el.tContar) - f(el.ini);
  const t1 = t0 + f(el.durContar);
  const v = interpolate(lf, [t0, t1], [el.desde ?? 0, el.hasta], {...C, easing: Easing.bezier(0.16, 1, 0.3, 1)});
  const late = interpolate(lf, [t1 - 1, t1 + 4, t1 + 16], [1, 1.09, 1], {
    ...C,
    easing: [Easing.bezier(0.2, 0, 0, 1), Easing.bezier(0.3, 0, 0.2, 1)],
  });
  const premium = React.useContext(Premium);
  const brillo = interpolate(lf, [t1 - 1, t1 + 4, t1 + 24], premium ? [0.35, 0.85, 0.4] : [0.3, 0.85, 0.35], C);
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
          // recorta arriba y abajo; el margen de los costados deja respirar el brillo del numero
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
        <span key="punto" style={{display: "inline-block", height: H, lineHeight: `${H}px`, verticalAlign: "top"}}>
          .
        </span>,
      );
    }
  }
  return (
    <div
      style={{
        position: "absolute",
        left: el.x,
        top: el.y,
        width: 0,
        height: 0,
        translate: `0px ${interpolate(lf, [0, ENTRA], [el.rodarEntrada ? 64 : 30, 0], {...C, easing: SUAVE}) + (el.rodarSalida ? -64 : -10) * sal}px`,
        scale:
          interpolate(lf, [0, 14], [0.86, 1], {
            ...C,
            easing: Easing.spring({damping: 14, stiffness: 170}),
            output: "perceptual-scale",
          }) * late,
        opacity: interpolate(lf, [0, 6], [0, 1], C) * (1 - sal),
        filter: `blur(${interpolate(lf, [0, 7], [8, 0], C) + 7 * sal}px)`,
      }}
    >
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          translate: "-50% -50%",
          whiteSpace: "nowrap",
          fontFamily: "Anton",
          fontSize: el.tam,
          color: "#fff",
          height: H,
          lineHeight: `${H}px`,
          textShadow: `0 0 34px rgba(255,255,255,${brillo}), ${premium ? `0 0 90px rgba(255,255,255,${brillo * 0.4}), ` : ""}0 8px 34px rgba(0,0,0,0.7)`,
        }}
      >
        <span style={{display: "inline-block", verticalAlign: "top"}}>{el.prefijo}</span>
        {celdas}
        <span style={{display: "inline-block", verticalAlign: "top"}}>{el.sufijo}</span>
      </div>
      {el.sub ? (
        <div
          style={{
            position: "absolute",
            left: 0,
            top: el.tam * 0.62,
            translate: `-50% calc(-50% + ${interpolate(lf, [8, 20], [16, 0], {...C, easing: SUAVE})}px)`,
            whiteSpace: "nowrap",
            fontFamily: "Instrument Serif",
            fontSize: el.tamSub ?? 56,
            lineHeight: 1,
            color: "rgba(255,255,255,0.92)",
            textShadow: SOMBRA_TXT,
            opacity: interpolate(lf, [8, 16], [0, 1], C),
          }}
        >
          {el.sub}
        </div>
      ) : null}
    </div>
  );
};

// Icono 3D en circulo de vidrio: el circulo rebota, el icono cae girando y despues flota
const Circulo: React.FC<{el: De<"circulo">; dur: number}> = ({el, dur}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur, el.rodarSalida);
  const D = Math.round(el.ancho * 1.32);
  const flota = el.flotar ? 10 * Math.sin(2 * Math.PI * 0.45 * (lf / FPS)) : 0;
  const premium = React.useContext(Premium);
  return (
    <div
      style={{
        position: "absolute",
        left: el.x,
        top: el.y + flota,
        width: 0,
        height: 0,
        opacity: 1 - sal,
        scale: 1 - 0.12 * sal,
        filter: `blur(${7 * sal}px)`,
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
            opacity: interpolate(lf, [2, ENTRA + 6], [0, 1], {...C, easing: SUAVE}),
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
          scale: interpolate(lf, [0, ENTRA + 2], [0.35, 1], {
            ...C,
            easing: Easing.spring({damping: 10, stiffness: 150}),
            output: "perceptual-scale",
          }),
          opacity: interpolate(lf, [0, 4], [0, 1], C),
        }}
      >
        <Brillo lf={lf} desde={13} />
      </div>
      <Img
        src={staticFile(el.src)}
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: el.ancho,
          translate: `-50% calc(-50% + ${interpolate(lf, [3, 18], [el.rodarEntrada ? -110 : -90, 0], {
            ...C,
            easing: Easing.spring({damping: 11, stiffness: 140}),
          })}px)`,
          rotate: `${interpolate(lf, [3, 18], [-16, 0], {...C, easing: Easing.spring({damping: 12, stiffness: 140})})}deg`,
          opacity: interpolate(lf, [3, 7], [0, 1], C),
          filter: "drop-shadow(0 10px 18px rgba(0,0,0,0.45))",
        }}
      />
    </div>
  );
};

// Flecha hacia el boton de Meta: se dibuja, rebota con elasticidad y deja un eco que baja
const Flecha: React.FC<{el: De<"flecha">; dur: number}> = ({el, dur}) => {
  const lf = useCurrentFrame();
  const sal = salida(lf, dur);
  const P = 19; // cuadros por rebote (~0,63 s)
  const fase = (lf % P) / P;
  const baja = interpolate(fase, [0, 0.42, 1], [0, 18, 0], {
    ...C,
    easing: [Easing.bezier(0.55, 0, 0.8, 0.3), Easing.bezier(0.2, 1.5, 0.45, 1)],
  });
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
  const dibujo = interpolate(lf, [0, 9], [1, 0], {...C, easing: SUAVE});
  return (
    <div
      style={{
        position: "absolute",
        left: 540,
        top: el.y,
        width: 0,
        height: 0,
        opacity: interpolate(lf, [0, 3], [0, 1], C) * (1 - sal),
        filter: "drop-shadow(0 4px 10px rgba(0,0,0,0.6))",
      }}
    >
      {chevron(
        {
          translate: `0px ${baja + interpolate(fase, [0.3, 0.85], [0, 24], C)}px`,
          opacity: lf < 9 ? 0 : interpolate(fase, [0.3, 0.45, 0.85], [0, 0.4, 0], C),
        },
        0,
      )}
      {chevron({translate: `0px ${baja}px`}, dibujo)}
    </div>
  );
};

const Subtitulo: React.FC<{s: Sub}> = ({s}) => (
  <div
    style={{
      position: "absolute",
      left: 540,
      top: s.y,
      translate: "-50% -50%",
      whiteSpace: "nowrap",
      fontFamily: "Poppins",
      fontWeight: 600,
      fontSize: s.tam,
      letterSpacing: -1.5,
      lineHeight: 1,
      color: "#fff",
      textShadow: "0 4px 20px rgba(0,0,0,0.75), 0 2px 5px rgba(0,0,0,0.5)",
    }}
  >
    {s.txt}
  </div>
);

const dibujar = (el: Elemento, dur: number) => {
  switch (el.tipo) {
    case "gigante":
      return <Gigante el={el} />;
    case "serif":
      return <TituloSerif el={el} dur={dur} />;
    case "anton":
      return <TituloAnton el={el} dur={dur} />;
    case "pildora":
      return <Pildora el={el} dur={dur} />;
    case "contador":
      return <Contador el={el} dur={dur} />;
    case "circulo":
      return <Circulo el={el} dur={dur} />;
    case "flecha":
      return <Flecha el={el} dur={dur} />;
  }
};

// Vineta: bordes apenas mas oscuros (queda debajo de los graficos)
const Vineta: React.FC = () => (
  <AbsoluteFill
    style={{background: "radial-gradient(ellipse 78% 62% at 50% 46%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.3) 100%)"}}
  />
);

// Grano fino que cambia en cada cuadro, arriba de todo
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

// Graficos (y subtitulos, si vienen) con fondo transparente, para superponer al video del motor o llevar a Premiere
export const Graficos: React.FC<Props> = ({elementos: todos, subtitulos, premium, capa, vineta, grano}) => {
  // escena en capas (scripts/capas): cada capa se renderiza aparte y capas.py las intercala con la persona
  const elementos =
    capa === "detras" ? todos.filter((e) => e.tipo === "gigante" && e.detras !== false)
    : capa === "frente" ? todos.filter((e) => e.tipo !== "gigante" || e.detras === false)
    : capa ? [] : todos;
  const conVineta = premium && vineta !== false && (capa === undefined || capa === "vineta");
  const conGrano = premium && grano !== false && (capa === undefined || capa === "grano");
  const contenido = (
    <>
      {elementos.map((el, i) => {
        const dur = Math.max(1, f(el.fin) - f(el.ini));
        const extra = "rodarSalida" in el && el.rodarSalida ? RODAR : 0;
        return (
          <Sequence key={i} from={f(el.ini)} durationInFrames={dur + extra} layout="none" name={`${i} ${el.tipo}`}>
            {dibujar(el, dur)}
          </Sequence>
        );
      })}
      {subtitulos.map((s, i) => (
        <Sequence
          key={`s${i}`}
          from={f(s.ini)}
          durationInFrames={Math.max(1, f(s.fin) - f(s.ini))}
          layout="none"
          name={`sub ${s.txt}`}
        >
          <Subtitulo s={s} />
        </Sequence>
      ))}
    </>
  );
  return (
    <Premium.Provider value={Boolean(premium)}>
      <AbsoluteFill>
        {conVineta ? <Vineta /> : null}
        {premium && (capa === undefined || capa === "detras" || capa === "frente") ? (
          // desenfoque de movimiento: 5 muestras dentro de medio cuadro (obturador de 180 grados)
          <CameraMotionBlur shutterAngle={180} samples={5}>
            <AbsoluteFill>{contenido}</AbsoluteFill>
          </CameraMotionBlur>
        ) : (
          contenido
        )}
        {conGrano ? <Grano /> : null}
      </AbsoluteFill>
    </Premium.Provider>
  );
};
