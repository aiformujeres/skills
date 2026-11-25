// Sueltas: para ver escenas sin renderizar el video entero (el video entero está en VideoEntero.tsx).
// Solo: una escena sola, con su entrada y su salida propias (composiciones E<n>solo; cuadro 0 = su inicio).
// Muestras3D: segundos sueltos de la voz, uno por cuadro de salida, cada uno en la escena que le toca.
import React from "react";
import {useCurrentFrame} from "remotion";
import {TiempoCtx} from "./kit3d";
import {ESCENAS} from "./escenas3d/indice";

// una escena sola; ini/fin se pueden pisar por props (por ejemplo para comparar con un render viejo)
export type PropsSolo = {e: number; ini?: number; fin?: number};
export const escenaDe = (p: PropsSolo) => {
  const e = ESCENAS.find((q) => q.n === p.e) ?? ESCENAS[0];
  return {...e, ini: p.ini ?? e.ini, fin: p.fin ?? e.fin};
};
export const Solo: React.FC<PropsSolo> = (p) => {
  const e = escenaDe(p);
  return <e.comp ini={e.ini} fin={e.fin} entra={e.entra} sale={e.sale} />;
};

// muestras: un segundo de la voz por cuadro de salida, de la escena que corresponde a cada segundo
// (--props='{"t":[10.5,11.2]}'; con "e" fija la escena aunque el segundo caiga fuera)
export const Muestras3D: React.FC<{t: number[]; e?: number}> = ({t, e}) => {
  const f = useCurrentFrame();
  const s = t[Math.min(f, t.length - 1)];
  const esc = (e ? ESCENAS.find((q) => q.n === e) : ESCENAS.find((q) => s < q.fin)) ?? ESCENAS[ESCENAS.length - 1];
  return (
    <TiempoCtx.Provider value={s}>
      <esc.comp ini={esc.ini} fin={esc.fin} entra={esc.entra} sale={esc.sale} />
    </TiempoCtx.Provider>
  );
};
