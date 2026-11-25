import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

// Inter variable (OFL, rediseño A "Grafito"): 400, 500, 600, 650, 700 salen del mismo archivo. Va dentro del proyecto,
// nunca instalada en el sistema.
loadFont({family: "Inter", url: staticFile("fuentes/Inter.ttf"), weight: "100 900"});
