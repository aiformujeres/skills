// Comunes v2 · fuentes: las de la v1 (Anton, Poppins, Instrument Serif, Caveat) + JetBrains Mono para los rótulos.
// Uso: import "./fuentes" (ya lo importan los comunes que escriben texto). MONO = nombre de familia para CSS.
import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";
import "../../fuentes";

export const MONO = "JetBrains Mono";
if (typeof document !== "undefined") {
  for (const peso of ["500", "700"]) {
    loadFont({family: MONO, url: staticFile("v2/fuentes/JetBrainsMono.ttf"), weight: peso});
  }
}
