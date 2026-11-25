// T4 · piezas propias del tramo (todo en cuadro global x, sirve dentro de <Desenfoque>):
//   Tarjetas17 (E17: 2 tarjetas de vidrio con anuncios reales 04 y 10, detrás de Persona), CajaCuenta (E17-E18: rótulo
//   mono + caja violeta #7857F5 que cuenta 0 -> 200, "MIL", "DÓLARES AL MES" tipeado; gira a "+10 NEGOCIOS"),
//   Baldosas (E18-E19: 10 rubros con glifo que caen y se tildan), Casillero + BaldosaTu (E19), PildoraAnillo (E20:
//   "100 % DEDICADA" con anillo que se llena y cuenta), Tarjetas20 (E20: anuncios 01 y 06; terminan EXACTO como
//   TarjetasT4Salen de T5 en 924), Chispas (partículas locales cuando algo llega).
// VidrioCaja viene de compartidos (hoy re-exporta la de T5: misma tarjeta para que el empalme 923 -> 924 sea idéntico).
import React from "react";
import {Easing, OffthreadVideo, Sequence, interpolate, staticFile} from "remotion";
import {C, Glifo, INOUT, MONO, OUT, ss} from "../../comunes";
import {VidrioCaja} from "../compartidos/VidrioCaja";

const IN = Easing.in(Easing.cubic);
/** la SUAVE de comunes (Titulo.tsx; no se exporta y comunes no se toca): sale a 2x la velocidad media y asienta en 0 */
const SUAVE = Easing.bezier(0.5, 1, 0.89, 1);
const TURQ = "#3FB69B";
const VIOLETA = "#7857F5";
const cl = (a: number, b: number, x: number) => Math.min(1, Math.max(0, (x - a) / (b - a)));
const rnd = (i: number) => {
  const s = Math.sin(i * 12.9898 + 4.1) * 43758.5453;
  return s - Math.floor(s);
};

// ---------------------------------------------------------------- chispas (luz local cuando algo llega)
export const Chispas: React.FC<{x: number; t: number; cx: number; cy: number; n?: number; r0?: number; r1?: number; sem?: number; color?: string; dur?: number}> = ({
  x, t, cx, cy, n = 12, r0 = 20, r1 = 130, sem = 1, color = "#EDE6FF", dur = 14,
}) => {
  const d = x - t;
  if (d < 0 || d > dur) return null;
  const u = OUT(d / dur);
  return (
    <>
      {Array.from({length: n}, (_, i) => {
        const a = (i / n) * Math.PI * 2 + rnd(i + sem * 7) * 0.6;
        const r = r0 + (r1 - r0) * u * (0.55 + 0.45 * rnd(i * 3 + sem));
        const tam = (2 + 3 * rnd(i + sem * 11)) * (1 - 0.6 * u);
        return (
          <div key={i} style={{position: "absolute", left: cx + Math.cos(a) * r * 1.25 - tam, top: cy + Math.sin(a) * r * 0.8 - tam, width: tam * 2, height: tam * 2, borderRadius: "50%", background: color, opacity: (1 - d / dur) * 0.95, boxShadow: `0 0 ${6 + tam * 2}px ${color}`}} />
        );
      })}
    </>
  );
};

// ---------------------------------------------------------------- E17: tarjetas con anuncios reales (detrás de Persona)
// En coordenadas del plano abierto: la cámara (escala 1,1075 alrededor de 540, 1920 = pantalla completa) las lleva.
// Vuelta 2: más grandes (262x466) y con luz propia (halo detrás, borde encendido, pantalla más clara).
// Medido en render (con el giro y el borde): en pantalla completa x ~69-354 / 723-1009, y 340-867; tras el alejamiento
// x 120-382 / 698-960, y 512-978: debajo de la caja y de "DÓLARES AL MES" (terminan en y ~488), al costado de la cabeza.
export const TARJ17 = {y: 512, w: 262, h: 466, izq: 120, der: 698};
export const Tarjetas17: React.FC<{x: number; entra: number[]; sale: number}> = ({x, entra, sale}) => {
  const vs = interpolate(x, [sale, sale + 4], [0, 1], {...C, easing: IN});
  if (x < entra[0] || vs >= 1) return null;
  const una = (lado: -1 | 1, t0: number, src: string, trim: number) => {
    // vuelta 10 (crítica v9, arreglo 3): entra VOLANDO, medido contra Tiago T05 26,33 y T03 24,42 / 24,72 (30 cps): la
    // tarjeta aparece ya casi entera, inclinada hacia la cara 12-20° y al ~80 % de su tamaño, sube 70-95 px (de costado
    // solo 20-60 px: los ±320 px de la crítica no se sostienen) y asienta en 4-5 cuadros de 30 con un resto de giro de
    // 2-3°. Acá: 5 cuadros de 24 con SUAVE (la de comunes/Titulo): sube 110 px y viene 70 px desde afuera, rotateZ
    // ∓18° -> ∓2,5° (la de la izquierda, horaria: se inclina hacia la cara), rotateY ±35° -> ±10°, desenfoque 8 -> 0,
    // escala 0,80 -> 1 con una pasada a ~1,035 en +4,5 que asienta en +8 (curva coseno: sin frenar en seco) y sigue en
    // la flotación de siempre. Opacidad en 2,5 cuadros, siempre con movimiento. Antes (vuelta 5): `Piezas.tsx.antes-vuelta10`.
    const ul = cl(t0, t0 + 5, x);
    if (ul <= 0) return null;
    const u = SUAVE(ul);
    const op = ss(cl(t0, t0 + 2.5, x));
    const pasada = 0.035 * (1 - Math.cos(2 * Math.PI * cl(t0 + 1, t0 + 8, x))) / 2;
    const d = x - t0;
    const flota = -9 * Math.sin(d / 18 + (lado > 0 ? 1.4 : 0));
    const ryD = 2.2 * Math.sin(d / 22 + (lado > 0 ? 0.8 : 2.1));
    const x0 = lado < 0 ? TARJ17.izq : TARJ17.der;
    const dx = lado * 70 * (1 - u);
    // destello al entrar + latido lento; 2 pasadas de brillo (entrada y "poder", ~0,7 s después)
    const enciende = 1 - cl(t0, t0 + 12, x);
    const late = 0.5 + 0.5 * Math.sin(d / 9 + (lado > 0 ? 1.7 : 0));
    const pasa = (a: number) => (x >= a && x <= a + 10 ? (x - a) / 10 : -1);
    const br = [pasa(t0 + 2), pasa(t0 + 19 + (lado > 0 ? 2 : 0))].find((v) => v >= 0) ?? -1;
    const ty = 110 * (1 - u) + flota - 26 * vs;
    return (
      <React.Fragment key={src}>
        {/* luz local detrás de la tarjeta (halo violeta-lila que la despega del cuarto) */}
        <div style={{position: "absolute", left: x0 - TARJ17.w * 0.4 + dx, top: TARJ17.y - TARJ17.h * 0.22 + ty, width: TARJ17.w * 1.8, height: TARJ17.h * 1.44, borderRadius: "50%",
          background: `radial-gradient(ellipse at 50% 50%, rgba(168,132,255,${0.5 + 0.35 * enciende + 0.08 * late}), rgba(120,87,245,${0.22 + 0.1 * enciende}) 38%, rgba(120,87,245,0) 66%)`,
          opacity: op * u * (1 - vs)}} />
        <VidrioCaja x={x0} y={TARJ17.y} w={TARJ17.w} h={TARJ17.h}
          ry={-lado * (10 + 25 * (1 - u)) + ryD} rz={-lado * (2.5 + 15.5 * (1 - u))} tx={dx} ty={ty}
          escala={(0.8 + 0.2 * u + pasada) * (1 - 0.08 * vs)} op={op * (1 - vs)} blur={8 * (1 - u) + 12 * vs} brillo={br} luz={0.55 + 0.45 * enciende + 0.1 * late} radio={24}>
          <div style={{position: "absolute", inset: 8, borderRadius: 17, overflow: "hidden", background: "#0b0718", boxShadow: "0 0 0 1px rgba(214,200,255,0.35)"}}>
            <OffthreadVideo src={staticFile(src)} trimBefore={trim} muted style={{width: "100%", height: "100%", objectFit: "cover", transform: "scale(1.28)", transformOrigin: "50% 42%", filter: "brightness(1.5) contrast(1.08) saturate(1.15)"}} />
            {/* pantalla encendida: luz de arriba y borde interior claro */}
            <div style={{position: "absolute", inset: 0, background: "linear-gradient(180deg, rgba(220,205,255,0.16) 0%, rgba(220,205,255,0) 34%, rgba(120,87,245,0) 70%, rgba(120,87,245,0.18) 100%)", mixBlendMode: "screen"}} />
          </div>
          {/* borde violeta encendido (2 px) */}
          <div style={{position: "absolute", inset: 0, borderRadius: 24, border: "2px solid rgba(176,148,255,0.95)", boxShadow: `inset 0 0 18px rgba(150,115,255,${0.35 + 0.3 * enciende}), 0 0 ${14 + 20 * enciende}px rgba(150,115,255,0.7)`}} />
        </VidrioCaja>
      </React.Fragment>
    );
  };
  // 04 desde su cuadro 6 (sin números hasta el 96) y 10 desde el 174 (sin números del 168 al 290)
  return (
    <>
      {una(-1, entra[0], "trabajo/04.mp4", 4)}
      {una(1, entra[1], "trabajo/10.mp4", 172)}
    </>
  );
};

// ---------------------------------------------------------------- texto tipeado (mono, no se corre al escribir)
const Tipeado: React.FC<{texto: string; n: number; cursor: boolean}> = ({texto, n, cursor}) => {
  const k = Math.max(0, Math.min(texto.length, Math.floor(n)));
  return (
    <span style={{whiteSpace: "pre"}}>
      {texto.slice(0, k)}
      <span style={{display: "inline-block", width: 0, position: "relative"}}>
        {cursor ? <span style={{position: "absolute", left: 2, top: "-0.82em", width: "0.09em", height: "0.95em", background: "#E6DCFF", boxShadow: "0 0 8px #B79FFF"}} /> : null}
      </span>
      <span style={{opacity: 0}}>{texto.slice(k)}</span>
    </span>
  );
};

// ---------------------------------------------------------------- E17-E18: caja violeta que cuenta
export type TiemposCaja = {rotulo: number; caja: number; mil: number; dolares: number; borra: number; rotulo2: number; gira: number; diez: number; sale: number};
const CAJA = {top: 304, alto: 140};
export const CajaCuenta: React.FC<{x: number; t: TiemposCaja}> = ({x, t}) => {
  if (x < t.rotulo) return null;
  // vuelta 5: sale hacia arriba en 5 cuadros arrancando en movimiento (110 px, escala 1 -> 1,06, desenfoque 0 -> 14) y se
  // apaga en la 2.ª mitad: le deja el lugar al logo, que entra en 845 en la misma zona
  const us = cl(t.sale, t.sale + 5, x);
  if (us >= 1) return null;
  const vs = 0.35 * us + 0.65 * us * us;
  const salida: React.CSSProperties = {opacity: 1 - ss(cl(0.3, 1, us)), filter: us > 0.01 ? `blur(${14 * us}px)` : undefined, transform: `translateY(${-110 * vs}px) scale(${1 + 0.06 * vs})`, transformOrigin: "540px 380px"};

  // rótulo: "MÁS DE" sube en su máscara; en rotulo2 se borra y se tipea "LO HEMOS HECHO CON"
  const ur = interpolate(x, [t.rotulo, t.rotulo + 4], [0, 1], {...C, easing: OUT});
  let rotulo: React.ReactNode;
  if (x < t.rotulo2) rotulo = <span style={{display: "inline-block", transform: `translateY(${34 * (1 - ur)}px)`}}>MÁS DE</span>;
  else {
    const borra = 6 - (x - t.rotulo2) * 3;
    rotulo = borra > 0 ? <Tipeado texto="MÁS DE" n={borra} cursor /> : <Tipeado texto="LO HEMOS HECHO CON" n={(x - t.rotulo2 - 2) * 2} cursor={x < t.rotulo2 + 16 && Math.floor(x / 3) % 2 === 0} />;
  }

  // caja: sube en su máscara (4 cuadros), asienta 1,06 -> 1 (8), destello del halo
  const uc = interpolate(x, [t.caja, t.caja + 4], [0, 1], {...C, easing: OUT});
  const asienta = 1 + 0.06 * (1 - interpolate(x, [t.caja + 2, t.caja + 10], [0, 1], {...C, easing: OUT}));
  const flash = Math.max(1 - cl(t.caja, t.caja + 10, x), 0.8 * (1 - cl(t.mil, t.mil + 8, x)) * (x >= t.mil ? 1 : 0), (x >= t.diez ? 1 : 0) * (1 - cl(t.diez, t.diez + 10, x)));
  // giro rotateX en 8 cuadros con INOUT (vuelta 3, fluidez): 0 -> 180; a los 90 cambia la cara (de canto, no se ve)
  const ug = cl(t.gira, t.gira + 8, x);
  const th = 180 * INOUT(ug);
  const b = th >= 90;
  const rx = b ? th - 180 : th;
  // contenido
  const cuenta = Math.round(200 * OUT(cl(t.caja, t.caja + 13, x)));
  // MIL (vuelta 3): la caja se ensancha en 4 cuadros con curva suave, se pasa al 104 % y vuelve en 3; el texto MIL
  // entra 3 cuadros después en su máscara (5 cuadros, OUT)
  const wm = x < t.mil + 4 ? 1.092 * ss(cl(t.mil, t.mil + 4, x)) : 1.092 - 0.092 * INOUT(cl(t.mil + 4, t.mil + 7, x));
  const um = interpolate(x, [t.mil + 3, t.mil + 8], [0, 1], {...C, easing: OUT});
  // la cuenta 0 -> 10 arranca cuando la cara nueva ya mira (8 cuadros)
  const diez = Math.round(10 * OUT(cl(t.gira + 4, t.gira + 12, x)));
  const tam = b ? 100 : 116;
  const anchoA = 335 + 250 * wm;
  const ancho = anchoA + (860 - anchoA) * INOUT(ug);
  // brillo que cruza (entrada, MIL y +10)
  const pas = (a: number) => (x >= a && x <= a + 10 ? (x - a) / 10 : -1);
  const pb = [pas(t.caja + 3), pas(t.mil + 1), pas(t.diez)].find((v) => v >= 0) ?? -1;

  // línea de abajo: "DÓLARES AL MES" se tipea y se borra en `borra`
  const nd = x < t.borra ? (x - t.dolares) * 1.45 : 14 - (x - t.borra) * 4;
  const cursorD = x >= t.dolares - 1 && x < t.borra + 4 && (x < t.dolares + 11 || Math.floor(x / 3) % 2 === 0);

  return (
    <div style={{position: "absolute", inset: 0, ...salida}}>
      {/* rótulo mono */}
      <div style={{position: "absolute", left: 0, width: 1080, top: 268, height: 34, overflow: x < t.rotulo2 ? "hidden" : "visible", textAlign: "center", opacity: ur}}>
        <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 24, letterSpacing: "0.3em", color: "#E2D8FF", textShadow: "0 0 12px rgba(150,110,255,0.65), 0 2px 6px rgba(0,0,0,0.6)", lineHeight: "34px"}}>{rotulo}</div>
      </div>
      {/* luz local detrás de la caja */}
      {x >= t.caja ? (
        <div style={{position: "absolute", left: 540 - ancho * 0.75, width: ancho * 1.5, top: CAJA.top - 70, height: CAJA.alto + 140, background: `radial-gradient(ellipse at 50% 50%, rgba(120,87,245,${0.32 + 0.3 * flash}), rgba(120,87,245,0) 68%)`, opacity: uc}} />
      ) : null}
      {/* caja en su máscara */}
      {x >= t.caja ? (
        <div style={{position: "absolute", left: 0, width: 1080, top: CAJA.top - 80, height: CAJA.alto + 80, clipPath: uc < 1 ? "inset(-40px -40px 0px -40px)" : undefined, perspective: 900}}>
          <div style={{position: "absolute", left: 540 - ancho / 2, width: ancho, top: 80, height: CAJA.alto, transform: `translateY(${(CAJA.alto + 30) * (1 - uc)}px) rotateX(${rx}deg) scale(${asienta})`, transformOrigin: "50% 50%"}}>
            <div style={{
              position: "absolute", inset: 0, borderRadius: 20, overflow: "hidden",
              background: `linear-gradient(180deg, #8C6FFA 0%, ${VIOLETA} 46%, #6744E6 100%)`,
              border: "1.5px solid rgba(232,222,255,0.55)",
              boxShadow: `inset 0 2px 0 rgba(255,255,255,0.45), inset 0 -10px 22px rgba(46,16,140,0.45), 0 0 ${34 + 40 * flash}px rgba(120,87,245,${0.8 + 0.2 * flash}), 0 0 ${100 + 60 * flash}px rgba(120,87,245,0.42), 0 18px 34px rgba(0,0,0,0.45)`,
            }}>
              <div style={{position: "absolute", left: "4%", right: "4%", top: 3, height: CAJA.alto * 0.34, borderRadius: 16, background: "linear-gradient(180deg, rgba(255,255,255,0.26), rgba(255,255,255,0))"}} />
              {pb >= 0 ? <div style={{position: "absolute", top: -30, bottom: -30, width: ancho * 0.2, left: -ancho * 0.25 + pb * ancho * 1.35, transform: "skewX(-20deg)", background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.42), rgba(255,255,255,0))", mixBlendMode: "screen"}} /> : null}
              <div style={{position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Poppins", fontWeight: 700, fontSize: tam, color: "#FFFFFF", letterSpacing: "-0.01em", fontVariantNumeric: "tabular-nums", textShadow: "0 2px 0 rgba(50,20,150,0.45), 0 0 18px rgba(255,255,255,0.3)", whiteSpace: "nowrap", marginTop: tam * 0.07}}>
                {b ? (
                  <>
                    <span>+{diez}</span>
                    <span style={{marginLeft: "0.26em"}}>NEGOCIOS</span>
                  </>
                ) : (
                  <>
                    <span>{cuenta}</span>
                    <span style={{display: "inline-block", overflow: "hidden", maxWidth: `${2.4 * Math.min(1, wm)}em`, height: "1.2em", verticalAlign: "top"}}>
                      <span style={{display: "inline-block", marginLeft: "0.26em", transform: `translateY(${90 * (1 - um)}%)`, opacity: Math.min(1, (x - t.mil - 3) / 3)}}>MIL</span>
                    </span>
                  </>
                )}
              </div>
            </div>
          </div>
        </div>
      ) : null}
      {/* DÓLARES AL MES */}
      {x >= t.dolares - 1 && nd > -1 ? (
        <div style={{position: "absolute", left: 0, width: 1080, top: CAJA.top + CAJA.alto + 10, textAlign: "center", fontFamily: MONO, fontWeight: 700, fontSize: 30, letterSpacing: "0.22em", color: "#E6DCFF", textShadow: "0 0 14px rgba(150,110,255,0.7), 0 2px 6px rgba(0,0,0,0.6)"}}>
          <Tipeado texto="DÓLARES AL MES" n={nd} cursor={cursorD} />
        </div>
      ) : null}
      <Chispas x={x} t={t.mil} cx={540 + 120} cy={CAJA.top + 64} n={10} r0={60} r1={200} sem={2} />
      <Chispas x={x} t={t.diez} cx={540} cy={CAJA.top + 64} n={16} r0={120} r1={360} sem={5} />
    </div>
  );
};

// ---------------------------------------------------------------- glifos de rubro (trazos 24x24, sin nombres)
const RUBRO: Record<string, React.ReactNode> = {
  carrito: [<circle key="a" cx="8" cy="21" r="1.3" />, <circle key="b" cx="19" cy="21" r="1.3" />, <path key="c" d="M2 2.5h2.4l2.7 12.4a2 2 0 0 0 2 1.6h9.6a2 2 0 0 0 1.9-1.6L22 7H5.2" />],
  cafe: [<path key="a" d="M17 8h1a4 4 0 1 1 0 8h-1" />, <path key="b" d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4Z" />, <path key="c" d="M7 2v2.5M11 2v2.5M15 2v2.5" />],
  pesa: [<path key="a" d="M6.5 6.5v11M17.5 6.5v11M3.5 9v6M20.5 9v6M6.5 12h11" />],
  tijera: [<circle key="a" cx="6" cy="6" r="3" />, <circle key="b" cx="6" cy="18" r="3" />, <path key="c" d="M20 4 8.1 15.9M14.5 14.5 20 20M8.1 8.1 12 12" />],
  casa: [<path key="a" d="M3 10.5 12 3l9 7.5" />, <path key="b" d="M5 9.2V21h14V9.2" />, <path key="c" d="M10 21v-6h4v6" />],
  birrete: [<path key="a" d="M22 9.5 12 4.5 2 9.5l10 5 10-5Z" />, <path key="b" d="M6 11.5v5c3.2 2.8 8.8 2.8 12 0v-5" />, <path key="c" d="M22 9.5v6" />],
  auto: [<path key="a" d="M3 16.5v-4l2.2-5.2A2 2 0 0 1 7 6h10a2 2 0 0 1 1.8 1.3L21 12.5v4H3Z" />, <circle key="b" cx="7" cy="17" r="2" />, <circle key="c" cx="17" cy="17" r="2" />, <path key="d" d="M3.5 12.5h17" />],
  salud: [<path key="a" d="M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7Z" />, <path key="b" d="M3.5 12H9l1.2-2.4 2.3 4.8 1.6-3.2 1.1.8H20.5" />],
  remera: [<path key="a" d="M20.4 3.5 16 2a4 4 0 0 1-8 0L3.6 3.5a2 2 0 0 0-1.3 2.2l.6 3.5a1 1 0 0 0 1 .8H6v10a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V10h2.1a1 1 0 0 0 1-.8l.6-3.5a2 2 0 0 0-1.3-2.2Z" />],
  cubiertos: [<path key="a" d="M3 2v7a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V2" />, <path key="b" d="M7 2v20" />, <path key="c" d="M21 15V2a5 5 0 0 0-5 5v6a2 2 0 0 0 2 2h3Zm0 0v7" />],
};
const GlifoRubro: React.FC<{nombre: string; lado: number}> = ({nombre, lado}) =>
  RUBRO[nombre] ? (
    <svg width={lado} height={lado} viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" style={{display: "block", filter: "drop-shadow(0 0 6px rgba(220,205,255,0.7))"}}>
      {RUBRO[nombre]}
    </svg>
  ) : (
    <div style={{filter: "drop-shadow(0 0 6px rgba(220,205,255,0.7))"}}><Glifo nombre={nombre} lado={lado} trazo={2} /></div>
  );

// ---------------------------------------------------------------- tilde turquesa con halo
const Tilde: React.FC<{x: number; en: number; lado?: number}> = ({x, en, lado = 28}) => {
  if (x < en) return <div style={{width: lado, height: lado, borderRadius: "50%", border: "1.5px solid rgba(214,200,255,0.42)"}} />;
  const u = interpolate(x, [en, en + 2], [0.4, 1.2], {...C, easing: OUT}) - interpolate(x, [en + 2, en + 5], [0, 0.2], C);
  const halo = interpolate(x, [en, en + 12], [1, 0.25], C);
  return (
    <div style={{width: lado, height: lado, borderRadius: "50%", background: `radial-gradient(circle at 40% 35%, #74E6C8, ${TURQ} 60%, #2A8C74)`, transform: `scale(${u})`, boxShadow: `0 0 ${8 + 20 * halo}px rgba(63,182,155,${0.5 + 0.5 * halo})`, display: "flex", alignItems: "center", justifyContent: "center"}}>
      <svg width={lado * 0.62} height={lado * 0.62} viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round">
        <path d="M5 12.5 L10 17 L19 7.5" strokeDasharray={24} strokeDashoffset={24 * (1 - interpolate(x, [en, en + 3], [0, 1], C))} />
      </svg>
    </div>
  );
};

// ---------------------------------------------------------------- baldosa de rubro (130x80, vidrio violeta)
export const BALD = {w: 130, h: 80, paso: 96, y0: 520, izq: 65, der: 885};
export const Baldosa: React.FC<{x: number; glifo: string; tilde: number; luz?: number; brillo?: number}> = ({x, glifo, tilde, luz = 0, brillo = -1}) => {
  const lt = x >= tilde ? 1 - cl(tilde, tilde + 10, x) : 0;
  return (
    <div style={{position: "absolute", inset: 0, borderRadius: 16, overflow: "hidden",
      background: "linear-gradient(160deg, rgba(126,94,242,0.94) 0%, rgba(66,40,160,0.95) 52%, rgba(34,20,94,0.97) 100%)",
      border: `1.5px solid rgba(${lt > 0 ? "170,240,220" : "216,200,255"},${0.62 + 0.38 * Math.max(luz, lt)})`,
      boxShadow: `inset 0 2px 0 rgba(255,255,255,0.38), inset 0 -10px 18px rgba(12,4,44,0.5), 0 0 ${18 + 30 * luz}px rgba(125,84,250,${0.5 + 0.4 * luz}), 0 0 ${26 * lt}px rgba(63,182,155,${0.7 * lt}), 0 14px 26px rgba(0,0,0,0.5)`}}>
      <div style={{position: "absolute", left: "5%", right: "5%", top: 2, height: 26, borderRadius: 12, background: "linear-gradient(180deg, rgba(255,255,255,0.2), rgba(255,255,255,0))"}} />
      {brillo >= 0 && brillo <= 1 ? <div style={{position: "absolute", top: -20, bottom: -20, width: 40, left: -50 + brillo * 220, transform: "skewX(-18deg)", background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.4), rgba(255,255,255,0))"}} /> : null}
      <div style={{position: "absolute", left: 20, top: 21}}><GlifoRubro nombre={glifo} lado={38} /></div>
      <div style={{position: "absolute", right: 16, top: 26}}><Tilde x={x} en={tilde} /></div>
    </div>
  );
};

const RUBROS = ["carrito", "cafe", "pesa", "tijera", "casa", "birrete", "auto", "salud", "remera", "cubiertos"];
export type TiemposBaldosas = {cae: number; tildes: number; golpe: number; sale: number};
/** 10 baldosas: i par a la izquierda, impar a la derecha, de arriba abajo; caen cada 2 cuadros, tilde cada 2 cuadros */
export const Baldosas: React.FC<{x: number; t: TiemposBaldosas}> = ({x, t}) => (
  <>
    {RUBROS.map((g, i) => {
      const col = i % 2;
      const fila = Math.floor(i / 2);
      const tc = t.cae + 2 * i;
      if (x < tc) return null;
      const u = interpolate(x, [tc, tc + 6], [0, 1], {...C, easing: OUT});
      const ap = 1 - 0.07 * Math.sin(Math.PI * cl(tc + 4, tc + 9, x)); // aplasta al caer
      const dim = 1 - 0.6 * ss(cl(t.golpe, t.golpe + 4, x));
      const baja = col === 1 ? BALD.paso * OUT(cl(t.golpe + fila, t.golpe + fila + 6, x)) : 0;
      // vuelta 5 (crítica 48, arreglo 5): barrido lateral de 5 cuadros en 837-842 (filas cada 1/4 de cuadro) que arranca
      // ya en movimiento (0,35·u + 0,65·u²), 620 px hacia su lado, desenfoque que crece con la velocidad; se apaga recién
      // en la 2.ª mitad (antes se leía como fundido)
      const us = cl(t.sale + 0.25 * fila, t.sale + 0.25 * fila + 5, x);
      if (us >= 1) return null;
      const v = 0.35 * us + 0.65 * us * us;
      const lado = col === 1 ? 1 : -1;
      return (
        <div key={g} style={{position: "absolute", left: col ? BALD.der : BALD.izq, top: BALD.y0 + fila * BALD.paso, width: BALD.w, height: BALD.h,
          transform: `translate(${lado * 620 * v}px, ${-330 * (1 - u) + baja}px) rotate(${lado * 8 * v - lado * 6 * (1 - u)}deg) scale(${1.02 - 0.02 * u}, ${ap})`, transformOrigin: "50% 100%",
          opacity: Math.min(1, u * 2) * dim * (1 - ss(cl(0.4, 1, us))), filter: u < 0.98 || us > 0 ? `blur(${7 * (1 - u) + 12 * us}px)` : undefined}}>
          {/* sombra de contacto */}
          <div style={{position: "absolute", left: 12, right: 12, top: BALD.h - 8, height: 22, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(8,2,24,0.7), rgba(8,2,24,0) 70%)", filter: "blur(4px)"}} />
          <Baldosa x={x} glifo={g} tilde={t.tildes + 2 * i} brillo={(x - tc - 4) / 8} />
        </div>
      );
    })}
  </>
);

// ---------------------------------------------------------------- E19: casillero punteado "TU NEGOCIO" + la baldosa del espectador
export const CASILLERO = {x: BALD.der, y: BALD.y0};
export const BaldosaTu: React.FC<{x: number; tilde: number}> = ({x, tilde}) => (
  <div style={{position: "relative", width: BALD.w, height: BALD.h}}>
    <Baldosa x={x} glifo="cohete" tilde={tilde} luz={0.75} />
  </div>
);
export const Casillero: React.FC<{x: number; entra: number; encaja: number; tilde: number; sale: number}> = ({x, entra, encaja, tilde, sale}) => {
  if (x < entra) return null;
  // vuelta 5: el mismo barrido que las baldosas (5 cuadros, arranca en movimiento, se apaga en la 2.ª mitad)
  const us = cl(sale, sale + 5, x);
  if (us >= 1) return null;
  const v = 0.35 * us + 0.65 * us * us;
  const u = interpolate(x, [entra, entra + 4], [0, 1], {...C, easing: OUT});
  const ur = interpolate(x, [entra + 2, entra + 6], [0, 1], {...C, easing: OUT});
  const late = 0.5 + 0.5 * Math.sin((x - entra) / 3.2);
  const ue = interpolate(x, [encaja, encaja + 3], [0, 1], {...C, easing: OUT});
  const flash = x >= encaja ? 1 - cl(encaja, encaja + 12, x) : 0;
  return (
    <div style={{position: "absolute", left: CASILLERO.x, top: CASILLERO.y, width: BALD.w, height: BALD.h, transform: `translateX(${620 * v}px)`, opacity: 1 - ss(cl(0.4, 1, us)), filter: us > 0 ? `blur(${12 * us}px)` : undefined}}>
      {/* rótulo */}
      <div style={{position: "absolute", left: -20, width: BALD.w + 40, top: -36, height: 26, overflow: "hidden", textAlign: "center"}}>
        <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 18, letterSpacing: "0.12em", color: "#E2D8FF", lineHeight: "26px", transform: `translateY(${26 * (1 - ur)}px)`, textShadow: "0 0 10px rgba(150,110,255,0.7), 0 2px 5px rgba(0,0,0,0.6)"}}>TU NEGOCIO</div>
      </div>
      {/* contorno punteado que anticipa */}
      {x < encaja + 4 ? (
        <svg width={BALD.w + 8} height={BALD.h + 8} style={{position: "absolute", left: -4, top: -4, overflow: "visible", opacity: u * (1 - ue), transform: `scale(${0.86 + 0.14 * u})`, filter: "drop-shadow(0 0 6px rgba(180,150,255,0.8))"}}>
          <rect x={4} y={4} width={BALD.w} height={BALD.h} rx={16} fill={`rgba(120,87,245,${0.1 + 0.08 * late})`} stroke="#CDB8FF" strokeWidth={2} strokeDasharray="9 7" strokeDashoffset={-x * 1.4} />
          <path d={`M${4 + BALD.w / 2 - 11} ${4 + BALD.h / 2} h22 M${4 + BALD.w / 2} ${4 + BALD.h / 2 - 11} v22`} stroke="#E2D8FF" strokeOpacity={0.45 + 0.4 * late} strokeWidth={2.4} strokeLinecap="round" />
        </svg>
      ) : null}
      {/* la baldosa del espectador encaja (3 cuadros) */}
      {x >= encaja ? (
        <div style={{position: "absolute", inset: 0, transform: `scale(${1.14 - 0.14 * ue}) translateY(${-6 * (1 - ue)}px)`, boxShadow: `0 0 ${60 * flash}px rgba(160,130,255,${0.9 * flash})`, borderRadius: 16}}>
          <BaldosaTu x={x} tilde={tilde} />
        </div>
      ) : null}
      <Chispas x={x} t={tilde} cx={BALD.w / 2} cy={BALD.h / 2} n={12} r0={50} r1={130} sem={9} />
    </div>
  );
};

// ---------------------------------------------------------------- E20: píldora "100 % DEDICADA" con anillo que se llena
export const PildoraAnillo: React.FC<{x: number; entra: number; llena: number; sale: number; y?: number; ancho?: number; alto?: number}> = ({x, entra, llena, sale, y = 518, ancho = 410, alto = 54}) => {
  if (x < entra) return null;
  const vs = interpolate(x, [sale, sale + 4], [0, 1], C);
  if (vs >= 1) return null;
  // entrada de 6 cuadros (vuelta 3, fluidez): sube en su máscara, escala 0,9 -> 1, opacidad en los 3 primeros
  const u = interpolate(x, [entra, entra + 6], [0, 1], {...C, easing: Easing.out(Easing.quad)});
  const asienta = 0.9 + 0.1 * u;
  const opIn = cl(entra, entra + 3, x);
  const p = ss(cl(entra + 1, llena, x));
  const lleno = x >= llena;
  const flash = lleno ? 1 - cl(llena, llena + 12, x) : 0;
  const R = 14;
  const L = 2 * Math.PI * R;
  const pas = x >= entra + 3 && x <= entra + 12 ? (x - entra - 3) / 9 : lleno && x <= llena + 9 ? (x - llena) / 9 : -1;
  const left = 540 - ancho / 2;
  return (
    <div style={{position: "absolute", left: left - 60, top: y - 50, width: ancho + 120, height: alto + 50, clipPath: u < 1 ? "inset(-40px -40px 0px -40px)" : undefined, opacity: opIn * (1 - vs), filter: vs > 0 ? `blur(${8 * vs}px)` : undefined}}>
      <div style={{position: "absolute", left: 60, top: 50, width: ancho, height: alto, transform: `translateY(${(alto + 16) * (1 - u)}px) scale(${asienta * (1 - 0.05 * vs)})`}}>
        <div style={{position: "absolute", left: ancho * 0.08, right: ancho * 0.08, top: alto * 0.7, height: alto * 0.6, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(10,2,30,0.7), rgba(10,2,30,0) 70%)", filter: "blur(6px)"}} />
        <div style={{
          position: "absolute", inset: 0, borderRadius: alto / 2, overflow: "hidden",
          background: "radial-gradient(ellipse 62% 90% at 50% 38%, #B79FFF 0%, #9A78FE 34%, #7D54FA 66%, #6638EC 100%)",
          border: "1.5px solid rgba(236,226,255,0.6)",
          boxShadow: `inset 0 2px 0 rgba(255,255,255,0.55), inset 0 -6px 14px rgba(40,8,120,0.45), 0 8px ${22 + 30 * flash}px rgba(125,84,250,${0.8 + 0.2 * flash}), 0 16px ${54 + 50 * flash}px rgba(125,84,250,0.4)`,
        }}>
          <div style={{position: "absolute", left: "6%", right: "6%", top: 3, height: alto * 0.38, borderRadius: alto, background: "linear-gradient(180deg, rgba(255,255,255,0.32), rgba(255,255,255,0))"}} />
          {pas >= 0 ? <div style={{position: "absolute", top: -20, bottom: -20, width: ancho * 0.22, left: -ancho * 0.3 + pas * ancho * 1.4, transform: "skewX(-20deg)", background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.45), rgba(255,255,255,0))", mixBlendMode: "screen"}} /> : null}
          <div style={{position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", gap: 12}}>
            <svg width={36} height={36} viewBox="0 0 36 36" style={{display: "block", filter: `drop-shadow(0 0 ${4 + 8 * flash}px rgba(255,255,255,${0.5 + 0.5 * flash}))`}}>
              <circle cx={18} cy={18} r={R} fill="rgba(40,14,120,0.35)" stroke="rgba(255,255,255,0.28)" strokeWidth={4} />
              <circle cx={18} cy={18} r={R} fill="none" stroke="#FFFFFF" strokeWidth={4} strokeLinecap="round" strokeDasharray={L} strokeDashoffset={L * (1 - p)} transform="rotate(-90 18 18)" />
              {lleno ? <path d="M11.5 18.5 L16 23 L24.5 13.5" fill="none" stroke="#FFFFFF" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={20} strokeDashoffset={20 * (1 - cl(llena, llena + 3, x))} /> : null}
            </svg>
            <span style={{fontFamily: "Poppins", fontWeight: 700, fontSize: 30, color: "#FFFFFF", whiteSpace: "nowrap", fontVariantNumeric: "tabular-nums", textShadow: "0 1px 0 rgba(60,20,150,0.5), 0 0 12px rgba(255,255,255,0.35)", marginTop: 2}}>
              <span style={{display: "inline-block", minWidth: "2.05em", textAlign: "right"}}>{Math.round(100 * p)}</span> % DEDICADA
            </span>
          </div>
        </div>
      </div>
      <Chispas x={x} t={llena} cx={60 + 40} cy={50 + alto / 2} n={10} r0={20} r1={110} sem={13} />
    </div>
  );
};

// ---------------------------------------------------------------- E20: tarjetas con anuncios 01 y 06 que suben
// Reposo = TarjetasT4Salen de T5 en 924 (x 65 / 775, y 560, 240x427, ry ±10, rx 4, radio 22, video desde su cuadro 150).
export const Tarjetas20: React.FC<{x: number; entra: number[]; inicio: number}> = ({x, entra, inicio}) => {
  const una = (lado: -1 | 1, t0: number, src: string) => {
    const u = interpolate(x, [t0, t0 + 6], [0, 1], {...C, easing: OUT});
    if (x < t0) return null;
    return (
      <VidrioCaja key={src} x={lado < 0 ? 65 : 775} y={560} w={240} h={427} ry={-lado * 10} ty={300 * (1 - u)} op={Math.min(1, u * 1.8)} blur={9 * (1 - u)} brillo={(x - t0 - 4) / 9} luz={0.6 * (1 - cl(t0 + 3, t0 + 14, x))} radio={22}>
        <div style={{position: "absolute", inset: 8, borderRadius: 16, overflow: "hidden", background: "#05030b"}}>
          {/* en 924 el video va en su cuadro 150, como en T5 */}
          <Sequence from={entra[0] - inicio} layout="none">
            <OffthreadVideo src={staticFile(src)} trimBefore={150 - (924 - entra[0])} muted style={{width: "100%", height: "100%", objectFit: "cover"}} />
          </Sequence>
        </div>
      </VidrioCaja>
    );
  };
  return (
    <>
      {una(-1, entra[0], "trabajo/01.mp4")}
      {una(1, entra[1], "trabajo/06.mp4")}
    </>
  );
};
