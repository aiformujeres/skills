import {Composition} from "remotion";
import {Mitxel} from "./Mitxel";
import datos from "./datos.json";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Mitxel" component={Mitxel} durationInFrames={datos.n} fps={datos.fps} width={1080} height={1920} />
  </>
);
