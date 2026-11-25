// T1 · piezas propias: íconos que hacen pop (E01), ventana del administrador detrás de la cabeza (E02), tarjetas de
// vidrio gris que vuelan, actúan y giran a su cara violeta (E03-E04) y videollamadas con la onda de la voz (E05).
// Todo por cuadro global (f con decimales), coordenadas de pantalla 1080x1920.
import React from "react";
import {Easing} from "remotion";
import {MONO} from "../../comunes";
import {VidrioT1, GlifoT1} from "./glifos";
import ONDA from "./onda.json";

const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const INOUT = Easing.bezier(0.65, 0, 0.35, 1);
export const cl = (x: number) => Math.min(1, Math.max(0, x));
/** luz LOCAL del gráfico que entra: sube en 2 cuadros y se apaga en ~10 (brillo y halo solo en el gráfico, nunca parejo) */
export const destello = (f: number, e: number, dur = 10) => (f < e ? 0 : OUT(cl((f - e) / 2)) * (1 - cl((f - e - 2) / dur)));

// ───────── E01 · íconos de vidrio (pop 0,6 → 1,08 → 1 en 4 + 2 cuadros) ─────────
const ICONOS = [
  {glifo: "silbato", x: 180, y: 520, gy: 18},
  {glifo: "maletin", x: 900, y: 488, gy: -18},
  {glifo: "playBirrete", x: 905, y: 742, gy: -14},
];

export const Iconos: React.FC<{f: number; entra: number[]; sale: number}> = ({f, entra, sale}) => (
  <>
    {ICONOS.map((ic, i) => {
      const e = entra[i];
      if (f < e || f > sale + 8) return null;
      // vuelta 3 (fluidez): pop en 5 cuadros + asienta en 3, opacidad en 3, salida en 6
      const a = cl((f - e) / 5);
      const k = f < e + 5 ? 0.6 + 0.48 * OUT(a) : 1.08 - 0.08 * INOUT(cl((f - e - 5) / 3));
      const s = cl((f - sale - i * 0.7) / 6);
      const lado = 180;
      const lado2 = ic.x < 540 ? -1 : 1;
      const flota = Math.sin((f - e) / 9 + i * 2) * 7;
      return (
        <div key={i} style={{position: "absolute", left: ic.x - lado / 2 + lado2 * 90 * s * s, top: ic.y - lado / 2 + flota - 30 * s, opacity: cl((f - e) / 3) * (1 - s), filter: `blur(${(1 - a) * 6 + s * 10}px)`, transform: `perspective(900px) rotateY(${ic.gy * (1 - 0.4 * a) + Math.sin(f / 11 + i) * 5}deg) rotateX(7deg) rotateZ(${(1 - a) * -14 * lado2 + Math.sin(f / 14 + i) * 2.5}deg) scale(${k * (1 - 0.55 * s)})`}}>
          <div style={{position: "absolute", left: 18, top: lado + 18, width: lado - 36, height: 26, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(0,0,0,0.55), rgba(0,0,0,0) 70%)", filter: "blur(6px)"}} />
          <VidrioT1 lado={lado} glifo={ic.glifo} />
        </div>
      );
    })}
  </>
);

// ───────── E02 · ventana del administrador (vidrio gris detrás de la cabeza) ─────────
const Campo: React.FC<{f: number; rotulo: string; ancho: number; caret?: boolean}> = ({f, rotulo, ancho, caret}) => (
  <div style={{display: "flex", flexDirection: "column", gap: 8}}>
    <div style={{fontFamily: MONO, fontWeight: 500, fontSize: 15, letterSpacing: "0.2em", color: "rgba(220,220,228,0.7)"}}>{rotulo}</div>
    <div style={{width: ancho, height: 40, borderRadius: 9, border: "1px solid rgba(255,255,255,0.28)", background: "rgba(10,10,14,0.45)", position: "relative"}}>
      {caret ? <div style={{position: "absolute", left: 14, top: 9, width: 2.5, height: 22, background: "#EDEDF2", opacity: Math.floor(f / 7) % 2 === 0 ? 1 : 0}} /> : null}
    </div>
  </div>
);

export const Ventana: React.FC<{f: number; entra: number; enciende: number; sale: number; atras?: number}> = ({f, entra, enciende, sale, atras = 1e9}) => {
  if (f < entra || f > sale + 7) return null;
  const u = OUT(cl((f - entra) / 6));
  const s = cl((f - sale) / 6);
  // vuelta 3 (crítica 3): cuando entran las tarjetas, la ventana retrocede (escala 0,9, 35 %, desenfoque 6 px) en 6 cuadros
  const r = INOUT(cl((f - atras) / 6));
  const on = OUT(cl((f - enciende) / 3));
  const pulso = f >= enciende ? 1 + 0.12 * (1 - cl((f - enciende) / 5)) : 1;
  const pasos = ["CAMPAÑA", "CONJUNTO", "ANUNCIO"];
  const luz = 0.55 + 0.45 * Math.max(destello(f, entra, 12), destello(f, enciende, 8));
  return (
    <div style={{position: "absolute", left: 95, top: 318, width: 890, height: 330, opacity: cl((f - entra) / 3) * (1 - s) * (1 - 0.65 * r), filter: `blur(${s * 14 + 6 * r}px)`, transform: `translateY(${(1 - u) * 40 + s * s * 90 - 14 * r}px) scale(${(0.94 + 0.06 * u) * (1 - 0.1 * s) * (1 - 0.1 * r)})`, transformOrigin: "50% 60%"}}>
      {/* halo propio de la ventana (luz local: se enciende al entrar y al prender BORRADOR) */}
      <div style={{position: "absolute", left: -70, right: -70, top: -60, bottom: -40, borderRadius: 90, background: "radial-gradient(ellipse 60% 55% at 50% 40%, rgba(225,225,245,0.42), rgba(160,150,200,0.12) 55%, rgba(0,0,0,0) 75%)", filter: "blur(18px)", opacity: luz}} />
      <div style={{position: "absolute", inset: 0, borderRadius: 24, overflow: "hidden", background: "linear-gradient(170deg, rgba(132,132,144,0.9) 0%, rgba(78,78,88,0.9) 45%, rgba(46,46,54,0.93) 100%)", border: "1.5px solid rgba(255,255,255,0.9)", boxShadow: `inset 0 2px 0 rgba(255,255,255,0.7), inset 2px 0 0 rgba(255,255,255,0.2), inset 0 -3px 0 rgba(0,0,0,0.35), 0 0 ${30 + 40 * luz}px rgba(235,235,255,${0.16 + 0.24 * luz}), 0 30px 70px rgba(0,0,0,0.6)`}}>
        {/* luz de arriba (como una pantalla prendida) */}
        <div style={{position: "absolute", inset: 0, background: "radial-gradient(ellipse 70% 60% at 50% 0%, rgba(255,255,255,0.22), rgba(255,255,255,0) 70%)"}} />
        {/* brillo que cruza */}
        <div style={{position: "absolute", inset: 0, background: `linear-gradient(110deg, rgba(255,255,255,0) ${((f - entra) * 2.2) % 160 - 40}%, rgba(255,255,255,0.2) ${((f - entra) * 2.2) % 160 - 30}%, rgba(255,255,255,0) ${((f - entra) * 2.2) % 160 - 20}%)`}} />
        {/* barra */}
        <div style={{height: 54, display: "flex", alignItems: "center", gap: 10, padding: "0 22px", borderBottom: "1px solid rgba(255,255,255,0.14)", background: "rgba(255,255,255,0.05)"}}>
          {[0, 1, 2].map((i) => <div key={i} style={{width: 13, height: 13, borderRadius: 7, background: "rgba(205,205,214,0.55)"}} />)}
          <div style={{marginLeft: 18, fontFamily: MONO, fontWeight: 700, fontSize: 22, letterSpacing: "0.18em", color: "#DCDCE2"}}>ADMINISTRADOR DE ANUNCIOS</div>
          <div style={{flex: 1}} />
          <div style={{fontFamily: MONO, fontWeight: 500, fontSize: 15, letterSpacing: "0.2em", color: "rgba(230,230,238,0.6)"}}>NUEVA CAMPAÑA</div>
        </div>
        {/* pasos */}
        <div style={{display: "flex", alignItems: "center", justifyContent: "center", gap: 18, marginTop: 18}}>
          {pasos.map((p, i) => (
            <React.Fragment key={p}>
              {i > 0 ? <div style={{fontFamily: MONO, fontSize: 24, color: "rgba(220,220,228,0.5)"}}>›</div> : null}
              <div style={{display: "flex", alignItems: "center", gap: 10}}>
                <div style={{width: 24, height: 24, borderRadius: 12, border: "2px solid rgba(230,230,236,0.7)", background: i === 0 ? "rgba(230,230,236,0.35)" : "transparent"}} />
                <div style={{fontFamily: MONO, fontWeight: 700, fontSize: 18, letterSpacing: "0.16em", color: i === 0 ? "#EDEDF2" : "rgba(220,220,228,0.6)"}}>{p}</div>
              </div>
            </React.Fragment>
          ))}
        </div>
        {/* campos vacíos a los costados (el pelo tapa el centro) */}
        <div style={{position: "absolute", left: 28, top: 160, display: "flex", flexDirection: "column", gap: 14}}>
          <Campo f={f} rotulo="NOMBRE" ancho={250} caret />
          <Campo f={f + 3} rotulo="PÚBLICO" ancho={210} />
        </div>
        <div style={{position: "absolute", right: 28, top: 160, display: "flex", flexDirection: "column", gap: 14, alignItems: "flex-end"}}>
          <Campo f={f} rotulo="OBJETIVO" ancho={250} />
          <Campo f={f} rotulo="TEXTO" ancho={210} />
        </div>
      </div>
      {/* píldora BORRADOR (el único color) */}
      <div style={{position: "absolute", left: 445, top: 116, transform: `translateX(-50%) scale(${pulso})`, height: 40, padding: "0 20px", borderRadius: 20, display: "flex", alignItems: "center", gap: 10, fontFamily: MONO, fontWeight: 700, fontSize: 18, letterSpacing: "0.16em", whiteSpace: "nowrap", color: on > 0.5 ? "#1B1033" : "rgba(220,220,228,0.55)", background: `rgba(194,167,225,${0.08 + 0.92 * on})`, border: `1px solid rgba(225,210,255,${0.35 + 0.5 * on})`, boxShadow: `0 0 ${26 * on}px rgba(170,130,255,${0.8 * on}), inset 0 1px 0 rgba(255,255,255,${0.6 * on})`}}>
        <div style={{width: 9, height: 9, borderRadius: 5, background: on > 0.5 ? "#4A2A8C" : "rgba(220,220,228,0.5)"}} />
        BORRADOR · SIN PUBLICAR
      </div>
    </div>
  );
};

// ───────── E03-E04 · tarjetas de vidrio gris que vuelan, actúan y giran a violeta ─────────
// Vuelta 3 (crítica 3 + fluidez): ya no se apilan sobre la cabeza. GUION y EDICIÓN a los costados (x 72-337 y 743-1008,
// y 575-875, rotateY ±24° hacia adentro, como 03 26,0 de Tiago); PUBLICAR sola arriba (x 330-750, y 282-442). Se diseñan
// a su tamaño en pantalla con el contenido 30 % más grande (rótulo 26, mano 54, botón 30). Entran en 6 cuadros con
// recorrido (opacidad en 3), flotan ±6 px / ±1,5° (seno de 2,2 s, desfasado), giran a violeta en 8 cuadros (90° en
// 161/164/167, con su nota) y salen a cámara hacia afuera en 6.
const GROSOR = 16;
const caraGris: React.CSSProperties = {position: "absolute", inset: 0, borderRadius: 24, overflow: "hidden", backfaceVisibility: "hidden", background: "linear-gradient(160deg, rgba(118,118,128,0.9) 0%, rgba(70,70,78,0.92) 45%, rgba(40,40,46,0.94) 100%)", border: "1.5px solid rgba(255,255,255,0.88)", boxShadow: "inset 0 2px 0 rgba(255,255,255,0.6), inset 2px 0 0 rgba(255,255,255,0.18), inset 0 -3px 0 rgba(0,0,0,0.4), inset -2px 0 0 rgba(0,0,0,0.25), inset 0 -18px 30px rgba(0,0,0,0.25)"};
const caraVioleta: React.CSSProperties = {position: "absolute", inset: 0, borderRadius: 24, overflow: "hidden", backfaceVisibility: "hidden", transform: `translateZ(${-GROSOR / 2}px) rotateY(180deg)`, background: "linear-gradient(160deg, #3A2490 0%, #1F1350 45%, #120A30 100%)", border: "2px solid rgba(205,185,255,0.95)", boxShadow: "0 0 34px rgba(140,92,255,0.8), inset 0 0 26px rgba(150,110,255,0.4), inset 0 2px 0 rgba(255,255,255,0.4)"};
const SINE = (x: number) => 0.5 - 0.5 * Math.cos(Math.PI * cl(x));

const Rotulo: React.FC<{texto: string; color?: string; punto?: string}> = ({texto, color = "rgba(236,236,242,0.95)", punto = "rgba(236,236,242,0.85)"}) => (
  <div style={{position: "absolute", left: 22, top: 18, display: "flex", alignItems: "center", gap: 11, fontFamily: MONO, fontWeight: 700, fontSize: 26, letterSpacing: "0.2em", color, whiteSpace: "nowrap"}}>
    <div style={{width: 10, height: 10, borderRadius: 5, background: punto}} />
    {texto}
  </div>
);

const Brillo: React.FC<{f: number; i: number}> = ({f, i}) => {
  const p = ((f * 2 + i * 37) % 170) - 45;
  return <div style={{position: "absolute", inset: 0, background: `linear-gradient(115deg, rgba(255,255,255,0) ${p}%, rgba(255,255,255,0.14) ${p + 8}%, rgba(255,255,255,0) ${p + 16}%)`}} />;
};

/** "¿Quieres más clientes?" a mano: se equivoca ("clei"), borra y sigue */
const tipeo = (f: number) => {
  const pasos: [number, string][] = [];
  const base = "¿Quieres más cl";
  for (let i = 1; i <= base.length; i++) pasos.push([88 + (i - 1) * 1.4, base.slice(0, i)]);
  pasos.push([109, base + "e"], [110.4, base + "ei"], [114, base + "e"], [115.5, base]);
  const resto = "ientes?";
  for (let j = 1; j <= resto.length; j++) pasos.push([117 + (j - 1) * 1.3, base + resto.slice(0, j)]);
  let s = "";
  for (const [t, x] of pasos) if (f >= t) s = x;
  return s;
};

const FrenteGuion: React.FC<{f: number}> = ({f}) => {
  const txt = tipeo(f);
  return (
    <div style={caraGris}>
      <Brillo f={f} i={0} />
      <Rotulo texto="GUION" />
      {[0, 1, 2].map((i) => <div key={i} style={{position: "absolute", left: 22, right: 22, top: 132 + i * 58, height: 1, background: "rgba(255,255,255,0.14)"}} />)}
      <div style={{position: "absolute", left: 24, top: 70, width: 222, fontFamily: "Caveat", fontWeight: 700, fontSize: 54, lineHeight: "58px", color: "#F4F4F8"}}>
        {txt}
        <span style={{display: "inline-block", width: 3.5, height: 42, marginLeft: 3, verticalAlign: "-5px", background: "#F4F4F8", opacity: f < 126 || Math.floor(f / 6) % 2 === 0 ? 1 : 0}} />
      </div>
    </div>
  );
};

const FrenteEdicion: React.FC<{f: number; arrastra: number}> = ({f, arrastra}) => {
  const u = INOUT(cl((f - arrastra) / 9));
  const tuerce = OUT(cl((f - arrastra - 8) / 4));
  const cabezal = 26 + ((f * 2.4) % 210);
  return (
    <div style={caraGris}>
      <Brillo f={f} i={1} />
      <Rotulo texto="EDICIÓN" />
      {/* visor */}
      <div style={{position: "absolute", left: 20, top: 64, width: 225, height: 100, borderRadius: 12, background: "linear-gradient(135deg, rgba(150,150,160,0.38), rgba(30,30,36,0.62))", border: "1px solid rgba(255,255,255,0.22)"}}>
        <svg width={225} height={100} style={{position: "absolute", left: 0, top: 0}}><path d="M98 28v44l36-22z" fill="rgba(242,242,247,0.85)" /></svg>
      </div>
      {/* pistas */}
      {[0, 1].map((p) => <div key={p} style={{position: "absolute", left: 20, right: 20, top: 184 + p * 52, height: 40, borderRadius: 8, background: "rgba(0,0,0,0.3)"}} />)}
      <div style={{position: "absolute", left: 150, top: 184, width: 92, height: 40, borderRadius: 8, background: "rgba(200,200,208,0.45)"}} />
      <div style={{position: "absolute", left: 22, top: 236, width: 112, height: 40, borderRadius: 8, background: "rgba(170,170,180,0.42)"}} />
      <div style={{position: "absolute", left: 140, top: 236, width: 103, height: 40, borderRadius: 8, background: "rgba(170,170,180,0.3)"}} />
      {/* hueco que deja el clip y el clip arrastrado que queda torcido */}
      <div style={{position: "absolute", left: 22, top: 184, width: 100, height: 40, borderRadius: 8, border: "2px dashed rgba(255,255,255,0.45)", opacity: u}} />
      <div style={{position: "absolute", left: 22 + 118 * u, top: 184 - 8 * Math.sin(Math.PI * u) + 9 * tuerce, width: 100, height: 40, borderRadius: 8, background: "linear-gradient(180deg, #E6E6EC, #A9A9B3)", boxShadow: `0 ${5 + 10 * Math.sin(Math.PI * u)}px 14px rgba(0,0,0,0.5)`, transform: `rotate(${-8 * tuerce}deg)`}} />
      <div style={{position: "absolute", left: cabezal, top: 176, width: 2.5, height: 108, background: "rgba(255,255,255,0.8)"}} />
    </div>
  );
};

const FrentePublicar: React.FC<{f: number; clic: number}> = ({f, clic}) => {
  const apretado = f >= clic && f < clic + 3 ? 0.93 : 1;
  const gira = f >= clic + 2;
  // ruedita trabada: avanza a tirones y se frena
  const fase = Math.max(0, f - clic - 2);
  const ang = Math.floor(fase / 5) * 45 + 45 * OUT(cl((fase % 5) / 2));
  return (
    <div style={caraGris}>
      <Brillo f={f} i={2} />
      <Rotulo texto="PUBLICAR" />
      <div style={{position: "absolute", left: 210, top: 100, transform: `translate(-50%,-50%) scale(${apretado})`, height: 72, width: 340, borderRadius: 36, display: "flex", alignItems: "center", justifyContent: "center", gap: 16, background: gira ? "rgba(70,70,78,0.9)" : "linear-gradient(180deg, #F2F2F5, #BEBEC6)", border: "1px solid rgba(255,255,255,0.85)", boxShadow: "inset 0 1px 0 #fff, 0 8px 18px rgba(0,0,0,0.5)", fontFamily: MONO, fontWeight: 700, fontSize: 30, letterSpacing: "0.12em", color: gira ? "#DCDCE2" : "#18151F", whiteSpace: "nowrap"}}>
        {gira ? (
          <>
            <div style={{width: 32, height: 32, borderRadius: 16, border: "4px solid rgba(230,230,236,0.25)", borderTopColor: "#ECECF2", transform: `rotate(${ang}deg)`}} />
            PUBLICANDO…
          </>
        ) : (
          "PUBLICAR"
        )}
      </div>
    </div>
  );
};

const Dorso: React.FC<{f: number; i: number; glifo: string; texto: string; horizontal?: boolean}> = ({f, i, glifo, texto, horizontal}) => (
  <div style={caraVioleta}>
    <div style={{position: "absolute", inset: 0, background: "radial-gradient(ellipse 70% 60% at 50% 40%, rgba(150,100,255,0.35), rgba(0,0,0,0) 70%)"}} />
    <Brillo f={f} i={i + 3} />
    <Rotulo texto={texto} color="#E6DAFF" punto="#F08BE6" />
    <div style={{position: "absolute", inset: 0, display: "flex", flexDirection: horizontal ? "row" : "column", alignItems: "center", justifyContent: "center", gap: horizontal ? 24 : 18, paddingTop: horizontal ? 30 : 34}}>
      <VidrioT1 lado={horizontal ? 96 : 132} glifo={glifo} />
      <div style={{height: 48, padding: "0 20px", borderRadius: 24, display: "flex", alignItems: "center", gap: 10, background: "rgba(125,84,250,0.38)", border: "1px solid rgba(215,195,255,0.75)", fontFamily: MONO, fontWeight: 700, fontSize: 22, letterSpacing: "0.18em", color: "#FFFFFF", boxShadow: "0 0 20px rgba(125,84,250,0.65)"}}>
        <GlifoT1 nombre="check" lado={22} trazo={3.2} />
        HECHO
      </div>
    </div>
  </div>
);

type Vuelo = {entra: number; desde: "izq" | "der" | "arriba"; x: number; y: number; w: number; h: number; ry: number; rx: number; rz: number; gira: number; sale: number; tiembla: number; fase: number};

const Tarjeta: React.FC<{f: number; v: Vuelo; frente: React.ReactNode; dorso: React.ReactNode}> = ({f, v, frente, dorso}) => {
  if (f < v.entra || f > v.sale + 7) return null;
  // entrada: 6 cuadros con OUT y recorrido, opacidad en 3, pasada 1,03 que asienta en 4
  const u = OUT(cl((f - v.entra) / 6));
  const asienta = f < v.entra + 6 ? 0.85 + 0.18 * u : 1.03 - 0.03 * INOUT(cl((f - v.entra - 6) / 4));
  const lejos = v.desde === "izq" ? [-420, 60] : v.desde === "der" ? [420, 60] : [0, -240];
  const t = f >= v.tiembla && f < v.tiembla + 3 ? Math.sin((f - v.tiembla) * Math.PI * 2.2) * 6 * (1 - (f - v.tiembla) / 3) : 0;
  // flotación (crítica 7): nunca clavadas; entra de a poco para no sumar velocidad a la llegada
  const fl = cl((f - v.entra - 4) / 8);
  const flY = fl * 6 * Math.sin((2 * Math.PI * (f - v.entra)) / 53 + v.fase);
  const flZ = fl * 1.5 * Math.sin((2 * Math.PI * (f - v.entra)) / 53 + v.fase + 1.3);
  // giro a la cara violeta en 8 cuadros (90° a los 4: ahí suena su nota)
  const ang = 180 * SINE((f - v.gira) / 8);
  const s = cl((f - v.sale) / 6);
  const sOut = OUT(s);
  const rz = v.rz + (1 - u) * v.rz * 2.2 + flZ;
  // salen a cámara pero hacia afuera (no pasan por los ojos)
  const afuera = v.desde === "izq" ? [-300, -30] : v.desde === "der" ? [300, -30] : [0, -170];
  const op = cl((f - v.entra) / 3) * (1 - cl((f - v.sale - 1) / 5));
  return (
    <div style={{position: "absolute", left: v.x, top: v.y, width: v.w, height: v.h, opacity: op, filter: s > 0 ? `blur(${s * 14}px)` : undefined, transform: `translate(${(1 - u) * lejos[0] + t + afuera[0] * sOut}px, ${(1 - u) * lejos[1] + flY + afuera[1] * sOut}px) scale(${asienta * (1 + 0.5 * sOut)})`}}>
      {/* luz local al entrar: halo blanco detrás de la tarjeta */}
      <div style={{position: "absolute", inset: -40, borderRadius: 60, background: "radial-gradient(ellipse, rgba(235,235,250,0.5), rgba(0,0,0,0) 68%)", filter: "blur(10px)", opacity: 0.3 + 0.7 * destello(f, v.entra, 10)}} />
      {/* sombra de contacto */}
      <div style={{position: "absolute", left: "8%", width: "84%", top: v.h + 14, height: 34, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(0,0,0,0.6), rgba(0,0,0,0) 70%)", filter: "blur(8px)", opacity: 1 - s}} />
      {/* halo violeta cuando da la cara de color */}
      <div style={{position: "absolute", inset: -30, borderRadius: 50, background: "radial-gradient(ellipse, rgba(140,92,255,0.5), rgba(0,0,0,0) 70%)", opacity: cl((ang - 90) / 90)}} />
      <div style={{position: "absolute", inset: 0, perspective: 1300}}>
        <div style={{position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `rotateZ(${rz + t * 0.35}deg) rotateX(${v.rx}deg) rotateY(${v.ry + ang}deg)`}}>
          {/* canto: 7 capas entre las dos caras, con filo de luz */}
          {Array.from({length: 7}, (_, i) => (
            <div key={i} style={{position: "absolute", inset: 0, borderRadius: 24, background: i === 0 || i === 6 ? "#9a98a8" : `rgb(${58 + 6 * Math.abs(i - 3)},${54 + 6 * Math.abs(i - 3)},${70 + 8 * Math.abs(i - 3)})`, boxShadow: `0 0 0 1.5px rgba(${ang > 90 ? "190,160,255" : "235,235,245"},0.55)`, transform: `translateZ(${-GROSOR / 2 + ((i + 0.5) * GROSOR) / 7}px)`}} />
          ))}
          <div style={{position: "absolute", inset: 0, transformStyle: "preserve-3d", transform: `translateZ(${GROSOR / 2 + 0.5}px)`}}>{frente}</div>
          {dorso}
          {/* brillo especular sobre la cara de adelante (sigue al giro) */}
          <div style={{position: "absolute", inset: 0, borderRadius: 24, backfaceVisibility: "hidden", transform: `translateZ(${GROSOR / 2 + 1}px)`, background: `linear-gradient(${125 + v.ry * 2}deg, rgba(255,255,255,0.24) 0%, rgba(255,255,255,0) 40%)`, pointerEvents: "none"}} />
        </div>
      </div>
    </div>
  );
};

/** dónde quedan las tarjetas (px de pantalla, antes del rotateY): para el cursor */
export const LUGAR_T = {
  guion: {x: 72, y: 575, w: 265, h: 300},
  edicion: {x: 743, y: 575, w: 265, h: 300},
  publicar: {x: 330, y: 282, w: 420, h: 160},
};

export const Tarjetas: React.FC<{f: number; T: {guion: number; edicion: number; publicar: number; arrastra: number; clicPub: number; tu: number; gira: number[]; salen: number[]}}> = ({f, T}) => {
  const L = LUGAR_T;
  const V: Vuelo[] = [
    {entra: T.guion, desde: "izq", ...L.guion, ry: 24, rx: 4, rz: -3, gira: T.gira[0], sale: T.salen[0], tiembla: T.tu, fase: 0},
    {entra: T.edicion, desde: "der", ...L.edicion, ry: -24, rx: 4, rz: 3, gira: T.gira[1], sale: T.salen[1], tiembla: T.tu, fase: 2.1},
    {entra: T.publicar, desde: "arriba", ...L.publicar, ry: 0, rx: 10, rz: -2, gira: T.gira[2], sale: T.salen[2], tiembla: T.tu, fase: 4.2},
  ];
  return (
    <>
      <Tarjeta f={f} v={V[0]} frente={<FrenteGuion f={f} />} dorso={<Dorso f={f} i={0} glifo="lapiz" texto="GUION" />} />
      <Tarjeta f={f} v={V[1]} frente={<FrenteEdicion f={f} arrastra={T.arrastra} />} dorso={<Dorso f={f} i={1} glifo="tijera" texto="EDICIÓN" />} />
      <Tarjeta f={f} v={V[2]} frente={<FrentePublicar f={f} clic={T.clicPub} />} dorso={<Dorso f={f} i={2} glifo="cohete" texto="PUBLICAR" horizontal />} />
    </>
  );
};

// ───────── E05 · videollamadas (vidrio violeta, avatar, micrófono, onda con la voz) ─────────
// vuelta 2: 1,18 más grandes (260x177 en pantalla; diseño interno en 220x150) y más luz (local, al entrar)
const ESCALA_VC = 1.18;
const VC = [
  {x: 85, y: 664, rotulo: "SESIÓN", tono: ["#F3B7E8", "#B04FC0"]},
  {x: 775, y: 712, rotulo: "MENTORÍA", tono: ["#C9B4FF", "#6B45E0"]},
  {x: 85, y: 860, rotulo: "LLAMADA", tono: ["#B9D4FF", "#5560D8"]},
];

const rms = (f: number) => {
  const i = Math.round((f - ONDA.desde) / ONDA.paso);
  return ONDA.rms[Math.min(ONDA.rms.length - 1, Math.max(0, i))] ?? 0;
};

export const Videollamadas: React.FC<{f: number; entra: number[]; sale: number}> = ({f, entra, sale}) => (
  <>
    {VC.map((c, i) => {
      const e = entra[i];
      if (f < e || f > sale + 7) return null;
      // vuelta 3 (fluidez): entra en 6 cuadros (opacidad en 3, sube 40 px, 0,9 -> 1); sale en 5 y se va del todo en 203
      const u = OUT(cl((f - e) / 6));
      const s = cl((f - sale - i) / 5);
      const flota = Math.sin(f / 10 + i * 2) * 5;
      const luz = 0.5 + 0.5 * destello(f, e, 10);
      // crítica 8: cuando entra CLIENTES (186-192) se corren 60 px afuera y bajan al 45 %, para dejar solo al gigante
      const ab = OUT(cl((f - 186) / 6));
      const lado = c.x < 540 ? -1 : 1;
      return (
        <div key={i} style={{position: "absolute", left: c.x + lado * 60 * ab, top: c.y + (1 - u) * 40 + flota, width: 220, height: 150, opacity: cl((f - e) / 3) * (1 - s) * (1 - 0.55 * ab), filter: s > 0 ? `blur(${s * 10}px)` : undefined, transform: `perspective(900px) rotateY(${c.x < 540 ? 10 : -10}deg) scale(${ESCALA_VC * (0.9 + 0.1 * u) * (1 - 0.15 * s)})`}}>
          <div style={{position: "absolute", inset: -34, borderRadius: 50, background: "radial-gradient(ellipse, rgba(185,150,255,0.55), rgba(0,0,0,0) 68%)", filter: "blur(10px)", opacity: luz}} />
          <div style={{position: "absolute", left: "10%", width: "80%", top: 160, height: 22, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(0,0,0,0.55), rgba(0,0,0,0) 70%)", filter: "blur(6px)"}} />
          <div style={{position: "absolute", inset: 0, borderRadius: 20, overflow: "hidden", background: "linear-gradient(160deg, rgba(92,62,196,0.92) 0%, rgba(48,30,118,0.93) 55%, rgba(24,14,60,0.95) 100%)", border: "1.5px solid rgba(225,210,255,0.95)", boxShadow: `0 0 ${22 + 26 * luz}px rgba(150,105,255,${0.45 + 0.4 * luz}), inset 0 2px 0 rgba(255,255,255,0.55), inset 0 -3px 0 rgba(0,0,0,0.3)`}}>
            <div style={{position: "absolute", inset: 0, background: "radial-gradient(ellipse 80% 70% at 30% 0%, rgba(255,255,255,0.2), rgba(255,255,255,0) 70%)"}} />
            <Brillo f={f} i={i + 6} />
            <div style={{position: "absolute", left: 14, top: 12, fontFamily: MONO, fontWeight: 700, fontSize: 15, letterSpacing: "0.2em", color: "#E6DAFF"}}>{c.rotulo}</div>
            <div style={{position: "absolute", right: 14, top: 14, width: 11, height: 11, borderRadius: 6, background: "#3FE0C8", boxShadow: `0 0 ${8 + 6 * Math.sin(f / 4 + i)}px #3FE0C8`}} />
            {/* avatar */}
            <div style={{position: "absolute", left: 16, top: 48, width: 64, height: 64, borderRadius: 32, overflow: "hidden", background: `linear-gradient(160deg, ${c.tono[0]}, ${c.tono[1]})`, border: "2px solid rgba(255,255,255,0.7)", boxShadow: `0 0 ${10 + 22 * rms(f - i * 3)}px rgba(170,130,255,0.8)`}}>
              <div style={{position: "absolute", left: 21, top: 12, width: 22, height: 22, borderRadius: 11, background: "rgba(255,255,255,0.85)"}} />
              <div style={{position: "absolute", left: 10, top: 38, width: 44, height: 34, borderRadius: "22px 22px 0 0", background: "rgba(255,255,255,0.85)"}} />
            </div>
            {/* micrófono + onda */}
            <div style={{position: "absolute", left: 92, top: 62}}>
              <GlifoT1 nombre="microfono" lado={26} trazo={2.4} color="#E6DAFF" />
            </div>
            <div style={{position: "absolute", left: 124, top: 50, width: 84, height: 50, display: "flex", alignItems: "center", gap: 4}}>
              {Array.from({length: 9}, (_, j) => {
                const a = rms(f - i * 3 - j * 0.9);
                return <div key={j} style={{width: 5, height: 5 + 40 * a * (0.6 + 0.4 * Math.sin(j * 1.7 + i)), borderRadius: 3, background: j % 2 ? "#C9B4FF" : "#F08BE6"}} />;
              })}
            </div>
            <div style={{position: "absolute", left: 16, right: 16, bottom: 14, height: 4, borderRadius: 2, background: "rgba(255,255,255,0.14)"}}>
              <div style={{width: `${30 + ((f - e) * 1.4 + i * 20) % 60}%`, height: 4, borderRadius: 2, background: "linear-gradient(90deg, #8B5CFF, #F08BE6)"}} />
            </div>
          </div>
        </div>
      );
    })}
  </>
);
