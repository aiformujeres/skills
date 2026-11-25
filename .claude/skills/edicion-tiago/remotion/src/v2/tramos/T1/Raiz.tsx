import React from "react";
import {Composition} from "remotion";
import {FPS, H, W} from "../../comunes";
import {DUR, T1} from "./T1";

export const Raiz: React.FC = () => <Composition id="T1" component={T1} durationInFrames={DUR} fps={FPS} width={W} height={H} />;
