import React from "react";
import {Composition} from "remotion";
import {FPS, H, W} from "../../comunes";
import {DUR, T5} from "./T5";

export const RaizT5: React.FC = () => (
  <Composition id="T5" component={T5} durationInFrames={DUR} fps={FPS} width={W} height={H} />
);
