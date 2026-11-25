import {Composition} from "remotion";
import {Estilo} from "./Estilo";
import datos from "./datos.json";

// YouTube horizontal: 1920x1080 a la cadencia del crudo (datos.fps, de cortes.json; nunca 30 fijo: 19/10/26).
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Estilo" component={Estilo} durationInFrames={datos.n} fps={datos.fps} width={1920} height={1080} />
  </>
);
