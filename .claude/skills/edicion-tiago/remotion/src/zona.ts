// Zona segura de Meta y la cara de Persona en pantalla: dónde puede ir un texto sin tapar la boca ni los ojos.
// - SEGURA: x 65-1015, y 270-1248 (preferencias.json; si el anuncio va a Feed, arriba empieza en 292).
// - Cajas de la cara por cuadro: boca/mentón/ojos de base24/boca.json y cara de base24/caras.json (crudo 1080x1620,
//   y desde arriba), pasadas a pantalla con la misma cámara (camara.tsx).
// - Dos sistemas de coordenadas (`Modo`):
//   "escena"   = lo que se dibuja dentro de <Camara> (textos y gráficos del plan). Se diseña con la cámara del primer
//                cuadro del plano y después se mueve con ella (deriva, ruido, golpes). Es el valor por defecto.
//   "pantalla" = lo fijo, fuera de <Camara> (subtítulos).
// - chequear() tira Error si una caja sale de la zona o pisa boca u ojos en algún cuadro: el render no sale. Dentro de
//   scripts/validar.mjs no tira: junta todos los errores (falla() de base.ts) y lugares() da el lugar libre por pieza.
// Sin JSX (el archivo es .ts): la composición Guia usa React.createElement.
import React from "react";
import {AbsoluteFill, useCurrentFrame} from "remotion";
import bocaJson from "../public/base24/boca.json";
import carasJson from "../public/base24/caras.json";
import anchosJson from "./anchos.json";
import siluetasJson from "./siluetas.json";
import {DURACION, FPS, H, PIEZAS, Q, QFin, W, corteSiguiente, cuadro, falla, juntando} from "./base";
import {PLANOS, aCrudo, aPantalla, camara} from "./camara";
import {aplicar, camVista, invertir} from "./tapa";
import {LETRA, SUBTITULOS, type Letra} from "./estilo";

// ---------------------------------------------------------------- zona segura (pantalla 1080x1920)
export const SEGURA = {x0: 65, x1: 1015, y0: 270, y1: 1248, feed: 292} as const;
/** px alrededor de la boca y de los ojos que tampoco se pisan (los de los ojos cubren las cejas). */
export const MARGEN_CARA = {boca: 10, ojos: 30} as const;
/** El cuadro de la cara de Vision arranca en la frente: el pelo sube ~0,35 del alto de la cara por encima. */
const PELO = 0.35;

// ---------------------------------------------------------------- cajas
/** Caja en px: esquina de arriba a la izquierda (x0, y0) y de abajo a la derecha (x1, y1). */
/** letra: lo que se lee adentro (lo pone h.cajaTexto); chequear() mide su alto visible. */
export type Caja = {x0: number; y0: number; x1: number; y1: number; letra?: LetraVisible[]};
/** Texto para medir su alto visible: tinta de su letra más alta sobre la línea de base (anchos.json "_tinta").
 *  serie (subtítulos): se mide la fuente y el tamaño, no el bloque (ver altoVisible). */
export type LetraVisible = {txt: string; tam: number; familia: string; peso: number; italica?: boolean; serie?: boolean};
/** Letra visible mínima a 1920 (control.md:38) y distancia mínima del texto a la silueta de la cabeza (control.md:55).
 *  Serie (decisión 03/10): letra alta >= MIN_LETRA, x-height >= MIN_X_SERIE y <= MAX_LETRAS_SERIE letras por bloque
 *  (también en modo "escribe"). */
export const MIN_LETRA = 40;
export const MIN_X_SERIE = 30;
export const MAX_LETRAS_SERIE = 16;
/** Letras del bloque (letras y números; sin espacios ni signos): misma cuenta que _letras_bloque() de chequeo.py. */
export const letrasBloque = (txt: string) => [...txt.normalize("NFD").replace(/\p{M}/gu, "")].filter((c) => /[\p{L}\p{N}]/u.test(c)).length;
export const SILUETA = 40;
export type Modo = "escena" | "pantalla";
/** Caja desde el centro y el tamaño. */
export const cajaCentro = (cx: number, cy: number, w: number, h: number): Caja => ({x0: cx - w / 2, y0: cy - h / 2, x1: cx + w / 2, y1: cy + h / 2});
const crecer = (c: Caja, m: number): Caja => ({x0: c.x0 - m, y0: c.y0 - m, x1: c.x1 + m, y1: c.y1 + m});
const deEsquinas = (ps: {x: number; y: number}[]): Caja => ({
  x0: Math.min(...ps.map((p) => p.x)),
  y0: Math.min(...ps.map((p) => p.y)),
  x1: Math.max(...ps.map((p) => p.x)),
  y1: Math.max(...ps.map((p) => p.y)),
});

/** ¿Se pisan? (con `margen` px de aire alrededor de `b`) */
export const seTocan = (a: Caja, b: Caja, margen = 0) =>
  a.x0 < b.x1 + margen && a.x1 > b.x0 - margen && a.y0 < b.y1 + margen && a.y1 > b.y0 - margen;

/** null si la caja (en pantalla) está dentro de la zona segura; si no, por dónde se sale. */
export const fueraDeZona = (c: Caja, feed = false, tolerancia = 0): string | null => {
  const arriba = feed ? SEGURA.feed : SEGURA.y0;
  const fuera: string[] = [];
  if (c.x0 < SEGURA.x0 - tolerancia) fuera.push(`izquierda ${(SEGURA.x0 - c.x0).toFixed(1)} px`);
  if (c.x1 > SEGURA.x1 + tolerancia) fuera.push(`derecha ${(c.x1 - SEGURA.x1).toFixed(1)} px`);
  if (c.y0 < arriba - tolerancia) fuera.push(`arriba ${(arriba - c.y0).toFixed(1)} px`);
  if (c.y1 > SEGURA.y1 + tolerancia) fuera.push(`abajo ${(c.y1 - SEGURA.y1).toFixed(1)} px`);
  return fuera.length ? fuera.join(", ") : null;
};

// ---------------------------------------------------------------- cara por cuadro (crudo)
type Medida = {cuadro: number; boca_px: number[]; menton_px: number[]; ojos_px: number[]};
type CaraJ = {cuadro: number; cara_px: number[]; centro_px: number[]};
const BOCA = (bocaJson as unknown as {cuadros: Medida[]}).cuadros;
const CARAS = (carasJson as unknown as {cuadros: CaraJ[]}).cuadros;
if (BOCA.length !== DURACION || CARAS.length !== DURACION) throw new Error("zona: boca.json o caras.json no tienen los 1205 cuadros de la base");
BOCA.forEach((m, i) => {
  if (m.cuadro !== i + 1 || CARAS[i].cuadro !== i + 1) throw new Error(`zona: boca.json/caras.json desordenados en el cuadro ${i + 1}`);
});
const idx = (f: number) => Math.min(DURACION - 1, Math.max(0, Math.floor(f)));

// ---------------------------------------------------------------- crudo -> escena / pantalla
/** Cuadro cuya cámara pasa del crudo a las coordenadas pedidas: en escena, la del primer cuadro del plano. */
const camDe = (f: number, modo: Modo) => (modo === "escena" ? PLANOS[camara(f).plano].ini : idx(f));
// en pantalla, donde se ve de verdad: si una tapa (placa o tarjeta) achica a Persona, su cara está en la tapa (tapa.ts)
const punto = (x: number, y: number, f: number, modo: Modo) =>
  modo === "pantalla" ? aplicar(camVista(idx(f), camara(idx(f))), x, y) : aPantalla(x, y, camDe(f, modo));
/** Caja [x, y, ancho, alto] del crudo -> caja en escena o pantalla en el cuadro f. */
const pasar = ([x, y, w, h]: number[], f: number, modo: Modo): Caja =>
  deEsquinas([punto(x, y, f, modo), punto(x + w, y, f, modo), punto(x, y + h, f, modo), punto(x + w, y + h, f, modo)]);

export const bocaEn = (f: number, modo: Modo = "escena") => pasar(BOCA[idx(f)].boca_px, f, modo);
export const mentonEn = (f: number, modo: Modo = "escena") => pasar(BOCA[idx(f)].menton_px, f, modo);
export const ojosEn = (f: number, modo: Modo = "escena") => pasar(BOCA[idx(f)].ojos_px, f, modo);
export const caraEn = (f: number, modo: Modo = "escena") => pasar(CARAS[idx(f)].cara_px, f, modo);

/** Movimiento de <Camara> en el cuadro f (la misma cuenta que transformRelativa): escena -> pantalla. */
const relativa = (f: number) => {
  const c = camara(f);
  const r = camara(PLANOS[c.plano].ini);
  const k = c.s / r.s;
  const th = c.th - r.th;
  const co = Math.cos(th) * k;
  const sn = Math.sin(th) * k;
  return {co, sn, bx: c.bx - (co * r.bx - sn * r.by), by: c.by - (sn * r.bx + co * r.by)};
};
/** Dónde se ve de verdad, en el cuadro f, una caja diseñada en `modo`. */
export const enPantalla = (c: Caja, f: number, modo: Modo = "escena"): Caja => {
  if (modo === "pantalla") return c;
  const {co, sn, bx, by} = relativa(f);
  const m = (x: number, y: number) => ({x: co * x - sn * y + bx, y: sn * x + co * y + by});
  return deEsquinas([m(c.x0, c.y0), m(c.x1, c.y0), m(c.x0, c.y1), m(c.x1, c.y1)]);
};

// ---------------------------------------------------------------- medir y chequear
/** estimado: true = la cuenta de node también en el navegador (el plan se chequea igual en Studio, render y plan.json). */
export type OpcionesTexto = {letra?: string; peso?: number; italica?: boolean; espaciado?: number; interlineado?: number; estimado?: boolean};
/** Avance de cada letra (em) de las fuentes de public/fuentes (anchos.json, fontTools 03/10). Letra que no está: el
 *  promedio alto de su fuente (Anton 0,5, Instrument Serif 0,4, Poppins 0,6); fuente que no está: 0,55. */
const ANCHOS = anchosJson as unknown as Record<string, Record<string, number>>;
const ANCHO_LETRA: Record<string, number> = {Anton: 0.5, "Instrument Serif": 0.4, Poppins: 0.6};
const estimar = (txt: string, letra: string, peso: number, italica: boolean) => {
  const t = ANCHOS[`${letra} ${peso}${italica ? " italic" : ""}`] ?? ANCHOS[`${letra} 400${italica ? " italic" : ""}`];
  const prom = ANCHO_LETRA[letra] ?? 0.55;
  return Array.from(txt).reduce((s, c) => s + (t?.[c] ?? prom), 0);
};
let lienzo: CanvasRenderingContext2D | null | undefined;
/** Ancho y alto (px) de una línea de texto. En el navegador mide con canvas (si la fuente ya cargó); en node (o con
 *  estimado) suma el avance de cada letra (sin kerning). Para el alto usa tam·interlineado (1,15). */
export const medirTexto = (txt: string, tam: number, o: OpcionesTexto = {}) => {
  const letra = o.letra ?? LETRA.subtitulo.familia;
  const peso = o.peso ?? LETRA.subtitulo.peso;
  const esp = (o.espaciado ?? 0) * Math.max(0, txt.length - 1);
  const h = tam * (o.interlineado ?? 1.15);
  const fuente = `${o.italica ? "italic " : ""}${peso} ${tam}px "${letra}"`;
  if (typeof document !== "undefined" && !o.estimado) {
    if (lienzo === undefined) lienzo = document.createElement("canvas").getContext("2d");
    if (lienzo && (!document.fonts || document.fonts.check(fuente))) {
      lienzo.font = fuente;
      return {w: lienzo.measureText(txt).width + esp, h};
    }
  }
  return {w: estimar(txt, letra, peso, Boolean(o.italica)) * tam + esp, h};
};

const ALTOS = (anchosJson as unknown as {_alto: Record<string, [number, number]>})._alto;
const TINTAS = (anchosJson as unknown as {_tinta?: Record<string, Record<string, number>>})._tinta ?? {};
/** Alto visible en px de un texto (decisión 03/10, como lo medía el OCR de control.md:38): la tinta de su letra más
 *  alta sobre la línea de base (mayúscula, número o ascendente; sin descendentes ni acentos: se mide la letra base).
 *  Todo minúsculas sin ascendentes ("a", "ese") = x-height. Misma cuenta que _tinta() de chequeo.py.
 *  serie (subtítulos, prueba 2 03/10): con los glifos que la fuente dibuja de verdad para el bloque. Letra alta = la
 *  tinta más alta de las letras ALTAS que usa el bloque (mayúsculas, números y b d f h k l t); un bloque sin letras altas
 *  ("a ese") no se mide por letra alta (px 0, que ""). Más x-height (tinta de "x") >= MIN_X_SERIE. Una versalita
 *  (Patrick Hand SC) dibuja "l" o "t" sin ascendente: 0,46 em. Igual que _serie() de chequeo.py. */
export const ALTAS = /[A-Z0-9bdfhklt]/;
export const altoVisible = (l: LetraVisible): {px: number; em: number; que: string; minimo: number; xPx?: number; xEm?: number} => {
  const clave = [`${l.familia} ${l.peso}${l.italica ? " italic" : ""}`, `${l.familia} ${l.peso}`, `${l.familia} 400`].find((k) => ALTOS[k]);
  if (!clave) throw new Error(`zona: no hay métricas de "${l.familia} ${l.peso}" en anchos.json (correr scripts/anchos.py)`);
  const [xh, ch] = ALTOS[clave];
  const t = TINTAS[clave] ?? {};
  if (l.serie) {
    let em = 0;
    let que = "";
    for (const c of l.txt.normalize("NFD").replace(/\p{M}/gu, ""))
      if (ALTAS.test(c) && (t[c] ?? ch) > em) [em, que] = [t[c] ?? ch, c];
    const minimo = Math.max(em ? Math.ceil(MIN_LETRA / em) : 0, Math.ceil(MIN_X_SERIE / xh));
    return {px: em ? l.tam * em : Infinity, em, que: em ? `letra alta "${que}"` : "sin letras altas", minimo, xPx: l.tam * xh, xEm: xh};
  }
  let em = 0;
  let que = "";
  for (const c of l.txt.normalize("NFD").replace(/\p{M}/gu, "")) {
    if (!/[\p{L}\p{N}]/u.test(c)) continue;
    const v = t[c] ?? (/\p{Ll}/u.test(c) ? xh : ch);
    if (v > em) [em, que] = [v, c];
  }
  if (!em) [em, que] = [ch, "H"];
  return {px: l.tam * em, em, que: `tinta de "${que}"`, minimo: Math.ceil(MIN_LETRA / em)};
};
/** Pelo y silueta de la cabeza fuera de la cara (siluetas.json, scripts/siluetas.py = _pelo() de chequeo.py): tramos
 *  [fila, x0, x1] del crudo /4. Devuelve qué parte de la caja (en pantalla, cuadro f) cae sobre el pelo y a cuántos px
 *  de pantalla queda de la silueta. */
const SIL = siluetasJson as unknown as {escala: number; cuadros: number[][]};
export const silueta = (c: Caja, f: number) => {
  const i = idx(f);
  // con una tapa, Persona está en la tapa (tapa.ts): se pasa a crudo con la cámara que se ve de verdad
  const m = camVista(i, camara(i));
  const inv = invertir(m);
  const ps = [aplicar(inv, c.x0, c.y0), aplicar(inv, c.x1, c.y0), aplicar(inv, c.x0, c.y1), aplicar(inv, c.x1, c.y1)];
  const X0 = Math.min(...ps.map((p) => p.x)), X1 = Math.max(...ps.map((p) => p.x));
  const Y0 = Math.min(...ps.map((p) => p.y)), Y1 = Math.max(...ps.map((p) => p.y));
  const s = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c));
  const k = SIL.escala;
  const r = SIL.cuadros[i] ?? [];
  let area = 0;
  let dist = Infinity;
  for (let j = 0; j < r.length; j += 3) {
    const y0 = r[j] * k, y1 = y0 + k, x0 = r[j + 1] * k, x1 = r[j + 2] * k;
    const gx = Math.max(0, x0 - X1, X0 - x1), gy = Math.max(0, y0 - Y1, Y0 - y1);
    dist = Math.min(dist, Math.hypot(gx, gy) * s);
    area += Math.max(0, Math.min(x1, X1) - Math.max(x0, X0)) * Math.max(0, Math.min(y1, Y1) - Math.max(y0, Y0));
  }
  return {sobre: area / Math.max(1, (X1 - X0) * (Y1 - Y0)), dist};
};

/** letra: textos de adentro (alto visible >= MIN_LETRA). pelo (por defecto = boca): nada sobre el pelo y a `silueta` px
 *  (por defecto SILUETA; los subtítulos pasan 0: su lugar lo da bajoElMenton con margenMenton, control.md:40). */
export type OpcionesChequeo = {boca?: boolean; feed?: boolean; modo?: Modo; letra?: LetraVisible[]; pelo?: boolean; silueta?: number};
/** Tira Error si `caja` (diseñada en `modo`) sale de la zona segura o pisa boca u ojos en algún cuadro de [f0, f1).
 *  {boca: false} solo para lo que va detrás de Persona (gigante en capas): entonces solo mira la zona. */
export const chequear = (nombre: string, c: Caja, f0: number, f1: number, o: OpcionesChequeo = {}) => {
  const modo = o.modo ?? "escena";
  const a = idx(f0);
  const b = Math.min(DURACION, Math.max(a + 1, Math.ceil(f1)));
  const cuando = (f: number) => `en el cuadro ${f} (${(f / FPS).toFixed(2)} s)`;
  const zoom = (f: number) => (modo === "pantalla" ? 1 : Math.hypot(relativa(f).co, relativa(f).sn));
  const d = (que: string, f: number, cuanto: string, sugerencia: string) => ({texto: nombre, cuadro: f, que, cuanto, sugerencia});
  for (const l of [...(o.letra ?? []), ...(c.letra ?? [])]) {
    let k = Infinity;
    let fk = a;
    for (let f = a; f < b; f++) {
      const z = zoom(f);
      if (z < k) [k, fk] = [z, f];
    }
    const v = altoVisible(l);
    const n = letrasBloque(l.txt);
    if (l.serie && n > MAX_LETRAS_SERIE)
      falla(`zona: "${nombre}": "${l.txt}" tiene ${n} letras (serie: máx ${MAX_LETRAS_SERIE} por bloque)`,
        d("serie: letras por bloque", a, `${n} letras (máx ${MAX_LETRAS_SERIE})`, "partir el bloque"));
    if (v.xPx !== undefined && v.xPx * k < MIN_X_SERIE - 1e-6)
      falla(`zona: "${nombre}": la x-height de ${l.familia} ${l.tam} px se ve de ${(v.xPx * k).toFixed(0)} px ${cuando(fk)} ` +
        `(${v.xEm!.toFixed(2)} em; serie: mín ${MIN_X_SERIE}): tam ${Math.ceil(v.minimo / k)} o más`,
        d("x-height de la serie", fk, `${(v.xPx * k).toFixed(0)} px (mín ${MIN_X_SERIE})`, `tam ${Math.ceil(v.minimo / k)} o más, u otra fuente`));
    if (v.px * k < MIN_LETRA - 1e-6)
      falla(`zona: "${nombre}": "${l.txt}" se ve de ${(v.px * k).toFixed(0)} px ${cuando(fk)} (${v.que} de ${l.familia} ` +
        `${v.em.toFixed(2)} em x ${l.tam} px${k !== 1 ? ` x cámara ${k.toFixed(3)}` : ""}; mín ${MIN_LETRA}): tam ${Math.ceil(v.minimo / k)} o más`,
        d("letra visible", fk, `${(v.px * k).toFixed(0)} px (mín ${MIN_LETRA})`, `tam ${Math.ceil(v.minimo / k)} o más`));
  }
  // Por cuadro. Fuera de validar tira en el primero (como siempre); en validar anota cada problema una vez: su primer
  // cuadro, en cuántos cuadros pasa y el peor valor (con la sugerencia para el peor).
  const malos = new Map<string, {f: number; n: number; peor: number; msg: string; cuanto: string; sug: string}>();
  const mal = (que: string, f: number, peor: number, msg: string, cuanto: string, sug: string) => {
    if (!juntando()) throw new Error(msg);
    const m = malos.get(que);
    if (!m) malos.set(que, {f, n: 1, peor, msg, cuanto, sug});
    else {
      m.n++;
      if (peor > m.peor) Object.assign(m, {peor, cuanto, sug});
    }
  };
  const coma = (v: number, n = 0) => v.toFixed(n).replace(".", ",");
  const enEscena = (k: number) => (modo === "escena" && k > 1.005 ? ` en escena (la cámara lo agranda x${coma(k, 2)})` : "");
  for (let f = a; f < b; f++) {
    const real = enPantalla(c, f, modo);
    const k = zoom(f);
    const fuera = fueraDeZona(real, o.feed);
    if (fuera) {
      const arriba = o.feed ? SEGURA.feed : SEGURA.y0;
      const [iz, de, ar, ab] = [SEGURA.x0 - real.x0, real.x1 - SEGURA.x1, arriba - real.y0, real.y1 - SEGURA.y1];
      const [px, hacia] = ([[iz, "a la derecha"], [de, "a la izquierda"], [ar, "más abajo"], [ab, "más arriba"]] as [number, string][])
        .reduce((m, x) => (x[0] > m[0] ? x : m));
      // si sale por los dos lados no se arregla moviéndolo: sobra tamaño
      const sug = iz > 0 && de > 0 ? `más chico: sobran ${Math.ceil((iz + de) / k)} px de ancho${enEscena(k)}`
        : ar > 0 && ab > 0 ? `más chico: sobran ${Math.ceil((ar + ab) / k)} px de alto${enEscena(k)}`
        : `${Math.ceil(px / k)} px ${hacia}${enEscena(k)} o más chico`;
      mal("sale de la zona", f, px, `zona: "${nombre}" sale de la zona segura en el cuadro ${f} (${(f / FPS).toFixed(2)} s): ${fuera}`,
        fuera.replace(/(\d)\.(\d)/g, "$1,$2"), sug);
    }
    if (o.boca === false) continue;
    if (seTocan(real, bocaEn(f, "pantalla"), MARGEN_CARA.boca))
      mal("tapa la boca", f, 0, `zona: "${nombre}" tapa la boca en el cuadro ${f} (${(f / FPS).toFixed(2)} s)`, "pisa la boca (+10 px)",
        "a un costado o abajo del mentón (validar --lugar)");
    if (seTocan(real, ojosEn(f, "pantalla"), MARGEN_CARA.ojos))
      mal("tapa los ojos", f, 0, `zona: "${nombre}" tapa los ojos en el cuadro ${f} (${(f / FPS).toFixed(2)} s)`, "pisa ojos o cejas (+30 px)",
        "a un costado o arriba del pelo (validar --lugar)");
    if (o.pelo === false) continue;
    const sil = silueta(real, f);
    const minSil = o.silueta ?? SILUETA;
    if (sil.sobre > 0)
      mal("sobre el pelo", f, sil.sobre, `zona: "${nombre}" queda sobre el pelo de Persona ${cuando(f)}: ${(sil.sobre * 100).toFixed(1)} % de la caja ` +
        `(máx 0 %): más arriba, a un costado o más chico`, `${sil.sobre < 0.001 ? "<0,1" : coma(sil.sobre * 100, 1)} % de la caja (máx 0)`,
        "más arriba, a un costado o más chico (validar --lugar)");
    else if (sil.dist < minSil)
      mal("pegado a la silueta", f, minSil - sil.dist, `zona: "${nombre}" queda a ${sil.dist.toFixed(0)} px de la silueta de Persona ${cuando(f)} ` +
        `(mín ${minSil}): más lejos o más chico`, `a ${sil.dist.toFixed(0)} px (mín ${minSil})`,
        `alejarlo ${Math.ceil((minSil - sil.dist) / k)} px${enEscena(k)} o más chico`);
  }
  for (const [que, m] of malos)
    falla(m.msg, {texto: nombre, cuadro: m.f, que, cuanto: m.n > 1 ? `${m.cuanto} (el peor; ${m.n} cuadros)` : m.cuanto, sugerencia: m.sug});
};

// ---------------------------------------------------------------- detrás de la cabeza (control.md:57-58)
/** Lo que va detrás de Persona, por palabra y por cuadro (con la cámara): la cabeza tapa 10-25 % (min-max, objetivo de
 *  detrasDeLaCabeza) del final o del medio de una palabra de 6 letras o más. Error (chequearDetras) si una palabra
 *  tapada (> 1 %) tiene < 6 letras o números, si su primera letra queda tapada > 50 % o la palabra > 40 % (el peor
 *  cuadro). Cabeza = pelo (siluetas.json) + caja de la cara hasta el mentón (caras.json, boca.json). */
export const DETRAS = {min: 0.1, max: 0.25, tope: 0.4, primera: 0.5, letras: 6, tapada: 0.01} as const;
const FILAS = new Map<number, Map<number, number[]>>();
const filasDe = (i: number) => {
  let m = FILAS.get(i);
  if (!m) {
    m = new Map();
    const r = SIL.cuadros[i] ?? [];
    for (let j = 0; j < r.length; j += 3) m.set(r[j], [...(m.get(r[j]) ?? []), r[j + 1], r[j + 2]]);
    FILAS.set(i, m);
  }
  return m;
};
/** ¿El punto (x, y) de pantalla cae sobre la cabeza de Persona en el cuadro f? */
const enCabeza = (x: number, y: number, i: number) => {
  const p = aCrudo(x, y, i);
  const [cx, cy, cw] = CARAS[i].cara_px;
  const yb = BOCA[i].menton_px[1] + BOCA[i].menton_px[3];
  if (p.x >= cx && p.x <= cx + cw && p.y >= cy && p.y <= yb) return true;
  const t = filasDe(i).get(Math.floor(p.y / SIL.escala));
  if (!t) return false;
  const u = p.x / SIL.escala;
  for (let j = 0; j < t.length; j += 2) if (u >= t[j] && u < t[j + 1]) return true;
  return false;
};
/** Parte (0-1) de la caja (diseñada en `modo`) que tapa la cabeza en el cuadro f. paso = px entre muestras. */
export const tapado = (c: Caja, f: number, modo: Modo = "escena", paso = 4) => {
  const i = idx(f);
  const r = enPantalla(c, i, modo);
  let n = 0;
  let t = 0;
  for (let y = r.y0 + paso / 2; y < r.y1; y += paso)
    for (let x = r.x0 + paso / 2; x < r.x1; x += paso) {
      n++;
      if (enCabeza(x, y, i)) t++;
    }
  return n ? t / n : 0;
};
export type PalabraDetras = {txt: string; caja: Caja; primera: Caja};
/** Cajas de cada palabra y de su primera letra (o número) de una línea centrada en la caja `c` (alto = el de c). */
export const palabrasDe = (txt: string, c: Caja, tam: number, o: OpcionesTexto = {}): PalabraDetras[] => {
  const w = (t: string) => (t ? medirTexto(t, tam, {...o, estimado: true}).w + (o.espaciado ?? 0) : 0);
  const x0 = (c.x0 + c.x1) / 2 - (w(txt) - (o.espaciado ?? 0)) / 2;
  return [...txt.matchAll(/\S+/g)].map((m) => {
    const a = x0 + w(txt.slice(0, m.index));
    const j = Math.max(0, m[0].search(/[\p{L}\p{N}]/u));
    const p = a + w(m[0].slice(0, j));
    return {txt: m[0], caja: {...c, x0: a, x1: a + w(m[0]) - (o.espaciado ?? 0)}, primera: {...c, x0: p, x1: p + w(m[0][j] ?? "")}};
  });
};
/** Problemas de una línea detrás de la cabeza en [a, b) (cada `salto` cuadros): por palabra, tapado máximo, mediano y
 *  de la primera letra. */
const medirDetras = (ps: PalabraDetras[], a: number, b: number, salto = 1, paso = 4) =>
  ps.map((p) => {
    const tap: number[] = [];
    let primera = 0;
    let fp = a;
    let fm = a;
    for (let f = a; f < b; f += salto) {
      const v = tapado(p.caja, f, "escena", paso);
      if (v > Math.max(...tap, -1)) fm = f;
      tap.push(v);
      const q = tapado(p.primera, f, "escena", paso);
      if (q > primera) [primera, fp] = [q, f];
    }
    const orden = [...tap].sort((x, y) => x - y);
    const n = letrasBloque(p.txt);
    const corta = n < DETRAS.letras || /\d/.test(p.txt);
    const max = orden[orden.length - 1] ?? 0;
    const mal: [string, number, string, string][] = [];
    if (corta && max > DETRAS.tapada)
      mal.push([`palabra corta o número detrás`, fm, `"${p.txt}" (${n} letras) tapada ${(max * 100).toFixed(0)} %`,
        `que la cabeza tape solo palabras de ${DETRAS.letras}+ letras (h.detrasDeLaCabeza) o ponerla adelante`]);
    if (primera > DETRAS.primera)
      mal.push([`primera letra tapada`, fp, `"${p.txt}": la "${p.txt.match(/[\p{L}\p{N}]/u)?.[0] ?? p.txt[0]}" tapada ${(primera * 100).toFixed(0)} % (máx ${DETRAS.primera * 100})`,
        `que tape el medio o el final de la palabra: h.detrasDeLaCabeza u otra y`]);
    if (max > DETRAS.tope)
      mal.push([`palabra tapada de más`, fm, `"${p.txt}" tapada ${(max * 100).toFixed(0)} % (máx ${DETRAS.tope * 100})`,
        `más arriba o más grande (h.detrasDeLaCabeza)`]);
    return {txt: p.txt, max, mediana: orden[Math.floor(orden.length / 2)] ?? 0, larga: !corta, mal};
  });
/** Error (falla) por cada palabra de lo que va detrás que rompe la regla. */
export const chequearDetras = (nombre: string, ps: PalabraDetras[], f0: number, f1: number) => {
  const a = idx(f0);
  const b = Math.min(DURACION, Math.max(a + 1, Math.ceil(f1)));
  for (const r of medirDetras(ps, a, b))
    for (const [que, f, cuanto, sug] of r.mal)
      falla(`zona: "${nombre}" detrás de la cabeza: ${cuanto} en el cuadro ${f} (${(f / FPS).toFixed(2)} s) -> ${sug}`,
        {texto: nombre, cuadro: f, que: `detrás: ${que}`, cuanto, sugerencia: sug});
};
/** y (escena) para una línea detrás de la cabeza centrada en x: sin romper la regla y con la palabra más tapada (de 6+
 *  letras) a 10-25 % (mediana; lo más cerca de 17,5 %). Si ninguna y sirve, Error (en validar, falla) y la menos mala. */
export const detrasDeLaCabeza = (txt: string, ini: number, fin: number, tam: number, o: OpcionesTexto = {}, x = W / 2) => {
  const [a, b] = rango(ini, fin);
  const ancho = medirTexto(txt, tam, {...o, estimado: true}).w + 2;
  const arriba = topeArriba(a, b, "escena", false) + tam / 2;
  const abajo = topeAbajo(a, b, "escena") - tam / 2;
  const salto = Math.max(1, Math.round((b - a) / 12));
  let mejor: {y: number; puntos: number; malos: number} | undefined;
  for (let y = Math.ceil(arriba); y <= abajo; y += 6) {
    const rs = medirDetras(palabrasDe(txt, cajaCentro(x, y, ancho, tam), tam, o), a, b, salto, 8);
    const malos = rs.reduce((s, r) => s + r.mal.length, 0);
    const md = Math.max(0, ...rs.filter((r) => r.larga).map((r) => r.mediana));
    const puntos = malos * 10 + (md < DETRAS.min || md > DETRAS.max ? 1 : 0) + Math.abs(md - (DETRAS.min + DETRAS.max) / 2);
    if (!mejor || puntos < mejor.puntos) mejor = {y, puntos, malos};
  }
  if (!mejor) throw new Error(`detrasDeLaCabeza: "${txt}" de ${tam} px no entra en la zona entre ${ini} y ${fin} s`);
  if (mejor.malos)
    falla(`detrasDeLaCabeza: "${txt}" no tiene una y que cumpla la regla de detrás (control.md:57-58): otro tamaño, otro texto u otro plano`,
      {texto: `detrás "${txt}"`, cuadro: a, que: "detrás sin lugar", cuanto: `${mejor.malos} problemas en la mejor y (${mejor.y})`,
        sugerencia: "otro tamaño, otro texto (6+ letras) u otro plano"});
  return mejor.y;
};

// ---------------------------------------------------------------- dónde entra un texto
const rango = (ini: number, fin: number): [number, number] => {
  const a = idx(cuadro(ini));
  return [a, Math.min(DURACION, Math.max(a + 1, cuadro(fin)))];
};
/** y mínima (arriba) de una caja en `modo` para que en pantalla no pase el borde de arriba de la zona en [a, b). */
const topeArriba = (a: number, b: number, modo: Modo, feed: boolean) => {
  const y0 = feed ? SEGURA.feed : SEGURA.y0;
  if (modo === "pantalla") return y0;
  let t = -Infinity;
  for (let f = a; f < b; f++) {
    const {co, sn, by} = relativa(f);
    for (const x of [SEGURA.x0, SEGURA.x1]) t = Math.max(t, (y0 - by - sn * x) / co);
  }
  return t + 0.5;
};
/** y máxima (abajo) de una caja en `modo` para que en pantalla no pase el borde de abajo de la zona en [a, b). */
const topeAbajo = (a: number, b: number, modo: Modo) => {
  if (modo === "pantalla") return SEGURA.y1;
  let t = Infinity;
  for (let f = a; f < b; f++) {
    const {co, sn, by} = relativa(f);
    for (const x of [SEGURA.x0, SEGURA.x1]) t = Math.min(t, (SEGURA.y1 - by - sn * x) / co);
  }
  return t - 0.5;
};

/** y del centro de un texto de `alto` px arriba de la cabeza entre `ini` y `fin` (s): sobre el pelo si hay lugar; si
 *  no, lo más arriba que deja la zona (sobre la frente). Tira Error si así igual pisa los ojos o las cejas. */
export const sobreLaCabeza = (ini: number, fin: number, alto: number, margen = 24, modo: Modo = "escena", feed = false) => {
  const [a, b] = rango(ini, fin);
  let pelo = Infinity;
  let ojos = Infinity;
  for (let f = a; f < b; f++) {
    const c = caraEn(f, modo);
    pelo = Math.min(pelo, c.y0 - PELO * (c.y1 - c.y0));
    const r = SIL.cuadros[f] ?? [];
    for (let j = 0; j < r.length; j += 3) pelo = Math.min(pelo, punto(((r[j + 1] + r[j + 2]) / 2) * SIL.escala, r[j] * SIL.escala, f, modo).y);
    ojos = Math.min(ojos, ojosEn(f, modo).y0);
  }
  // a SILUETA px (+6 por el ruido de la cámara) del punto más alto del pelo (siluetas.json) en todo el tramo
  const y = Math.max(pelo - Math.max(margen, SILUETA + 6) - alto / 2, topeArriba(a, b, modo, feed) + alto / 2);
  const tope = topeArriba(a, b, modo, feed);
  const quien = `texto de ${alto.toFixed(0)} px arriba de la cabeza (${ini.toFixed(2)}-${fin.toFixed(2)} s)`;
  if (y + alto / 2 > pelo - SILUETA)
    falla(`zona: un texto de ${alto} px no entra arriba del pelo entre ${ini.toFixed(2)} y ${fin.toFixed(2)} s ` +
      `(la zona empieza en y ${feed ? SEGURA.feed : SEGURA.y0} y el pelo en y ${pelo.toFixed(0)}; hace falta ${SILUETA} px ` +
      `de aire): más chico, a un costado o abajo del mentón`, {texto: quien, cuadro: a, que: "no entra arriba del pelo",
      cuanto: `${alto.toFixed(0)} px en ${Math.max(0, Math.floor(pelo - SILUETA - tope))} px`, sugerencia: "más chico, a un costado o abajo del mentón (validar --lugar)"});
  else if (y + alto / 2 > ojos - MARGEN_CARA.ojos)
    falla(`zona: un texto de ${alto} px no entra arriba de la cabeza entre ${ini.toFixed(2)} y ${fin.toFixed(2)} s ` +
      `(la zona empieza en y ${feed ? SEGURA.feed : SEGURA.y0} y los ojos en y ${ojos.toFixed(0)}): más chico, o abajo del mentón`,
      {texto: quien, cuadro: a, que: "no entra arriba de la cabeza", cuanto: `${alto.toFixed(0)} px en ${Math.max(0, Math.floor(ojos - MARGEN_CARA.ojos - tope))} px`,
        sugerencia: "más chico o abajo del mentón (validar --lugar)"});
  return y;
};

/** y del centro de un texto de `alto` px abajo del mentón entre `ini` y `fin` (s), a `margen` px de la punta. Si no
 *  entra en la zona, sube lo justo (sobre el mentón, nunca sobre la boca: si no, tira Error). */
export const bajoElMenton = (ini: number, fin: number, alto: number, margen: number = SUBTITULOS.margenMenton, modo: Modo = "escena") => {
  const [a, b] = rango(ini, fin);
  let menton = -Infinity;
  let boca = -Infinity;
  for (let f = a; f < b; f++) {
    menton = Math.max(menton, mentonEn(f, modo).y1);
    boca = Math.max(boca, bocaEn(f, modo).y1);
  }
  const y = Math.min(menton + margen + alto / 2, topeAbajo(a, b, modo) - alto / 2);
  if (y - alto / 2 < boca + MARGEN_CARA.boca)
    falla(`zona: un texto de ${alto} px no entra abajo del mentón entre ${ini.toFixed(2)} y ${fin.toFixed(2)} s ` +
      `(la boca termina en y ${boca.toFixed(0)} y la zona en y ${SEGURA.y1}): más chico`,
      {texto: `texto de ${alto.toFixed(0)} px bajo el mentón (${ini.toFixed(2)}-${fin.toFixed(2)} s)`, cuadro: a, que: "no entra bajo el mentón",
        cuanto: `${alto.toFixed(0)} px en ${Math.max(0, Math.floor(topeAbajo(a, b, modo) - boca - MARGEN_CARA.boca))} px (boca hasta y ${boca.toFixed(0)})`,
        sugerencia: "más chico, otra fuente o cerrar el plano de esa pieza (validar --lugar)"});
  return y;
};

// ---------------------------------------------------------------- lugar libre por pieza (scripts/validar.mjs --lugar)
/** Por pieza, en px de PANTALLA y en todos sus cuadros (deriva, ruido y golpes): alto libre arriba del pelo (a SILUETA
 *  px), bajo el mentón (a margenMenton) y bajo la boca (lo más que sube un texto), y ancho libre a cada costado de la
 *  cabeza (a SILUETA px de pelo, manos y cara) en tres franjas: esquina (los 100 px de arriba de la zona), lado (de ahí
 *  a ojos - 30) y cara (de ahí al mentón). zoom: cuánto crece en esa pieza un texto en escena (dentro de <Camara>)
 *  respecto del arranque del plano: su lugar en escena es el de la tabla dividido por el zoom. */
export const lugares = () =>
  PIEZAS.map((p) => {
    let pelo = Infinity, ojos = Infinity, menton = -Infinity, boca = -Infinity, zoom = 0;
    const esq = SEGURA.y0 + 100;
    const lado = {esquina: [Infinity, -Infinity], lado: [Infinity, -Infinity], cara: [Infinity, -Infinity]};
    const sumar = (k: keyof typeof lado, x0: number, x1: number) => {
      lado[k] = [Math.min(lado[k][0], x0), Math.max(lado[k][1], x1)];
    };
    for (let f = p.ini; f < p.fin; f++) {
      const c = caraEn(f, "pantalla");
      const o = ojosEn(f, "pantalla").y0 - MARGEN_CARA.ojos;
      const m = mentonEn(f, "pantalla").y1;
      let top = c.y0 - PELO * (c.y1 - c.y0);
      sumar("cara", c.x0, c.x1);
      if (c.y0 < o) sumar("lado", c.x0, c.x1);
      const r = SIL.cuadros[f] ?? [];
      for (let j = 0; j < r.length; j += 3) {
        const y = r[j] * SIL.escala;
        const a = punto(r[j + 1] * SIL.escala, y, f, "pantalla");
        const b = punto(r[j + 2] * SIL.escala, y, f, "pantalla");
        const fy = Math.min(a.y, b.y);
        top = Math.min(top, fy);
        if (fy > m) continue;
        sumar(fy < esq ? "esquina" : fy < o ? "lado" : "cara", Math.min(a.x, b.x), Math.max(a.x, b.x));
      }
      pelo = Math.min(pelo, top);
      ojos = Math.min(ojos, o);
      menton = Math.max(menton, m);
      boca = Math.max(boca, bocaEn(f, "pantalla").y1);
      const rl = relativa(f);
      zoom = Math.max(zoom, Math.hypot(rl.co, rl.sn));
    }
    const pos = (v: number) => Math.max(0, Math.floor(v));
    // sin nada en la franja: todo el ancho de la zona
    const libre = (b: number[]) => (b[0] > b[1] ? {izq: SEGURA.x1 - SEGURA.x0, der: SEGURA.x1 - SEGURA.x0}
      : {izq: pos(b[0] - SILUETA - SEGURA.x0), der: pos(SEGURA.x1 - b[1] - SILUETA)});
    const c = camara(p.ini);
    return {
      n: p.n, f0: p.ini, f1: p.fin, plano: c.plano, nivel: PLANOS[c.plano].nivel, escala: c.s, zoom,
      arriba: pos(pelo - SILUETA - SEGURA.y0), bajoMenton: pos(SEGURA.y1 - menton - SUBTITULOS.margenMenton),
      bajoBoca: pos(SEGURA.y1 - boca - MARGEN_CARA.boca), ancho: SEGURA.x1 - SEGURA.x0,
      esquina: libre(lado.esquina), lado: {alto: pos(ojos - esq), ...libre(lado.lado)}, cara: {alto: pos(menton - ojos), ...libre(lado.cara)},
    };
  });

// ---------------------------------------------------------------- herramientas para plan() de estilo.ts
export type Herramientas = {
  /** segundo en que empieza la palabra (base.ts) */
  Q: typeof Q;
  QFin: typeof QFin;
  /** segundos -> cuadro */
  cuadro: typeof cuadro;
  /** segundo del próximo corte después de `s` (o el final del video) */
  corte: (s: number) => number;
  /** centro de la cara en `s`, en coordenadas de escena (y su caja) */
  cabeza: (s: number) => {x: number; y: number; caja: Caja};
  /** y del centro de un texto de `alto` px arriba de la cabeza (margen 24; modo "escena" o "pantalla" si va fijo) */
  sobreLaCabeza: (ini: number, fin: number, alto: number, margen?: number, modo?: Modo) => number;
  /** y del centro de un texto de `alto` px abajo del mentón (margen SUBTITULOS.margenMenton; modo como arriba) */
  bajoElMenton: (ini: number, fin: number, alto: number, margen?: number, modo?: Modo) => number;
  /** ancho y alto (tam·1,15) en px de una línea, con la cuenta del chequeo (anchos.json). letra: clave de LETRA o
   *  {familia, peso}; por defecto LETRA.sans */
  medir: (txt: string, tam: number, letra?: QueLetra, o?: {italica?: boolean; espaciado?: number}) => {w: number; h: number};
  /** y (escena) de una línea detrás de la cabeza (gigante: x 540, letra "gigante", espaciado 2) para que tape 10-25 %
   *  del medio o del final de una palabra de 6+ letras, sin romper la regla de detrás (control.md:57-58). o.x: centro (540) */
  detrasDeLaCabeza: (txt: string, ini: number, fin: number, tam: number, letra?: QueLetra, o?: {espaciado?: number; x?: number}) => number;
  /** caja de ancho w y alto h centrada en (x, y) */
  cajaCentro: (x: number, y: number, w: number, h: number) => Caja;
  /** caja de una línea de texto centrada en (x, y): ancho medido, alto = tam (como se dibuja, lineHeight 1) */
  cajaTexto: (txt: string, x: number, y: number, tam: number, letra?: QueLetra, o?: {italica?: boolean; espaciado?: number}) => Caja;
};
export type QueLetra = keyof typeof LETRA | Letra;
const deLetra = (l: QueLetra = "sans"): Letra => (typeof l === "string" ? LETRA[l] : l);
const medir: Herramientas["medir"] = (txt, tam, letra, o = {}) => {
  const l = deLetra(letra);
  return medirTexto(txt, tam, {letra: l.familia, peso: l.peso, italica: o.italica, espaciado: o.espaciado, estimado: true});
};

export const herramientas: Herramientas = {
  Q,
  QFin,
  cuadro,
  corte: (s) => corteSiguiente(idx(cuadro(s))) / FPS,
  cabeza: (s) => {
    const f = idx(cuadro(s));
    const [cx, cy] = CARAS[f].centro_px;
    return {...punto(cx, cy, f, "escena"), caja: caraEn(f, "escena")};
  },
  sobreLaCabeza: (ini, fin, alto, margen, modo) => sobreLaCabeza(ini, fin, alto, margen, modo),
  bajoElMenton: (ini, fin, alto, margen, modo) => bajoElMenton(ini, fin, alto, margen, modo),
  medir,
  detrasDeLaCabeza: (txt, ini, fin, tam, letra = "gigante", o = {espaciado: 2}) => {
    const l = deLetra(letra);
    return detrasDeLaCabeza(txt, ini, fin, tam, {letra: l.familia, peso: l.peso, espaciado: o.espaciado}, o.x);
  },
  cajaCentro,
  cajaTexto: (txt, x, y, tam, letra, o) => {
    const l = deLetra(letra);
    return {...cajaCentro(x, y, medir(txt, tam, letra, o).w, tam), letra: [{txt, tam, familia: l.familia, peso: l.peso, italica: o?.italica}]};
  },
};

// ---------------------------------------------------------------- composición Guia
const el = React.createElement;
const ROJO = "rgba(255,0,0,0.28)";
const banda = (left: number, top: number, width: number, height: number) =>
  el("div", {style: {position: "absolute", left, top, width, height, background: ROJO}});
const marco = (c: Caja, color: string) =>
  el("div", {style: {position: "absolute", left: c.x0, top: c.y0, width: c.x1 - c.x0, height: c.y1 - c.y0, border: `3px solid ${color}`, boxSizing: "border-box"}});

/** Encima de lo que tenga adentro: franjas rojas fuera de SEGURA, línea del Feed (y 292) y, en pantalla, la cara
 *  (celeste), los ojos y la boca (rojo, con su margen) y el mentón (amarillo). En Root: <Guia><Demo /></Guia>. */
export const Guia: React.FC<{children?: React.ReactNode}> = ({children}) => {
  const f = useCurrentFrame();
  return el(
    AbsoluteFill,
    null,
    children,
    el(
      AbsoluteFill,
      {style: {pointerEvents: "none"}},
      banda(0, 0, W, SEGURA.y0),
      banda(0, SEGURA.y1, W, H - SEGURA.y1),
      banda(0, SEGURA.y0, SEGURA.x0, SEGURA.y1 - SEGURA.y0),
      banda(SEGURA.x1, SEGURA.y0, W - SEGURA.x1, SEGURA.y1 - SEGURA.y0),
      el("div", {style: {position: "absolute", left: 0, top: SEGURA.feed, width: W, borderTop: "3px dashed rgba(255,0,0,0.8)"}}),
      marco(caraEn(f, "pantalla"), "#3BD5FF"),
      marco(crecer(ojosEn(f, "pantalla"), MARGEN_CARA.ojos), "#FF3030"),
      marco(crecer(bocaEn(f, "pantalla"), MARGEN_CARA.boca), "#FF3030"),
      marco(mentonEn(f, "pantalla"), "#FFD23F"),
    ),
  );
};
