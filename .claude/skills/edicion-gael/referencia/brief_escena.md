# Brief para cada agente de escenas (copiar, cambiar lo que está entre <>)

Uso: un `trabajador` por tanda de 1 a 3 escenas, como mucho 6 en paralelo. Cada uno trabaja en su clon
`<proyecto>/tandas/t<N>/`, hecho con `cp -cR <proyecto>/remotion <proyecto>/tandas/t<N>`, y con su puerto propio:
3811 a 3816 para t1-t6, 3817 en adelante para las vueltas.

En una tanda conviene juntar escenas que son vecinas o que comparten un objeto. En el 06: E2 y E12 comparten el celular,
y E6 y E11 la misma pared de pantallas.

---

Sos el agente de la TANDA <N>: escenas <E1, E2...> del anuncio <0X> de <cliente>, en el estilo de Gael Troncoso
(animación 100 % código en Remotion). Castellano, sin rayas (—).

Base: `<proyecto>/`. Trabajás SOLO en tu copia `tandas/t<N>/`: es un clon de `remotion/` con node_modules, así que
`cd tandas/t<N>` y ahí corrés `npx tsc` y `npx remotion ...`. Hay otros agentes en paralelo, cada uno en su copia: no
toques `remotion/` ni las otras tandas.

**IMPORTANTE:** en TODOS tus `npx remotion render`, tanto muestras como finales, usá `--port=<38NN>`. Sin puerto
propio, Remotion mezcla cuadros de otros renders en paralelo. Tus temporales van en una subcarpeta propia. Borrá solo lo
tuyo, nunca `$TMPDIR/remotion-*` entero. Solo matás procesos por PID propio, nunca con `pkill -f`.

**CONTEXTO:** los agentes se cortan a ~150 mil tokens.
- Leé solo lo necesario.
- Las imágenes van en hojas chicas.
- Las salidas largas, a un archivo.
- Si vas por ~115 mil, pará, guardá lo que tengas renderizable, anotá en `trabajo/tandas_estado.md` (una línea por
  escena: hecho / falta) y devolvé eso.

## El nivel
Leandro vio E5 del 06 (`~/.claude/skills/edicion-gael/remotion/src/escenas3d/e5.tsx`) y dijo "esto es increíble, realmente increíble". El video entero quedó
"perfecto" cuando se volvió fluido. Tus escenas tienen que estar a ese nivel y en el mismo sistema:
- objetos reales del trabajo de <cliente> (no cajas con palabras) en planos 3D sobre el piso de grilla;
- cámara que viaja;
- nada quieto, pero fluido;
- chispas, luz local y un sonido por acción.

## Qué leer
- `~/.claude/skills/edicion-gael/referencia/sistema_3d.md`, entero: reglas, kit, convención de escena y formato de
  sonidos.
- `trabajo/PLAN_3D.md`: solo tus escenas, más la de antes y la de después por las direcciones del paso.
- `~/.claude/skills/edicion-gael/remotion/src/escenas3d/e5.tsx` como ejemplo (en esa carpeta están las 14 escenas del 06: si un objeto se parece, copialo), `src/kit3d.tsx`
  y `src/escenas3d/indice.ts`.
- <archivos de objetos compartidos que ya existan, si hay>.

## Qué hacer
1. Escribí tus escenas reemplazando los provisorios `src/escenas3d/e<n>.tsx`. NO modifiques `kit3d.tsx`, `indice.ts`,
   `Root.tsx`, `VideoEntero.tsx` ni `Sueltas.tsx`. Si te falta algo del kit, ponelo dentro de tu archivo de escena. Si
   encontrás un error del kit, contalo al final.
2. Reglas de Leandro (mandan):
   - El texto entra con su palabra, nunca lo que viene.
   - Lo que se lee y queda quieto va dentro de la zona segura (x 65-1015, y 270-1248).
   - Letra legible de 40 px o más.
   - Ningún texto que la voz no dice.
   - Respetá los tiempos de PLAN_3D.md y las direcciones del paso.
   - El primer y el último cuadro se ven enteros al lado de la escena vecina: tienen que estar armados y en movimiento.
3. Por escena:
   1. `npx tsc` limpio.
   2. Muestras con la composición `Muestras3D` o `E<n>solo`, en hoja chica: `python3
      ~/.claude/skills/edicion-gael/scripts/hoja.py <carpeta> <salida.jpg> 270 10`.
   3. Corregí lo que se vea amateur contra E5.
   4. Render mudo: `zsh ~/.claude/skills/analizar-edicion/kit/turno.sh npx remotion render E<n>solo
      ../../renders/escenas/e<n>_v1_mudo.mp4 --concurrency=4 --port=<38NN> > ../../renders/escenas/e<n>.log 2>&1`.
4. Hacé una hoja a 4 cps de cada render en `renders/escenas/e<n>_hoja.jpg` y mirala una vez.
5. Escribí la lista de sonidos de cada escena en `trabajo/sonidos/e<n>.json`: formato de `sistema_3d.md` §10, segundos
   de la voz, 3-4 por segundo, sacados de los tiempos del código.
6. Anotá en `trabajo/tandas_estado.md` una línea por escena: qué objeto, rutas, tiempos medidos y lo flojo. Agregá, no
   borres lo de otros.

Devolvé (corto): escenas hechas, rutas, qué objeto mostraste en cada una y lo que quedó flojo.

---

## Vuelta de una escena floja (brief corto)
Se usa el mismo encabezado, más esto:
- Leé la línea de la escena en `trabajo/tandas_estado.md`: tiene el diseño que dejó el agente anterior y lo flojo.
- Arreglá eso, sin rehacer desde cero lo que funciona.
- Si otro agente cambió un archivo compartido (por ejemplo `e6_pantallas.tsx`), copiá su versión a tu clon antes de
  renderizar.
