// Vistas (play_count), likes y comentarios de los reels de un perfil, SIN cuenta: Chrome headless con perfil vacio
// abre /<usuario>/reels/ como visitante y repite la consulta de la pagina pidiendo mas reels.
// uso: node reels_ig.mjs <usuario> <salida.json> [first=12]   (pagina de a 12 hasta el final; pausa de 3 s entre paginas)
import { spawn } from "node:child_process";
import { writeFileSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const [usuario, salida, first = "12"] = process.argv.slice(2);
const CH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const puerto = 9300 + Math.floor(Math.random() * 500);
const perfil = mkdtempSync(join(tmpdir(), "ig-anon-"));
const chrome = spawn(CH, ["--headless=new", `--remote-debugging-port=${puerto}`, `--user-data-dir=${perfil}`,
  "--disable-gpu", "--hide-scrollbars", "--lang=es-419", "about:blank"], { stdio: "ignore" });
// 10/10/26: quedaban Chrome huerfanos (~400 MB c/u) y un perfil de ~120 MB por corrida en $TMPDIR (41 = 4,7 GB).
// Al salir por lo que sea (fin, error, Ctrl+C, kill), cerrar Chrome y borrar el perfil.
// Borrar recien cuando Chrome y sus ayudantes terminaron: si no, siguen escribiendo y el perfil vuelve a aparecer.
const borrarPerfil = () => { try { rmSync(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch {} };
const cerrarChrome = async () => {
  try { chrome.kill("SIGKILL"); } catch {}
  await new Promise((r) => { if (chrome.exitCode !== null || chrome.signalCode) r(); else { chrome.once("exit", r); setTimeout(r, 2000); } });
  await new Promise((r) => setTimeout(r, 800));
  borrarPerfil();
};
process.on("exit", () => { try { chrome.kill("SIGKILL"); } catch {} borrarPerfil(); });
for (const s of ["SIGINT", "SIGTERM", "SIGHUP"]) process.on(s, async () => { await cerrarChrome(); process.exit(130); });
const espera = (ms) => new Promise((r) => setTimeout(r, ms));
try {
  let ws;
  for (let i = 0; i < 40 && !ws; i++) {
    try {
      const l = await (await fetch(`http://127.0.0.1:${puerto}/json`)).json();
      const p = l.find((t) => t.type === "page");
      if (p) ws = new WebSocket(p.webSocketDebuggerUrl);
    } catch { await espera(250); }
  }
  await new Promise((r) => ws.addEventListener("open", r));
  let id = 0; const pend = new Map();
  ws.addEventListener("message", (m) => { const d = JSON.parse(m.data); if (d.id && pend.has(d.id)) { pend.get(d.id)(d); pend.delete(d.id); } });
  const cdp = (method, params = {}) => new Promise((r) => { id += 1; pend.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
  await cdp("Emulation.setDeviceMetricsOverride", { width: 1280, height: 1000, deviceScaleFactor: 1, mobile: false });
  await cdp("Page.enable");
  await cdp("Page.navigate", { url: `https://www.instagram.com/${usuario}/reels/` });
  await espera(8000);
  const expr = `(async () => {
    const html = document.documentElement.outerHTML;
    const lsd = (html.match(/"LSD",\\[\\],\\{"token":"([^"]+)"/) || [])[1];
    const q = html.match(/"queryID":"(\\d+)","variables":\\{"first":\\d+,"username":"[^"]+"\\},"queryName":"PolarisLoggedOutDesktopWWWProfileReelsTabContentQuery"/);
    if (!lsd || !q) return JSON.stringify({error: "sin lsd o queryID", lsd: !!lsd, q: !!q});
    const todos = []; let after = null; const log = [];
    for (let pag = 0; pag < 40; pag++) {
      const v = { first: ${Number(first)}, username: "${usuario}" }; if (after) v.after = after;
      const body = new URLSearchParams({ av: "0", __user: "0", __a: "1", lsd, fb_api_caller_class: "RelayModern",
        fb_api_req_friendly_name: "PolarisLoggedOutDesktopWWWProfileReelsTabContentQuery", variables: JSON.stringify(v), doc_id: q[1] });
      const r = await fetch("/api/graphql", { method: "POST", body, headers: { "X-FB-LSD": lsd, "X-IG-App-ID": "936619743392459",
        "Content-Type": "application/x-www-form-urlencoded" }, credentials: "include" });
      const t = await r.text(); let d;
      try { d = JSON.parse(t); } catch (e) { log.push("pagina " + pag + " no json: " + t.slice(0, 200)); break; }
      const c = d?.data?.xig_user_by_username?.polaris_clips_connection;
      if (!c) { log.push("pagina " + pag + " sin datos: " + t.slice(0, 200)); break; }
      todos.push(...c.edges.map(e => e.node)); log.push("pagina " + pag + ": " + c.edges.length);
      if (!c.page_info?.has_next_page) break;
      after = c.page_info.end_cursor; await new Promise(res => setTimeout(res, 3000));
    }
    return JSON.stringify({ log, reels: todos }); })()`;
  const r = await cdp("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true });
  const txt = r.result?.result?.value || "";
  writeFileSync(salida, txt);
  console.log(txt.slice(0, 300));
} finally {
  await cerrarChrome();
}
