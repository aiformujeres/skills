import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

// Dollar Dorado: sans geométrica (Montserrat variable: 500 para el texto chico, 700 para la palabra grande) y
// cursiva serif (Instrument Serif Italic) para los remates. Poppins queda para la placa si hiciera falta.
loadFont({family: "Montserrat", url: staticFile("fuentes/Montserrat-VF.ttf"), weight: "100 900"});
loadFont({family: "InstrumentSerif", url: staticFile("fuentes/InstrumentSerif-Italic.ttf"), weight: "400", style: "italic"});
loadFont({family: "Poppins", url: staticFile("fuentes/Poppins-Bold.ttf"), weight: "700"});
