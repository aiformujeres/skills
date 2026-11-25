import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";
// Tres letras, un rol cada una (SISTEMA.md). Todas libres (OFL).
// Grotesca pesada para la frase y las claves: Archivo variable (ancho 62-125, peso 100-900).
loadFont({family: "Archivo", url: staticFile("fuentes/Archivo.ttf"), weight: "100 900", stretch: "62% 125%"});
// Monoespaciada para rótulos, listas tipo código y el decorado técnico: JetBrains Mono variable.
loadFont({family: "JBMono", url: staticFile("fuentes/JetBrainsMono.ttf"), weight: "100 800"});
// Serif para la única definición (de·le·gar, escena 9): Instrument Serif.
loadFont({family: "ISerif", url: staticFile("fuentes/InstrumentSerif-Regular.ttf")});
loadFont({family: "ISerif", url: staticFile("fuentes/InstrumentSerif-Italic.ttf"), style: "italic"});
