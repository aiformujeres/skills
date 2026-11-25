// Cuadros sueltos para mirar sin renderizar el video: un bundle, un navegador, un jpg por momento pedido.
// uso: node scripts/stills.mjs <carpeta> <momento> [momento ...]
//   momento: segundos (12.5) o cuadro (f300). Composición: COMPOSICION=... (por defecto Demo).
//   Deja <carpeta>/<composición>_<s>s_f<cuadro>.jpg (1080x1920, jpeg 95). Corre dentro del turnero.
import {spawnSync} from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import {fileURLToPath} from "node:url";

const AQUI = fileURLToPath(import.meta.url);
const P = path.resolve(path.dirname(AQUI), "..");
const [carpeta, ...momentos] = process.argv.slice(2);
if (!carpeta || !momentos.length) {
  console.error("uso: node scripts/stills.mjs <carpeta> <segundos|fN> [...]");
  process.exit(2);
}
if (!process.env.DENTRO_DEL_TURNO) {
  const turno = path.join(os.homedir(), ".claude/skills/analizar-edicion/kit/turno.sh");
  const r = spawnSync("zsh", [turno, process.execPath, AQUI, ...process.argv.slice(2)], {
    stdio: "inherit",
    env: {...process.env, DENTRO_DEL_TURNO: "1"},
  });
  process.exit(r.status ?? 1);
}

const {openBrowser, renderStill, selectComposition} = await import("@remotion/renderer");
const COMP = process.env.COMPOSICION || "Demo";
const out = path.resolve(carpeta);
fs.mkdirSync(out, {recursive: true});
const T = fs.mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "plantilla-stills-"));
const serveUrl = path.join(T, "bundle");
let browser;
try {
  // el bundle con la CLI, para que tome remotion.config.ts (rspack); copia public/: se borra al terminar
  const b = spawnSync(path.join(P, "node_modules/.bin/remotion"), ["bundle", "src/index.ts", "--out-dir", serveUrl], {cwd: P, encoding: "utf8"});
  if (b.status !== 0) throw new Error(`bundle: ${(b.stdout + b.stderr).slice(-2000)}`);
  browser = await openBrowser("chrome");
  const composition = await selectComposition({serveUrl, id: COMP, puppeteerInstance: browser});
  for (const m of momentos) {
    const frame = Math.min(composition.durationInFrames - 1, Math.max(0, m.startsWith("f") ? parseInt(m.slice(1), 10) : Math.round(parseFloat(m) * composition.fps)));
    if (!Number.isFinite(frame)) throw new Error(`momento raro: ${m}`);
    const archivo = path.join(out, `${COMP}_${(frame / composition.fps).toFixed(2)}s_f${frame}.jpg`);
    await renderStill({composition, serveUrl, output: archivo, frame, imageFormat: "jpeg", jpegQuality: 95, overwrite: true, puppeteerInstance: browser});
    console.log(archivo);
  }
} finally {
  if (browser) await browser.close({silent: true});
  fs.rmSync(T, {recursive: true, force: true});
}
