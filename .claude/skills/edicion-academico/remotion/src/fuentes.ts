import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

// letra de la base: Poppins (la del subtítulo de Tiago). Si el creador usa otra, sumarla acá y en public/fuentes/.
loadFont({family: "Poppins", url: staticFile("fuentes/Poppins-Bold.ttf"), weight: "700"});
loadFont({family: "Poppins", url: staticFile("fuentes/Poppins-SemiBold.ttf"), weight: "600"});
// palabras grandes, pantallas negras y marca: Cachetada usa una grotesca condensada bold (Inter Tight o Helvetica Now);
// Inter 700 con espaciado -0,035 em es la gratis más cercana. La itálica de la clave la sintetiza el navegador.
loadFont({family: "Inter", url: staticFile("fuentes/Inter.ttf"), weight: "700"});
