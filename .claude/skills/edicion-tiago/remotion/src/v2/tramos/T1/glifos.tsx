// T1 · glifos propios (silbato, play con birrete, lápiz, tijera, micrófono) en el mismo trazo que los de comunes
// (24x24, blanco plano) y <VidrioT1>: el Vidrio de comunes con un glifo propio encima (o uno de comunes por nombre).
import React from "react";
import {Glifo, Vidrio} from "../../comunes";

const PROPIOS: Record<string, React.ReactNode> = {
  silbato: [<path key="a" d="M2 7.5h11.5a6.5 6.5 0 1 1-6.1 8.6l-.4-3.6H2z" />, <circle key="b" cx="13.8" cy="14" r="2" />, <path key="c" d="M9.5 7.5V5.2" />, <circle key="d" cx="20" cy="5" r="1.6" />],
  playBirrete: [<rect key="a" x="3" y="10.5" width="18" height="11" rx="2.6" />, <path key="b" d="M10.4 13.4v5.2l4.4-2.6z" />, <path key="c" d="M12 1.8 3.5 5.4 12 9l8.5-3.6z" />, <path key="d" d="M19 6.2v3.4" />],
  lapiz: [<path key="a" d="M21.17 6.81a1 1 0 0 0-3.98-3.99L3.84 16.17a2 2 0 0 0-.5.83l-1.32 4.35a.5.5 0 0 0 .62.62l4.35-1.32a2 2 0 0 0 .83-.5z" />, <path key="b" d="m15 5 4 4" />],
  tijera: [<circle key="a" cx="6" cy="6" r="3" />, <path key="b" d="M8.12 8.12 12 12" />, <path key="c" d="M20 4 8.12 15.88" />, <circle key="d" cx="6" cy="18" r="3" />, <path key="e" d="M14.8 14.8 20 20" />],
  microfono: [<path key="a" d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />, <path key="b" d="M19 10v2a7 7 0 0 1-14 0v-2" />, <path key="c" d="M12 19v3" />],
};

export const GlifoT1: React.FC<{nombre: string; lado: number; trazo?: number; color?: string}> = ({nombre, lado, trazo = 2.1, color = "#FFFFFF"}) =>
  PROPIOS[nombre] ? (
    <svg width={lado} height={lado} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={trazo} strokeLinecap="round" strokeLinejoin="round" style={{display: "block", overflow: "visible"}}>
      {PROPIOS[nombre]}
    </svg>
  ) : (
    <Glifo nombre={nombre} lado={lado} trazo={trazo} color={color} />
  );

export const VidrioT1: React.FC<{lado: number; glifo: string}> = ({lado, glifo}) => (
  <div style={{position: "relative", width: lado, height: lado}}>
    <Vidrio lado={lado} />
    <div style={{position: "absolute", left: lado * 0.23, top: lado * 0.23, filter: `drop-shadow(0 ${lado * 0.012}px ${lado * 0.02}px rgba(35,5,95,0.55))`}}>
      <GlifoT1 nombre={glifo} lado={lado * 0.54} />
    </div>
  </div>
);
