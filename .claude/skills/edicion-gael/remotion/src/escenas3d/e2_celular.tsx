// Celular 9:16 con un reel corriendo (E2 y E12 usan el mismo dibujo). Sin letras ni números: subtítulos en barras,
// íconos dibujados. El reel avanza con `tr` (tiempo del reel, lo maneja la escena: más rápido en E12).
import React from "react";
import {C, clamp01} from "../sis";
import {BORDE, Capa, Destello, Obj, Svg, rnd} from "../kit3d";

export const CW = 360, CH = 640;
type P = {tr: number; m: number; prog: number; nar?: number; play?: number; like?: number; ap?: number};
export const Pantalla: React.FC<P> = ({tr, m, prog, nar = 0, play = 0, like = 0, ap = 1}) => {
  const bob = Math.sin(tr * 7 + m) * 5, giro = Math.sin(tr * 3.1 + m * 2) * 4;
  const boca = 2 + 6 * Math.abs(Math.sin(tr * 15 + m));
  const k = Math.floor(tr * 3.2 + m * 5);
  const s1 = 120 + 150 * rnd(k + m * 11), s2 = 80 + 120 * rnd(k * 3 + 7 + m);
  const piel = ["#8D90A0", "#9A9DAC", "#858899"][m % 3];
  const corazon = "M0 7C-9 -5 -20 3 -11 13L0 23L11 13C20 3 9 -5 0 7Z";
  const lk = clamp01(like);
  return (
    <Svg w={CW} h={CH}>
      <defs>
        <linearGradient id={`pg${m}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#30333F" /><stop offset="1" stopColor="#1A1C25" /></linearGradient>
        <clipPath id={`pc${m}`}><rect x={12} y={12} width={CW - 24} height={CH - 24} rx={34} /></clipPath>
      </defs>
      <rect x={1} y={1} width={CW - 2} height={CH - 2} rx={44} fill="#0D0E14" stroke={BORDE} strokeWidth={2} />
      <g clipPath={`url(#pc${m})`} opacity={ap}>
        <rect x={12} y={12} width={CW - 24} height={CH - 24} fill={`url(#pg${m})`} />
        {/* fondo del reel: una ventana y una planta, que se corren con la cámara del reel */}
        <rect x={40 + giro * 2} y={90} width={110} height={150} rx={6} fill="#3A3D4C" opacity={0.6} />
        <path d={`M${270 + giro} 300q-30 -60 0 -110q30 50 0 110z`} fill="#3E4250" />
        <g transform={`translate(${giro} ${bob}) rotate(${giro * 0.6} 180 300)`}>
          <path d="M40 640L40 520Q60 410 180 400Q300 410 320 520L320 640Z" fill="#5E6170" />
          <path d="M150 360h60v52h-60z" fill={piel} opacity={0.85} />
          <ellipse cx={180} cy={292} rx={60} ry={70} fill={piel} />
          <path d="M120 270q10 -70 60 -72q52 2 62 72q-20 -40 -62 -40q-40 0 -60 40z" fill="#3A3D4C" />
          <ellipse cx={180} cy={326} rx={14} ry={boca / 2} fill="#2A2C36" />
        </g>
        {/* subtítulos: barras que cambian de largo */}
        <rect x={180 - s1 / 2} y={448} width={s1} height={16} rx={4} fill={C.blanco} opacity={0.92} />
        <rect x={180 - s2 / 2} y={472} width={s2} height={16} rx={4} fill={C.blanco} opacity={0.92} />
        {/* íconos de la derecha */}
        <g transform={`translate(312 ${372}) scale(${1 + 0.5 * Math.sin(Math.PI * clamp01(like * 1.0))})`}>
          <path d={corazon} fill={lk > 0 ? C.naranja : "none"} stroke={lk > 0 ? C.naranja : "#C3C5D0"} strokeWidth={2.4} />
        </g>
        <g transform="translate(312 440)"><circle r={13} fill="none" stroke="#C3C5D0" strokeWidth={2.4} /><path d="M-9 8l-5 9l11-4" fill="#C3C5D0" /></g>
        <path d="M300 506l24 -12l-24 -12v8q-18 2 -22 18q8 -8 22 -8z" fill="#C3C5D0" />
        {/* texto de la publicación: barras */}
        <circle cx={44} cy={548} r={12} fill="#6F7282" />
        <rect x={64} y={542} width={110} height={10} rx={3} fill="#C3C5D0" />
        <rect x={34} y={570} width={230} height={8} rx={3} fill="#8A8D9C" />
        <rect x={34} y={586} width={160} height={8} rx={3} fill="#4A4D5C" />
        {/* barra de progreso */}
        <rect x={12} y={612} width={CW - 24} height={5} fill="#3A3D4C" />
        <rect x={12} y={612} width={(CW - 24) * clamp01(prog)} height={5} fill={nar > 0 ? C.naranja : C.blanco}
          style={{filter: nar > 0 ? "drop-shadow(0 0 6px rgba(248,96,21,0.8))" : undefined}} />
        {play > 0.01 && (
          <g opacity={play} transform={`translate(180 300) scale(${0.8 + 0.2 * play})`}>
            <circle r={46} fill="rgba(12,12,17,0.55)" stroke="#C3C5D0" strokeWidth={2} />
            <path d="M-14 -22L24 0L-14 22Z" fill={C.blanco} />
          </g>
        )}
      </g>
      <rect x={140} y={24} width={80} height={20} rx={10} fill="#0D0E14" />
    </Svg>
  );
};

// celular parado: espalda (grosor) a z -14, pantalla a z 0, íconos de luz al frente. extra = bisagra o rebote.
export const Celular: React.FC<P & {t: number; o: Obj; x?: number; y?: number; z?: number; extra?: string; filtro?: string; op?: number; flash?: number}> = (p) => {
  const {o, x = -CW / 2, y = -CH / 2, z = 0, extra, filtro, op = 1, flash = 0} = p;
  return (
    <>
      <Capa o={o} x={x + 6} y={y + 6} z={z - 14} w={CW - 12} h={CH - 12} extra={extra} filtro={filtro} op={op}>
        <div style={{position: "absolute", inset: 0, borderRadius: 40, background: "#07080C", border: "2px solid #23252F"}} />
      </Capa>
      <Capa o={o} x={x} y={y} z={z} w={CW} h={CH} extra={extra} filtro={filtro} op={op}>
        <div style={{position: "absolute", inset: 0, borderRadius: 44, boxShadow: `0 0 ${30 + 30 * flash}px rgba(0,0,0,0.6)`}} />
        <Pantalla {...p} />
        {flash > 0.01 && <div style={{position: "absolute", inset: 0, borderRadius: 44, overflow: "hidden"}}><Destello op={flash} /></div>}
      </Capa>
    </>
  );
};
