// T1 · gancho y dolor (B/N) → promesa. Cuadros globales 0-203 (E01-E05). Tiempos y efectos: T1.tramo.json.
// E01 pantalla completa dentro de 4 láminas de vidrio (SET, PERSONA, ÍCONOS, TEXTO) que se cierran en 30-39 con pasada
// de cámara 1,072 → 1,058; E02 alejamiento a plano abierto + B/N + ventana del administrador detrás de la cabeza;
// E03 tarjetas grises que vuelan y actúan con el cursor TÚ; E04 golpe de 1 cuadro y vuelve el color, TÚ → AGENCIA,
// las tarjetas giran a violeta y salen a cámara; E05 videollamadas + CLIENTES gigante detrás de la cabeza y empuje a
// pantalla completa para empalmar con el cuadro 204 (panel, plano completo sin luces).
import React from "react";
import {AbsoluteFill, Easing, useCurrentFrame} from "remotion";
import {Desenfoque, Look, SonidoTramo, Subtitulos, Tramo} from "../../comunes";
import {Cursor} from "../compartidos/Cursor";
import {Laminas, laminasAbiertas} from "../compartidos/Laminas";
import {CapaCris, CapaSet, OJO} from "./plano";
import {Iconos, Tarjetas, Ventana, Videollamadas, cl} from "./piezas";
import {TituloGiganteMascara} from "./titulo";
import TRAMO_JSON from "./T1.tramo.json";
import {ACH} from "./achique";

const TRAMO = TRAMO_JSON as Tramo;
export const INICIO = TRAMO.f0;
export const DUR = TRAMO.dur;
const T = TRAMO_JSON.t;

const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const INOUT = Easing.bezier(0.65, 0, 0.35, 1);
const CLAVE = ["anuncios", "tú", "yo", "clientes"];

const SINE = (x: number) => 0.5 - 0.5 * Math.cos(Math.PI * cl(x));

/** vuelta 3 (fluidez): deriva propia de 1,5 %/s desde el cuadro 0 (como derivaCamara de comunes, que vale 0 antes
 *  de 204), que vuelve a 0 con INOUT en cada ventana [a, b] mientras la nueva arranca en a (a = b: de golpe). */
const DER = 0.015 / 24;
// vuelta 11: sin el reinicio de 137 (bajaba 3,3 % en el mismo cuadro del golpe y lo dejaba en +0,96 %): la deriva sigue a través del golpe
// y la vuelta de 170-178 pasa a 168-180: ahora devuelve deriva 5,4 % + golpe 3,4 % (antes 5,6 % en 8): pico ~0,9 %/cuadro a 48, como antes
const VUELTAS: [number, number][] = [[30, 39], [43, 53], [84, 92], [168, 180]];
const deriva = (g: number) => {
  let d0 = 0;
  let a0 = 0;
  let b0 = 0;
  const valor = (x: number) => DER * (x - a0) + (b0 > a0 ? d0 * (1 - INOUT(cl((x - a0) / (b0 - a0)))) : 0);
  for (const [a, b] of VUELTAS) {
    if (g < a) break;
    d0 = valor(a - 1e-6);
    a0 = a;
    b0 = b;
  }
  return Math.max(0, valor(g));
};

/** cámara antes de la salida: zL = láminas + alejamiento; golpe 137 (se reinicia la deriva en el mismo cuadro) que
 *  vuelve con la deriva en 170-178; empujón de CLIENTES en 189. S = escala del cuadro (SN 1,185 = completo;
 *  1,07 = abierto, apoyado abajo como el PlanoAbierto de comunes). */
const zLam = (g: number) => 0.072 * INOUT(cl((g - T.cierra[0]) / (T.cierra[1] - T.cierra[0]))) - 0.014 * OUT(cl((g - T.cierra[1]) / 4)) - 0.058 * INOUT(cl((g - T.aleja) / 10));
const S_PC = 1.185;
const escalaS = (g: number) => S_PC - 0.115 * INOUT(cl((g - T.aleja) / 10)) + 0.115 * SINE((g - (T.aPC)) / 6);
const zAntes = (g: number) => {
  // vuelta 5 (crítica 4): empujón de +4 % en 7 cuadros con OUT de seno (pico 0,9 %/cuadro, termina con velocidad 0); la salida
  // (Hermite desde 195) sigue su velocidad: 200,5-204 no cambia y el empalme con el panel queda igual.
  const emp = 0.04 * Math.sin((Math.PI / 2) * cl((g - T.titulo) / 7));
  return 1 + zLam(g) + deriva(g) + emp;
};

/** vuelta 11 (crítica v10, arreglo 1): golpe de 137 como el de Tiago (05b 3,333: +4,63 % en 1 cuadro, asienta -0,80 -0,30
 *  -0,05 -0,05 -0,02 y queda en ~+3,4 %). Un solo transform sobre toda la escena (cuarto, Persona, ventana, tarjetas y cursor; el
 *  subtítulo no): salta a ~1,046 en 137 (un cuadro de 24: entre c274 y c275 a 48) y asienta en 1,034 en 5,5 cuadros con OUT;
 *  como la deriva ya no se reinicia en 137, después del asiento sigue la deriva (no frena en seco). Vuelve en 168-180 con la deriva. */
const GOLPE = {pico: 0.049, queda: 0.034, asienta: 5.5, vuelve: [168, 180]}; // pico 0,049: con el desenfoque (137,03-137,47) c275 queda en +4,6 %
export const golpe137 = (g: number) =>
  g < T.golpe ? 1 : 1 + (GOLPE.queda + (GOLPE.pico - GOLPE.queda) * (1 - OUT(cl((g - T.golpe) / GOLPE.asienta)))) * (1 - INOUT(cl((g - GOLPE.vuelve[0]) / (GOLPE.vuelve[1] - GOLPE.vuelve[0]))));

/** salida 195-204 (empalme con el panel): E = (S/1,185)·Z = cuánto se ve el cuadro respecto de pantalla completa.
 *  Hermite: 195 (E y velocidad de antes) -> 200,5 (1,038, vel 0) -> 204 (1,0, vel -1,9 %/cuadro): llega a PC
 *  alejándose y el panel sigue alejando. */
const SAL0 = 195;
const SAL1 = 200.5;
const SAL2 = 204;
const hermite = (h: number, p0: number, m0: number, p1: number, m1: number) => {
  const h2 = h * h;
  const h3 = h2 * h;
  return (2 * h3 - 3 * h2 + 1) * p0 + (h3 - 2 * h2 + h) * m0 + (-2 * h3 + 3 * h2) * p1 + (h3 - h2) * m1;
};
const eAntes = (g: number) => (escalaS(g) / S_PC) * zAntes(g);
const E0 = eAntes(SAL0);
const V0 = (eAntes(SAL0 + 0.01) - eAntes(SAL0 - 0.01)) / 0.02;
const eSalida = (g: number) => {
  if (g <= SAL1) return hermite((g - SAL0) / (SAL1 - SAL0), E0, V0 * (SAL1 - SAL0), 1.038, 0);
  if (g <= SAL2) return hermite((g - SAL1) / (SAL2 - SAL1), 1.038, 0, 1.0, ACH.v0 * (SAL2 - SAL1)); // vuelta 11: ACH.v0 = la velocidad con la que sigue el panel (achique.ts)
  return 1.0 + ACH.v0 * (g - SAL2);
};

export const camara = (g: number) => {
  const zL = zLam(g);
  const S = escalaS(g);
  const Z = g < SAL0 ? zAntes(g) : (eSalida(g) * S_PC) / S;
  return {Z, S, zL, bn: cl((g - T.bn) / 4) * (1 - cl((g - T.golpe) / 5))};
};

const CURSOR = {
  paradas: [
    {t: 86, x: 1090, y: 1180},
    {t: 91, x: 215, y: 790, viaje: 6},
    {t: 104, x: 812, y: 782, viaje: 6},
    {t: 114, x: 925, y: 790, viaje: 9, arco: 6},
    {t: 120, x: 545, y: 375, viaje: 6},
    {t: 132, x: 585, y: 455, viaje: 8},
    {t: 171, x: 1180, y: 170, viaje: 6},
  ],
  etiquetas: [
    {desde: -1000, texto: "TÚ", tono: "gris" as const},
    {desde: T.agencia, texto: "AGENCIA", tono: "violeta" as const},
  ],
};

// vuelta 2: el plano natural apoya el cuadro abajo (cabeza ~47 px más abajo que en la vuelta 1) y además se baja ~30 px
// para que el pelo tape ~28 % de las letras, como el gigante de Tiago.
const TOP_CLIENTES = 375;

const Escena: React.FC<{g: number}> = ({g}) => {
  const c = camara(g);
  const abiertas = laminasAbiertas(g, [T.abre[0], T.abre[1]], [T.cierra[0], T.cierra[1]]);
  // recorte de Persona solo cuando algo va detrás de la cabeza (o las láminas están separadas)
  const ver = abiertas > 0.001 || (g >= T.ventana && g <= T.golpe + 7) || g >= T.titulo;
  const kD = 1 + 1.15 * c.zL + 0.35 * (c.Z - 1 - c.zL);
  const detras = (
    <>
      <Ventana f={g} entra={T.ventana} enciende={T.borrador} sale={T.golpe} atras={T.atras} />
      <TituloGiganteMascara f={g} entra={T.titulo} sale={T.tituloSale} rotulo="TÚ DEDÍCATE A TUS" lineas={["CLIENTES"]} tamano={270} top={TOP_CLIENTES} />
    </>
  );
  const delante = (
    <div style={{position: "absolute", inset: 0, transform: `scale(${kD})`, transformOrigin: `${OJO.x}px ${OJO.y}px`}}>
      <Iconos f={g} entra={T.ic} sale={T.icSale} />
      <Tarjetas f={g} T={T} />
      <Videollamadas f={g} entra={T.vc} sale={T.aPC} />
      <Cursor f={g} entra={T.guion} sale={167} paradas={CURSOR.paradas} etiquetas={CURSOR.etiquetas} clics={[T.arrastra, T.clicPub, T.agencia]} realce={[{desde: T.tu, hasta: T.agencia + 6, escala: 1.4}]} />
    </div>
  );
  const G = golpe137(g);
  return (
    <AbsoluteFill style={{background: "#07040d"}}>
      <AbsoluteFill style={G !== 1 ? {transform: `scale(${G})`, transformOrigin: `${OJO.x}px ${OJO.y}px`} : undefined}>
      <Laminas
        f={g}
        abre={[T.abre[0], T.abre[1]]}
        cierra={[T.cierra[0], T.cierra[1]]}
        // vuelta 2: más giro y separación, láminas en vertical (como 02 2,0 s de Tiago)
        giro={{y: 28, x: 7}}
        separacion={200}
        marco={{x: 80, y: 230, w: 920, h: 1180, radio: 40}}
        capas={[
          {rotulo: "SET", contenido: <CapaSet g={g} Z={c.Z} S={c.S} bn={c.bn} relleno={cl(abiertas / 0.15)} detras={detras} />, vidrio: 0},
          {rotulo: "PERSONA", contenido: <CapaCris g={g} Z={c.Z} S={c.S} bn={c.bn} ver={ver} />, paralaje: 1.2},
          {rotulo: "ÍCONOS", contenido: delante, paralaje: 1.6, vidrio: 0.5},
          {rotulo: "TEXTO", contenido: g < T.cierra[1] ? <Subtitulos f={g} f0={0} dur={1205} clave={CLAVE} /> : null, paralaje: 1.35, vidrio: 0.5},
        ]}
      />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const RAPIDO: [number, number][] = [
  ...T.ic.map((t): [number, number] => [t, t + 5]),
  [T.cierra[0] - 1, T.cierra[1] + 1],
  [T.icSale, T.icSale + 6],
  [T.aleja, T.aleja + 9],
  [T.ventana, T.ventana + 5],
  [T.guion, T.guion + 5],
  [T.edicion - 4, T.edicion + 5],
  [T.publicar - 4, T.publicar + 5],
  [T.golpe - 1, T.golpe + 7],
  [T.gira[0], T.salen[2] + 5],
  [T.vc[0], T.vc[2] + 3],
  [T.titulo - 1, DUR - 1],
];

export const T1: React.FC = () => {
  const g = useCurrentFrame() + INICIO;
  // subtítulo: se apaga 185-189 (CLIENTES dice la palabra) y vuelve 199-203 subiendo 12 px (el panel en 204 ya lo muestra)
  const vuelve = OUT(cl((g - 199) / 4));
  const apaga = g < 199 ? 1 - cl((g - 185) / 4) : vuelve;
  return (
    <AbsoluteFill style={{background: "#07040d"}}>
      <Look f={g}>
        <Desenfoque f={g} rapido={RAPIDO}>{(x) => <Escena g={x} />}</Desenfoque>
      </Look>
      {g >= T.cierra[1] && apaga > 0 ? (
        <div style={{position: "absolute", inset: 0, opacity: apaga, transform: g >= 199 ? `translateY(${12 * (1 - vuelve)}px)` : undefined}}>
          <Subtitulos f={g} f0={0} dur={1205} clave={CLAVE} />
        </div>
      ) : null}
      <SonidoTramo tramo={TRAMO} />
    </AbsoluteFill>
  );
};
