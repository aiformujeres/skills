// Tipos de elemento propios de un estilo (se declaran en TIPOS_PROPIOS de estilo.ts; ejemplo en FICHA.md).
// Cada uno pasa por chequear() (zona, boca, ojos), sale en plan.json, saltea sus palabras en los subtítulos y se monta
// solo en Demo.tsx en su capa. Sin imports en tiempo de ejecución (estilo.ts lo usa al cargar).
import type React from "react";
import type {DefTapa} from "./tapa";
import type {Caja, Herramientas} from "./zona";

/** Lo mínimo de todo elemento del plan: segundos en que entra y en que termina. */
export type Tiempos = {ini: number; fin: number};
/** detras = detrás de Persona (escena; solo se chequea la zona, no la boca). frente = escena, dentro de <Camara> (se
 *  mueve con la cámara). pantalla = fijo en pantalla, fuera de <Camara> (como los subtítulos). */
export type Capa = "detras" | "frente" | "pantalla";
/** Props del componente: el elemento, cuadros que dura y cuadros de salida (0 si termina justo en un corte).
 *  Va dentro de una <Sequence>: useCurrentFrame() da el cuadro local (0 = ini). */
export type PropsPropio<P> = {el: P; dur: number; sale: number};

export type TipoPropio<P extends Tiempos> = {
  Componente: React.FC<PropsPropio<P>>;
  /** caja quieta (sin entrada ni salida) en coordenadas de su capa: la que se chequea y va a plan.json */
  caja: (el: P, h: Herramientas) => Caja;
  /** "frente" si no se dice */
  capa?: Capa;
  /** texto que se ve (plan.json y huecos de subtítulos); si no se dice, el.txt */
  texto?: (el: P) => string;
  /** Placa o tarjeta que tapa el plano completo y muestra a Persona achicado (tapa.ts). Mientras se ve, validar mide la
   *  cara donde está de verdad (en la tapa) y plan.json lleva esa cámara. El elemento mismo no se chequea como texto
   *  (es el cuadro de Persona): sus textos van en elementos aparte, encima. */
  tapa?: (el: P) => DefTapa;
};

/** Declara un tipo propio con sus props tipadas: tipo<{ini; fin; txt; ...}>({Componente, caja, capa}). */
export const tipo = <P extends Tiempos>(t: TipoPropio<P>) => t;

/** Elementos del plan que salen de TIPOS_PROPIOS: {tipo: "<nombre>", ...props}. */
export type ElementosPropios<T> = {
  [K in keyof T & string]: T[K] extends TipoPropio<infer P> ? {tipo: K} & P : never;
}[keyof T & string];
