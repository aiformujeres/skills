import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

// Estudiar con Manu: Montserrat Black (900) y ExtraBold (800), Google Fonts (OFL, gratis). Poppins queda de la base.
loadFont({family: "Montserrat", url: staticFile("fuentes/Montserrat-Black.ttf"), weight: "900"});
loadFont({family: "Montserrat", url: staticFile("fuentes/Montserrat-ExtraBold.ttf"), weight: "800"});
loadFont({family: "Poppins", url: staticFile("fuentes/Poppins-Bold.ttf"), weight: "700"});
