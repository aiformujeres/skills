// Lo que sale del plan del estilo (corre también en node, sin @remotion/media ni fuentes). El plan chequeado está en
// pantallas.ts (PLAN, capaDe, ventana, cajaDe).
// - datosSonido(): voz, música y efectos -> sonido.json para scripts/mezcla.py (y sonido.tsx en Studio).
// - datosPlan(): cajas en pantalla de cada texto/gráfico y subtítulo, cámara por pieza y cortes -> plan.json (LEEME).
import {CORTES, DURACION, FPS, H, PIEZAS, W, falla} from "./base";
import {PLANOS, camara} from "./camara";
import {camVista} from "./tapa";
import {HOOK_CON_MUSICA, LETRA, NOMBRE, SONIDO, SUBTITULOS} from "./estilo";
import {PLAN, cajaDe, capaDe, letrasDe, tapaDe, ventana} from "./pantallas";
import {BLOQUES} from "./subtitulos";
import {SEGURA, cajaCentro, enPantalla, medirTexto, type Caja} from "./zona";
import medidas from "./sonido_medidas.json";

// El plan chequeado, capas, ventanas y cajas viven en pantallas.ts (acá se reexportan para quien los busque acá).
export {PLAN, capaDe, cajaDe, detras, ventana} from "./pantallas";

/** Rutas dentro de public/. */
export const VOZ = "base24/voz.wav";
export const MUSICA = {
  /** la v4 tal cual: hook sin música (0-7,12 s) */
  hookSin: "base24/musica/musica_v4.wav",
  /** la v4 con el mismo tema debajo del hook */
  hookCon: "base24/musica/musica_v4_hook_con_musica.wav",
};
/** HOOK_CON_MUSICA null (sin decidir) suena como la v4: hook sin música. El render avisa. */
export const musica = () => (HOOK_CON_MUSICA === true ? MUSICA.hookCon : MUSICA.hookSin);

/** Efecto ya puesto: `t` = dónde arranca el archivo (s, desde `desde` s adentro del archivo) para que su PICO caiga en
 *  `evento` (el t del plan); `db` = ganancia del pico (el archivo normalizado a 0 dBFS) para que quede `dbVoz` dB
 *  respecto de la voz (la cuenta del chequeo: su ventana de 0,1 s más fuerte contra la mediana de la voz). */
export type EfectoSonido = {t: number; desde: number; evento: number; sfx: string; db: number; dbVoz: number; archivo: string};
type Medida = {pico_s: number; nivel_db: number; pico_db: number; dura_s: number};
export const MEDIDAS = medidas as unknown as {voz_db: number; sfx: Record<string, Medida>};

/** Efectos del plan, validados: dentro del video, db <= 0 y medidos (scripts/medir_sfx.py). En validar.mjs el que
 *  falla se anota y queda afuera. */
export const efectos = (): EfectoSonido[] =>
  PLAN.efectos.flatMap((e) => {
    const d = (que: string, cuanto: string, sugerencia: string) => ({texto: `efecto ${e.sfx}`, cuadro: Math.round(e.t * FPS), que, cuanto, sugerencia});
    if (!(e.t >= 0 && e.t < DURACION / FPS)) {
      falla(`sonido: efecto ${e.sfx} en ${e.t} s, fuera del video`, d("fuera del video", `${e.t} s`, "t dentro del video"));
      return [];
    }
    if (!(e.db <= 0)) {
      falla(`sonido: efecto ${e.sfx} a ${e.db} dB de la voz (va negativo)`, d("nivel", `${e.db} dB`, "negativo"));
      return [];
    }
    const m = MEDIDAS.sfx[e.sfx];
    if (!m) {
      falla(`sonido: ${e.sfx} sin medir: correr scripts/medir_sfx.py`, d("sin medir", e.sfx, "correr scripts/medir_sfx.py"));
      return [];
    }
    const ini = e.t - m.pico_s;
    const r4 = (v: number) => Math.round(v * 1e4) / 1e4;
    return [{t: r4(Math.max(0, ini)), desde: r4(Math.max(0, -ini)), evento: e.t, sfx: e.sfx, db: r4(MEDIDAS.voz_db + e.db + SONIDO.efectosDb - m.nivel_db),
      dbVoz: e.db + SONIDO.efectosDb, archivo: `sfx/${e.sfx}.mp3`}];
  });

/** Todo lo que necesita la mezcla (scripts/mezcla.py). */
export const datosSonido = () => ({
  nombre: NOMBRE,
  fps: FPS,
  cuadros: DURACION,
  duracion: DURACION / FPS,
  voz: VOZ,
  musica: musica(),
  hookConMusica: HOOK_CON_MUSICA,
  musicaDb: SONIDO.musicaDb,
  fundido: SONIDO.fundido,
  lufs: SONIDO.lufs,
  picoDb: SONIDO.picoDb,
  efectos: efectos(),
});
export type DatosSonido = ReturnType<typeof datosSonido>;

// ---------------------------------------------------------------- plan.json (formato al final de LEEME.md)
const r1 = (v: number) => Math.round(v * 10) / 10;
const xywh = (c: Caja) => [c.x0, c.y0, c.x1 - c.x0, c.y1 - c.y0].map(r1);
/** Zoom de <Camara> en f respecto del arranque de su plano (lo que crece en pantalla lo que va adentro). */
const zoom = (f: number) => camara(f).s / camara(PLANOS[camara(f).plano].ini).s;
const tresCajas = (c: Caja, f0: number, f1: number, enCamara: boolean) => {
  const fm = Math.floor((f0 + f1 - 1) / 2);
  const en = (f: number) => xywh(enPantalla(c, f, enCamara ? "escena" : "pantalla"));
  return {fm, cajas: {f0: en(f0), fm: en(fm), f1: en(f1 - 1)}};
};

export const datosPlan = () => {
  // las tapas (placa o tarjeta) no van: son el cuadro de Persona, no un texto (su cámara va en "camara")
  const pantallas = PLAN.pantallas.flatMap((el, i) => {
    if (tapaDe(el)) return [];
    const {caja, texto, letra} = cajaDe(el);
    const [f0, f1] = ventana(el);
    const capa = capaDe(el);
    const enCamara = capa !== "pantalla";
    const t = tresCajas(caja, f0, f1, enCamara);
    return [{
      id: `g${i}`, tipo: el.tipo, texto, f0, f1, fm: t.fm, subtitulo: false, capa: capa === "detras" ? "detras" : "frente",
      enCamara, letra, letraPantalla: r1(enCamara ? letra * zoom(t.fm) : letra), cajas: t.cajas,
      // cada texto con su letra (tam en px de pantalla, zoom en fm): el chequeo mide la letra visible igual que zona.ts
      letras: [...letrasDe(el), ...(caja.letra ?? [])].map((l) => ({...l, tam: r1(enCamara ? l.tam * zoom(t.fm) : l.tam)})),
    }];
  });
  const sub = {letra: LETRA.subtitulo.familia, peso: LETRA.subtitulo.peso, estimado: true};
  const alto = medirTexto("Hg", SUBTITULOS.tam, sub).h;
  const subtitulos = BLOQUES.map((b, i) => {
    const t = tresCajas(cajaCentro(W / 2, b.y, medirTexto(b.txt, SUBTITULOS.tam, sub).w, alto), b.f0, b.f1, false);
    return {
      id: `s${i}`, tipo: "subtitulo", texto: b.txt, f0: b.f0, f1: b.f1, fm: t.fm, subtitulo: true, capa: "frente",
      enCamara: false, letra: SUBTITULOS.tam, letraPantalla: SUBTITULOS.tam, cajas: t.cajas,
      letras: [{txt: b.txt, tam: SUBTITULOS.tam, familia: LETRA.subtitulo.familia, peso: LETRA.subtitulo.peso, serie: true}],
    };
  });
  const piezas = PIEZAS.map((p) => {
    const c = camara(p.ini);
    return {n: p.n, f0: p.ini, f1: p.fin, plano: c.plano, nivel: PLANOS[c.plano].nivel, escala: Math.round(c.s * 1e4) / 1e4};
  });
  // cámara de cada cuadro [s, th, bx, by] (con ruido y golpes): el chequeo la usa tal cual
  // con una tapa (placa o tarjeta), la que se ve de verdad (tapa.ts): s y th de la matriz mezclada
  const cam = Array.from({length: DURACION}, (_, f) => {
    const m = camVista(f, camara(f));
    const c = {s: Math.hypot(m.a, m.b), th: Math.atan2(m.b, m.a), bx: m.e, by: m.f};
    return [Math.round(c.s * 1e5) / 1e5, Math.round(c.th * 1e6) / 1e6, r1(c.bx * 10) / 10, r1(c.by * 10) / 10];
  });
  return {nombre: NOMBRE, fps: FPS, w: W, h: H, cuadros: DURACION, zona: SEGURA, cortes: CORTES, piezas, camara: cam, elementos: [...pantallas, ...subtitulos]};
};
export type DatosPlan = ReturnType<typeof datosPlan>;
