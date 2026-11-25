// Vuelta 11 (crítica v10, arreglo 1): achique de f204 (T1 -> vista previa del panel), una sola curva para los dos lados.
// T1 (g < 204) llega a pantalla completa (E = 1) en 204 alejando a ACH.v0 por cuadro (E = cuánto se ve el cuadro respecto de
// pantalla completa); el panel (g >= 204) sigue desde E = 1 con esa misma velocidad: ln E = L · achiqueP(g), L = ln(1/SFULL).
// Medido en Tiago (control/v2_ensamble/vuelta11_a/escala_previa_antes.txt, T02 9,80-10,23, plantilla de la cara): desde 0,95
// la escala hace -5, -10, -14, -16,5, -19, -12, -7, -3 % por cuadro a 30 y queda en 0,355: el 10-90 % del camino tarda 0,18 s
// (no 0,07-0,10). achiqueP copia ese perfil (fracción del log por cuadro a 30 = 0,8 cuadros de 24) y termina quieto en 212.
export const ACH = {g0: 204, g1: 212, v0: -0.019, L: -1.156};
const P: [number, number][] = [
  [0, 0], [0.8, 0.055], [1.6, 0.162], [2.4, 0.318], [3.2, 0.501], [4.0, 0.715], [4.8, 0.841], [5.6, 0.917], [6.4, 0.96], [7.2, 0.985], [8.0, 1],
];
// pendientes de Fritsch-Carlson (monótona, sin pasarse); la primera = la velocidad con la que llega T1
const D = P.slice(1).map(([x, y], i) => (y - P[i][1]) / (x - P[i][0]));
const M = P.map((_, i) => {
  if (i === 0) return ACH.v0 / ACH.L;
  if (i === P.length - 1) return 0;
  const [d0, d1] = [D[i - 1], D[i]];
  if (d0 * d1 <= 0) return 0;
  const [h0, h1] = [P[i][0] - P[i - 1][0], P[i + 1][0] - P[i][0]];
  return (3 * (h0 + h1)) / ((2 * h1 + h0) / d0 + (h1 + 2 * h0) / d1);
});
/** 0 en 204 (pantalla completa) -> 1 en 212 (vista previa); para g < 204 sigue la recta de llegada (lo que hace T1) */
export const achiqueP = (g: number) => {
  const x = g - ACH.g0;
  if (x <= 0) return (ACH.v0 / ACH.L) * x;
  if (x >= P[P.length - 1][0]) return 1;
  let i = 0;
  while (P[i + 1][0] < x) i++;
  const h = P[i + 1][0] - P[i][0];
  const u = (x - P[i][0]) / h;
  return (2 * u ** 3 - 3 * u ** 2 + 1) * P[i][1] + (u ** 3 - 2 * u ** 2 + u) * h * M[i] + (-2 * u ** 3 + 3 * u ** 2) * P[i + 1][1] + (u ** 3 - u ** 2) * h * M[i + 1];
};
/** E (escala del cuadro de Persona respecto de pantalla completa) que dan los dos lados en el cuadro global g, desde 204 */
export const achiqueE = (g: number) => Math.exp(ACH.L * achiqueP(g));
