---
name: edicion-laura-sofia
description: "Edita un crudo a cámara en el estilo de Laura Sofía Aristizábal: voz en off sobre b-roll cinematográfico, ráfagas de fotos, placas de color con texto palabra por palabra y subtítulo de una palabra; ella a cámara ~38 %. Usar con \"editá como Laura Sofía\", \"estilo laura-sofia\"."
---

# Edición Laura Sofía Aristizábal: del crudo al video

## Metadata
- **Dominio:** edición de video vertical (Reels / anuncios).
- **Stack:** base común (`~/.claude/skills/analizar-edicion/base/`: `comun.py`, esta plantilla) · motor de cortes de
  `edicion-heras` · cámara de `edicion-casaubon/scripts/base.py` · Python `~/.local/share/demucs-venv/bin/python` ·
  ffmpeg · Groq · Remotion 4.0.530 (node_modules de `edicion-heras`).
- **Origen:** 2026-10-19, armada con `nuevo_estilo.py`. Análisis: `~/Claude-bases/2026-10-19 analisis edicion Laura Sofia/ANALISIS - como edita Laura Sofia.md`. Primera prueba: `14 Agentes` de AI for Mujeres (Eli).

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `estilo.json` | Los valores de la base común y lo que cambia para Laura Sofía Aristizábal (con el porqué en `cambios`). |
| `referencia/estilo.md` | Lo medido del creador: qué lo hace reconocible, recursos firma, números contra la base. |
| `scripts/preparar.sh` | Arma `<T>/laura-sofia/` (Remotion con node_modules enlazados) y hace cámara y palabras. |
| `scripts/plan_ejemplo.py` | El plan de un video (recursos, efectos, palabras clave) que escribe `datos.json`. |
| `scripts/render.sh` | Render, mezcla, entrega bt709 + copia del celular y tarjeta de control (sale 1 si algo queda en rojo). |
| `remotion/src/Estilo.tsx` | Cámara + recursos del creador + subtítulo. Lo propio del creador va en `<Recurso>`. |
| `remotion/src/Subtitulos.tsx`, `zona.ts` | Subtítulo y zona segura de la base. |

## Lo que viene de la base (no reescribir)
Todo lo de `~/.claude/skills/analizar-edicion/piezas/LISTA_COMUN.md`: HDR, corte y voz, uniones, mezcla a -14,
música, efectos, subtítulo, zona, salida. Si Laura Sofía Aristizábal cae fuera de un rango, cambiar el valor en `estilo.json` y
anotarlo en `cambios`. Las funciones están en `analizar-edicion/base/comun.py` (`sdr`, `voz`, `mezclar`, `nivelar`,
`exportar`, `controlar`, `cortes`).
Cámara: si el crudo no llega abajo, la franja bajo y 1248 se rellena con el mismo cuadro reflejado, desenfocado y
oscurecido (queda bajo la interfaz del anuncio). Si el creador usa otro encuadre, cambiar `encuadre` en `estilo.json`.

## Lo propio de Laura Sofía Aristizábal (formato A: voz + persona + imágenes)
- **Recursos firma** (detalle en `referencia/estilo.md`): `Broll` a pantalla llena con corte seco; `Rafaga` (una foto
  cada 2 cuadros, 0,5-1,5 s, 1-3 por minuto, una en el hook); `Placa` de color o blanca con el texto armándose palabra
  por palabra (g 132 / m 92 / c 50 px, Helvetica Neue Bold, interletra -0,045em); `Logo`, `Chat`, `Herramientas` y
  `Flujo` para lo que nombra.
- **Ritmo:** ella en cuadro ~38 % del tiempo; algo nuevo cada 0,7-2,5 s; plano más largo ≤ 3,75 s.
- **Look:** placas en el color de la marca del cliente (Laura usa #9B0F00). Colores en `datos.json` → `colores`. B-roll
  de `~/Trabajo/2 Recursos/Material de edición/Recursos edicion/BROLL CINEMÁTICO` (`_indice.csv`, 404 clips; hojas en
  `<análisis>/recursos/broll_hojas/`). Sin caras de gente conocida. Chat sin texto legible.
- **Subtítulo:** una palabra, blanco 62 px con sombra, top 1006. No sale sobre `placa`, `logo` ni `herramientas`
  (`SIN_SUB` en `Estilo.tsx`).
- **Sonido:** hook sin música (entra con el primer b-roll), música 15,5 LU bajo la voz, efecto en cada placa, logo y
  ráfaga (whoosh_rapido en ráfagas, pop_duro en placas, clic en chat y herramientas).
- **Render:** `CONC=2 bash render.sh ...` cuando hay otros chats trabajando.

## Preferencias acordadas (valen antes que todo)
- Avanzar solo hasta terminar, sin pedir OK (CLAUDE.md 19/10/26); OK solo para mandar algo a un cliente. En el chat, la conclusión en una línea y máximo 3 viñetas; tablas a archivo.
- Lo que nombra, se ve en ese momento ("esta página", "mirá": la cosa real, no una gráfica que la describa).
- No sacar frases enteras para acortar; tropiezos y tomas falsas sí.
- Medir contra la referencia antes de mostrar: él no tiene que encontrar lo que un script mide.

## Paso a paso
Variables:
```bash
S=~/.claude/skills/edicion-laura-sofia/scripts; H=~/.claude/skills/edicion-heras/scripts; PY=~/.local/share/demucs-venv/bin/python
B=~/.claude/skills/analizar-edicion/base/comun.py
```
1. **Crudo y carpeta.** `T=<carpeta del cliente>/03-produccion/<AAAA-MM-DD> laura-sofia/<NN-tema>`.
   `python3 $B info <crudo>`: si dice `"hdr": true`, avisarle (la cámara lo convierte sola en el paso 3). Después los
   pasos 2 y 3 de la sección A de `edicion-heras` (carpeta, transcripción con Groq).
2. **Corte y voz** con el motor de Heras: `cp $H/heras.py $H/tartamudeos.py $H/uniones.py "$T"/`. En `spec.py`, las
   opciones de fluidez v4 (líneas 17-24 de `$H/spec_ejemplo_agencia.py`) y `UNIONES_PAREJAS = True`; `BLOQUES` del
   guion; `plan()` de `edicion-casaubon/referencia/spec_plan_minimo.py` (solo música); `MUSICAS` con un tema nuevo de
   `musica.py elegir`.
   ```bash
   cd "$T" && MUSICA=A $PY heras.py --solo-audio && $PY tartamudeos.py "$T" && $PY uniones.py "$T"   # los dos en 0
   ```
3. **Cámara y palabras:** `bash $S/preparar.sh "$T"`. Lo que imprime: la cara donde dice `estilo.json` y la barbilla
   en y 1040 o menos (si no, parar y avisarle). Revisar `palabras_revisar.txt` (como en `edicion-casaubon` paso 5).
4. **Plan:** reescribir `"$T"/laura-sofia/plan.py` para este guion (recursos con `que_se_ve`, efectos, clave) y correrlo
   hasta que no queden errores ni avisos.
5. **Render y control:** `bash $S/render.sh "$T"/laura-sofia "<NN - nombre>"` (correr con `run_in_background`).
   `CONTROL.md` todo en verde; si no, no se muestra. Después lo de la lista (c) de `LISTA_COMUN.md` que se mira a ojo:
   hojas de pares contra todos los videos del creador (`analizar-edicion/kit/vistazo.py` o `tira.py`), tira de cuadros
   seguidos en cara y contorno, `pares_*.jpg` de `cortes/`.
6. **Juez** (abajo) y **entrega:** la copia de `salida/para ver en el celular/` con `SendUserFile` y la ruta del original.
   Si la carpeta está en Descargas, moverla a la del cliente (`03-produccion`) y dejar un enlace oculto.

## Correcciones
- Cambió solo la música o los efectos: `bash $S/preparar.sh "$T" --solo-audio` (si cambió la música del motor),
  `plan.py` y `bash $S/render.sh "$T"/laura-sofia "<nombre>" --solo-mezcla`.
- Cambió el corte: pasos 2 a 5 de nuevo (el plan se corre con las palabras nuevas).

## Juez antes de mostrar
Antes de mostrarle una versión, el juez de `analizar-edicion/juez/juez.md` (un `trabajador` por versión, con las
hojas de `hojas_juez.py`). Usalo como lista de errores, no como nota: arreglá los errores que marca con segundo y lo
visto, y volvé a juzgar (hasta 2 vueltas) sin preguntarle. La nota sola no decide nada (en la prueba ciega del 19/10
erró 3,5 puntos de media en casos nuevos). Se muestra con la lista de lo que quedó.

## Errores conocidos
- 19/10/26: subtítulo blanco sobre `Herramientas` (fondo blanco) no se leía: sumado a `SIN_SUB`.
- 19/10/26: franja negra abajo de la cámara: `scale(1.03)` desde arriba en el `OffthreadVideo` de cámara.
- 19/10/26: `Chat` escalado a 1,45 se salía de cuadro: 1,25 con márgenes de 160.
- 14 Agentes: el ❌ "pensar | por" (40,3 s) del kit-cortes es falso positivo conocido (ver `LEEME.md` de esa carpeta).

## Tanda: mismo estilo pero distinto (19/10/26)
Si son 2 o más videos del mismo cliente, seguir `~/.claude/skills/analizar-edicion/piezas/VARIEDAD_TANDA.md`: mismo estilo (letra, paleta, caja), pero cada video con su
propio hook, orden de arranque, orden de pantallas, forma de lista, color dominante, fotos y música, asignados en una
tabla antes de editar el primero. Fotos usadas en `usadas.txt` de la tanda; al terminar cada uno, tira de cuadros
contra los ya hechos: si arranca igual que otro, se cambia antes de mostrar.
