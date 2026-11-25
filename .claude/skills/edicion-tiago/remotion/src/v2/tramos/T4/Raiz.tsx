import React from "react";
import {Composition} from "remotion";
import {FPS, H, W} from "../../comunes";
import {DUR, T4} from "./T4";

export const RaizT4: React.FC = () => (
  <Composition id="T4" component={T4} durationInFrames={DUR} fps={FPS} width={W} height={H} />
);
