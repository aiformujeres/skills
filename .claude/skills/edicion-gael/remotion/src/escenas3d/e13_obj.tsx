// Tanda 6 (03/10/26): objetos de E13 y E14. El botón con flecha hacia abajo es el MISMO dibujo en las dos escenas.
// Agenda, dos nodos (cliente y agencia, sin nombres), panel de campaña, hoja y línea de tiempo chicas (sistema de E14).
// Cada objeto: todas sus Capas comparten origen y tamaño (la bisagra gira sobre la misma línea).
import React from "react";
import {Chispa, ChispaViaje, Cursor, Pt, TrazoLuz, bez, dPoli, enPoli} from "../comp";
import {C, clamp01, eInOut, eOut, lerp, smooth} from "../sis";
import {BORDE, Capa, Destello, LINEA, Num, Obj, PANEL, PAPEL, Svg, TINTA, TINTA2, bisagra, entra, pulso, res, rnd} from "../kit3d";

export type Paso = {x: number; y: number; t: number; c?: boolean};
export type PO = {t: number; o: Obj; filtro?: string; ex?: string; flash?: number};

const Marco: React.FC<{w: number; h: number; k: number; flash?: number; r?: number; fondo?: string}> = ({w, h, k, flash = 0, r = 12, fondo = PANEL}) => (
  <>
    <div style={{position: "absolute", inset: 0, background: fondo, borderRadius: r, opacity: k}} />
    <Svg w={w} h={h}>
      <rect x={1} y={1} width={w - 2} height={h - 2} rx={r} fill="none" stroke={BORDE} strokeWidth={1.5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - k} />
    </Svg>
    <Destello op={flash} />
  </>
);
export const Fig: React.FC<{o: Obj; x: number; y: number; s: string; op: number; filtro?: string}> = ({o, x, y, s, op, filtro}) => (
  <Capa o={o} x={x} y={y} w={200} h={30} op={op} filtro={filtro}><Svg w={200} h={30}><Num x={0} y={18} s={s} size={16} /></Svg></Capa>
);
// halo cálido detrás de un objeto (E14: el sistema encendido)
export const Halo: React.FC<{o: Obj; x: number; y: number; w: number; h: number; k: number}> = ({o, x, y, w, h, k}) => (
  <Capa o={o} x={x} y={y} z={-30} w={w} h={h} op={k}>
    <div style={{position: "absolute", inset: 0, background: "radial-gradient(closest-side, rgba(248,96,21,0.30), rgba(248,96,21,0.10) 55%, rgba(248,96,21,0) 100%)"}} />
  </Capa>
);

// =====================================================================================
// BOTÓN: placa (local x -380..380, y 110..480) con un botón de 540 x 170 y flecha hacia abajo. El cursor lo aprieta
// (se hunde en z, onda), y en "abajo" una chispa baja por la flecha y por la guía hasta el borde de la placa.
// =====================================================================================
export const BOT = {x0: -380, y0: 110, w: 760, h: 370, bx: 110, by: 50, bw: 540, bh: 170};
export const Boton: React.FC<PO & {tIn: number; tClic: number; tBaja: number; cur?: Paso[]; curT?: [number, number]; fig?: string; vis?: number}> = ({
  t, o, filtro, ex = "", flash = 0, tIn, tClic, tBaja, cur, curT, fig = "fig. 01", vis = 1,
}) => {
  const ent = entra(t, tIn, 0.42);
  if (ent <= 0) return null;
  const {x0, y0, w, h, bx, by, bw, bh} = BOT;
  const extra = `${bisagra(h, 80 * (1 - ent))} ${ex}`;
  const op = clamp01(ent * 3) * vis;
  const k = eOut((t - tIn) / 0.35);
  const pr = t < tClic - 0.05 ? 0 : t < tClic ? (t - tClic + 0.05) / 0.05 : 1 - 0.8 * res((t - tClic - 0.06) / 0.35);
  const zc = 20 - 16 * pr;
  const on = smooth(tClic - 0.02, tClic + 0.05, t);
  const mira = eOut((t - tIn - 0.12) / 0.35);
  const dm = t < tClic ? lerp(70, 12, mira) : lerp(2, 14, eOut((t - tClic) / 0.3));
  const fm = pulso(t, tClic, 0.03, 0.3);
  const bob = t < tClic ? 6 * Math.sin((t - tIn) * 10) : 4 * Math.sin((t - tClic) * 7) * Math.exp(-(t - tClic) / 1.2);
  const cx = bx + bw / 2, gy0 = by + bh + 12, gy1 = h - 12;
  const capa = (z: number, ch: React.ReactNode, key: string) => (
    <Capa key={key} o={o} x={x0} y={y0} z={z} w={w} h={h} extra={extra} filtro={filtro} op={op}>{ch}</Capa>
  );
  const canto = on > 0.5 ? "#7C2E0B" : "#272A37";
  const tB = tBaja + 0.12;
  return (
    <>
      {capa(0, (
        <>
          <Marco w={w} h={h} k={k} flash={flash} r={22} />
          <Svg w={w} h={h}>
            <g opacity={k}>
              {[[18, 18], [w - 18, 18], [18, h - 18], [w - 18, h - 18]].map(([x, y], j) => <circle key={j} cx={x} cy={y} r={4} fill="#2E3140" />)}
              {/* regla a la izquierda */}
              {Array.from({length: 11}, (_, j) => {
                const y = 50 + j * 28, may = j % 5 === 0, ap = eOut((t - tIn - 0.1 - j * 0.02) / 0.2);
                return (
                  <g key={j} opacity={ap}>
                    <path d={`M30 ${y}h${may ? 22 : 12}`} stroke={C.gris} strokeWidth={1.2} />
                    {may && <Num x={60} y={y + 4} s={String(j / 5)} size={13} />}
                  </g>
                );
              })}
              {/* luz de estado */}
              <circle cx={w - 56} cy={70} r={8} fill={on > 0.5 ? C.naranja : "#3A3D4C"} style={{filter: on > 0.5 ? "drop-shadow(0 0 8px rgba(248,96,21,0.8))" : undefined}} />
              <rect x={w - 76} y={96} width={40} height={6} rx={3} fill="#4A4D5C" />
              {/* hueco del botón */}
              <rect x={bx - 8} y={by - 8} width={bw + 16} height={bh + 16} rx={30} fill="#0B0C12" stroke={LINEA} strokeWidth={1.5} />
              {/* guía hacia abajo */}
              <path d={`M${cx} ${gy0}V${gy1}`} stroke="#3A3D4C" strokeWidth={2} strokeDasharray="5 6" />
            </g>
            {/* tres flechas chicas que se prenden cuando pasa la chispa */}
            {[0, 1, 2].map((j) => {
              const y = gy0 + 26 + j * 36, tp = tB + 0.24 * (j + 1) / 3.4;
              const l = t > tp ? Math.max(pulso(t, tp, 0.02, 0.35), 0.4) : 0;
              const bj = Math.sin((t - tIn) * 6 - j * 0.9) * 3;
              return <path key={j} d={`M${cx - 22} ${y - 9 + bj}L${cx} ${y + 9 + bj}L${cx + 22} ${y - 9 + bj}`} fill="none" strokeWidth={4} strokeLinecap="round" strokeLinejoin="round"
                stroke={l > 0 ? C.naranja : "#4A4D5C"} opacity={k * (l > 0 ? 0.6 + 0.4 * l : 1)} style={{filter: l > 0.5 ? "drop-shadow(0 0 6px rgba(248,96,21,0.9))" : undefined}} />;
            })}
            <TrazoLuz pts={[[cx, gy0], [cx, gy1]]} t0={tB} dur={0.24} w={3} k={0.8} />
            {/* onda del clic */}
            {[0, 1].map((j) => {
              const u = (t - tClic - j * 0.09) / 0.5;
              if (u <= 0 || u >= 1) return null;
              const d = 10 + 90 * eOut(u);
              return <rect key={j} x={bx - d} y={by - d} width={bw + 2 * d} height={bh + 2 * d} rx={26 + d} fill="none" stroke={C.naranja} strokeWidth={3 * (1 - u) + 1} opacity={0.8 * (1 - u)} />;
            })}
          </Svg>
        </>
      ), "placa")}
      {[0.25, 0.5, 0.75].map((f, j) => capa(zc * f, <div style={{position: "absolute", left: bx, top: by, width: bw, height: bh, borderRadius: 26, background: canto}} />, `c${j}`))}
      {capa(zc, (
        <div style={{position: "absolute", left: bx, top: by, width: bw, height: bh, borderRadius: 26, boxSizing: "border-box",
          background: on > 0.5 ? `linear-gradient(180deg, #FF7C38 0%, ${C.naranja} 60%, #E2500C 100%)` : "linear-gradient(180deg, #262935 0%, #1B1D27 100%)",
          border: `2.5px solid ${on > 0.5 ? "#FFB384" : "#9EA1B0"}`, boxShadow: on > 0.02 ? `0 0 ${36 * on}px rgba(248,96,21,${0.5 * on})` : undefined}}>
          <Svg w={bw} h={bh}>
            <g transform={`translate(0 ${bob})`}>
              <path d={`M${bw / 2} 34V122M${bw / 2 - 36} 88L${bw / 2} 126L${bw / 2 + 36} 88`} fill="none" stroke={on > 0.5 ? C.negro : C.blanco} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" />
            </g>
            <TrazoLuz pts={[[bw / 2, 30], [bw / 2, 130]]} t0={tBaja - 0.04} dur={0.16} w={5} k={0.7} color="#FFF6EE" />
          </Svg>
        </div>
      ), "tapa")}
      {/* mira que se cierra sobre el botón */}
      {capa(zc + 6, (
        <Svg w={w} h={h}>
          {[[bx, by, 1, 1], [bx + bw, by, -1, 1], [bx, by + bh, 1, -1], [bx + bw, by + bh, -1, -1]].map(([x, y, sx, sy], j) => (
            <path key={j} d={`M${x - sx * dm} ${y - sy * dm + sy * 30}V${y - sy * dm}H${x - sx * dm + sx * 30}`} fill="none" strokeWidth={3}
              stroke={fm > 0.1 ? C.naranja : C.grisClaro} opacity={mira * (0.75 + 0.25 * fm)} />
          ))}
        </Svg>
      ), "mira")}
      {cur && curT && capa(60, <Svg w={w} h={h}><Cursor t0={curT[0]} t1={curT[1]} k={1.7} pasos={cur} /></Svg>, "cur")}
      <Fig o={o} x={x0} y={y0 + h + 14} s={fig} op={k * vis} filtro={filtro} />
    </>
  );
};

// =====================================================================================
// AGENDA: calendario de un mes (local x -440..220, y -170..370) que pasa de mes; se elige un día y un horario en la
// tarjeta de delante (z 40, sin horas escritas: barras) y queda una tilde. Golpe: el plano se hunde y rebota.
// =====================================================================================
export const AG = {x0: -440, y0: -170, w: 660, h: 540, W: 900};
const CEL = {x: 50, y: 104, w: 80, h: 72};
const DIA = 17; // celda elegida
export const Agenda: React.FC<PO & {tIn: number; tMes: number; tDia: number; tHora: number; tTilde: number; tGolpe: number; tBorde: number; cur?: Paso[]; curT?: [number, number]}> = ({
  t, o, filtro, ex = "", flash = 0, tIn, tMes, tDia, tHora, tTilde, tGolpe, tBorde, cur, curT,
}) => {
  const ent = entra(t, tIn, 0.42);
  if (ent <= 0) return null;
  const {x0, y0, w, h, W} = AG;
  const dip = t > tGolpe ? 30 * Math.exp(-(t - tGolpe) / 0.11) * Math.cos((t - tGolpe) * 28) : 0;
  const extra = `${bisagra(h, -28 * (1 - ent))} translateY(${dip}px) ${ex}`;
  const op = clamp01(ent * 2.5);
  const k = eOut((t - tIn) / 0.3);
  const f = eInOut((t - tMes) / 0.3);
  const sel = res((t - tDia) / 0.25);
  const sp = res((t - tDia - 0.06) / 0.35);
  const hora = res((t - tHora) / 0.22);
  const tilde = clamp01((t - tTilde) / 0.16);
  const fl = pulso(t, tMes, 0.03, 0.2);
  const celda = (j: number, mes: 0 | 1, dx: number, o2: number) => {
    const col = j % 7, fil = Math.floor(j / 7);
    const x = CEL.x + col * CEL.w + dx, y = CEL.y + fil * CEL.h;
    const ini = mes === 0 ? 3 : 1, largo = mes === 0 ? 31 : 30;
    const d = j - ini + 1, dentro = d >= 1 && d <= largo;
    const n = dentro ? d : d < 1 ? (mes === 0 ? 30 : 31) + d : d - largo;
    const ev = rnd(j * 3.1 + mes * 17) < 0.34 && dentro;
    const elegido = mes === 1 && j === DIA;
    return (
      <g key={`${mes}-${j}`} opacity={o2}>
        <rect x={x + 3} y={y + 3} width={CEL.w - 6} height={CEL.h - 6} rx={6} fill={dentro ? "#1A1C26" : "none"} stroke={LINEA} strokeWidth={1} />
        {elegido && sel > 0 && (
          <rect x={x + 3 + (CEL.w - 6) * (1 - sel) / 2} y={y + 3 + (CEL.h - 6) * (1 - sel) / 2} width={(CEL.w - 6) * sel} height={(CEL.h - 6) * sel} rx={6} fill={C.naranja}
            style={{filter: "drop-shadow(0 0 10px rgba(248,96,21,0.6))"}} />
        )}
        <Num x={x + 12} y={y + 24} s={String(n)} size={15} w={elegido && sel > 0.5 ? 700 : 400} color={elegido && sel > 0.5 ? C.negro : dentro ? C.grisClaro : "#3E4150"} />
        {ev && !elegido && <rect x={x + 12} y={y + CEL.h - 20} width={22 + rnd(j) * 34} height={6} rx={3} fill="#4A4D5C" />}
      </g>
    );
  };
  const ring = (t - tDia) / 0.4;
  const yS = (j: number) => 74 + j * 54;
  const PW = 250, PH = 360, PX = 630, PY = 110;
  const per: Pt[] = [[PX, PY], [PX + PW, PY], [PX + PW, PY + PH], [PX, PY + PH], [PX, PY + 1]];
  return (
    <>
      <Capa o={o} x={x0} y={y0} w={w} h={h} extra={extra} filtro={filtro} op={op}>
        <Marco w={w} h={h} k={k} flash={flash} />
        <Svg w={w} h={h}>
          <g opacity={k}>
            {[0, 1, 2].map((j) => <circle key={j} cx={22 + j * 18} cy={18} r={5} fill={j === 0 ? "#4A4D5C" : "#2E3140"} />)}
            <path d="M44 34l-12 12l12 12" fill="none" stroke="#6F7282" strokeWidth={3} strokeLinecap="round" transform="translate(6 0)" />
            <path d={`M${w - 50} 34l12 12l-12 12`} fill="none" stroke={fl > 0.1 ? C.naranja : "#6F7282"} strokeWidth={3} strokeLinecap="round" />
            <rect x={w / 2 - lerp(80, 62, f)} y={40} width={lerp(160, 124, f)} height={12} rx={3} fill="#8A8D9C" />
            {Array.from({length: 7}, (_, j) => <rect key={j} x={CEL.x + j * CEL.w + 26} y={84} width={28} height={7} rx={2} fill="#4A4D5C" />)}
          </g>
          <clipPath id="agClip"><rect x={CEL.x - 4} y={CEL.y - 2} width={7 * CEL.w + 8} height={5 * CEL.h + 4} /></clipPath>
          <g clipPath="url(#agClip)">
            {f < 1 && Array.from({length: 35}, (_, j) => celda(j, 0, -560 * f, k * (1 - f) * clamp01((t - tIn - 0.1 - j * 0.006) / 0.15)))}
            {t > tMes && Array.from({length: 35}, (_, j) => {
              const e = res((t - tMes - 0.06 - (j % 7) * 0.012 - Math.floor(j / 7) * 0.02) / 0.32);
              return celda(j, 1, 120 * (1 - e), clamp01(e * 2));
            })}
          </g>
          {ring > 0 && ring < 1 && (
            <circle cx={CEL.x + (DIA % 7 + 0.5) * CEL.w} cy={CEL.y + (Math.floor(DIA / 7) + 0.5) * CEL.h} r={20 + 70 * eOut(ring)} fill="none" stroke={C.naranja} strokeWidth={2.5} opacity={0.8 * (1 - ring)} />
          )}
        </Svg>
      </Capa>
      {/* tarjeta de horarios, delante del calendario */}
      <Capa o={o} x={x0} y={y0} z={40} w={W} h={h} extra={`${extra} translateX(${-150 * (1 - sp)}px)`} filtro={filtro} op={op * clamp01(sp * 3)}>
        <div style={{position: "absolute", left: PX, top: PY, width: PW, height: PH, background: "#181A24", borderRadius: 12, border: `1.5px solid ${BORDE}`, boxShadow: "0 18px 40px rgba(0,0,0,0.55)"}} />
        <Svg w={W} h={h}>
          <g transform={`translate(${PX} ${PY})`}>
            <rect x={22} y={26} width={110} height={10} rx={3} fill="#8A8D9C" />
            <rect x={22} y={44} width={70} height={7} rx={2} fill="#4A4D5C" />
            {[0, 1, 2, 3, 4].map((j) => {
              const ap = res((t - tDia - 0.14 - j * 0.045) / 0.3), es = j === 2;
              return (
                <g key={j} opacity={clamp01(ap * 2)} transform={`translate(${40 * (1 - ap)} 0)`}>
                  <rect x={20} y={yS(j)} width={210} height={42} rx={8} fill={es && hora > 0 ? C.naranja : "#1F212C"} stroke={es && hora > 0 ? C.naranja : LINEA} strokeWidth={1.4}
                    opacity={es && hora > 0 ? 0.3 + 0.7 * hora : 1} style={{filter: es && hora > 0.5 ? "drop-shadow(0 0 9px rgba(248,96,21,0.6))" : undefined}} />
                  <rect x={36} y={yS(j) + 17} width={[92, 120, 76, 108, 96][j]} height={8} rx={3} fill={es && hora > 0.5 ? C.negro : "#8A8D9C"} />
                  <circle cx={206} cy={yS(j) + 21} r={5} fill={es && hora > 0.5 ? C.negro : "#3A3D4C"} />
                </g>
              );
            })}
            {tilde > 0 && (
              <g style={{filter: "drop-shadow(0 0 8px rgba(248,96,21,0.8))"}}>
                <circle cx={206} cy={36} r={18} fill={tilde >= 1 ? C.naranja : "none"} stroke={C.naranja} strokeWidth={3} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - clamp01(tilde * 1.6)} />
                <path d="M197 36l6 7l12-14" fill="none" stroke={tilde >= 1 ? C.negro : C.naranja} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" pathLength={1}
                  strokeDasharray="1 1" strokeDashoffset={1 - clamp01((tilde - 0.3) / 0.7)} />
              </g>
            )}
          </g>
          <TrazoLuz pts={per} t0={tBorde} dur={0.42} w={2.5} k={0.6} />
        </Svg>
      </Capa>
      {cur && curT && <Capa o={o} x={x0} y={y0} z={70} w={W} h={h} extra={extra} filtro={filtro} op={op}><Svg w={W} h={h}><Cursor t0={curT[0]} t1={curT[1]} k={1.6} pasos={cur} /></Svg></Capa>}
      <Fig o={o} x={x0} y={y0 + h + 14} s="fig. 02" op={k} filtro={filtro} />
    </>
  );
};
export const agDia = (): Pt => [AG.x0 + CEL.x + (DIA % 7 + 0.5) * CEL.w, AG.y0 + CEL.y + (Math.floor(DIA / 7) + 0.5) * CEL.h];

// =====================================================================================
// NODOS: el cliente (izq.: silueta) y la agencia (der.: las herramientas del trabajo). Tarjetas de 300 x 380 (local y
// -40..340). Entre ellas van y vienen pulsos; en "trabajar" se tiende un cable y en "juntos" se unen.
// =====================================================================================
export const Nodos: React.FC<PO & {tA: number; tB: number; pul: [number, number][]; tCable: number; tJunta: number}> = ({t, o, filtro, tA, tB, pul, tCable, tJunta}) => {
  const eA = entra(t, tA, 0.42), eB = entra(t, tB, 0.42);
  const j = res((t - tJunta - 0.1) / 0.45);
  const xa = -330 + 120 * j, xb = 330 - 120 * j;
  const gap = xb - xa - 300;
  const fJ = pulso(t, tJunta + 0.04, 0.03, 0.3);
  const llega = (dir: number) => pul.reduce((m, [tp, d]) => (d === dir ? Math.max(m, 0.7 * pulso(t, tp + 0.3, 0.03, 0.2)) : m), 0);
  const tarjeta = (cx: number, e: number, t0: number, cont: React.ReactNode, fl: number, key: string) => {
    if (e <= 0) return null;
    const k = eOut((t - t0) / 0.3);
    const barras = [190, 140, 165].map((bw, q) => <rect key={q} x={40} y={226 + q * 32} width={bw * eOut((t - t0 - 0.2 - q * 0.08) / 0.25)} height={q === 0 ? 11 : 8} rx={3} fill={q === 0 ? "#8A8D9C" : "#4A4D5C"} />);
    return (
      <Capa key={key} o={o} x={cx - 150} y={-40} w={300} h={380} extra={bisagra(380, 80 * (1 - e))} filtro={filtro} op={clamp01(e * 3)}>
        <Marco w={300} h={380} k={k} flash={Math.max(fl, fJ)} r={16} />
        <Svg w={300} h={380}>
          <g opacity={k}>
            <circle cx={262} cy={30} r={6} fill={t > tJunta + 0.04 ? C.naranja : "#3A3D4C"} style={{filter: t > tJunta + 0.04 ? "drop-shadow(0 0 6px rgba(248,96,21,0.9))" : undefined}} />
            {cont}
            {barras}
          </g>
        </Svg>
      </Capa>
    );
  };
  const kA = eOut((t - tA - 0.15) / 0.3);
  const cliente = (
    <g opacity={kA}>
      <clipPath id="avA"><circle cx={150} cy={118} r={62} /></clipPath>
      <circle cx={150} cy={118} r={64} fill="#1A1C26" stroke={BORDE} strokeWidth={2} />
      <g clipPath="url(#avA)" transform={`translate(0 ${20 * (1 - kA)})`}>
        <circle cx={150} cy={102} r={25} fill="#8D90A0" />
        <path d="M92 190Q96 140 150 138Q204 140 208 190Z" fill="#6A6D7C" />
      </g>
    </g>
  );
  const herr = [0, 1, 2, 3].map((q) => {
    const a = res((t - tB - 0.12 - q * 0.06) / 0.3), x = 40 + (q % 2) * 116, y = 42 + Math.floor(q / 2) * 82;
    return (
      <g key={q} opacity={clamp01(a * 2)} transform={`translate(${x} ${y + 16 * (1 - a)})`}>
        <rect width={104} height={72} rx={8} fill="#1A1C26" stroke={LINEA} />
        {q === 0 && <><rect x={34} y={10} width={36} height={52} fill={PAPEL} />{[0, 1, 2, 3].map((r) => <rect key={r} x={40} y={18 + r * 10} width={[24, 20, 22, 14][r]} height={4} fill={r ? TINTA2 : TINTA} />)}</>}
        {q === 1 && [0, 1, 2].map((r) => <rect key={r} x={12 + r * 28} y={24} width={24} height={24} rx={3} fill={r === 1 ? "#4A4D5C" : "#30333F"} />)}
        {q === 2 && <path d="M12 58L36 48L58 52L92 16" fill="none" stroke={t > tJunta + 0.04 ? C.naranja : "#8A8D9C"} strokeWidth={3} />}
        {q === 3 && [0, 1].map((r) => <g key={r}><path d={`M14 ${26 + r * 22}H90`} stroke="#2E3140" strokeWidth={4} strokeLinecap="round" /><circle cx={30 + (r ? 44 : 20) + 8 * Math.sin(t * 3 + r)} cy={26 + r * 22} r={6} fill="#C3C5D0" /></g>)}
      </g>
    );
  });
  const yC = 120; // altura del cable (local de la tarjeta)
  const pts: Pt[] = bez([0, 30], [gap * 0.3, 52], [gap * 0.7, 52], [gap, 30], 16);
  return (
    <>
      {tarjeta(xa, eA, tA, cliente, llega(-1), "A")}
      {tarjeta(xb, eB, tB, <>{herr}</>, llega(1), "B")}
      {t > tA + 0.3 && (
        <Capa o={o} x={xa + 150} y={-40 + yC - 60} w={Math.max(2, gap)} h={140} filtro={filtro}>
          <Svg w={Math.max(2, gap)} h={140}>
            <g transform="translate(0 30)">
            {/* antes del cable: línea punteada que corre, escala y un centro que gira y se prende con cada pulso */}
            <g opacity={(1 - smooth(tCable, tCable + 0.2, t)) * clamp01((t - tA - 0.3) / 0.2)}>
              <path d={`M0 30H${gap}`} stroke="#6A6D7C" strokeWidth={2.5} strokeDasharray="5 7" strokeDashoffset={-t * 36} />
              {Array.from({length: 11}, (_, q) => <path key={q} d={`M${(gap * q) / 10} ${q % 5 ? 64 : 58}V70`} stroke="#4A4D5C" strokeWidth={2} />)}
              <path d={`M0 70H${gap}`} stroke="#3A3D4C" strokeWidth={1.5} />
              {(() => {
                const pm = pul.reduce((m, [tp]) => Math.max(m, pulso(t, tp + 0.15, 0.03, 0.2)), 0);
                return (
                  <g transform={`translate(${gap / 2} 30)`}>
                    <circle r={24} fill="#1A1C26" stroke="#5A5D6C" strokeWidth={2} strokeDasharray="6 5" transform={`rotate(${t * 60})`} />
                    <circle r={9 + 4 * pm} fill={pm > 0.05 ? C.naranja : "#4A4D5C"} opacity={0.6 + 0.4 * pm} style={{filter: pm > 0.05 ? `drop-shadow(0 0 ${(10 * pm).toFixed(1)}px rgba(248,96,21,0.9))` : undefined}} />
                  </g>
                );
              })()}
            </g>
            {pul.map(([tp, d], q) => {
              const u = (t - tp) / 0.3;
              if (u <= 0 || u >= 1) return null;
              const x = (d > 0 ? eInOut(u) : 1 - eInOut(u)) * gap;
              return <g key={q}><circle cx={x} cy={30} r={6} fill="#FFB27F" /><Chispa x={x} y={30} k={0.35} op={Math.sin(Math.PI * u)} /></g>;
            })}
            <TrazoLuz pts={pts} t0={tCable} dur={0.34} w={4} k={0.8} />
            {t > tCable + 0.34 && <path d={dPoli(pts)} fill="none" stroke={C.naranja} strokeWidth={10} opacity={0.25} style={{filter: "blur(6px)"}} />}
            <ChispaViaje pts={pts.slice(0, 9)} t0={tJunta - 0.2} dur={0.22} k={0.6} cola={0.5} />
            <ChispaViaje pts={pts.slice(8).reverse()} t0={tJunta - 0.2} dur={0.22} k={0.6} cola={0.5} />
            <Chispa x={enPoli(pts, 0.5)[0]} y={enPoli(pts, 0.5)[1]} k={1.3} op={fJ} />
            {t > tJunta && t < tJunta + 0.5 && <circle cx={gap / 2} cy={44} r={14 + 110 * eOut((t - tJunta) / 0.5)} fill="none" stroke={C.naranja} strokeWidth={2.5} opacity={0.8 * (1 - (t - tJunta) / 0.5)} />}
            </g>
          </Svg>
        </Capa>
      )}
      <Fig o={o} x={-480} y={356} s="fig. 03" op={eOut((t - tA) / 0.3)} filtro={filtro} />
    </>
  );
};

// =====================================================================================
// PANEL DE CAMPAÑA (el de E5, mismo dibujo): interruptores, deslizadores que se acomodan solos, barras y una curva que
// sube. Local x -450..450, y -210..390.
// =====================================================================================
const KW = 900, KH = 600;
const CURVA: Pt[] = bez([462, 528], [650, 520], [690, 170], [846, 112], 40);
export const PanelK: React.FC<PO & {tIn: number; tInt: number[]; tDes: number; tCurva: number; fig?: string}> = ({t, o, filtro, ex = "", flash = 0, tIn, tInt, tDes, tCurva, fig = "fig. 04"}) => {
  const ent = entra(t, tIn, 0.42);
  if (ent <= 0) return null;
  const extra = `${bisagra(KH, -28 * (1 - ent))} ${ex}`;
  const k = eOut((t - tIn) / 0.3);
  const sx0 = 34, sx1 = 384;
  const des = res((t - tDes) / 0.45);
  const d1 = lerp(0.3, 0.82, des) + (des < 0.01 ? 0.05 * Math.sin(t * 5) : 0), d2 = lerp(0.66, 0.38, res((t - tDes - 0.08) / 0.45)) + (des < 0.01 ? 0.04 * Math.sin(t * 4 + 1) : 0);
  const dib = clamp01((t - tCurva) / 0.45);
  const punta = enPoli(CURVA, eInOut(dib));
  const barras = [0.35, 0.5, 0.42, 0.62, 0.74, 0.96];
  const cl = `ar${Math.round(o.x)}`;
  return (
    <>
      <Capa o={o} x={-450} y={-210} w={KW} h={KH} extra={extra} filtro={filtro} op={clamp01(ent * 2.5)}>
        <Marco w={KW} h={KH} k={k} flash={flash} />
        <Svg w={KW} h={KH}>
          <g opacity={k}>
            {[0, 1, 2].map((q) => <circle key={q} cx={22 + q * 18} cy={18} r={5} fill={q === 0 ? "#4A4D5C" : "#2E3140"} />)}
            <path d={`M0 36H${KW}M418 36V${KH - 20}`} stroke={LINEA} strokeWidth={1.2} />
            {[0, 1, 2].map((q) => {
              const y = 92 + q * 72, on = res((t - tInt[q]) / 0.22), ap = eOut((t - tIn - 0.06 - q * 0.05) / 0.25);
              return (
                <g key={q} opacity={ap} transform={`translate(${-30 * (1 - ap)} 0)`}>
                  <rect x={34} y={y - 6} width={[188, 150, 214][q]} height={10} rx={2} fill="#8A8D9C" />
                  <rect x={34} y={y + 14} width={[120, 96, 140][q]} height={7} rx={2} fill="#4A4D5C" />
                  <rect x={312} y={y - 10} width={70} height={36} rx={18} fill={on > 0.5 ? C.naranja : "#1E2029"} stroke={on > 0.5 ? C.naranja : "#4A4D5C"} strokeWidth={1.5}
                    style={{filter: on > 0.5 ? "drop-shadow(0 0 8px rgba(248,96,21,0.55))" : undefined}} />
                  <circle cx={330 + 34 * on} cy={y + 8} r={13} fill={on > 0.5 ? "#FFF6EE" : "#6F7282"} />
                  {t > tInt[q] && t < tInt[q] + 0.2 && <circle cx={347} cy={y + 8} r={18 + 50 * clamp01((t - tInt[q]) / 0.18)} fill="none" stroke={C.naranja} strokeWidth={2} opacity={0.7 * (1 - clamp01((t - tInt[q]) / 0.18))} />}
                </g>
              );
            })}
            {[0, 1].map((q) => {
              const y = 318 + q * 82, v = q === 0 ? d1 : d2, ap = eOut((t - tIn - 0.15 - q * 0.05) / 0.25), kx = sx0 + (sx1 - sx0) * v;
              return (
                <g key={q} opacity={ap}>
                  <rect x={34} y={y - 34} width={[110, 150][q]} height={8} rx={2} fill="#8A8D9C" />
                  <path d={`M${sx0} ${y}H${sx1}`} stroke="#2E3140" strokeWidth={5} strokeLinecap="round" />
                  <path d={`M${sx0} ${y}H${kx}`} stroke={C.naranja} strokeWidth={5} strokeLinecap="round" />
                  {[0, 25, 50, 75, 100].map((n, r) => <g key={r}><path d={`M${sx0 + r * 87.5} ${y + 12}v6`} stroke={C.gris} strokeWidth={1.2} /><Num x={sx0 + r * 87.5} y={y + 34} s={String(n)} size={12} al="middle" /></g>)}
                  <circle cx={kx} cy={y} r={13} fill="#FFF6EE" stroke={C.naranja} strokeWidth={3} style={{filter: des > 0 && des < 1 ? "drop-shadow(0 0 8px rgba(248,96,21,0.8))" : undefined}} />
                </g>
              );
            })}
            {barras.map((b, q) => {
              const cr = res((t - tDes - 0.1 - q * 0.04) / 0.3), h = 84 * b * (0.3 + 0.7 * cr);
              return <rect key={q} x={34 + q * 58} y={566 - h} width={40} height={h} rx={3} fill={q === 5 ? C.naranja : "#3A3D4C"} />;
            })}
            {[0, 1, 2, 3, 4, 5].map((q) => {
              const y = 528 - q * 84, ap = eOut((t - tIn - 0.1 - q * 0.03) / 0.3);
              return <g key={q} opacity={ap}><path d={`M462 ${y}H${462 + 400 * ap}`} stroke={q === 0 ? "#4A4D5C" : LINEA} strokeWidth={1.2} /><Num x={452} y={y + 4} s={String(q * 2)} size={12} al="end" /></g>;
            })}
            {[1, 2, 3, 4, 5, 6, 7].map((q) => <Num key={q} x={462 + (q - 1) * 64} y={552} s={String(q)} size={12} al="middle" color={q <= 1 + 6 * dib ? C.grisClaro : C.gris} />)}
          </g>
          <path d={dPoli(bez([462, 500], [600, 492], [720, 470], [846, 440], 20))} fill="none" stroke="#6F7282" strokeWidth={2} strokeDasharray="6 6" opacity={k * 0.8} />
          <clipPath id={cl}><rect x={462} y={60} width={Math.max(0, punta[0] - 462)} height={480} /></clipPath>
          <linearGradient id={`g${cl}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={C.naranja} stopOpacity={0.32} /><stop offset="1" stopColor={C.naranja} stopOpacity={0} /></linearGradient>
          {dib > 0 && <path d={`${dPoli(CURVA)}L846 528L462 528Z`} fill={`url(#g${cl})`} clipPath={`url(#${cl})`} />}
          <TrazoLuz pts={CURVA} t0={tCurva} dur={0.45} w={3.5} k={0.9} />
          {t > tCurva + 0.45 && (
            <>
              <circle cx={846} cy={112} r={7} fill={C.naranja} />
              <circle cx={846} cy={112} r={10 + 26 * (((t - tCurva) * 1.6) % 1)} fill="none" stroke={C.naranja} strokeWidth={2} opacity={0.8 * (1 - (((t - tCurva) * 1.6) % 1))} />
            </>
          )}
        </Svg>
      </Capa>
      <Fig o={o} x={-450} y={406} s={fig} op={k} filtro={filtro} />
    </>
  );
};

// =====================================================================================
// HOJA chica (guion) y LÍNEA DE TIEMPO chica: el sistema de fondo de E14. luz = de 0 (apagado) a 1 (encendido).
// =====================================================================================
export const HojaMini: React.FC<PO & {tIn: number; luz: number}> = ({t, o, filtro, tIn, luz, flash = 0}) => {
  const ent = entra(t, tIn, 0.42);
  if (ent <= 0) return null;
  const W = 380, H = 500;
  const ren = Array.from({length: 15}, (_, q) => ({y: 70 + q * 26 + Math.floor(q / 5) * 20, w: q % 5 === 0 ? 130 : 180 + rnd(q * 7) * 120, enc: q % 5 === 0}));
  return (
    <>
      <Capa o={o} x={-W / 2 - 16} y={-H / 2 - 12} z={-20} w={W} h={H} extra={bisagra(H, 80 * (1 - ent))} filtro={filtro} op={clamp01(ent * 3)}>
        <div style={{position: "absolute", inset: 0, background: "#8E8A83", transform: "rotate(-3deg)"}} />
      </Capa>
      <Capa o={o} x={-W / 2} y={-H / 2} w={W} h={H} extra={bisagra(H, 80 * (1 - ent))} filtro={filtro} op={clamp01(ent * 3)}>
        <div style={{position: "absolute", inset: 0, background: `linear-gradient(100deg, #EFEBE4 0%, ${PAPEL} 55%, #C9C4BC 100%)`, filter: `brightness(${0.55 + 0.45 * luz})`}} />
        <Svg w={W} h={H}>
          {ren.map((r, q) => {
            const u = clamp01((t - tIn - 0.2 - q * 0.05) / 0.12);
            return <rect key={q} x={r.enc ? 36 : 56} y={r.y} width={r.w * u} height={r.enc ? 10 : 7} rx={1} fill={r.enc ? TINTA : TINTA2} opacity={0.55 + 0.45 * luz} />;
          })}
          {luz > 0.02 && <rect x={30} y={62} width={150 * luz} height={22} fill={C.naranja} opacity={0.3 * luz} />}
        </Svg>
        <Destello op={flash} />
      </Capa>
    </>
  );
};
export const LineaMini: React.FC<PO & {tIn: number; luz: number}> = ({t, o, filtro, tIn, luz, flash = 0}) => {
  const ent = entra(t, tIn, 0.42);
  if (ent <= 0) return null;
  const W = 640, H = 330;
  const ph = 90 + ((t - tIn) * 120) % 520;
  const clips = [[0, 140, 0], [146, 120, 1], [272, 170, 0], [448, 100, 1], [10, 200, 2], [300, 160, 2]];
  return (
    <Capa o={o} x={-W / 2} y={-H / 2} w={W} h={H} extra={bisagra(H, 80 * (1 - ent))} filtro={filtro} op={clamp01(ent * 3)}>
      <Marco w={W} h={H} k={eOut((t - tIn) / 0.3)} flash={flash} />
      <Svg w={W} h={H}>
        {[0, 1, 2].map((q) => <circle key={q} cx={20 + q * 16} cy={18} r={4.5} fill={q === 0 ? "#4A4D5C" : "#2E3140"} />)}
        <path d={`M0 32H${W}M70 32V${H - 20}`} stroke={LINEA} strokeWidth={1.2} />
        {Array.from({length: 18}, (_, q) => <path key={q} d={`M${80 + q * 30} 56v${q % 5 === 0 ? -10 : -5}`} stroke={C.gris} strokeWidth={1.2} />)}
        {clips.map(([x, w, p], q) => {
          const a = res((t - tIn - 0.15 - q * 0.04) / 0.3);
          const y = [80, 150, 230][p], hh = p === 2 ? 50 : 60;
          return <rect key={q} x={80 + x + 120 * (1 - a)} y={y} width={w} height={hh} rx={5} opacity={clamp01(a * 2)}
            fill={p === 2 ? "#2A2D39" : p === 1 ? "#30333F" : "#262935"} stroke={q === 2 && luz > 0.5 ? C.naranja : "#454858"} strokeWidth={1.3} />;
        })}
        {Array.from({length: 60}, (_, q) => {
          const hh = (3 + 18 * Math.abs(Math.sin(q * 0.5) * Math.sin(q * 0.13 + 1))) * (0.6 + 0.4 * luz);
          return <rect key={q} x={90 + q * 8.5} y={255 - hh / 2} width={3} height={hh} fill={80 + q * 8.5 < ph ? "#D9DAE2" : "#5E6172"} />;
        })}
        <path d={`M${ph} 56V${H - 30}`} stroke={C.naranja} strokeWidth={2} opacity={0.4 + 0.6 * luz} />
        <path d={`M${ph - 8} 36h16v10l-8 9l-8-9z`} fill={C.naranja} opacity={0.4 + 0.6 * luz} />
      </Svg>
    </Capa>
  );
};
