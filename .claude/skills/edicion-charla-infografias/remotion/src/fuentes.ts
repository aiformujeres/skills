import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

// letra de la base: Poppins (la del subtítulo de Tiago). Si el creador usa otra, sumarla acá y en public/fuentes/.
loadFont({family: "Poppins", url: staticFile("fuentes/Poppins-Bold.ttf"), weight: "700"});
loadFont({family: "Poppins", url: staticFile("fuentes/Poppins-SemiBold.ttf"), weight: "600"});
// del creador (Nico Fernández Miranda, medido 19/10/26): Montserrat SemiBold/Black en subtítulo, títulos y énfasis;
// serif cursiva fina en el énfasis (la ref usa una tipo Cormorant: Instrument Serif Italic es la libre más parecida)
loadFont({family: "Montserrat", url: staticFile("fuentes/Montserrat-VF.ttf"), weight: "100 900"});
loadFont({family: "Instrument Serif", url: staticFile("fuentes/InstrumentSerif-Italic.ttf"), style: "italic", weight: "400"});
