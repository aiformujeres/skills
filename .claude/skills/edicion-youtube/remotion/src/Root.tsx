import React from "react";
import {Composition} from "remotion";
import {Video} from "./Video";
import {Catalogo, CATALOGO_N} from "./pizarra/Catalogo";
import datos from "./datos.json";

// "Video": el video entero (datos.json lo arma scripts/armar.py).
// "Catalogo": un cuadro por grafico de la pizarra, ya armado (para mirar o comparar sin renderizar el video).
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Video" component={Video} durationInFrames={datos.n} fps={datos.fps} width={1920} height={1080} />
    <Composition id="Catalogo" component={Catalogo} durationInFrames={CATALOGO_N} fps={30} width={1920} height={1080} />
  </>
);
