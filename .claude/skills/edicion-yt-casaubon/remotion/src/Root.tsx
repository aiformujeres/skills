import {Composition} from "remotion";
import {Estilo} from "./Estilo";
import datos from "./datos.json";

// YouTube horizontal: 1920x1080 a 30 cps (datos.json lo escribe plan.py de cada video).
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Estilo" component={Estilo} durationInFrames={datos.n} fps={datos.fps} width={1920} height={1080} />
  </>
);
