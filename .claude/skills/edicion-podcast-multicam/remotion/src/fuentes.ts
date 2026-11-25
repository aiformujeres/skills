import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

// letra de la base: Poppins (la del subtítulo de Tiago). Si el creador usa otra, sumarla acá y en public/fuentes/.
loadFont({family: "Poppins", url: staticFile("fuentes/Poppins-Bold.ttf"), weight: "700"});
loadFont({family: "Poppins", url: staticFile("fuentes/Poppins-SemiBold.ttf"), weight: "600"});
// palabra gigante de énfasis (la "NATY" de Darle Forma es una sans muy gruesa tipo Arial Black)
loadFont({family: "Poppins", url: staticFile("fuentes/Poppins-Black.ttf"), weight: "900"});
