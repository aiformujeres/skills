// E13 (03/10/26): "haz clic acá abajo y agenda una asesoría 100 % gratuita en donde te vamos a decir si podemos trabajar
// juntos y qué es lo que más te conviene para tus campañas." Cuatro estaciones en escalera sobre el piso: botón con
// flecha hacia abajo, agenda, dos nodos (cliente y agencia), panel de campaña. Viajes de 8-9 cuadros entre ellas y
// movimientos internos de cámara en cada una; al final, plano general de las cuatro unidas por un cable.
// Objetos: e13_obj.tsx (el botón es el mismo de E14). Tiempo: segundos de la voz (38,5 a 47,1).
import React from "react";
import {AbsoluteFill} from "remotion";
import {C, clamp01, eInOut, eOut, eViaje, smooth} from "../sis";
import {
  Cable, Capa, Cuerpo, Escena3D, Escenario, FY, Fase, Obj, Piso, PropsEscena, Rotulo, Sombras, Sust, TrazoLuz, V3, Verbo, W, aCam, aMundo,
  camA, camFases, dof, eLargo, movDe, proy, pulso, sacudon, useTiempo,
} from "../kit3d";
import {Pt} from "../comp";
import {Agenda, Boton, Nodos, PanelK} from "./e13_obj";

// estaciones: cada una más atrás y más alta
const OB: Obj = {x: 0, y: 0, z: 0, ry: 12};
const OA: Obj = {x: 700, y: -160, z: -1250, ry: -12};
const ON: Obj = {x: -80, y: -320, z: -2500, ry: 6};
const OK: Obj = {x: 680, y: -480, z: -3750, ry: -10};
// plano general: mientras la cámara se aleja, las estaciones se juntan (entran las cuatro debajo de la frase)
const FIN: Obj[] = [OB, {x: 640, y: -40, z: -760, ry: -12}, {x: -120, y: -130, z: -1500, ry: 6}, {x: 560, y: -230, z: -2250, ry: -10}];
const ens = (t: number) => eInOut((t - 46.36) / 0.55);
const objetos = (t: number): Obj[] => [OB, OA, ON, OK].map((o, k) => {
  const f = FIN[k], e = ens(t);
  return {x: o.x + (f.x - o.x) * e, y: o.y + (f.y - o.y) * e, z: o.z + (f.z - o.z) * e, ry: o.ry};
});

// entra "arriba": la cámara baja (el contenido sube) hasta el botón
const CIN = camA(OB, 1650, 4, 2, 0, -330);
const CB0 = camA(OB, 1500, 6, 6, 0, -10), CB1 = camA(OB, 1455, 8, 6.6, 0, -10);
const CA0 = camA(OA, 1500, -6, 6, 0, -10), CA1 = camA(OA, 1455, -8, 6.6, 0, -10);
// "100 % gratuita": la cámara se aleja y sube; la agenda queda abajo y el número cae encima
const CA2 = camA(OA, 2000, -4, 9, 0, -235), CA3 = camA(OA, 1940, -6, 9.4, 0.3, -235);
// nodos: llega de un lado y en "si podemos" orbita al otro
const CN0 = camA(ON, 1500, 10, 6, 0, -75), CN1 = camA(ON, 1460, 8, 6.4, 0, -75);
const CN2 = camA(ON, 1480, -9, 6.6, 0.4, -75), CN3 = camA(ON, 1420, -6, 7, 0, -75);
const CK0 = camA(OK, 1500, 6, 6, 0, -20), CK1 = camA(OK, 1460, 8, 6.5, 0, -20);
// "para tus campañas": baja un poco hacia la curva y deja arriba lugar para la frase
const OKc: Obj = {...OK, x: OK.x + 90};
const CK2 = camA(OKc, 1560, 3, 8, 0, -120), CK3 = camA(OKc, 1500, 1.5, 8.4, 0, -120);
// plano general de las cuatro y salida a la derecha (la cámara se corre a la izquierda)
const CF1 = {tx: 200, ty: -200, tz: -1100, D: 9000, yaw: -6, pitch: 10, roll: 0, P: 4300};
const CF2 = {...CF1, tx: CF1.tx - 420, D: CF1.D * 1.02, yaw: CF1.yaw + 0.6};

const FASES: Fase[] = [
  {t0: 38.45, t1: 38.78, a: CIN, b: CB0, e: eOut},
  {t0: 38.78, t1: 39.26, a: CB0, b: CB1, e: (x) => x},
  {t0: 39.26, t1: 39.53, a: CB1, b: CA0, e: eViaje, giro: -15, bache: 0.5, alabeo: 2.5},
  {t0: 39.53, t1: 40.47, a: CA0, b: CA1, e: (x) => x},
  {t0: 40.47, t1: 40.8, a: CA1, b: CA2, e: eOut},
  {t0: 40.8, t1: 41.4, a: CA2, b: CA3, e: (x) => x},
  {t0: 41.4, t1: 41.68, a: CA3, b: CN0, e: eViaje, giro: -15, bache: 0.5, alabeo: -3},
  {t0: 41.68, t1: 42.45, a: CN0, b: CN1, e: (x) => x},
  {t0: 42.45, t1: 42.8, a: CN1, b: CN2, e: eInOut, bache: 0.12},
  {t0: 42.8, t1: 44.08, a: CN2, b: CN3, e: (x) => x},
  {t0: 44.08, t1: 44.36, a: CN3, b: CK0, e: eViaje, giro: -15, bache: 0.5, alabeo: 2.5},
  {t0: 44.36, t1: 45.6, a: CK0, b: CK1, e: (x) => x},
  {t0: 45.6, t1: 45.92, a: CK1, b: CK2, e: eInOut},
  {t0: 45.92, t1: 46.26, a: CK2, b: CK3, e: (x) => x},
  {t0: 46.26, t1: 46.95, a: CK3, b: CF1, e: eLargo},
  {t0: 46.95, t1: 47.12, a: CF1, b: CF2, e: (x) => x * x},
];
export const camara = (t: number) => {
  const c = camFases(FASES, t);
  c.ty += sacudon(t, 40.56, 11); // golpe del 100 %
  return c;
};

// ---------- palabras ----------
const WB: W[] = [{s: "haz", t: 38.6, fin: 38.78}, {s: "clic", t: 38.78, fin: 38.9}, {s: "acá", t: 38.9, fin: 39.06}];
const NB: W = {s: "ABAJO", t: 39.06, fin: 39.32};
const WA: W[] = [{s: "y", t: 39.34, fin: 39.56}, {s: "agenda", t: 39.56, fin: 39.79}, {s: "una", t: 39.79, fin: 39.94}];
const NA: W = {s: "ASESORÍA", t: 39.94, fin: 40.47};
// "100 %": palabras.json dice 40,44; en la voz "cien" arranca a 40,56 (silencio 40,50-40,56)
const W100: W = {s: "100%", t: 40.56, fin: 41.0};
const WGR: W = {s: "GRATUITA", t: 41.02, fin: 41.46};
const WN1: W[] = [{s: "en", t: 41.48, fin: 41.62}, {s: "donde", t: 41.62, fin: 41.78}, {s: "te", t: 41.78, fin: 41.92}, {s: "vamos", t: 41.92, fin: 42.08}];
const WN2: W[] = [{s: "a", t: 42.06, fin: 42.12}, {s: "decir", t: 42.12, fin: 42.4}, {s: "si", t: 42.57, fin: 42.8}, {s: "podemos", t: 43.02, fin: 43.3}];
const NN1: W = {s: "TRABAJAR", t: 43.3, fin: 43.66};
const NN2: W = {s: "JUNTOS", t: 43.68, fin: 44.25};
// "y": el json dice 44,23 (cola de "juntos"); en la voz suena pegada a "qué" (44,45)
const WK: W[] = [{s: "y", t: 44.45, fin: 44.58}, {s: "qué", t: 44.58, fin: 44.88}, {s: "es", t: 44.88, fin: 45.03}, {s: "lo", t: 45.03, fin: 45.1},
  {s: "que", t: 45.1, fin: 45.22}, {s: "más", t: 45.22, fin: 45.35}, {s: "te", t: 45.35, fin: 45.42}];
const NK: W = {s: "CONVIENE", t: 45.42, fin: 45.76};
const WF: W[] = [{s: "para", t: 45.76, fin: 45.92}, {s: "tus", t: 45.92, fin: 46.16}];
const NF: W = {s: "CAMPAÑAS.", t: 46.16, fin: 46.86};

const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  const rB = 1 - smooth(39.22, 39.29, t);
  const rA = 1 - smooth(40.41, 40.48, t);
  const rG = t > 40.45 ? 1 - smooth(41.36, 41.43, t) : 0;
  const rN = 1 - smooth(44.2, 44.31, t);
  const rK = 1 - smooth(45.62, 45.69, t);
  const gen = t > 46.2;
  const foco = gen ? 0.92 : 1;
  // el botón se apaga cuando la cámara se va y se prende de nuevo en el plano general; mientras la cámara le pasa por
  // encima (46,3-46,63) no se dibuja: aparece recién cuando sube a su lugar, abajo a la izquierda
  const apaga = (t0: number, t1: number) => smooth(t0, t0 + 0.12, t) * (1 - smooth(t1, t1 + 0.15, t));
  const fil = (o: Obj, k: number) => [dof(c, o, foco), k > 0.01 ? `brightness(${(1 - 0.55 * k).toFixed(3)})` : ""].filter(Boolean).join(" ") || undefined;
  const os = objetos(t);
  const [ob, oa, on, ok] = os;
  const cuerpos: Cuerpo[] = [
    {o: ob, x0: -380, x1: 380, yb: 480, op: clamp01((t - 38.3) / 0.3)},
    {o: oa, x0: -440, x1: 440, yb: 370, op: clamp01((t - 39.3) / 0.3)},
    {o: on, x0: -480, x1: 480, yb: 340, op: clamp01((t - 41.42) / 0.3)},
    {o: ok, x0: -450, x1: 450, yb: 390, op: clamp01((t - 44.12) / 0.3)},
  ];
  // camino por el piso que une las cuatro (plano general)
  const camino: V3[] = [[ob.x, FY, ob.z + 40]];
  for (let k = 1; k < os.length; k++) {
    const m = (os[k - 1].z + os[k].z) / 2;
    camino.push([os[k - 1].x, FY, m], [os[k].x, FY, m], [os[k].x, FY, os[k].z]);
  }
  const caminoOk = gen && camino.every((p) => aCam(c, p)[2] > 150);
  const camP: Pt[] = caminoOk ? camino.map((p) => proy(c, p)) : [];
  const subida = (o: Obj, yb: number) => [proy(c, [o.x, FY, o.z]), proy(c, aMundo(o, [0, yb, 0]))] as Pt[];
  const flF = pulso(t, 46.9, 0.04, 0.25);
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} marcas={[{o: ob, t: 38.5}, {o: oa, t: 39.35}, {o: on, t: 41.45}, {o: ok, t: 44.15}]} />
        <Sombras c={c} items={cuerpos} />
        {caminoOk && <Cable t={t} pts={camP} t0={46.3} dib={[46.32, 0.4]} chispa={[46.62, 0.32]} />}
        {caminoOk && [subida(ob, 480), subida(oa, 370), subida(on, 340), subida(ok, 390)].map((s, k) => (
          <TrazoLuz key={k} pts={s} t0={46.66 + k * 0.07} dur={0.1} w={2} k={0.5} />
        ))}
      </svg>
      <Escenario c={c}>
        <Boton t={t} o={ob} filtro={fil(ob, apaga(39.27, 46.62))} vis={clamp01((aCam(c, [ob.x, ob.y + 300, ob.z])[2] - 900) / 900) * (t > 46 ? smooth(46.63, 46.75, t) : 1)} tIn={38.3} tClic={38.78} tBaja={39.06} flash={flF}
          cur={[{x: 720, y: -140, t: 38.5}, {x: 390, y: 150, t: 38.78}, {x: 560, y: 340, t: 39.22, c: false}]} curT={[38.5, 39.24]} />
        <Capa o={OB} x={-390} y={-290} z={40} w={900} h={260} filtro={dof(c, OB)} op={rB}>
          <Rotulo t={t} ws={WB} n={NB} cursorHasta={39.06} />
        </Capa>
        <Agenda t={t} o={oa} filtro={fil(oa, apaga(41.42, 46.55))} tIn={39.3} tMes={39.4} tDia={39.56} tHora={39.94} tTilde={40.05} tGolpe={40.56} tBorde={41.02}
          flash={Math.max(pulso(t, 40.58, 0.03, 0.25), flF)}
          cur={[{x: 430, y: 600, t: 39.42}, {x: 330, y: 284, t: 39.56}, {x: 760, y: 313, t: 39.94}, {x: 880, y: 600, t: 40.32, c: false}]} curT={[39.42, 40.34]} />
        <Capa o={OA} x={-420} y={-440} z={40} w={900} h={260} filtro={dof(c, OA)} op={rA}>
          <Rotulo t={t} ws={WA} n={NA} cursorHasta={39.94} />
        </Capa>
        <Nodos t={t} o={on} filtro={fil(on, apaga(44.1, 46.6))} tA={41.42} tB={41.6} tCable={43.3} tJunta={43.68}
          pul={[[41.9, -1], [42.14, -1], [42.56, 1], [43.0, -1]]} />
        <Capa o={ON} x={-400} y={-520} z={40} w={900} h={470} filtro={dof(c, ON)} op={rN}>
          <Verbo t={t} ws={WN1} x={0} y={64} size={50} cursorHasta={42.06} />
          <Verbo t={t} ws={WN2} x={0} y={134} size={50} cursorHasta={43.3} />
          <Sust t={t} w={NN1} x={-3} y={278} size={116} wdth={112} />
          <Sust t={t} w={NN2} x={-3} y={400} size={116} wdth={112} />
        </Capa>
        <PanelK t={t} o={ok} filtro={dof(c, ok, foco)} tIn={44.12} tInt={[44.6, 44.88, 45.6]} tDes={45.42} tCurva={46.16} flash={flF} />
        <Capa o={OK} x={-420} y={-470} z={40} w={900} h={260} filtro={dof(c, OK)} op={rK}>
          <Rotulo t={t} ws={WK} n={NK} cursorHasta={45.42} />
        </Capa>
      </Escenario>
      {/* "100 % GRATUITA": gigantes, arriba; el número cae sobre la agenda */}
      {rG > 0 && (
        <div style={{position: "absolute", inset: 0, opacity: rG}}>
          <Sust t={t} w={W100} x={121} y={600} size={262} wdth={112} caida />
          <Sust t={t} w={WGR} x={124} y={760} size={132} wdth={112} />
        </div>
      )}
      {/* "para tus CAMPAÑAS.": arriba, dentro de la zona; queda en el plano general */}
      {t > 45.6 && (
        <>
          <Verbo t={t} ws={WF} x={88} y={330} size={50} cursorHasta={46.16} />
          <Sust t={t} w={NF} x={82} y={468} size={116} wdth={116} />
          <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
            <TrazoLuz pts={[[86, 500], [994, 500]]} t0={46.22} dur={0.34} w={3} k={0.9} />
          </svg>
        </>
      )}
      {/* chispa del clic en "100 %" (golpe) */}
      {pulso(t, 40.58, 0.02, 0.2) > 0.02 && (
        <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
          <circle cx={540} cy={640} r={60 + 400 * eOut((t - 40.56) / 0.4)} fill="none" stroke={C.naranja} strokeWidth={3} opacity={0.6 * (1 - clamp01((t - 40.56) / 0.4))} />
        </svg>
      )}
    </AbsoluteFill>
  );
};

export const E13: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc)} />;
};
