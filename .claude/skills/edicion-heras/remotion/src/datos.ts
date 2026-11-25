// Formato de los graficos que arma scripts/graficos_remotion.py desde el plan de cada video (spec.py).
// Tiempos en segundos. x, y = centro del elemento en el cuadro de 1080x1920. Colores en CSS.

export type Icono = "check" | "x";

export type Elemento =
  // detras: false = gigante fuera del plano abierto (escena en capas): va en la capa "frente", encima de todo
  | {tipo: "gigante"; ini: number; fin: number; txt: string; tam: number; pop: number; y: number; color?: string; detras?: boolean}
  | {tipo: "serif"; ini: number; fin: number; txt: string; x: number; y: number; tam: number; italica: boolean; color?: string}
  | {tipo: "anton"; ini: number; fin: number; txt: string; x: number; y: number; tam: number; color?: string}
  | {
      tipo: "pildora";
      ini: number;
      fin: number;
      txt: string;
      x: number;
      y: number;
      tam: number;
      alto: number;
      icono?: Icono;
      fondo?: string;
      rodarEntrada?: boolean;
      rodarSalida?: boolean;
    }
  | {
      tipo: "contador";
      ini: number;
      fin: number;
      x: number;
      y: number;
      tam: number;
      desde?: number;
      hasta: number;
      prefijo: string;
      sufijo: string;
      digitos: number;
      puntos: boolean;
      tContar: number;
      durContar: number;
      sub?: string;
      tamSub?: number;
      rodarEntrada?: boolean;
      rodarSalida?: boolean;
    }
  | {
      tipo: "circulo";
      ini: number;
      fin: number;
      src: string;
      x: number;
      y: number;
      ancho: number;
      flotar: boolean;
      circulo: boolean;
      rodarEntrada?: boolean;
      rodarSalida?: boolean;
    }
  | {tipo: "flecha"; ini: number; fin: number; y: number};

export type Subtitulo = {ini: number; fin: number; txt: string; y: number; tam: number};

export type Props = {
  duracion: number;
  elementos: Elemento[];
  subtitulos: Subtitulo[];
  // 30/09/26: desenfoque de movimiento, brillo detras de cifras e iconos, vineta y grano
  premium?: boolean;
  // 30/09/26 (escena en capas, aprobada 02/10): que parte renderizar. "detras" = solo palabras gigantes (van detras de
  // la persona), "frente" = todo lo demas, "vineta" y "grano" = solo ese efecto. Sin capa = todo junto, como siempre.
  capa?: "detras" | "frente" | "vineta" | "grano";
  vineta?: boolean;
  grano?: boolean;
};
