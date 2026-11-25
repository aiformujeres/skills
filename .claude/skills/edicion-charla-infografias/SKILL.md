---
name: edicion-charla-infografias
description: "Edita una charla en escenario (orador que camina, una cámara) al estilo de Nico Fernández Miranda: planos general y cerrado, infografías a pantalla completa sobre azul marino, énfasis serif cursiva. Usar con \"editá como Charla con infografías\", \"estilo Nico Fernández Miranda\"."
---

# Edición Charla con infografías (Nico Fernández Miranda): del crudo al video

## Metadata
- **Dominio:** edición de video vertical (Reels / anuncios).
- **Stack:** base común (`~/.claude/skills/analizar-edicion/base/`: `comun.py`, esta plantilla) · motor de cortes de
  `edicion-heras` · cámara de `edicion-casaubon/scripts/base.py` · Python `~/.local/share/demucs-venv/bin/python` ·
  ffmpeg · Vision (`scripts/caras_todas`) · Remotion 4.0.530 (node_modules de `edicion-heras`).
  La cámara NO es la de `edicion-casaubon/scripts/base.py` (encuadre fijo): es `scripts/camara.py` (dos planos que siguen
  al orador).
- **Origen:** 2026-10-19, armada con `nuevo_estilo.py`. Análisis: `~/Claude-bases/2026-10-19 analisis edicion formatos IG Manu/_analisis/por_video/20261009_DeSdKYFJ7rN.md`.
- **Prueba:** Manu Casaubon en la UTN, "dieta de palabras": `~/Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-19 formatos IG/D charla infografias - UTN dieta de palabras/`
  (`charla-infografias/plan.py` es el plan de ejemplo completo, anclado a palabras).

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `estilo.json` | Los valores de la base común y lo que cambia para Charla con infografías (Nico Fernández Miranda) (con el porqué en `cambios`). |
| `referencia/estilo.md` | Lo medido del creador: qué lo hace reconocible, recursos firma, números contra la base. |
| `scripts/preparar.sh` | Arma `<T>/charla-infografias/` (Remotion con node_modules enlazados) y llama a `camara.py`. |
| `scripts/camara.py` | Sigue la cara (Vision a 5 cps, gaussiano 0,7 s / 0,5 s) y escribe `camara_ws.mp4` (x1,78) y `camara_cu.mp4` (x2,7), `encuadre.json`, voz, música y palabras. Techo x3,0. |
| `scripts/caras_todas(.swift)` | Todas las caras de cada cuadro (Vision) para seguir a quien habla en un plano abierto. |
| `scripts/plan_ejemplo.py` | El plan de un video (recursos, efectos, palabras clave) que escribe `datos.json`. |
| `scripts/render.sh` | Render, mezcla, entrega bt709 + copia del celular y tarjeta de control (sale 1 si algo queda en rojo). |
| `remotion/src/Estilo.tsx` | Cámara + recursos del creador + subtítulo. Lo propio del creador va en `<Recurso>`. |
| `remotion/src/Subtitulos.tsx`, `zona.ts` | Subtítulo y zona segura de la base. |

## Lo que viene de la base (no reescribir)
Todo lo de `~/.claude/skills/analizar-edicion/piezas/LISTA_COMUN.md`: HDR, corte y voz, uniones, mezcla a -14,
música, efectos, subtítulo, zona, salida. Si Charla con infografías (Nico Fernández Miranda) cae fuera de un rango, cambiar el valor en `estilo.json` y
anotarlo en `cambios`. Las funciones están en `analizar-edicion/base/comun.py` (`sdr`, `voz`, `mezclar`, `nivelar`,
`exportar`, `controlar`, `cortes`).
Cámara: si el crudo no llega abajo, la franja bajo y 1248 se rellena con el mismo cuadro reflejado, desenfocado y
oscurecido (queda bajo la interfaz del anuncio). Si el creador usa otro encuadre, cambiar `encuadre` en `estilo.json`.

## Lo propio de Charla con infografías (medido en la referencia, detalle en `referencia/estilo.md`)
- **Recursos firma (todos en `Estilo.tsx`, un `case` cada uno):** `papel` (tarjeta paper 3D que se endereza, píldora
  naranja y resaltado durazno que se pinta), `contador` (hoja que se achica + número que baja en 30 cuadros ease-out +
  barra), `claves` (título naranja + 3 casilleros con rayas que entran CON el corte y se llenan cuando lo dice; sirve
  de recap), `hilo` (tarjetas de ideas sueltas que entran con el corte, suben a escalones = jerarquía y se unen con
  flechas = secuencia). Regla: título y primer elemento entran con el corte a azul, nunca panel vacío ni título solo, `enfasis` (serif cursiva chica + Montserrat 900 gigante en y 1040-1220,
  solo 3-4 por video, blanca; naranja #EA5C0E solo en negaciones; reemplaza al subtítulo), `pildoras` (blancas #FDFBFE, texto navy #163240,
  entran con su palabra) e `inserto` (16:9 con borde blanco 8 px sobre sí mismo desenfocado, o vertical a pantalla
  completa). Las cuatro infografías van dentro de `Mundo`: fondo #000719 a #03236E con luces #0B4C85 / #1751BD que se
  mueven, entra desde casi negro con blur + fundido + empuje en 6-12 cuadros, sin rebote.
- **Ritmo (ref):** infografías ~31 % del tiempo (4/min), 22 cambios de plano por minuto (mediana 2,8 s), énfasis ~7/min en la ref pero se usan 3-4 por video (más se gasta),
  cierre en primer plano largo.
- **Look:** Montserrat (SemiBold subtítulo, Black títulos), serif cursiva fina (Instrument Serif Italic, libre), naranja
  #EA5C0E / #F05B09, navy, durazno #F8BA89. Cámara con grado suave (`camara.color` de estilo.json, lo aplica camara.py):
  menos verde, blancos -7 %, sombras más hondas, cara igual. SIN viñeta.
- **Sonido:** música calma (~76-80 bpm) 15,5 LU bajo la voz, hook sin música, callada antes del remate y vuelve; en la
  ref NO se va en el cierre. Impacto grave suave en el corte a infografía o inserto (alternado con un whoosh suave
  para no repetir seguido), 8-10 dB bajo la voz.

## Preferencias acordadas (valen antes que todo)
- Pedir OK antes de cada paso que no pidió. En el chat, la conclusión en una línea y máximo 3 viñetas; tablas a archivo.
- Lo que nombra, se ve en ese momento ("esta página", "mirá": la cosa real, no una gráfica que la describa).
- No sacar frases enteras para acortar; tropiezos y tomas falsas sí.
- Medir contra la referencia antes de mostrar: él no tiene que encontrar lo que un script mide.

## Paso a paso
Variables:
```bash
S=~/.claude/skills/edicion-charla-infografias/scripts; H=~/.claude/skills/edicion-heras/scripts; PY=~/.local/share/demucs-venv/bin/python
B=~/.claude/skills/analizar-edicion/base/comun.py
```
1. **Crudo y carpeta.** `T=<carpeta del cliente>/03-produccion/<AAAA-MM-DD> charla-infografias/<NN-tema>`.
   `python3 $B info <crudo>`: si dice `"hdr": true`, avisarle (la cámara lo convierte sola en el paso 3). Después los
   pasos 2 y 3 de la sección A de `edicion-heras` (carpeta, transcripción con Groq).
2. **Corte y voz** con el motor de Heras: `cp $H/heras.py $H/tartamudeos.py $H/uniones.py "$T"/`. En `spec.py`, las
   opciones de fluidez v4 (líneas 17-24 de `$H/spec_ejemplo_agencia.py`) y `UNIONES_PAREJAS = True`; `BLOQUES` del
   guion; `plan()` de `edicion-casaubon/referencia/spec_plan_minimo.py` (solo música); `MUSICAS` con un tema nuevo de
   `musica.py elegir`.
   ```bash
   cd "$T" && MUSICA=A $PY heras.py --solo-audio && $PY tartamudeos.py "$T" && $PY uniones.py "$T"   # los dos en 0
   ```
3. **Cámara y palabras:** antes, el techo de ampliación del crudo (hoja de un cuadro a x1,78 / x2,4 / x3,0 / x3,6):
   con cámara 1080 a la distancia de un escenario, x3,0 ya ablanda. Si cambia, `ESC_CU=<x> ESC_WS=<x>`.
   `bash $S/preparar.sh "$T"` (llama a `camara.py`, 15-25 min en 1080p por el LANCZOS de dos planos). Lo que imprime:
   la cara en cada plano y el rango x de la cara en el cuadro (tiene que quedar entre 300 y 780: si no, el seguimiento
   no alcanza). Palabras: las del motor con el arranque al ataque (Groq al tope); `camara.py <T> --groq` si hay Groq.
   Insertos de b-roll: recortarlos a `remotion/public/media/` con ffmpeg (2-3 s). Si son HDR (`comun.py info`), pasar
   a SDR con VideoToolbox: `-noautorotate -display_rotation:v:0 0` antes de `-i` y `transpose=clock` en el filtro si
   traen `rotation=-90` (sin el `-display_rotation`, la salida hereda la marca y el reproductor lo gira de nuevo).
4. **Plan:** copiar el de la prueba de la UTN (ruta en Metadata) y reescribir los recursos para este guion. Todo se
   ancla a palabras (`at("frase")`) y a cortes de toma (`corte_cerca`), así un re-corte no rompe el plan. Los planos de
   cámara alternan cu/ws en cada corte de toma y parten tramos de más de 4,2 s; el cierre en cu. Correrlo hasta que no
   queden errores ni avisos: imprime % de infografías, énfasis por minuto y cambios de plano para comparar con la ref.
5. **Render y control:** `bash $S/render.sh "$T"/charla-infografias "<NN - nombre>"` (correr con `run_in_background`).
   `CONTROL.md` todo en verde; si no, no se muestra. Después lo de la lista (c) de `LISTA_COMUN.md` que se mira a ojo:
   hojas de pares contra todos los videos del creador (`analizar-edicion/kit/vistazo.py` o `tira.py`), tira de cuadros
   seguidos en cara y contorno, `pares_*.jpg` de `cortes/`.
6. **Juez** (abajo) y **entrega:** la copia de `salida/para ver en el celular/` con `SendUserFile` y la ruta del original.
   Si la carpeta está en Descargas, moverla a la del cliente (`03-produccion`) y dejar un enlace oculto.

## Correcciones
- Cambió solo la música o los efectos: `bash $S/preparar.sh "$T" --solo-audio` (si cambió la música del motor),
  `plan.py` y `bash $S/render.sh "$T"/charla-infografias "<nombre>" --solo-mezcla`.
- Cambió el corte: pasos 2 a 5 de nuevo (el plan se corre con las palabras nuevas).

## Juez antes de mostrar
Antes de mostrarle una versión, el juez de `analizar-edicion/juez/juez.md` (un `trabajador` por versión, con las
hojas de `hojas_juez.py`). Usalo como lista de errores, no como nota: arreglá los errores que marca con segundo y lo
visto, y volvé a juzgar (hasta 2 vueltas) sin preguntarle. La nota sola no decide nada (en la prueba ciega del 19/10
erró 3,5 puntos de media en casos nuevos). Se muestra con la lista de lo que quedó.

## Errores conocidos
(Ir sumando: fecha, qué pasó, cómo se evita. Los de todos los estilos ya están en `LISTA_COMUN.md` (b).)
- 19/10/26 · `edicion-casaubon/scripts/base.py` no sirve para una charla: hace un solo encuadre fijo y el orador camina
  (en la UTN, x 1350-1750 del 1080p). Se escribió `camara.py`.
- 19/10/26 · Salón con reverberación: `cortes.py` dio 12 ❌ con los `fin` puestos por la transcripción (la cola de la
  palabra sigue 100-250 ms). Medir la energía del crudo cada 20 ms alrededor de cada borde y poner `fin` donde baja a
  -55 dB e `ini` 50-80 ms antes del ataque de la palabra siguiente (si queda a menos de 25 ms, ❌).
- 19/10/26 · Groq al tope de gasto: el control de cortes corre con Whisper local (lento, de a uno) y las palabras salen
  del motor de Heras (`tmp/palabras_salida.json`).
- 19/10/26 · Piezas de `edicion-heras/remotion/src/Graficos.tsx` (Pildora, Contador, TituloSerif, Gigante): son const
  internas atadas a sus tipos y entran con resorte; esta ref no tiene rebote, así que se escribieron chicas en Estilo.tsx.

## Tanda: mismo estilo pero distinto (19/10/26)
Si son 2 o más videos del mismo cliente, seguir `~/.claude/skills/analizar-edicion/piezas/VARIEDAD_TANDA.md`: mismo estilo (letra, paleta, caja), pero cada video con su
propio hook, orden de arranque, orden de pantallas, forma de lista, color dominante, fotos y música, asignados en una
tabla antes de editar el primero. Fotos usadas en `usadas.txt` de la tanda; al terminar cada uno, tira de cuadros
contra los ya hechos: si arranca igual que otro, se cambia antes de mostrar.
