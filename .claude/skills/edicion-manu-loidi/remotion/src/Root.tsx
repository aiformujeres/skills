import {Composition} from "remotion";
import "./fuentes";
import {Loidi} from "./Loidi";
import datos from "./datos.json";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Loidi" component={Loidi} durationInFrames={datos.n} fps={60} width={1080} height={1920} />
  </>
);
