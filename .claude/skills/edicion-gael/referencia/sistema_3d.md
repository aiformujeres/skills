# Sistema 3D (estilo Gael): reglas para cada escena

Aprobado en el 06 del cliente: E5 "esto es increíble... Hacelo" (03/10/26), video entero v5 "perfecto" (04/10/26).
Cada escena muestra objetos REALES del trabajo del cliente (no cajas con palabras) en planos CSS 3D sobre un piso de
grilla en perspectiva. La cámara viaja entre ellos, nada queda quieto, hay chispas, luz local y un sonido por acción.
- Kit: `remotion/src/kit3d.tsx` (más `sis.ts` y `comp.tsx`).
- Ejemplo completo y vara de calidad: `~/.claude/skills/edicion-gael/remotion/src/escenas3d/e5.tsx` (las 14 escenas del 06 quedan en la skill; en un proyecto nuevo
  no se copian).
- Plan de cada escena: `<proyecto>/trabajo/PLAN_3D.md` (modelo: `referencia/plan_3d_06.md`).

## 1. Qué tocás y qué no
- Tocás SOLO `remotion/src/escenas3d/e<n>.tsx` (podés sumar `e<n>_algo.tsx` si el archivo crece) y
  `trabajo/sonidos/e<n>.json`. Trabajás en tu copia del proyecto; se entregan solo esos archivos.
- NO tocás `kit3d.tsx`, `comp.tsx`, `sis.ts`, `Root.tsx`, `VideoEntero.tsx`, `Sueltas.tsx` ni `escenas3d/indice.ts`.
  Los usan las otras escenas en paralelo.
  - Si te falta una pieza, copiala o hacela en tu archivo.
  - Si un corte o una dirección no te sirve, no lo cambies: anotalo como duda.
- Tu archivo exporta `export const E<n>: React.FC<PropsEscena> = (p) => {...}`, con el mismo nombre que el provisorio.

## 2. Tiempo y forma de una escena
- Todo va en SEGUNDOS DE LA VOZ (como E5): `const t = useTiempo(p.ini);`. Tus constantes son segundos absolutos.
- Tu escena dura de `p.ini` a `p.fin`, según la tabla de `indice.ts`. Los cortes son cuadros enteros puestos en los
  silencios de la voz.
- Esqueleto (igual que E5):
  ```tsx
  const Mundo: React.FC<{t: number}> = ({t}) => {        // la escena entera a tiempo t, SIN fondo
    const c = camara(t);                                   // camFases(FASES, t)
    return (<AbsoluteFill>
      <svg width={1080} height={1920} style={{position: "absolute", left: 0, top: 0}}>
        <Piso c={c} t={t} marcas={[{o: OA, t: 20.1}]} /> <Sombras c={c} items={cuerpos} /> {/* cables, trazos */}
      </svg>
      <Escenario c={c}> <Capa o={OA} x={-270} y={-220} w={540} h={700} filtro={dof(c, OA)}>...</Capa> </Escenario>
      {/* texto de pantalla (no anclado), dentro de la zona */}
    </AbsoluteFill>);
  };
  export const E7: React.FC<PropsEscena> = (p) => {
    const t = useTiempo(p.ini);
    return <Escena3D {...p} t={t} mundo={(tc) => <Mundo t={tc} />} mov={(tc) => movDe(camara, objetos, tc)} />;
  };
  ```
- `Escena3D` se ocupa de esto:
  - el fondo (`Fondo3D`);
  - las copias para el desenfoque de movimiento (K = ceil(px por cuadro / 14), hasta 9);
  - la doble imagen en `lighten`, que aparece de a poco desde 80 px por cuadro;
  - la viñeta;
  - un empuje lento constante del 4 % a lo largo de la escena (`DERIVA`);
  - el contexto de tiempo para `Chispa`, `TrazoLuz`, `ChispaViaje` y `Cursor`.

  Vos pasás `mov` (con `movDe`) para que los viajes se borroneen.

## 3. Paso entre escenas (lo hace `VideoEntero.tsx`)
- En el video entero NO hay corte seco: durante el paso, las dos escenas se ven juntas, una al lado de la otra, como
  dos lugares del mismo mundo. La cámara las recorre con una curva seno, que arranca y frena en 0.
- La dirección de cada paso está en `indice.ts`: `izq`, `der`, `arriba` y `abajo` indican hacia dónde se mueve el
  CONTENIDO.
  - Laterales: 16 cuadros. Verticales: 20.
  - `adentro`: la siguiente nace del centro con un zoom x4. `afuera`: la anterior se achica dentro de la siguiente.
    Ambos duran 16 cuadros.
- Costura con un fundido de 70 px. Fuera de su tiempo, cada escena queda quieta en su primer o último cuadro. En el
  video entero, las escenas reciben `entra/sale = "nada"` y hay una sola viñeta encima de todo.
- Para vos, eso significa:
  - Tu primer cuadro y tu último cuadro se ven enteros al lado de la vecina: tienen que estar armados, con algo en
    movimiento y nada a medio aparecer.
  - Tu cámara puede acompañar la dirección del paso en tus primeros y últimos ~8 cuadros, nunca ir en contra. Para un
    `adentro`, terminar empujando hacia el centro de la zona (E4 hace eso con un marco que se enciende).
- `E<n>solo` sigue usando la entrada y la salida propias del kit (viaje de 9 cuadros con desenfoque, `TRANS`). Sirve
  para mirar la escena suelta, no es lo que se entrega.
- Si una escena tiene un fondo que cambia (la pantalla naranja de E10), la viñeta global se baja con `VINETA_BAJA`
  en `indice.ts` (en el 06: `{desde: 29.5, hasta: 31.3, k: 0.7}`, queda al 30 %). Eso lo hace quien junta, no el
  agente de escena: el agente lo pide en su nota.

## 4. Cámara
- **Órbita:** se define con objetivo, distancia `D`, giro, inclinación, alabeo y lente `P` (`Cam`).
  - `camA(obj, D, yaw, pitch, roll, dy)` mira a un objeto.
  - Tramos con `camFases(FASES, t)`: los viajes usan `eViaje` (potencia 2,2, suave) con `giro`, `bache` y `alabeo`, que
    suben y bajan en el medio. Entre viajes va una deriva lineal `(x) => x`.
  - Golpe: `c.ty += sacudon(t, t0)`, que ya viene al 25 % y suave. No sumar sacudones propios.
- **Visita a un objeto:**
  - D ≈ 1450-1500 con P = 1500: el plano se ve a escala ~1.
  - Giro de cámara más giro del plano ≈ 20° en total: se lee el 3D sin perder el texto.
  - Inclinación 6-7°.
  - Deriva durante la visita: ~3 % de D y ~2° de giro.
  - Ejemplo de E5: `CG0 = camA(OG, 1500, 5, 6, 0, -25)`, `CG1 = camA(OG, 1450, 7, 6.6, 0, -25)`.
- **Viaje entre objetos:**
  - Dura 8-10 cuadros (0,27-0,33 s), nunca menos, con `eViaje`, `giro` -15, `bache` 0,2-0,7 y `alabeo` ±2,5-3.
    En el 06 aprobado duraban eso. Lo que los volvió fluidos fue la curva de `eViaje` (potencia 2,2; en v4 era 3,5).
  - Que el objeto que se deja no pase pegado a la cámara, porque queda un manchón: abrí la trayectoria u oscurecelo.
    E5 baja la hoja a brillo 0,4 en el viaje.
- **Plano general o revelación:** 0,6-1 s con `eLargo` y una lente más larga. En E5, `P` pasa de 1500 a 4418 y `D` llega
  a 8820.
- **Objetos en escalera hacia el fondo:**
  - En E5: guion (-60, 0, 0), video (700, -160, -1250), campaña (-60, -320, -2500).
  - Piso en y = 640 (`FY`). Planos de 540-900 px de ancho.
- **Profundidad:** cada `Capa` lleva `filtro={dof(c, obj)}`. Lo de atrás se desenfoca y oscurece apenas; lo que pasa más
  cerca que el foco, fuerte.

## 5. Objetos y planos
- `Capa` es un plano anclado a un objeto, con estos datos: `o`, posición local x/y/z, tamaño, `extra` (transform local)
  y `op`.
  - Varias capas del mismo objeto a z 0, 6, 14 y 50 dan relieve.
  - En E5: panel; clips a z 6; cabezal y navaja a z 14; cursor a z 50; rótulo a z 40; hojas de atrás a z -22 y -44.
- **Entrada de un objeto:** se levanta del piso con `bisagra(h, ang)` y `entra(t, t0, 0.42)`, una llegada suave SIN
  rebote. El rebote de v4 se sacó por acelerado.
  - Los bordes se dibujan con `strokeDashoffset`.
  - Los elementos entran de a uno, con 0,045 s entre cada uno.
- **Cada objeto tiene un PROCESO que se ve hacer.** En E5: la hoja se tipea, la navaja corta, el cursor prende
  interruptores y arrastra un deslizador, la curva sube.
  - Las interfaces no llevan letras: sus rótulos son barras grises (`#8A8D9C`, `#4A4D5C`).
  - Los íconos son dibujados (play, parlante, tilde).
- Debajo de cada objeto van tres cosas:
  - sombra y líneas de caída (`Sombras`, `Cuerpo`);
  - una marca con coordenadas en el piso (`Piso marcas`);
  - "fig. 0N" en mono 16 gris (`Num`).
- **Colores de objetos:** papel `PAPEL`, tinta `TINTA`/`TINTA2`, paneles `PANEL` con borde `BORDE` y líneas `LINEA`.
- Un objeto que vuelve en otra escena usa el mismo dibujo, en un archivo compartido `e<n>_<objeto>.tsx`. En el 06:
  `e2_celular`, `e3_objetos`, `e6_pantallas` y `e13_obj`.

## 6. Palabras (cómo entra cada una)
- Solo palabras que dice la voz, en el orden en que las dice.
  - Cada una entra con su palabra, 2 cuadros antes de sonar. Nunca entra lo que viene.
  - Va en naranja mientras suena (hasta su fin, mínimo 0,2 s; `nar`), después en blanco.
- **Palabra anclada a su objeto:** `Rotulo` en una Capa del objeto, 40 px delante. Ejemplo de E5:
  `<Capa o={o} x={-390} y={-470} z={40} w={900} h={260} op={rot}><Rotulo t={t} ws={WG} n={NG} cursorHasta={10.57} /></Capa>`.
- **Verbo y palabras chicas:** `Verbo`, mono 500, 50 px, tecleado letra a letra con cursor naranja.
- **Sustantivo o palabra clave:** `Sust`, Archivo 900 wdth 112, 120 px (84-160), letra por letra en 6 cuadros con
  extrusión. `caida` hace que caiga en 3D, como golpe.
- **Tiempos:** `W = {s, t, fin}` en segundos. palabras.json falla en las palabras cortas: en E5, la "e" decía 12,94 y
  suena a 13,48.
  - PLAN_3D.md trae corregidos los tiempos que se sabe que fallan.
  - Si dudás, medí la voz (`trabajo/voz.wav`, RMS cada 10 ms).
- Al cambiar de frase, lo anterior se apaga antes de que entre lo nuevo. En E5, los rótulos se apagan entre 13,28 y
  13,40, y la "e" entra a 13,40.
- Si dibujás texto propio, multiplicá su opacidad por `useContext(TxtCtx)`.
- Los sustantivos grandes van en mayúsculas (GUIONES, VIDEOS, CAMPAÑAS, ESTRATEGIA). La puntuación de la voz va pegada.

## 7. Colores, letras y tamaños
- **Colores:**
  - Fondo #12131C (lo ponen `Fondo3D` y la viñeta).
  - Naranja #F86015 (`C.naranja`) con `glowN`, SOLO en lo que suena y en los trazos activos.
  - Blanco #F3EFEA con `glowB` suave.
  - Gris #6F7282 para el decorado.
  - Pantalla naranja #F94B01 (`C.lleno`): un solo momento por video.
  - Negro de letras #0C0C11 (`C.negro`).
- **Letras:**
  - Archivo (`GROT`) 900, wdth 112-125: claves de 84-160 px y gigantes de 160-380 px.
  - Mono (`MONO`) 500 para los verbos, de 48-52 px.
  - Serif (`SERIF`, Instrument Serif): solo una palabra-definición por video ("delegar" en el 06).
  - Decorado en mono 13-20 px gris: números de escala, coordenadas, "fig. 0N", τ, reglas.

## 8. Luz
- Luz local: un punto caliente por momento, la `Chispa`. Puede estar en el corte de la navaja, en la punta de un
  `TrazoLuz` o en la `ChispaViaje` que recorre un `Cable`.
- Destellos de borde en los objetos cuando les llega algo: `Destello` con `pulso(t, tp, 0.04, 0.22)`. El kit ya los
  alarga: sube 2,2 veces y baja 1,5 veces más lento de lo que se pide.
- Interruptores y botones encendidos con un `drop-shadow` naranja chico.
- Nada brilla parejo: el resto queda en la penumbra del fondo radial y la viñeta. Con "demasiada luz", la v2 se sintió
  amateur.

## 9. Nada quieto, pero fluido
- En ningún cuadro están quietos a la vez la cámara y los objetos.
  - Entre viajes va la deriva.
  - Dentro de cada objeto sigue su proceso (tecleo, cabezal, barras, cursor, curva).
  - Al final de la escena, una deriva lenta.
- Una acción visible cada ~0,5 s, pero **fluida**: llegadas suaves, viajes de 8-10 cuadros con la curva del kit, un solo golpe fuerte por
  escena como mucho.
  - Se evitan los flashes cortos, los destellos de 2-3 cuadros y los sacudones encadenados.
  - Lo que hizo sentir "super acelerado" a la v4 fue la cantidad de picos (cortes, destellos, sacudones), no la
    velocidad del movimiento. Ver `referencia/fluidez.md`.

## 10. Sonidos: `trabajo/sonidos/e<n>.json`
- Lista de `{"t": 21.80, "accion": "qué pasa", "tipo": "chispa", "dur": 0.3}`, con `t` en segundos de la voz y ordenada
  por `t`.
- **Tipos** (los que sabe sintetizar `mezcla.py`):
  - `viaje`: whoosh, con el pico en t + dur/2.
  - `tecleo`: ráfaga de t a t + dur.
  - `encaje`: algo encaja o rebota.
  - `clic`.
  - `corte`.
  - `interruptor`.
  - `deslizador`: dura dur.
  - `curva`: punta de luz, con el pico en t + 0,8·dur.
  - `chispa`: tics en t, +0,06, +0,16 y +0,26.
  - `golpe`: impacto grave; uno o dos por escena como mucho.
- El whoosh del paso lo lista la escena que ENTRA: `{"t": ini - 0.167, "tipo": "viaje", "dur": 0.333, "accion": "paso de
  E(n-1) a E(n)"}`, con el pico justo en el corte. E1 no lleva; la salida no se lista.
- **Densidad:** el agente puede escribir 3-4 sonidos por segundo. Antes de mezclar, `ralear_sonidos.py` deja ~3 por
  segundo: se quedan todos los `viaje` y `golpe`, y entre los chicos se respeta una separación de 0,28 s. En el 06 quedaron
  146 de 239. Con todos, se sentía acelerado.

## 11. Reglas de Leandro (mandan)
- Lo que se lee y queda quieto va dentro de la zona segura: x 65-1015, y 270-1248 (`ZONA` en sis.ts). Revisalo a 1080
  real.
- Letra legible de 40 px o más (en la práctica, mono 48-52).
- Ningún texto que la voz no dice.
  - El decorado se limita a números de escala, coordenadas, "fig. 0N", reglas y τ.
  - Nunca datos, nombres, marcas, precios, fechas ni frases inventadas. Tampoco en las interfaces: ahí van barras.
- Sin final en negro: el brillo medio del último segundo tiene que ser 0,05 o más (el fondo solo da ~0,066).
- Sin CTA de "comentá". El "acá abajo" es una flecha o un botón hacia abajo DENTRO de la zona.
- Un solo cambio de mundo naranja por video: pantalla #F94B01 con letras negras en la cifra más fuerte.
- No autocalificar: el veredicto es el ojo de Leandro.

## 12. Cómo probar (desde `remotion/` de tu copia)
- **Tipos:** `npx tsc --noEmit -p .` limpio.
- **Cuadros sueltos:**
  1. Renderizar con `npx remotion render Muestras3D <carpeta> --sequence --image-format=jpeg --concurrency=4 --port=<tu
     puerto> --props='{"t":[21.5,22.3,23.0]}'` (segundos de la voz).
  2. Armar la hoja chica con `python3 $S/scripts/hoja.py <carpeta> <hoja.jpg> 150 10 "et1,et2,..."`, que dibuja la zona
     segura.
  3. Mirar hojas, no cuadros sueltos.
- **Escena entera:** `zsh ~/.claude/skills/analizar-edicion/kit/turno.sh npx remotion render E<n>solo
  ../renders/escenas/e<n>_v1_mudo.mp4 --concurrency=4 --port=<tu puerto> > ../renders/escenas/e<n>.log 2>&1`.
- **SIEMPRE con `--port` propio.** Sin puerto, dos renders en paralelo comparten el servidor y Remotion mete cuadros de
  una escena en otra.
- **Al terminar:** borrar SOLO tus temporales de Remotion. Nunca `rm -rf $TMPDIR/remotion-*`, porque rompe los renders
  de los otros agentes.
