import React from "react";
import tema from "../tema.json";
import {FAM_T, PESO_T, T, TR} from "../anim";
import {ajustar, medirFrase} from "../medir";
import type {Area, Grafico, Pz} from "../tipos";
import {Frase, Kicker, Titulo} from "./Piezas";
import {Flujo} from "./Flujo";
import {Barras} from "./Barras";
import {Numero} from "./Numero";
import {Fichas} from "./Fichas";
import {Lista} from "./Lista";
import {Comparacion} from "./Comparacion";
import {Cita} from "./Cita";

const P = tema.pizarra;

// Graficos disponibles (tipo en el plan -> componente). Cada uno se acomoda solo dentro del area libre que le pasa la
// pizarra (debajo del titulo y arriba del remate), midiendo sus textos. Para sumar uno: componente nuevo + linea aca
// + su ficha en estilos/pizarra/graficos.md + su chequeo en armar.py (MEDIDAS).
export const GRAFICOS: Record<string, React.FC<{g: Grafico; f: number; A: Area}>> = {
  flujo: Flujo, barras: Barras, numero: Numero, fichas: Fichas, lista: Lista, comparacion: Comparacion, cita: Cita,
};

// cuando entran kicker y titulo: con la transicion, para que la pizarra nunca quede vacia
export const cabecera = (ini: number) => ({fk: ini + Math.round(TR * 0.25), ft: ini + Math.round(TR * 0.45)});

// area libre para el grafico (la usan Pizarra y el catalogo)
export const areaDe = (z: Pz) => {
  const W = P.der - P.izq;
  let arriba = P.kicker_y + T.etiqueta * 1.3;
  let tamT = T.titulo;
  if (z.titulo?.length) {
    tamT = ajustar(z.titulo, W, {familia: FAM_T, peso: PESO_T, mayus: true, espaciado: 0.5}, T.titulo, T.titulo_min);
    arriba = P.titulo_y + z.titulo.length * tamT * 1.04;
  } else if (z.encabezado === "laterales") {
    arriba = P.titulo_y + tema.laterales.fila_alto;
  }
  let abajo = P.abajo;
  let rem: {tam: number; lineas: number[][]; y: number} | null = null;
  if (z.remate?.palabras?.length) {
    const m = medirFrase(z.remate.palabras.map((p) => p[0]), W, {familia: FAM_T, peso: PESO_T, mayus: true},
      T.remate, T.remate_min, 2, T.remate * 1.12 * 2);
    const alto = m.lineas.length * m.tam * 1.12;
    rem = {...m, y: P.abajo - alto};
    abajo = rem.y - P.separacion * 0.8;
  }
  const A: Area = {x: P.izq, y: arriba + P.separacion, w: W, h: abajo - arriba - P.separacion};
  return {A, tamT, rem};
};

export const Pizarra: React.FC<{z: Pz; f: number}> = ({z, f}) => {
  const {fk, ft} = cabecera(z.ini);
  const {A, tamT, rem} = areaDe(z);
  const G = z.grafico ? GRAFICOS[z.grafico.tipo] : undefined;
  return (
    <>
      {z.kicker && <Kicker texto={z.kicker} f={f} f0={fk} />}
      {z.titulo?.length ? <Titulo lineas={z.titulo} f={f} f0={ft} tam={tamT} /> : null}
      {G && z.grafico && <G g={z.grafico} f={f} A={A} />}
      {rem && z.remate && (
        <Frase palabras={z.remate.palabras} lineas={rem.lineas} acento_desde={z.remate.acento_desde} x={P.izq} y={rem.y}
          tam={rem.tam} f={f} />
      )}
    </>
  );
};
