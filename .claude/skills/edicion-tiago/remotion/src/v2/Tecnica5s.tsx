// v2 · prueba técnica de 5 s, vuelta 2 (cuadros 354-474 de la base 24): "que me ha permitido ESCALAR a más de 50
// negocios de servicios, coaching y consultoría". Armada con src/v2/comunes (mismo resultado que antes de los comunes;
// copia en Tecnica5s.tsx.antes-comunes). Capas: cuarto limpio -> ESCALAR gigante -> Persona recortada (plano abierto) ->
// tarjeta 3D que gira 360° (dorso +50 NEGOCIOS) -> íconos de vidrio -> viñeta; subtítulos fuera del desenfoque.
// Tiempos y efectos de sonido: tecnica5s.tramo.json (lo lee también scripts/v2_mezcla.py). La vuelta 3: Tecnica5sV3.tsx.
import React from "react";
import {AbsoluteFill, interpolate, useCurrentFrame} from "remotion";
import TRAMO_JSON from "./tecnica5s.tramo.json";
import {Desenfoque, IconoEnPalabra, PlanoAbierto, PlanoCompleto, Subtitulos, Tarjeta3D, Tramo, TituloGigante, Vidrio, Vineta, empujon, mitadGiro, ss, C} from "./comunes";

const TRAMO = TRAMO_JSON as Tramo;
export const F0 = TRAMO.f0;
export const DUR = TRAMO.dur;
const T = TRAMO_JSON.t;
const TT = {achica: T.achica, gira: T.gira, giraFin: T.giraFin, vuelve: T.vuelve, vuelveFin: T.vuelveFin};

const Frente: React.FC<{f: number}> = ({f}) => {
  if (f < mitadGiro(TT)) {
    return (
      <PlanoAbierto f={f} f0={F0} fondo="v2/fondo_354_474.jpg" empuje={empujon(f, T.titulo)}
        detras={<TituloGigante f={f} entra={T.titulo} rotulo="ME HA PERMITIDO" rotuloFuente="poppins" lineas={["ESCALAR"]} tamano={284} />} />
    );
  }
  const corte = f >= T.corte;
  const k = (corte ? 1.12 : 1) * (1 + (corte ? (0.01 * (f - T.corte)) / 10 : 0.06 * ss(interpolate(f, [T.vuelveFin, T.corte], [0, 1], C))));
  return <PlanoCompleto f={f} f0={F0} zoom={k} />;
};

const Dorso: React.FC = () => (
  <AbsoluteFill style={{display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 30}}>
    <Vidrio lado={250} icono="crecimiento" />
    <div style={{fontFamily: "Anton", fontSize: 330, lineHeight: 1, background: "linear-gradient(180deg,#FFFFFF,#C2A7E1)", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent"}}>+50</div>
    <div style={{fontFamily: "Poppins", fontWeight: 700, fontSize: 60, letterSpacing: "0.12em", color: "#fff"}}>NEGOCIOS</div>
    <div style={{fontFamily: "Poppins", fontWeight: 600, fontSize: 30, letterSpacing: "0.35em", color: "#C2A7E1"}}>ESCALADOS</div>
  </AbsoluteFill>
);

const ICONOS = [
  {icono: "campana", texto: "SERVICIOS", x: 190, y: 540, lado: 225, gy: 20},
  {icono: "trofeo", texto: "COACHING", x: 885, y: 470, lado: 240, gy: -20},
  {icono: "estrategia", texto: "CONSULTORÍA", x: 875, y: 1010, lado: 210, gy: -16},
];

const Todo: React.FC<{f: number}> = ({f}) => (
  <AbsoluteFill style={{background: "#05030c"}}>
    <Tarjeta3D f={f} t={TT} rotulo="MÁS DE 50 · NEGOCIOS" rotuloFuente="poppins" frente={(x) => <Frente f={x} />} dorso={() => <Dorso />} />
    <AbsoluteFill>
      {ICONOS.map((ic, i) => (
        <IconoEnPalabra key={i} f={f} entra={T.ic[i]} sale={T.icSale} i={i} {...ic} />
      ))}
    </AbsoluteFill>
    <Vineta />
  </AbsoluteFill>
);

const RAPIDO: [number, number][] = [[T.titulo - 1, T.titulo + 9], [T.achica, T.achica + 8], [T.gira, T.giraFin + 1], [T.vuelve, T.vuelveFin + 1], ...T.ic.map((t): [number, number] => [t, t + 6]), [T.icSale, T.icSale + 5]];

export const Tecnica5s: React.FC<{sinBlur?: boolean}> = ({sinBlur}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: "#05030c"}}>
      {sinBlur ? <Todo f={f} /> : <Desenfoque f={f} rapido={RAPIDO}>{(x) => <Todo f={x} />}</Desenfoque>}
      <Subtitulos f={f} f0={F0} dur={DUR} clave={["escalar", "50", "negocios", "coaching", "consultoría"]} />
    </AbsoluteFill>
  );
};
