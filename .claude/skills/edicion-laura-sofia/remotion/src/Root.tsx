import {Composition} from "remotion";
import {Estilo} from "./Estilo";
import datos from "./datos.json";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Estilo" component={Estilo} durationInFrames={datos.n} fps={datos.fps} width={1080} height={1920} />
  </>
);
