import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

// Las letras de inmenta: grotesca negra ancha (Archivo Black), serif cursiva de alto contraste (DM Serif Display
// Italic) y manuscrita monolínea (Sacramento). Las tres de Google, libres para pauta.
loadFont({family: "Archivo Black", url: staticFile("fuentes/ArchivoBlack-Regular.ttf")});
loadFont({family: "DM Serif Display", url: staticFile("fuentes/DMSerifDisplay-Italic.ttf"), style: "italic"});
loadFont({family: "Sacramento", url: staticFile("fuentes/Sacramento-Regular.ttf")});
// v2: el complemento en serif fina (el del 04 y el 08 de inmenta)
loadFont({family: "Instrument Serif", url: staticFile("fuentes/InstrumentSerif-Italic.ttf"), style: "italic"});
