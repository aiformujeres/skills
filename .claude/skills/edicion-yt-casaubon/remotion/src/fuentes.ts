import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

// Letras de Manu Casaubon (spec.json "letras"): Inter variable (wght 100-900, opsz 14-32; se usa opsz 32 = Inter Display)
// para la fina (300) y la negrita (800-900), e Instrument Serif Italic para la palabra de remate de las tarjetas.
loadFont({family: "Inter", url: staticFile("fuentes/Inter.ttf"), weight: "100 900"});
loadFont({family: "Instrument Serif", url: staticFile("fuentes/InstrumentSerif-Italic.ttf"), style: "italic", weight: "400"});
