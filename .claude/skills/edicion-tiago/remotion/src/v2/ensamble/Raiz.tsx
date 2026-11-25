import React from "react";
import {Composition} from "remotion";
import {FPS, H, W} from "../comunes";
import {A48} from "../fluidez/A48";
import {TOTAL, V2} from "./V2";

// V2-48: el mismo video a 48 cps (los tramos siguen contando en cuadros de 24; Persona repite cada cuadro real 2 veces).
const V2_48: React.FC = () => (
  <A48>
    <V2 />
  </A48>
);

export const RaizV2: React.FC = () => (
  <>
    <Composition id="V2" component={V2} durationInFrames={TOTAL} fps={FPS} width={W} height={H} />
    <Composition id="V2-48" component={V2_48} durationInFrames={TOTAL * 2} fps={FPS * 2} width={W} height={H} />
  </>
);
