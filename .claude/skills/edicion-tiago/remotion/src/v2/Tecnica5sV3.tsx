// v2 · técnica de 5 s, VUELTA 4 (fluidez, 03/10; cuadros 354-474 de la base 24; en el ensamble se ve 357-463).
// Sobre la v3: el plano deriva solo (comunes/Plano, deriva de cámara); ESCALAR -> tarjeta en 8 cuadros INOUT y la tarjeta
// sigue derivando; giro de ida en 11 cuadros sin quedar nunca de frente (el dorso deriva de 18° a 10°), vuelta en 8, canto
// SÓLIDO (caras laterales, no copias) y charco de luz de 600x80; tarjeta -> Persona en 8 cuadros INOUT; íconos que entran en
// 6 cuadros con subida (rótulo 3 cuadros después) y salen en 5 cuadros, escalonados, antes del 464 (arranca T3).
// Variante local de Tarjeta3D e IconoEnPalabra (comunes no se tocan). Tiempos y efectos: tecnica5s_v3.tramo.json.
// Copia de la v3: Tecnica5sV3.tsx.v3 + tecnica5s_v3.tramo.json.v3. Render con --gl=angle.
// VUELTA 5 (04/10, copia .vuelta5): giro 2 cuadros antes y pausa del +50 más corta (gira 35, pausa 46-50, giraFin 58,
// cincuenta 43): Persona crece 410-418 con la tarjeta ya de frente. Íconos: escala 0,6 -> 1 con outQuad en 6, sin desenfoque
// de cámara; salen los 3 juntos en 458-463 con barrido lateral hacia su lado (300 px, outQuad en 5, opacidad (1-s)^1,5,
// desenfoque 10). encuadreFrente(f): encuadre de Persona a pantalla completa; T3 lo usa para arrancar igual en 464.
// VUELTA 6 (04/10, copia .vuelta6): íconos salen escalonados 1 cuadro (se mueven 458-463): barrido ±300 px, escala
// 1 -> 0,85 y desenfoque 0 -> 12 con outQuad en 5; whoosh_aire en 459. El alejamiento al plano abierto de T3 arranca en 461
// (sobre la salida) y no en 464: la técnica hace 461-463 y T3 sigue desde 464 con la misma curva (alejaW, origenAleja).
// VUELTA 7 (04/10, copia .antes-vuelta7): el alejamiento dura 16 cuadros (461-477) con una sola curva que termina en la deriva.
// VUELTA 10b (04/10, copia .antes-vuelta10): tarjeta +50 con canto de ~30 px en tiras (esquinas incluidas) iluminadas según
// su normal, charco de luz fijo como Tiago T04 (no cambia con el giro), sombra de contacto que sigue el pie, brillo
// especular que cruza las caras; subtítulo apagado durante el gigante ESCALAR (368-370 baja, 388-390 vuelve).
// VUELTA 11 (04/10, copia .antes-vuelta11): ritmo de la ida del giro +50 como Tiago T04: preludio lento (0 -> ~23° en
// c776-787), canto -> cara rápido (90° c793, 155° c798) y asiento OUT hasta 170° en PAUSA1; desenfoque de la ida solo en
// c790-796 con obturador 0,1 (sin estela). Sonidos, tramo.json y vuelta 170 -> 360 sin tocar.
import React from "react";
import {AbsoluteFill, Easing, interpolate, useCurrentFrame} from "remotion";
import TRAMO_JSON from "./tecnica5s_v3.tramo.json";
import {C, DERIVA, Desenfoque, FondoTarjeta, INOUT, Look, MONO, OUT, PUNTO_DERIVA, PlanoAbierto, PlanoCompleto, SN, cajaAbierta, SonidoTramo, Subtitulos, Tramo, TituloGigante, Vidrio, derivaCamara, empujon, ss} from "./comunes";
import {Heroe3D} from "./comunes/Heroe3D";

const TRAMO = TRAMO_JSON as Tramo;
export const F0 = TRAMO.f0;
export const DUR = TRAMO.dur;
const T = TRAMO_JSON.t;
const [, PAUSA1] = T.pausa; // vuelta 11: pausa[0] ya no corta la ida (el asiento llega solo hasta PAUSA1)
const ACHICA_FIN = T.achica + 8;
const CRECE_FIN = T.vuelve + 8;
const outQuad = (u: number) => 1 - (1 - Math.min(1, Math.max(0, u))) ** 2;

// ------------------------------------------------------------------ tarjeta (variante local de Tarjeta3D)
/** 0 = pantalla completa, 1 = tarjeta (8 cuadros INOUT de ida y de vuelta) */
const cuanto = (f: number) =>
  interpolate(f, [T.achica, ACHICA_FIN], [0, 1], {...C, easing: INOUT}) * (1 - interpolate(f, [T.vuelve, CRECE_FIN], [0, 1], {...C, easing: INOUT}));

/** vuelta 11: la ida como Tiago T04 11,73-12,20 (30 cps, medido cuadro a cuadro): preludio lento (~4-5°/cuadro de 30
 *  hasta ~25°), giro rápido de canto a cara (pico ~20°/cuadro de 48, sin estela) y asiento. Acá: perfil de VELOCIDAD por
 *  fases (grados por cuadro de 24), integrado y normalizado a 170° en PAUSA1 (el dorso nunca queda de frente):
 *  entrada del preludio en coseno (p0-p1), preludio parejo vp (p1-p2), aceleración en coseno a vm (p2-p3), pico (p3-p4)
 *  y asiento OUT vm·(1-u)^3 hasta p5 (sin frenar en seco: llega a PAUSA1 casi en 0 y ahí arranca la vuelta INOUT).
 *  En c48: 0° c776, 10° c782, 23° c787, canto (90°) c793, 155° c798, 160° c800, 170° c808; pico 18°/cuadro en c792.
 *  Antes (.antes-vuelta11): 0 -> 162° en 11 cuadros con inOut cúbico, sin preludio, y deriva lineal 162 -> 170°. */
const IDA = {p0: T.gira - 1.75, p1: T.gira + 1.25, p2: T.gira + 4, p3: T.gira + 6.25, p4: T.gira + 7, p5: PAUSA1 + 0.25, vp: 5.6, vm: 40, ex: 3};
const PASO_IDA = 0.01;
const velIda = (f: number) => {
  const cs = (u: number) => (1 - Math.cos(Math.PI * Math.min(1, Math.max(0, u)))) / 2;
  if (f < IDA.p0) return 0;
  if (f < IDA.p1) return IDA.vp * cs((f - IDA.p0) / (IDA.p1 - IDA.p0));
  if (f < IDA.p2) return IDA.vp;
  if (f < IDA.p3) return IDA.vp + (IDA.vm - IDA.vp) * cs((f - IDA.p2) / (IDA.p3 - IDA.p2));
  if (f < IDA.p4) return IDA.vm;
  return f < IDA.p5 ? IDA.vm * (1 - (f - IDA.p4) / (IDA.p5 - IDA.p4)) ** IDA.ex : 0;
};
/** ángulo acumulado de la ida desde p0, cada PASO_IDA cuadros, normalizado a 170° en PAUSA1 */
const TABLA_IDA = (() => {
  const t: number[] = [0];
  for (let f = IDA.p0; f < PAUSA1 + PASO_IDA; f += PASO_IDA) t.push(t[t.length - 1] + velIda(f + PASO_IDA / 2) * PASO_IDA);
  const total = t[Math.round((PAUSA1 - IDA.p0) / PASO_IDA)];
  return t.map((x) => (170 * x) / total);
})();
const anguloIda = (f: number) => {
  const x = (f - IDA.p0) / PASO_IDA;
  if (x <= 0) return 0;
  const i = Math.min(TABLA_IDA.length - 2, Math.floor(x));
  const u = Math.min(1, x - i);
  return TABLA_IDA[i] + (TABLA_IDA[i + 1] - TABLA_IDA[i]) * u;
};

/** giro: ida 0 -> 170° (preludio + giro rápido + asiento, vuelta 11), vuelta 170 -> 360° (8 c.) */
const angulo = (f: number) => {
  if (f < PAUSA1) return anguloIda(f);
  return interpolate(f, [PAUSA1, T.giraFin], [170, 360], {...C, easing: INOUT});
};

// vuelta 10b: canto de ~30 px en pantalla (Tiago T04 12,03-12,10: 9-11 px de 360 = 27-33 px de 1080, con degradé a lo
// ancho). 46 en la escala de la tarjeta x 0,66 = 30 px. El grosor crece con el achique (GROSOR * ach): a pantalla completa
// la tarjeta es plana y el frente queda en z 0 (igual al píxel que el plano); chica, frente en +g/2 y dorso en -g/2.
const GROSOR = 46;

/** canto: tiras alrededor del borde redondeado (4 lados + 4 tiras por esquina, así no quedan muescas en las esquinas).
 *  `n` = ángulo de la normal hacia afuera (grados, y hacia abajo); la tira se para con rotateX(90) y mira hacia afuera. */
const TIRAS_ESQUINA = 4;
const tirasCanto = (r: number) => {
  const t: {cx: number; cy: number; largo: number; n: number}[] = [
    {cx: 540, cy: 0, largo: 1080 - 2 * r + 1, n: 270},
    {cx: 1080, cy: 960, largo: 1920 - 2 * r + 1, n: 0},
    {cx: 540, cy: 1920, largo: 1080 - 2 * r + 1, n: 90},
    {cx: 0, cy: 960, largo: 1920 - 2 * r + 1, n: 180},
  ];
  const esquinas: [number, number, number][] = [[r, r, 180], [1080 - r, r, 270], [1080 - r, 1920 - r, 0], [r, 1920 - r, 90]];
  for (const [ox, oy, a0] of esquinas) {
    for (let i = 0; i < TIRAS_ESQUINA; i++) {
      const n = a0 + (90 * (i + 0.5)) / TIRAS_ESQUINA;
      const a = (n * Math.PI) / 180;
      t.push({cx: ox + r * Math.cos(a), cy: oy + r * Math.sin(a), largo: 2 * r * Math.sin(Math.PI / 4 / TIRAS_ESQUINA) + 1.5, n});
    }
  }
  return t;
};

/** brillo especular: banda diagonal de ~120 px en pantalla que cruza la cara de izquierda a derecha (p de -0,4 a 1,4) */
const Especular: React.FC<{p: number; a: number}> = ({p, a}) =>
  a > 0.005 && p > -0.45 && p < 1.45 ? (
    <div style={{position: "absolute", inset: 0, background: `linear-gradient(115deg, rgba(255,255,255,0) ${p * 100 - 6}%, rgba(236,228,255,${a}) ${p * 100}%, rgba(255,255,255,0) ${p * 100 + 6}%)`}} />
  ) : null;
const cl01 = (u: number) => Math.min(1, Math.max(0, u));

const Tarjeta: React.FC<{f: number; frente: (x: number) => React.ReactNode; dorso: (x: number) => React.ReactNode}> = ({f, frente, dorso}) => {
  const ach = cuanto(f);
  const plano = ach > 0.001;
  // la tarjeta deriva mientras está chica: +2 %/s y una inclinación lenta (nunca queda clavada)
  const deriva = 1 + (0.02 / 24) * Math.max(0, f - T.achica) * ach;
  const k = (1 - 0.34 * ach) * deriva;
  const ang = angulo(f);
  const rad = (ang * Math.PI) / 180;
  const inclina = (-6 + 0.25 * (f - T.achica)) * ach + Math.sin(rad) * 4;
  const rx = (2 + 2 * Math.abs(Math.sin(rad))) * ach; // 4° con el dorso a la vista
  const r = 70 * ach;
  const g = GROSOR * ach;
  const caras: React.CSSProperties = {position: "absolute", inset: 0, borderRadius: r, backfaceVisibility: "hidden", WebkitBackfaceVisibility: "hidden"};
  // vuelta 10b: con el giro rápido (pico ~45°/cuadro) las 12 muestras del desenfoque dejaban el canto y el aro en rayas
  // (copias cada ~8-12 px); el canto y el aro se ablandan con la velocidad (0 en reposo, ~6 px en el pico)
  const vel = Math.abs(angulo(f + 0.25) - angulo(f - 0.25)) * 2;
  // vuelta 11: en la ida el obturador es ~3,5 veces más corto (OBT_IDA), así que las muestras quedan ~2 px una de otra y
  // alcanza con ablandar ~1,5 px en el pico: el canto queda una línea nítida, como Tiago (la vuelta sigue igual)
  const suave = f < PAUSA1 ? Math.min(2, 0.04 * vel) : Math.min(7, 0.14 * vel);
  const borde = `0 0 ${1.5 * suave}px ${3 / k}px rgba(176,140,255,${0.9 * ach}), 0 0 ${60 * ach}px rgba(140,92,255,${0.55 * ach})`;
  // luz del canto: cada tira según cuánto mira a cámara su normal (rotateY(A) rotateX(rx)), más una luz de arriba
  const A = ((ang + inclina) * Math.PI) / 180;
  const RX = (rx * Math.PI) / 180;
  const corre = 50 + 35 * Math.sin(A); // el reflejo a lo largo del canto corre con el giro
  const tira = (t: {cx: number; cy: number; largo: number; n: number}, i: number) => {
    const nr = (t.n * Math.PI) / 180;
    const nx = Math.cos(nr);
    const ny = Math.sin(nr);
    const mira = -nx * Math.sin(A) * Math.cos(RX) + ny * Math.sin(RX) * Math.cos(A);
    const l = cl01(0.3 + 0.7 * Math.sqrt(Math.max(0, mira)) + 0.18 * Math.max(0, -ny));
    const c = (a: number[], b: number[]) => `rgb(${a.map((x, j) => Math.round(x + (b[j] - x) * l)).join(",")})`;
    return (
      <div key={i} style={{position: "absolute", left: t.cx - t.largo / 2, top: t.cy - g / 2, width: t.largo, height: g, backfaceVisibility: "hidden", WebkitBackfaceVisibility: "hidden",
        transform: `rotateZ(${t.n + 90}deg) rotateX(90deg)`, filter: suave > 0.3 ? `blur(${suave}px)` : undefined,
        // arriba de la tira = lado del dorso (oscuro), abajo = lado del frente (claro); rampa suave, sin filo de 2 px: con las
        // 12 muestras del desenfoque de giro un filo fino se repetía en 12 rayas
        background: `linear-gradient(90deg, rgba(255,255,255,0) ${corre - 22}%, rgba(255,255,255,${0.28 * l}) ${corre}%, rgba(255,255,255,0) ${corre + 22}%), linear-gradient(180deg, ${c([30, 18, 80], [72, 50, 165])} 0%, ${c([70, 50, 160], [150, 124, 240])} 40%, ${c([105, 85, 205], [196, 178, 255])} 82%, ${c([118, 98, 212], [212, 198, 255])} 100%)`}} />
    );
  };
  // brillo especular: cruza el frente mientras se va (0-90°) y cuando vuelve (270-360°); cruza el dorso una vez en 90-270°
  const pFrente = ang <= 90 ? -0.4 + (1.8 * ang) / 90 : ang >= 270 ? -0.4 + (1.8 * (ang - 270)) / 90 : 2;
  const pDorso = -0.4 + (1.8 * (ang - 90)) / 180;
  const aDorso = (0.12 + 0.23 * Math.abs(Math.sin(rad))) * ach;
  // sombra de contacto: el pie de la tarjeta proyectado (ancho x |cos| + canto x |sin|), pegado al borde de abajo
  const pie = 1080 * k * Math.abs(Math.cos(A)) + g * k * Math.abs(Math.sin(A));
  const abajo = 960 - 40 * ach + 960 * k;
  return (
    <AbsoluteFill style={{perspective: 1500, perspectiveOrigin: "540px 900px"}}>
      {plano ? <FondoTarjeta f={f} a={ach} rotulo="MÁS DE 50 · NEGOCIOS" rotuloFuente="mono" /> : null}
      {plano ? (
        <>
          {/* charco de luz (Tiago T04 11,80-12,37: NO cambia con el giro, ancho al 50 % 133-143 px de 360 en 18 cuadros; ~420 x 70
              px al 50 %, +80 sobre el fondo, lavanda poco saturado, separado de la tarjeta: la tarjeta flota) */}
          <div style={{position: "absolute", left: 540 - 400, width: 800, top: abajo + 80 - 80, height: 160, borderRadius: "50%", opacity: ach,
            background: "radial-gradient(closest-side, rgba(186,174,245,0.48) 0%, rgba(160,142,240,0.41) 28%, rgba(125,96,225,0.2) 55%, rgba(110,80,210,0.06) 80%, rgba(0,0,0,0) 100%)", filter: "blur(16px)"}} />
          {/* sombra de contacto: la tarjeta tapa la luz del charco; su ancho sigue el pie proyectado (se angosta de canto) */}
          <div style={{position: "absolute", left: 540 - pie * 0.4, width: pie * 0.8, top: abajo + 80 - 30, height: 22, borderRadius: "50%", opacity: 0.5 * ach,
            background: "radial-gradient(closest-side, rgba(4,2,14,0.95), rgba(4,2,14,0.5) 60%, rgba(4,2,14,0) 100%)", filter: "blur(6px)"}} />
        </>
      ) : null}
      <div style={{position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `translateY(${-40 * ach}px) scale(${k}) rotateY(${ang + inclina}deg) rotateX(${rx}deg)`}}>
        {plano ? tirasCanto(r).map(tira) : null}
        <div style={{...caras, overflow: "hidden", boxShadow: borde, transform: plano ? `translateZ(${g / 2}px)` : undefined}}>
          {frente(f)}
          {plano ? <Especular p={pFrente} a={0.35 * ach} /> : null}
        </div>
        {plano ? (
          <div style={{...caras, transform: `translateZ(${-g / 2}px) rotateY(180deg)`, background: "radial-gradient(ellipse at 50% 35%, #3c1f86 0%, #1c0d45 60%, #0d0624 100%)", boxShadow: borde, overflow: "hidden"}}>
            {dorso(f)}
            <Especular p={pDorso} a={aDorso} />
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ frente y dorso
const Frente: React.FC<{f: number}> = ({f}) => {
  if (f < T.mitad) {
    return (
      <PlanoAbierto f={f} f0={F0} empuje={empujon(f, T.titulo, {golpe: 0.05})}
        detras={<TituloGigante f={f} entra={T.titulo} sale={T.tituloSale} rotulo="ME HA PERMITIDO" lineas={["ESCALAR"]} ancho={0.92} top={330} />} />
    );
  }
  // vuelta 6: desde 461 el frente ya es el alejamiento al plano abierto de T3 (montado sobre la salida de los íconos)
  if (F0 + f >= ALEJA0) return <AlejaFrente g={F0 + f} />;
  // detrás del dorso: plano completo; la deriva de comunes arranca de nuevo en la mitad del giro (404) y esto suma un empujón
  return <PlanoCompleto f={f} f0={F0} zoom={zoomFrente(f)} />;
};

/** zoom del plano completo del frente (f >= T.mitad): empujón lento de +2,5 % hasta el corte */
const zoomFrente = (f: number) => {
  const corte = f >= T.corte;
  return (corte ? 1.12 : 1) * (1 + (corte ? (0.01 * (f - T.corte)) / 10 : 0.025 * ss(interpolate(f, [CRECE_FIN - 4, T.corte], [0, 1], C))));
};

/** vuelta 5: dónde cae el cuadro de Persona (imagen 1080x1620) en pantalla en el cuadro LOCAL f (f >= T.mitad, tarjeta a
 *  pantalla completa): pantalla = s * imagen + o. Igual que PlanoCompleto: CAJA (-100, 0, SN), deriva de comunes en los
 *  ojos, zoomFrente alrededor de (540, 760). T3 lo usa para arrancar en 464 igual al píxel que 463. */
export const encuadreFrente = (f: number): {s: number; o: {x: number; y: number}} => {
  const d = derivaCamara(F0 + f);
  const k = zoomFrente(f);
  const px = -100 + PUNTO_DERIVA.x * SN;
  const py = PUNTO_DERIVA.y * SN;
  const ox = 540 + k * (px + (1 + d) * (-100 - px) - 540);
  const oy = 760 + k * (py + (1 + d) * (0 - py) - 760);
  return {s: SN * (1 + d) * k, o: {x: ox, y: oy}};
};

// ------------------------------------------------------------------ vuelta 7: alejamiento 461-477 (sigue en T3)
/** encuadre imagen (1080x1620) -> pantalla: p = s * img + o */
export type Encuadre = {s: number; o: {x: number; y: number}};
/** cuadro global donde arranca el alejamiento al plano abierto de T3 y cuántos cuadros dura (vuelta 7: 16, termina en 477) */
export const ALEJA0 = 461;
export const ALEJA_DUR = 16;
/** vuelta 7 (copia .antes-vuelta7; antes 10 cuadros con curva(0,2; 0,1): pico -2,2 %/cuadro en 465 y frenada de -1,06 a
 *  +0,14 en 469-471). Un solo alejamiento INOUT de 16 cuadros: velocidad (1-x)²(1+10x+15x²), integrada y normalizada.
 *  Arranca al ~45 % del pico (-0,7 %/cuadro; pico -1,56 %/cuadro en 466, sobre el corte 463|464 y el mapa que baja) y
 *  llega a velocidad 0 con pendiente 0 en 477: lo que queda es la deriva de comunes (+0,19 %/cuadro), sin escalón. */
const ALEJA = (u: number) => {
  const x = Math.min(1, Math.max(0, u));
  return 0.6 * x + 2.4 * x ** 2 - 0.8 * x ** 3 - 3 * x ** 4 + 1.8 * x ** 5;
};
/** 0 = encuadre de la técnica, 1 = plano abierto de T3 (cuadro global g) */
export const alejaW = (g: number) => ALEJA((g - ALEJA0) / ALEJA_DUR);
const ULTIMO = F0 + T.corte - 1; // 463: último cuadro de la técnica a la vista
const E_ULTIMO = encuadreFrente(T.corte - 1);
const OJOS_ULTIMO = {x: E_ULTIMO.s * PUNTO_DERIVA.x + E_ULTIMO.o.x, y: E_ULTIMO.s * PUNTO_DERIVA.y + E_ULTIMO.o.y};
/** encuadre de Persona a pantalla completa en el cuadro global g (el de la técnica); después de 463 sigue con la deriva */
export const origenAleja = (g: number): Encuadre => {
  if (g <= ULTIMO) return encuadreFrente(g - F0);
  const k = 1 + DERIVA * (g - ULTIMO);
  return {s: k * E_ULTIMO.s, o: {x: OJOS_ULTIMO.x + k * (E_ULTIMO.o.x - OJOS_ULTIMO.x), y: OJOS_ULTIMO.y + k * (E_ULTIMO.o.y - OJOS_ULTIMO.y)}};
};
/** 461-463: el plano abierto de T3 en 464 (caja 1,07/180, sin deriva ni empuje: T3 arranca la deriva en 464 desde 0),
 *  llevado a verse como la técnica (w = 0) y soltado con alejaW. Se ve C^(w-1) ∘ abierto, C = abierto ∘ origen^-1. */
const CAJA_ABIERTA = cajaAbierta(1.07, 180);
const ABIERTO_464: Encuadre = {s: CAJA_ABIERTA.width / 1080, o: {x: CAJA_ABIERTA.left, y: CAJA_ABIERTA.top}};
const AlejaFrente: React.FC<{g: number}> = ({g}) => {
  const o = origenAleja(g);
  const cs = ABIERTO_464.s / o.s;
  const cx = ABIERTO_464.o.x - cs * o.o.x;
  const cy = ABIERTO_464.o.y - cs * o.o.y;
  return (
    <AbsoluteFill style={{transform: `scale(${Math.pow(cs, alejaW(g) - 1)})`, transformOrigin: `${cx / (1 - cs)}px ${cy / (1 - cs)}px`}}>
      <PlanoAbierto f={g} f0={0} deriva={false} />
    </AbsoluteFill>
  );
};

// dorso: vidrio con glifo, "+50" en three (solo montado cuando el dorso da a cámara) y NEGOCIOS
const Dorso: React.FC<{f: number}> = ({f}) => {
  const visible = Math.cos((angulo(f) * Math.PI) / 180) < 0.35;
  const e = interpolate(f, [T.cincuenta - 3, T.cincuenta + 3], [0, 1], {...C, easing: OUT});
  const giro = interpolate(f, [T.gira + 4, T.giraFin - 2], [-0.38, 0.34], C);
  return (
    <AbsoluteFill style={{display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 6}}>
      <AbsoluteFill style={{background: "radial-gradient(ellipse 60% 30% at 50% 47%, rgba(160,110,255,0.35), rgba(0,0,0,0) 70%)"}} />
      <Vidrio lado={190} glifo="crecimiento" />
      <div style={{width: 1000, height: 600, position: "relative"}}>
        {visible ? <Heroe3D texto={"+ 50"} ancho={1000} alto={600} giroY={giro} giroX={-0.12 + 0.08 * Math.sin(f / 6)} barrido={interpolate(f, [T.cincuenta - 4, PAUSA1 + 2], [0.05, 0.95], C)} entrada={e} ocupa={0.78} /> : null}
      </div>
      <div style={{fontFamily: "Poppins", fontWeight: 700, fontSize: 70, letterSpacing: "0.14em", color: "#fff", marginTop: 4}}>NEGOCIOS</div>
      <div style={{fontFamily: MONO, fontWeight: 500, fontSize: 30, letterSpacing: "0.4em", color: "#C9A8FF", marginTop: 10}}>ESCALADOS</div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ íconos (variante local de IconoEnPalabra)
const ICONOS = [
  {glifo: "maletin", texto: "SERVICIOS", x: 190, y: 540, lado: 230, gy: 20},
  {glifo: "diana", texto: "COACHING", x: 885, y: 470, lado: 245, gy: -20},
  {glifo: "foco", texto: "CONSULTORÍA", x: 875, y: 1010, lado: 220, gy: -16},
];
const SALE_DUR = 5;

/** entra en 6 cuadros (opacidad en 3, escala 0,6 -> 1 con outQuad, sube 40 px, gira y desenfoque 6 -> 0); el rótulo,
 *  3 cuadros después. Flota (±8 px, ±2°). Sale en 5 cuadros (vuelta 6): barrido de 300 px hacia su lado, escala
 *  1 -> 0,85 y desenfoque 0 -> 12 con outQuad (108/192/252/288/300 px); opacidad 1 - t² (t lineal), así se ve el barrido y no un apagón. */
const Icono: React.FC<{f: number; entra: number; sale: number; i: number; x: number; y: number; lado: number; gy: number; glifo: string; texto: string}> = ({f, entra, sale, i, x, y, lado, gy, glifo, texto}) => {
  if (f < entra || f >= sale + SALE_DUR) return null;
  const u = outQuad((f - entra) / 6);
  const op = interpolate(f, [entra, entra + 3], [0, 1], C);
  const ut = interpolate(f, [entra + 3, entra + 8], [0, 1], {...C, easing: Easing.bezier(0.33, 0, 0.2, 1)});
  const s = outQuad((f - sale) / SALE_DUR); // OUT de comunes hace el 80 % en 1 cuadro: se veía como apagón
  const t = interpolate(f, [sale, sale + SALE_DUR], [0, 1], C);
  const lado1 = x < 540 ? -1 : 1;
  const flota = Math.sin((f - entra) / 8.4 + i * 1.3) * 8;
  const arco = (f - entra) * 0.6 * lado1 + 300 * s * lado1;
  const giro = (1 - u) * -12 * lado1 + Math.sin((f - entra) / 8.4 + i * 1.3) * 2;
  return (
    <div style={{position: "absolute", left: x + arco, top: y + (1 - u) * 40 + flota, opacity: op * (1 - t * t),
      transform: `translate(-50%,-50%) perspective(900px) rotateY(${gy + Math.sin(f / 11 + i) * 5}deg) rotateX(6deg) scale(${(0.6 + 0.4 * u) * (1 - 0.15 * s)}) rotate(${giro}deg)`,
      filter: `blur(${6 * (1 - u) + 12 * s}px)`, display: "flex", flexDirection: "column", alignItems: "center", gap: 14}}>
      <Vidrio lado={lado} glifo={glifo} />
      <div style={{opacity: ut, transform: `translateY(${(1 - ut) * 20}px)`, fontFamily: "Poppins", fontWeight: 700, fontSize: 30, letterSpacing: "0.2em", color: "#fff", textShadow: "0 2px 12px rgba(0,0,0,0.8)"}}>{texto}</div>
    </div>
  );
};

const Escena: React.FC<{f: number}> = ({f}) => (
  <AbsoluteFill style={{background: "#05030c"}}>
    <Tarjeta f={f} frente={(x) => <Frente f={x} />} dorso={(x) => <Dorso f={x} />} />
    <AbsoluteFill>
      {ICONOS.map((ic, i) => (
        <Icono key={i} f={f} entra={T.ic[i]} sale={T.icSale + i} i={i} {...ic} />
      ))}
    </AbsoluteFill>
  </AbsoluteFill>
);

// desenfoque solo donde algo pasa de ~40 px/cuadro: los picos de las curvas, no las puntas (vuelta 5: los íconos entran
// a < 40 px/cuadro, sin desenfoque; la salida con barrido sí)
// vuelta 11: la ida desenfoca solo en c790-796 (local 40,5-44), donde el borde de la tarjeta pasa de 40 px/cuadro de 48
// (64, 90, 109, 111, 86, 61, 43 px); antes [T.gira + 3, PAUSA0 - 2] tomaba también el preludio
const GIRO_IDA: [number, number] = [T.gira + 5.5, T.gira + 9];
const RAPIDO: [number, number][] = [
  [T.titulo - 1, T.titulo + 9], [T.tituloSale, T.tituloSale + 9], [T.achica + 2, ACHICA_FIN - 1], GIRO_IDA,
  [PAUSA1 + 1, CRECE_FIN - 1], [T.icSale, T.corte], // vuelta 6: salida escalonada + arranque del alejamiento
];

// en el giro, más muestras y obturador más corto: el canto queda una banda continua, no 8 copias
const GIRO: [number, number][] = [GIRO_IDA, [PAUSA1 + 1, T.giraFin]];
/** vuelta 11: obturador de la ida (cuadros de 24): 0,1 = 0,2 de cuadro de 48, ~22 px de barrido en el borde en el pico
 *  (111 px/cuadro), 12 muestras a ~2 px: un desenfoque mínimo, sin estela de copias (Tiago no desenfoca). La vuelta sigue en 0,35. */
const OBT_IDA = 0.1;

/** vuelta 10b: el subtítulo ("permitido escalar a") se apaga mientras está el gigante ESCALAR: baja en titulo-2..titulo
 *  (368-370) y vuelve cuando el gigante terminó de irse, tituloSale+5..+7 (388-390), igual que T3 con DELEGAR */
const apagado = (f: number) => Math.min(cl01((f - (T.titulo - 2)) / 2), 1 - cl01((f - (T.tituloSale + 5)) / 2));

export const Tecnica5sV3: React.FC<{sinBlur?: boolean}> = ({sinBlur}) => {
  const f = useCurrentFrame();
  const enGiro = GIRO.some(([a, b]) => f >= a && f <= b);
  const obt = !enGiro ? 0.5 : f < PAUSA1 ? OBT_IDA : 0.35;
  return (
    <AbsoluteFill style={{background: "#05030c"}}>
      <Look f={f} vineta={0.55} grano={0.07}>
        {sinBlur ? <Escena f={f} /> : <Desenfoque f={f} rapido={enGiro ? GIRO : RAPIDO} muestras={enGiro ? 12 : 8} obturador={obt}>{(x) => <Escena f={x} />}</Desenfoque>}
      </Look>
      {/* con la tarjeta chica, los subtítulos bajan debajo de ella con la MISMA curva que la tarjeta (no saltan);
          vuelta 10b: apagados mientras el gigante ESCALAR dice lo mismo (como T3 con DELEGAR: 2 cuadros de 24 = 4 a 48) */}
      <AbsoluteFill style={{opacity: 1 - apagado(f)}}>
        <Subtitulos f={f} f0={F0} dur={DUR} top={1160 + 540 * cuanto(f)} clave={["escalar", "50", "negocios", "coaching", "consultoría"]} />
      </AbsoluteFill>
      <SonidoTramo tramo={TRAMO} />
    </AbsoluteFill>
  );
};
