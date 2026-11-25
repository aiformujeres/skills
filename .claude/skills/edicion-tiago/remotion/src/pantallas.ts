// El plan del estilo una sola vez, chequeado (corre también en node: de graficos.tsx solo toma el tipo).
// - PLAN = plan(herramientas). Cada pantalla pasa por chequear() al cargar: si sale de la zona segura o tapa boca u ojos,
//   tira Error y no hay Studio, render ni mezcla. Vale igual para los tipos de graficos.tsx y los de TIPOS_PROPIOS.
// - capaDe / ventana / cajaDe: dónde va, cuándo se ve y su caja quieta (las usan Demo, graficos, exportar).
// - SE_VE: palabras que el plan muestra en pantalla y cuándo (los subtítulos las salteán: hueco).
import {RITMO} from "./movimiento";
import {cuadro} from "./base";
import {camara} from "./camara";
import {ponerTapas} from "./tapa";
import {LETRA, TIPOS_PROPIOS, plan, type Letra, type Pantalla} from "./estilo";
import type {Capa, TipoPropio, Tiempos} from "./propios";
import {cajaCentro, chequear, chequearDetras, herramientas, medirTexto, palabrasDe, type Caja, type LetraVisible, type PalabraDetras} from "./zona";

export const PLAN = plan(herramientas);

const NATIVOS = ["gigante", "serif", "anton", "palabra", "pildora", "contador", "circulo", "flecha"];
const PROPIOS = TIPOS_PROPIOS as unknown as Record<string, TipoPropio<Tiempos & Record<string, unknown>>>;
for (const n of Object.keys(PROPIOS)) if (NATIVOS.includes(n)) throw new Error(`estilo: el tipo propio "${n}" ya existe en graficos.tsx (otro nombre)`);

/** El tipo propio de un elemento (undefined si es de graficos.tsx). Tira Error si el tipo no existe. */
export const propio = (el: Pantalla) => {
  if (NATIVOS.includes(el.tipo)) return undefined;
  const t = PROPIOS[el.tipo];
  if (!t) throw new Error(`estilo: tipo "${el.tipo}" no existe (ni en graficos.tsx ni en TIPOS_PROPIOS)`);
  return t;
};

/** detras (gigante detrás de Persona), frente (escena, con la cámara) o pantalla (fijo, fuera de <Camara>). */
export const capaDe = (el: Pantalla): Capa => {
  const p = propio(el);
  if (p) return p.capa ?? "frente";
  return el.tipo === "gigante" && el.detras !== false ? "detras" : "frente";
};
export const detras = (el: Pantalla) => capaDe(el) === "detras";

/** Cuadros [f0, f1) en que se ve (los de tiemposDe de graficos.tsx, más el cruce si rueda al salir). */
export const ventana = (el: Pantalla): [number, number] => {
  const ini = cuadro(el.ini);
  const extra = "rodarSalida" in el && el.rodarSalida ? RITMO.cruce : 0;
  return [ini, ini + Math.max(1, cuadro(el.fin) - ini) + extra];
};

const est = (l: Letra) => ({letra: l.familia, peso: l.peso, estimado: true});
const unir = (a: Caja, b: Caja): Caja => ({x0: Math.min(a.x0, b.x0), y0: Math.min(a.y0, b.y0), x1: Math.max(a.x1, b.x1), y1: Math.max(a.y1, b.y1)});
const escalar = (c: Caja, x: number, y: number, k: number): Caja => ({x0: x + (c.x0 - x) * k, y0: y + (c.y0 - y) * k, x1: x + (c.x1 - x) * k, y1: y + (c.y1 - y) * k});
/** El contador late x1,09 al llegar, con opacidad plena: su caja ya lo incluye. */
const LATIDO = 1.09;

/** Caja quieta (sin entrada ni salida) de una pantalla, en su capa; su texto y su letra en px. */
export const cajaDe = (el: Pantalla): {caja: Caja; texto: string; letra: number} => {
  const p = propio(el);
  if (p) {
    const e = el as unknown as Tiempos & Record<string, unknown>;
    const texto = p.texto ? p.texto(e) : typeof e.txt === "string" ? e.txt : "";
    return {caja: p.caja(e, herramientas), texto, letra: typeof e.tam === "number" ? e.tam : 0};
  }
  const e = el as Exclude<Pantalla, {tipo: keyof typeof TIPOS_PROPIOS}>;
  switch (e.tipo) {
    case "gigante":
    case "anton": {
      const x = e.tipo === "gigante" ? 540 : e.x;
      const w = medirTexto(e.txt, e.tam, {...est(e.tipo === "gigante" ? LETRA.gigante : LETRA.titulo), espaciado: 2}).w + 2;
      return {caja: cajaCentro(x, e.y, w, e.tam), texto: e.txt, letra: e.tam};
    }
    case "serif":
      return {caja: cajaCentro(e.x, e.y, medirTexto(e.txt, e.tam, {...est(LETRA.serif), italica: e.italica}).w, e.tam), texto: e.txt, letra: e.tam};
    case "palabra":
      return {caja: cajaCentro(e.x, e.y, medirTexto(e.txt, e.tam, est(e.letra ?? LETRA.sans)).w, e.tam), texto: e.txt, letra: e.tam};
    case "pildora": {
      const w = medirTexto(e.txt, e.tam, {...est(LETRA.sans), espaciado: -1}).w + (e.icono ? 44 + e.alto - 36 + 21 : 47) + 47;
      return {caja: cajaCentro(e.x, e.y, w, e.alto), texto: e.txt, letra: e.tam};
    }
    case "contador": {
      const puntos = e.puntos ? Math.floor((e.digitos - 1) / 3) : 0;
      const w = medirTexto(e.prefijo + e.sufijo + ".".repeat(puntos), e.tam, est(LETRA.titulo)).w + e.digitos * 0.48 * e.tam;
      let c = cajaCentro(e.x, e.y, w, e.tam * 1.08);
      if (e.sub) {
        const ts = e.tamSub ?? 56;
        c = unir(c, cajaCentro(e.x, e.y + e.tam * 0.62, medirTexto(e.sub, ts, est(LETRA.serif)).w, ts));
      }
      const num = `${e.prefijo}${String(e.hasta).padStart(e.digitos, "0")}${e.sufijo}`;
      return {caja: escalar(c, e.x, e.y, LATIDO), texto: e.sub ? `${num} ${e.sub}` : num, letra: e.tam};
    }
    case "circulo": {
      const D = Math.round(e.ancho * 1.32);
      return {caja: cajaCentro(e.x, e.y, D, D + (e.flotar ? 20 : 0)), texto: e.src, letra: 0};
    }
    case "flecha":
      return {caja: {x0: 470, y0: e.y - 70, x1: 610, y1: e.y + 112}, texto: "", letra: 0};
  }
};

/** Textos de una pantalla para medir su letra visible (los propios la traen en su caja si usan h.cajaTexto). */
export const letrasDe = (el: Pantalla): LetraVisible[] => {
  if (propio(el)) return [];
  const e = el as Exclude<Pantalla, {tipo: keyof typeof TIPOS_PROPIOS}>;
  const l = (txt: string, tam: number, x: Letra, italica?: boolean): LetraVisible => ({txt, tam, familia: x.familia, peso: x.peso, italica});
  switch (e.tipo) {
    case "gigante": return [l(e.txt, e.tam, LETRA.gigante)];
    case "anton": return [l(e.txt, e.tam, LETRA.titulo)];
    case "serif": return [l(e.txt, e.tam, LETRA.serif, e.italica)];
    case "palabra": return [l(e.txt, e.tam, e.letra ?? LETRA.sans)];
    case "pildora": return [l(e.txt, e.tam, LETRA.sans)];
    case "contador": return [l(`${e.prefijo}${e.hasta}${e.sufijo}`, e.tam, LETRA.titulo), ...(e.sub ? [l(e.sub, e.tamSub ?? 56, LETRA.serif)] : [])];
    default: return [];
  }
};

/** Palabras de lo que va detrás de Persona (cajas en escena) para la regla de detrás (control.md:57-58). */
const palabrasDetras = (el: Pantalla, caja: Caja, texto: string): PalabraDetras[] => {
  if (el.tipo === "gigante") return palabrasDe(el.txt, caja, el.tam, {letra: LETRA.gigante.familia, peso: LETRA.gigante.peso, espaciado: 2});
  const l = caja.letra?.[0];
  if (l) return palabrasDe(l.txt, caja, l.tam, {letra: l.familia, peso: l.peso, italica: l.italica});
  const n = Math.max(1, Array.from(texto).length);
  return texto.trim() ? [{txt: texto, caja, primera: {...caja, x1: caja.x0 + (caja.x1 - caja.x0) / n}}] : [];
};

// tapas (placa o tarjeta que achica a Persona): antes de chequear, para medir la cara donde se ve de verdad
export const tapaDe = (el: Pantalla) => {
  const p = propio(el);
  return p?.tapa ? p.tapa(el as unknown as Tiempos & Record<string, unknown>) : undefined;
};
ponerTapas(
  PLAN.pantallas.flatMap((el) => {
    const t = tapaDe(el);
    if (!t) return [];
    const [f0, f1] = ventana(el);
    return [{...t, f0, f1}];
  }),
  camara,
);

PLAN.pantallas.forEach((el, i) => {
  if (tapaDe(el)) return; // es el cuadro de Persona (sus textos van aparte y se chequean contra la cara en la tapa)
  const {caja, texto} = cajaDe(el);
  const [f0, f1] = ventana(el);
  const capa = capaDe(el);
  const nombre = `pantalla ${i} ${el.tipo} "${texto}"`;
  chequear(nombre, caja, f0, f1, {boca: capa !== "detras", modo: capa === "pantalla" ? "pantalla" : "escena", letra: letrasDe(el)});
  if (capa === "detras") chequearDetras(nombre, palabrasDetras(el, caja, texto), f0, f1);
});

// ---------------------------------------------------------------- palabras en pantalla (huecos de los subtítulos)
/** Palabra comparable: minúsculas, sin acentos ni signos ("¡TÚ," -> "tu", "+50" -> "50"). */
export const normal = (s: string) =>
  s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9ñ]/g, "");
/** Cada pantalla con texto: cuadros [f0, f1) y sus palabras (normalizadas). Las imágenes (circulo) no cuentan. */
export const SE_VE = PLAN.pantallas
  .filter((el) => el.tipo !== "circulo" && el.tipo !== "flecha")
  .map((el) => {
    const [f0, f1] = ventana(el);
    return {f0, f1, palabras: new Set(cajaDe(el).texto.split(/\s+/).map(normal).filter(Boolean))};
  });
/** ¿La palabra `w` está en pantalla en el cuadro f? */
export const seVe = (w: string, f: number) => {
  const n = normal(w);
  return n !== "" && SE_VE.some((s) => f >= s.f0 && f < s.f1 && s.palabras.has(n));
};
