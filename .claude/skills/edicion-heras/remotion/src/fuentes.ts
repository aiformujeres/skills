import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

// Las mismas fuentes que usa la skill edicion-heras. loadFont() espera a que carguen antes de renderizar.
loadFont({family: "Anton", url: staticFile("fuentes/Anton-Regular.ttf")});
loadFont({family: "Instrument Serif", url: staticFile("fuentes/InstrumentSerif-Regular.ttf"), style: "normal"});
loadFont({family: "Instrument Serif", url: staticFile("fuentes/InstrumentSerif-Italic.ttf"), style: "italic"});
loadFont({family: "Poppins", url: staticFile("fuentes/Poppins-SemiBold.ttf"), weight: "600"});
