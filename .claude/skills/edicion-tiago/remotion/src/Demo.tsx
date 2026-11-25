// La Demo del kit: Persona con la cámara + el plan de estilo.ts en capas + subtítulos + sonido (solo Studio).
// Orden de capas (de atrás para adelante):
//   <Persona> (cuadro de la base 24 con la cámara y, si hay, el tinte del fondo)
//   <Camara><Graficos capa="detras"/></Camara>  palabra gigante (o tipo propio con capa "detras") detrás de la cabeza
//   <CrisRecortada>                             solo cuando hay algo detrás (es lo más caro del render)
//   <Camara><Graficos capa="frente"/></Camara>  textos y gráficos del plan (y los propios de capa "frente")
//   <Subtitulos>                                fijos en pantalla: FUERA de <Camara>
//   <Graficos capa="pantalla"/>                 tipos propios fijos en pantalla (capa "pantalla")
// El plan ya viene chequeado (pantallas.ts): si algo sale de la zona o tapa boca u ojos, no carga.
// No hace falta tocarla para un estilo nuevo: los tipos propios de estilo.ts se montan solos en su capa.
import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import {Camara} from "./camara";
import {Persona, CrisRecortada} from "./persona";
import {Graficos} from "./graficos";
import {PLAN, detras, ventana} from "./pantallas";
import {Sonido} from "./sonido";
import {Subtitulos} from "./subtitulos";

const DETRAS = PLAN.pantallas.filter(detras).map(ventana);

export const Demo: React.FC = () => {
  const f = useCurrentFrame();
  const hayDetras = DETRAS.some(([a, b]) => f >= a && f < b);
  return (
    <AbsoluteFill style={{backgroundColor: "#000"}}>
      <Persona />
      {hayDetras ? (
        <>
          <Camara>
            <Graficos elementos={PLAN.pantallas} capa="detras" />
          </Camara>
          <CrisRecortada />
        </>
      ) : null}
      <Camara>
        <Graficos elementos={PLAN.pantallas} capa="frente" />
      </Camara>
      <Graficos elementos={PLAN.pantallas} capa="pantalla" />
      {/* Tiago: los subtítulos van encima de la placa y la tarjeta (capa pantalla) */}
      <Subtitulos />
      <Sonido />
    </AbsoluteFill>
  );
};
