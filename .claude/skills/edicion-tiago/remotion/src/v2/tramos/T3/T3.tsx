// T3 · cuadros globales 464-668 (E14-E16 del guion visual v2). Reloj global: g = useCurrentFrame() + INICIO.
// E14 (464-511) plano abierto, mapa de vidrio con alfileres y arcos arriba de la cabeza (llega con barrido lateral).
// E15 (512-602) golpe de zoom a pantalla completa (origen abajo: el mentón queda arriba del título del pecho); el
//     calendario de 14 casillas detrás del pelo; título "EN MENOS DE / 14 / DÍAS" sobre el pecho.
// E16 (603-668) achique al plano abierto; gigante DELEGAR detrás de la cabeza; las tareas cruzan detrás en arco; chips
//     del equipo con rótulo EXPERTO y arco que los une; al final Persona crece hasta el encuadre de pantalla completa
//     (donde arranca T4) mientras el cuarto queda quieto.
// Tiempos y efectos: T3.tramo.json (fuente única para Studio y scripts/v2_mezcla_tramo.py).
// VUELTA 5 (04/10, copias .vuelta5): 464 arranca igual al píxel que la técnica en 463 (encuadreFrente) y se aleja en 8
// cuadros al plano abierto; 599-607 alejamiento de 8 cuadros en vez del salto de 603. Los dos con llevar(): el plano de
// destino envuelto en C^(w-1), C = destino ∘ origen^-1 (una escala alrededor de un punto fijo), w = curva(0,2; 0,1).
// VUELTA 6 (04/10, copias .vuelta6): el alejamiento al plano abierto arranca en 461 en la técnica (sobre la salida de
// los íconos) y T3 lo sigue desde 464 con la misma curva y el mismo origen (alejaW, origenAleja de Tecnica5sV3): 461-471.
// VUELTA 7 (04/10, copias .antes-vuelta7): un solo alejamiento de 16 cuadros (461-477, curva de alejaW en Tecnica5sV3) que
// llega a velocidad 0 con pendiente 0 y deja la deriva de comunes; desenfoque [464, 467,5] (mapa + cámara > 40 px/cuadro).
import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import {DERIVA, Desenfoque, INOUT, Look, PUNTO_DERIVA, PlanoAbierto, SN, SonidoTramo, Subtitulos, Tramo, TituloGigante, cajaAbierta, derivaCamara, empujon, ss} from "../../comunes";
import {alejaW, origenAleja} from "../../Tecnica5sV3";
import {Titulo2T3} from "./Titulo2T3";
import TRAMO_JSON from "./T3.tramo.json";
import {Calendario} from "./Calendario";
import {Arco, Baldosas, Chips} from "./Equipo";
import {Mapa} from "./Mapa";
import {Particulas, PlanoCompletoCapas} from "./PlanoCapas";

const TRAMO = TRAMO_JSON as Tramo;
export const INICIO = TRAMO.f0;
export const DUR = TRAMO.dur;
const T = TRAMO_JSON.t;

const cl = (a: number, b: number, g: number) => Math.min(1, Math.max(0, (g - a) / (b - a)));

// vuelta 3 (fluidez, control/fluidez/FLUIDEZ.md):
// CURVA: cambio de escena / empujón; la velocidad arranca al ~40 % del pico (Tiago 0,48) y termina al ~15 %, que empalma
// con la deriva (nunca frena en seco; el zoom no cambia más de ~1 %/cuadro de un cuadro al siguiente).
const V0 = 0.38;
const V1 = 0.12;
const CURVA = (u: number) => {
  const x = Math.min(1, Math.max(0, u));
  return (V0 * x - ((V0 - V1) * x * x) / 2 + (0.55 * (1 - Math.cos(Math.PI * x))) / Math.PI) / ((V0 + V1) / 2 + 1.1 / Math.PI);
};
// vuelta 5: la misma forma que CURVA con otras velocidades de punta (para los alejamientos de 464 y 599)
const curva = (v0: number, v1: number) => (u: number) => {
  const x = Math.min(1, Math.max(0, u));
  return (v0 * x + ((v1 - v0) * x * x) / 2 + (0.55 * (1 - Math.cos(Math.PI * x))) / Math.PI) / ((v0 + v1) / 2 + 1.1 / Math.PI);
};
const ALEJA = curva(0.2, 0.1);

// encuadres como mapas imagen (1080x1620) -> pantalla: p = s * img + o
type Mapa = {s: number; o: {x: number; y: number}};
const escala = (k: number, c: {x: number; y: number}): Mapa => ({s: k, o: {x: c.x * (1 - k), y: c.y * (1 - k)}});
const comp = (a: Mapa, b: Mapa): Mapa => ({s: a.s * b.s, o: {x: a.s * b.o.x + a.o.x, y: a.s * b.o.y + a.o.y}});
const inv = (a: Mapa): Mapa => ({s: 1 / a.s, o: {x: -a.o.x / a.s, y: -a.o.y / a.s}});
/** envoltorio que lleva el plano `destino` a verse como `origen` (w = 0) y lo suelta en w = 1: C^(w-1) */
const Llevar: React.FC<{origen: Mapa; destino: Mapa; w: number; children: React.ReactNode}> = ({origen, destino, w, children}) => {
  if (w >= 1) return <>{children}</>;
  const c = comp(destino, inv(origen));
  const q = {x: c.o.x / (1 - c.s), y: c.o.y / (1 - c.s)};
  return <AbsoluteFill style={{transform: `scale(${Math.pow(c.s, w - 1)})`, transformOrigin: `${q.x}px ${q.y}px`}}>{children}</AbsoluteFill>;
};

// E14 -> E15 sin corte: un solo acercamiento de 8 cuadros (508-516) alrededor del punto fijo P que lleva el plano
// abierto de 511 exacto al plano completo de 512 (factor RZ). E14 crece RZ^w hasta 511; E15 arranca en RZ^w / RZ.
const PUSH0 = 508;
const ESC_E14 = (g: number) => 0.05 * ss(cl(T.mapa, T.golpe, g));
const abiertoA = (g: number, e: number): Mapa => {
  // imagen (1080x1620) -> pantalla en PlanoAbierto: caja, deriva de comunes (ojos de la imagen), empuje (ojo 540,840)
  const c = cajaAbierta(1.07, 180);
  const d = derivaCamara(g);
  const k = 1 + e;
  const pd = {x: c.left + (540 * c.width) / 1080, y: c.top + (615 * c.height) / 1620};
  const m = (x: number, y: number) => ({x: 540 + k * (pd.x + (1 + d) * (x - pd.x) - 540), y: 840 + k * (pd.y + (1 + d) * (y - pd.y) - 840)});
  return {s: (c.width / 1080) * (1 + d) * k, o: m(c.left, c.top)};
};
const mapaA = (g: number) => abiertoA(g, ESC_E14(g));
const ZB = 1.14 * 1.0225;

// vuelta 6: el origen (la técnica a pantalla completa y su deriva que sigue después de 463) y la curva del alejamiento
// (vuelta 7: 461-477) vienen de Tecnica5sV3: origenAleja(g), alejaW(g). En 464 va por w = 0,19.

// E14: mapa arriba de la cabeza
const E14: React.FC<{g: number}> = ({g}) => {
  // vuelta 6/7: sigue el alejamiento que la técnica arrancó en 461 y llega al plano abierto en 477, que sigue en la deriva
  const w = CURVA((g - PUSH0) / 8);
  return (
    <AbsoluteFill style={{transform: `scale(${Math.pow(RZ, w)})`, transformOrigin: `${PZ.x}px ${PZ.y}px`}}>
    {/* destino con max(g, 464): las muestras del desenfoque en 463,x no toman la deriva de antes del reinicio de 464 */}
    <Llevar origen={origenAleja(g)} destino={mapaA(Math.max(g, T.mapa))} w={alejaW(g)}>
      <PlanoAbierto f={Math.max(g, T.mapa)} f0={0} empuje={ESC_E14(g)}
        detras={
          <>
            <Particulas f={g} zona={{x: 110, y: 275, w: 860, h: 300}} n={18} fuerza={Math.min(1, cl(T.mapa, T.mapa + 6, g)) * (1 - cl(T.mapaSale, T.mapaSale + 5, g))} />
            <Mapa f={g} t={{mapa: T.mapa, pin: T.pin, conecta: T.conecta, sale: T.mapaSale}} />
          </>
        } />
    </Llevar>
    </AbsoluteFill>
  );
};

// E15: pantalla completa con origen abajo; el calendario detrás del pelo (posición pensada en pantalla con kT ≈ 1,09)
// origen corrido a la derecha: Persona queda un poco a la izquierda y el calendario entra entero a la derecha de la oreja
// vuelta 2: origen más a la derecha (Persona centrada en x ~380) para que entre el calendario vertical grande (355x710)
// en la columna de la derecha, detrás del borde del pelo
// vuelta 4: origen 1500 -> 1750 (Persona ~53 px a la izquierda, el pelo tapa menos la columna de casillas; el borde
// derecho del cuadro queda >= 1087 en 512-519) y calendario 80 px más abajo (el pelo se abre más arriba)
const ORIGEN = {x: 1750, y: 1900};
const KT_REF = 1.083;
const CAL_PANTALLA = {x: 655, y: 372};
const CAL_ESC = 1 / KT_REF;
const CAL = {x: ORIGEN.x + (CAL_PANTALLA.x - ORIGEN.x) / KT_REF, y: ORIGEN.y - (ORIGEN.y - CAL_PANTALLA.y) / KT_REF};
// plano completo de 512 (sin deriva ni empujón): CAJA (-100, 0, 1080*SN) escalada ZB alrededor de ORIGEN
const A511 = mapaA(T.golpe - 1);
const C512 = {s: SN * ZB, o: {x: ORIGEN.x + ZB * (-100 - ORIGEN.x), y: ORIGEN.y + ZB * (0 - ORIGEN.y)}};
const RZ = C512.s / A511.s;
const PZ = {x: (C512.o.x - RZ * A511.o.x) / (1 - RZ), y: (C512.o.y - RZ * A511.o.y) / (1 - RZ)};

// empujón del "14": +4 % en 7 cuadros con CURVA (antes en 1 cuadro); la deriva de comunes (1,5 %/s) en cuadro y Persona
const zoomE15 = (g: number) => ZB * (1 + 0.04 * CURVA((g - T.l1) / 7));
// vuelta 5 (599-607): E15 con su deriva que sigue -> plano abierto de E16, alejamiento de 8 cuadros
const completoA = (g: number): Mapa =>
  comp(escala(zoomE15(g), ORIGEN), comp(escala(1 + DERIVA * (g - T.golpe), {x: 540, y: PUNTO_DERIVA.y * SN}), {s: SN, o: {x: -100, y: 0}}));
const empE16 = (g: number) => empujon(g, T.delegar, {golpe: 0.04, deriva: 0});
const abiertoE16 = (g: number) => abiertoA(Math.max(g, T.abierto), empE16(g));
const W16 = (g: number) => ALEJA((g - T.calSale) / 8);

// vuelta 10: "14 DÍAS" como MÁQUINA en T05b 32,6 (mayúscula 154 px, centrada en x 540): cuerpo 124 -> 190 (mayúscula ~141 px,
// ~62 % del ancho), centrado en 540 (antes 400) y con la base en y ~1243 (zona segura 1248).
const E15: React.FC<{g: number}> = ({g}) => {
  const zoom = zoomE15(g);
  const k = Math.pow(RZ, CURVA((g - PUSH0) / 8) - 1);
  const w = W16(g);
  const c = w > 0 ? comp(abiertoE16(g), inv(completoA(g))) : null;
  return (
    <AbsoluteFill style={{transform: `scale(${k})`, transformOrigin: `${PZ.x}px ${PZ.y}px`}}>
    <AbsoluteFill style={c ? {transform: `scale(${Math.pow(c.s, w)})`, transformOrigin: `${c.o.x / (1 - c.s)}px ${c.o.y / (1 - c.s)}px`} : undefined}>
    <PlanoCompletoCapas f={g} f0={0} zoom={zoom} origen={ORIGEN} paralaje={0.5} deriva={derivaCamara(Math.max(g, T.golpe))}
      detras={
        <>
          <div style={{position: "absolute", inset: 0, transform: `scale(${CAL_ESC})`, transformOrigin: `${CAL.x}px ${CAL.y}px`}}>
            <Calendario f={g} x={CAL.x} y={CAL.y} t={{entra: T.golpe + 3, late: T.l1, casillas: T.casillas, mitad: T.mitad, negocio: T.negocio, sale: T.calSale}} />
          </div>
        </>
      }
      delante={<Titulo2T3 f={g} modo="pecho" x={540} y={1038} tamano={190} rotulo="EN MENOS DE" l1="14" l2="DÍAS" entraRotulo={T.rotulo} entra1={T.l1} entra2={T.l2} sale={T.tituloSale} />} />
    </AbsoluteFill>
    </AbsoluteFill>
  );
};

// E16: plano abierto; al final Persona crece hasta el encuadre de PlanoCompleto zoom 1 (escala 1,07 -> 1280/1080, top 180 -> 0)
const ESC_COMPLETO = 1280 / 1080;
const E16: React.FC<{g: number}> = ({g}) => {
  const w = INOUT(cl(T.salida - 2, T.salida + 6, g));
  // vuelta 5: sin el asiento de +7,5 % (el alejamiento 599-607 lo hace Llevar); DELEGAR empuja +4 % con empujon de comunes;
  // la deriva la pone PlanoAbierto (comunes)
  const e = empE16(g) * (1 - w);
  return (
    <Llevar origen={completoA(g)} destino={abiertoE16(g)} w={W16(g)}>
    <PlanoAbierto f={Math.max(g, T.abierto)} f0={0} empuje={e} escala={1.07 + (ESC_COMPLETO - 1.07) * w} top={180 * (1 - w)}
      detras={
        <>
          <Particulas f={g} zona={{x: 65, y: 330, w: 950, h: 480}} n={16} fuerza={cl(T.chips[0], T.chips[0] + 6, g) * (1 - cl(T.salida, T.salida + 5, g))} />
          <TituloGigante f={g} entra={T.delegar} sale={T.delegarSale} rotulo="PORQUE" lineas={["DELEGAR"]} ancho={0.92} top={330} />
          <Baldosas f={g} t0={T.tareas} dur={30} cada={4} />
          <Arco f={g} entra={T.arco} sale={T.salida} />
          <Chips f={g} entra={T.chips} expertos={T.expertos} sale={T.salida} />
        </>
      } />
    </Llevar>
  );
};

const Escena: React.FC<{g: number}> = ({g}) => {
  // la escena se elige por el cuadro redondeado: las muestras del desenfoque no mezclan dos planos en el corte
  const r = Math.round(g);
  if (r < T.golpe) return <E14 g={g} />;
  if (r < T.abierto) return <E15 g={g} />;
  return <E16 g={g} />;
};

// vuelta 4: sin [624, 656]: las baldosas van a ~20 px/cuadro a los lados (el desenfoque duplicaba sus rótulos);
// detrás de la cabeza (~45) quedan tapadas por la cara y caen en [633, 641] / [643, 657]
// vuelta 5: alejamientos 464-472 y 599-607 con desenfoque solo en el centro ([466, 470], [600, 606])
// vuelta 6: el alejamiento ahora es 461-471 (pico 465-467, > 2 %/cuadro en 464-468); la técnica desenfoca hasta 463
// vuelta 7: alejamiento 461-477, la cámara sola no pasa de 26 px/cuadro (pico -1,56 %/cuadro en 466); el mapa que baja
// más la cámara pasan de 40 px/cuadro hasta 467,25 (38 en 467,75): [464, 467.5]
const RAPIDO: [number, number][] = [
  [464, 467.5], [505, 519], [523, 529], [535, 541], [548, 554], [591, 598], [600, 606], [614, 623], [633, 641], [643, 657], [660, 668],
];

// el subtítulo se apaga cuando otra cosa dice lo mismo (título del pecho; gigante DELEGAR)
const apagado = (g: number) =>
  Math.max(Math.min(cl(T.rotulo - 3, T.rotulo - 1, g), 1 - cl(T.tituloSale + 5, T.tituloSale + 7, g)), Math.min(cl(T.delegar - 2, T.delegar, g), 1 - cl(T.delegarSale + 5, T.delegarSale + 7, g)));

export const T3: React.FC = () => {
  const g = useCurrentFrame() + INICIO;
  return (
    <AbsoluteFill style={{background: "#05030c"}}>
      <Look f={g}>
        <Desenfoque f={g} rapido={RAPIDO}>{(x) => <Escena g={x} />}</Desenfoque>
      </Look>
      <AbsoluteFill style={{opacity: 1 - apagado(g)}}>
        <Subtitulos f={g} f0={0} dur={1205} clave={["latinoamérica", "europa", "estados", "unidos", "14", "días", "negocio", "delegar", "equipo", "expertos"]} />
      </AbsoluteFill>
      <SonidoTramo tramo={TRAMO} />
    </AbsoluteFill>
  );
};

