// Comunes v2 · Objeto héroe en three con luz real: texto en Anton extruido (cara blanca-lavanda con clearcoat, lados
// violeta metalizado, bisel) bajo una luz blanca que barre (brillo especular que cruza las letras), contraluz magenta y
// violeta y reflejos de un RoomEnvironment. Fondo transparente: se pone encima de cualquier cosa.
// Reglas (remotion-markup/3d.md): ThreeCanvas con width/height, nada de useFrame; todo sale de las props (que salen
// del cuadro). Renderizar con --gl=angle. Dentro de <Desenfoque> cada muestra abre un contexto WebGL: montarlo solo
// cuando se ve.
// Uso: <Heroe3D texto="+50" ancho={560} alto={420} giroY={0.3 * Math.sin(f / 9)} barrido={(f - 40) / 14} entrada={u} />
//   texto: A-Z, ÁÉÍÓÚÑ, 0-9 y + - % $ . , : ! ? # / & y espacio fino \u2009 (anton.typeface.json, v2_prep.py anton3d)
//   giroY / giroX en radianes; barrido 0 -> 1 = la luz blanca va de izquierda a derecha; entrada 0 -> 1 = escala y
//   avance hacia cámara; ocupa = fracción del ancho del lienzo que llena el texto.
import React, {useMemo} from "react";
import {ThreeCanvas} from "@remotion/three";
import {useThree} from "@react-three/fiber";
import * as THREE from "three";
import {Font} from "three/examples/jsm/loaders/FontLoader.js";
import {TextGeometry} from "three/examples/jsm/geometries/TextGeometry.js";
import {RoomEnvironment} from "three/examples/jsm/environments/RoomEnvironment.js";
import tipo from "./anton.typeface.json";

const FUENTE = new Font(tipo as unknown as ConstructorParameters<typeof Font>[0]);
const FOV = 30;
const DIST = 6;

const Texto: React.FC<{texto: string; ancho: number; alto: number; giroY: number; giroX: number; barrido: number; entrada: number; ocupa: number; profundidad: number; cara: string; lado: string}> = ({texto, ancho, alto, giroY, giroX, barrido, entrada, ocupa, profundidad, cara, lado}) => {
  const gl = useThree((s) => s.gl);
  const entorno = useMemo(() => {
    const p = new THREE.PMREMGenerator(gl);
    const t = p.fromScene(new RoomEnvironment(), 0.04).texture;
    p.dispose();
    return t;
  }, [gl]);
  const {geo, k} = useMemo(() => {
    const g = new TextGeometry(texto, {font: FUENTE, size: 1, depth: profundidad, curveSegments: 12, bevelEnabled: true, bevelThickness: 0.045, bevelSize: 0.028, bevelSegments: 6});
    g.center();
    g.computeBoundingBox();
    const b = g.boundingBox!;
    const visibleAlto = 2 * DIST * Math.tan((FOV * Math.PI) / 360);
    const visibleAncho = (visibleAlto * ancho) / alto;
    return {geo: g, k: Math.min((visibleAncho * ocupa) / (b.max.x - b.min.x), (visibleAlto * 0.8) / (b.max.y - b.min.y))};
  }, [texto, ancho, alto, ocupa, profundidad]);
  const mats = useMemo(
    () => [
      new THREE.MeshPhysicalMaterial({color: cara, metalness: 0.3, roughness: 0.14, clearcoat: 1, clearcoatRoughness: 0.05, envMap: entorno, envMapIntensity: 0.75}),
      new THREE.MeshPhysicalMaterial({color: lado, metalness: 0.7, roughness: 0.22, clearcoat: 0.6, envMap: entorno, envMapIntensity: 1.2, emissive: new THREE.Color(lado), emissiveIntensity: 0.12}),
    ],
    [entorno, cara, lado],
  );
  const e = Math.max(0, Math.min(1, entrada));
  const lx = -5 + 10 * barrido;
  return (
    <>
      <ambientLight intensity={0.25} />
      <directionalLight position={[lx, 2.5, 4]} intensity={1.7} color="#ffffff" />
      {/* brillo: luz blanca cerca de la cara que la cruza; en la cara plana deja una mancha especular que viaja */}
      <pointLight position={[lx * 0.55, 0.5, 1.5]} intensity={14} distance={6} color="#ffffff" />
      <pointLight position={[-3.2, -1.2, 2.2]} intensity={38} color="#FF4FD8" />
      <pointLight position={[3.2, 1.4, 2.2]} intensity={38} color="#8B5CFF" />
      <pointLight position={[0, 0, -3]} intensity={25} color="#B48CFF" />
      <mesh geometry={geo} material={mats} scale={k * (0.6 + 0.4 * e)} position={[0, 0, -1.5 * (1 - e)]} rotation={[giroX, giroY, 0]} />
    </>
  );
};

export type Heroe3DProps = {texto: string; ancho: number; alto: number; giroY?: number; giroX?: number; barrido?: number; entrada?: number; ocupa?: number; profundidad?: number; cara?: string; lado?: string; style?: React.CSSProperties};

export const Heroe3D: React.FC<Heroe3DProps> = ({texto, ancho, alto, giroY = 0, giroX = 0, barrido = 0.5, entrada = 1, ocupa = 0.8, profundidad = 0.32, cara = "#E4DAFF", lado = "#7B4DFF", style}) => (
  <ThreeCanvas width={ancho} height={alto} camera={{fov: FOV, position: [0, 0, DIST]}} gl={{antialias: true, alpha: true}} style={style}>
    <Texto texto={texto} ancho={ancho} alto={alto} giroY={giroY} giroX={giroX} barrido={barrido} entrada={entrada} ocupa={ocupa} profundidad={profundidad} cara={cara} lado={lado} />
  </ThreeCanvas>
);
