// Composiciones: Demo (la entrega) y Guia (la Demo con la zona segura y la cara marcadas, para revisar en Studio).
import React from "react";
import {Composition} from "remotion";
import {DURACION, FPS, H, W} from "./base";
import {Demo} from "./Demo";
import {Guia} from "./zona";
import {DUR as DUR_T5, Tecnica5s} from "./v2/Tecnica5s";
import {DUR as DUR_T5V3, Tecnica5sV3} from "./v2/Tecnica5sV3";

const DemoConGuia: React.FC = () => (
  <Guia>
    <Demo />
  </Guia>
);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Demo" component={Demo} durationInFrames={DURACION} fps={FPS} width={W} height={H} />
    <Composition id="Guia" component={DemoConGuia} durationInFrames={DURACION} fps={FPS} width={W} height={H} />
    <Composition id="Tecnica5s" component={Tecnica5s} durationInFrames={DUR_T5} fps={FPS} width={W} height={H} />
    <Composition id="Tecnica5sSinBlur" component={Tecnica5s} defaultProps={{sinBlur: true}} durationInFrames={DUR_T5} fps={FPS} width={W} height={H} />
    <Composition id="Tecnica5sV3" component={Tecnica5sV3} durationInFrames={DUR_T5V3} fps={FPS} width={W} height={H} />
    <Composition id="Tecnica5sV3SinBlur" component={Tecnica5sV3} defaultProps={{sinBlur: true}} durationInFrames={DUR_T5V3} fps={FPS} width={W} height={H} />
  </>
);
