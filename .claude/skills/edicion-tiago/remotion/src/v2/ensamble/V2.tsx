// Ensamble de la v2: los 6 tramos en cuadros globales (base 24, 1235 cuadros = 51,46 s; vuelta 9: antes 1210, la placa
// final dura 32 cuadros después del boom de 1203).
// Cada tramo trabaja en cuadro global (useCurrentFrame() + INICIO), salvo la técnica, que trabaja en local desde 354.
// El sonido no va acá: se mezcla aparte con scripts/v2_sonido_total.py + scripts/v2_mezcla_tramo.py.
import React from "react";
import {AbsoluteFill, Sequence} from "remotion";
import {T1, INICIO as I1, DUR as D1} from "../tramos/T1/T1";
import {PanelAgencia, INICIO as IP} from "../panel/Panel";
import {Tecnica5sV3} from "../Tecnica5sV3";
import {T3, INICIO as I3, DUR as D3} from "../tramos/T3/T3";
import {T4, INICIO as I4, DUR as D4} from "../tramos/T4/T4";
import {T5, INICIO as I5, DUR as D5} from "../tramos/T5/T5";

export const TOTAL = 1235;
const TEC_F0 = 354; // la técnica cuenta sus cuadros desde 354
const TEC_DESDE = 357; // el panel aterriza en el encuadre de la técnica en 356 -> 357
const TEC_HASTA = 464; // arranca T3

export const V2: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: "#000"}}>
    <Sequence from={I1} durationInFrames={D1}>
      <T1 />
    </Sequence>
    <Sequence from={IP} durationInFrames={TEC_DESDE - IP}>
      <PanelAgencia />
    </Sequence>
    <Sequence from={TEC_DESDE} durationInFrames={TEC_HASTA - TEC_DESDE}>
      <Sequence from={TEC_F0 - TEC_DESDE}>
        <Tecnica5sV3 />
      </Sequence>
    </Sequence>
    <Sequence from={I3} durationInFrames={D3}>
      <T3 />
    </Sequence>
    <Sequence from={I4} durationInFrames={D4}>
      <T4 />
    </Sequence>
    <Sequence from={I5} durationInFrames={Math.min(D5, TOTAL - I5)}>
      <T5 />
    </Sequence>
  </AbsoluteFill>
);
