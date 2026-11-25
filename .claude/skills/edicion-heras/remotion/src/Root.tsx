import {CalculateMetadataFunction, Composition} from "remotion";
import {FPS, Graficos} from "./Graficos";
import {Props} from "./datos";

// La duracion sale de los datos de cada video (--props=graficos.json)
const calcular: CalculateMetadataFunction<Props> = ({props}) => ({
  durationInFrames: Math.max(1, Math.round(props.duracion * FPS)),
});

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Graficos"
      component={Graficos}
      durationInFrames={30}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{duracion: 1, elementos: [], subtitulos: []} as Props}
      calculateMetadata={calcular}
    />
  );
};
