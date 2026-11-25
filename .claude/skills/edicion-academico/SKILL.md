---
name: edicion-academico
description: "Edita un crudo a cámara en el estilo académico de Cachetada: palabras grandes blancas apiladas a la izquierda (la última amarilla itálica), inserts de stock de ~1 s y pantallas negras con una palabra. Usar con \"editá como Cachetada\", \"estilo académico\", \"como los de Cachetada\"."
---

# Edición Cachetada: del crudo al video

## Metadata
- **Dominio:** edición de video vertical (Reels / anuncios).
- **Stack:** base común (`~/.claude/skills/analizar-edicion/base/`: `comun.py`, esta plantilla) · motor de cortes de
  `edicion-heras` · cámara de `edicion-casaubon/scripts/base.py` · Python `~/.local/share/demucs-venv/bin/python` ·
  ffmpeg · Groq · Remotion 4.0.530 (node_modules de `edicion-heras`).
- **Origen:** 2026-10-23, armada con `nuevo_estilo.py`. Análisis: `~/Claude-bases/2026-10-23 analisis edicion Cachetada/` (9 reels del formato A, `_analisis/CRUCE formato A.md`). Pedido por Manu Casaubon (estilo acordado en la llamada del 30/09). Primera prueba: `~/Trabajo/1 Clientes/Manu Casaubon/03-produccion/2026-10-23 Manu estilo academico Cachetada/` (La guerra del arte, 88 s).

## Qué hay en la skill
| Archivo | Qué es |
|---|---|
| `estilo.json` | Los valores de la base común y lo que cambia para Cachetada (con el porqué en `cambios`). |
| `referencia/estilo.md` | Lo medido del creador: qué lo hace reconocible, recursos firma, números contra la base. |
| `scripts/preparar.sh` | Arma `<T>/academico/` (Remotion con node_modules enlazados) y hace cámara y palabras. |
| `scripts/plan_ejemplo.py` | El plan de un video (recursos, efectos, palabras clave) que escribe `datos.json`. |
| `scripts/render.sh` | Render, mezcla, entrega bt709 + copia del celular y tarjeta de control (sale 1 si algo queda en rojo). |
| `remotion/src/Estilo.tsx` | Cámara + recursos del creador + subtítulo. Lo propio del creador va en `<Recurso>`. |
| `remotion/src/Subtitulos.tsx`, `zona.ts` | Subtítulo y zona segura de la base. |

## Lo que viene de la base (no reescribir)
Todo lo de `~/.claude/skills/analizar-edicion/piezas/LISTA_COMUN.md`: HDR, corte y voz, uniones, mezcla a -14,
música, efectos, subtítulo, zona, salida. Si Cachetada cae fuera de un rango, cambiar el valor en `estilo.json` y
anotarlo en `cambios`. Las funciones están en `analizar-edicion/base/comun.py` (`sdr`, `voz`, `mezclar`, `nivelar`,
`exportar`, `controlar`, `cortes`).
Cámara: si el crudo no llega abajo, la franja bajo y 1248 se rellena con el mismo cuadro reflejado, desenfocado y
oscurecido (queda bajo la interfaz del anuncio). Si el creador usa otro encuadre, cambiar `encuadre` en `estilo.json`.

## Lo propio de Cachetada (cruce de 9 videos + 11 más para lo que varía)
**Qué cambia de un video a otro:** tabla en `referencia/estilo.md` ("Qué cambia de un video a otro"). Elegir una opción
por fila antes de escribir el plan y anotarla arriba de `RECURSOS`. Medir otro creador o más videos: `scripts/grandes.py <stems>`.

- **Recursos firma** (un `case` cada uno en `Estilo.tsx`; el plan los arma con `G()`, `I()` y `N()`):
  - `grandes`: palabras blancas Inter 700 que aparecen con la voz, a la izquierda (x 112), la pila arranca en y 900 y
    crece hacia abajo hasta 1230. Mezcla MAYÚSCULA (hook, frase fuerte, regla, CTA) y minúscula (conceptos sueltos,
    listas con coma): 40/60. La mitad son una palabra sola, blanca; en las pilas la última va amarilla itálica.
    `modo="una"`: cada palabra reemplaza a la anterior en el mismo lugar (hook de 0326). `alinear="repartida"`: las
    2 palabras de la línea a los dos bordes ("LA      TUYA", 6 de 11), 1-2 por video. `y=`: subir la pila si tapa lo
    que muestra (el libro en el hook de Manu). Frases de 3+ palabras en minúscula; MAYÚSCULA solo 1-2 palabras.
    8-12 por minuto. También encima de 1 de cada 2 o 3 inserts (8/9).
  - `inserto`: stock a pantalla completa, 0,8-1,3 s, corte seco en el sustantivo que ilustra. 6-9 por minuto; la cara
    nunca más de ~10 s sola. Mixkit gratis (`bajar-mixkit`, licencia en `LICENCIAS.md`) o B-roll del creador.
  - `negro`: pantalla negra, una palabra o frase corta por vez, centrada en y 972, la clave amarilla itálica. 0-1 por
    video (12 de 20 la usan), en el remate, con un golpe y hueco de música (`HUECOS` igual a los negros del plan).
  - `tarjeta`: la toma achicada al medio sobre negro, con el subtítulo encima; 1-3 por video (14 de 20). Rectangular
    9, redondeada 5; grande (`ancho` 860) o chica (`ancho` ~400, 4 de 11). Una forma por video. `T()`.
  - `marca`: el nombre del creador chico arriba al centro todo el video (y 278).
- **Subtítulo:** Poppins 600 50 px, 1-2 palabras en minúscula, centro y 1090 (bajo el mentón), corte seco, clave
  amarilla itálica (lista `CLAVE`). Se apaga mientras hay palabras grandes o negro.
- **Sonido:** música todo el video a 16 LU bajo la voz, con 1-2 huecos de 1-2,5 s en el remate (`HUECOS` en
  `musica_bus.py`, ejemplo en `scripts/musica_bus_ejemplo.py`); 1-2 golpes, en los negros.
- **Sin cierre con logo** (ver `estilo.json` cambios): la base no deja terminar en negro.

## Preferencias acordadas (valen antes que todo)
- No pedirle OK: avanzar solo hasta terminar y contarle al final (19/10/26). En el chat, la conclusión en una línea y máximo 3 viñetas; tablas a archivo.
- Lo que nombra, se ve en ese momento ("esta página", "mirá": la cosa real, no una gráfica que la describa).
- No sacar frases enteras para acortar; tropiezos y tomas falsas sí.
- Medir contra la referencia antes de mostrar: él no tiene que encontrar lo que un script mide.

## Paso a paso
Variables:
```bash
S=~/.claude/skills/edicion-academico/scripts; H=~/.claude/skills/edicion-heras/scripts; PY=~/.local/share/demucs-venv/bin/python
B=~/.claude/skills/analizar-edicion/base/comun.py
```
1. **Crudo y carpeta.** `T=<carpeta del cliente>/03-produccion/<AAAA-MM-DD> academico/<NN-tema>`.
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
4. **Inserts:** buscar en Mixkit (gratis) un clip por sustantivo concreto, bajarlo a 1080 y dejarlo en
   `remotion/public/media/ins_<palabra>.mp4` (1080x1920, 30 cps, 2,6 s, bt709); anotar la licencia en `LICENCIAS.md`.
   **Cada clip tiene que mostrar CLARO la palabra, entendible sin audio** (objeto o acción reconocible: lamparita para
   ideas, manos en el piano para talento, ajedrez para estrategia). Nada de caras genéricas, detalles demasiado cerca ni
   recortes que dejan una parte suelta. Elegir mirando cuadros con el recorte vertical, no por el título de Mixkit.
   Antes del render: `$P ~/.claude/skills/analizar-edicion/kit/hoja_stock.py palabras.json remotion/public/media hoja_stock.jpg --datos remotion/src/datos.json`
   y mirarla: si un clip no se nombra al toque o no es lo que dice `que_se_ve`, se cambia.
   **Plan:** reescribir `"$T"/academico/plan.py` para este guion (recursos con `que_se_ve`, efectos, clave) y correrlo
   hasta que no queden errores ni avisos.
5. **Render y control:** `bash $S/render.sh "$T"/academico "<NN - nombre>"` (correr con `run_in_background`).
   `CONTROL.md` todo en verde; si no, no se muestra. Después lo de la lista (c) de `LISTA_COMUN.md` que se mira a ojo:
   hojas de pares contra todos los videos del creador (`analizar-edicion/kit/vistazo.py` o `tira.py`), tira de cuadros
   seguidos en cara y contorno, `pares_*.jpg` de `cortes/`.
6. **Juez** (abajo) y **entrega:** la copia de `salida/para ver en el celular/` con `SendUserFile` y la ruta del original.
   Si la carpeta está en Descargas, moverla a la del cliente (`03-produccion`) y dejar un enlace oculto.

## Correcciones
- Cambió solo la música o los efectos: `bash $S/preparar.sh "$T" --solo-audio` (si cambió la música del motor),
  `plan.py` y `bash $S/render.sh "$T"/academico "<nombre>" --solo-mezcla`.
- Cambió el corte: pasos 2 a 5 de nuevo (el plan se corre con las palabras nuevas).

## Juez antes de mostrar
Antes de mostrarle una versión, el juez de `analizar-edicion/juez/juez.md` (un `trabajador` por versión, con las
hojas de `hojas_juez.py`). Usalo como lista de errores, no como nota: arreglá los errores que marca con segundo y lo
visto, y volvé a juzgar (hasta 2 vueltas) sin preguntarle. La nota sola no decide nada (en la prueba ciega del 19/10
erró 3,5 puntos de media en casos nuevos). Se muestra con la lista de lo que quedó.

## Errores conocidos
- 23/10/26, Leandro sobre la v4: "este video de stock está mal" ("ideas" era la cara de un hombre con lentes) y
  "tienen que estar más relacionados a lo que está hablando y tiene que estar bien claro". De 11 había 4 que no se
  entendían (ideas, talento con un pincel muy de cerca, pensar con un hombre acostado, oficio con un torso) y los
  `que_se_ve` del plan no coincidían con el clip (decían piano y era un pincel). Se cambiaron en la v5 y quedó la
  hoja de stock obligatoria del paso 4. La tarjeta chica sobre negro SÍ es del estilo (4 de 11): eso se deja.
- 23/10/26: la primera versión no tenía palabras grandes sobre los inserts (8 de 9 en Cachetada). Ya están en el plan
  de ejemplo; plan.py deja que `grandes` pise a `inserto` y frena cualquier otro solape.
- 23/10/26, juez (7,5): stock brillante y genérico (Cachetada usa tomas de cine oscuras), un calendario con texto en
  inglés, dos atardeceres, dos inserts con medio segundo de cara en el medio y una pantalla negra con 5 frases. Se evita:
  `Inserto` baja color y brillo y `I(..., bn=True)` pasa uno a blanco y negro; nada de texto en otro idioma en el
  insert; no repetir el mismo tipo de toma; al menos 1,5 s de cara entre inserts; la pantalla negra con 1 o 2 palabras.
  No se le hizo caso a "una sola palabra blanca en minúscula": el cruce de 9 da pila en mayúscula (8/9) con la clave
  amarilla itálica (7/9).
- 23/10/26, Leandro ("bastante bien lograda pero no está igual"): todas las palabras grandes en MAYÚSCULA y apiladas
  abajo, sin tarjetas. Medido en los 9: 60 % en minúscula, la mitad de a una palabra, a media altura, y tarjeta en 6/9.
  Se corrigió `Grandes` (minúscula/MAYÚSCULA según el plan, `modo="una"`, pila desde y 900) y se sumó `Tarjeta`. Y pidió
  que el estilo cambie por dentro de un video a otro: tabla de variantes en `referencia/estilo.md`.
- 23/10/26, juez v3 (7,5): bloques largos en MAYÚSCULA (estilo viejo), los 5 títulos "LECCIÓN N" armados iguales, 3
  pantallas negras, un cuadro negro vacío antes de la palabra, el hook tapando el libro. Se evita: frases largas en
  minúscula, cada título de una lista armado distinto, 0-1 negro, la primera palabra del negro entra en `t0`, `y=` para
  subir la pila. Con 11 reels más (20 en total): tarjeta rectangular es la más común y hay palabras repartidas.
(Ir sumando: fecha, qué pasó, cómo se evita. Los de todos los estilos ya están en `LISTA_COMUN.md` (b).)

## Tanda: mismo estilo pero distinto (19/10/26)
Si son 2 o más videos del mismo cliente, seguir `~/.claude/skills/analizar-edicion/piezas/VARIEDAD_TANDA.md`: mismo estilo (letra, paleta, caja), pero cada video con su
propio hook, orden de arranque, orden de pantallas, forma de lista, color dominante, fotos y música, asignados en una
tabla antes de editar el primero. Fotos usadas en `usadas.txt` de la tanda; al terminar cada uno, tira de cuadros
contra los ya hechos: si arranca igual que otro, se cambia antes de mostrar.
