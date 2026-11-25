import {Composition} from "remotion";
import {Casaubon} from "./Casaubon";
import datos from "./datos.json";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Casaubon" component={Casaubon} durationInFrames={datos.n} fps={datos.fps} width={1080} height={1920} />
  </>
);
