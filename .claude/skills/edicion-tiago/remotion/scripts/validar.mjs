// Valida el estilo SIN renderizar (segundos). render.sh y Studio frenan en el PRIMER error; esto los junta TODOS:
// zona, letra, pelo y silueta (chequear), subtítulos, cámara y sonido (falla() de base.ts en modo que junta). Exporta
// igual el plan.json (con "conErrores" y "errores") y corre los chequeos del plan de chequeo.py (--solo "plan:", sin
// video) y que el pico de cada efecto caiga a ±0,15 s de un evento (corte, entrada de texto o su palabra).
// Una línea por error: texto · cuadro · qué: cuánto -> sugerencia. Sale con 1 si hay errores o FALLA.
// uso: node scripts/validar.mjs [--hasta S] [--plan salida.json] [--sin-chequeo]
//      node scripts/validar.mjs --lugar      tabla de lugar libre por pieza (antes de ubicar textos)
//   --hasta S: chequeo del plan y efectos solo hasta S s (como un render 0-S). Los errores del render son del video
//              entero (el render valida todo): los de después de S salen marcados [fuera del tramo].
//   plan.json por defecto: prueba/validar.plan.json. chequeo.py: CHEQUEO=ruta o ../chequeo/chequeo.py o el del kit.
import {build} from "esbuild";
import {spawnSync} from "node:child_process";
import fs from "node:fs";
import {createRequire} from "node:module";
import os from "node:os";
import path from "node:path";
import {fileURLToPath} from "node:url";

const P = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const opt = (n) => (args.includes(n) ? args[args.indexOf(n) + 1] : undefined);
const HASTA = opt("--hasta") !== undefined ? Number(opt("--hasta")) : Infinity;
const salidaPlan = path.resolve(opt("--plan") ?? path.join(P, "prueba/validar.plan.json"));
const t0 = Date.now();
const coma = (v, d = 2) => v.toFixed(d).replace(".", ",");

// 1. cargar el estilo juntando errores (globalThis.__validar: falla() anota en vez de tirar)
globalThis.__validar = [];
const errores = globalThis.__validar;
const cache = path.join(P, "node_modules/.cache/plantilla");
fs.mkdirSync(cache, {recursive: true});
const js = path.join(cache, `validar-${process.pid}.cjs`);
let M, datos, plan, fatal;
try {
  await build({
    stdin: {
      contents: 'export * from "./exportar"; export {lugares} from "./zona"; export {PALABRAS} from "./base";',
      resolveDir: path.join(P, "src"), loader: "ts", sourcefile: "validar.ts",
    },
    outfile: js, bundle: true, platform: "node", format: "cjs", packages: "external", jsx: "automatic", logLevel: "error",
  });
  M = createRequire(import.meta.url)(js);
  datos = M.datosSonido();
  plan = M.datosPlan();
} catch (e) {
  fatal = e;
} finally {
  fs.rmSync(js, {force: true});
}

// --lugar: solo la tabla
if (args.includes("--lugar")) {
  if (!M) {
    console.error(`validar --lugar: el estilo no carga: ${fatal?.message ?? fatal}`);
    process.exit(1);
  }
  console.log("Lugar libre por pieza, px de PANTALLA en todos sus cuadros (deriva, ruido y golpes incluidos).");
  console.log("arriba = alto de y 270 al pelo - 40 (ancho 950) · b.mentón = alto de mentón + margenMenton a y 1248 · b.boca =");
  console.log("lo más que sube un texto (boca + 10). esquina / lado / cara = ancho libre izq/der de la cabeza (a 40 px de pelo,");
  console.log("manos y cara): esquina y 270-370, lado de 370 a ojos - 30 (alto entre paréntesis), cara de ahí al mentón.");
  console.log("zoom = cuánto crece un texto en escena (dentro de <Camara>) en la pieza: su lugar en escena = tabla / zoom.");
  console.log("pieza  segundos      plano    escala  zoom   arriba b.mentón b.boca  esquina   lado (alto)     cara (alto)");
  for (const l of M.lugares()) {
    const seg = `${coma(l.f0 / 24)}-${coma(l.f1 / 24)}`;
    const lr = (x) => `${x.izq}/${x.der}`;
    console.log(`p${String(l.n).padEnd(5)}${seg.padEnd(14)}${(l.nivel ? "cerrado" : "abierto").padEnd(9)}${coma(l.escala, 3).padEnd(8)}` +
      `x${coma(l.zoom).padEnd(6)}${String(l.arriba).padEnd(7)}${String(l.bajoMenton).padEnd(9)}${String(l.bajoBoca).padEnd(8)}` +
      `${lr(l.esquina).padEnd(10)}${`${lr(l.lado)} (${l.lado.alto})`.padEnd(16)}${lr(l.cara)} (${l.cara.alto})`);
  }
  process.exit(0);
}

// 2. errores del render (los que hoy frenan de a uno)
const lineas = [];
const tramo = (f) => (f !== undefined && f / 24 >= HASTA ? " [fuera del tramo]" : "");
for (const e of errores) {
  if (!e.que) {
    lineas.push(`ERROR  ${e.msg}`);
    continue;
  }
  const c = e.cuadro !== undefined ? ` · cuadro ${e.cuadro} (${coma(e.cuadro / 24)} s)` : "";
  lineas.push(`ERROR  ${e.texto}${c} · ${e.que}: ${e.cuanto}${e.sugerencia ? ` -> ${e.sugerencia}` : ""}${tramo(e.cuadro)}`);
}
if (fatal) lineas.push(`ERROR  (frena todo, no se pudo seguir validando) ${fatal.message ?? fatal}`);

// 3. efectos: el pico (t del plan) a ±0,15 s de un evento, como "efectos: nivel y a tiempo" de chequeo.py
let efectosMal = 0;
const norm = (s) => s.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "").replace(/[^a-z0-9%]/g, "");
if (datos && plan) {
  const ev = [[0, "arranque"], ...plan.cortes.map((c) => [c / 24, "corte"])];
  for (const el of plan.elementos.filter((x) => !x.subtitulo)) {
    ev.push([el.f0 / 24, `entra "${el.texto}"`]);
    for (const tok of String(el.texto).split(/[\s/\-–—]+/).map(norm).filter(Boolean)) {
      const w = M.PALABRAS.filter((p) => norm(p.word) === tok && Math.abs(p.start - el.f0 / 24) < 2)
        .sort((a, b) => Math.abs(a.start - el.f0 / 24) - Math.abs(b.start - el.f0 / 24))[0];
      if (w) ev.push([Math.round(w.start * 24) / 24, `palabra "${w.word}"`]);
    }
  }
  for (const e of datos.efectos.filter((x) => x.evento < HASTA)) {
    const [t, que] = ev.reduce((m, x) => (Math.abs(x[0] - e.evento) < Math.abs(m[0] - e.evento) ? x : m));
    const dp = Math.abs(t - e.evento);
    if (dp > 0.15 + 1e-9) {
      efectosMal++;
      lineas.push(`ERROR  efecto ${e.sfx} · cuadro ${Math.round(e.evento * 24)} (${coma(e.evento)} s) · efecto fuera de su evento: pico a ` +
        `${coma(dp)} s del más cercano (máx 0,15) -> t ${coma(t)} (${que}) o sacarlo`);
    }
  }
}

// 4. plan.json igual, marcado
if (plan) {
  plan.conErrores = errores.length + (fatal ? 1 : 0);
  plan.errores = errores.map(({msg, ...d}) => ({...d, msg}));
  fs.mkdirSync(path.dirname(salidaPlan), {recursive: true});
  fs.writeFileSync(salidaPlan, JSON.stringify(plan));
}

// 5. chequeos del plan de chequeo.py (sin video: plan entero o hasta --hasta)
let fallasPlan = 0;
let avisos = 0;
const candidatos = [process.env.CHEQUEO, path.join(P, "../chequeo/chequeo.py"),
  "/Users/lean/Claude-bases/2026-10-03 aprendizaje aplicado - kit chequeo y prueba/kit/chequeo/chequeo.py"].filter(Boolean);
const chequeo = candidatos.find((c) => fs.existsSync(c));
const py = process.env.PY ?? path.join(os.homedir(), ".local/share/demucs-venv/bin/python");
if (plan && !args.includes("--sin-chequeo")) {
  if (!chequeo) lineas.push("AVISO  chequeo.py no encontrado (CHEQUEO=ruta): faltan los chequeos del plan");
  else {
    let p = salidaPlan;
    if (Number.isFinite(HASTA)) {  // como un mp4 de 0 a HASTA: lo que entra antes (igual que chequeo.py con el video)
      const n = Math.round(HASTA * 24);
      p = salidaPlan.replace(/\.json$/, "") + `.hasta-${HASTA}.json`;
      fs.writeFileSync(p, JSON.stringify({...plan, cuadros: Math.min(plan.cuadros, n), elementos: plan.elementos.filter((e) => e.f0 < n),
        cortes: plan.cortes.filter((c) => c < n)}));
    }
    const sal = path.join(os.tmpdir(), `validar-chequeo-${process.pid}.json`);
    const r = spawnSync(py, [chequeo, path.join(path.dirname(salidaPlan), "sin-video.mp4"), "--plan", p, "--src", P, "--solo", "plan:",
      "--salida", sal], {encoding: "utf8"});
    if (p !== salidaPlan) fs.rmSync(p, {force: true});
    if (!fs.existsSync(sal)) lineas.push(`AVISO  chequeo.py no corrió: ${(r.stderr || r.error?.message || "").trim().split("\n").pop()}`);
    else {
      const j = JSON.parse(fs.readFileSync(sal, "utf8"));
      fs.rmSync(sal, {force: true});
      for (const f of j.filas) {
        if (f.resultado === "AVISO") avisos++;
        if (f.resultado !== "FALLA") continue;
        fallasPlan++;
        const donde = f.donde.length ? f.donde : [f.valor];
        for (const d of donde.slice(0, 8)) lineas.push(`FALLA  ${f.chequeo} · ${d}`);
        if (donde.length > 8) lineas.push(`FALLA  ${f.chequeo} · (y ${donde.length - 8} más: ${f.valor})`);
        lineas.push(`         umbral: ${f.umbral}`);
      }
    }
  }
}

for (const l of lineas) console.log(l);
const n = errores.length + (fatal ? 1 : 0);
console.log(`validar (${coma((Date.now() - t0) / 1000, 1)} s): ${n} errores que frenan el render, ${fallasPlan} FALLA del plan ` +
  `(chequeo.py${Number.isFinite(HASTA) ? ` hasta ${HASTA} s` : ""}), ${efectosMal} efectos fuera de su evento; ${avisos} AVISO` +
  (plan ? ` -> ${salidaPlan}${n ? " (con errores)" : ""}` : " (sin plan.json)"));
console.log("Nivel de los efectos, color y sonoridad: los mide el chequeo con el mp4.");
process.exit(n || fallasPlan || efectosMal ? 1 : 0);
