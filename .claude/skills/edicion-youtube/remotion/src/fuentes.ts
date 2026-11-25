import {useEffect, useState} from "react";
import {cancelRender, continueRender, delayRender, staticFile} from "remotion";
import tema from "./tema.json";

// Las dos familias del tema (archivos variables: uno cubre todos los pesos). Se cargan a mano con FontFace para
// poder esperar a que esten listas antes de medir texto (medir.ts usa canvas y necesita la fuente cargada).
const cargar = (familia: string, archivo: string, pesos: string) =>
  new FontFace(familia, `url('${staticFile(archivo)}') format('truetype')`, {weight: pesos}).load().then((f) => {
    document.fonts.add(f);
  });

const F = tema.fuentes;
export const fuentesListas: Promise<unknown> =
  typeof document === "undefined"
    ? Promise.resolve()
    : Promise.all([cargar(F.titulo.familia, F.titulo.archivo, F.titulo.pesos), cargar(F.texto.familia, F.texto.archivo, F.texto.pesos)]);

// Devuelve true cuando las fuentes estan listas; hasta ese momento Remotion no saca el cuadro.
export const useFuentes = () => {
  const [h] = useState(() => delayRender("fuentes"));
  const [listo, setListo] = useState(false);
  useEffect(() => {
    fuentesListas.then(() => {
      setListo(true);
      continueRender(h);
    }).catch((e) => cancelRender(e));
  }, [h]);
  return listo;
};
