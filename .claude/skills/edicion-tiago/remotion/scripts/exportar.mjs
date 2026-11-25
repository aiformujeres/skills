// Pasa el estilo a dos JSON: sonido.json (voz, música según HOOK_CON_MUSICA, efectos del plan) para scripts/mezcla.py
// y plan.json (cajas en pantalla de textos, gráficos y subtítulos, cámara por pieza y cortes) para el chequeo
// automático (formato en LEEME.md). Al cargar, el plan ya pasa por chequear(): si rompe la zona, sale con error.
// Compila src/exportar.ts con el esbuild de node_modules (a cjs, remotion y react se cargan de node_modules).
// uso: node scripts/exportar.mjs <sonido.json> [plan.json]   (plan.json por defecto al lado de sonido.json)
import {build} from "esbuild";
import fs from "node:fs";
import {createRequire} from "node:module";
import path from "node:path";
import {fileURLToPath} from "node:url";

const P = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const salida = process.argv[2];
if (!salida) {
  console.error("uso: node scripts/exportar.mjs <sonido.json> [plan.json]");
  process.exit(2);
}
const cache = path.join(P, "node_modules/.cache/plantilla");
fs.mkdirSync(cache, {recursive: true});
const js = path.join(cache, `exportar-${process.pid}.cjs`);
const salidaPlan = process.argv[3] || path.join(path.dirname(path.resolve(salida)), "plan.json");
let datos, plan;
try {
  await build({
    entryPoints: [path.join(P, "src/exportar.ts")],
    outfile: js,
    bundle: true,
    platform: "node",
    format: "cjs",
    packages: "external",
    jsx: "automatic",
    logLevel: "error",
  });
  const M = createRequire(import.meta.url)(js);
  datos = M.datosSonido();
  plan = M.datosPlan();
} finally {
  fs.rmSync(js, {force: true});
}

// que existan los archivos (rutas dentro de public/)
const publico = path.join(P, "public");
const falta = [datos.voz, datos.musica, ...datos.efectos.map((e) => e.archivo)].filter((f) => !fs.existsSync(path.join(publico, f)));
if (falta.length) {
  console.error(`exportar: no existen en public/: ${[...new Set(falta)].join(", ")}`);
  process.exit(1);
}
fs.mkdirSync(path.dirname(path.resolve(salida)), {recursive: true});
fs.writeFileSync(salida, JSON.stringify({...datos, publico}, null, 2));
fs.mkdirSync(path.dirname(path.resolve(salidaPlan)), {recursive: true});
fs.writeFileSync(salidaPlan, JSON.stringify(plan));
const subs = plan.elementos.filter((e) => e.subtitulo).length;
console.log(`plan.json: ${plan.elementos.length - subs} pantallas, ${subs} subtítulos, ${plan.cortes.length} cortes -> ${salidaPlan}`);
console.log(`sonido.json: música ${path.basename(datos.musica)} (${datos.musicaDb} dB), ${datos.efectos.length} efectos -> ${salida}`);
if (datos.hookConMusica === null) {
  console.log("AVISO: HOOK_CON_MUSICA sin decidir (null): el hook va SIN música, como la v4. Lo decide Leandro (estilo.ts).");
}
