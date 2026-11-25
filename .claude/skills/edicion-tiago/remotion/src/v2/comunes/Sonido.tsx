// Comunes v2 · Efectos de sonido atados al cuadro. El .tramo.json de cada tramo dice en qué tiempo (t) cae cada efecto
// ("en": "titulo" o "ic.1" o un número, "mas": cuadros de corrimiento) y a cuántos dB queda su PICO. La composición y
// scripts/v2_mezcla.py leen el mismo json: si se mueve un tiempo en t, se mueven la animación y el sonido juntos.
// El pico de cada efecto (sonido_medidas.json, medir_sfx.py) cae justo en su cuadro.
// Uso: <SonidoTramo tramo={TRAMO} />  (solo suena en Studio, para revisar; el render va --muted y la mezcla final la
//      hace: ~/.local/share/demucs-venv/bin/python scripts/v2_mezcla.py src/v2/<tramo>.tramo.json mudo.mp4 salida.mp4)
// Efectos disponibles (public/sfx): ver LEEME.md.
import React from "react";
import {Audio} from "@remotion/media";
import {Sequence, getRemotionEnvironment, staticFile} from "remotion";
import medidas from "../../sonido_medidas.json";
import {FPS, Tramo, cuandoEs} from "./base";

const MED = (medidas as unknown as {sfx: Record<string, {pico_s: number; pico_db: number}>}).sfx;

/** efectos del tramo con su cuadro local y su ganancia (dB a sumar al archivo) */
export const efectosDelTramo = (tramo: Tramo) =>
  tramo.efectos.map((e) => {
    const m = MED[e.sfx];
    if (!m) throw new Error(`sfx desconocido: ${e.sfx}`);
    const f = cuandoEs(tramo, e.en, e.mas ?? 0);
    return {f, sfx: e.sfx, ganancia: e.db - m.pico_db, desde: f - Math.round(m.pico_s * FPS)};
  });

export const SonidoTramo: React.FC<{tramo: Tramo; voz?: boolean}> = ({tramo, voz = true}) => {
  if (!getRemotionEnvironment().isStudio) return null;
  return (
    <>
      {voz ? <Audio src={staticFile("base24/voz.wav")} trimBefore={tramo.f0} /> : null}
      {efectosDelTramo(tramo).map((e, i) => (
        <Sequence key={i} from={Math.max(0, e.desde)} layout="none">
          <Audio src={staticFile(`sfx/${e.sfx}.mp3`)} trimBefore={Math.max(0, -e.desde)} volume={10 ** (e.ganancia / 20)} />
        </Sequence>
      ))}
    </>
  );
};
