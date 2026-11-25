// Compartidos v2 · Titulo2: el título de 2 líneas de Tiago Lemos (03 1,63-4,30 "EDIÇÃO / INCRÍVEL", 05 0,0-3,23
// "POSTAR / UM VÍDEO", 06 0,96 "20 MINUTOS", 05b 29,5-33,3 "MÁQUINA DE EDIÇÃO" sobre el pecho).
//   - rótulo mono 24 px espaciado 0,3 em (entra primero, en 4 cuadros: fundido + sube 10 px + desenfoque 4 -> 0)
//   - línea 1 blanca -> lavanda; línea 2 violeta en degradé #9171E5 -> #6B53BA con un brillo que la recorre
//   - cada línea entra con máscara recta en 4 cuadros (sube dentro de su caja, desenfoque 6 -> 0); la 2.ª en su palabra
//   - todo el título asienta: escala 1,05 -> 1 en 8 cuadros desde la línea 1
//   - sale con fundido + desenfoque (0 -> 14 px), sube 16 px y crece 5 %, en 5 cuadros desde `sale`
// Modos:
//   - "pecho": en lugar del subtítulo (apagá el subtítulo de entraRotulo-1 a sale+5). Las dos líneas en un renglón,
//     124 px, rótulo en y 1088 (caja del renglón 1120-1274, letras de ~1153 a ~1240). Va DELANTE de Persona (no pisa boca: dejá el mentón
//     arriba de y ~1110 con la cámara; ver T3, plano completo con origen abajo).
//   - "pelo": arriba de la cabeza, apilado, 118 px, rótulo en y 292 (líneas en ~330-470). Como Tiago, va DETRÁS de
//     Persona (en `detras` del <PlanoAbierto>) para que el pelo tape la base de la 2.ª línea; si no tiene que tocar el pelo,
//     va en `delante`.
// Todo por cuadro (sirve dentro de <Desenfoque>: marcá [entra1-1, entra1+5], [entra2-1, entra2+5] y [sale, sale+6]).
// Ojo: el degradé va en backgroundImage (el atajo `background` después de backgroundClip lo reinicia y sale un bloque).
// Fuente: Poppins 700 (la más cercana a la grotesca gruesa de Tiago que hay en public/fuentes; Plus Jakarta no está).
// Sonido sugerido: nota en entra1 (-6 dB) + impacto_grave suave (-15), nota en entra2 (-9), whoosh_aire en sale (-16).
// Uso:
//   import {Titulo2} from "../compartidos/Titulo2";
//   <Titulo2 f={g} modo="pecho" rotulo="EN MENOS DE" l1="14" l2="DÍAS" entraRotulo={517} entra1={524} entra2={536} sale={548} />
//   <Titulo2 f={g} modo="pelo" rotulo="UNA LLAMADA" l1="100 %" l2="GRATUITA" entra1={980} entra2={992} sale={1030} />
import React from "react";
import {interpolate} from "remotion";
import {C, MONO, ss} from "../../comunes";

export type Titulo2Props = {
  f: number;
  rotulo?: string;
  l1: string;
  l2: string;
  /** cuadro en que entra el rótulo (por defecto entra1 - 4) */
  entraRotulo?: number;
  entra1: number;
  /** la 2.ª línea entra en su palabra */
  entra2: number;
  /** desde acá sale en 5 cuadros (sin `sale` queda puesto) */
  sale?: number;
  modo?: "pecho" | "pelo";
  /** borde de arriba del rótulo (por defecto: pecho 1104, pelo 292) */
  y?: number;
  /** centro horizontal (por defecto 540) */
  x?: number;
  /** cuerpo de las líneas (por defecto: pecho 96, pelo 118) */
  tamano?: number;
  /** las dos líneas en un renglón (por defecto: pecho sí, pelo no) */
  enLinea?: boolean;
  /** cada cuántos cuadros vuelve a pasar el brillo por la línea 2 (por defecto 44; 0 = una sola vez) */
  brilloCada?: number;
  /** degradés propios (CSS) si hace falta otro color */
  degrade1?: string;
  degrade2?: string;
};

const DEG1 = "linear-gradient(180deg, #FFFFFF 0%, #FBF8FF 40%, #DCCFF7 78%, #C9B6F0 100%)";
const DEG2 = "linear-gradient(180deg, #AE95F4 0%, #9171E5 42%, #7A5FCF 72%, #6B53BA 100%)";
const BRILLO = "linear-gradient(100deg, rgba(255,255,255,0) 38%, rgba(255,255,255,0.92) 50%, rgba(255,255,255,0) 62%)";

// T3 vuelta 3 (fluidez): variante local de compartidos/Titulo2: líneas y rótulo entran en 6 cuadros con freno suave
// (opacidad en 3), nunca enteras en 1 cuadro.
const AS = (u: number) => { const x = Math.min(1, Math.max(0, u)); return 1 - (1 - x) * (1 - x); };
export const Titulo2T3: React.FC<Titulo2Props> = ({f, rotulo, l1, l2, entraRotulo, entra1, entra2, sale, modo = "pecho", y, x = 540, tamano, enLinea, brilloCada = 44, degrade1 = DEG1, degrade2 = DEG2}) => {
  const er = entraRotulo ?? entra1 - 4;
  const desde = Math.min(er, entra1);
  if (f < desde) return null;
  const vs = sale === undefined ? 0 : interpolate(f, [sale, sale + 5], [0, 1], C);
  if (vs >= 1) return null;
  const pecho = modo === "pecho";
  const t = tamano ?? (pecho ? 124 : 118);
  const top = y ?? (pecho ? 1088 : 292);
  const fila = enLinea ?? pecho;
  const h = Math.round(t * 1.24);

  // rótulo
  const ur = AS((f - er) / 6);
  // asienta (escala 1,05 -> 1) desde la línea 1
  const ua = AS((f - entra1) / 8);
  const escala = (f < entra1 ? 1.05 : 1.05 - 0.05 * ua) * (1 + 0.05 * ss(vs));
  // salida: la 2.ª línea va un cuadro después
  const salida = (d: number) => (sale === undefined ? 0 : ss(interpolate(f, [sale + d, sale + d + 4], [0, 1], C)));

  const linea = (texto: string, entra: number, li: number) => {
    // antes de entrar ocupa su lugar (invisible): la línea 1 no se corre cuando llega la 2.ª
    const antes = f < entra;
    const u = antes ? 0 : AS((f - entra) / 6);
    const op = antes ? 0 : Math.min(1, (f - entra) / 3);
    const v = salida(li);
    const base: React.CSSProperties = {fontFamily: "Poppins", fontWeight: 700, fontSize: t, lineHeight: `${h}px`, letterSpacing: "-0.012em", whiteSpace: "nowrap", display: "inline-block", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent"};
    // brillo: barre de izquierda a derecha en 12 cuadros, 3 cuadros después de entrar; se repite cada brilloCada
    let pb = -1;
    if (li === 1) {
      const d = f - (entra + 3);
      const k = brilloCada > 0 && d >= 0 ? d % brilloCada : d;
      if (k >= 0 && k <= 12) pb = k / 12;
    }
    const halo = li === 0 ? "drop-shadow(0 5px 16px rgba(0,0,0,0.5)) drop-shadow(0 0 22px rgba(180,150,255,0.28))" : "drop-shadow(0 5px 16px rgba(0,0,0,0.45)) drop-shadow(0 0 26px rgba(145,113,229,0.62))";
    return (
      <div key={li} style={{position: "relative", height: h, overflow: u < 1 ? "hidden" : "visible", padding: `0 ${t * 0.08}px`, marginTop: !fila && li === 1 ? -t * 0.2 : 0}}>
        <div style={{transform: `translateY(${(1 - u) * h - v * 16}px)`, filter: `blur(${(1 - u) * 6 + v * 14}px)`, opacity: op * (1 - v)}}>
          <div style={{position: "relative", filter: halo}}>
            <span style={{...base, backgroundImage: li === 0 ? degrade1 : degrade2}}>{texto}</span>
            {pb >= 0 ? (
              <span style={{...base, position: "absolute", left: 0, top: 0, backgroundImage: BRILLO, backgroundSize: "300% 100%", backgroundPosition: `${100 - pb * 100}% 0`, backgroundRepeat: "no-repeat", mixBlendMode: "screen"}}>{texto}</span>
            ) : null}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div style={{position: "absolute", left: x - 540, top, width: 1080, display: "flex", flexDirection: "column", alignItems: "center", transform: `scale(${escala})`, transformOrigin: `540px ${t}px`}}>
      {rotulo ? (
        <div style={{fontFamily: MONO, fontWeight: 500, fontSize: 24, letterSpacing: "0.3em", paddingLeft: "0.3em", color: "rgba(232,224,252,0.9)", whiteSpace: "nowrap", textShadow: "0 2px 10px rgba(0,0,0,0.7)", opacity: ur * (1 - vs), transform: `translateY(${(1 - ur) * 10 - vs * 12}px)`, filter: `blur(${(1 - ur) * 4 + vs * 10}px)`, marginBottom: pecho ? 0 : 4}}>
          {rotulo}
        </div>
      ) : null}
      <div style={{display: "flex", flexDirection: fila ? "row" : "column", alignItems: "center", gap: fila ? t * 0.1 : 0}}>
        {linea(l1, entra1, 0)}
        {linea(l2, entra2, 1)}
      </div>
    </div>
  );
};
