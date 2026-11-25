// T4 · cuadros globales 669-923 (E17-E20 del guion visual v2). Reloj global: g = useCurrentFrame() + INICIO.
// Una sola cámara para todo (cuadro real + Persona + gráficos): un div que escala el PlanoAbierto.
//   - 669-701 pantalla completa (= PlanoAbierto 1,07 escalado 1,1075 alrededor de 540, 1920; así termina T3 en 668)
//   - 702 golpe de 1 cuadro (+4,5 %) y alejamiento al plano abierto en 8 cuadros: las tarjetas viajan con la cámara
//   - 802 golpe de 1 cuadro (+4,5 %) que asienta alrededor de los ojos; desde 809 la cámara queda quieta (T5 arranca así)
//   - vuelta 4: empuje suave de 1,5 % en 846-868 que vuelve a 0 en 869-877 (smoothstep en las dos puntas, máx. 0,9 %/cuadro
//     sumado a la deriva de comunes); desde 877 vale 1 de nuevo, así en 923 la cámara es la misma que T5 en 924
// E17 tarjetas 04 y 10 detrás de Persona, caja violeta que cuenta 0 -> 200, MIL, DÓLARES AL MES tipeado.
// E18 salen las tarjetas, caen 10 baldosas de rubro y se tildan; la caja gira a +10 NEGOCIOS y cuenta.
// E19 golpe, baldosas al 40 %, la columna derecha baja, casillero TU NEGOCIO; el cursor TÚ trae una baldosa y encaja.
// E20 salen las baldosas (barrido de 5 cuadros, 837-842), logo AGENCIA 3D en 845 (gira 25° -> 0, desenfoque 8 -> 0, escala
//     0,9 -> 1 en 6 cuadros; brillo 851-861), píldora 100 % DEDICADA con anillo en 870, tarjetas 01 y 06 que suben y quedan
//     donde T5 las saca en 924. Vuelta 5 (crítica 48, arreglo 5): el logo vuelve a 845 (en la vuelta 4 entraba en 883).
// Tiempos y efectos: T4.tramo.json (fuente única para Studio y scripts/v2_mezcla_tramo.py).
import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import {C, Desenfoque, Look, OUT, PlanoAbierto, SonidoTramo, Subtitulos, Tramo, ss} from "../../comunes";
import {Easing, interpolate} from "remotion";
import {Cursor} from "../compartidos/Cursor";
import {LogoAgencia} from "../compartidos/LogoAgencia";
import TRAMO_JSON from "./T4.tramo.json";
import {Baldosas, BaldosaTu, CajaCuenta, Casillero, CASILLERO, PildoraAnillo, Tarjetas17, Tarjetas20} from "./Piezas";

const TRAMO = TRAMO_JSON as unknown as Tramo;
export const INICIO = TRAMO.f0;
export const DUR = TRAMO.dur;
const T = TRAMO_JSON.t;
const OJO = {x: 540, y: 840};
/** PlanoAbierto (1,07, apoyado abajo) -> pantalla completa (SN): escala 1,1075 alrededor de (540, 1920) */
const K = 1.1075;

/** empuje suave de E20 (vuelta 4): sube desde 845 hasta 868 y vuelve a 0 en 877 */
const EMP = {desde: 845, pico: 868, hasta: 877};

const cl = (a: number, b: number, x: number) => Math.min(1, Math.max(0, (x - a) / (b - a)));

/** vuelta 5: reloj para LogoAgencia durante su entrada. Su curva es OUT (expo: ~60 % del giro en el 1.er cuadro, por eso
 *  "aparecía en 2 cuadros sin giro"); con este reloj su avance sigue out-quad, 1 - (1 - u)², en los `dur` cuadros
 *  (25° -> 17° -> 11° -> 6° -> 3° -> 1° -> 0). Fuera de la entrada es el reloj real: brillo y flotación iguales que T5. */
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
const ENTRA_LOGO = 6;

/** escala de la cámara y su centro */
export const camara = (x: number): {s: number; o: {x: number; y: number}} => {
  const abajo = {x: 540, y: 1920};
  if (x < T.golpe) return {s: K * (1 + 0.012 * ss(cl(INICIO, T.golpe, x))), o: abajo};
  if (x < T.golpe + 9) {
    const pico = K * 1.012 * 1.045;
    return {s: pico + (1 - pico) * OUT(cl(T.golpe, T.golpe + 8, x)), o: abajo};
  }
  if (x < T.golpe2) return {s: 1 + 0.015 * ss(cl(T.golpe + 10, T.golpe2 - 1, x)), o: OJO};
  // vuelta 4: empuje 846-877 (calculado con la deriva en scratchpad t34/cam4.py: pico 0,88 %/cuadro, cambio máx. 0,49)
  const emp = x <= EMP.pico ? 0.015 * ss(cl(EMP.desde, EMP.pico, x)) : 0.015 * (1 - ss(cl(EMP.pico, EMP.hasta, x)));
  return {s: (1 + 0.06 * (1 - OUT(cl(T.golpe2, T.golpe2 + 7, x)))) * (1 + emp), o: OJO};
};

const TC = {rotulo: T.rotulo, caja: T.caja, mil: T.mil, dolares: T.dolares, borra: T.borra, rotulo2: T.rotulo2, gira: T.gira, diez: T.diez, sale: T.cajaSale};
const TB = {cae: T.baldosas, tildes: T.tildes, golpe: T.golpe2, sale: T.baldSale};

const Escena: React.FC<{x: number}> = ({x}) => {
  const {s, o} = camara(x);
  return (
    <AbsoluteFill style={{transform: `scale(${s})`, transformOrigin: `${o.x}px ${o.y}px`}}>
      <PlanoAbierto f={x} f0={0} ojo={OJO}
        detras={x < T.tarjSale + 5 ? <Tarjetas17 x={x} entra={T.tarj} sale={T.tarjSale} /> : undefined}
        delante={
          <>
            <CajaCuenta x={x} t={TC} />
            <Baldosas x={x} t={TB} />
            <Casillero x={x} entra={T.casillero} encaja={T.encaja} tilde={T.tildeTu} sale={T.baldSale} />
            <Cursor f={x} entra={T.cursor} sale={T.encaja + 8}
              paradas={[
                {t: T.cursor, x: 1110, y: 1250},
                {t: T.cursor + 5, x: 992, y: 668, viaje: 5},
                {t: T.encaja, x: CASILLERO.x + 65, y: CASILLERO.y + 40, viaje: 9},
                {t: T.encaja + 10, x: 1040, y: 820, viaje: 7},
              ]}
              etiquetas={[{desde: 0, texto: "TÚ", tono: "violeta"}]} clics={[T.encaja]}
              lleva={{desde: T.cursor, hasta: T.encaja, dx: -65, dy: -40, nodo: (f) => <BaldosaTu x={f} tilde={T.tildeTu} />}} />
            <PildoraAnillo x={x} entra={T.pil} llena={T.lleno} sale={T.pilSale} />
            <Tarjetas20 x={x} entra={T.tarj2} inicio={INICIO} />
          </>
        } />
    </AbsoluteFill>
  );
};

const RAPIDO: [number, number][] = [[670, 681], [701, 711], [718, 724], [752, 774], [782, 792], [801, 817], [824, 828], [836, 844], [869, 874], [893, 904], [913, 918]];

export const T4: React.FC = () => {
  const g = useCurrentFrame() + INICIO;
  return (
    <AbsoluteFill style={{background: "#07040d"}}>
      <Look f={g}>
        <Desenfoque f={g} rapido={RAPIDO}>{(x) => <Escena x={x} />}</Desenfoque>
      </Look>
      {/* logo arriba de la cabeza: las mismas props que T5 (escala 1 desde 877). Vuelta 5: entra en 845 (como pide el
          guion y como lo calcula T5: 845/851) en 6 cuadros con relojEntrada: giro rotateY 25° -> 0 y desenfoque 8 -> 0 de la
          pieza, más un envoltorio propio con opacidad en 3 cuadros y escala 0,9 -> 1 (out-quad) alrededor de su centro.
          Brillo 851-861. En 923 todo vale 1 y el brillo está en reposo (d = 72 > 26): igual que T5 en 924. */}
      {g >= T.logo ? (
        <AbsoluteFill style={{opacity: cl(T.logo, T.logo + 3, g), transform: `scale(${0.9 + 0.1 * interpolate(g, [T.logo, T.logo + ENTRA_LOGO], [0, 1], {...C, easing: Easing.out(Easing.quad)})})`, transformOrigin: "540px 372px"}}>
          <LogoAgencia f={relojEntrada(g, T.logo, ENTRA_LOGO)} entra={T.logo} durEntra={ENTRA_LOGO} brillo={T.brillo} escala={camara(g).s} origen={OJO} />
        </AbsoluteFill>
      ) : null}
      <Subtitulos f={g} f0={0} dur={1205} clave={["escalar", "200", "mil", "10", "negocios", "100%"]} />
      <SonidoTramo tramo={TRAMO} />
    </AbsoluteFill>
  );
};
