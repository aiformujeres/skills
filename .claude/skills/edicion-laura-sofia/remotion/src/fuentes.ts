import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

// Laura Sofía: Helvetica Neue Bold en subtítulo y placas (medido 19/10/26 en 8 reels del formato A). Sacada de la del
// sistema (/System/Library/Fonts/HelveticaNeue.ttc) con fontTools. Poppins queda por si otro recurso la usa.
loadFont({family: "HelveticaNeue", url: staticFile("fuentes/HelveticaNeueBold.ttf"), weight: "700"});
loadFont({family: "HelveticaNeue", url: staticFile("fuentes/HelveticaNeueMedium.ttf"), weight: "500"});
loadFont({family: "Poppins", url: staticFile("fuentes/Poppins-Bold.ttf"), weight: "700"});
