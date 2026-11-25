// Test de las reglas de movimiento (correcciones de la tanda, 03/10). uso: node scripts/test_rebote.mjs (o npm test)
// - CURVAS y RESORTES: ninguna se pasa del valor final ni baja del inicial más de LIMITES.rebote (0,5 %).
// - Testigo: el resorte viejo (damping 14, stiffness 170) tiene que dar ~13,5 %; si no, el que mide está mal.
// - RITMO dentro de la regla; cámara (medirCamara): zoom, reencuadres, cobertura y golpes.
// - Nada de sepia, hue-rotate ni brightness > 1,15 en src/.
// Compila con el esbuild de node_modules a cjs (remotion se carga de node_modules).
import {build} from "esbuild";
import fs from "node:fs";
import {createRequire} from "node:module";
import path from "node:path";
import {fileURLToPath} from "node:url";

const P = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const cache = path.join(P, "node_modules/.cache/plantilla");
fs.mkdirSync(cache, {recursive: true});
const js = path.join(cache, `test-${process.pid}.cjs`);
let M;
try {
  await build({
    stdin: {
      contents: 'export * from "./src/movimiento"; export {medirCamara, PLANOS} from "./src/camara";',
      resolveDir: P,
      loader: "ts",
    },
    outfile: js,
    bundle: true,
    platform: "node",
    format: "cjs",
    packages: "external",
    jsx: "automatic",
    logLevel: "error",
  });
  M = createRequire(import.meta.url)(js); // al cargar camara.tsx ya valida CAMARA del estilo (tira Error si rompe algo)
} finally {
  fs.rmSync(js, {force: true});
}
const {spring} = createRequire(path.join(P, "package.json"))("remotion");
const {CURVAS, RESORTES, LIMITES, RITMO, validarRitmo, medirCamara} = M;

let fallas = 0;
const ok = (bien, texto) => {
  if (!bien) fallas++;
  console.log(`${bien ? "ok   " : "FALLA"} ${texto}`);
};
const pct = (x) => `${(100 * x).toFixed(2)} %`;

// ---------------------------------------------------------------- curvas 0 -> 1
for (const [nombre, f] of Object.entries(CURVAS)) {
  let max = -Infinity;
  let min = Infinity;
  for (let i = 0; i <= 4000; i++) {
    const v = f(i / 4000);
    max = Math.max(max, v);
    min = Math.min(min, v);
  }
  const rebote = Math.max(0, max - 1, -min);
  const extremos = Math.abs(f(0)) <= 0.005 && Math.abs(f(1) - 1) <= 0.01;
  ok(rebote <= LIMITES.rebote && extremos, `curva ${nombre}: rebote ${pct(rebote)}, f(0)=${f(0).toFixed(3)} f(1)=${f(1).toFixed(3)}`);
}

// ---------------------------------------------------------------- resortes (spring de remotion, 10 s a 240 cps)
const reboteResorte = (config) => {
  let max = 0;
  for (let i = 0; i <= 2400; i++) max = Math.max(max, spring({frame: i, fps: 240, config}));
  return Math.max(0, max - 1);
};
for (const [nombre, r] of Object.entries(RESORTES)) {
  const b = reboteResorte(r);
  ok(b <= LIMITES.rebote, `resorte ${nombre} (k ${r.stiffness}, d ${r.damping.toFixed(2)}): rebote ${pct(b)}`);
}
const testigo = reboteResorte({stiffness: 170, damping: 14, mass: 1});
ok(Math.abs(testigo - 0.135) <= 0.01, `testigo damping 14 / stiffness 170: rebote ${pct(testigo)} (tiene que dar ~13,5 %)`);

// ---------------------------------------------------------------- ritmo
const tira = (fn) => {
  try {
    fn();
    return false;
  } catch {
    return true;
  }
};
ok(!tira(() => validarRitmo(RITMO.entra, RITMO.sale, "RITMO")), `RITMO entra ${RITMO.entra} / sale ${RITMO.sale}`);
ok(!tira(() => validarRitmo(RITMO.subEntra, RITMO.subSale, "RITMO sub")), `RITMO subtítulos ${RITMO.subEntra} / ${RITMO.subSale}`);
ok(RITMO.cruce >= LIMITES.saleMin && RITMO.cruce <= LIMITES.saleMax, `RITMO cruce ${RITMO.cruce}`);
ok(tira(() => validarRitmo(4, 5, "x")) && tira(() => validarRitmo(8, 6, "x")), "validarRitmo rechaza 4/5 y 8/6");

// ---------------------------------------------------------------- cámara
const c = medirCamara();
ok(c.zoomMaxPorS <= LIMITES.zoomPorS + 1e-9, `cámara: zoom máx ${pct(c.zoomMaxPorS)}/s (máx ${pct(LIMITES.zoomPorS)}/s)`);
ok(c.reencuadres <= Math.floor(c.cortes / LIMITES.cadaCortes), `cámara: ${c.reencuadres} reencuadres en ${c.cortes} cortes (1 cada ${LIMITES.cadaCortes} como mucho)`);
ok(c.margenMinCrudoPx > 0, `cámara: el cuadro cubre la pantalla siempre (margen mín ${c.margenMinCrudoPx.toFixed(1)} px del crudo)`);
ok(c.golpes <= LIMITES.golpesMax, `cámara: ${c.golpes} golpes (máx ${LIMITES.golpesMax})`);

// ---------------------------------------------------------------- filtros prohibidos en src/
const archivos = [];
const recorrer = (d) => {
  for (const e of fs.readdirSync(d, {withFileTypes: true})) {
    const p = path.join(d, e.name);
    if (e.isDirectory()) recorrer(p);
    else if (/\.(tsx?|jsx?|css)$/.test(e.name)) archivos.push(p);
  }
};
recorrer(path.join(P, "src"));
const malos = [];
const revisar = [];
for (const a of archivos) {
  fs.readFileSync(a, "utf8").split("\n").forEach((linea, i) => {
    const donde = `${path.relative(P, a)}:${i + 1}`;
    if (/sepia\s*\(/i.test(linea)) malos.push(`${donde} sepia`);
    if (/hue-rotate\s*\(/i.test(linea)) malos.push(`${donde} hue-rotate`);
    for (const m of linea.matchAll(/brightness\s*\(\s*([^)]*)\)/gi)) {
      const n = /^([\d.]+)\s*(%?)$/.exec(m[1].trim());
      if (!n) revisar.push(`${donde} ${m[0]}`);
      else if (parseFloat(n[1]) / (n[2] ? 100 : 1) > 1.15) malos.push(`${donde} ${m[0]}`);
    }
  });
}
ok(malos.length === 0, `src sin sepia, hue-rotate ni brightness > 1,15 (${archivos.length} archivos)${malos.length ? ": " + malos.join("; ") : ""}`);
if (revisar.length) console.log(`aviso brightness con variable, revisar a mano: ${revisar.join("; ")}`);

console.log(fallas ? `\n${fallas} FALLA(S)` : "\ntodo ok");
process.exit(fallas ? 1 : 0);
