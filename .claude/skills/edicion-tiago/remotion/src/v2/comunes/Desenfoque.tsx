// Comunes v2 · Desenfoque de movimiento propio (plan B de la receta 5: HtmlInCanvasMotionBlur pierde en el render las
// imágenes grandes, los degradés y el CSS 3D). N muestras de la escena entre f-obt/2 y f+obt/2 apiladas con opacidad
// 1/(i+1) = promedio exacto. Solo en los tramos de cuadros con movimiento rápido (en los demás, 1 muestra).
// Uso: <Desenfoque f={f} rapido={[[16, 25], [31, 39]]} muestras={8} obturador={0.5}>{(x) => <Escena f={x} />}</Desenfoque>
//   - children recibe un cuadro con decimales: todo lo de adentro tiene que animarse con ese x (no con useCurrentFrame).
//   - los cuadros del crudo se eligen con n4() (Math.round), así las muestras no mezclan dos cuadros de Persona.
//   - costo: 8 muestras = 8 escenas por cuadro; un ThreeCanvas adentro abre 8 contextos WebGL (va, pero es lento).
import React from "react";
import {AbsoluteFill} from "remotion";

export const Desenfoque: React.FC<{f: number; rapido: [number, number][]; muestras?: number; obturador?: number; children: (x: number) => React.ReactNode}> = ({f, rapido, muestras = 8, obturador = 0.5, children}) => {
  const n = rapido.some(([a, b]) => f >= a && f <= b) ? muestras : 1;
  if (n === 1) return <>{children(f)}</>;
  return (
    <>
      {Array.from({length: n}, (_, i) => (
        <AbsoluteFill key={i} style={{opacity: 1 / (i + 1)}}>
          {children(f + ((i + 0.5) / n - 0.5) * obturador)}
        </AbsoluteFill>
      ))}
    </>
  );
};
