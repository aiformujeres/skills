import React from "react";
import {C, FAM_T, FAM_X, FT, FX, PESO_T, T, clamp, eOut, entra, miles, pulso} from "../anim";
import {ajustar, ancho} from "../medir";
import type {Area, Grafico} from "../tipos";
import {Pildora} from "./Piezas";

// Barras por periodo, armadas con pasos sincronizados con la voz. Sirve para "numeros que crecen" (solo pasos base)
// y para mostrar como se apila algo (base + extra, arrastre del periodo anterior).
// Pasos: foco (resalta el periodo), base (crece contando; "arrastre" = parte que viene del periodo anterior),
// tasa (pildora), extra (segmento en acento), total (numero arriba), tachado (valor que ya no es), llave (sobre que base
// se aplica, con texto), pulso (resalta "base" o "extra").
type Paso = {tipo: string; periodo: number; f: number; valor?: number; arrastre?: number; etiqueta?: string; texto?: string; parte?: string};
type G = {periodos: number; etiquetas?: string[]; etiqueta_periodo?: string; max: number; pasos: Paso[];
  leyenda?: {base?: string; extra?: string; arrastre?: string}; prefijo?: string; sufijo?: string};

// linea punteada que se dibuja de a poco (mascara con un trazo continuo)
const Punteada: React.FC<{id: string; d: string; a: number; punta: [number, number, number]}> = ({id, d, a, punta}) => {
  const [px, py, ang] = punta;
  return (
    <g opacity={a > 0 ? 1 : 0}>
      <mask id={id} maskUnits="userSpaceOnUse" x={0} y={0} width={1920} height={1080}>
        <path d={d} fill="none" stroke="#fff" strokeWidth={12} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - a} />
      </mask>
      <path d={d} fill="none" stroke={C.acento} strokeWidth={3.4} strokeLinecap="round" strokeDasharray="0.5 10" mask={`url(#${id})`} />
      {a > 0.9 && (
        <path d="M-11 -8 L0 0 L-11 8" fill="none" stroke={C.acento} strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round"
          transform={`translate(${px} ${py}) rotate(${ang})`} opacity={(a - 0.9) / 0.1} />
      )}
    </g>
  );
};

export const Barras: React.FC<{g: Grafico; f: number; A: Area}> = ({g: gg, f, A}) => {
  const g = gg as unknown as G;
  const N = g.periodos;
  const LEY = g.leyenda ? 52 : 0, ARRIBA = 170, ETQ = 70;
  const Y0 = A.y + A.h - ETQ;
  const HMAX = Math.max(120, Y0 - (A.y + LEY + ARRIBA));
  const CW = A.w / N;
  const BW = Math.min(CW * 0.62, 176);
  const k = HMAX / g.max;
  const cx = (i: number) => A.x + (i - 0.5) * CW;
  const fmt = (v: number) => `${g.prefijo ?? ""}${miles(v)}${g.sufijo ?? ""}`;
  const paso = (tipo: string, i: number) => g.pasos.find((s) => s.tipo === tipo && s.periodo === i);
  const pulsos = (parte: string, i: number) =>
    g.pasos.filter((s) => s.tipo === "pulso" && s.periodo === i && s.parte === parte).reduce((m, s) => Math.max(m, pulso(f, s.f)), 0);
  const focos = g.pasos.filter((s) => s.tipo === "foco").sort((a, b) => a.f - b.f);
  const llave = g.pasos.find((s) => s.tipo === "llave");
  const etiqueta = (i: number) => g.etiquetas?.[i - 1] ?? `${g.etiqueta_periodo ?? ""} ${i}`.trim();
  // tamaños medidos: el numero de adentro tiene que entrar en la barra
  const bases = g.pasos.filter((s) => s.tipo === "base").map((s) => s.etiqueta ?? fmt((s.valor ?? 0) + (s.arrastre ?? 0)));
  const tamIn = ajustar(bases.length ? bases : ["0"], BW - 16, {familia: FAM_T, peso: PESO_T}, 48, T.secundario_min);
  const tamTot = ajustar(g.pasos.filter((s) => s.tipo === "total").map((s) => fmt(s.valor ?? 0)).concat(["0"]), CW - 10,
    {familia: FAM_T, peso: PESO_T}, 62, T.secundario + 4);
  const tamEt = ajustar(Array.from({length: N}, (_, j) => etiqueta(j + 1)), CW - 12, {familia: FAM_X, peso: 700, mayus: true, espaciado: 2},
    T.etiqueta, 22);
  const f0 = Math.min(...g.pasos.map((s) => s.f), Infinity) - 18;
  const linea = eOut((f - f0) / 22);

  const per = Array.from({length: N}, (_, j) => {
    const i = j + 1;
    const b = paso("base", i), e = paso("extra", i), t = paso("tasa", i), tt = paso("total", i), tc = paso("tachado", i);
    const gr = b && f >= b.f ? eOut((f - b.f) / 20) : 0;
    const hb = (b?.valor ?? 0) * k * gr, ha = (b?.arrastre ?? 0) * k * gr;
    const he = e && f >= e.f ? (e.valor ?? 0) * k * eOut((f - e.f) / 14) : 0;
    const fo = focos.findIndex((s) => s.periodo === i);
    const on = fo < 0 ? 0 : entra(f, focos[fo].f, 14) * (1 - entra(f, focos[fo + 1]?.f, 14));
    const visto = (fo >= 0 && f >= focos[fo].f) || (b !== undefined && f >= b.f);
    return {i, b, e, t, tt, tc, gr, hb, ha, he, on, visto, x: cx(i)};
  });

  const leyenda = g.leyenda ? [
    {color: C.tinta, texto: g.leyenda.base, f: g.pasos.find((s) => s.tipo === "base")?.f},
    {color: C.acento, texto: g.leyenda.extra, f: g.pasos.find((s) => s.tipo === "extra")?.f},
    {color: C.acento_suave, texto: g.leyenda.arrastre, f: g.pasos.find((s) => s.tipo === "base" && s.arrastre)?.f},
  ].filter((l) => l.f !== undefined && l.texto) : [];

  return (
    <>
      {/* columna de fondo del periodo en foco */}
      {per.map((p) => p.on > 0.001 && (
        <div key={`c${p.i}`} style={{position: "absolute", left: p.x - CW / 2 + 8, width: CW - 16, top: Y0 - HMAX - ARRIBA + 20,
          height: HMAX + ARRIBA - 20 + ETQ - 4, borderRadius: 20, background: C.acento, opacity: 0.06 * p.on}} />
      ))}

      <svg width={1920} height={1080} style={{position: "absolute", left: 0, top: 0}}>
        {/* casilleros vacios (punteados) hasta que crece su barra */}
        {per.map((p) => {
          const ap = entra(f, f0 + 6 + p.i * 3, 14);
          const lleno = p.b ? entra(f, p.tc?.f ?? p.b.f, 10) : 0;
          const o = ap * (1 - lleno) * (p.b || p.tc ? 0.55 : 0.32);
          return o > 0.001 && (
            <rect key={`s${p.i}`} x={p.x - BW / 2} y={Y0 - HMAX} width={BW} height={HMAX} rx={12} fill="none"
              stroke={C.tenue} strokeWidth={2.4} strokeDasharray="7 10" opacity={o} />
          );
        })}
        {/* fantasma tachado */}
        {per.map((p) => {
          if (!p.tc) return null;
          const a = entra(f, p.tc.f, 12) * (1 - entra(f, p.b?.f, 8));
          if (a <= 0.001) return null;
          const h = Number((p.tc.texto ?? "0").replace(/\D/g, "")) * k;
          return (
            <rect key={`g${p.i}`} x={p.x - BW / 2} y={Y0 - h} width={BW} height={h} rx={12} fill={C.tinta} fillOpacity={0.06}
              stroke={C.tenue} strokeWidth={2.4} strokeDasharray="7 10" opacity={a} />
          );
        })}
        <line x1={A.x} y1={Y0} x2={A.x + A.w * linea} y2={Y0} stroke={C.tinta} strokeOpacity={0.35} strokeWidth={2.4} />
        {/* flecha del total anterior a la base que lo arrastra */}
        {per.map((p) => {
          if (!p.b?.arrastre || p.i < 2) return null;
          const prev = per[p.i - 2];
          const a = eOut((f - (p.b.f - 8)) / 18) * (1 - Math.max(entra(f, p.t?.f, 12), entra(f, p.e?.f, 12)));  // se va al entrar la tasa o el +extra (la punta lo tapaba)
          if (a <= 0.001) return null;
          const yTot = Y0 - (prev.hb + prev.ha + prev.he) - tamTot - 70;
          const x1 = prev.x + BW * 0.55, x2 = p.x, y2 = Y0 - ((p.b.valor ?? 0) + p.b.arrastre) * k - 18;
          const d = `M${x1} ${yTot} C${x1 + 80} ${yTot - 50}, ${x2} ${yTot - 46}, ${x2} ${y2}`;
          return <Punteada key={`a${p.i}`} id={`arr${p.i}`} d={d} a={a} punta={[x2, y2, 90]} />;
        })}
        {/* llave sobre toda la base */}
        {llave && (() => {
          const p = per[llave.periodo - 1];
          const a = eOut((f - llave.f) / 16);
          if (a <= 0.001) return null;
          const x = p.x + BW / 2 + 16, yt = Y0 - p.hb - p.ha, yb = Y0, ym = (yt + yb) / 2;
          const d = `M${x} ${yt} q14 0 14 14 V${ym - 14} q0 14 14 14 q-14 0 -14 14 V${yb - 14} q0 14 -14 14`;
          return <path d={d} fill="none" stroke={C.acento} strokeWidth={3} strokeLinecap="round" strokeLinejoin="round"
            pathLength={1} strokeDasharray={1} strokeDashoffset={1 - a} />;
        })()}
      </svg>

      {/* barras apiladas: base, arrastre, extra */}
      {per.map((p) => {
        const tot = p.hb + p.ha + p.he;
        if (tot < 0.5) return null;
        const pb = pulsos("base", p.i), pe = pulsos("extra", p.i);
        const val = (p.b?.valor ?? 0) + (p.b?.arrastre ?? 0);
        const dentro = p.hb + p.ha > tamIn * 1.8;
        // con arrastre, el numero va debajo de esa franja, en la parte oscura: blanco sobre el verde claro no se lee y,
        // si la franja es finita (1,000 sobre 10,000), quedaba mitad y mitad. Asi todas las barras lo tienen a la misma altura.
        const finoA = p.ha > 0 && p.hb > tamIn * 1.8;
        return (
          <React.Fragment key={`b${p.i}`}>
            <div style={{position: "absolute", left: p.x - BW / 2, top: Y0 - tot, width: BW, height: tot, overflow: "hidden",
              borderRadius: "12px 12px 0 0", display: "flex", flexDirection: "column-reverse", boxShadow: "0 10px 26px rgba(35,39,46,0.10)"}}>
              <div style={{height: p.hb, background: C.tinta, flexShrink: 0}} />
              <div style={{height: p.ha, background: C.acento_suave, flexShrink: 0}} />
              <div style={{height: p.he, background: C.acento, flexShrink: 0}} />
            </div>
            {pb > 0.01 && (
              <div style={{position: "absolute", left: p.x - BW / 2 - 8, top: Y0 - p.hb - p.ha - 8, width: BW + 16,
                height: p.hb + p.ha + 8, borderRadius: "16px 16px 0 0", border: `3px solid ${C.acento}`, borderBottom: "none",
                opacity: pb, boxSizing: "border-box"}} />
            )}
            {pe > 0.01 && (
              <div style={{position: "absolute", left: p.x - BW / 2 - 8, top: Y0 - tot - 8, width: BW + 16, height: p.he + 16,
                borderRadius: 16, border: `3px solid ${C.acento}`, opacity: pe, boxSizing: "border-box"}} />
            )}
            {/* numero: adentro si entra, si no arriba; cuenta mientras crece */}
            {p.b && (
              <div style={{position: "absolute", left: p.x - BW, width: BW * 2, top: dentro ? Y0 - p.hb - (finoA ? 0 : p.ha) + 14 : Y0 - tot - tamIn * 1.25,
                textAlign: "center", fontFamily: FT, fontWeight: PESO_T, fontSize: tamIn, lineHeight: 1,
                color: dentro ? "#fff" : C.tinta, opacity: clamp(p.gr * 3), transform: `scale(${1 + 0.08 * pb})`}}>
                {p.gr > 0.995 ? (p.b.etiqueta ?? fmt(val)) : fmt(val * p.gr)}
              </div>
            )}
          </React.Fragment>
        );
      })}

      {/* textos sobre las barras */}
      {per.map((p) => {
        const tot = p.hb + p.ha + p.he;
        const aT = p.t ? entra(f, p.t.f, 12) * (1 - entra(f, p.e?.f, 10)) : 0;
        const aE = p.e ? entra(f, p.e.f + 4, 12) : 0;
        const aTot = p.tt ? entra(f, p.tt.f, 14) : 0;
        const pe = pulsos("extra", p.i);
        const tc = p.tc ? entra(f, p.tc.f, 12) * (1 - entra(f, p.b?.f, 8)) : 0;
        const hG = p.tc ? Number((p.tc.texto ?? "0").replace(/\D/g, "")) * k : 0;
        const tachar = p.tc ? eOut((f - p.tc.f - 8) / 10) : 0;
        return (
          <React.Fragment key={`t${p.i}`}>
            {aT > 0.001 && <Pildora x={p.x} y={Y0 - p.hb - p.ha - 34} texto={p.t!.texto ?? ""} a={aT} />}
            {aE > 0.001 && (
              <div style={{position: "absolute", left: p.x, top: Y0 - tot - 30, opacity: aE, whiteSpace: "nowrap",
                transform: `translate(-50%, -50%) translateY(${(1 - aE) * 10}px) scale(${1 + 0.1 * pe})`,
                fontFamily: FX, fontWeight: 750, fontSize: T.secundario, color: C.acento}}>+{fmt(p.e!.valor ?? 0)}</div>
            )}
            {aTot > 0.001 && (
              <div style={{position: "absolute", left: p.x, top: Y0 - tot - 54 - tamTot / 2, opacity: aTot, whiteSpace: "nowrap",
                transform: `translate(-50%, -50%) translateY(${(1 - aTot) * 14}px)`,
                fontFamily: FT, fontWeight: PESO_T, fontSize: tamTot, lineHeight: 1, color: C.tinta}}>{fmt(p.tt!.valor ?? 0)}</div>
            )}
            {tc > 0.001 && (
              <div style={{position: "absolute", left: p.x, top: Y0 - hG - 40, opacity: tc, transform: "translate(-50%, -50%)",
                fontFamily: FT, fontWeight: PESO_T, fontSize: tamIn + 6, lineHeight: 1, color: C.tenue, whiteSpace: "nowrap"}}>
                {p.tc!.texto}
                <div style={{position: "absolute", left: -6, top: "52%", height: 4, borderRadius: 2, background: C.tinta,
                  width: `calc(${tachar * 100}% + ${12 * tachar}px)`}} />
              </div>
            )}
          </React.Fragment>
        );
      })}

      {/* texto de la llave */}
      {llave && (() => {
        const p = per[llave.periodo - 1];
        const a = entra(f, llave.f + 8, 12);
        if (a <= 0.001) return null;
        const w = ancho(llave.texto ?? "", {familia: FAM_X, peso: 700, tam: T.secundario}) + 40;
        // del lado donde no hay barra vecina todavia (si no, la pildora la tapa); si los dos estan ocupados, armar.py avisa
        const cabeDer = p.x + BW / 2 + 52 + w <= A.x + A.w + 60, cabeIzq = p.x - BW / 2 - 24 - w >= A.x - 40;
        const libreDer = p.i === N || !per[p.i].visto, libreIzq = p.i === 1 || !per[p.i - 2].visto;
        const der = cabeDer && (libreDer || !(cabeIzq && libreIzq));
        return (
          <div style={{position: "absolute", left: der ? p.x + BW / 2 + 52 : p.x - BW / 2 - 24 - w, top: Y0 - (p.hb + p.ha) / 2,
            opacity: a, transform: `translateY(-50%) translateX(${(1 - a) * (der ? -10 : 10)}px)`, background: C.fondo,
            padding: "10px 20px", borderRadius: 14, border: `2px solid ${C.acento}`, fontFamily: FX, fontWeight: 700,
            fontSize: T.secundario, color: C.acento, whiteSpace: "nowrap"}}>{llave.texto}</div>
        );
      })()}

      {/* etiquetas de los periodos */}
      {per.map((p) => {
        const o = entra(f, f0 + 6 + p.i * 3, 14) * (p.b || p.visto ? 1 : 0.6);
        return (
          <div key={`e${p.i}`} style={{position: "absolute", left: p.x, top: Y0 + 16, transform: "translateX(-50%)", opacity: o, textAlign: "center"}}>
            <div style={{fontFamily: FX, fontWeight: 700, fontSize: tamEt, letterSpacing: 2, whiteSpace: "nowrap",
              color: p.visto ? C.tinta : C.tenue, textTransform: "uppercase"}}>{etiqueta(p.i)}</div>
            <div style={{margin: "8px auto 0", width: 36 * p.on, height: 4, borderRadius: 2, background: C.acento}} />
          </div>
        );
      })}

      {leyenda.length > 0 && (
        <div style={{position: "absolute", left: A.x, width: A.w, top: A.y, display: "flex", gap: 30, justifyContent: "flex-end"}}>
          {leyenda.map((l, i) => (
            <div key={i} style={{display: "flex", alignItems: "center", gap: 10, opacity: entra(f, l.f, 12),
              fontFamily: FX, fontWeight: 600, fontSize: T.secundario_min, color: C.tenue, whiteSpace: "nowrap"}}>
              <div style={{width: 18, height: 18, borderRadius: 5, background: l.color}} />
              {l.texto}
            </div>
          ))}
        </div>
      )}
    </>
  );
};
