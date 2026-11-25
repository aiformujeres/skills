// T5 · cuadros globales 924-1234 (E21-E26 del guion visual v2). Reloj global: g = useCurrentFrame() + INICIO.
// El último cuadro real es el 1204; 1205-1234 repiten el 1204 quieto bajo la placa (crudo = min(x, 1204)).
// Vuelta 9 (crítica 48 v8, arreglo 2): todo el cierre va 12 cuadros más tarde (marcas en T5.tramo.json): la placa entra
//     en 1194, el logo viaja 1195-1203 y aterriza con el boom en 1203, cuando ya terminó "viendo" (50,05 s = f1201,2);
//     lema 1203, rótulo y flecha 1211. El tramo dura hasta 1234: 32 cuadros (1,33 s) de placa viva después del boom
//     (deriva de la placa, pulso del halo, salto de la flecha y brillo del logo siguen hasta el último cuadro).
// E21-E22 (924-1019) plano abierto: salen las tarjetas de T4 y el logo; píldora "HAZ CLIC ACÁ ABAJO"; agenda de vidrio
//     a la derecha y el cursor TÚ que reserva el turno; título "ASESORÍA / 100 % / GRATUITA" detrás del pelo con golpe.
// E23 (1020-1064) pantalla completa (entra con zoom 1,04 -> 1): dos videollamadas TÚ / AGENCIA y la línea que las une
//     por arriba y DETRÁS de la cabeza; conectan en "juntos".
// E24 (1065-1130) empuje lento hacia la derecha: tarjeta "PLAN PARA tus campañas" con anuncio real y 3 filas tildadas.
// E25-E26 (1127-1234) alejamiento de 8 cuadros al plano abierto (1127-1135) que tapa el corte de 1131; el logo vuelve
//     arriba de la cabeza en 1131 (giro -20° -> 0, desenfoque 8 -> 0), brillo en "saber" (1149), píldora y placa final, a
//     la que el logo viaja desde arriba de la cabeza (1195-1203; antes de la vuelta 9, 1183-1191).
// Vuelta 5 (crítica 48, arreglos 3, 4, 10 y 11): título E22 en 2 líneas con rótulo ASESORÍA de 24 px y máscara de abajo
//     hacia arriba; deriva previa al golpe de 1020 y llamadas desde 1019; 1131 sin salto; logo que viaja a la placa.
// Vuelta 3 (fluidez): el logo de T4 sale en 965-971 subiendo con desenfoque (arriba de la cabeza 1,7 s en T5, como Tiago
//     1,3-2 s); salidas de 6 cuadros; píldoras con subida; deriva de cámara también en pantalla completa; placa propia.
// Tiempos y efectos: T5.tramo.json (fuente única para Studio y scripts/v2_mezcla_tramo.py).
import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import {C, DERIVA, Desenfoque, INOUT, Look, MONO, OUT, PUNTO_DERIVA, PlanoAbierto, SN, SonidoTramo, Subtitulos, Tramo, derivaCamara, ss} from "../../comunes";
import {Easing, interpolate} from "remotion";
const IN = Easing.in(Easing.cubic);
import {Cursor} from "../compartidos/Cursor";
import {LOGO_POS, LogoAgencia} from "../compartidos/LogoAgencia";
import {Pildora} from "../compartidos/Pildora";
import {LOGO_PLACA, PlacaT5} from "./Placa";
import TRAMO_JSON from "./T5.tramo.json";
import {LLAMADA, LineaLlamada, Llamadas, LuzLocal, PLAN, Plan, PlanoCompletoDetras, PUNTA_TURNO, RESERVA, Reserva, TarjetasT4Salen} from "./Piezas";

const TRAMO = TRAMO_JSON as Tramo;
export const INICIO = TRAMO.f0;
export const DUR = TRAMO.dur;
const T = TRAMO_JSON.t;
const FONDO = "v2/fondo_924_1204.jpg";
const OJO = {x: 540, y: 840};

const cl = (a: number, b: number, g: number) => Math.min(1, Math.max(0, (g - a) / (b - a)));

const OUTQ = Easing.out(Easing.quad);

// empujes de cámara (los usa también el logo, que va fuera del desenfoque y tiene que seguir la capa `detras`)
// Vuelta 5: empujón del título +4 % en 7 cuadros out-quad (máx. 1,06 %/cuadro) que termina en la deriva; y antes del golpe
// de 1020 la cámara ya va hacia adentro: +1,5 %/s extra desde 1012 (arranca suave en 1008), sobre la deriva de comunes.
const VEL = 0.015 / 24;
const previa = (x: number) => (x <= 1008 ? 0 : x < 1012 ? (VEL * (x - 1008) ** 2) / 8 : VEL * (2 + (x - 1012)));
const empujeA = (x: number) => 0.012 * ss(cl(INICIO, 970, x)) + 0.04 * OUTQ(cl(T.l1, T.l1 + 7, x)) + 0.015 * ss(cl(T.l1, T.l1 + 46, x)) + previa(x);
// E25: quieto durante el alejamiento (lo hace camaraE25) y después un empuje lento de 2 % hasta la placa
const empujeC = (x: number) => 0.02 * ss(cl(T.aleja + 8, T.placa, x));
const zoomE24 = (x: number) => 1 + 0.02 * ss(cl(T.plan, T.plan + 55, x));
const ORIGEN_E24 = {x: 560, y: 720};

// ---- alejamiento 1127-1135 (vuelta 5, arreglo 3). Mapas de pantalla p -> s·p + (x, y).
// Al empezar, la imagen está como en E24: pantalla completa (= plano abierto x SN/1,07 alrededor de 540, 1920) con su
// zoom de 1,02 y la deriva acumulada desde 1020 (~6,7 %, que comunes vuelve a 0 de golpe en 1131: acá se compensa).
// Al terminar, como E25 sin nada (deriva nueva desde 1131). En el medio: escala geométrica y los ojos en línea recta,
// curva curvaAleja (vuelta 7: velocidad triangular, pico en 1131). camaraE25 es lo que hay que sumarle
// al PlanoAbierto de E25 (y al logo) para verse así; desde 1135 vale la identidad.
type Af = {s: number; x: number; y: number};
const ID: Af = {s: 1, x: 0, y: 0};
const esc = (k: number, c: {x: number; y: number}): Af => ({s: k, x: c.x * (1 - k), y: c.y * (1 - k)});
const o = (a: Af, b: Af): Af => ({s: a.s * b.s, x: a.s * b.x + a.x, y: a.s * b.y + a.y});
const inv = (a: Af): Af => ({s: 1 / a.s, x: -a.x / a.s, y: -a.y / a.s});
const ESC_A = 1.07;
const TOP_A = Math.max(180, 1920 - 1620 * ESC_A);
const P_A = {x: 540 - 540 * ESC_A + PUNTO_DERIVA.x * ESC_A, y: TOP_A + PUNTO_DERIVA.y * ESC_A};
const K_C = SN / ESC_A;
const ALEJA = 8;
// Vuelta 7 (corte 1131): (1) la curva era 0,6·lineal + 0,4·INOUT y el destino B usaba derivaCamara(x), que comunes
// vuelve de 6,9 % a 0 de golpe en 1131 (VUELTAS_DERIVA [1131, 1131]): con u ~0,5 eso daba un escalón de -4,9 % de escala
// en un solo cuadro de 48 justo en el corte. Ahora se interpola hacia Bv, el mismo destino con la deriva NUEVA extendida
// hacia atrás (DERIVA·(x - 1131), continua), y solo al final se deshace la B real (lo que aplica PlanoAbierto). Desde 1135
// Bv = B. (2) Curva 0,22·lineal + 0,78·in-out cuadrática: velocidad triangular con el pico en 1131 (el corte cae en la
// velocidad máxima). ~18 % de escala en 8 cuadros: 0,95 / 1,85 / 2,75 / 3,65 / 3,65 / 2,75 / 1,85 / 0,95 % por cuadro,
// así la velocidad cambia <= 0,9 %/cuadro también al salir de la deriva (0,06) y al volver a ella. Con las puntas al
// 45 % del pico saltaría ~1,3 % (regla 4 de FLUIDEZ.md); la campana sin² al 30 % daba 1,2.
const LIN = 0.22;
const curvaAleja = (t: number) => LIN * t + (1 - LIN) * (t < 0.5 ? 2 * t * t : 1 - 2 * (1 - t) * (1 - t));
export const camaraE25 = (x: number): Af => {
  if (x >= T.aleja + ALEJA) return ID;
  const ul = Math.max(0, (x - T.aleja) / ALEJA);
  const u = curvaAleja(ul);
  const d0 = derivaCamara(T.aleja - 1) + DERIVA * (x - (T.aleja - 1));
  const A = o(esc(zoomE24(x), ORIGEN_E24), o(esc(K_C, {x: 540, y: 1920}), esc(1 + d0, P_A)));
  const Bv = o(esc(1 + empujeC(x), OJO), esc(1 + DERIVA * (x - T.golpe), P_A));
  const B = o(esc(1 + empujeC(x), OJO), esc(1 + derivaCamara(x), P_A));
  const s = Math.pow(A.s, 1 - u) * Math.pow(Bv.s, u);
  const qa = {x: A.s * P_A.x + A.x, y: A.s * P_A.y + A.y};
  const qb = {x: Bv.s * P_A.x + Bv.x, y: Bv.s * P_A.y + Bv.y};
  const M: Af = {s, x: qa.x + (qb.x - qa.x) * u - s * P_A.x, y: qa.y + (qb.y - qa.y) * u - s * P_A.y};
  return o(M, inv(B));
};
const cssAf = (a: Af): React.CSSProperties => ({position: "absolute", inset: 0, transform: `translate(${a.x}px, ${a.y}px) scale(${a.s})`, transformOrigin: "0px 0px"});

/** reloj para LogoAgencia durante su entrada (su curva es OUT, expo: el giro se veía en 1-2 cuadros): con este reloj el
 *  avance sigue out-quad, 1 - (1 - u)², en `dur` cuadros. Fuera de la entrada, el reloj real. (Copia de T4.) */
const relojEntrada = (g: number, entra: number, dur: number) => {
  if (g <= entra || g >= entra + dur) return g;
  const u = (g - entra) / dur;
  const e = 1 - (1 - u) * (1 - u);
  let lo = 0;
  let hi = 1;
  for (let i = 0; i < 24; i++) {
    const m = (lo + hi) / 2;
    if (OUT(m) < e) lo = m;
    else hi = m;
  }
  return entra + (dur * (lo + hi)) / 2;
};

// luz local y partículas: van en la capa `detras` (detrás de Persona, nunca sobre la piel), con el zoom de esa capa
// deshecho para que queden pegadas a la tarjeta, que va delante sin zoom
const Deshacer: React.FC<{k: number; o: {x: number; y: number}; children: React.ReactNode}> = ({k, o, children}) => (
  <div style={{position: "absolute", inset: 0, transform: `scale(${1 / k})`, transformOrigin: `${o.x}px ${o.y}px`}}>{children}</div>
);
const RW = RESERVA.w * RESERVA.escala, RH = RESERVA.h * RESERVA.escala;
const LW = LLAMADA.w * LLAMADA.escala, LH = LLAMADA.h * LLAMADA.escala;

// ---- título E22 (vuelta 5, arreglo 4): rótulo mono ASESORÍA 24 px (972) + "100 %" (975) / "GRATUITA" (986, en su palabra)
// apilados, 120 px, interlineado casi cero, detrás del pelo. Cada línea entra en 5 cuadros out-quad con máscara de abajo
// hacia arriba, subida de 40 px y desenfoque vertical 12 -> 0 (filtro SVG solo en y); todo asienta 1,05 -> 1 en 8 desde la
// línea 1; la cámara da el empujón (empujeA). Sale en 998 con desenfoque 0 -> 14, sube 16 px y crece 5 % (la 2.ª, 1 después).
// Degradés y brillo como Titulo2 de compartidos (que entra con la curva expo y desenfoque parejo: por eso uno propio).
// vuelta 10: medido en Tiago (control/v2_ensamble/vuelta10_titulos/): sus títulos de 2 líneas ocupan 45-57 % del ancho
// (T05 1,5 POSTAR/UM VÍDEO 45/57 %, T03 3,0 EDIÇÃO/INCRÍVEL 48/53 %, mayúscula 78-80 px); el 92 % de T06 1,1 es 20 MINUTOS,
// un renglón solo. GRATUITA ya está en 55 % (mayúscula 87 px): no crece. Lo que faltaba: en T05 la base de la línea 2 pasa
// detrás del pelo (~20 % de la mayúscula); acá quedaba 40 px arriba. Baja 30 px (top 270 -> 300; con 328 el pelo tapaba media "AT") y la línea 2 se aclara abajo (#8164D7 -> ~#9179E2,
// Tiago #9F87E6).
const TIT = {top: 300, t: 120, rotulo: 28};
const DEG1 = "linear-gradient(180deg, #FFFFFF 0%, #FBF8FF 40%, #DCCFF7 78%, #C9B6F0 100%)";
const DEG2 = "linear-gradient(180deg, #B39BF6 0%, #9E83EC 42%, #957BE6 72%, #9077E0 100%)"; // vuelta 10: antes #AE95F4 -> #6B53BA
const BRILLO = "linear-gradient(100deg, rgba(255,255,255,0) 38%, rgba(255,255,255,0.92) 50%, rgba(255,255,255,0) 62%)";
const TituloE22: React.FC<{f: number}> = ({f}) => {
  if (f < T.rotulo) return null;
  const vs = interpolate(f, [T.tituloSale, T.tituloSale + 5], [0, 1], C);
  if (vs >= 1) return null;
  const t = TIT.t;
  const ur = interpolate(f, [T.rotulo, T.rotulo + 4], [0, 1], {...C, easing: OUTQ});
  const ua = interpolate(f, [T.l1, T.l1 + 8], [0, 1], {...C, easing: OUT});
  const escala = (f < T.l1 ? 1.05 : 1.05 - 0.05 * ua) * (1 + 0.05 * ss(vs));
  const salida = (d: number) => ss(interpolate(f, [T.tituloSale + d, T.tituloSale + d + 4], [0, 1], C));
  const linea = (texto: string, entra: number, li: number) => {
    const antes = f < entra;
    const u = antes ? 0 : interpolate(f, [entra, entra + 5], [0, 1], {...C, easing: OUTQ}); // máscara en 5 (crítica 48, arreglo 4)
    const v = salida(li);
    const sd = 12 * (1 - u);
    const id = `t22v${li}_${Math.round(f * 100)}`;
    const base: React.CSSProperties = {fontFamily: "Poppins", fontWeight: 700, fontSize: t, lineHeight: `${t}px`, letterSpacing: "-0.01em", whiteSpace: "nowrap", display: "inline-block", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent"};
    let pb = -1;
    if (li === 1) {
      const d = f - (entra + 3);
      const k = d >= 0 ? d % 44 : d;
      if (k >= 0 && k <= 8) pb = k / 8;
    }
    const halo = li === 0 ? "drop-shadow(0 5px 16px rgba(0,0,0,0.5)) drop-shadow(0 0 22px rgba(180,150,255,0.28))" : "drop-shadow(0 5px 16px rgba(0,0,0,0.45)) drop-shadow(0 0 26px rgba(145,113,229,0.62))";
    const filtros = [sd > 0.05 && !antes ? `url(#${id})` : "", v > 0 ? `blur(${v * 14}px)` : ""].filter(Boolean).join(" ");
    return (
      <div key={li} style={{position: "relative", height: t, marginTop: li === 1 ? -t * 0.2 : 0, padding: `0 ${t * 0.08}px`, clipPath: u < 1 ? `inset(${(1 - u) * 100}% -12% -30% -12%)` : undefined}}>
        {sd > 0.05 && !antes ? (
          <svg width={0} height={0} style={{position: "absolute"}}>
            <filter id={id} x="-5%" y="-60%" width="110%" height="220%">
              <feGaussianBlur stdDeviation={`0 ${sd}`} />
            </filter>
          </svg>
        ) : null}
        <div style={{transform: `translateY(${40 * (1 - u) - v * 16}px)`, filter: filtros || undefined, opacity: antes ? 0 : 1 - v}}>
          <div style={{position: "relative", filter: halo}}>
            <span style={{...base, backgroundImage: li === 0 ? DEG1 : DEG2}}>{texto}</span>
            {pb >= 0 ? <span style={{...base, position: "absolute", left: 0, top: 0, backgroundImage: BRILLO, backgroundSize: "300% 100%", backgroundPosition: `${100 - pb * 100}% 0`, backgroundRepeat: "no-repeat", mixBlendMode: "screen"}}>{texto}</span> : null}
          </div>
        </div>
      </div>
    );
  };
  return (
    <div style={{position: "absolute", left: 0, top: TIT.top, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", transform: `scale(${escala})`, transformOrigin: `540px ${TIT.rotulo + t}px`}}>
      <div style={{height: TIT.rotulo, lineHeight: `${TIT.rotulo}px`, fontFamily: MONO, fontWeight: 500, fontSize: 24, letterSpacing: "0.3em", paddingLeft: "0.3em", color: "rgba(232,224,252,0.92)", whiteSpace: "nowrap", textShadow: "0 2px 10px rgba(0,0,0,0.7)", opacity: ur * (1 - vs), transform: `translateY(${(1 - ur) * 12 - vs * 12}px)`, filter: `blur(${(1 - ur) * 4 + vs * 10}px)`}}>
        ASESORÍA
      </div>
      {linea("100 %", T.l1, 0)}
      {linea("GRATUITA", T.l2, 1)}
    </div>
  );
};

// E21-E22 (título de 2 líneas detrás del pelo: TituloE22)
const E21: React.FC<{x: number; c: number}> = ({x, c}) => (
  <PlanoAbierto f={c} f0={0} fondo={FONDO} empuje={empujeA(x)} ojo={OJO}
    detras={
      <>
        <Deshacer k={1 + 0.6 * empujeA(x)} o={OJO}>
          <LuzLocal x={x} cx={RESERVA.x + RESERVA.w / 2} cy={RESERVA.y + RESERVA.h / 2} w={RW} h={RH} entra={T.reserva} sale={T.reservaSale} afuera={1} semilla={3} n={36} pulsos={[T.clic]} />
        </Deshacer>
        <TituloE22 f={x} />
      </>
    }
    delante={
      <>
        <TarjetasT4Salen x={x} t0={T.tarjSale} />
        <Reserva x={x} entra={T.reserva} clic={T.clic} sale={T.reservaSale} />
        <Cursor f={x} entra={950} sale={971}
          paradas={[{t: 950, x: 1060, y: 1060}, {t: 956, x: PUNTA_TURNO.x, y: PUNTA_TURNO.y, viaje: 6}, {t: 968, x: 860, y: 1010, viaje: 8}]}
          etiquetas={[{desde: 0, texto: "TÚ", tono: "violeta"}]} clics={[T.clic]} />
      </>
    } />
);

// E23-E24: pantalla completa; la línea va detrás de Persona, las tarjetas delante
const E23: React.FC<{x: number; c: number}> = ({x, c}) => {
  const e24 = x >= T.plan;
  const zoom = e24 ? zoomE24(x) : 1 + 0.04 * (1 - OUT(cl(T.pc, T.pc + 8, x)));
  const origen = e24 ? ORIGEN_E24 : {x: 540, y: 760};
  const cyL = LLAMADA.y + LLAMADA.h / 2;
  return (
    <PlanoCompletoDetras f={c} f0={0} zoom={zoom} origen={origen} luces={0}
      detras={
        <>
          <Deshacer k={zoom} o={origen}>
            <LuzLocal x={x} cx={LLAMADA.izq + LLAMADA.w / 2} cy={cyL} w={LW} h={LH} entra={T.llamadas[0]} sale={T.llamadasSale - 2} afuera={-1} semilla={5} n={26} pulsos={[T.conecta]} />
            <LuzLocal x={x} cx={LLAMADA.der + LLAMADA.w / 2} cy={cyL} w={LW} h={LH} entra={T.llamadas[1]} sale={T.llamadasSale} afuera={1} semilla={9} n={26} pulsos={[T.conecta]} />
            <LuzLocal x={x} cx={PLAN.x + PLAN.w / 2} cy={PLAN.y + PLAN.h / 2} w={PLAN.w} h={PLAN.h} entra={T.plan} sale={T.planSale} afuera={-1} semilla={11} n={38} pulsos={T.filas} />
          </Deshacer>
          <LineaLlamada x={x} dibuja={T.linea} conecta={T.conecta} sale={T.llamadasSale} />
        </>
      }
      delante={
        <>
          <Llamadas x={x} entra={[T.llamadas[0], T.llamadas[1]]} conecta={T.conecta} sale={T.llamadasSale} />
          <Plan x={x} entra={T.plan} filas={T.filas} sale={T.planSale} inicio={INICIO} />
        </>
      } />
  );
};

// E25-E26: el plano abierto con la cámara del alejamiento; la tarjeta del plan termina de salir encima (sin zoom, como en E23)
const E25: React.FC<{x: number; c: number}> = ({x, c}) => (
  <AbsoluteFill>
    <div style={cssAf(camaraE25(x))}>
      <PlanoAbierto f={c} f0={0} fondo={FONDO} empuje={empujeC(x)} ojo={OJO} />
    </div>
    <Plan x={x} entra={T.plan} filas={T.filas} sale={T.planSale} inicio={INICIO} />
  </AbsoluteFill>
);

const Escena: React.FC<{x: number}> = ({x}) => {
  const c = Math.min(x, T.ultimoCuadro);
  const r = Math.round(x);
  if (r < T.pc) return <E21 x={x} c={c} />;
  if (r < T.aleja) return <E23 x={x} c={c} />;
  return <E25 x={x} c={c} />;
};

// vuelta 7: [1121, 1137] -> [1121, 1128] (barrido de la tarjeta del plan) + [1129.5, 1132.5] (el alejamiento pasa de
// 40 px/cuadro solo ahí: pico 52 px en 1131)
const RAPIDO: [number, number][] = [[923, 930], [948, 956], [972, 991], [998, 1005], [1018, 1028], [1064, 1071], [1121, 1128], [1129.5, 1132.5]];

// logo arriba de la cabeza: escala con la capa `detras` (1 + 0,6 × empuje alrededor de los ojos). En 924 está igual que
// en T4 (540, 372, 580, escala 1). Sale en 6 cuadros desde logo1Sale: sube 220 px acelerando (arranca al ~45 % de la
// velocidad pico), se achica 12 %, desenfoque 0 -> 10 (pasa de 40 px/cuadro) y fundido.
const kLogo = (g: number) => 1 + 0.6 * empujeA(g);
const SALE_LOGO = 6;
const LogoSale: React.FC<{g: number}> = ({g}) => {
  const t = Math.min(1, Math.max(0, (g - T.logo1Sale) / SALE_LOGO));
  const p = 0.62 * t + 0.38 * t * t;
  return (
    <div style={{position: "absolute", inset: 0, transform: `translateY(${-220 * p}px) scale(${1 - 0.12 * p})`, transformOrigin: `${LOGO_POS.x}px ${LOGO_POS.y}px`, opacity: 1 - Math.pow(p, 1.4), filter: p > 0.01 ? `blur(${10 * p}px)` : undefined}}>
      <LogoAgencia f={g} entra={T.logo1} brillo={T.brillo1} escala={kLogo(g)} origen={OJO} />
    </div>
  );
};

// ---- logo de cierre (vuelta 5, arreglos 3 y 10): vuelve arriba de la cabeza en 1131, a mitad del alejamiento (sigue a
// camaraE25 y a la capa `detras`, 1 + 0,6 × empujeC), con giro rotateY -20° -> 0, desenfoque 8 -> 0 y escala 0,92 -> 1 en
// 5 cuadros (out-quad con relojEntrada) y opacidad en 3; brillo en "saber" (1149). En viaja-viaja+8 viaja al centro de la placa
// (y ~366 -> 790, ancho ~587 -> 700, curva 0,6·lineal + 0,4·INOUT) con desenfoque de movimiento 0 -> 6 -> 0. Va fuera del
// desenfoque de la placa; la placa no dibuja el suyo. Desde viaja+7, el brillo lento de la placa (16 cuadros cada 30).
const ENTRA2 = 5;
// vuelta 10: el viaje arranca con la placa (1194) y dura 7,5: aterriza en 1201,5, quieto desde c48 2404, el cuadro en que
// el boom de 1203 ya suena fuerte (el mezclador pone su pico en 1203; el ataque arranca en c48 2403). Antes 1195-1203: c48 2407.
// El boom sigue atado a viaja + 8 en T5.tramo.json (no se movió).
const VIAJE = 7.5;
const V0 = T.placa;
const kT25 = (g: number) => 1 + 0.6 * empujeC(g);
const LogoCierre: React.FC<{g: number}> = ({g}) => {
  if (g < T.logo2) return null;
  const br = g >= T.viaja + 7 ? {brillo: T.viaja + 7, brilloDur: 16, brilloCada: 30} : {brillo: T.brillo2};
  const reloj = relojEntrada(g, T.logo2, ENTRA2);
  if (g < V0) {
    const ue = interpolate(g, [T.logo2, T.logo2 + ENTRA2], [0, 1], {...C, easing: OUTQ});
    return (
      <div style={cssAf(camaraE25(g))}>
        <div style={{position: "absolute", inset: 0, opacity: cl(T.logo2, T.logo2 + 3, g), transform: `scale(${0.92 + 0.08 * ue})`, transformOrigin: `${LOGO_POS.x}px ${LOGO_POS.y}px`}}>
          <LogoAgencia f={reloj} entra={T.logo2} durEntra={ENTRA2} giroDesde={-20} {...br} escala={kT25(g)} origen={OJO} />
        </div>
      </div>
    );
  }
  const k0 = kT25(V0);
  const y0 = OJO.y - (OJO.y - LOGO_POS.y) * k0;
  const a0 = LOGO_POS.ancho * k0;
  const ul = Math.min(1, (g - V0) / VIAJE);
  const u = 0.6 * ul + 0.4 * INOUT(ul);
  const blur = 6 * Math.sin(Math.PI * ul);
  return (
    <div style={{position: "absolute", inset: 0, filter: blur > 0.05 ? `blur(${blur}px)` : undefined}}>
      <LogoAgencia f={reloj} entra={T.logo2} durEntra={ENTRA2} giroDesde={-20} {...br} x={LOGO_PLACA.x} y={y0 + (LOGO_PLACA.y - y0) * u} ancho={a0 + (LOGO_PLACA.ancho - a0) * u} />
    </div>
  );
};

/** Pildora de compartidos (entra en 2) con movimiento propio: sube 40 px y escala 0,94 -> 1 en 6 cuadros; sale en 6
 *  bajando 30 px con desenfoque */
const PildoraT5: React.FC<{g: number; entra: number; sale?: number}> = ({g, entra, sale}) => {
  if (g < entra || (sale !== undefined && g >= sale + 6)) return null;
  const v = interpolate(g, [entra, entra + 6], [0, 1], {...C, easing: OUT});
  const s = sale === undefined ? 0 : interpolate(g, [sale, sale + 6], [0, 1], {...C, easing: IN});
  return (
    <div style={{position: "absolute", inset: 0, transform: `translateY(${(1 - v) * 40 + s * 30}px) scale(${0.94 + 0.06 * v})`, transformOrigin: "540px 1194px", opacity: Math.min(1, (g - entra + 1) / 3) * (1 - s), filter: s > 0 ? `blur(${6 * s}px)` : undefined}}>
      <Pildora f={g} entra={entra} />
    </div>
  );
};

// ---- vuelta 6 (arreglo 8): la placa ya no queda quieta. Desde el aterrizaje del logo (viaja + 8 = 1203), deriva de
// +1,5 %/s en la placa entera (fondo, lema, rótulo y logo) alrededor del centro del logo, sin frenar hasta el último cuadro;
// arranca suave en 2 cuadros (a 1204 ya va a ~media velocidad). El pulso del halo lo hace Placa.tsx (halo={...}).
const ATERRIZA = V0 + VIAJE;
const derivaPlaca = (g: number) => (g <= ATERRIZA ? 0 : g < ATERRIZA + 2 ? (VEL * (g - ATERRIZA) ** 2) / 4 : VEL * (1 + (g - ATERRIZA - 2)));

export const T5: React.FC = () => {
  const g = useCurrentFrame() + INICIO;
  // subtítulo apagado cuando otra cosa dice lo mismo (rampas de 4): píldora 1, título "asesoría 100 % gratuita", título
  // píldora 2 + placa (vuelta 5: "si quieres saber" ya no es título, lo dice el subtítulo)
  const subOp = g < 960 ? cl(949, 953, g) : g < 1040 ? Math.max(1 - cl(T.rotulo - 4, T.rotulo, g), cl(T.tituloSale + 3, T.tituloSale + 7, g)) : 1 - cl(T.pil2 - 4, T.pil2, g);
  const escena = (
    <>
      <Look f={g}>
        <Desenfoque f={g} rapido={RAPIDO}>{(x) => <Escena x={x} />}</Desenfoque>
      </Look>
      {g < T.logo1Sale + SALE_LOGO ? <LogoSale g={g} /> : null}
      <PildoraT5 g={g} entra={T.pil1} sale={T.pil1Sale} />
      <PildoraT5 g={g} entra={T.pil2} />
    </>
  );
  const dP = derivaPlaca(g);
  return (
    <AbsoluteFill style={{background: "#07040d"}}>
      <AbsoluteFill style={dP > 0 ? {transform: `scale(${1 + dP})`, transformOrigin: `${LOGO_PLACA.x}px ${LOGO_PLACA.y}px`} : undefined}>
        <PlacaT5 f={g} entra={T.placa} escena={escena} logo={false} lemaEn={T.lema} rotuloEn={T.rotuloPlaca} pulsoDesde={ATERRIZA} />
        <LogoCierre g={g} />
      </AbsoluteFill>
      {subOp > 0 ? (
        <AbsoluteFill style={{opacity: subOp}}>
          <Subtitulos f={g} f0={0} dur={1205} clave={["gratuita", "asesoría", "juntos", "conviene", "campañas"]} />
        </AbsoluteFill>
      ) : null}
      <SonidoTramo tramo={TRAMO} />
    </AbsoluteFill>
  );
};
