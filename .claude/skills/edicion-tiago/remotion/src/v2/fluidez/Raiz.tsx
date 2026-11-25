// Prueba de fluidez a 48 cps: la técnica (Tecnica5sV3, sin tocarla) a 24 y a 48 con el envoltorio A48.
import React from "react";
import {Composition} from "remotion";
import {Tecnica5sV3, DUR} from "../Tecnica5sV3";
import {A48} from "./A48";

const Tecnica48: React.FC = () => (
  <A48>
    <Tecnica5sV3 />
  </A48>
);

export const RaizFluidez: React.FC = () => (
  <>
    <Composition id="Tecnica24" component={Tecnica5sV3} durationInFrames={DUR} fps={24} width={1080} height={1920} />
    <Composition id="Tecnica48" component={Tecnica48} durationInFrames={DUR * 2} fps={48} width={1080} height={1920} />
  </>
);
