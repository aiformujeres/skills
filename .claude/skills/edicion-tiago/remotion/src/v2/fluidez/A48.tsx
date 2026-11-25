// Envoltorio "48 cps con reloj de 24" (03/10/26, prueba de fluidez). La composición corre a 48 cps; todo lo que va
// adentro ve un reloj de 24: useCurrentFrame() = c48/2 - 0,25 (fraccionario), useVideoConfig().fps = 24 y la duración a
// la mitad. Así los tramos y comunes no se reescriben: los <Sequence from> y las curvas siguen en cuadros de 24, y los
// gráficos se calculan 48 veces por segundo.
// El -0,25: todo Math.round() del árbol (n4 de comunes: cuadro/NNNN.jpg; grano) da floor(c48/2), o sea Persona repite cada
// cuadro real dos veces, parejo; y las muestras del Desenfoque (f ± 0,22) nunca cruzan el .5, así no mezclan dos
// cuadros del crudo. El primer cuadro de 48 se fija en 0 (si no, los <Sequence from={0}> no se ven en c48 = 0).
// Usa contextos internos de Remotion 4.0.530 (Internals.TimelineContext y Internals.CompositionManager).
import React, {useContext, useMemo} from "react";
import {Internals, useCurrentFrame} from "remotion";

export const A48: React.FC<{children: React.ReactNode; desfase?: number}> = ({children, desfase = 0.25}) => {
  const c48 = useCurrentFrame();
  const I = Internals as any;
  const tl = I.useTimelineContext();
  const cm = useContext(I.CompositionManager) as any;
  const video = I.useVideo();
  const f = Math.max(0, c48 / 2 - desfase);
  const cm24 = useMemo(() => {
    const base = cm.currentCompositionMetadata ?? video;
    return {...cm, currentCompositionMetadata: {...base, fps: video.fps / 2, durationInFrames: Math.ceil(video.durationInFrames / 2)}};
  }, [cm, video]);
  const tl24 = useMemo(() => ({...tl, frame: {...tl.frame, [video.id]: f}}), [tl, video.id, f]);
  return (
    <I.CompositionManager.Provider value={cm24}>
      <I.TimelineContext.Provider value={tl24}>{children}</I.TimelineContext.Provider>
    </I.CompositionManager.Provider>
  );
};
