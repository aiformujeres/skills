import React from "react";
import {AbsoluteFill, Composition, Sequence} from "remotion";
import {FPS, H, W} from "../../base";
import {PRUEBA, PruebaPanel, PanelAgencia, INICIO as IP} from "./Panel";
import {A48} from "../fluidez/A48";
import {T1, INICIO as I1, DUR as D1} from "../tramos/T1/T1";
import {Tecnica5sV3} from "../Tecnica5sV3";

// vuelta 5 (control): la unión real T1 -> panel -> técnica en 178-380, igual que el ensamble (src/v2/ensamble/V2.tsx), a 48 cps
// con el envoltorio A48. Sirve para medir con saltos.py los medios cuadros y mirar los empalmes 204 y 356|357.
const TEC_F0 = 354;
const TEC_DESDE = 357;
const Union: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: "#000"}}>
    <Sequence from={I1 - PRUEBA.desde} durationInFrames={D1}>
      <T1 />
    </Sequence>
    <Sequence from={IP - PRUEBA.desde} durationInFrames={TEC_DESDE - IP}>
      <PanelAgencia />
    </Sequence>
    <Sequence from={TEC_DESDE - PRUEBA.desde}>
      <Sequence from={TEC_F0 - TEC_DESDE}>
        <Tecnica5sV3 />
      </Sequence>
    </Sequence>
  </AbsoluteFill>
);
const Union48: React.FC = () => (
  <A48>
    <Union />
  </A48>
);

export const RaizPanel: React.FC = () => (
  <>
    <Composition id="Panel" component={PruebaPanel} durationInFrames={PRUEBA.dur} fps={FPS} width={W} height={H} />
    <Composition id="Union48" component={Union48} durationInFrames={PRUEBA.dur * 2} fps={FPS * 2} width={W} height={H} />
  </>
);
