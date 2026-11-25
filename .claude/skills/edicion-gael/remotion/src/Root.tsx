import React from "react";
import {Composition} from "remotion";
import "./fuentes";
import {Muestras3D, Solo, escenaDe} from "./Sueltas";
import {VideoEntero} from "./VideoEntero";
import {ESCENAS, TOTAL} from "./escenas3d/indice";

// Video: el video entero (VideoEntero.tsx), TOTAL cuadros de escenas3d/indice.ts, con el viaje continuo entre escenas.
// E<n>solo: cada escena sola, con su entrada y su salida propias (cuadro 0 = su inicio); ini/fin se pueden pisar por props,
// --props='{"e":5,"ini":9.9,"fin":14.6}'.
// Muestras3D: segundos sueltos de la voz, un cuadro de salida por segundo pedido, --props='{"t":[10.5,12.0]}' (con "e" fija la escena).
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Video" component={VideoEntero} durationInFrames={TOTAL} fps={30} width={1080} height={1920} />
    {ESCENAS.map((e) => (
      <Composition key={e.n} id={`E${e.n}solo`} component={Solo} durationInFrames={e.hasta - e.desde} fps={30} width={1080} height={1920}
        defaultProps={{e: e.n} as {e: number; ini?: number; fin?: number}}
        calculateMetadata={({props}) => {
          const s = escenaDe(props);
          return {durationInFrames: Math.max(1, Math.round((s.fin - s.ini) * 30))};
        }} />
    ))}
    <Composition id="Muestras3D" component={Muestras3D} durationInFrames={40} fps={30} width={1080} height={1920}
      defaultProps={{t: [10.5]} as {t: number[]; e?: number}} calculateMetadata={({props}) => ({durationInFrames: props.t.length})} />
  </>
);
