import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";

// Mitxel subtitula con una sans tipo Inter/Helvetica: chicas en Regular, claves en Bold Italic.
// Inter variable de Google Fonts (OFL, gratis), local en public/fuentes (no depende de internet al renderizar).
loadFont({family: "Inter Mitxel", url: staticFile("fuentes/Inter.ttf"), weight: "100 900", style: "normal"});
loadFont({family: "Inter Mitxel", url: staticFile("fuentes/InterItalic.ttf"), weight: "100 900", style: "italic"});
