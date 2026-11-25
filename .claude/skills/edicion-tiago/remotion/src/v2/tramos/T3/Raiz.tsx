import React from "react";
import {Composition} from "remotion";
import {FPS, H, W} from "../../comunes";
import {DUR, T3} from "./T3";

export const RaizT3: React.FC = () => (
  <Composition id="T3" component={T3} durationInFrames={DUR} fps={FPS} width={W} height={H} />
);
