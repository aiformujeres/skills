// Sonido para escuchar en Studio: voz, música según HOOK_CON_MUSICA y los efectos del plan. Va una vez en la Demo:
// <Sonido />. En el render no monta nada: scripts/render.sh renderiza --muted y el audio de la entrega lo arma
// scripts/mezcla.py (fundidos de la música en cada entrada y salida, -14 LUFS / -1 dBTP). En Studio la música suena
// tal cual, sin esos fundidos.
import React, {useMemo} from "react";
import {Audio} from "@remotion/media";
import {Sequence, getRemotionEnvironment, staticFile} from "remotion";
import {FPS, cuadro} from "./base";
import {SONIDO} from "./estilo";
import {MEDIDAS, VOZ, efectos, musica} from "./exportar";

const lineal = (db: number) => Math.pow(10, db / 20);

export const Sonido: React.FC = () => {
  const {isStudio} = getRemotionEnvironment();
  const fx = useMemo(() => (isStudio ? efectos() : []), [isStudio]);
  if (!isStudio) return null;
  return (
    <>
      <Audio src={staticFile(VOZ)} />
      <Audio src={staticFile(musica())} volume={lineal(SONIDO.musicaDb)} />
      {fx.map((e, i) => (
        <Sequence key={i} from={cuadro(e.t)} layout="none" name={`sfx ${e.sfx}`}>
          <Audio src={staticFile(e.archivo)} trimBefore={Math.round(e.desde * FPS)} volume={lineal(e.db - MEDIDAS.sfx[e.sfx].pico_db)} />
        </Sequence>
      ))}
    </>
  );
};
