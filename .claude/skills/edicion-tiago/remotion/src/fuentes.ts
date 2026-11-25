import {loadFont} from "@remotion/fonts";
import {staticFile} from "remotion";
import fuentes from "./fuentes.json";

// Carga TODAS las fuentes de public/fuentes (lista en fuentes.json, la rehace scripts/anchos.py junto con anchos.json).
// loadFont() espera a que carguen antes de renderizar. En node (exportar, test) no hace nada.
// Hoy: Anton 400, Instrument Serif 400 (normal e itálica), Poppins 600 y 700, Caveat 700.
if (typeof document !== "undefined") {
  for (const f of fuentes) {
    loadFont({family: f.familia, url: staticFile(`fuentes/${f.archivo}`), weight: String(f.peso), style: f.italica ? "italic" : "normal"});
  }
}
