import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

// Llamada partida (Naza): subtítulo y título en Helvetica/Arial regular (Arial de macOS, copiada a public/fuentes);
// la interfaz de las pantallas en Inter (variable, de edicion-youtube). Poppins queda de la base.
loadFont({family: "Arial", url: staticFile("fuentes/Arial.ttf"), weight: "400"});
loadFont({family: "Inter", url: staticFile("fuentes/Inter.ttf"), weight: "100 900"});
loadFont({family: "Poppins", url: staticFile("fuentes/Poppins-Bold.ttf"), weight: "700"});
