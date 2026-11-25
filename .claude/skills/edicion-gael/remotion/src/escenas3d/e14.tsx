// E14 (03/10/26): "Así que si quieres saber, haz clic acá abajo y nos estamos viendo." Cierre sin negro y sin CTA de
// "comentá". Detrás, el sistema del video en chico (hoja, línea de tiempo, panel) que se va encendiendo; adelante, el
// mismo botón con flecha hacia abajo de E13 (e13_obj.tsx). El cursor lo aprieta y una chispa baja por la flecha hasta
// el borde de abajo de la zona. En "nos estamos viendo" la cámara se aleja lento y todo queda encendido.
// Tiempo: segundos de la voz (47,1 a 50,2).
import React from "react";
import {AbsoluteFill} from "remotion";
import {clamp01, eOut, eViaje, smooth} from "../sis";
import {
  Cable, Cam, Capa, Cuerpo, Escena3D, Escenario, FY, Fase, Obj, Piso, PropsEscena, Rotulo, Sombras, Sust, TrazoLuz, Verbo, W, aCam, aMundo,
  camA, camFases, dof, eLargo, movDe, proy, pulso, useTiempo,
} from "../kit3d";
import {Pt} from "../comp";
import {Boton, Halo, HojaMini, LineaMini, PanelK} from "./e13_obj";

const OB: Obj = {x: 0, y: 0, z: 0, ry: 10};
const OH: Obj = {x: -560, y: -380, z: -1600, ry: 16};
const OL: Obj = {x: 40, y: -470, z: -1900, ry: 0};
const OP: Obj = {x: 640, y: -380, z: -1600, ry: -16};
const objetos = (): Obj[] => [OB, OH, OL, OP];

// el sistema, de cerca: la cámara lo recorre de izquierda a derecha mientras se enciende
const CS0: Cam = {tx: 40, ty: -470, tz: -1700, D: 2350, yaw: 9, pitch: 5, roll: 0, P: 1500};
const CS1: Cam = {...CS0, D: 2220, yaw: -5, roll: 0.4};
// entra "der": el contenido va a la derecha (la cámara viene desde la derecha)
const CIN: Cam = {...CS0, tx: CS0.tx + 420, yaw: CS0.yaw + 3};
const CB0 = camA(OB, 1500, 6, 6, 0, -10), CB1 = camA(OB, 1455, 8, 6.6, 0, -10);
// se aleja: botón adelante y abajo, el sistema encendido detrás; deriva hasta el último cuadro
const CG1: Cam = {tx: 120, ty: -300, tz: -900, D: 9000, yaw: -4, pitch: 4, roll: 0, P: 4300};
const CG2: Cam = {...CG1, D: CG1.D * 1.035, yaw: CG1.yaw + 0.9};

const FASES: Fase[] = [
  {t0: 47.05, t1: 47.4, a: CIN, b: CS0, e: eOut},
  {t0: 47.4, t1: 48.2, a: CS0, b: CS1, e: (x) => x},
  {t0: 48.2, t1: 48.48, a: CS1, b: CB0, e: eViaje, giro: -6, bache: 0.35, alabeo: 2.5},
  {t0: 48.48, t1: 49.12, a: CB0, b: CB1, e: (x) => x},
  {t0: 49.12, t1: 50.02, a: CB1, b: CG1, e: eLargo},
  {t0: 50.02, t1: 50.25, a: CG1, b: CG2, e: (x) => x},
];
export const camara = (t: number) => camFases(FASES, t);

// ---------- palabras ----------
const WS: W[] = [{s: "Así", t: 47.18, fin: 47.36}, {s: "que", t: 47.36, fin: 47.5}, {s: "si", t: 47.5, fin: 47.6}, {s: "quieres", t: 47.6, fin: 47.82}];
const NS: W = {s: "SABER,", t: 47.82, fin: 48.17};
// "haz": el json dice 48,42; en la voz arranca a 48,36
const WB: W[] = [{s: "haz", t: 48.38, fin: 48.52}, {s: "clic", t: 48.52, fin: 48.62}, {s: "acá", t: 48.62, fin: 48.82}];
const NB: W = {s: "ABAJO", t: 48.82, fin: 49.12};
const WV: W[] = [{s: "y", t: 49.18, fin: 49.44}, {s: "nos", t: 49.44, fin: 49.58}, {s: "estamos", t: 49.58, fin: 49.82}];
const NV: W = {s: "VIENDO.", t: 49.82, fin: 50.05};

const T_LUZ = [47.36, 47.6, 47.82]; // hoja, línea, panel
const T_TODO = 49.9;

const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  const rS = 1 - smooth(48.2, 48.27, t);
  const rB = 1 - smooth(49.05, 49.11, t);
  const todo = smooth(T_TODO - 0.05, T_TODO + 0.35, t);
  // mientras se lee el rótulo del botón, el sistema de atrás baja (la hoja blanca no queda detrás de las letras)
  const enfoque = smooth(48.22, 48.42, t) * (1 - smooth(49.2, 49.6, t));
  const luz = (k: number) => Math.max(smooth(T_LUZ[k] - 0.02, T_LUZ[k] + 0.12, t) * 0.8 * (1 - 0.85 * enfoque), todo);
  const fl = (k: number) => Math.max(pulso(t, T_LUZ[k], 0.03, 0.25), pulso(t, T_TODO + 0.02 + k * 0.05, 0.03, 0.3));
  const fil = (o: Obj, l: number) => [dof(c, o, t > 49.3 ? 0.92 : 1), `brightness(${((0.3 + 0.7 * l) * (1 - 0.7 * enfoque)).toFixed(3)})`].join(" ");
  const cuerpos: Cuerpo[] = [
    {o: OB, x0: -380, x1: 380, yb: 480, op: clamp01((t - 48.0) / 0.3)},
    {o: OH, x0: -190, x1: 190, yb: 250, op: 1},
    {o: OL, x0: -320, x1: 320, yb: 165, op: 1},
    {o: OP, x0: -450, x1: 450, yb: 390, op: 1},
  ];
  // cables por el piso del botón a cada pieza del sistema (se encienden en "viendo")
  const rama = (o: Obj): Pt[] | null => {
    const m = (OB.z + o.z) / 2;
    const ps: [number, number, number][] = [[OB.x, FY, OB.z - 60], [OB.x, FY, m], [o.x, FY, m], [o.x, FY, o.z]];
    return ps.every((p) => aCam(c, p)[2] > 150) ? ps.map((p) => proy(c, p)) : null;
  };
  const ramas = t > 49.3 ? [OH, OL, OP].map(rama) : [];
  const subida = (o: Obj, yb: number) => [proy(c, [o.x, FY, o.z]), proy(c, aMundo(o, [0, yb, 0]))] as Pt[];
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} marcas={[{o: OH, t: 47.1}, {o: OL, t: 47.1}, {o: OP, t: 47.1}, {o: OB, t: 48.3}]} />
        <Sombras c={c} items={cuerpos} />
        {ramas.map((r, k) => (r ? <Cable key={k} t={t} pts={r} t0={49.32} dib={[49.34 + k * 0.05, 0.4]} chispa={[49.62 + k * 0.04, 0.3]} /> : null))}
        {t > 49.3 && ([[OH, 250], [OL, 165], [OP, 390]] as [Obj, number][]).map(([o, yb], k) => (
          aCam(c, [o.x, FY, o.z])[2] > 150 ? <TrazoLuz key={k} pts={subida(o, yb)} t0={49.9 + k * 0.05} dur={0.1} w={2} k={0.5} /> : null
        ))}
      </svg>
      <Escenario c={c}>
        <Halo o={OH} x={-330} y={-380} w={660} h={760} k={luz(0)} />
        <Halo o={OL} x={-480} y={-330} w={960} h={660} k={luz(1)} />
        <Halo o={OP} x={-620} y={-380} w={1240} h={940} k={luz(2)} />
        <Halo o={OB} x={-520} y={-10} w={1040} h={600} k={0.6 * todo} />
        <HojaMini t={t} o={OH} filtro={fil(OH, luz(0))} tIn={46.95} luz={luz(0)} flash={fl(0)} />
        <LineaMini t={t} o={OL} filtro={fil(OL, luz(1))} tIn={47.02} luz={luz(1)} flash={fl(1)} />
        <PanelK t={t} o={OP} filtro={fil(OP, luz(2))} tIn={47.08} tInt={[47.62, 47.7, 47.78]} tDes={47.82} tCurva={47.86} flash={fl(2)} fig="fig. 03" />
        <Boton t={t} o={OB} filtro={dof(c, OB, t > 49.3 ? 0.92 : 1)} tIn={48.0} tClic={48.52} tBaja={48.82} flash={pulso(t, T_TODO, 0.03, 0.3)} fig="fig. 04"
          cur={[{x: 720, y: -120, t: 48.3}, {x: 390, y: 150, t: 48.52}, {x: 580, y: 330, t: 49.0, c: false}]} curT={[48.3, 49.02]} />
        <Capa o={OB} x={-390} y={-290} z={40} w={900} h={260} filtro={dof(c, OB)} op={rB}>
          <Rotulo t={t} ws={WB} n={NB} cursorHasta={48.82} />
        </Capa>
      </Escenario>
      {rS > 0 && (
        <div style={{position: "absolute", inset: 0, opacity: rS}}>
          <Verbo t={t} ws={WS} x={88} y={330} size={50} cursorHasta={47.82} />
          <Sust t={t} w={NS} x={82} y={470} size={130} wdth={116} />
        </div>
      )}
      {t > 49.05 && (
        <>
          <Verbo t={t} ws={WV} x={88} y={330} size={50} cursorHasta={49.82} />
          <Sust t={t} w={NV} x={92} y={480} size={150} wdth={112} caida />
          <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
            <TrazoLuz pts={[[90, 512], [990, 512]]} t0={49.88} dur={0.3} w={3} k={0.9} />
          </svg>
        </>
      )}
    </AbsoluteFill>
  );
};

export const E14: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, () => objetos(), tc)} />;
};
