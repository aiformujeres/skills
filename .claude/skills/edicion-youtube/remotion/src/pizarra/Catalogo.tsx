import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import tema from "../tema.json";
import {useFuentes} from "../fuentes";
import {C, FX, T} from "../anim";
import type {Pz} from "../tipos";
import {Encabezado} from "./Piezas";
import {Pizarra} from "./Pizarra";
import catalogo from "./catalogo.json";

// Un cuadro por grafico, ya armado, con un marco gris en lugar del presentador (no necesita video).
// Sirve para ver de un vistazo que hay disponible y para revisar tamaños: scripts/hoja_stills.py <T> hoja.jpg --comp Catalogo
const PZ = catalogo.pizarras as unknown as Pz[];
export const CATALOGO_N = PZ.length;
const M = tema.marco;

export const Catalogo: React.FC = () => {
  const f = useCurrentFrame();
  const listo = useFuentes();
  if (!listo) return null;
  const z = PZ[Math.min(f, PZ.length - 1)];
  return (
    <AbsoluteFill style={{background: C.fondo}}>
      <Encabezado p={1} />
      <Pizarra z={z} f={1000} />
      <div style={{position: "absolute", left: M.x, top: M.y, width: M.w, height: M.h, borderRadius: M.radio,
        background: "linear-gradient(160deg, #3a3f47, #1f2227)", boxShadow: "0 28px 70px rgba(35,39,46,0.26)",
        display: "flex", alignItems: "center", justifyContent: "center", color: "#9aa0a8", fontFamily: FX, fontSize: T.etiqueta,
        letterSpacing: 3, textTransform: "uppercase"}}>presentador</div>
      <div style={{position: "absolute", left: 24, bottom: 18, fontFamily: FX, fontWeight: 700, fontSize: 26, color: "#c0392b"}}>
        {`grafico: ${z.grafico?.tipo ?? "-"}`}</div>
    </AbsoluteFill>
  );
};
