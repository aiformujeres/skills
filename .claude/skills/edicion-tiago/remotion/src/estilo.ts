// ESTILO: el 06 de Persona en el estilo de Tiago Lemos (ME.IA). Fuente de verdad: PLAN.md. Componentes en tiago.tsx.
// Todo lo demás (base 24, cámara, curvas, zona segura, subtítulos, entrega bt709) viene fijo de la plantilla y
// falla al renderizar si algo de acá rompe una regla. La demo original quedó en estilo.ts.demo.
import {Q} from "./base";
import type {Elemento} from "./graficos";
import {tipo, type ElementosPropios} from "./propios";
import {
  Detras, ESPACIADO_ROTULO, Fila, LATERAL, Lateral, Marco, Pedido, Rotulo, Titulo, letraTitulo, tapaMarco,
  type FilaP, type LateralP, type MarcoP, type PedidoP, type RotuloP, type TituloP,
} from "./tiago";
import {SUB_TRAMO2, tramo2} from "./tramo2";
import type {Herramientas} from "./zona";

export const NOMBRE = "06 de Persona, estilo Tiago Lemos";

// ---------------------------------------------------------------- look
export const COLOR = {
  texto: "#FFFFFF",
  acento: "#B79CFF",
  sombra: "0 6px 26px rgba(10,0,30,0.65), 0 2px 6px rgba(0,0,0,0.4)",
};
/** Familia y peso por tipo de texto. Hay: Anton 400, Instrument Serif 400 (y su itálica), Poppins 600 y 700, Caveat 700. */
export type Letra = {familia: string; peso: number};
export const LETRA = {
  gigante: {familia: "Anton", peso: 400} as Letra,
  titulo: {familia: "Anton", peso: 400} as Letra,
  serif: {familia: "Instrument Serif", peso: 400} as Letra,
  sans: {familia: "Poppins", peso: 600} as Letra,
  subtitulo: {familia: "Poppins", peso: 600} as Letra,
};

// ---------------------------------------------------------------- cámara (camara.tsx valida todo)
export const CAMARA = {
  empiezaCerrado: true,
  base: 1.22,
  factor: 1.16,
  cada: 3,
  /** todo abierto: el cerrado no deja lugar al subtítulo (PLAN §3) */
  niveles: Array(23).fill(0) as number[] | null,
  zoomPorS: 0.012,
  caraY: {abierto: 860, cerrado: 720},
  /** temblor de mano chico: con 2 px y 0,1° el hook (p2, p3) no deja lugar al subtítulo */
  ruido: {px: 1, grados: 0.05, hz: 1.2, semilla: 6},
  /** p21 de 45,9 a 47,13 s: Persona baja la cabeza y con la escala de todo el plano no entra el subtítulo bajo la boca
   *  (camara.tsx: no cuenta para la escala; chequear mide igual la boca contra el subtítulo cuadro por cuadro) */
  fueraDeEscala: [[45.9, 46.83]] as [number, number][],
  /** 4 golpes (el máximo): "hacerlos", "50", "14", "Así" */
  golpes: [
    {t: Q("hacerlos", 6.04), dur: 10, escala: 1.06}, // con el título HACERLOS y su impacto_zoom (el efecto va con un evento)
    {t: Q("50", 16.04), dur: 10, escala: 1.06},
    {t: Q("14", 21.84), dur: 12, escala: 1.05},
    {t: Q("Así", 47.21), dur: 12, escala: 1.05},
  ] as {t: number; dur: number; escala: number}[],
};

// ---------------------------------------------------------------- fondo de Persona
/** Lleva los estantes azules al violeta de Tiago. Si aparece halo alrededor de Persona, null. */
export const FONDO = {
  tinte: {color: "#5B2A9E", opacidad: 0.18, mezcla: "normal"} as null | {color: string; opacidad: number; mezcla: "normal" | "multiply"},
};

// ---------------------------------------------------------------- subtítulos (modo Tiago: subtitulos.tsx)
export const SUBTITULOS = {
  activo: true,
  modo: "escribe" as "aparece" | "escribe",
  hueco: false,
  tam: 64,
  color: "#FFFFFF",
  sombra: "0 4px 20px rgba(0,0,0,0.75), 0 2px 5px rgba(0,0,0,0.5)",
  margenMenton: 30,
  maxPalabras: 3,
  maxLetras: 16,
  /** Tiago: bloque fijo en esta y (la caja con la subida va y ± 43: no pasar 1248) */
  y: 1198,
  /** palabras que faltan decir del bloque, a esta opacidad */
  fantasma: 0.3,
  colorClave: "#C2A7E1",
  fondoCaja: "#7C4DFF",
  /** cajas violetas (s de la 1ra y la última palabra): bloque propio, letra 700 */
  cajas: [
    {desde: 6.56, hasta: 6.88}, // yo por ti.
    {desde: 15.8, hasta: 16.56}, // más de 50 negocios
    ...SUB_TRAMO2.cajas, // 20 s al final (tramo2.ts)
  ],
  /** palabra clave en violeta (s de la palabra), 1 por bloque como mucho, sustantivos y números */
  claves: [0.8, 2.9, 7.88, 10.6, 11.72, 12.9, 14.1, 17.22, 18.54, 19.54, ...SUB_TRAMO2.claves],
  /** cortes forzados (s de la palabra que arranca un bloque) */
  /** palabras que no van en el subtítulo (s de la palabra): "escribes" ya la muestra ESCRIBES y con Persona de cabeza
   *  baja el subtítulo le pisaba la boca (3,71 s) */
  ocultas: [Q("escribes", 3.66)], // "Estados y Unidos": la "y" de 40 ms (21,04) era un tropiezo y se sacó de palabras.json (whisper oye "Estados Unidos")
  cortes: [6.56, Q("a", 7.72), 15.8, 16.56, ...SUB_TRAMO2.cortes], // "a" (7,72) arranca "a tus clientes": "tú dedícate a" salía antes de decirla
};

// ---------------------------------------------------------------- sonido
/** Tiago no usa música: hook sin música (musica_v4.wav, entra en 7,12 s). */
export const HOOK_CON_MUSICA: boolean | null = false;
export const SONIDO = {
  musicaDb: 0,
  /** sub5: todos los efectos 6 dB más bajos que su db del plan (música + efectos a 12-16 LU bajo la voz; con 0 daba 8,3) */
  efectosDb: -6,
  fundido: {entra: 0.3, sale: 0.2},
  lufs: -14,
  picoDb: -1,
};

// ---------------------------------------------------------------- plan
/** Efecto: t = segundo donde cae su PICO; db respecto de la voz (whoosh -10, golpes -8, resto -4). */
export type Efecto = {t: number; sfx: string; db: number};

// ---------------------------------------------------------------- tipos propios (tiago.tsx)
const POP6 = {familia: "Poppins", peso: 600};
const POP7 = {familia: "Poppins", peso: 700};
const espaciadoTitulo = (el: {letra: "anton" | "poppins"}) => ({espaciado: el.letra === "anton" ? 1 : -1});
export const TIPOS_PROPIOS = {
  /** tarjeta-marco o placa: va primero en el plan (sus textos, después, quedan encima) */
  marco: tipo<MarcoP>({Componente: Marco, capa: "pantalla", tapa: tapaMarco, texto: () => "",
    caja: () => ({x0: 65, y0: 285, x1: 1015, y1: 1248})}),
  rotulo: tipo<RotuloP>({Componente: Rotulo, capa: "pantalla",
    caja: (el, h) => h.cajaTexto(el.txt, el.x, el.y, el.tam, POP6, {espaciado: ESPACIADO_ROTULO * el.tam})}),
  titulo: tipo<TituloP>({Componente: Titulo, capa: "pantalla",
    caja: (el, h) => h.cajaTexto(el.txt, el.x, el.y, el.tam, letraTitulo(el), espaciadoTitulo(el))}),
  detras: tipo<TituloP>({Componente: Detras, capa: "detras",
    caja: (el, h) => h.cajaTexto(el.txt, el.x, el.y, el.tam, letraTitulo(el), espaciadoTitulo(el))}),
  pedido: tipo<PedidoP>({Componente: Pedido, capa: "pantalla",
    caja: (el, h) => h.cajaTexto(el.txt, el.x0 + h.medir(el.txt, el.tam, POP6).w / 2, el.y, el.tam, POP6)}),
  fila: tipo<FilaP>({Componente: Fila, capa: "pantalla",
    caja: (el, h) => ({...h.cajaTexto(el.txt, el.x0 + h.medir(el.txt, el.tam, POP7).w / 2, el.y, el.tam, POP7), x0: 536})}),
  lateral: tipo<LateralP>({Componente: Lateral, capa: "pantalla",
    caja: (el, h) => h.cajaTexto(el.txt, (LATERAL[el.lado].x0 + LATERAL[el.lado].x1) / 2, el.ty, el.tam, POP7)}),
};
export type Pantalla = Elemento | ElementosPropios<typeof TIPOS_PROPIOS>;
export type Plan = {pantallas: Pantalla[]; efectos: Efecto[]};

/** El plan 0-20 s (PLAN §4 filas 1-31). Cada elemento entra con su 1ra palabra y solo lleva palabras dichas a ≤ 0,3 s
 *  de su ini. Títulos detrás de la cabeza: Anton 128, x 540, y de h.detrasDeLaCabeza. */
export const plan = (h: Herramientas): Plan => {
  const ANTON = {familia: "Anton", peso: 400};
  const detras = (txt: string, ini: number, fin: number, tam = 128, x = 540): Pantalla => ({
    tipo: "detras", ini, fin, txt, x, tam, letra: "anton",
    y: h.detrasDeLaCabeza(txt, ini, fin, tam, ANTON, {espaciado: 1, x}),
  });
  // ---- 1. hook en la tarjeta (0 a 47/24): rótulo "COACH, CONSULTOR," (2 piezas en una línea) + INFOPRODUCTOR
  const c1 = h.corte(0.1); // 1,625
  const coach = Q("Coach", 0.08);
  const consultor = 10 / 24; // "consultor," 9: a 8 cuadros de COACH (cambios muy rápidos < 0,3 s)
  const infop = 18 / 24; // "infoproductor," 19: entra 1 antes para quedar 13 cuadros entera antes del corte 39
  const espR = {espaciado: ESPACIADO_ROTULO * 60};
  const wLinea = h.medir("COACH, CONSULTOR,", 60, POP6, espR).w;
  const wCoach = h.medir("COACH,", 60, POP6, espR).w;
  const wCoachSp = wLinea - h.medir("CONSULTOR,", 60, POP6, espR).w;
  const x0R = 540 - wLinea / 2;
  // ---- 2. placa (206/24 a 364/24: fuera de los cortes 204 y 354). Entra en 4 cuadros: el pedido, ya quieta (209)
  const yo = 209 / 24; // "yo" 207
  const aDedicar = 217 / 24; // "a" 215: a 8 cuadros del pedido anterior (cambios muy rápidos)
  const c10 = 354 / 24; // corte p10: los textos de la placa se van con ella
  const xPed = 516;
  const XF = 600;
  // filas: el verbo de cada tarea (los sustantivos se dicen a < 21 cuadros del corte: no quedan 13 enteros)
  const fEditar = Q("editar", 11.25);
  const fConfig = Q("configurar", 12.33);
  const fImpl = Q("implementar", 13.54);
  const t2 = tramo2(h); // 21,4 s al final, con la oferta (tramo2.ts)
  return {
    pantallas: [
      {tipo: "marco", modo: "tarjeta", ini: 0, fin: 49 / 24, ent: 0, sal: 8, empujes: [{t0: 0.05, t1: 1.58, de: 1, a: 1.04}]},
      {tipo: "rotulo", ini: coach, fin: c1, txt: "COACH,", x: x0R + wCoach / 2, y: 318, tam: 60},
      {tipo: "rotulo", ini: consultor, fin: c1, txt: "CONSULTOR,", x: x0R + wCoachSp + (wLinea - wCoachSp) / 2, y: 318, tam: 60},
      {tipo: "titulo", ini: infop, fin: c1, txt: "INFOPRODUCTOR", x: 540, y: 440, tam: 128, letra: "anton"},
      // ---- plano completo: un título detrás de la cabeza por pieza, hasta el corte (13 cuadros entero)
      detras("ESCRIBES", Q("escribes", 3.66), h.corte(3.7)),
      detras("HACERLOS", Q("hacerlos", 6.04), h.corte(6.1), 96, 280),
      detras("DEDÍCATE", Q("dedícate", 7.36) - 1 / 24, h.corte(7.4)), // 1 antes: a 8 cuadros de "a tus clientes"
      // ---- placa de la agencia: vista previa, pedido tipeado, filas con tilde y barra de avance
      {tipo: "marco", modo: "placa", ini: (204 + 2) / 24, fin: 364 / 24, ent: 4, sal: 8, empujes: [{t0: 9.62, t1: 10.8, de: 1, a: 1.05}],
        filas: [{t: 10.04, y: 585}, {t: 11.24, y: 690}, {t: 12.25, y: 795}, {t: 13.46, y: 900}], avance: {t0: 10.07, t1: 14.1}},
      {tipo: "pedido", ini: yo, fin: c10, txt: "YO ME VOY", x0: xPed, y: 380, tam: 58, sinSalida: true},
      {tipo: "pedido", ini: aDedicar, fin: c10, txt: "A DEDICAR", x0: xPed, y: 450, tam: 58, sinSalida: true},
      {tipo: "fila", ini: Q("guiones", 10.6), fin: c10, txt: "GUIONES", x0: XF, y: 585, tam: 57},
      {tipo: "fila", ini: fEditar, fin: c10, txt: "EDITAR", x0: XF, y: 690, tam: 57},
      {tipo: "fila", ini: fConfig, fin: c10, txt: "CONFIGURAR", x0: XF, y: 795, tam: 57},
      {tipo: "fila", ini: fImpl, fin: c10, txt: "IMPLEMENTAR", x0: XF, y: 900, tam: 57},
      // ---- vuelve el plano completo: tipos de negocio y dónde (ESTADOS / UNIDOS y lo que sigue: tramo2)
      detras("COACHING", Q("coaching", 17.92), h.corte(18)),
      detras("LATINOAMÉRICA", Q("Latinoamérica", 19.54), Q("Estados", 20.78)),
      ...t2.pantallas,
    ],
    efectos: [
      // sub5: sin impacto_intro (pico 1,31 s después de su arranque: en INFOPRODUCTOR 0,75 sonaba desde 0 s y el hook
      // va sin música 0-0,5 s; el primer evento donde arranca >= 0,5 s es el corte 3,58, que ya tiene nota_do5)
      {t: c1, sfx: "whoosh_aire", db: -10},
      {t: h.corte(2.8), sfx: "nota_do5", db: -4},
      {t: Q("escribes", 3.66), sfx: "pop_burbuja", db: -4},
      {t: 5.75, sfx: "whoosh_rapido", db: -10},
      {t: Q("hacerlos", 6.04), sfx: "impacto_zoom", db: -8},
      {t: 8.5, sfx: "whoosh_barrido", db: -10},
      {t: yo, sfx: "tecleo_celular", db: -4},
      {t: Q("guiones", 10.6), sfx: "nota_do", db: -4},
      {t: fEditar, sfx: "nota_mi", db: -4},
      {t: fConfig, sfx: "nota_sol", db: -4},
      {t: fImpl, sfx: "nota_do5", db: -4},
      {t: c10, sfx: "impacto_whoosh", db: -8},
      ...t2.efectos,
    ],
  };
};
