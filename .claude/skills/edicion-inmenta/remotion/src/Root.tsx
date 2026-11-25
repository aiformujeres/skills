import {Composition} from "remotion";
import "./fuentes";
import {Inmenta} from "./Inmenta";
import {FPS, N} from "./datos";

export const RemotionRoot: React.FC = () => (
  <Composition id="Inmenta" component={Inmenta} durationInFrames={N} fps={FPS} width={1080} height={1920} />
);
