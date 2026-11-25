// tramo2: el plan de 21,3 s al final (50,2 s) del 06 de Persona en el estilo de Tiago (PLAN.md §4, filas 33-68).
// Arranca en 21,4 s; LATINOAMÉRICA y ESTADOS / UNIDOS (filas 31-32) y los golpes de CAMARA van en estilo.ts.
//
// Cómo se usa en estilo.ts (los tipos propios se tienen que llamar marco, rotulo, titulo, detras y lateral):
//   import {SUB_TRAMO2, tramo2} from "./tramo2";
//   plan(h): const t2 = tramo2(h); pantallas: [...las de 0-20, ...t2.pantallas], efectos: [...las de 0-20, ...t2.efectos]
//   SUBTITULOS: cajas, claves y cortes: [...las de 0-20, ...SUB_TRAMO2.cajas] (idem .claves y .cortes)
//   Si estilo.ts ya trae la oferta (filas 52-60, 38,5-44,4 s, con sus 4 efectos): tramo2(h, {oferta: false}).
//
// Efectos de este tramo (s, dB), para no repetir con los de 0-20 (cada sonido 5 veces como máximo, nunca dos iguales
// seguidos, el mismo a 10 s o más):
//   impacto_zoom 21,84 -8 (golpe G3 en "14") · nota_mi 22,98 -4 · ding_atencion 25,17 -4 · whoosh_barrido 27,88 -10 ·
//   nota_sol 29,23 -4 · ding_logro 29,97 -4 · nota_do5 32,61 -4 · impacto_whoosh 34,88 -8 ·
//   [oferta: whoosh_rapido 38,50 -10 · clic_select 39,53 -4 · nota_do 40,61 -4 · nota_sol 43,37 -4] ·
//   ding_servicio 45,45 -4 · impacto_zoom 47,21 -8 (golpe G4 en "Así") · whoosh_aire 48,25 -10 · clic_check 48,49 -4
//   Con los 15 de 0-20 de ESTADO_prueba.md: nota_sol 4, nota_do 2, nota_do5 3, impacto_zoom 3, nota_mi 2, los whoosh 2,
//   impacto_whoosh 2, el resto 1. El anterior al primero de acá es impacto_whoosh 16,04. Sin impacto_grave: "nos"
//   no es evento (validar pide el pico a ±0,15 s de un corte, una entrada o su palabra).
//
// Reglas del chequeo que mandan acá (además de zona, pelo y ojos): todo texto entero 13 cuadros o más antes de su
// salida o del corte (con entrada de 8 y salida de 5: dura 26 cuadros, o 21 si termina en un corte), dos entradas a
// 8 cuadros o más, cada texto entra ±2 cuadros de su 1ra palabra y su última palabra se dice ≤ 7 cuadros después.
// Por eso se cambió del PLAN: sin "PORQUE"/"OPERACIÓN" sueltos, "ESCALAR" va en el rótulo, sin "JUNTOS" (tarjeta: "SI
// PODEMOS" / "TRABAJAR"), sin "TUS CAMPAÑAS" (queda "CONVIENE") y sin "NOS ESTAMOS VIENDO" (queda "HAZ CLIC / ACÁ ABAJO").
// En las tarjetas, alejamientos (escala < 1) y no empujones: con > 1 la boca y la barba bajan al subtítulo (y 1198).
// Entran en 4 cuadros (no 7): con 7 el salto de cara en el corte da x1,12-1,15 (FALLA entre x1,02 y x1,15).
// La tarjeta de la oferta sigue hasta el corte p22 (47,13 s): de 44,4 a 47,13 Persona baja la cabeza y el subtítulo le
// queda sobre la boca en pantalla completa (dato del otro agente); CONVIENE va como título de la tarjeta.
import {CORTES, DURACION, FPS, Q} from "./base";
import type {Efecto} from "./estilo";
import {ESPACIADO_ROTULO, type LateralP, type MarcoP, type RotuloP, type TituloP} from "./tiago";
import type {Herramientas, QueLetra} from "./zona";

/** Los elementos de este tramo (los nombres de tipo tienen que coincidir con TIPOS_PROPIOS de estilo.ts). */
export type PantallaT2 =
  | ({tipo: "marco"} & MarcoP)
  | ({tipo: "rotulo"} & RotuloP)
  | ({tipo: "titulo"} & TituloP)
  | ({tipo: "detras"} & TituloP)
  | ({tipo: "lateral"} & LateralP);

const ANTON = {familia: "Anton", peso: 400};
const POPPINS6 = {familia: "Poppins", peso: 600};
const POPPINS7 = {familia: "Poppins", peso: 700};
/** Tarjeta: rótulo y título arriba de la cabeza (como el hook de estilo.ts). Detrás: Anton 128. */
const ROTULO = {y: 318, tam: 60};
const TITULO = {y: 440, tam: 128};
const DETRAS = 128;
/** Oferta: texto de la tarjeta de la izquierda bajo el ícono, el de la derecha arriba (la cabeza tapa su esquina de abajo). */
const OFERTA = {tam: 58, yIcono: 505, yArriba: 400};

/** Cuadro en que empieza cada pieza (p1 = 0). */
const pieza = (n: number) => (n === 1 ? 0 : CORTES[n - 2]);
const s = (f: number) => f / FPS;

/** Cajas violetas y claves de los subtítulos de este tramo (segundos de la palabra, como SUBTITULOS de estilo.ts). */
export const SUB_TRAMO2 = {
  cajas: [
    {desde: Q("14", 21.84), hasta: Q("días", 22.32)},
    {desde: Q("100%", 40.61), hasta: Q("gratuita", 41.09)},
  ],
  // bloques que arrancan con el texto del plan (si no, "dos entradas a < 0,3 s": MIL y "dólares al mes", AGENDA y "una asesoría")
  // sub4: "va" (28,37) y "lo" (31,61): "es lo que te va a" y "mes como lo" salían antes de decir su última palabra;
  // "campañas" (46,17): "tus campañas" llegaba al pelo del costado (x 734-775 en 1118-1123) y "campañas" sola no;
  // "escalar" (29,23): "a" (713) y "más" (714) van juntas y "escalar a más" comparte palabras con ESCALAR y A MÁS DE
  cortes: [Q("va", 28.37), Q("escalar", 29.23), Q("mil", 30.51), Q("lo", 31.61), Q("agenda", 39.53), Q("asesoría", 39.95), Q("campañas", 46.17)],
  // sustantivos y números, uno por bloque como máximo, más o menos uno de cada dos bloques
  claves: [
    Q("estrategia", 23.86),
    Q("expertos", 27.15),
    Q("dólares", 30.65),
    Q("100%", 36.27),
    Q("anuncios", 37.87),
    Q("clic", 38.75),
    Q("campañas", 46.17),
  ],
};

export const tramo2 = (h: Herramientas, o: {oferta?: boolean} = {}): {pantallas: PantallaT2[]; efectos: Efecto[]} => {
  const conOferta = o.oferta ?? true;
  /** cuadro de la palabra (redondeado, como el chequeo) más d */
  const fq = (txt: string, aprox: number, d = 0) => h.cuadro(h.Q(txt, aprox)) + d;
  /** x del centro de cada parte de una línea centrada en 540 (cada parte entra con su palabra; juntas leen la línea) */
  const partes = (txts: string[], tam: number, letra: QueLetra, espaciado: number) => {
    const ancho = (t: string) => h.medir(t, tam, letra, {espaciado}).w;
    const x0 = 540 - ancho(txts.join(" ")) / 2;
    return txts.map((t, i) => x0 + ancho(txts.slice(0, i + 1).join(" ")) - ancho(t) / 2);
  };
  const espRotulo = ROTULO.tam * ESPACIADO_ROTULO;
  const rotulo = (f0: number, f1: number, txt: string, x = 540): PantallaT2 =>
    ({tipo: "rotulo", ini: s(f0), fin: s(f1), txt, x, y: ROTULO.y, tam: ROTULO.tam});
  const titulo = (f0: number, f1: number, txt: string, clave: boolean, x = 540, y = TITULO.y): PantallaT2 =>
    ({tipo: "titulo", ini: s(f0), fin: s(f1), txt, x, y, tam: TITULO.tam, letra: "poppins", clave});
  /** título detrás de la coronilla: una línea, en partes si sus palabras se dicen separadas (y de la línea entera) */
  const detras = (linea: {txt: string; f0: number}[], f1: number, tam = DETRAS): PantallaT2[] => {
    const y = h.detrasDeLaCabeza(linea.map((p) => p.txt).join(" "), s(linea[0].f0), s(f1), tam, ANTON, {espaciado: 1});
    const xs = partes(linea.map((p) => p.txt), tam, ANTON, 1);
    return linea.map((p, i) => ({tipo: "detras", ini: s(p.f0), fin: s(f1), txt: p.txt, x: xs[i], y, tam, letra: "anton"}));
  };

  // ---------------------------------------------------------------- 21,33-27,88 pantalla completa (p12-p13)
  // fila 34: "14 días" va en caja violeta (SUB_TRAMO2). Fila 35: IMPLEMENTAR hasta el corte p13.
  const implementar = fq("implementar", 22.98);
  // filas 36-37: "porque" y "delegar" se dicen a 10 cuadros: dos partes de una línea, las dos hasta el corte p14
  // (sueltas, una tras otra, no llegan a 13 cuadros enteras). "operación" y "expertos" quedan en el subtítulo.
  const porque = fq("Porque", 25.17);

  // ---------------------------------------------------------------- 27,88-33,42 tarjeta (p14): la prueba en números
  const p14 = pieza(14); // 669
  const p15 = pieza(15); // 802
  const te = fq("te", 28.29, -1); // "permitir" a 6 cuadros
  const escalar = fq("escalar", 29.23, 2); // +2: TE VA A PERMITIR llega entero a 13 cuadros
  const aMasDe = fq("a", 29.69, -1); // "de" a 6 cuadros; 8 después de ESCALAR
  const doscientos = fq("200", 29.97, 2); // +2: 9 cuadros después de A MÁS DE
  const mil = fq("mil", 30.51);
  const conMasDe = fq("con", 32.13, 1);
  const diez = fq("10", 32.61, -2); // -2: entero 13 cuadros antes del corte; "negocios" a 7
  const xEsc = partes(["ESCALAR", "A MÁS DE"], ROTULO.tam, POPPINS6, espRotulo);
  const x200 = partes(["200", "MIL"], TITULO.tam, POPPINS7, -1);
  const pruebaNumeros: PantallaT2[] = [
    // sub5: quieta al 75 % (los alejamientos a 0,96 / 0,98 en "200" y "como" la bajaban a 72 %)
    {tipo: "marco", ini: s(p14), fin: s(p15 + 8), modo: "tarjeta", ent: 4, sal: 8},
    rotulo(te, escalar, "TE VA A PERMITIR"),
    rotulo(escalar, conMasDe, "ESCALAR", xEsc[0]),
    rotulo(aMasDe, conMasDe, "A MÁS DE", xEsc[1]),
    titulo(doscientos, diez, "200", true, x200[0]),
    titulo(mil, diez, "MIL", true, x200[1]),
    rotulo(conMasDe, p15, "CON MÁS DE"),
    titulo(diez, p15, "10 NEGOCIOS", true),
  ];

  // ---------------------------------------------------------------- 33,42-38,50 pantalla completa (p15-p17)
  const p16 = pieza(16); // 837
  const p18 = pieza(18); // 924

  // ---------------------------------------------------------------- 38,50-44,38 oferta en tarjeta (p18-p21)
  const p21 = pieza(21); // 1065
  const agenda = fq("agenda", 39.53);
  const siPodemos = fq("si", 42.93);
  const trabajar = fq("trabajar", 43.37);
  const p22 = pieza(22); // 1131
  const conviene = fq("conviene", 45.45);
  const oferta: PantallaT2[] = [
    // sub4: Persona sube 44 px en la tarjeta y sin alejamientos (al 75 % o más): el pelo del costado bajaba al subtítulo
    // (1010, 1036, 1093, 1119) y la boca a "tus campañas" (1117). Quieta: un empuje (> 1) baja el pelo al subtítulo.
    {tipo: "marco", ini: s(p18), fin: s(p22 + 8), modo: "tarjeta", ent: 4, sal: 8, sube: 44},
    // fila 54-55: las tarjetas salen de detrás de la cabeza con su palabra (la 2da tarjeta de cada lado entra sin moverse)
    // sub4: AGENDA arriba y sin el ícono (con Persona 44 px más arriba, bajo el ícono quedaba a 0 px del pelo)
    {tipo: "lateral", ini: s(agenda), fin: s(siPodemos), txt: "AGENDA", lado: "izq", ty: OFERTA.yArriba, tam: OFERTA.tam},
    // sub4: sin ASESORÍA (entra en 959 y el corte 973 la deja 6 cuadros entera: "clave entera antes de salir")
    // filas 59-60: "si podemos trabajar juntos": "juntos" llega a 15 cuadros del corte (no queda entera 13)
    {tipo: "lateral", ini: s(siPodemos), fin: s(p21), txt: "SI PODEMOS", lado: "izq", ty: OFERTA.yArriba, tam: OFERTA.tam,
      sinEntrada: true},
    {tipo: "lateral", ini: s(trabajar), fin: s(p21), txt: "TRABAJAR", lado: "der", ty: OFERTA.yArriba, tam: OFERTA.tam},
    // fila 62: la tarjeta sigue hasta el corte p22; CONVIENE va de título (detrás no tiene lugar en este plano)
    // sub4: y -52 (la tarjeta sube a Persona 44) y sale en 1126: en 1129-1130 Persona levanta la cabeza (quedaba a 34-37 px)
    titulo(conviene, 1126, "CONVIENE", false, 540, TITULO.y - 52),
  ];

  // ---------------------------------------------------------------- 44,38-50,21 pantalla completa y cierre (p21-p23)
  const p23 = pieza(23); // 1158
  const haz = fq("haz", 48.31);
  const aca = fq("acá", 48.71);

  const pantallas: PantallaT2[] = [
    ...detras([{txt: "IMPLEMENTAR", f0: implementar}], pieza(13)),
    // sub4: sin PORQUE DELEGAR, UNA AGENCIA ni ESCALAR (p13, p16 y p17 no tienen lugar arriba de la cabeza; detrás, a 128 y
    // a 96, la única y está en el subtítulo y tapa la 1ra letra): quedan en el subtítulo
    ...pruebaNumeros,
    ...detras([{txt: "TÚ TAMBIÉN", f0: fq("tú", 33.67)}], p16),
    ...(conOferta ? oferta : []),
    ...(conOferta ? [] : detras([{txt: "CONVIENE", f0: conviene}], p22)),
    // filas 65-68: cierre en tarjeta, sin negro: queda hasta el final y se aleja lento desde "nos"
    // sub4: entra 6 cuadros antes del corte p23 (en el corte daba salto de cara x1,28; después, HAZ CLIC sobre el pelo)
    // sub5: quieta al 75 % (el alejamiento a 0,97 desde "nos" la bajaba a 73 %)
    {tipo: "marco", ini: s(p23 - 6), fin: s(DURACION), modo: "tarjeta", ent: 4, sal: 0},
    rotulo(haz, DURACION, "HAZ CLIC"),
    titulo(aca, DURACION, "ACÁ ABAJO", false),
  ];

  const efectos: Efecto[] = [
    {t: s(pieza(12)), sfx: "impacto_zoom", db: -8}, // sub4: al corte p12 (la caja "14 días" no es evento para validar)
    {t: s(implementar), sfx: "nota_mi", db: -4},
    {t: s(porque), sfx: "ding_atencion", db: -4},
    {t: s(p14), sfx: "whoosh_barrido", db: -10}, // entra la tarjeta
    {t: Q("escalar", 29.23), sfx: "nota_sol", db: -4},
    {t: Q("200", 29.97), sfx: "ding_logro", db: -4},
    {t: Q("10", 32.61), sfx: "nota_do5", db: -4},
    {t: s(p16), sfx: "impacto_whoosh", db: -8}, // corte p16; UNA AGENCIA entra 3 cuadros después
    ...(conOferta
      ? [
          {t: s(p18), sfx: "whoosh_rapido", db: -10}, // entra la tarjeta de la oferta
          {t: s(agenda), sfx: "clic_select", db: -4}, // sale la tarjeta AGENDA ("clic" no es evento)
          {t: Q("100%", 40.61), sfx: "nota_do", db: -4}, // caja "100% gratuita"
          {t: s(trabajar), sfx: "nota_sol", db: -4},
        ]
      : []),
    {t: s(conviene), sfx: "ding_servicio", db: -4},
    {t: Q("Así", 47.21), sfx: "impacto_zoom", db: -8}, // golpe G4 en "Así"
    {t: s(p23), sfx: "whoosh_aire", db: -10}, // entra la tarjeta del cierre
    {t: Q("clic", 48.49), sfx: "clic_check", db: -4},
  ];
  return {pantallas, efectos};
};
