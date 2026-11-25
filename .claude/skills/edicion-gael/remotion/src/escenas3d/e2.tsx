// E2 (03/10/26): "si hoy estás haciendo tus anuncios,". Los anuncios de hoy del cliente: tres celulares 9:16 con reels
// corriendo, parados en abanico sobre el piso, con cotas 1080 / 1920. En "anuncios" el del medio se adelanta con rebote,
// destella, se le aprieta play y su barra se llena en naranja. Órbita lenta; sale hacia arriba (la cámara baja).
import React from "react";
import {AbsoluteFill} from "remotion";
import {TrazoLuz} from "../comp";
import {C, clamp01, eInOut, eOut} from "../sis";
import {
  Cuerpo, Escena3D, Escenario, Fase, Num, Obj, Piso, PropsEscena, Sombras, Sust, Svg, Capa, Verbo, W, bisagra, camA, camFases, dof, entra, movDe,
  pulso, res, sacudon, useTiempo,
} from "../kit3d";
import {CH, CW, Celular} from "./e2_celular";

const OL: Obj = {x: -410, y: 0, z: -420, ry: 24};
const OM0: Obj = {x: 0, y: 0, z: 0, ry: 0};
const OR: Obj = {x: 410, y: 0, z: -420, ry: -24};
const T_AD = 2.85; // "anuncios": el del medio se adelanta
const om = (t: number): Obj => ({...OM0, z: 170 * res((t - T_AD) / 0.42)});
const objetos = (t: number) => [OL, om(t), OR];
const YC = 640 - 40 - CH / 2; // centro de los celulares: la base queda a 40 del piso
const DY = YC - 150; // objetivo arriba del centro: los celulares abajo, el texto arriba

const CIN = {...camA(OM0, 1950, -16, 9, -2, DY), tx: -420};
const C0 = camA(OM0, 1880, -9, 8, 0, DY);
const C1 = camA(OM0, 1760, 6, 7, 0.6, DY);
const C2 = {...camA(OM0, 1700, 9, 7, 0.8, DY), ty: DY + 120}; // baja: el contenido sale hacia arriba
const FASES: Fase[] = [
  {t0: 1.6, t1: 1.9, a: CIN, b: C0, e: eOut},
  {t0: 1.9, t1: 3.42, a: C0, b: C1, e: (x) => x},
  {t0: 3.42, t1: 3.62, a: C1, b: C2, e: (x) => x * x},
];
const camara = (t: number) => {
  const c = camFases(FASES, t);
  c.ty += sacudon(t, T_AD + 0.05, 6);
  return c;
};

const WS: W[] = [
  {s: "si", t: 1.69, fin: 1.83}, {s: "hoy", t: 1.83, fin: 2.05}, {s: "estás", t: 2.05, fin: 2.31},
  {s: "haciendo", t: 2.31, fin: 2.63}, {s: "tus", t: 2.63, fin: 2.85},
];
const NA: W = {s: "ANUNCIOS,", t: T_AD, fin: 3.4};

// cotas de escala junto al celular del medio (decorado: solo números)
const Cotas: React.FC<{t: number; o: Obj; filtro?: string}> = ({t, o, filtro}) => {
  const a = eOut((t - 2.2) / 0.35);
  if (a <= 0) return null;
  const x0 = -CW / 2, y0 = YC - CH / 2;
  return (
    <Capa o={o} x={x0 - 70} y={y0 - 60} z={4} w={CW + 140} h={CH + 120} filtro={filtro} op={a}>
      <Svg w={CW + 140} h={CH + 120}>
        <g stroke={C.gris} strokeWidth={1.3} fill="none">
          <path d={`M36 60V${60 + CH * a}M28 60h16M28 ${60 + CH}h16`} />
          <path d={`M70 ${CH + 96}H${70 + CW * a}M70 ${CH + 88}v16M${70 + CW} ${CH + 88}v16`} />
        </g>
        <g transform={`translate(26 ${60 + CH / 2}) rotate(-90)`}><Num x={0} y={0} s="1920" size={16} al="middle" /></g>
        <Num x={70 + CW / 2} y={CH + 116} s="1080" size={16} al="middle" />
        <Num x={70} y={40} s="9:16" size={14} />
      </Svg>
    </Capa>
  );
};

const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  const m = om(t);
  const ent = [entra(t, 1.42, 0.42), entra(t, 1.62, 0.42), entra(t, 1.8, 0.42)];
  const ex = (k: number) => bisagra(CH, 76 * (1 - ent[k]));
  const playK = t < T_AD ? 1 : 1 - clamp01((t - T_AD) / 0.15);
  const llena = eInOut((t - 2.95) / 0.45);
  const cu = (o: Obj, k: number): Cuerpo => ({o, x0: -CW / 2, x1: CW / 2, yb: YC + CH / 2, op: clamp01(ent[k] * 2)});
  const tapa = (k: number) => clamp01(ent[k] * 3);
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} marcas={[{o: OL, t: 1.9}, {o: m, t: 1.85}, {o: OR, t: 2.15}]} />
        <Sombras c={c} items={[cu(OL, 1), cu(m, 0), cu(OR, 2)]} />
      </svg>
      <Escenario c={c}>
        <Celular t={t} o={OL} y={YC - CH / 2} tr={t * 1.1} m={1} prog={((t - 1.6) * 0.32 + 0.3) % 1} extra={ex(1)} filtro={dof(c, OL)} op={tapa(1)} like={clamp01((t - 2.4) / 0.25)} />
        <Celular t={t} o={OR} y={YC - CH / 2} tr={t * 0.95 + 3} m={2} prog={((t - 1.6) * 0.28 + 0.6) % 1} extra={ex(2)} filtro={dof(c, OR)} op={tapa(2)} />
        <Celular t={t} o={m} y={YC - CH / 2} tr={t < T_AD ? 2.0 : 2.0 + (t - T_AD) * 1.4} m={0} prog={0.12 + 0.86 * llena} nar={t > T_AD ? 1 : 0}
          play={playK} extra={ex(0)} filtro={dof(c, m)} op={tapa(0)} flash={pulso(t, T_AD + 0.05, 0.04, 0.25)} />
        <Cotas t={t} o={m} filtro={dof(c, m)} />
        <Capa o={m} x={-CW / 2} y={YC + CH / 2 + 18} w={200} h={24} filtro={dof(c, m)} op={tapa(0)}>
          <Svg w={200} h={24}><Num x={0} y={17} s="fig. 01" size={16} /></Svg>
        </Capa>
        {/* chispa en la punta de la barra que se llena */}
        <Capa o={m} x={-CW / 2} y={YC - CH / 2} z={10} w={CW} h={CH} filtro={dof(c, m)}>
          <Svg w={CW} h={CH}><TrazoLuz pts={[[12 + 336 * 0.12, 614], [12 + 336 * 0.98, 614]]} t0={2.95} dur={0.45} w={0.01} k={0.6} /></Svg>
        </Capa>
      </Escenario>
      <Verbo t={t} ws={WS} x={88} y={330} size={50} cursorHasta={T_AD} />
      <Sust t={t} w={NA} x={82} y={478} size={128} wdth={112} caida />
    </AbsoluteFill>
  );
};

export const E2: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc)} />;
};
