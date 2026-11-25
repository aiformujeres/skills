// E5 (03/10/26): "hacer tus guiones, editar tus videos, configurar tus campañas e implementar una estrategia".
// Objetos reales del trabajo de Persona en planos 3D (CSS 3D) sobre un piso de grilla en perspectiva; la cámara viaja
// de un objeto al siguiente y al final se aleja y muestra el sistema entero. Es el EJEMPLO del kit (src/kit3d.tsx).
// Tiempo: t en segundos de la voz (useTiempo). Escena del video entero: indice.ts (de 9,967 a 14,6 s).
import React from "react";
import {AbsoluteFill} from "remotion";
import {Chispa, Cursor, Pt, TrazoLuz, bez, dPoli, enPoli} from "../comp";
import {C, clamp01, eInOut, eOut, eViaje, lerp, smooth} from "../sis";
import {
  BORDE, Cable, Capa, Cuerpo, Destello, Escena3D, Escenario, FY, Fase, LINEA, Num, Obj, PANEL, PAPEL, Piso, PropsEscena, Rotulo, Sombras, Sust,
  Svg, TINTA, TINTA2, V3, Verbo, W, aCam, aMundo, bisagra, camA, camFases, dof, eLargo, entra, movDe, proy, pulso, res, rnd, sacudon, useTiempo,
} from "../kit3d";

// objetos en el mundo (centro del grupo y giro propio)
// escalera hacia el fondo: cada objeto más atrás y más alto (en el plano final suben por la pantalla hacia ESTRATEGIA)
const OG: Obj = {x: -60, y: 0, z: 0, ry: 14};
const OV: Obj = {x: 700, y: -160, z: -1250, ry: -14};
const OK: Obj = {x: -60, y: -320, z: -2500, ry: 12};

const CIN = camA(OG, 2300, -16, 16, -4, 60);
// visitas: el giro de la cámara se suma al del plano (≈20° en total: se lee el 3D sin perder el texto)
const CG0 = camA(OG, 1500, 5, 6, 0, -25), CG1 = camA(OG, 1450, 7, 6.6, 0, -25);
// video y campaña más abajo (llenan la parte de abajo de la zona segura y el rótulo se aleja del borde de arriba)
const CV0 = camA(OV, 1500, -5, 6, 0, -65), CV1 = camA(OV, 1452, -7, 6.5, 0, -65);
const CK0 = camA(OK, 1500, 5, 6, 0.6, -35), CK1 = camA(OK, 1448, 7, 6.6, 0.2, -35);
// plano final: mientras la cámara se aleja, video y campaña se acercan al guion y arman un triángulo dentro de la
// zona segura (guion abajo a la izquierda, video a la derecha, campaña arriba, debajo de ESTRATEGIA)
const OVf: Obj = {x: 830, y: 49, z: -741, ry: -14};
const OKf: Obj = {x: 127, y: -88, z: -1266, ry: 12};
const ens = (t: number) => eInOut((t - 13.5) / 0.6); // primero se aleja la cámara, después se acercan
const posO = (a: Obj, b: Obj, t: number): Obj => {
  const k = ens(t);
  return {x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), z: lerp(a.z, b.z, k), ry: a.ry};
};
const objetos = (t: number): [Obj, Obj, Obj] => [OG, posO(OV, OVf, t), posO(OK, OKf, t)];
const CF1 = {tx: 354, ty: 145, tz: -1212, D: 8820, yaw: -5.6, pitch: 26.3, roll: 0, P: 4418};
const CF2 = {...CF1, D: CF1.D * 1.03, yaw: CF1.yaw + 0.8}; // deriva lenta al final (nada quieto)


export const VIAJES = [
  {t0: 9.95, t1: 10.24, nombre: "llegada al guion"},
  {t0: 10.95, t1: 11.22, nombre: "guion a video"},
  {t0: 12.04, t1: 12.31, nombre: "video a campaña"},
  {t0: 13.36, t1: 14.3, nombre: "se aleja: el sistema se arma"},
];
const FASES: Fase[] = [
  {t0: 9.95, t1: 10.24, a: CIN, b: CG0, e: eOut},
  {t0: 10.24, t1: 10.95, a: CG0, b: CG1, e: (x) => x},
  // la hoja sale de costado y lejos (antes pasaba pegada a la cámara y dejaba un manchón blanco)
  {t0: 10.95, t1: 11.22, a: CG1, b: CV0, e: eViaje, giro: -15, bache: 0.7, alabeo: 2.5},
  {t0: 11.22, t1: 12.04, a: CV0, b: CV1, e: (x) => x},
  {t0: 12.04, t1: 12.31, a: CV1, b: CK0, e: eViaje, giro: -15, bache: 0.2, alabeo: -3},
  {t0: 12.31, t1: 13.36, a: CK0, b: CK1, e: (x) => x},
  {t0: 13.36, t1: 14.3, a: CK1, b: CF1, e: eLargo},
  {t0: 14.3, t1: 14.62, a: CF1, b: CF2, e: (x) => x},
];

export const camara = (t: number) => {
  const c = camFases(FASES, t);
  c.ty += sacudon(t, 14.1); // golpe de ESTRATEGIA
  return c;
};

// ---------- palabras (verbo en mono tecleado y sustantivo grande: Verbo, Sust y Rotulo del kit) ----------
const WG: W[] = [{s: "hacer", t: 10.07, fin: 10.39}, {s: "tus", t: 10.39, fin: 10.57}];
const NG: W = {s: "GUIONES,", t: 10.57, fin: 10.97};
const WV: W[] = [{s: "editar", t: 11.19, fin: 11.51}, {s: "tus", t: 11.51, fin: 11.69}];
const NV: W = {s: "VIDEOS,", t: 11.69, fin: 12.04};
const WK: W[] = [{s: "configurar", t: 12.3, fin: 12.72}, {s: "tus", t: 12.72, fin: 12.86}];
const NK: W = {s: "CAMPAÑAS", t: 12.86, fin: 13.4};
// "e" está mal en palabras.json (12,94): en la voz suena pegada a "implementar" (13,48)
const WF: W[] = [{s: "e", t: 13.47, fin: 13.5}, {s: "implementar", t: 13.5, fin: 14.0}, {s: "una", t: 14.0, fin: 14.1}];
const NF: W = {s: "ESTRATEGIA", t: 14.1, fin: 14.52};

// =====================================================================================
// GUION: hoja que se escribe sola
// =====================================================================================
type Ren = {y: number; x0: number; x1: number; h: number; t0: number; dur: number; neg?: boolean; num?: string; col?: string};
const REN: Ren[] = (() => {
  const r: Ren[] = [];
  let t = 10.05, y = 118, esc = 1;
  const add = (x0: number, x1: number, tipo: "enc" | "acc" | "per" | "dia" | "par", dur: number, pausa: number) => {
    const h = tipo === "enc" || tipo === "per" ? 11 : tipo === "par" ? 7 : 8;
    r.push({y, x0, x1, h, t0: t, dur, neg: tipo === "enc" || tipo === "per", num: tipo === "enc" ? String(esc++) : undefined,
      col: tipo === "par" ? "#8C8C94" : tipo === "enc" || tipo === "per" ? TINTA : TINTA2});
    t += dur + pausa;
  };
  const bloque = (k: number) => {
    add(84, 300 + rnd(k) * 60, "enc", 0.1, 0.03); y += 42;
    add(84, 470, "acc", 0.11, 0.015); y += 22;
    add(84, 440 + rnd(k + 1) * 30, "acc", 0.11, 0.015); y += 22;
    add(84, 230 + rnd(k + 2) * 120, "acc", 0.07, 0.04); y += 44;
    add(226, 316, "per", 0.04, 0.02); y += 22;
    add(206, 290, "par", 0.04, 0.02); y += 22;
    add(150, 400, "dia", 0.09, 0.012); y += 22;
    add(150, 360 + rnd(k + 3) * 30, "dia", 0.09, 0.012); y += 22;
    add(150, 250, "dia", 0.05, 0.05); y += 52;
  };
  bloque(1); bloque(2);
  // tercera escena: más lenta (se sigue escribiendo de fondo hasta el final)
  const r0 = r.length;
  bloque(3);
  for (let j = r0; j < r.length; j++) { r[j].t0 = 11.3 + (j - r0) * 0.28; r[j].dur *= 2.4; }
  return r.filter((q) => q.y < 680);
})();
// palabras de cada renglón (anchos de 2 a 9 caracteres de 8 px)
const PALS = REN.map((q, i) => {
  const ws: [number, number][] = [];
  let x = q.x0, k = 0;
  while (x < q.x1 - 10) {
    const w = Math.min(q.x1 - x, 16 + Math.floor(rnd(i * 31 + k) * 7) * 8);
    ws.push([x, x + w]); x += w + 8; k++;
  }
  return ws;
});
export const RENGLONES = REN.map((q) => ({t: q.t0, dur: q.dur}));

const Hoja: React.FC<{t: number}> = ({t}) => {
  const W = 540, H = 700;
  let cx = 84, cy = 118, escribiendo = false;
  const filas = REN.map((q, i) => {
    const u = (t - q.t0) / q.dur;
    if (u <= 0) return null;
    const nC = Math.round((q.x1 - q.x0) / 8);
    const xr = q.x0 + Math.min(nC, Math.floor(clamp01(u) * nC)) * 8;
    cx = xr; cy = q.y; escribiendo = u < 1;
    const resalta = q.num === "1" ? clamp01((t - 10.6) / 0.22) : 0;
    return (
      <g key={i}>
        {resalta > 0 && <rect x={q.x0 - 6} y={q.y - q.h - 5} width={(q.x1 - q.x0 + 12) * eInOut(resalta)} height={q.h + 10} fill={C.naranja} opacity={0.3} />}
        {PALS[i].map(([a, b], j) => (a < xr ? <rect key={j} x={a} y={q.y - q.h} width={Math.min(b, xr) - a} height={q.h} rx={1} fill={q.col} /> : null))}
        {q.num && (
          <>
            <Num x={44} y={q.y} s={q.num} size={16} w={700} al="middle" color={t < q.t0 + q.dur + 0.5 ? C.naranja : TINTA} />
            <Num x={500} y={q.y} s={q.num} size={16} w={700} al="middle" color={TINTA} />
          </>
        )}
      </g>
    );
  });
  const parpadeo = escribiendo || Math.floor(t * 5) % 2 === 0;
  return (
    <div style={{position: "absolute", inset: 0, background: `linear-gradient(100deg, #EFEBE4 0%, ${PAPEL} 55%, #C9C4BC 100%)`,
      clipPath: "polygon(0 0, 91% 0, 100% 6.6%, 100% 100%, 0 100%)"}}>
      <Svg w={W} h={H}>
        <path d={`M${W * 0.91} 0V${H * 0.066}H${W}Z`} fill="#BDB7AE" />
        <Num x={476} y={70} s="1." size={14} color={TINTA2} al="end" />
        <path d={`M44 ${H - 46}H${W - 44}`} stroke="#CFC9C0" strokeWidth={1} />
        <Num x={W / 2} y={H - 26} s="· 1 ·" size={12} color="#9C988F" al="middle" />
        {filas}
        <rect x={cx + 2} y={cy - 13} width={8} height={15} fill={C.naranja} opacity={parpadeo && t < 13.4 ? 1 : 0} />
      </Svg>
    </div>
  );
};

const Guion: React.FC<{t: number; o: Obj; filtro?: string; rot: number}> = ({t, o, filtro, rot}) => {
  // la hoja se levanta desde el piso (giro sobre su borde de abajo) con rebote; las de atrás se abren en abanico
  const sube = entra(t, 9.89, 0.42);
  const ang = 82 * (1 - sube);
  const levanta = bisagra(700, ang);
  const ab = entra(t, 10.08, 0.45);
  const flash = pulso(t, 13.9, 0.04, 0.22);
  return (
    <>
      <Capa o={o} x={-270 - 36 * ab} y={-220 - 26 * ab} z={-44} w={540} h={700} extra={levanta} filtro={filtro} op={clamp01(sube * 3)}>
        <div style={{position: "absolute", inset: 0, background: "#7A7670", transform: `rotate(${-5 * ab}deg)`}} />
      </Capa>
      <Capa o={o} x={-270 - 18 * ab} y={-220 - 13 * ab} z={-22} w={540} h={700} extra={levanta} filtro={filtro} op={clamp01(sube * 3)}>
        <div style={{position: "absolute", inset: 0, background: "#B3AEA6", transform: `rotate(${-2.5 * ab}deg)`}} />
      </Capa>
      <Capa o={o} x={-270} y={-220} w={540} h={700} extra={levanta} filtro={filtro} op={clamp01(sube * 3)}>
        <Hoja t={t} />
        <Destello op={flash} />
      </Capa>
      <Capa o={o} x={-390} y={-470} z={40} w={900} h={260} filtro={filtro} op={rot}>
        <Rotulo t={t} ws={WG} n={NG} cursorHasta={10.57} />
      </Capa>
      <Capa o={o} x={-270} y={496} w={300} h={30} filtro={filtro} op={clamp01(sube * 2)}>
        <Svg w={300} h={30}><Num x={0} y={18} s="fig. 01" size={16} /></Svg>
      </Capa>
    </>
  );
};

// =====================================================================================
// VIDEO: línea de tiempo de un editor
// =====================================================================================
const VW = 900, VH = 540, TX = 92; // pistas desde x 92 hasta 880 (788 px)
const PISTA = {v2: [80, 140], v1: [150, 262], a1: [274, 350], a2: [360, 404]};
type Clip = {x: number; w: number; m: number};
const V1: Clip[] = [{x: 0, w: 168, m: 0}, {x: 172, w: 204, m: 1}, {x: 380, w: 124, m: 2}, {x: 508, w: 190, m: 3}, {x: 702, w: 120, m: 1}];
const CORTE = 292; // x de pista donde corta la navaja (dentro del clip 2)
const T_CORTE = 11.72;
const HUECO = 376 - CORTE + 4; // lo que se borra + separación
const V2: Clip[] = [{x: 110, w: 150, m: 0}, {x: 520, w: 176, m: 1}];
const ONDA = Array.from({length: 200}, (_, k) => {
  const x = k * 4;
  return 0.18 + 0.82 * Math.abs(Math.sin(x * 0.045) * Math.sin(x * 0.011 + 1.3)) * (0.55 + 0.45 * rnd(k));
});
const Miniatura: React.FC<{m: number; x: number; y: number; w: number; h: number; id: string}> = ({m, x, y, w, h, id}) => {
  const fw = 58;
  const frames = Array.from({length: Math.ceil(w / fw)}, (_, k) => k);
  return (
    <g>
      <clipPath id={id}><rect x={x} y={y} width={w} height={h} rx={5} /></clipPath>
      <g clipPath={`url(#${id})`}>
        <rect x={x} y={y} width={w} height={h} fill="#262935" />
        {frames.map((k) => {
          const fx = x + k * fw, cy = y + h * 0.55, j = rnd(k * 7 + m * 13);
          return (
            <g key={k}>
              <rect x={fx + 1} y={y + 18} width={fw - 2} height={h - 20} fill={m === 1 ? "#30333F" : "#2B2E3A"} />
              {m === 0 && <><circle cx={fx + 29 + j * 6} cy={cy - 8} r={10} fill="#8D90A0" /><path d={`M${fx + 10 + j * 6} ${y + h}Q${fx + 29 + j * 6} ${cy - 2} ${fx + 48 + j * 6} ${y + h}Z`} fill="#6A6D7C" /></>}
              {m === 1 && <><path d={`M${fx + 1} ${cy + 10}L${fx + 20} ${cy - 6}L${fx + 34} ${cy + 4}L${fx + 57} ${cy - 10}V${y + h}H${fx + 1}Z`} fill="#4A4D5C" /><circle cx={fx + 42} cy={y + 32} r={5} fill="#C3C5D0" /></>}
              {m === 2 && <><rect x={fx + 12} y={y + 30} width={34} height={22} rx={2} fill="#9A9DAC" /><path d={`M${fx + 8} ${y + h - 6}H${fx + 50}`} stroke="#6F7282" strokeWidth={3} /></>}
              {m === 3 && <><circle cx={fx + 18} cy={cy - 6} r={9} fill="#9EA1B0" /><rect x={fx + 32} y={y + 28} width={18} height={40} rx={9} fill="#565968" /></>}
            </g>
          );
        })}
        <rect x={x} y={y} width={w} height={16} fill="#3A3D4C" />
        <rect x={x + 8} y={y + 6} width={Math.min(w - 16, 46 + m * 10)} height={4} rx={2} fill="#9A9DAD" />
      </g>
    </g>
  );
};

const Video: React.FC<{t: number; o: Obj; filtro?: string; rot: number}> = ({t, o, filtro, rot}) => {
  const ent = entra(t, 10.98, 0.42);
  if (ent <= 0) return null;
  const extra = bisagra(VH, -28 * (1 - ent));
  const borde = eOut((t - 10.98) / 0.3);
  const regla = eOut((t - 11.04) / 0.35);
  const ph = TX + 24 + (t - 11.15) * 205; // cabezal
  const verPh = t > 11.15;
  const rip = res((t - 11.95) / 0.32) * HUECO; // los clips que siguen se corren a tapar el hueco
  const flash = pulso(t, 14.0, 0.04, 0.22);
  // clips: entran de a uno desde la derecha con rebote
  const clipX = (k: number, base: number) => base + 300 * (1 - entra(t, 11.12 + k * 0.045, 0.36));
  const clipOp = (k: number) => clamp01((t - (11.12 + k * 0.045)) / 0.08);
  const v1 = V1.map((c, k) => {
    let x = c.x, w = c.w;
    if (k === 1 && t >= T_CORTE) w = CORTE - c.x;
    if (k >= 2) x -= t >= T_CORTE ? rip : 0;
    return {x: clipX(k, x), w, m: c.m, op: clipOp(k), k};
  });
  const tc = Math.max(0, (ph - TX) / 205);
  const ff = (n: number) => (Math.floor(n) < 10 ? "0" : "") + String(Math.floor(n));
  const corteK = pulso(t, T_CORTE, 0.03, 0.18);
  // navaja: entra, corta, se va
  const nv = eInOut((t - 11.48) / 0.22), sal = eInOut((t - 11.84) / 0.2);
  const nx = lerp(TX + 560, TX + CORTE, nv) + sal * 220, ny = lerp(40, (PISTA.v1[0] + PISTA.v1[1]) / 2, nv) - sal * 160;
  const nOp = clamp01((t - 11.46) / 0.06) * (1 - clamp01((t - 11.9) / 0.12));
  const aprieta = t > T_CORTE - 0.03 && t < T_CORTE + 0.08 ? 0.86 : 1;
  // pedazo borrado: se levanta en z y se va
  const lev = clamp01((t - (T_CORTE + 0.04)) / 0.24);
  return (
    <>
      <Capa o={o} x={-450} y={-200} w={VW} h={VH} extra={extra} filtro={filtro} op={clamp01(ent * 2.5)}>
        <div style={{position: "absolute", inset: 0, background: PANEL, borderRadius: 12, opacity: borde}} />
        <Svg w={VW} h={VH}>
          <rect x={1} y={1} width={VW - 2} height={VH - 2} rx={12} fill="none" stroke={BORDE} strokeWidth={1.5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - borde} />
          {flash > 0.01 && <rect x={-2} y={-2} width={VW + 4} height={VH + 4} rx={13} fill="none" stroke={C.naranja} strokeWidth={3} opacity={flash} />}
          <g opacity={borde}>
            {[0, 1, 2].map((k) => <circle key={k} cx={22 + k * 18} cy={18} r={5} fill={k === 0 ? "#4A4D5C" : "#2E3140"} />)}
            <Num x={VW - 20} y={23} s={`00:00:${ff(tc)}:${ff((tc % 1) * 30)}`} size={15} color={C.grisClaro} al="end" w={500} />
            <path d={`M0 34H${VW}M${TX - 8} 34V${VH - 40}`} stroke={LINEA} strokeWidth={1.2} />
            {/* cabeceras de pista: íconos, sin letras */}
            {[PISTA.v2, PISTA.v1, PISTA.a1, PISTA.a2].map(([a, b], k) => (
              <g key={k}>
                <rect x={14} y={a + 4} width={TX - 30} height={b - a - 8} rx={4} fill="#1A1C26" stroke={LINEA} />
                {k < 2 ? <rect x={24} y={(a + b) / 2 - 5} width={14} height={10} rx={2} fill="none" stroke="#6F7282" strokeWidth={1.4} />
                  : <path d={`M24 ${(a + b) / 2 - 4}h5l6-5v18l-6-5h-5z`} fill="#6F7282" />}
                <circle cx={TX - 26} cy={(a + b) / 2} r={3} fill={k === 1 ? C.naranja : "#4A4D5C"} />
                <path d={`M${TX - 8} ${b + 5}H${VW - 12}`} stroke={LINEA} strokeWidth={1} />
              </g>
            ))}
            <path d={`M${TX} ${VH - 30}H${VW - 20}`} stroke={LINEA} strokeWidth={6} strokeLinecap="round" />
            <path d={`M${TX + 40} ${VH - 30}H${TX + 380}`} stroke="#3A3D4C" strokeWidth={6} strokeLinecap="round" />
          </g>
          {/* regla de tiempo */}
          {Array.from({length: 27}, (_, k) => {
            if (k / 26 > regla) return null;
            const x = TX + k * 30, may = k % 5 === 0;
            return (
              <g key={k}>
                <path d={`M${x} 62v${may ? -12 : -6}`} stroke={C.gris} strokeWidth={1.2} />
                {may && <Num x={x + 4} y={52} s={String(k / 5)} size={12} />}
              </g>
            );
          })}
          {/* música */}
          <g opacity={clamp01((t - 11.3) / 0.2)}>
            {ONDA.slice(0, 196).map((a, k) => {
              const h = 3 + 9 * a * (0.6 + 0.4 * Math.sin(k * 0.3));
              const cyy = (PISTA.a2[0] + PISTA.a2[1]) / 2;
              return <rect key={k} x={TX + k * 4} y={cyy - h} width={2} height={h * 2} fill="#4D5060" />;
            })}
          </g>
        </Svg>
      </Capa>

      {/* clips y onda (5 px delante del panel) */}
      <Capa o={o} x={-450} y={-200} z={6} w={VW} h={VH} extra={extra} filtro={filtro} op={clamp01(ent * 2.5)}>
        <Svg w={VW} h={VH}>
          {V2.map((c, k) => (
            <g key={k} opacity={clipOp(k + 5)}>
              <rect x={TX + clipX(k + 5, c.x)} y={PISTA.v2[0]} width={c.w} height={PISTA.v2[1] - PISTA.v2[0]} rx={5} fill="#22252F"
                stroke={k === 1 && t > 11.45 ? C.naranja : "#454858"} strokeWidth={k === 1 && t > 11.45 ? 2 : 1.2} />
              {Array.from({length: Math.floor(c.w / 12)}, (_, j) => (
                <path key={j} d={`M${TX + clipX(k + 5, c.x) + j * 12 + 4} ${PISTA.v2[1] - 6}l14 -${PISTA.v2[1] - PISTA.v2[0] - 26}`} stroke="#3A3D4C" strokeWidth={2} />
              ))}
              <rect x={TX + clipX(k + 5, c.x) + 8} y={PISTA.v2[0] + 7} width={50 + k * 20} height={4} rx={2} fill="#8A8D9C" />
            </g>
          ))}
          {v1.map((c) => (
            <g key={c.k} opacity={c.op}>
              <Miniatura m={c.m} x={TX + c.x} y={PISTA.v1[0]} w={c.w} h={PISTA.v1[1] - PISTA.v1[0]} id={`mi${c.k}`} />
              {/* onda de audio enlazada al clip */}
              {Array.from({length: Math.floor(c.w / 4)}, (_, j) => {
                const a = ONDA[(Math.floor((V1[c.k].x) / 4) + j) % 200];
                const cyy = (PISTA.a1[0] + PISTA.a1[1]) / 2;
                const crece = eOut((t - 11.22 - c.k * 0.04) / 0.3);
                const h = (2 + 30 * a) * crece;
                const xx = TX + c.x + j * 4 + 2;
                return <rect key={j} x={xx} y={cyy - h} width={2.2} height={h * 2} fill={xx < ph ? "#D9DAE2" : "#7E8192"} />;
              })}
            </g>
          ))}
        </Svg>
      </Capa>

      {/* pedazo cortado que se levanta y se va */}
      {t >= T_CORTE && lev < 1 && (
        <Capa o={o} x={-450 + TX + CORTE} y={-200 + PISTA.v1[0]} z={6 + 170 * eOut(lev)} w={376 - CORTE} h={PISTA.a1[1] - PISTA.v1[0]} filtro={filtro}
          extra={`translateY(${-40 * eOut(lev)}px) rotateZ(${-6 * eOut(lev)}deg)`} op={1 - eInOut(lev)}>
          <Svg w={376 - CORTE} h={PISTA.a1[1] - PISTA.v1[0]}>
            <g transform={`translate(${-TX - CORTE} ${-PISTA.v1[0]})`}>
              <Miniatura m={1} x={TX + CORTE} y={PISTA.v1[0]} w={376 - CORTE} h={PISTA.v1[1] - PISTA.v1[0]} id="mic" />
              <rect x={TX + CORTE} y={PISTA.v1[0]} width={376 - CORTE} height={PISTA.v1[1] - PISTA.v1[0]} rx={5} fill="none" stroke={C.naranja} strokeWidth={2} />
            </g>
          </Svg>
        </Capa>
      )}

      {/* cabezal, corte con chispa, navaja */}
      <Capa o={o} x={-450} y={-200} z={14} w={VW} h={VH} extra={extra} filtro={filtro} op={clamp01(ent * 2.5)}>
        <Svg w={VW} h={VH}>
          {verPh && (
            <g opacity={clamp01((t - 11.15) / 0.1)}>
              <path d={`M${ph} 62V${PISTA.a2[1] + 6}`} stroke={C.naranja} strokeWidth={2} />
              <path d={`M${ph - 9} 40h18v12l-9 10l-9-10z`} fill={C.naranja} style={{filter: `drop-shadow(0 0 6px rgba(248,96,21,0.8))`}} />
            </g>
          )}
          {corteK > 0.01 && (
            <>
              <path d={`M${TX + CORTE} ${PISTA.v1[0] - 14}V${PISTA.a1[1] + 6}`} stroke="#FFD2B5" strokeWidth={2.5} opacity={corteK} />
              <Chispa x={TX + CORTE} y={(PISTA.v1[0] + PISTA.v1[1]) / 2} k={1.15} op={corteK} />
              {Array.from({length: 9}, (_, j) => {
                const u = (t - T_CORTE) / 0.32;
                if (u <= 0 || u >= 1) return null;
                const a = (j / 9) * Math.PI * 2 + 0.4, v = 60 + 70 * rnd(j);
                return <circle key={j} cx={TX + CORTE + Math.cos(a) * v * u} cy={(PISTA.v1[0] + PISTA.v1[1]) / 2 + Math.sin(a) * v * u + 60 * u * u} r={2.4 * (1 - u)} fill="#FFB27F" />;
              })}
            </>
          )}
          {nOp > 0 && t < T_CORTE && nv > 0.6 && (
            <path d={`M${nx} ${PISTA.v2[0] - 6}V${PISTA.a1[1] + 6}`} stroke={C.blanco} strokeWidth={1.5} strokeDasharray="5 4" opacity={nOp * (nv - 0.6) * 2.5 * 0.8} />
          )}
          {nOp > 0 && (
            <g transform={`translate(${nx} ${ny}) scale(${1.25 * aprieta}) rotate(-35) translate(0 -26)`} opacity={nOp}>
              <path d="M-16 -12h32v9a3 3 0 0 0 0 6v9h-32v-9a3 3 0 0 0 0-6z" fill={C.blanco} stroke={PANEL} strokeWidth={1.5} />
              <rect x={-9} y={-2.5} width={18} height={5} rx={2.5} fill={PANEL} />
              <path d="M-16 12h32" stroke="#9A9DAD" strokeWidth={2} />
              <path d="M0 14v12" stroke={C.blanco} strokeWidth={2} />
            </g>
          )}
        </Svg>
      </Capa>

      <Capa o={o} x={-390} y={-470} z={40} w={900} h={260} filtro={filtro} op={rot}>
        <Rotulo t={t} ws={WV} n={NV} cursorHasta={11.69} />
      </Capa>
      <Capa o={o} x={-450} y={356} w={300} h={30} filtro={filtro} op={clamp01(ent * 2)}>
        <Svg w={300} h={30}><Num x={0} y={18} s="fig. 02" size={16} /></Svg>
      </Capa>
    </>
  );
};

// =====================================================================================
// CAMPAÑA: panel con interruptores, deslizadores y una curva que sube
// =====================================================================================
const KW = 900, KH = 600;
const T_INT = [12.48, 12.6, 12.72];
const T_DESL = 12.86, T_DESL1 = 13.06;
const CURVA: Pt[] = bez([462, 528], [650, 520], [690, 170], [846, 112], 40);
const Campana: React.FC<{t: number; o: Obj; filtro?: string; rot: number}> = ({t, o, filtro, rot}) => {
  const ent = entra(t, 12.08, 0.42);
  if (ent <= 0) return null;
  const extra = bisagra(KH, -28 * (1 - ent));
  const borde = eOut((t - 12.08) / 0.3);
  const flash = pulso(t, 14.1, 0.04, 0.25);
  const sx0 = 34, sx1 = 384;
  const d1 = lerp(0.24, 0.8, eInOut((t - T_DESL) / Math.max(0.05, T_DESL1 - T_DESL - 0.08)));
  const d2 = lerp(0.62, 0.34, res((t - 12.97) / 0.34));
  const dib = clamp01((t - 12.98) / 0.42);
  const punta = enPoli(CURVA, eInOut(dib));
  const barras = [0.35, 0.5, 0.42, 0.62, 0.74, 0.96];
  return (
    <>
      <Capa o={o} x={-450} y={-210} w={KW} h={KH} extra={extra} filtro={filtro} op={clamp01(ent * 2.5)}>
        <div style={{position: "absolute", inset: 0, background: PANEL, borderRadius: 12, opacity: borde}} />
        <Svg w={KW} h={KH}>
          <rect x={1} y={1} width={KW - 2} height={KH - 2} rx={12} fill="none" stroke={BORDE} strokeWidth={1.5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - borde} />
          {flash > 0.01 && <rect x={-2} y={-2} width={KW + 4} height={KH + 4} rx={13} fill="none" stroke={C.naranja} strokeWidth={3} opacity={flash} />}
          <g opacity={borde}>
            {[0, 1, 2].map((k) => <circle key={k} cx={22 + k * 18} cy={18} r={5} fill={k === 0 ? "#4A4D5C" : "#2E3140"} />)}
            {[0, 1, 2].map((k) => <rect key={k} x={KW - 190 + k * 58} y={9} width={52} height={18} rx={4} fill="none" stroke={k === 2 && t > 12.4 ? C.naranja : "#3A3D4C"} strokeWidth={1.3} />)}
            <path d={`M0 36H${KW}M418 36V${KH - 20}`} stroke={LINEA} strokeWidth={1.2} />
            {/* filas con interruptor: rótulo ilegible (barras) */}
            {[0, 1, 2].map((k) => {
              const y = 92 + k * 72, on = res((t - T_INT[k]) / 0.22), aparece = eOut((t - 12.14 - k * 0.05) / 0.25);
              return (
                <g key={k} opacity={aparece} transform={`translate(${-30 * (1 - aparece)} 0)`}>
                  <rect x={34} y={y - 6} width={[188, 150, 214][k]} height={10} rx={2} fill="#8A8D9C" />
                  <rect x={34} y={y + 14} width={[120, 96, 140][k]} height={7} rx={2} fill="#4A4D5C" />
                  <rect x={312} y={y - 10} width={70} height={36} rx={18} fill={on > 0.5 ? C.naranja : "#1E2029"} stroke={on > 0.5 ? C.naranja : "#4A4D5C"} strokeWidth={1.5}
                    opacity={1} style={{filter: on > 0.5 ? "drop-shadow(0 0 8px rgba(248,96,21,0.55))" : undefined}} />
                  <circle cx={312 + 18 + 34 * on} cy={y + 8} r={13} fill={on > 0.5 ? "#FFF6EE" : "#6F7282"} />
                  {Math.abs(t - T_INT[k] - 0.05) < 0.12 && <circle cx={347} cy={y + 8} r={18 + 50 * clamp01((t - T_INT[k]) / 0.18)} fill="none" stroke={C.naranja} strokeWidth={2} opacity={0.7 * (1 - clamp01((t - T_INT[k]) / 0.18))} />}
                </g>
              );
            })}
            {/* deslizadores con escala */}
            {[0, 1].map((k) => {
              const y = 318 + k * 82, v = k === 0 ? d1 : d2, aparece = eOut((t - 12.26 - k * 0.05) / 0.25);
              const kx = sx0 + (sx1 - sx0) * v;
              return (
                <g key={k} opacity={aparece}>
                  <rect x={34} y={y - 34} width={[110, 150][k]} height={8} rx={2} fill="#8A8D9C" />
                  <path d={`M${sx0} ${y}H${sx1}`} stroke="#2E3140" strokeWidth={5} strokeLinecap="round" />
                  <path d={`M${sx0} ${y}H${kx}`} stroke={C.naranja} strokeWidth={5} strokeLinecap="round" />
                  {[0, 25, 50, 75, 100].map((n, j) => <g key={j}><path d={`M${sx0 + j * 87.5} ${y + 12}v6`} stroke={C.gris} strokeWidth={1.2} /><Num x={sx0 + j * 87.5} y={y + 34} s={String(n)} size={12} al="middle" /></g>)}
                  <circle cx={kx} cy={y} r={13} fill="#FFF6EE" stroke={C.naranja} strokeWidth={3} />
                </g>
              );
            })}
            {/* barras que crecen */}
            {barras.map((b, k) => {
              const cr = res((t - 13.02 - k * 0.04) / 0.3), h = 84 * b * cr;
              return <rect key={k} x={34 + k * 58} y={566 - h} width={40} height={Math.max(0, h)} rx={3} fill={k === 5 ? C.naranja : "#3A3D4C"} opacity={eOut((t - 12.3) / 0.2)} />;
            })}
            {/* gráfico */}
            {[0, 1, 2, 3, 4, 5].map((k) => {
              const y = 528 - k * 84, ap = eOut((t - 12.2 - k * 0.03) / 0.3);
              return (
                <g key={k} opacity={ap}>
                  <path d={`M462 ${y}H${462 + 400 * ap}`} stroke={k === 0 ? "#4A4D5C" : LINEA} strokeWidth={1.2} />
                  <Num x={452} y={y + 4} s={String(k * 2)} size={12} al="end" />
                </g>
              );
            })}
            {[1, 2, 3, 4, 5, 6, 7].map((k) => <Num key={k} x={462 + (k - 1) * 64} y={552} s={String(k)} size={12} al="middle" color={k <= 1 + 6 * dib ? C.grisClaro : C.gris} />)}
          </g>
          {/* línea de antes (gris, punteada) y curva que sube con punta de luz */}
          <path d={dPoli(bez([462, 500], [600, 492], [720, 470], [846, 440], 20))} fill="none" stroke="#6F7282" strokeWidth={2} strokeDasharray="6 6"
            opacity={eOut((t - 12.4) / 0.3) * 0.8} />
          <clipPath id="areaK"><rect x={462} y={60} width={Math.max(0, punta[0] - 462)} height={480} /></clipPath>
          <linearGradient id="gradK" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={C.naranja} stopOpacity={0.32} /><stop offset="1" stopColor={C.naranja} stopOpacity={0} /></linearGradient>
          {dib > 0 && <path d={`${dPoli(CURVA)}L846 528L462 528Z`} fill="url(#gradK)" clipPath="url(#areaK)" />}
          <TrazoLuz pts={CURVA} t0={12.98} dur={0.42} w={3.5} k={0.9} />
          {t > 13.4 && (
            <>
              <circle cx={846} cy={112} r={7} fill={C.naranja} />
              <circle cx={846} cy={112} r={10 + 26 * (((t - 13.4) * 1.6) % 1)} fill="none" stroke={C.naranja} strokeWidth={2} opacity={0.8 * (1 - (((t - 13.4) * 1.6) % 1))} />
            </>
          )}
        </Svg>
      </Capa>
      {/* cursor del mouse que prende los interruptores y arrastra el deslizador */}
      <Capa o={o} x={-450} y={-210} z={50} w={KW} h={KH} extra={extra} filtro={filtro} op={clamp01(ent * 2.5)}>
        <Svg w={KW} h={KH}>
          <Cursor t0={12.3} t1={13.34} k={1.6} pasos={[
            {x: 760, y: 640, t: 12.3}, {x: 352, y: 104, t: T_INT[0]}, {x: 352, y: 176, t: T_INT[1]}, {x: 352, y: 248, t: T_INT[2]},
            {x: sx0 + (sx1 - sx0) * 0.24, y: 318, t: T_DESL}, {x: sx0 + (sx1 - sx0) * 0.8, y: 318, t: T_DESL1, c: false}, {x: 640, y: 650, t: 13.34, c: false},
          ]} />
        </Svg>
      </Capa>
      <Capa o={o} x={-390} y={-470} z={40} w={900} h={260} filtro={filtro} op={rot}>
        <Rotulo t={t} ws={WK} n={NK} cursorHasta={12.86} />
      </Capa>
      <Capa o={o} x={-450} y={406} w={300} h={30} filtro={filtro} op={clamp01(ent * 2)}>
        <Svg w={300} h={30}><Num x={0} y={18} s="fig. 03" size={16} /></Svg>
      </Capa>
    </>
  );
};

// =====================================================================================
// MUNDO: una copia completa en el tiempo t (sin fondo: lo pone Escena3D)
// =====================================================================================

const Mundo: React.FC<{t: number}> = ({t}) => {
  const c = camara(t);
  // los rótulos se apagan antes de que entre la "e" del final (no se pisan)
  const fin = smooth(13.28, 13.4, t);
  const [og, ov, ok] = objetos(t);
  const foco = t > 13.5 ? 0.92 : 1;
  // la hoja se apaga cuando la cámara se va al video (no deja un manchón blanco al pasar) y se vuelve a prender
  // cuando ya está lejos, justo cuando sale la chispa del final (13,84)
  const sombraG = smooth(10.96, 11.08, t) * (1 - smooth(13.8, 13.93, t));
  const fG = [dof(c, og, foco), sombraG > 0.01 ? `brightness(${(1 - 0.6 * sombraG).toFixed(3)})` : ""].filter(Boolean).join(" ") || undefined;
  // camino del sistema por el piso: guion -> video -> campaña
  const m1 = (og.z + ov.z) / 2, m2 = (ov.z + ok.z) / 2;
  const camino: V3[] = [[og.x, FY, og.z + 40], [og.x, FY, m1], [ov.x, FY, m1], [ov.x, FY, ov.z], [ov.x, FY, m2], [ok.x, FY, m2], [ok.x, FY, ok.z]];
  const caminoOk = camino.every((p) => aCam(c, p)[2] > 150);
  const camP = caminoOk ? camino.map((p) => proy(c, p)) : [];
  const subida = (o: Obj, yb: number) => [proy(c, [o.x, FY, o.z]), proy(c, aMundo(o, [0, yb, 0]))] as Pt[];
  // cuerpos con sombra en el piso: extremo izq./der. del plano y su base (y local)
  const cuerpos: Cuerpo[] = [
    {o: og, x0: -270, x1: 270, yb: 480, op: clamp01(entra(t, 9.89, 0.42) * 2)},
    {o: ov, x0: -450, x1: 450, yb: 340, op: clamp01(entra(t, 10.98, 0.42) * 2)},
    {o: ok, x0: -450, x1: 450, yb: 390, op: clamp01(entra(t, 12.08, 0.42) * 2)},
  ];
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} marcas={[{o: og, t: 9.95}, {o: ov, t: 11.0}, {o: ok, t: 12.1}]} />
        <Sombras c={c} items={cuerpos} />
        {caminoOk && <Cable t={t} pts={camP} t0={13.55} dib={[13.56, 0.34]} chispa={[13.84, 0.3]} />}
        {t > 13.55 && caminoOk && [subida(og, 480), subida(ov, 340), subida(ok, 390)].map((s, k) => (
          <TrazoLuz key={k} pts={s} t0={13.86 + k * 0.11} dur={0.1} w={2} k={0.5} />
        ))}
      </svg>
      <Escenario c={c}>
        <Guion t={t} o={og} filtro={fG} rot={1 - fin} />
        <Video t={t} o={ov} filtro={dof(c, ov, foco)} rot={1 - fin} />
        <Campana t={t} o={ok} filtro={dof(c, ok, foco)} rot={1 - fin} />
      </Escenario>
      {/* "e implementar una ESTRATEGIA": arriba, dentro de la zona segura */}
      {t > 13.4 && (
        <>
          <Verbo t={t} ws={WF} x={88} y={320} size={50} cursorHasta={14.1} />
          <Sust t={t} w={NF} x={82} y={455} size={106} wdth={125} caida />
          <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
            <TrazoLuz pts={[[86, 487], [994, 487]]} t0={14.16} dur={0.32} w={3} k={0.9} />
          </svg>
        </>
      )}
    </AbsoluteFill>
  );
};

export const E5: React.FC<PropsEscena> = (p) => {
  const t = useTiempo(p.ini);
  return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc)} />;
};
