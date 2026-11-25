// Subtítulos abajo del mentón (aprobado 29/09), con los bloques de Bradford:
// - 1 a SUBTITULOS.maxPalabras palabras y maxLetras letras o menos; se corta en la puntuación, en las pausas de más de
//   0,3 s y en cada corte. Un bloque nunca cruza un corte.
// - Cada bloque dura 10 cuadros o más (0,4 s, control.md:47; prueba 2: los de 8 se leían "muy rápido") y entra a ±2
//   cuadros de su primera palabra (control.md:45): si no
//   llega, se corre dentro de esos ±2 (y alarga su salida); si no alcanza, se junta con el de al lado; si nada
//   alcanza, tira Error.
// - Entra en RITMO.subEntra (6) con translateY + opacidad; sale en RITMO.subSale (3), salvo en un corte (0).
//   SUBTITULOS.modo = "escribe": aparece letra por letra al ritmo de cada palabra (todo escrito al 70 % del bloque).
// - SUBTITULOS.hueco: las palabras que el plan muestra en pantalla mientras se dicen no van (queda el hueco); un
//   bloque no salta un hueco ni se queda en pantalla cuando empieza la palabra escondida. Restos de 1-2 letras
//   pegados al hueco ("y", "de") tampoco van.
// - Letra: LETRA.subtitulo de estilo.ts.
// - y por pieza con bajoElMenton (fijo en pantalla: va FUERA de <Camara>) y cada bloque pasa por chequear().
import React from "react";
import {useCurrentFrame} from "remotion";
import {FPS, PALABRAS, PIEZAS, W, cuadro, falla, piezaDe, type Palabra} from "./base";
import {LETRA, SUBTITULOS} from "./estilo";
import {RITMO, entrada, salida, validarRitmo} from "./movimiento";
import {PLAN, cajaDe, capaDe, seVe, tapaDe, ventana} from "./pantallas";
import {MAX_LETRAS_SERIE, bajoElMenton, cajaCentro, chequear, letrasBloque, medirTexto, seTocan} from "./zona";

/** Duración mínima de un bloque (cuadros): 0,4 s (control.md:47-48), también una palabra sola. En modo "escribe",
 *  SUB_MIN cuadros con el bloque ya escrito entero (apariciones). */
export const SUB_MIN = 10;
export const SUB_MIN_SOLA = 10;
const minDe = (ps: Palabra[]) => (ps.length === 1 ? SUB_MIN_SOLA : SUB_MIN);
/** Pausa (s) que corta un bloque. */
const PAUSA = 0.3;
/** Cuánto queda el bloque después de la última palabra (s), si no llega el siguiente antes. */
const QUEDA = 0.5;
/** Cuadros que aparece antes de la palabra. */
const ANTES = 1;
/** Cuadros que un bloque puede entrar antes o después de su primera palabra (control.md:45: ±2). */
const MAX_CORRIDO = 2;
/** px desde abajo con que entra. */
const SUBIDA = 12;

validarRitmo(RITMO.subEntra, RITMO.subSale, "subtítulos");
if (SUBTITULOS.tam < 40)
  falla(`subtítulos: letra de ${SUBTITULOS.tam} px (mín 40)`, {texto: "SUBTITULOS.tam", que: "letra", cuanto: `${SUBTITULOS.tam} px (mín 40)`, sugerencia: "40 o más"});

/** ap: cuadro local en que aparece cada letra de txt (solo modo "escribe"). */
export type Bloque = {ps: Palabra[]; txt: string; pieza: number; f0: number; f1: number; sale: number; y: number; ap: number[]};

const cierra = (w: Palabra) => /[.,!?;:…]$/.test(w.word);
const limpio = (s: string) => s.replace(/[,.;:…]+$/, "");
const texto = (ps: Palabra[]) => ps.map((p) => limpio(p.word)).join(" ");
const piezaW = (w: Palabra) => piezaDe(cuadro(w.start));
/** Posición de cada palabra en PALABRAS (para no juntar a través de un hueco). */
const IDX = new Map(PALABRAS.map((w, i) => [w, i]));
const seguidas = (a: Palabra, b: Palabra) => IDX.get(b) === IDX.get(a)! + 1;
/** Palabras que el plan muestra en pantalla mientras se dicen: no van en los subtítulos. */
// + SUBTITULOS.ocultas (s de la palabra): palabras que ya muestra un título del plan y en el subtítulo pisarían la boca.
const OCULTAR = (SUBTITULOS as {ocultas?: number[]}).ocultas ?? [];
const OCULTAS = new Set([
  ...(SUBTITULOS.hueco ? PALABRAS.filter((w) => seVe(w.word, cuadro(w.start))) : []),
  ...PALABRAS.filter((w) => OCULTAR.some((t) => Math.abs(w.start - t) < 0.02)),
]);
// Tiago (estilo.ts > SUBTITULOS): bloques en caja violeta (palabras de desde a hasta, s: uno solo, no se juntan con
// otro), cortes forzados (s de la palabra que arranca un bloque) y palabras clave en violeta (s de la palabra).
const T = SUBTITULOS as typeof SUBTITULOS & {cajas?: {desde: number; hasta: number}[]; cortes?: number[]; claves?: number[];
  y?: number; fantasma?: number; colorClave?: string; fondoCaja?: string};
const cajaDeW = (w: Palabra) => (T.cajas ?? []).findIndex((c) => w.start >= c.desde - 0.02 && w.start <= c.hasta + 0.02);
const forzado = (w: Palabra) => (T.cortes ?? []).some((t) => Math.abs(w.start - t) < 0.02);
export const esClave = (w: Palabra) => (T.claves ?? []).some((t) => Math.abs(w.start - t) < 0.02);
export const enCaja = (ps: Palabra[]) => ps.length > 0 && cajaDeW(ps[0]) >= 0;
const mezclaCaja = (ps: Palabra[]) => new Set(ps.map(cajaDeW)).size > 1;
const entran = (a: Palabra[], b: Palabra[], holgura: number) =>
  !mezclaCaja([...a, ...b]) && ![...a, ...b].slice(1).some(forzado) &&
  a.length + b.length <= SUBTITULOS.maxPalabras + holgura && texto([...a, ...b]).length <= SUBTITULOS.maxLetras + 4 * holgura &&
  letrasBloque(texto([...a, ...b])) <= MAX_LETRAS_SERIE; // serie: máx 16 letras por bloque, también en modo "escribe"

// ---------------------------------------------------------------- grupos de palabras
const grupos: Palabra[][] = [];
{
  let cur: Palabra[] = [];
  for (const w of PALABRAS) {
    if (OCULTAS.has(w)) continue;
    const prev = cur[cur.length - 1];
    const caja = prev && cajaDeW(prev) >= 0 && cajaDeW(prev) === cajaDeW(w);
    if (
      prev &&
      (piezaW(prev) !== piezaW(w) ||
        cajaDeW(prev) !== cajaDeW(w) ||
        forzado(w) ||
        (caja ? false :
        !seguidas(prev, w) ||
        cur.length >= SUBTITULOS.maxPalabras ||
        texto([...cur, w]).length > SUBTITULOS.maxLetras ||
        cierra(prev) ||
        w.start - prev.end > PAUSA))
    ) {
      grupos.push(cur);
      cur = [];
    }
    cur.push(w);
  }
  if (cur.length) grupos.push(cur);
}
// restos sueltos de un hueco ("y", "de"): grupo de palabras de 1-2 letras pegado a una palabra escondida. Tampoco van.
for (let k = grupos.length - 1; k >= 0; k--) {
  const g = grupos[k];
  const vecinas = [PALABRAS[IDX.get(g[0])! - 1], PALABRAS[IDX.get(g[g.length - 1])! + 1]];
  if (g.every((w) => limpio(w.word).length <= 2) && vecinas.some((w) => w && OCULTAS.has(w))) {
    g.forEach((w) => OCULTAS.add(w));
    grupos.splice(k, 1);
  }
}

// ---------------------------------------------------------------- tiempos (cuadros)
type Tiempo = {pieza: number; d: number; f0: number; f1: number};
/** Cuadro en que querría aparecer (la primera palabra, ANTES cuadros antes, nunca antes del corte). */
const deseado = (ps: Palabra[]) => Math.max(PIEZAS[piezaW(ps[0])].ini, cuadro(ps[0].start) - ANTES);
/** Hasta dónde querría quedar: QUEDA s después de la última palabra, o hasta la siguiente si esa está en pantalla. */
const finDe = (ps: Palabra[]) => {
  const u = ps[ps.length - 1];
  const sig = PALABRAS[IDX.get(u)! + 1];
  const f = cuadro(u.end + QUEDA);
  return sig && OCULTAS.has(sig) ? Math.min(f, cuadro(sig.start)) : f;
};

/** Duración que tendría cada grupo arrancando en su cuadro deseado (sin correr nada). */
const naturales = (gs: Palabra[][]) =>
  gs.map((ps, i) => {
    const d = deseado(ps);
    const p = piezaW(ps[0]);
    const sig = gs[i + 1] && piezaW(gs[i + 1][0]) === p ? deseado(gs[i + 1]) : PIEZAS[p].fin;
    return Math.min(sig, PIEZAS[p].fin, Math.max(finDe(ps), d + minDe(ps))) - d;
  });

/** Encadena los bloques de cada pieza para que todos duren SUB_MIN o más sin cruzar el corte: cada uno entra lo más
 *  cerca posible de lo deseado, siempre a ±MAX_CORRIDO cuadros de su primera palabra; el que necesita más alarga su
 *  salida (no su entrada). mal = primer bloque que no entra así (-1 = todos entran). */
const encadenar = (gs: Palabra[][]): {ts: Tiempo[]; mal: number} => {
  const ts: Tiempo[] = gs.map((ps) => ({pieza: piezaW(ps[0]), d: deseado(ps), f0: 0, f1: 0}));
  let mal = -1;
  for (let a = 0; a < ts.length; ) {
    let b = a;
    while (b + 1 < ts.length && ts[b + 1].pieza === ts[a].pieza) b++;
    const {ini, fin} = PIEZAS[ts[a].pieza];
    const w0 = (i: number) => cuadro(gs[i][0].start);
    // m: lo más temprano y M: lo más tarde que puede entrar cada uno dejando SUB_MIN a todos los de la pieza
    const m: number[] = [];
    const M: number[] = [];
    const mn = (i: number) => minDe(gs[i]);
    for (let i = a; i <= b; i++) m[i] = Math.max(ini, w0(i) - MAX_CORRIDO, i > a ? m[i - 1] + mn(i - 1) : ini);
    for (let i = b; i >= a; i--) M[i] = Math.min(fin - mn(i), w0(i) + MAX_CORRIDO, i < b ? M[i + 1] - mn(i) : fin);
    for (let i = a; i <= b; i++) {
      if (m[i] > M[i] && mal < 0) mal = i;
      ts[i].f0 = Math.min(M[i], Math.max(m[i], ts[i].d, i > a ? ts[i - 1].f0 + mn(i - 1) : ini));
    }
    for (let i = a; i <= b; i++) ts[i].f1 = Math.min(i < b ? ts[i + 1].f0 : fin, Math.max(finDe(gs[i]), ts[i].f0 + mn(i)));
    a = b + 1;
  }
  return {ts, mal};
};

const juntar = (gs: Palabra[][], k: number, holgura: number) => {
  const misma = (i: number, j: number) =>
    i >= 0 && j < gs.length && piezaW(gs[i][0]) === piezaW(gs[j][0]) && seguidas(gs[i][gs[i].length - 1], gs[j][0]);
  if (misma(k - 1, k) && entran(gs[k - 1], gs[k], holgura)) gs.splice(k - 1, 2, [...gs[k - 1], ...gs[k]]);
  else if (misma(k, k + 1) && entran(gs[k], gs[k + 1], holgura)) gs.splice(k, 2, [...gs[k], ...gs[k + 1]]);
  else return false;
  return true;
};

/** Pasa una palabra del vecino al bloque k (la última del anterior o la primera del siguiente) si los dos siguen
 *  entrando (1-3 palabras + holgura, ≤ 16 letras): "Europa y Estados | y Unidos" -> "Europa y | Estados y Unidos". */
const pasar = (gs: Palabra[][], k: number, desde: -1 | 1) => {
  const j = k + desde;
  if (j < 0 || j >= gs.length || gs[j].length < 2 || piezaW(gs[j][0]) !== piezaW(gs[k][0])) return false;
  const w = desde < 0 ? gs[j][gs[j].length - 1] : gs[j][0];
  const nuevo = desde < 0 ? [w, ...gs[k]] : [...gs[k], w];
  if (!(desde < 0 ? seguidas(w, gs[k][0]) : seguidas(gs[k][gs[k].length - 1], w)) || !entran(nuevo, [], 1)) return false;
  gs[k] = nuevo;
  gs[j] = desde < 0 ? gs[j].slice(0, -1) : gs[j].slice(1);
  return true;
};

const armar = (): {ps: Palabra[]; t: Tiempo}[] => {
  const gs = grupos.map((g) => [...g]);
  // 1. como Bradford: el que no llega a SUB_MIN se junta con el de al lado si entran juntos (1-3 palabras, ≤16 letras)
  for (let k = 0; k < gs.length; k++) {
    if (naturales(gs)[k] < minDe(gs[k]) && juntar(gs, k, 0)) k = Math.max(-1, k - 2);
  }
  // 2. el resto se corre (±MAX_CORRIDO de su palabra); si no alcanza, se junta con el de al lado (una palabra de
  //    holgura) o le saca una palabra al vecino. Si nada alcanza: Error (en validar sigue, para listar todos).
  const vistos = new Set<string>();
  const forzados = new Set<Palabra>();
  for (;;) {
    const {ts, mal: k} = encadenar(gs);
    if (k < 0) return gs.map((ps, i) => ({ps, t: ts[i]}));
    const clave = gs.map((g) => g.length).join(",");
    const nuevo = !vistos.has(clave);
    vistos.add(clave);
    if (nuevo && (juntar(gs, k, 1) || pasar(gs, k, 1) || pasar(gs, k, -1))) continue;
    if (!forzados.has(gs[k][0]))
      falla(`subtítulos: "${texto(gs[k])}" (${(ts[k].d / FPS).toFixed(2)} s) no llega a ${minDe(gs[k])} cuadros sin correrse más de ${MAX_CORRIDO} ni cruzar un corte`,
        {texto: `subtítulo "${texto(gs[k])}"`, cuadro: ts[k].d, que: "subtítulo corto", cuanto: `< ${minDe(gs[k])} cuadros (0,4 s) sin cruzar el corte`,
          sugerencia: "maxPalabras/maxLetras de SUBTITULOS o tapar esa palabra con un texto del plan"});
    forzados.add(gs[k][0]);
    // en validar sigue: lo junta a la fuerza con el vecino de su pieza (o lo saca) para revisar los que vienen después
    const misma = (j: number) => j >= 0 && j < gs.length && piezaW(gs[j][0]) === piezaW(gs[k][0]);
    if (misma(k - 1)) gs.splice(k - 1, 2, [...gs[k - 1], ...gs[k]]);
    else if (misma(k + 1)) gs.splice(k, 2, [...gs[k], ...gs[k + 1]]);
    else gs.splice(k, 1);
  }
};

// ---------------------------------------------------------------- alto, y por pieza y chequeo
const fuente = {letra: LETRA.subtitulo.familia, peso: LETRA.subtitulo.peso};
const ALTO = medirTexto("Hg", SUBTITULOS.tam, fuente).h;
const yPieza = new Map<number, number>();
/** y del centro del texto quieto en la pieza `n` (la caja con la subida tiene que entrar bajo el mentón). */
const yDe = (n: number) => {
  if (!yPieza.has(n)) {
    const p = PIEZAS[n];
    if (T.y !== undefined) yPieza.set(n, T.y); // Tiago: el bloque fijo en su lugar (y de estilo.ts)
    else yPieza.set(n, bajoElMenton(p.ini / FPS, p.fin / FPS, ALTO + SUBIDA, SUBTITULOS.margenMenton, "pantalla") - SUBIDA / 2);
  }
  return yPieza.get(n)!;
};

/** Modo "escribe": cuadro local de cada letra. Cada palabra se escribe mientras se dice (la primera desde el cuadro 0);
 *  el espacio sale con la palabra que sigue. Todo queda escrito al 70 % del bloque y como tarde SUB_MIN cuadros antes
 *  del final (se lee entero 0,4 s; _completo() de chequeo.py usa el mismo tope). */
export const topeEscribe = (n: number) => Math.max(0, Math.min(Math.floor((n - 1) * 0.7), n - SUB_MIN));
const apariciones = (ps: Palabra[], f0: number, f1: number) => {
  const tope = topeEscribe(f1 - f0);
  const ap: number[] = [];
  ps.forEach((w, k) => {
    const letras = Array.from(limpio(w.word));
    const a = k === 0 ? 0 : Math.min(tope, Math.max(0, cuadro(w.start) - f0));
    const z = Math.min(tope, Math.max(a, cuadro(w.end) - f0));
    if (k > 0) ap.push(a);
    letras.forEach((_, j) => ap.push(Math.round(a + ((z - a) * j) / letras.length)));
  });
  return ap;
};

export const BLOQUES: Bloque[] = SUBTITULOS.activo
  ? armar().map(({ps, t}) => {
      const txt = texto(ps);
      const sale = t.f1 === PIEZAS[t.pieza].fin ? 0 : RITMO.subSale;
      const ap = SUBTITULOS.modo === "escribe" ? apariciones(ps, t.f0, t.f1) : [];
      return {ps, txt, pieza: t.pieza, f0: t.f0, f1: t.f1, sale, y: yDe(t.pieza), ap};
    })
  : [];

/** Pantallas fijas del plan (tipos propios con capa "pantalla"): un subtítulo no las puede pisar. */
const FIJAS = PLAN.pantallas.filter((el) => capaDe(el) === "pantalla" && !tapaDe(el)).map((el) => ({el, ...cajaDe(el), v: ventana(el)}));

BLOQUES.forEach((b, i) => {
  const d = (que: string, cuanto: string, sugerencia: string) => ({texto: `subtítulo "${b.txt}"`, cuadro: b.f0, que, cuanto, sugerencia});
  if (b.f1 - b.f0 < minDe(b.ps))
    falla(`subtítulos: "${b.txt}" dura ${b.f1 - b.f0} cuadros (mín ${minDe(b.ps)})`, d("subtítulo corto", `${b.f1 - b.f0} cuadros (mín ${minDe(b.ps)})`, "juntarlo con el vecino"));
  else if (b.ap.length && b.f1 - b.f0 - Math.max(...b.ap) < SUB_MIN)
    falla(`subtítulos: "${b.txt}" queda escrito entero ${b.f1 - b.f0 - Math.max(...b.ap)} cuadros (mín ${SUB_MIN})`,
      d("subtítulo corto (escribe)", `entero ${b.f1 - b.f0 - Math.max(...b.ap)} cuadros (mín ${SUB_MIN})`, "juntarlo con el vecino"));
  if (b.f0 < PIEZAS[b.pieza].ini || b.f1 > PIEZAS[b.pieza].fin)
    falla(`subtítulos: "${b.txt}" cruza un corte`, d("cruza un corte", `pieza ${b.pieza + 1}`, "partir el bloque en el corte"));
  if (i > 0 && BLOQUES[i - 1].f1 > b.f0)
    falla(`subtítulos: "${b.txt}" se pisa con el anterior`, d("se pisa con el anterior", `${BLOQUES[i - 1].f1 - b.f0} cuadros`, "revisar los tiempos"));
  if (Math.abs(b.f0 - cuadro(b.ps[0].start)) > MAX_CORRIDO)
    falla(`subtítulos: "${b.txt}" entra ${b.f0 - cuadro(b.ps[0].start)} cuadros corrido de su palabra (máx ±${MAX_CORRIDO})`,
      d("corrido de su palabra", `${b.f0 - cuadro(b.ps[0].start)} cuadros (máx ±${MAX_CORRIDO})`, "revisar palabras.json"));
  const {w} = medirTexto(b.txt, SUBTITULOS.tam, fuente);
  // la caja va de la posición quieta a SUBIDA px más abajo (donde arranca la entrada)
  const caja = cajaCentro(W / 2, b.y + SUBIDA / 2, w, ALTO + SUBIDA);
  chequear(`subtítulo ${b.txt}`, caja, b.f0, b.f1, {
    modo: "pantalla", letra: [{txt: b.txt, tam: SUBTITULOS.tam, ...LETRA.subtitulo, serie: true}],
    // sobre el pelo, Error; la distancia a la silueta no: la pone bajoElMenton (margenMenton, control.md:40) y donde no
    // hay lugar quedan pegados (AVISO "subtítulos pegados al mentón" del chequeo, lo decide Leandro)
    silueta: 0,
  });
  for (const x of FIJAS)
    if (x.v[0] < b.f1 && b.f0 < x.v[1] && seTocan(caja, x.caja))
      falla(`subtítulos: "${b.txt}" (cuadro ${b.f0}) pisa la pantalla fija ${x.el.tipo} "${x.texto}": moverla o SUBTITULOS.activo = false`,
        d("pisa una pantalla fija", `${x.el.tipo} "${x.texto}"`, "moverla o SUBTITULOS.activo = false"));
});

/** Tiago (estilo.ts > SUBTITULOS.fantasma): el bloque entero queda fijo desde que entra; cada palabra sube en 3 cuadros
 *  cuando se dice (escribe: su primera letra en b.ap) y las que faltan esperan en fantasma. Clave en violeta; los
 *  bloques de SUBTITULOS.cajas van en una caja violeta (letra 700). */
const SUBE = 3;
const Tiago: React.FC<{b: Bloque; lf: number; s: number}> = ({b, lf, s}) => {
  const ws = b.txt.split(" ");
  let j = 0;
  const desde = ws.map((w) => {
    const a = b.ap[j] ?? 0;
    j += w.length + 1;
    return a;
  });
  const caja = enCaja(b.ps);
  const e0 = entrada(lf, SUBE, "entra");
  return (
    <div style={{position: "absolute", left: 0, top: b.y - ALTO / 2, width: W, height: ALTO, display: "flex", justifyContent: "center", opacity: 1 - s}}>
      <div
        style={{
          display: "flex", gap: "0.27em", alignItems: "center", whiteSpace: "nowrap", lineHeight: `${ALTO}px`,
          fontFamily: `"${LETRA.subtitulo.familia}"`, fontWeight: caja ? 700 : LETRA.subtitulo.peso, fontSize: SUBTITULOS.tam,
          color: SUBTITULOS.color, textShadow: caja ? "none" : SUBTITULOS.sombra,
          ...(caja ? {background: T.fondoCaja ?? "#7C4DFF", borderRadius: 12, padding: "0 16px", lineHeight: `${ALTO - 8}px`,
            boxShadow: "0 6px 22px rgba(60,20,140,0.45)", opacity: e0, scale: `${0.92 + 0.08 * e0}`} : {}),
        }}
      >
        {ws.map((w, i) => {
          const p = entrada(lf, SUBE, "entra", desde[i]);
          const clave = !caja && esClave(b.ps[i]);
          return (
            <span key={i} style={{display: "inline-block", opacity: (T.fantasma ?? 0.3) + (1 - (T.fantasma ?? 0.3)) * p,
              transform: `translateY(${(1 - p) * 10}px)`, color: clave ? T.colorClave ?? "#C2A7E1" : undefined}}>
              {w}
            </span>
          );
        })}
      </div>
    </div>
  );
};

/** Subtítulos fijos en pantalla: van FUERA de <Camara>. */
export const Subtitulos: React.FC = () => {
  const f = useCurrentFrame();
  const b = BLOQUES.find((x) => f >= x.f0 && f < x.f1);
  if (!b) return null;
  const lf = f - b.f0;
  const escribe = SUBTITULOS.modo === "escribe";
  const e = escribe ? 1 : entrada(lf, RITMO.subEntra, "entra");
  const s = salida(lf, b.f1 - b.f0, b.sale, "sale");
  if (T.fantasma !== undefined && escribe) return <Tiago b={b} lf={lf} s={s} />;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: b.y - ALTO / 2,
        width: W,
        height: ALTO,
        lineHeight: `${ALTO}px`,
        textAlign: "center",
        whiteSpace: "nowrap",
        fontFamily: `"${LETRA.subtitulo.familia}"`,
        fontWeight: LETRA.subtitulo.peso,
        fontSize: SUBTITULOS.tam,
        color: SUBTITULOS.color,
        textShadow: SUBTITULOS.sombra,
        opacity: e * (1 - s),
        transform: `translateY(${(1 - e) * SUBIDA}px)`,
      }}
    >
      {escribe
        ? Array.from(b.txt).map((c, i) => (
            <span key={i} style={{visibility: lf >= b.ap[i] ? "visible" : "hidden"}}>
              {c}
            </span>
          ))
        : b.txt}
    </div>
  );
};
