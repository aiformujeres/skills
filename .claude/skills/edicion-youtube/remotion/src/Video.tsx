import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import "./fuentes";
import {useFuentes} from "./fuentes";
import datosJson from "./datos.json";
import {C, TR, clamp, eInOut} from "./anim";
import {Camara} from "./Camara";
import type {Datos} from "./tipos";
import {Encabezado} from "./pizarra/Piezas";
import {Pizarra} from "./pizarra/Pizarra";
import {Laterales} from "./pizarra/Laterales";

const datos = datosJson as unknown as Datos;

// Composicion principal. Capas: fondo, encabezado, pizarras, camara, laterales, fundido final.
// Para sumar otro estilo: otra carpeta en src/<estilo>/ y elegirla aca con tema.estilo (ver SKILL.md, "Estilos").
export const Video: React.FC = () => {
  const f = useCurrentFrame();
  const listo = useFuentes();
  if (!listo) return null;
  const c = datos.camara[Math.min(f, datos.camara.length - 1)];
  const p = c[6];
  const fin = clamp((f - datos.fundido_final) / Math.max(1, datos.n - datos.fundido_final));
  return (
    <AbsoluteFill style={{background: C.fondo}}>
      {p > 0.001 && <Encabezado p={p} />}
      {datos.pizarras.map((z, i) => {
        if (f < z.ini - 2 || f > z.fin + TR) return null;
        // el contenido se va justo antes de que la camara vuelva a pantalla completa
        const vis = 1 - eInOut((f - (z.fin - 8)) / 8);
        return (
          <AbsoluteFill key={i} style={{opacity: vis}}>
            <Pizarra z={z} f={f} />
          </AbsoluteFill>
        );
      })}
      <Camara c={c} video={datos.video} relleno={datos.relleno_marco} />
      <Laterales grupos={datos.laterales} pizarras={datos.pizarras} f={f} />
      {fin > 0 && <AbsoluteFill style={{background: "#000", opacity: eInOut(fin)}} />}
    </AbsoluteFill>
  );
};
