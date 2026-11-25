// Forma de datos.json (lo escribe scripts/armar.py). Tiempos ya en cuadros de salida (claves f, f_...).
export type Palabra = [string, number];
export type Frase = {palabras: Palabra[]; acento_desde?: number; autor?: string; f_autor?: number};
export type Grafico = {tipo: string} & Record<string, unknown>;
export type Pz = {
  ini: number; fin: number; kicker?: string; titulo?: string[]; encabezado?: string;
  grafico?: Grafico; remate?: Frase;
};
export type Lateral = {texto: string; sub?: string; f: number};
export type GrupoLat = {items: Lateral[]; fin: number; viaja: boolean};
export type Datos = {
  fps: number; n: number; video: string; camara: number[][]; pizarras: Pz[]; laterales: GrupoLat[];
  fundido_final: number; relleno_marco: string;
};
export type Area = {x: number; y: number; w: number; h: number};
