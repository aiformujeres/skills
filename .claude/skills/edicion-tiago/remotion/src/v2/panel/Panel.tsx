// Panel de la agencia (v2, vuelta 3), E06-E10 del GUION VISUAL v2 (cuadros globales 204-357, INICIO 204, DUR 154).
// "y yo me voy a dedicar a poder hacer tus guiones, editar tus videos, configurar tus campañas e implementar una
// estrategia". Como la placa Editor IA de Tiago (02 9,83-12,87 achique; 06 12,3-26,3 placa; 05b 3,7-7,5 casilleros;
// 05b 15,5-29,2 cámara virtual): el cuadro se achica a la vista previa (204-211), se tipea el pedido, y cada tarea entra
// como TARJETA GRANDE que actúa (x 160-920, y 420-900) y se achica a su casillero 01-04 con tilde turquesa. La línea de
// tiempo se llena detrás del cabezal. LISTO en 343; sale creciendo la vista previa sobre el corte 354 (348-356) y
// ATERRIZA en 356 en el PlanoAbierto de la técnica (misma escala 1,07, top 180, empujón y cuadro): el corte 356|357 no se ve.
// Vuelta 3: cámara a 1,8 sobre la pista VIDEO en EDICIÓN (cortes rayados altos), "+ SUBTÍTULOS" en LISTO, luz local
// (sin barridos parejos sobre toda la ventana), subtítulo corrido con el agrupado de la técnica (top 1160).
// Vuelta 5: la ventana baja hasta y 1548 (línea de tiempo y 972-1524: VOZ, regla, GUION, VIDEO alta con los anuncios reales,
// CAMPAÑA, ESTRATEGIA) y pasa detrás del subtítulo (franja oscura local, FranjaSub); más inclinación (rx 12->4, ry -11->+6);
// EDICIÓN a 1,56-1,6 muestra tijera y pista VIDEO entera; clips en tramos sin números (OCR).
// Reloj: g global = useCurrentFrame() + INICIO (el ensamble lo monta en <Sequence from={INICIO} durationInFrames={DUR}>).
// Piezas comunes: Look (viñeta + grano), Desenfoque (8 muestras, 180°), Subtitulos (abajo, prendido todo el tramo),
// Vidrio (íconos de las tareas), PlanoCompleto (la vista previa y el plano de afuera son el mismo cuadro).
import React from "react";
import {AbsoluteFill, Easing, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from "remotion";
import "../../fuentes";
import {MONO} from "../comunes/fuentes";
import {Look} from "../comunes/Look";
import {Desenfoque} from "../comunes/Desenfoque";
import {Subtitulos} from "../comunes/Subtitulos";
import {Vidrio} from "../comunes/Vidrio";
import {PlanoAbierto, PlanoCompleto} from "../comunes/Plano";
import {empujon} from "../comunes/Titulo";
import {SN} from "../comunes/base";
import {PALABRAS} from "../../base";
import TEC_JSON from "../tecnica5s_v3.tramo.json";
import onda from "./onda.json";
import {achiqueP} from "../tramos/T1/achique";

// ---------------------------------------------------------------- tiempos (cuadros globales)
export const INICIO = 204;
export const DUR = 154; // 204-357
export const PANEL = {entra0: 204, entra1: 214, sale0: 348, sale1: 356}; // vuelta 6: la entrada termina en 213,7 (ENT_FIN); la salida dura 8 cuadros (348-356) // 356 = último cuadro del panel en el ensamble
// la técnica que sigue (Tecnica5sV3): PlanoAbierto 1,07 / top 180 con empujon(f - 354, titulo, {golpe: 0.05})
const TEC = {f0: TEC_JSON.f0, dur: TEC_JSON.dur, titulo: TEC_JSON.t.titulo};
const TEC_CLAVE = ["escalar", "50", "negocios", "coaching", "consultoría"];
const ENTRA = [244, 270, 296, 325]; // tarjeta grande entra (5 cuadros OUT)
const ACHICA = [262, 290, 317, 337]; // se achica a su casillero (6 cuadros INOUT)
const TILDE = ACHICA.map((a) => a + 6); // 268, 296, 323, 343
const TIPEO = [214, 234];
const ENVIO = 236;
const LISTO = 343; // 5 cuadros a la vista antes de la salida (348)
const CORTES_ED = [276, 281, 286];
const SWITCH = [300, 306, 312];
const PUBLICA = 316;
const LINEAS_E = [329, 333];
const CARGA = [206, 212]; // barrido de carga de las miniaturas en la pista VIDEO (vuelta 10c: antes 214-226; el panel llega lleno en 210)
export const CLAVE_SUB = ["guiones", "editar", "videos", "campañas", "estrategia"];

// ---------------------------------------------------------------- curvas
const cl = (x: number) => Math.min(1, Math.max(0, x));
const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const INOUT = Easing.bezier(0.65, 0, 0.35, 1);
const OUT3 = (x: number) => 1 - (1 - x) ** 3; // OUT más parejo: la escala de entrada se ve en 3-4 cuadros
const r = (g: number, a: number, b: number, c: (x: number) => number = OUT) => c(cl((g - a) / (b - a)));
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const golpe = (g: number, g0: number, a: number, b: number) => (g < g0 ? 0 : g < g0 + a ? OUT(cl((g - g0) / a)) : 1 - INOUT(cl((g - g0 - a) / b)));

// Entrada (vuelta 5, pedido del coordinador): T1 llega a 203 a escala 1,0 ALEJANDO a -1,2 %/cuadro. El achique sigue esa
// velocidad: w es la fracción del log de escala (log(1/SFULL) = -1,156) y su velocidad arranca en a = 0,093 (= -1,2 %/cuadro),
// sube suave (medio coseno) hasta el pico en 208,2 (x 0,55 de 8,5 cuadros desde 203,5).
// Vuelta 6 (crítica 7, tirón de 211,5): hasta el pico es la misma curva (204 no cambia), y después baja con medio coseno hasta
// velocidad 0 en 213,7 (misma área que la bajada vieja, que terminaba a 45 % del pico en 212 y frenaba seco). La cámara del
// panel arranca desde quieta en 212 (Hermite con tangente 0) y la deriva de 1,8 %/s ya corre: el achique termina en la deriva.
// Por medio cuadro: ... -10,4 (208,25) -9,9 -9,1 -8,0 -6,6 -5,2 -3,7 -2,4 -1,2 -0,3 +0,2 +0,3 +0,3 +0,4 % (sin saltos).
// Vuelta 11 (crítica v10, arreglo 1): la entrada es achiqueP de src/v2/tramos/T1/achique.ts, la MISMA función con la que T1
// llega a 204 (E = 1, alejando a -1,9 %/cuadro): el empalme 203|204 sale de una sola cuenta. Perfil medido en T02 9,80-10,23
// (10-90 % en 0,18 s, pico -19 %/cuadro a 30) y termina quieto en 212 (antes: tabla de 203,5 a 213,7 y la cámara volvía a crecer
// 9 % hasta 224, el rebote; ahora sin la parada de 224).
const entradaW = (g: number) => cl(achiqueP(g));
// Salida (vuelta 6, crítica 6): 8 cuadros (348-356). u sube con medio coseno hasta el pico en 350 (x 0,25) y aterriza en 6 cuadros
// con medio coseno hasta velocidad 0 en 356 (sin la pasada de +6 %, que volvía hacia atrás y aterrizaba seco). Modelo
// (control/v2_panel_v6/prueba_salida2.py), la cara por medio cuadro desde 348,75: +0,6 +4,9 +9,5 +11,7 +11,7 +11,0 +9,9 +8,3 +6,2
// +4,1 +3,0 +2,2 +1,3 +0,6 +0,15 % y en 356 va a la deriva de la técnica (+0,04 %). La cámara sigue con su velocidad después de 350.
const SAL_N = 600;
const SAL_TABLA = (() => {
  const xp = 0.25;
  const v = (x: number) => (x <= xp ? (1 - Math.cos((Math.PI * x) / xp)) / 2 : (1 + Math.cos((Math.PI * (x - xp)) / (1 - xp))) / 2);
  const t = [0];
  for (let i = 1; i <= SAL_N; i++) t.push(t[i - 1] + v((i - 0.5) / SAL_N) / SAL_N);
  return t.map((y) => y / t[SAL_N]);
})();
const salidaU = (g: number) => {
  const i = cl((g - PANEL.sale0) / (PANEL.sale1 - PANEL.sale0)) * SAL_N;
  const i0 = Math.min(SAL_N - 1, Math.floor(i));
  return lerp(SAL_TABLA[i0], SAL_TABLA[i0 + 1], i - i0);
};
export const pesoPanel = (g: number) => {
  const P = PANEL;
  if (g < P.entra0 || g >= P.sale1) return 0;
  if (g < P.entra1) return entradaW(g);
  if (g < P.sale0) return 1;
  return 1 - salidaU(g);
};

// ---------------------------------------------------------------- colores, letras, vidrio
const K = {violeta: "#7C4DFF", lila: "#B79CFF", lilaT: "rgba(205,189,245,0.72)", tilde: "#3FB69B", tildeC: "#5FE0BE", linea: "rgba(205,189,245,0.14)"};
const POP = "Poppins";
const vidrio = (fuerza = 1): React.CSSProperties => ({
  background: "linear-gradient(160deg, rgba(62,38,134,0.94) 0%, rgba(34,20,78,0.95) 55%, rgba(20,12,46,0.96) 100%)",
  border: "1.5px solid rgba(230,219,255,0.7)", // vuelta 10c: bordes claros #E6DBFF al 70 % (antes violeta 196,172,255 al 62 %)
  boxShadow: `inset 0 1.5px 0 rgba(255,255,255,0.28), inset 0 -2px 0 rgba(0,0,0,0.35), 0 0 ${50 * fuerza}px rgba(124,77,255,${0.38 * fuerza}), 0 ${34 * fuerza}px ${70 * fuerza}px rgba(0,0,0,0.6)`,
});
const rotulo = (tam = 18, color = K.lila): React.CSSProperties => ({fontFamily: MONO, fontWeight: 700, fontSize: tam, letterSpacing: "0.18em", color, whiteSpace: "nowrap"});

// glifos de las 4 tareas (los de comunes no tienen documento, tijera, megáfono ni nodos)
const GLIFO = [
  "M7 3h7l5 5v13H7z M14 3v5h5 M10 12h6 M10 16h6",
  "M6 6m-3 0a3 3 0 1 0 6 0a3 3 0 1 0 -6 0 M6 18m-3 0a3 3 0 1 0 6 0a3 3 0 1 0 -6 0 M8.6 7.6 L20 18 M8.6 16.4 L20 6",
  "M3 10v4h4l6 4V6L7 10z M16 9a4 4 0 0 1 0 6 M18.5 7a7 7 0 0 1 0 10",
  "M5 6m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M19 6m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M12 18m-2 0a2 2 0 1 0 4 0a2 2 0 1 0-4 0 M7 6h10 M6 8l5 8 M18 8l-5 8",
];
const Glifo: React.FC<{k: number; tam: number; color?: string}> = ({k, tam, color = "#fff"}) => (
  <svg width={tam} height={tam} viewBox="0 0 24 24" style={{display: "block", overflow: "visible"}}>
    <path d={GLIFO[k]} fill="none" stroke={color} strokeWidth={2.1} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);
/** <Vidrio> de comunes (bisel, brillo, halo, sombra) con el glifo de la tarea, en el mismo lugar que pone sus glifos */
const IconoVidrio: React.FC<{k: number; lado: number}> = ({k, lado}) => (
  <div style={{position: "relative", width: lado, height: lado, flex: "none"}}>
    <Vidrio lado={lado} />
    <div style={{position: "absolute", left: lado * 0.23, top: lado * 0.23, filter: `drop-shadow(0 ${lado * 0.012}px ${lado * 0.02}px rgba(35,5,95,0.55))`}}>
      <Glifo k={k} tam={lado * 0.54} />
    </div>
  </div>
);
const Tilde: React.FC<{u: number; tam: number; grosor?: number}> = ({u, tam, grosor = 4}) => (
  <svg width={tam} height={tam} viewBox="0 0 40 40" style={{position: "absolute", left: 0, top: 0}}>
    <path d="M11 21 L18 28 L30 14" fill="none" stroke="#fff" strokeWidth={grosor} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - u} />
  </svg>
);

// ---------------------------------------------------------------- geometría (pantalla con la cámara quieta)
const VEN = {x0: 65, y0: 280, x1: 1015, y1: 1548, radio: 28}; // vuelta 5: llega abajo (pantalla ~1600-1700, como Tiago)
const PREV = {x0: 90, y0: 352, w: 340, h: (340 * 16) / 9}; // vuelta 4: más grande (x 90-430, y 352-956) // 9:16 exacto: a pantalla completa no queda ni 1 px de fondo
const PC = {x: PREV.x0 + PREV.w / 2, y: PREV.y0 + PREV.h / 2};
const SFULL = 1080 / PREV.w;
const PED = {x0: 452, x1: 990, y0: 352, y1: 470};
const CAS = (k: number) => ({x0: 452, x1: 990, y0: 486 + k * 116, y1: 582 + k * 116});
const TAR = {x0: 446, x1: 992, y0: 352, y1: 900}; // vuelta 10c: columna derecha (antes x 160-920, y 420-900, tapaba la vista previa, que termina en x 430)
// vuelta 5: la línea de tiempo baja y crece (y 972-1524): rótulo, VOZ, regla y 4 pistas; VIDEO alta (140) con los anuncios reales
const LT = {x0: 90, x1: 990, y0: 972, y1: 1524, p0: 262, p1: 974, voz: 1024, regla: 1104, pistas: [1132, 1204, 1364, 1440], altos: [56, 140, 60, 60]};
const NOMBRES = ["Guion", "Edición", "Campaña", "Estrategia"];
const PISTAS = ["GUION", "VIDEO", "CAMPAÑA", "ESTRATEGIA"];

// ---------------------------------------------------------------- cámara virtual 3D (vuelta 4)
// La ventana es un plano en 3D (perspectiva 1800) y la cámara lo recorre como en 05b 20,5-28,5: mira un punto (fx, fy)
// del plano, que cae en pantalla en (CX, CY), a la escala s, con la ventana inclinada rx / ry (9°→3°, -7°→+4°→0).
// Viaja de casillero en casillero siguiendo a Persona (llega a cada uno en su tilde) y nunca queda quieta: curva Hermite
// monótona entre puntos (velocidad continua, sin frenadas) + deriva de zoom de 1,8 %/s + vaivén lento del giro.
const P3 = 1800;
const CX = 540, CY = 720;
const DERIVA = (g: number) => Math.exp((0.018 / 24) * (g - 212));
// [g, s, fx, fy, rx, ry]: valores finales (con la deriva incluida). Casilleros: centro x 721, y 534 / 650 / 766 / 882.
const CAM: number[][] = [
  [212, 1.0, 540, 740, 12, -11],
  [238, 1.12, 705, 520, 10.8, -9],
  [247, 1.05, 560, 750, 10, -7.5],
  [261, 1.08, 565, 740, 9.4, -7],
  [268, 1.16, 705, 560, 9, -6.5],
  [275, 1.56, 650, 850, 8, -2.5],
  [287, 1.6, 662, 856, 7.6, -1],
  [296, 1.16, 705, 660, 7, 0],
  [302, 1.06, 560, 755, 6.6, 3],
  [316, 1.09, 565, 745, 6.2, 4.5],
  [323, 1.16, 705, 770, 5.8, 6],
  [329, 1.06, 560, 770, 5.4, 5],
  [337, 1.08, 565, 765, 5, 3.5],
  [343, 1.15, 700, 860, 4.6, 1.5],
  [350, 1.04, 555, 800, 4.2, 0.3],
].map(([g, s, ...resto]) => [g, s / DERIVA(g), ...resto]);
const herm = (g: number, ch: number) => {
  const n = CAM.length;
  const t = (k: number) => CAM[k][0];
  const y = (k: number) => CAM[k][ch];
  if (g <= t(0)) return y(0);
  if (g >= t(n - 1)) return y(n - 1) + ((y(n - 1) - y(n - 2)) / (t(n - 1) - t(n - 2))) * (g - t(n - 1)); // vuelta 6: sigue con su velocidad en la salida
  let i = 0;
  while (t(i + 1) < g) i++;
  const d = (k: number) => (y(k + 1) - y(k)) / (t(k + 1) - t(k));
  const m = (k: number) => {
    if (k === 0) return 0; // vuelta 6: arranca desde quieta en 212 (empalma con el final del achique)
    if (k === n - 1) return d(n - 2);
    const [d0, d1, h0, h1] = [d(k - 1), d(k), t(k) - t(k - 1), t(k + 1) - t(k)];
    if (d0 * d1 <= 0) return 0;
    return (3 * (h0 + h1)) / ((2 * h1 + h0) / d0 + (h1 + 2 * h0) / d1);
  };
  const h = t(i + 1) - t(i);
  const u = (g - t(i)) / h;
  return (2 * u ** 3 - 3 * u ** 2 + 1) * y(i) + (u ** 3 - 2 * u ** 2 + u) * h * m(i) + (-2 * u ** 3 + 3 * u ** 2) * y(i + 1) + (u ** 3 - u ** 2) * h * m(i + 1);
};
const camV = (g: number) => {
  const e = g - 212;
  const pasa = TILDE.reduce((m, t) => m + 0.012 * golpe(g, t, 2, 7), 0); // pasada de escala que asienta en cada tilde
  return {
    s: herm(g, 1) * DERIVA(g) * (1 + pasa), // vuelta 6: la deriva ya corre durante la entrada
    fx: herm(g, 2) + 5 * Math.sin((2 * Math.PI * e) / 130),
    fy: herm(g, 3) + 4 * Math.sin((2 * Math.PI * e) / 97 + 1),
    rx: herm(g, 4) + 0.5 * Math.sin((2 * Math.PI * e) / 110 + 1),
    ry: herm(g, 5) + 0.8 * Math.sin((2 * Math.PI * e) / 84),
  };
};

/** la cámara en el cuadro gs; entrando y saliendo se mezcla (peso w) con la vista previa a pantalla completa */
const vista = (gs: number) => {
  const w = pesoPanel(Math.max(PANEL.entra0, gs));
  const c = camV(gs);
  // salida: la vista previa crece hasta pantalla completa con la curva de salidaU (vuelta 6: sin la pasada de +6 %)
  const s = Math.exp(Math.log(SFULL) + (Math.log(c.s) - Math.log(SFULL)) * w);
  const bump = Math.sin(Math.PI * w);
  const ry = c.ry * w + (gs < 280 ? 6 : -4) * bump;
  const rx = c.rx * w + 2.5 * bump;
  return {w, s, fx: lerp(PC.x, c.fx, w), fy: lerp(PC.y, c.fy, w), cx: lerp(540, CX, w), cy: lerp(960, CY, w), rx, ry, dz: P3 * (1 - 1 / s), cs: 1 + (c.s - 1) * w};
};
type Vista = ReturnType<typeof vista>;
/** punto (x, y) del plano de la ventana -> pantalla (misma cuenta que hace el navegador con la perspectiva) */
const proyecta = (v: Vista, x: number, y: number) => {
  const [ax, ay] = [(v.rx * Math.PI) / 180, (v.ry * Math.PI) / 180];
  const [qx, qy] = [x - v.fx, y - v.fy];
  const x1 = qx * Math.cos(ay);
  const z1 = -qx * Math.sin(ay);
  const y2 = qy * Math.cos(ax) - z1 * Math.sin(ax);
  const z2 = qy * Math.sin(ax) + z1 * Math.cos(ax);
  const k = P3 / (P3 - (z2 + v.dz));
  return {x: v.cx + x1 * k, y: v.cy + y2 * k, k};
};
const cromoDe = (gs: number) => (gs >= PANEL.sale0 ? cl(1 - (gs - PANEL.sale0) / 3.5) : r(gs, 205, 212));

// ---------------------------------------------------------------- fondo de la escena (detrás de la ventana), con paralaje de la cámara
const PARTICULAS = Array.from({length: 22}, (_, i) => ({x: (i * 379) % 1080, y: 200 + ((i * 677) % 1500), r: 2 + (i % 4), v: 6 + (i % 5) * 3}));
const Fondo: React.FC<{g: number}> = ({g}) => {
  const v = vista(g);
  // los puntitos se mueven el 40 % de la cámara y las partículas el 70 %: profundidad detrás de la ventana
  const capa = (k: number): React.CSSProperties => ({position: "absolute", inset: 0, transformOrigin: `${v.fx}px ${v.fy}px`,
    transform: `translate(${v.ry * 5 * k}px, ${-v.rx * 4 * k}px) scale(${1 + (v.cs - 1) * k})`});
  return (
    <AbsoluteFill style={{background: "radial-gradient(ellipse 85% 38% at 50% 8%, rgba(124,77,255,0.45), rgba(124,77,255,0) 72%), radial-gradient(ellipse 60% 26% at 85% 70%, rgba(214,60,190,0.20), rgba(0,0,0,0) 70%), linear-gradient(180deg, #1C1044 0%, #120A28 50%, #07040F 100%)"}}>
      <div style={capa(0.4)}>
        <div style={{position: "absolute", left: -80, top: -80, width: 1240, height: 2380, backgroundImage: "radial-gradient(circle, rgba(205,185,255,0.22) 1.6px, rgba(0,0,0,0) 2.2px)", backgroundSize: "30px 30px",
          transform: `translateY(${(-g / 24) * 7}px)`, WebkitMaskImage: "radial-gradient(ellipse 75% 60% at 50% 42%, #000 25%, rgba(0,0,0,0) 85%)"}} />
      </div>
      <div style={capa(0.7)}>
        {PARTICULAS.map((p, i) => (
          <div key={i} style={{position: "absolute", left: p.x, top: p.y - ((g * p.v) / 24) % 300, width: p.r * 2, height: p.r * 2, borderRadius: p.r, background: i % 3 ? "#B79CFF" : "#E07AD8",
            opacity: 0.25 + 0.2 * Math.sin(g / 9 + i), boxShadow: `0 0 ${p.r * 5}px ${i % 3 ? "#7C4DFF" : "#D04FC4"}`}} />
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- charco de luz y sombra de contacto debajo de la ventana
// Luz local (crítica 1): elipse violeta 900x120 al 35 % en el "piso" debajo del borde de abajo, proyectada con la misma
// cámara (se agranda y se corre con cada viaje), más la sombra oscura de contacto pegada al borde.
const Sombra: React.FC<{gs: number}> = ({gs}) => {
  const v = vista(gs);
  const o = cromoDe(gs);
  if (o <= 0) return null;
  const pie = proyecta(v, 540, VEN.y1 + 26);
  const borde = proyecta(v, 540, VEN.y1);
  const izq = proyecta(v, VEN.x0, VEN.y1);
  const der = proyecta(v, VEN.x1, VEN.y1);
  const ancho = Math.abs(der.x - izq.x);
  const latido = 0.9 + 0.1 * Math.sin(gs / 7);
  return (
    <div style={{position: "absolute", inset: 0, opacity: o}}>
      <div style={{position: "absolute", left: borde.x - ancho * 0.55, top: borde.y - 40 * borde.k, width: ancho * 1.1, height: 150 * borde.k, borderRadius: "50%",
        background: "radial-gradient(ellipse at 50% 35%, rgba(0,0,0,0.75), rgba(0,0,0,0.3) 45%, rgba(0,0,0,0) 72%)"}} />
      <div style={{position: "absolute", left: pie.x - 450 * pie.k * 1.3, top: pie.y - 60 * pie.k * 1.3, width: 900 * pie.k * 1.3, height: 120 * pie.k * 1.3, borderRadius: "50%",
        background: `radial-gradient(ellipse, rgba(140,95,255,${0.35 * latido}), rgba(124,77,255,${0.16 * latido}) 40%, rgba(124,77,255,0) 72%)`}} />
      <div style={{position: "absolute", left: izq.x + ancho * 0.08, top: borde.y + 2, width: ancho * 0.84, height: 3, borderRadius: 2, transform: `rotate(${(Math.atan2(der.y - izq.y, der.x - izq.x) * 180) / Math.PI}deg)`,
        background: "linear-gradient(90deg, rgba(183,156,255,0), rgba(214,198,255,0.55) 50%, rgba(183,156,255,0))", filter: "blur(2px)"}} />
    </div>
  );
};

// ---------------------------------------------------------------- brillo que cruza el borde de la ventana (al entrar y en LISTO)
const BordeBrillo: React.FC<{gs: number}> = ({gs}) => {
  const pasadas = [r(gs, 208, 226, INOUT)]; // luz local: solo cuando la ventana entra (en LISTO brillan el chip y la barra)
  return (
    <>
      {pasadas.map((p, i) =>
        p > 0 && p < 1 ? (
          <div key={i} style={{position: "absolute", left: VEN.x0 - 1, top: VEN.y0 - 1, width: VEN.x1 - VEN.x0 + 2, height: VEN.y1 - VEN.y0 + 2,
            filter: `drop-shadow(0 0 5px rgba(235,225,255,0.95)) drop-shadow(0 0 16px ${i ? "rgba(95,224,190,0.9)" : "rgba(160,120,255,0.9)"})`}}>
            <div style={{position: "absolute", inset: 0, borderRadius: VEN.radio + 1, padding: 3, boxSizing: "border-box",
              background: `linear-gradient(125deg, rgba(255,255,255,0) ${p * 170 - 50}%, rgba(255,255,255,1) ${p * 170 - 30}%, rgba(255,255,255,0) ${p * 170 - 10}%)`,
              WebkitMask: "linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0)", WebkitMaskComposite: "xor", maskComposite: "exclude"}} />
          </div>
        ) : null,
      )}
    </>
  );
};

// ---------------------------------------------------------------- barra de título y chip
const Chip: React.FC<{g: number}> = ({g}) => {
  const listo = g >= LISTO;
  const marcha = g >= ENVIO;
  const pulso = 0.5 + 0.5 * Math.cos((2 * Math.PI * (g - 204)) / 19);
  const anillo = ((g - 204) / 19) % 1;
  const col = listo ? K.tildeC : marcha ? "#C9B6FF" : "#9F8BD8";
  const cambio = golpe(g, listo ? LISTO : ENVIO, 2, 8);
  return (
    <div style={{position: "absolute", right: 1080 - 992, top: 308 - 19, height: 38, display: "flex", alignItems: "center", gap: 10, padding: "0 16px", borderRadius: 19,
      background: listo ? "rgba(63,182,155,0.24)" : `rgba(124,77,255,${0.16 + 0.1 * pulso})`, border: `1px solid ${listo ? "rgba(95,224,190,0.7)" : "rgba(183,156,255,0.55)"}`,
      boxShadow: `0 0 ${10 + 14 * pulso + 30 * cambio}px ${listo ? "rgba(63,182,155,0.6)" : "rgba(124,77,255,0.45)"}`, transform: `scale(${1 + 0.1 * cambio})`}}>
      <div style={{position: "relative", width: 10, height: 10}}>
        <div style={{position: "absolute", inset: 0, borderRadius: 5, background: col, opacity: 0.55 + 0.45 * pulso}} />
        <div style={{position: "absolute", inset: 0, borderRadius: 5, border: `2px solid ${col}`, transform: `scale(${1 + 1.6 * anillo})`, opacity: listo ? 0 : (1 - anillo) * 0.7}} />
      </div>
      <div style={{...rotulo(17, "#EFE7FF"), letterSpacing: "0.08em"}}>{listo ? "✓ LISTO" : marcha ? "EN MARCHA" : "AGENCIA TRABAJANDO"}</div>
    </div>
  );
};

// ---------------------------------------------------------------- pedido que se tipea
const PEDIDO = "Encárguense de mis anuncios";
const Pedido: React.FC<{g: number}> = ({g}) => {
  const cs = Array.from(PEDIDO);
  const n = Math.floor(cl((g - TIPEO[0]) / (TIPEO[1] - TIPEO[0])) * cs.length + 1e-6);
  const enviado = g >= ENVIO;
  const cursor = !enviado && (g < TIPEO[1] || Math.floor(g / 6) % 2 === 0);
  const ap = golpe(g, ENVIO - 1, 1, 4);
  const ola = cl((g - ENVIO) / 10);
  const tag = r(g, ENVIO + 1, ENVIO + 5);
  const barra = TILDE.reduce((m, t) => m + 0.25 * r(g, t, t + 8, INOUT), 0);
  const llena = r(g, LISTO, LISTO + 4);
  return (
    <div style={{position: "absolute", left: PED.x0, top: PED.y0, width: PED.x1 - PED.x0, height: PED.y1 - PED.y0, borderRadius: 18, overflow: "hidden",
      background: "linear-gradient(180deg, rgba(255,255,255,0.07), rgba(255,255,255,0.03))", border: `1px solid ${g < ENVIO && g >= TIPEO[0] ? "rgba(167,139,250,0.6)" : K.linea}`}}>
      <div style={{position: "absolute", left: 20, top: 14, ...rotulo(16)}}>TU PEDIDO</div>
      <div style={{position: "absolute", right: 84, top: 15, ...rotulo(15, K.tildeC), letterSpacing: "0.1em", opacity: tag, transform: `translateY(${(1 - tag) * 6}px)`}}>
        {llena > 0.5 ? "LISTO" : "ENVIADO"}
      </div>
      <div style={{position: "absolute", left: 20, top: 46, height: 40, lineHeight: "40px", fontFamily: MONO, fontWeight: 500, fontSize: 26, color: "#fff", whiteSpace: "nowrap"}}>
        {cs.slice(0, n).join("")}
        {cursor ? <span style={{display: "inline-block", width: 3, height: 30, marginLeft: 2, verticalAlign: "-5px", background: K.lila, boxShadow: "0 0 8px rgba(183,156,255,0.9)"}} /> : null}
      </div>
      <div style={{position: "absolute", right: 16, top: 30, width: 56, height: 56}}>
        <div style={{position: "absolute", inset: 0, borderRadius: 28, border: "2px solid rgba(183,156,255,0.9)", transform: `scale(${1 + 1.2 * ola})`, opacity: enviado ? (1 - ola) * 0.8 : 0}} />
        <div style={{position: "absolute", inset: 0, borderRadius: 28, background: `linear-gradient(135deg, #9C7BFF, ${K.violeta})`, transform: `scale(${1 - 0.16 * ap})`,
          boxShadow: `0 0 ${16 + 26 * ap}px rgba(124,77,255,0.7), inset 0 1px 0 rgba(255,255,255,0.4)`, opacity: g >= TIPEO[1] - 2 ? 1 : 0.6}}>
          <svg width={56} height={56} viewBox="0 0 52 52" style={{position: "absolute", left: 0, top: 0}}>
            <path d="M26 36 L26 17 M18 24 L26 16 L34 24" fill="none" stroke="#fff" strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </div>
      </div>
      {/* barra que se llena con cada tilde (sin %), turquesa en LISTO */}
      <div style={{position: "absolute", left: 20, right: 20, bottom: 12, height: 6, borderRadius: 3, background: "rgba(255,255,255,0.08)"}}>
        <div style={{position: "absolute", left: 0, top: 0, bottom: 0, width: `${barra * 100}%`, borderRadius: 3, background: llena > 0 ? `linear-gradient(90deg, ${K.tilde}, ${K.tildeC})` : "linear-gradient(90deg, #6E4AD8, #B79CFF)",
          boxShadow: `0 0 ${10 + 14 * llena}px ${llena > 0 ? "rgba(95,224,190,0.9)" : "rgba(167,139,250,0.8)"}`}} />
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- casilleros 01-04 (punteados -> llenos con tilde)
const Casillero: React.FC<{g: number; k: number}> = ({g, k}) => {
  const c = CAS(k);
  const t = TILDE[k];
  const lleno = r(g, t - 2, t + 1);
  const trazo = r(g, t, t + 2, INOUT);
  const halo = g >= t ? cl((g - t) / 10) : 0;
  const flash = golpe(g, t, 1, 10);
  const espera = g >= (k === 0 ? ENVIO : TILDE[k - 1]) && g < t ? 0.5 + 0.5 * Math.cos((2 * Math.PI * g) / 16) : 0;
  return (
    <div style={{position: "absolute", left: c.x0, top: c.y0, width: c.x1 - c.x0, height: c.y1 - c.y0}}>
      {/* vuelta 10c: pendiente pero titulado (como la lista de Tiago 02 10,1): 0k + ícono + nombre en blanco al 70 % + EN COLA, bordes claros */}
      <div style={{position: "absolute", inset: 0, borderRadius: 16, opacity: 1 - lleno, background: `rgba(255,255,255,${0.035 + 0.03 * espera})`,
        border: `1.5px solid rgba(230,219,255,${0.5 + 0.2 * espera})`, boxShadow: `inset 0 1px 0 rgba(255,255,255,0.1), 0 0 ${14 * espera}px rgba(183,156,255,0.35)`}}>
        <div style={{position: "absolute", left: 20, top: 34, ...rotulo(18, "rgba(205,189,245,0.75)")}}>{`0${k + 1}`}</div>
        <div style={{position: "absolute", left: 66, top: 22, width: 52, height: 52, borderRadius: 14, border: "1.5px solid rgba(230,219,255,0.45)", background: "rgba(124,77,255,0.16)", boxSizing: "border-box"}}>
          <div style={{position: "absolute", left: 11, top: 11, opacity: 0.75}}><Glifo k={k} tam={28} /></div>
        </div>
        <div style={{position: "absolute", left: 136, top: 0, height: 96, lineHeight: "96px", fontFamily: POP, fontWeight: 700, fontSize: 38, color: "rgba(255,255,255,0.7)", whiteSpace: "nowrap"}}>{NOMBRES[k]}</div>
        <div style={{position: "absolute", right: 86, top: 38, ...rotulo(15, `rgba(205,189,245,${0.6 + 0.3 * espera})`), letterSpacing: "0.12em"}}>EN COLA</div>
        <div style={{position: "absolute", right: 22, top: 24, width: 48, height: 48, borderRadius: 24, border: "2px dashed rgba(230,219,255,0.4)", boxSizing: "border-box"}} />
      </div>
      {lleno > 0 ? (
        <div style={{position: "absolute", inset: 0, borderRadius: 16, ...vidrio(0.5 + flash), opacity: lleno,
          border: `1.5px solid rgba(95,224,190,${0.35 + 0.5 * flash})`, boxShadow: `inset 0 1.5px 0 rgba(255,255,255,0.25), 0 0 ${20 + 40 * flash}px rgba(63,182,155,${0.25 + 0.4 * flash}), 0 16px 30px rgba(0,0,0,0.45)`}}>
          <div style={{position: "absolute", left: 20, top: 34, ...rotulo(18)}}>{`0${k + 1}`}</div>
          <div style={{position: "absolute", left: 66, top: 22}}><IconoVidrio k={k} lado={52} /></div>
          <div style={{position: "absolute", left: 136, top: 0, height: 96, lineHeight: "96px", fontFamily: POP, fontWeight: 700, fontSize: 38, color: "#fff", whiteSpace: "nowrap",
            textShadow: `0 0 ${16 * flash}px rgba(95,224,190,0.8)`}}>{NOMBRES[k]}</div>
          <div style={{position: "absolute", right: 86, top: 38, ...rotulo(15, K.tildeC), letterSpacing: "0.12em"}}>HECHO</div>
          <div style={{position: "absolute", right: 22, top: 24, width: 48, height: 48}}>
            <div style={{position: "absolute", inset: 0, borderRadius: 24, border: `2px solid ${K.tildeC}`, transform: `scale(${1 + 1.2 * halo})`, opacity: (1 - halo) * 0.9}} />
            <div style={{position: "absolute", inset: 0, borderRadius: 24, background: `linear-gradient(135deg, ${K.tildeC}, ${K.tilde})`, transform: `scale(${0.5 + 0.5 * trazo})`,
              boxShadow: `0 0 ${12 + 24 * flash}px rgba(63,182,155,0.85)`}} />
            <Tilde u={trazo} tam={48} grosor={4.4} />
          </div>
        </div>
      ) : null}
    </div>
  );
};

// ---------------------------------------------------------------- cuerpos de las tarjetas grandes (lo que actúa)
const GUION = [["GANCHO", "Coach, consultor, infoproductor…"], ["PROMESA", "Déjame hacerlos yo por ti"], ["LLAMADO", "Agenda una asesoría"]];
const CuerpoGuion: React.FC<{g: number}> = ({g}) => {
  const palabras = GUION.map(([, l]) => l.split(" "));
  const total = palabras.flat().length;
  const n = cl((g - 248) / 13) * total; // se escribe solo en ~13 cuadros (como la IA de Tiago)
  let i0 = 0;
  // vuelta 10c: 546 px de ancho; 32 px blanco que corta en 2 renglones (ancho 472), filas una debajo de la otra
  return (
    <>
      <div style={{position: "absolute", left: 36, top: 138, width: 472, display: "flex", flexDirection: "column", gap: 16}}>
      {GUION.map(([rot], li) => {
        const ws = palabras[li];
        const base = i0;
        i0 += ws.length;
        return (
          <div key={li}>
            <div style={{...rotulo(15, "rgba(205,189,245,0.7)"), opacity: r(g, 246 + li * 4, 249 + li * 4)}}>{rot}</div>
            <div style={{marginTop: 6, fontFamily: POP, fontWeight: 600, fontSize: 32, lineHeight: "41px", width: 472}}>
              {ws.map((w, wi) => {
                const u = cl(n - base - wi);
                return (
                  <span key={wi} style={{display: "inline-block", marginRight: 11, opacity: u, transform: `translateY(${(1 - u) * 8}px)`,
                    filter: `${u < 1 ? `blur(${(1 - u) * 6}px) ` : ""}${li === 1 ? "drop-shadow(0 0 10px rgba(167,139,250,0.7))" : ""}` || undefined,
                    ...(li === 1 ? {backgroundImage: "linear-gradient(90deg, #FFFFFF, #E6DBFF)", WebkitBackgroundClip: "text", color: "transparent"} : {color: "#fff"})}}>
                    {w}
                  </span>
                );
              })}
            </div>
          </div>
        );
      })}
      </div>
      <div style={{position: "absolute", left: 36, right: 36, bottom: 30, height: 4, borderRadius: 2, background: "rgba(255,255,255,0.08)"}}>
        <div style={{width: `${(n / total) * 100}%`, height: 4, borderRadius: 2, background: "linear-gradient(90deg, #6E4AD8, #C2A7FF)", boxShadow: "0 0 10px rgba(167,139,250,0.9)"}} />
      </div>
    </>
  );
};

const CLIP = {x: 226, y: 210, w: 290, h: 110}; // vuelta 10c: tarjeta de 546 px (antes x 250, y 190, 470x96)
const PAUSAS = [[0.2, 0.3], [0.48, 0.58], [0.76, 0.86]];
const CuerpoEdicion: React.FC<{g: number}> = ({g}) => {
  // cada pausa: la tijera llega, la marca destella y la pausa se cierra en 4 cuadros
  const cierre = PAUSAS.map((_, i) => r(g, CORTES_ED[i] + 1, CORTES_ED[i] + 5, INOUT));
  const anchoPausa = PAUSAS.map(([a, b], i) => (b - a) * (1 - cierre[i]));
  const total = 1 - anchoPausa.reduce((m, x, i) => m + (PAUSAS[i][1] - PAUSAS[i][0]) - x, 0);
  const xs = (p: number) => {
    let x = p;
    PAUSAS.forEach(([a, b], i) => {
      if (p > a) x -= Math.min(p - a, b - a) - Math.min(p - a, anchoPausa[i]);
    });
    return (x / total) * CLIP.w;
  };
  const tijIdx = CORTES_ED.findIndex((c) => g < c + 2);
  const k = tijIdx < 0 ? 2 : tijIdx;
  const prev = k === 0 ? 0.05 : (PAUSAS[k - 1][0] + PAUSAS[k - 1][1]) / 2;
  const dest = (PAUSAS[k][0] + PAUSAS[k][1]) / 2;
  const tx = xs(lerp(prev, dest, r(g, (k === 0 ? 271 : CORTES_ED[k - 1] + 1), CORTES_ED[k], INOUT)));
  const corta = golpe(g, CORTES_ED[k] - 1, 1, 3);
  return (
    <>
      <div style={{position: "absolute", left: 36, top: 128, width: 168, height: 298, borderRadius: 16, overflow: "hidden", background: "#000", border: "1.5px solid rgba(230,219,255,0.7)",
        boxShadow: "0 12px 30px rgba(0,0,0,0.5), 0 0 24px rgba(124,77,255,0.35)"}}>
        <Sequence from={266 - INICIO} layout="none">
          <OffthreadVideo src={staticFile("trabajo/01.mp4")} trimBefore={437} muted style={{width: 168, height: 298, objectFit: "cover"}} />
        </Sequence>
        <div style={{position: "absolute", left: 10, top: 10, ...rotulo(12, "#fff"), letterSpacing: "0.1em", padding: "3px 8px", borderRadius: 6, background: "rgba(214,40,90,0.85)"}}>● REC</div>
      </div>
      <div style={{position: "absolute", left: CLIP.x, top: 132, ...rotulo(14, "rgba(205,189,245,0.75)"), letterSpacing: "0.14em"}}>CORTE DE PAUSAS</div>
      <div style={{position: "absolute", left: CLIP.x, top: CLIP.y, width: CLIP.w, height: CLIP.h, borderRadius: 12, overflow: "hidden", background: "rgba(10,6,24,0.6)", border: `1px solid ${K.linea}`}}>
        {Array.from({length: 34}, (_, i) => {
          const p = (i + 0.5) / 34;
          const enPausa = PAUSAS.findIndex(([a, b]) => p > a && p < b);
          if (enPausa >= 0 && cierre[enPausa] > 0.95) return null;
          const h = enPausa >= 0 ? 4 : 20 + 60 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.6));
          return <div key={i} style={{position: "absolute", left: xs(p) - 2, top: CLIP.h / 2 - h / 2, width: 5, height: h, borderRadius: 3, background: enPausa >= 0 ? "rgba(214,90,140,0.7)" : "#B79CFF"}} />;
        })}
        {PAUSAS.map(([a], i) =>
          anchoPausa[i] > 0.002 ? (
            <div key={i} style={{position: "absolute", left: xs(a), top: 0, width: (anchoPausa[i] / total) * CLIP.w, height: CLIP.h,
              background: `repeating-linear-gradient(135deg, rgba(214,70,130,0.30) 0 6px, rgba(214,70,130,0.08) 6px 12px)`, borderLeft: "1px solid rgba(255,120,170,0.7)", borderRight: "1px solid rgba(255,120,170,0.7)",
              boxShadow: `0 0 ${30 * golpe(g, CORTES_ED[i], 1, 4)}px rgba(255,255,255,0.9)`}} />
          ) : null,
        )}
      </div>
      {/* tijera */}
      <div style={{position: "absolute", left: CLIP.x + tx - 36, top: CLIP.y - 74, width: 72, height: 72, transform: `rotate(${90 - 22 * corta}deg) scale(${1 + 0.12 * corta})`,
        filter: `drop-shadow(0 0 ${10 + 12 * corta}px rgba(255,255,255,0.85)) drop-shadow(0 0 18px rgba(167,139,250,0.8))`}}>
        <Glifo k={1} tam={72} />
      </div>
      <div style={{position: "absolute", left: CLIP.x + tx - 1, top: CLIP.y - 6, width: 2, height: CLIP.h + 12, background: "#fff", opacity: 0.4 + 0.6 * corta, boxShadow: "0 0 10px #fff"}} />
      <div style={{position: "absolute", left: CLIP.x, top: CLIP.y + CLIP.h + 28, display: "flex", gap: 14, alignItems: "center"}}>
        {PAUSAS.map((_, i) => (
          <div key={i} style={{width: 18, height: 18, borderRadius: 9, border: `2px solid ${K.tildeC}`, background: cierre[i] > 0.5 ? K.tildeC : "transparent", boxShadow: cierre[i] > 0.5 ? "0 0 10px rgba(95,224,190,0.9)" : undefined}} />
        ))}
        <div style={{fontFamily: POP, fontWeight: 600, fontSize: 28, color: "#fff", marginLeft: 6, whiteSpace: "nowrap"}}>Pausas fuera</div>
      </div>
    </>
  );
};

const AJUSTES = ["OBJETIVO", "PÚBLICO", "PRESUPUESTO"];
const CuerpoCampana: React.FC<{g: number}> = ({g}) => {
  const pub = golpe(g, PUBLICA - 1, 1, 4);
  const activa = r(g, PUBLICA + 1, PUBLICA + 4);
  return (
    <>
      {AJUSTES.map((a, i) => {
        const on = r(g, SWITCH[i], SWITCH[i] + 3);
        const destello = golpe(g, SWITCH[i], 1, 5);
        return (
          <div key={i} style={{position: "absolute", left: 36, right: 36, top: 134 + i * 74, height: 60, borderRadius: 14, background: `rgba(255,255,255,${0.04 + 0.05 * on})`, border: `1px solid rgba(183,156,255,${0.18 + 0.4 * destello})`}}>
            <div style={{position: "absolute", left: 18, top: 0, lineHeight: "60px", ...rotulo(19, "#fff"), letterSpacing: "0.08em"}}>{a}</div>
            <div style={{position: "absolute", left: 194, right: 104, top: 26, height: 8, borderRadius: 4, background: "rgba(255,255,255,0.08)"}}>
              <div style={{width: `${on * (60 + i * 12)}%`, height: 8, borderRadius: 4, background: "linear-gradient(90deg, #6E4AD8, #C2A7FF)", boxShadow: "0 0 8px rgba(167,139,250,0.8)"}} />
            </div>
            <div style={{position: "absolute", right: 20, top: 12, width: 68, height: 36, borderRadius: 18, background: on > 0.5 ? `linear-gradient(90deg, ${K.tilde}, ${K.tildeC})` : "rgba(255,255,255,0.14)",
              boxShadow: `0 0 ${18 * destello}px rgba(95,224,190,0.9)`}}>
              <div style={{position: "absolute", left: 4 + 32 * on, top: 4, width: 28, height: 28, borderRadius: 14, background: "#fff", boxShadow: "0 2px 6px rgba(0,0,0,0.4)"}} />
            </div>
          </div>
        );
      })}
      <div style={{position: "absolute", left: 36, top: 370, width: 260, height: 70, borderRadius: 35, transform: `scale(${1 - 0.08 * pub})`, display: "flex", alignItems: "center", justifyContent: "center", gap: 12,
        background: activa > 0.5 ? "rgba(63,182,155,0.22)" : `linear-gradient(135deg, #9C7BFF, ${K.violeta})`, border: activa > 0.5 ? `1.5px solid ${K.tildeC}` : "1.5px solid rgba(230,220,255,0.5)",
        boxShadow: `0 0 ${20 + 30 * pub}px ${activa > 0.5 ? "rgba(63,182,155,0.6)" : "rgba(124,77,255,0.7)"}, inset 0 1px 0 rgba(255,255,255,0.4)`}}>
        {activa > 0.5 ? <div style={{width: 14, height: 14, borderRadius: 7, background: K.tildeC, boxShadow: `0 0 ${8 + 8 * Math.sin(g / 2)}px ${K.tildeC}`}} /> : null}
        <div style={{fontFamily: POP, fontWeight: 700, fontSize: 32, color: "#fff"}}>{activa > 0.5 ? "Activa" : "Publicar"}</div>
      </div>
    </>
  );
};

const NODOS = [["ANUNCIO", 2], ["ASESORÍA", 3], ["CLIENTE", 0]] as const;
const NX = [110, 272, 434]; // vuelta 10c: tarjeta de 546 px, nodos de 100 px (antes 150/380/610 y 124 px)
const CuerpoEstrategia: React.FC<{g: number}> = ({g}) => {
  const ICON = ["M3 10v4h4l6 4V6L7 10z M16 9a4 4 0 0 1 0 6", "M4 5h16v11H9l-5 4z M8 10h8", "M12 8m-4 0a4 4 0 1 0 8 0a4 4 0 1 0 -8 0 M4 21c1-4 4-6 8-6s7 2 8 6"];
  return (
    <>
      <svg width={546} height={480} style={{position: "absolute", left: 0, top: 0}}>
        {LINEAS_E.map((t0, i) => {
          const u = r(g, t0, t0 + 5, INOUT);
          const x0 = NX[i] + 56;
          const x1 = NX[i + 1] - 56;
          return (
            <g key={i}>
              <line x1={x0} y1={290} x2={x0 + (x1 - x0) * u} y2={290} stroke="#C2A7FF" strokeWidth={4} strokeLinecap="round" style={{filter: "drop-shadow(0 0 6px rgba(167,139,250,0.9))"}} />
              {u > 0 && u < 1 ? <circle cx={x0 + (x1 - x0) * u} cy={290} r={8} fill="#fff" style={{filter: "drop-shadow(0 0 10px #fff)"}} /> : null}
            </g>
          );
        })}
      </svg>
      {NODOS.map(([n], i) => {
        const e = r(g, 326 + i * 2, 330 + i * 2);
        const prende = i === 0 ? r(g, LINEAS_E[0], LINEAS_E[0] + 3) : r(g, LINEAS_E[i - 1] + 4, LINEAS_E[i - 1] + 7);
        return (
          <div key={i} style={{position: "absolute", left: NX[i] - 80, top: 240, width: 160, display: "flex", flexDirection: "column", alignItems: "center", opacity: e, transform: `scale(${0.6 + 0.4 * e})`, filter: e < 1 ? `blur(${(1 - e) * 6}px)` : undefined}}>
            <div style={{width: 100, height: 100, borderRadius: 50, ...vidrio(0.6 + 0.6 * prende), display: "flex", alignItems: "center", justifyContent: "center",
              border: `2px solid ${prende > 0.5 ? "rgba(95,224,190,0.85)" : "rgba(196,172,255,0.6)"}`}}>
              <svg width={46} height={46} viewBox="0 0 24 24"><path d={ICON[i]} fill="none" stroke="#fff" strokeWidth={1.9} strokeLinecap="round" strokeLinejoin="round" /></svg>
            </div>
            <div style={{marginTop: 14, textAlign: "center", fontFamily: POP, fontWeight: 600, fontSize: 26, color: "#fff", whiteSpace: "nowrap", textTransform: "capitalize",
              textShadow: prende > 0.5 ? "0 0 12px rgba(95,224,190,0.85)" : undefined}}>{n.toLowerCase()}</div>
          </div>
        );
      })}
      <div style={{position: "absolute", left: 36, top: 140, ...rotulo(15, "rgba(205,189,245,0.7)")}}>EL CAMINO DEL CLIENTE</div>
    </>
  );
};
const CUERPOS = [CuerpoGuion, CuerpoEdicion, CuerpoCampana, CuerpoEstrategia];

// ---------------------------------------------------------------- tarjeta grande: entra (5 c), actúa, se achica a su casillero (6 c)
// Vuelta 6 (crítica 8): entra con escala 1,25→1, desenfoque 10→0 y opacidad en 5 cuadros OUT. Sale con un achique real en 6
// cuadros INOUT: la caja viaja y se encoge hasta el casillero con el contenido escalado adentro (la caja baja de alto y lo recorta),
// y el encabezado (ícono + nombre) aterriza donde los tiene el casillero lleno (ícono 52 px en 66, 22; nombre 38 px en 136). En el
// último cuadro la tarjeta es el casillero y se funde encima de él: no queda ningún cuadro de tarjeta vacía. La tilde cae en el
// cuadro de llegada (TILDE = ACHICA + 6).
const ENC = {x: 36, y: 56, lado: 58, letra: 46}; // encabezado de la tarjeta (ícono + nombre)
// vuelta 10c: fondo casi opaco (antes 0,94-0,96): no se transparentan los casilleros que quedan debajo
const FONDO_TAR = "linear-gradient(160deg, rgba(62,38,134,0.995) 0%, rgba(34,20,78,0.995) 55%, rgba(20,12,46,0.995) 100%)";
const Tarjeta: React.FC<{g: number; k: number}> = ({g, k}) => {
  const e0 = ENTRA[k];
  const a0 = ACHICA[k];
  if (g < e0 || g >= a0 + 6) return null;
  const en = r(g, e0, e0 + 5, OUT3);
  const op = r(g, e0, e0 + 5) * (1 - r(g, a0 + 4.5, a0 + 6, INOUT));
  const ac = r(g, a0, a0 + 6, INOUT);
  const c = CAS(k);
  const [anchoT, altoT] = [TAR.x1 - TAR.x0, TAR.y1 - TAR.y0];
  const x0 = lerp(TAR.x0, c.x0, ac);
  const y0 = lerp(TAR.y0, c.y0, ac);
  const w = lerp(anchoT, c.x1 - c.x0, ac);
  const h = lerp(altoT, c.y1 - c.y0, ac);
  const sc = w / anchoT; // el contenido se achica con el ancho de la caja
  const scF = (c.x1 - c.x0) / anchoT; // 0,708 al llegar
  const hs = lerp(1, 52 / scF / ENC.lado, ac); // el ícono llega a 52 px
  const hx = lerp(ENC.x, 66 / scF, ac);
  const hy = lerp(ENC.y, 22 / scF, ac);
  const letra = lerp(1, 38 / (ENC.letra * (52 / scF / ENC.lado) * scF), ac); // el nombre llega a 38 px
  const esc = 1.25 - 0.25 * en;
  const resto = 1 - r(g, a0, a0 + 3, INOUT);
  // en la cámara a 1,8 de EDICIÓN el encabezado quedaría cortado en el borde: se apaga mientras dura
  const oculto = k === 1 ? 1 - r(g, 270, 274) * (1 - r(g, 286, 290)) : 1;
  const Cuerpo = CUERPOS[k];
  const gira = (Math.floor(g) * 30) % 360;
  return (
    // vuelta 10c: misma entrada (1,25 -> 1, desenfoque, rotateX), pero anclada en el borde izquierdo: crece hacia la derecha y no pisa la vista previa
    <div style={{position: "absolute", left: x0, top: y0, width: w, height: h, opacity: op, transformOrigin: "0% 50%", transform: `translateZ(${60 * (1 - ac)}px) scale(${esc}) rotateX(${(1 - en) * 10}deg)`,
      filter: en < 0.999 ? `blur(${(1 - en) * 10}px)` : undefined, borderRadius: lerp(26, 16, ac), ...vidrio(1 - 0.5 * ac), background: FONDO_TAR, overflow: "hidden"}}>
      <div style={{position: "absolute", left: 0, top: 0, width: anchoT, height: altoT, transformOrigin: "0 0", transform: `scale(${sc})`}}>
        <div style={{position: "absolute", inset: 0, opacity: resto}}>
          <div style={{position: "absolute", inset: 0, opacity: oculto}}>
            <div style={{position: "absolute", left: 36, top: 30, ...rotulo(17)}}>{`TAREA 0${k + 1}`}</div>
            <div style={{position: "absolute", right: 34, top: 30, display: "flex", alignItems: "center", gap: 10, padding: "8px 14px", borderRadius: 16, background: "rgba(124,77,255,0.22)", border: "1px solid rgba(183,156,255,0.5)"}}>
              <svg width={18} height={18} viewBox="0 0 36 36" style={{transform: `rotate(${gira}deg)`}}>
                <circle cx={18} cy={18} r={14} fill="none" stroke={K.lila} strokeWidth={5} strokeLinecap="round" strokeDasharray="30 100" />
              </svg>
              <div style={{...rotulo(14, "#EFE7FF"), letterSpacing: "0.1em"}}>EN CURSO</div>
            </div>
          </div>
          <div style={{position: "absolute", left: 36, right: 36, top: 122, height: 1, background: "rgba(205,189,245,0.16)"}} />
          <Cuerpo g={g} />
          {/* brillo que cruza el vidrio al entrar */}
          <div style={{position: "absolute", top: -100, bottom: -100, width: 200, left: -260 + 1200 * r(g, e0 + 1, e0 + 12, INOUT), transform: "skewX(-18deg)",
            background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(230,220,255,0.16), rgba(255,255,255,0))"}} />
        </div>
        {/* encabezado: viaja a su lugar en el casillero */}
        <div style={{position: "absolute", left: hx, top: hy, display: "flex", alignItems: "center", gap: 16, transformOrigin: "0 0", transform: `scale(${hs})`, opacity: oculto}}>
          <IconoVidrio k={k} lado={ENC.lado} />
          <div style={{fontFamily: POP, fontWeight: 700, fontSize: ENC.letra, color: "#fff", lineHeight: "60px", whiteSpace: "nowrap", transformOrigin: "0 50%", transform: `scale(${letra})`}}>{NOMBRES[k]}</div>
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- línea de tiempo: 4 pistas que se llenan detrás del cabezal
// Cada pista tiene su contenido tenue desde el principio (las miniaturas se cargan con un barrido 214-226); cuando arranca
// su tarea, la parte que ya pasó el cabezal se prende de golpe (6 cuadros) y desde ahí se prende detrás del cabezal.
// vuelta 4: la pista VIDEO lleva los anuncios reales de la agencia (public/trabajo), un clip por color, reproduciéndose
const TRABAJOS = ["01", "02", "04", "06", "10"];
const COL_CLIP = ["#B79CFF", "#5FE0BE", "#E07AD8", "#7C9CFF", "#FFC46B"];
// cuadro del clip donde arranca (en 204) y qué parte del alto se ve (fracción de arriba que queda afuera); revisados sin números
const TRIM_CLIP = [636, 487, 420, 171, 528]; // vuelta 5 (OCR a 2 cps): 01 26,5 s, 02 20,3 s, 04 17,5 s, 06 7,1 s, 10 22 s; antes 01/02 "14 DÍAS", 04 "$10.000", 10 "5 mill."
const RECORTE_CLIP = [0.1, 0.1, 0.1, 0.1, 0.1];
const Clips: React.FC<{ancho: number; alto: number}> = ({ancho, alto}) => {
  const cw = ancho / TRABAJOS.length;
  const ch = (cw * 16) / 9;
  return (
    <>
      {TRABAJOS.map((t, i) => (
        <div key={t} style={{position: "absolute", left: i * cw, top: 0, width: cw - 4, height: alto, borderRadius: 6, overflow: "hidden", background: "#000"}}>
          <OffthreadVideo src={staticFile(`trabajo/${t}.mp4`)} trimBefore={TRIM_CLIP[i]} muted style={{position: "absolute", left: 0, top: -ch * RECORTE_CLIP[i], width: cw, height: ch, objectFit: "cover"}} />
          <div style={{position: "absolute", left: 0, right: 0, top: 0, height: 4, background: COL_CLIP[i], boxShadow: `0 0 8px ${COL_CLIP[i]}`}} />
        </div>
      ))}
    </>
  );
};
const LineaDeTiempo: React.FC<{g: number}> = ({g}) => {
  const ancho = LT.p1 - LT.p0;
  const avance = r(g, ENVIO, LISTO, (x) => x);
  const cab = LT.p0 + avance * ancho;
  const lleno = (k: number) => (cab - LT.p0) * r(g, ENTRA[k], ENTRA[k] + 6, INOUT);
  const caja = (k: number, wpx: number): React.CSSProperties => ({position: "absolute", left: LT.p0, top: LT.pistas[k], width: Math.max(0, wpx), height: LT.altos[k], overflow: "hidden", borderRadius: 10});
  const carga = r(g, CARGA[0], CARGA[1], INOUT);
  const PICOS = (onda as {picos: number[]}).picos;
  const corre = g >= ENVIO && g < LISTO + 6;
  const halo = 0.75 + 0.25 * Math.sin(g / 2.2);
  const BLOQ_G = [0, 1, 2, 3].map((i) => ({x: 6 + i * 176, w: 166}));
  const SEG_E = [0, 1, 2].map((i) => ({x: 6 + i * 236, w: 220}));
  const fondoPistas = LT.pistas[3] + LT.altos[3];
  const barra = (k: number, alto: number) => ({top: (LT.altos[k] - alto) / 2, height: alto});
  const Onda: React.FC<{color: string; alto: number}> = ({color, alto}) => (
    <svg width={ancho} height={alto} style={{position: "absolute", left: 0, top: 0}}>
      {PICOS.map((p, i) => <line key={i} x1={(i / PICOS.length) * ancho} x2={(i / PICOS.length) * ancho} y1={alto / 2 - (alto / 2 - 4) * p} y2={alto / 2 + (alto / 2 - 4) * p} stroke={color} strokeWidth={2} strokeLinecap="round" />)}
    </svg>
  );
  return (
    <div style={{position: "absolute", left: 0, top: 0, width: 1080, height: 1920}}>
      <div style={{position: "absolute", left: LT.x0, top: LT.y0, width: LT.x1 - LT.x0, height: LT.y1 - LT.y0, borderRadius: 18, background: "rgba(6,3,16,0.55)", border: `1px solid ${K.linea}`,
        boxShadow: "inset 0 1px 0 rgba(255,255,255,0.08)"}} />
      <div style={{position: "absolute", left: 106, top: LT.y0 + 14, ...rotulo(17)}}>LÍNEA DE TIEMPO</div>
      <div style={{position: "absolute", right: 1080 - 974, top: LT.y0 + 14, ...rotulo(15, "rgba(205,189,245,0.6)"), letterSpacing: "0.12em"}}>{g >= LISTO ? "LISTO PARA PUBLICAR" : g >= ENVIO ? "MONTANDO" : "EN ESPERA"}</div>
      {/* VOZ: la onda real de la voz de Persona (tenue; brillante detrás del cabezal) */}
      <div style={{position: "absolute", left: 106, top: LT.voz, lineHeight: "60px", ...rotulo(18, "rgba(205,189,245,0.75)"), letterSpacing: "0.06em"}}>VOZ</div>
      <div style={{position: "absolute", left: LT.p0, top: LT.voz, width: ancho, height: 60, opacity: 0.28}}><Onda color="#B79CFF" alto={60} /></div>
      <div style={{position: "absolute", left: LT.p0, top: LT.voz, width: Math.max(0, cab - LT.p0), height: 60, overflow: "hidden", opacity: g >= ENVIO ? 0.85 : 0}}><Onda color="#D9CCFF" alto={60} /></div>
      {Array.from({length: 41}, (_, s) => (
        <div key={s} style={{position: "absolute", left: LT.p0 + (s / 40) * ancho, top: LT.regla + (s % 5 ? 6 : 0), width: 1.5, height: s % 5 ? 8 : 14, background: "rgba(205,189,245,0.45)"}} />
      ))}
      {PISTAS.map((p, i) => {
        const activa = g >= ENTRA[i] && g < TILDE[i] + 4;
        return (
          <div key={p}>
            <div style={{position: "absolute", left: 106, top: LT.pistas[i], lineHeight: `${LT.altos[i]}px`, ...rotulo(18, activa ? "#fff" : "rgba(205,189,245,0.75)"), letterSpacing: "0.06em",
              textShadow: activa ? "0 0 10px rgba(183,156,255,0.9)" : undefined}}>{p}</div>
            <div style={{position: "absolute", left: LT.p0, top: LT.pistas[i], width: ancho, height: LT.altos[i], borderRadius: 10, background: activa ? "rgba(124,77,255,0.12)" : "rgba(255,255,255,0.035)",
              border: `1px ${activa ? "solid rgba(183,156,255,0.5)" : "dashed rgba(205,189,245,0.14)"}`, boxSizing: "border-box"}} />
          </div>
        );
      })}
      {/* GUION: 4 bloques (contorno tenue -> violeta detrás del cabezal) */}
      {/* vuelta 10c: los clips ya están puestos en color tenue desde la entrada (antes contornos punteados) y se prenden detrás del cabezal */}
      {BLOQ_G.map((b, i) => <div key={i} style={{position: "absolute", left: LT.p0 + b.x, ...barra(0, 40), top: LT.pistas[0] + barra(0, 40).top, width: b.w, borderRadius: 8, background: "linear-gradient(180deg, rgba(165,132,255,0.42), rgba(124,77,255,0.32))", border: "1px solid rgba(230,219,255,0.35)", boxSizing: "border-box"}} />)}
      <div style={caja(0, lleno(0))}>
        {BLOQ_G.map((b, i) => <div key={i} style={{position: "absolute", left: b.x, ...barra(0, 40), width: b.w, borderRadius: 8, background: "linear-gradient(180deg, #A584FF, #7C4DFF)", boxShadow: "inset 0 1px 0 rgba(255,255,255,0.45), 0 0 10px rgba(124,77,255,0.5)"}} />)}
      </div>
      {/* VIDEO: los anuncios reales, tenues desde 214 (barrido de carga) y brillantes detrás del cabezal desde EDICIÓN */}
      {/* una sola capa de clips (la mitad de cuadros de video por muestra): lo que no pasó el cabezal va tapado por un velo oscuro */}
      <div style={{...caja(1, ancho * carga), boxShadow: lleno(1) > 0 ? "0 0 14px rgba(124,77,255,0.5)" : undefined}}>
        <Clips ancho={ancho} alto={LT.altos[1]} />
        <div style={{position: "absolute", left: lleno(1), top: 0, right: 0, bottom: 0, background: "rgba(14,9,32,0.45)"}} />
      </div>
      {carga > 0 && carga < 1 ? <div style={{position: "absolute", left: LT.p0 + ancho * carga - 2, top: LT.pistas[1] - 3, width: 3, height: LT.altos[1] + 6, background: "#fff", boxShadow: "0 0 12px #fff, 0 0 22px #B79CFF"}} /> : null}
      {/* CAMPAÑA: barra larga */}
      <div style={{position: "absolute", left: LT.p0 + 4, top: LT.pistas[2] + 12, width: ancho - 8, height: 36, borderRadius: 18, background: "linear-gradient(90deg, rgba(46,156,128,0.4), rgba(95,224,190,0.34) 60%, rgba(183,156,255,0.3))", border: "1px solid rgba(95,224,190,0.4)", boxSizing: "border-box"}} />
      <div style={caja(2, lleno(2))}>
        <div style={{position: "absolute", left: 4, top: 12, width: ancho - 8, height: 36, borderRadius: 18, background: "linear-gradient(90deg, #2E9C80, #5FE0BE 60%, #B79CFF)", boxShadow: "0 0 14px rgba(95,224,190,0.6)"}} />
      </div>
      {/* ESTRATEGIA: 3 tramos unidos */}
      {SEG_E.map((s, i) => <div key={i} style={{position: "absolute", left: LT.p0 + s.x, top: LT.pistas[3] + 12, width: s.w, height: 36, borderRadius: 18, background: "rgba(224,122,216,0.26)", border: "1px solid rgba(230,219,255,0.35)", boxSizing: "border-box"}} />)}
      <div style={caja(3, lleno(3))}>
        {SEG_E.map((s, i) => <div key={i} style={{position: "absolute", left: s.x, top: 12, width: s.w, height: 36, borderRadius: 18, border: "1.5px solid #C2A7FF", background: "rgba(124,77,255,0.4)", boxSizing: "border-box", boxShadow: "0 0 10px rgba(124,77,255,0.5)"}} />)}
      </div>
      {/* luz local: borde blanco con halo donde la pista se está llenando (6 cuadros desde que entra su tarea) */}
      {[0, 1, 2, 3].map((k) => {
        const u = r(g, ENTRA[k], ENTRA[k] + 6, INOUT);
        if (u <= 0 || u >= 1 || lleno(k) < 4) return null;
        return <div key={k} style={{position: "absolute", left: LT.p0 + lleno(k) - 3, top: LT.pistas[k] - 4, width: 6, height: LT.altos[k] + 8, borderRadius: 3, background: "#fff",
          boxShadow: "0 0 10px #fff, 0 0 28px rgba(183,156,255,0.95)", opacity: 0.6 + 0.4 * Math.sin(Math.PI * u)}} />;
      })}
      {/* EDICIÓN: cada corte de la tijera deja en la pista VIDEO una barra rayada alta (sube en 3 cuadros, destella) */}
      {CORTES_ED.map((c, i) => {
        const u = r(g, c, c + 3);
        if (u <= 0) return null;
        const x = LT.p0 + r(c, ENVIO, LISTO, (y) => y) * ancho;
        const fl = golpe(g, c, 1, 6);
        return (
          <div key={i} style={{position: "absolute", left: x - 11, top: LT.pistas[1] - 16, width: 22, height: LT.altos[1] + 32, borderRadius: 5, transform: `scaleY(${u})`,
            background: "repeating-linear-gradient(135deg, rgba(255,130,180,0.95) 0 5px, rgba(214,70,130,0.3) 5px 10px)", border: "1px solid rgba(255,180,210,0.9)", boxSizing: "border-box",
            boxShadow: `0 0 ${6 + 24 * fl}px rgba(255,120,170,${0.45 + 0.5 * fl})`}} />
        );
      })}
      {/* estela detrás del cabezal + cabezal con halo (de la regla al fondo de las pistas) */}
      {corre ? <div style={{position: "absolute", left: Math.max(LT.p0, cab - 160), top: LT.voz, width: Math.min(160, cab - LT.p0), height: fondoPistas - LT.voz, background: "linear-gradient(90deg, rgba(220,205,255,0), rgba(220,205,255,0.12))"}} /> : null}
      <div style={{position: "absolute", left: cab - 1.5, top: LT.regla - 4, width: 3, height: fondoPistas - LT.regla + 8, background: "#fff", boxShadow: `0 0 8px #fff, 0 0 ${18 + 10 * halo}px rgba(183,156,255,0.95)`, opacity: g >= ENVIO ? 1 : 0.4}} />
      <div style={{position: "absolute", left: cab - 36, top: LT.regla - 44, width: 72, height: 72, borderRadius: 36, background: "radial-gradient(circle, rgba(235,225,255,0.85), rgba(160,120,255,0.35) 35%, rgba(124,77,255,0) 70%)", opacity: (g >= ENVIO ? 1 : 0.3) * halo}} />
      <div style={{position: "absolute", left: cab - 9, top: LT.regla - 16, width: 18, height: 18, borderRadius: "3px 3px 9px 9px", background: "#fff", boxShadow: "0 0 12px rgba(255,255,255,0.9)"}} />
    </div>
  );
};

// ---------------------------------------------------------------- vista previa: Persona en vivo + el trabajo que se le ve (subtítulo, empujón, Activa)
const Previa: React.FC<{gs: number; gi: number; w: number; cromo: number}> = ({gs, gi, w, cromo}) => {
  const apaga = 1 - r(gs, PANEL.sale0, PANEL.sale0 + 4, INOUT);
  // k: 0 = plano completo de la vista previa (escala SN, top 0: igual a PlanoCompleto), 1 = PlanoAbierto de la técnica.
  // Va con el peso de la salida: en 356 la vista previa llena la pantalla con el mismo cuadro que la técnica en 356.
  const k = gs >= PANEL.sale0 ? 1 - w : 0;
  const empuja = 0.08 * r(gs, ENTRA[2], ENTRA[2] + 7); // 296: empujón de edición
  const tec = empujon(gs - TEC.f0, TEC.titulo, {golpe: 0.05});
  const sel = r(gs, LISTO, LISTO + 3) * (1 - r(gs, PANEL.sale0 - 1, PANEL.sale0 + 2)); // caja "+ SUBTÍTULOS": en LISTO, sin tarjeta encima
  const activa = r(gs, TILDE[2], TILDE[2] + 4) * apaga; // 323: ● ACTIVA
  return (
    <div style={{position: "absolute", left: PREV.x0, top: PREV.y0, width: PREV.w, height: PREV.h, borderRadius: 20 * w, overflow: "hidden", background: "#000",
      boxShadow: `0 0 0 ${1.5 * w}px rgba(214,198,255,${0.5 * w}), 0 20px 50px rgba(0,0,0,${0.5 * w})`}}>
      <div style={{position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "0 0", transform: `scale(${1 / SFULL})`}}>
        <PlanoAbierto f={gi} f0={0} escala={lerp(SN, 1.07, k)} top={180 * k} empuje={lerp(empuja, tec, k)} ojo={{x: 540, y: lerp(700, 840, k)}} />
        {/* vuelta 11 (crítica v10, arreglo 3): sin el subtítulo en miniatura de 268-348 (había dos subtítulos a la vez; en T02 10,4 la vista previa no tiene) */}
        {sel > 0 ? (
          <div style={{position: "absolute", left: 110, top: 1150, width: 860, height: 150, opacity: sel, border: "6px solid #C2A7FF", borderRadius: 10, boxShadow: "0 0 30px rgba(167,139,250,0.8)", transform: `scale(${1.08 - 0.08 * sel})`}}>
            {/* orquestador, vuelta 11: la caja ya no encuadra un subtítulo real; adentro, el subtítulo en esquema (dos barras que se escriben) */}
            <div style={{position: "absolute", left: 120, top: 47, height: 44, width: 360 * sel, borderRadius: 22, background: "#fff", boxShadow: "0 0 18px rgba(255,255,255,0.5)"}} />
            <div style={{position: "absolute", left: 500, top: 47, height: 44, width: 220 * r(gs, LISTO + 1, LISTO + 4), borderRadius: 22, background: "linear-gradient(90deg, #B79CFF, #7C4DFF)", boxShadow: "0 0 18px rgba(124,77,255,0.7)"}} />
            {[[0, 0], [1, 0], [0, 1], [1, 1]].map(([a, b], i) => (
              <div key={i} style={{position: "absolute", left: a ? 860 - 18 : -18, top: b ? 150 - 18 : -18, width: 30, height: 30, borderRadius: 6, background: "#fff", boxShadow: "0 0 10px rgba(167,139,250,0.9)"}} />
            ))}
            <div style={{position: "absolute", left: -6, top: -104, padding: "8px 22px", borderRadius: 12, background: "#7C4DFF", boxShadow: "0 0 30px rgba(124,77,255,0.9)", ...rotulo(62, "#fff"), letterSpacing: "0.12em"}}>+ SUBTÍTULOS</div>
          </div>
        ) : null}
      </div>
      <div style={{position: "absolute", left: 12, top: 12, ...rotulo(12, "#fff"), letterSpacing: "0.12em", padding: "4px 9px", borderRadius: 6, background: "rgba(10,6,24,0.6)", opacity: cromo}}>
        <span style={{color: "#FF5F7A"}}>●</span> EN VIVO
      </div>
      {activa > 0 ? (
        <div style={{position: "absolute", right: 12, top: 12, display: "flex", alignItems: "center", gap: 6, padding: "4px 10px", borderRadius: 12, background: "rgba(20,60,52,0.8)",
          border: `1px solid ${K.tildeC}`, boxShadow: `0 0 ${8 + 10 * golpe(gs, TILDE[2], 2, 6)}px rgba(95,224,190,0.8)`, opacity: activa * cromo, transform: `scale(${0.7 + 0.3 * activa})`, transformOrigin: "100% 0"}}>
          <div style={{width: 8, height: 8, borderRadius: 4, background: K.tildeC, boxShadow: `0 0 6px ${K.tildeC}`}} />
          <div style={{...rotulo(12, "#EFFFFA"), letterSpacing: "0.12em"}}>ACTIVA</div>
        </div>
      ) : null}
    </div>
  );
};

// vuelta 10c: el oscurecido del foco en 4 piezas que se tocan sin costura alrededor de la vista previa (que queda libre)
const FX = PREV.x0 + PREV.w + 4; // 434
const FOCO = [
  {x0: VEN.x0, x1: PREV.x0 - 4, y0: PREV.y0 - 4, y1: PREV.y0 + PREV.h + 4, radio: "0"},
  {x0: FX, x1: VEN.x1, y0: VEN.y0, y1: VEN.y1, radio: `0 ${VEN.radio}px ${VEN.radio}px 0`},
  {x0: VEN.x0, x1: FX, y0: VEN.y0, y1: PREV.y0 - 4, radio: `${VEN.radio}px 0 0 0`},
  {x0: VEN.x0, x1: FX, y0: PREV.y0 + PREV.h + 4, y1: VEN.y1, radio: `0 0 0 ${VEN.radio}px`},
];

// ---------------------------------------------------------------- la ventana entera en un instante (gs con decimales, gi entero para las imágenes)
const Grupo: React.FC<{gs: number; gi: number}> = ({gs, gi}) => {
  const v = vista(gs);
  const cromo = cromoDe(gs);
  // vuelta 10c: las partes entran mientras la ventana se achica (205-212) y en 210 ya está todo puesto (antes 208-220)
  const parte = (i: number) => ({opacity: gs >= PANEL.sale0 ? cromo : r(gs, 205 + i, 210 + i), transform: `translateY(${(1 - r(gs, 205 + i, 210 + i)) * 24}px)`});
  const foco = Math.max(...ENTRA.map((e, k) => r(gs, e, e + 6) * (1 - r(gs, ACHICA[k], ACHICA[k] + 6))));
  const plano2D = v.w < 1e-3;
  return (
    // cámara 3D (perspectiva real); con w = 0 (pantalla completa: 204 y 356) va en 2D exacto para que el empalme calce al píxel
    <div style={plano2D ? {position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "0 0", transform: `translate(${v.cx - v.s * v.fx}px, ${v.cy - v.s * v.fy}px) scale(${v.s})`}
      : {position: "absolute", left: 0, top: 0, width: 1080, height: 1920, perspective: `${P3}px`, perspectiveOrigin: `${v.cx}px ${v.cy}px`}}>
      <div style={plano2D ? {position: "absolute", inset: 0} : {position: "absolute", inset: 0, transformStyle: "preserve-3d", transformOrigin: `${v.fx}px ${v.fy}px`,
        transform: `translate3d(${v.cx - v.fx}px, ${v.cy - v.fy}px, ${v.dz}px) rotateX(${v.rx}deg) rotateY(${v.ry}deg)`}}>
        <div style={{position: "absolute", inset: 0, opacity: cromo}}>
          <div style={{position: "absolute", left: VEN.x0, top: VEN.y0, width: VEN.x1 - VEN.x0, height: VEN.y1 - VEN.y0, borderRadius: VEN.radio,
            background: "linear-gradient(180deg, rgba(38,23,84,0.96) 0%, rgba(25,16,62,0.97) 45%, rgba(12,7,28,0.98) 100%)", border: "1.5px solid rgba(183,156,255,0.6)",
            boxShadow: "0 0 0 1px rgba(124,77,255,0.18), 0 0 70px rgba(124,77,255,0.2), 0 60px 120px rgba(0,0,0,0.7), inset 0 1.5px 0 rgba(255,255,255,0.2)"}} />
          {/* borde de arriba con brillo (luz de recorte del vidrio) */}
          <div style={{position: "absolute", left: VEN.x0 + 40, top: VEN.y0, width: VEN.x1 - VEN.x0 - 80, height: 2, background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(235,225,255,0.85) 30%, rgba(214,120,230,0.7) 70%, rgba(255,255,255,0))", filter: "blur(0.5px)"}} />
          {["#FF5F57", "#FEBC2E", "#28C840"].map((col, i) => (
            <div key={i} style={{position: "absolute", left: 92 + i * 24, top: 301, width: 14, height: 14, borderRadius: 7, background: col, opacity: 0.85}} />
          ))}
          <div style={{position: "absolute", left: 172, top: 290, lineHeight: "36px", whiteSpace: "nowrap"}}>
            <span style={{fontFamily: POP, fontWeight: 700, fontSize: 24, color: "#fff", letterSpacing: "0.12em"}}>AGENCIA</span>
            <span style={{fontFamily: MONO, fontSize: 18, color: "rgba(205,189,245,0.7)"}}>{"  ·  tus_anuncios"}</span>
          </div>
          <Chip g={gs} />
          <div style={{position: "absolute", left: VEN.x0, top: 336, width: VEN.x1 - VEN.x0, height: 1, background: "rgba(205,189,245,0.14)"}} />
          <div style={parte(0)}><Pedido g={gs} /></div>
          <div style={parte(1)}>{[0, 1, 2, 3].map((k) => <Casillero key={k} g={gs} k={k} />)}</div>
          <div style={parte(2)}><LineaDeTiempo g={gs} /></div>
        </div>
        <Previa gs={gs} gi={gi} w={v.w} cromo={cromo} />
        {/* foco: el panel se oscurece detrás de la tarjeta grande, menos la vista previa (vuelta 10c: Persona siempre a la vista) */}
        {foco > 0
          ? FOCO.map((z, i) => <div key={i} style={{position: "absolute", left: z.x0, top: z.y0, width: z.x1 - z.x0, height: z.y1 - z.y0, borderRadius: z.radio, background: "rgba(8,4,20,0.5)", opacity: foco}} />)
          : null}
        {/* sombra de contacto de la tarjeta (vuelta 10c: debajo de la columna derecha) */}
        {foco > 0 ? <div style={{position: "absolute", left: 470, top: 866, width: 500, height: 72, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(0,0,0,0.55), rgba(0,0,0,0) 70%)", opacity: foco}} /> : null}
        {[0, 1, 2, 3].map((k) => <Tarjeta key={k} g={gs} k={k} />)}
        <div style={{position: "absolute", inset: 0, opacity: cromo}}><BordeBrillo gs={gs} /></div>
      </div>
    </div>
  );
};

const RAPIDO: [number, number][] = [
  [PANEL.entra0, PANEL.entra1 + 1], ...ENTRA.map((e): [number, number] => [e, e + 6]), ...ACHICA.map((a): [number, number] => [a, a + 6]),
  [268, 275], [287, 296], [PANEL.sale0, PANEL.sale1 - 1],
];

/** una muestra de la escena: fondo con paralaje, sombra de contacto y la ventana entera (vuelta 5: sin máscara, pasa detrás del subtítulo) */
const Escena: React.FC<{g: number; gi: number}> = ({g, gi}) => {
  return (
    <AbsoluteFill>
      <Fondo g={g} />
      <Sombra gs={g} />
      <Grupo gs={g} gi={gi} />
    </AbsoluteFill>
  );
};

/** Subtítulo corrido: hasta "estrategia" el agrupado global (f0 0; dur 352 = donde arranca el de la técnica, f0 - 2) y desde
 *  "que" (354,7) el MISMO <Subtitulos> de la técnica (f0 354, dur 121): al ensamblar 356|357 es un solo subtítulo, sin
 *  palabras repetidas. Top 1160 como la técnica y el resto del video. */
const T_QUE = (PALABRAS.find((p) => p.start * 24 >= TEC.f0 - 2) as {start: number}).start * 24;
// vuelta 6 (crítica 6): en la salida el subtítulo se va con "estrategia" (351-353, la palabra termina en 349,9) y vuelve con
// fundido de 3 cuadros (353-356) ya con "que me ha" en gris, quieto en su primer estado hasta que arranca "que" (354,2).
const SUB_SALE = {fuera: [351, 353], vuelve: [353, 356]};
const opacidadSub = (g: number) =>
  g < SUB_SALE.vuelve[0] ? 1 - r(g, SUB_SALE.fuera[0], SUB_SALE.fuera[1], INOUT) : r(g, SUB_SALE.vuelve[0], SUB_SALE.vuelve[1], INOUT);
const SubtituloCorrido: React.FC<{g: number; top?: number; anticipa?: boolean}> = ({g, top = 1160, anticipa = false}) =>
  g + 0.48 >= T_QUE || (anticipa && g >= SUB_SALE.vuelve[0]) ? (
    <Subtitulos f={Math.max(g, T_QUE - 0.45) - TEC.f0} f0={TEC.f0} dur={TEC.dur} top={top} clave={TEC_CLAVE} />
  ) : (
    <Subtitulos f={g} f0={0} dur={TEC.f0 - 2} top={top} clave={CLAVE_SUB} />
  );

/** vuelta 11 (crítica v10, arreglo 3): el subtítulo va sobre fondo liso como en T02 10,4 / 11,4: franja de 100 px (pantalla
 *  y 1150-1250, bordes de 25 px) rgba(10,6,24,0,86) con desenfoque de 12 px de lo de atrás: las pistas no se ven detrás de las
 *  letras. Va con el peso del panel: 0 en 204 y desde 356 (el empalme con la técnica no cambia). */
const FranjaSub: React.FC<{g: number}> = ({g}) => {
  const o = pesoPanel(g);
  if (o <= 0) return null;
  const borde = "linear-gradient(180deg, rgba(0,0,0,0) 0%, #000 20%, #000 80%, rgba(0,0,0,0) 100%)";
  return (
    <div style={{position: "absolute", left: 0, top: 1125, width: 1080, height: 150, opacity: o, WebkitMaskImage: "linear-gradient(90deg, rgba(0,0,0,0.6) 0%, #000 14%, #000 86%, rgba(0,0,0,0.6) 100%)"}}>
      <div style={{position: "absolute", inset: 0, backdropFilter: "blur(12px)", WebkitBackdropFilter: "blur(12px)", background: "rgba(10,6,24,0.86)", WebkitMaskImage: borde}} />
    </div>
  );
};

/** El panel completo (cuadros globales 204-357). Va en <Sequence from={INICIO} durationInFrames={DUR}>. */
export const PanelAgencia: React.FC = () => {
  const g = useCurrentFrame() + INICIO;
  return (
    <AbsoluteFill>
      <Look f={g} vineta={0.55} grano={0.07}>
        {/* vuelta 6: el barrido de salida a 16 muestras (obturador de medio cuadro): sin copias de la cara */}
        <Desenfoque f={g} rapido={RAPIDO} muestras={g >= PANEL.sale0 - 0.5 && g < PANEL.sale1 ? 16 : 8} obturador={g < 212 ? 0.12 : 0.5}>{(x) => <Escena g={x} gi={g} />}</Desenfoque>
      </Look>
      <FranjaSub g={g} />
      <div style={{position: "absolute", inset: 0, opacity: opacidadSub(g)}}>
        <SubtituloCorrido g={g} anticipa />
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- composición de prueba: 178-379 (1 s antes y 1 s después)
export const PRUEBA = {desde: 178, hasta: 380, dur: 202};
const Contexto: React.FC = () => {
  const g = useCurrentFrame() + PRUEBA.desde;
  return (
    <AbsoluteFill>
      <Look f={g} vineta={0.55} grano={0.07}>
        {g < INICIO + DUR - 1 ? <PlanoCompleto f={g} f0={0} /> : <PlanoAbierto f={g} f0={0} empuje={empujon(g - TEC.f0, TEC.titulo, {golpe: 0.05})} />}
      </Look>
      <SubtituloCorrido g={g} />
    </AbsoluteFill>
  );
};
export const PruebaPanel: React.FC = () => (
  <AbsoluteFill>
    <Contexto />
    <Sequence from={INICIO - PRUEBA.desde} durationInFrames={DUR} layout="none">
      <PanelAgencia />
    </Sequence>
  </AbsoluteFill>
);
