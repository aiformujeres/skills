---
name: edicion-compleja
description: "Edición compleja de clips de podcast 9:16 al estilo de Tengo un Plan (sistema 2 de UTN): cine oscuro, planos por frase, b-roll real cada ~3 s con palabra subrayada, Super 8, quemados rojos. Usar con \"edición compleja\", \"sistema 2\", \"como Tengo un Plan con b-roll\". NO usar para la simple (edicion-simple)."
---

# Edición compleja (Tengo un Plan, vertical, con b-roll)

Copia el nivel complejo de Tengo un Plan (referencias que pasó Black en EDICION IA el 19/10/26: DenwXVMNM4C,
DehhpEAgrh0 y DeZpFwXRryH; videos, medidas y hojas en `~/Claude-bases/2026-10-19 analisis edicion Tengo un Plan
compleja/`). Medidas y lo que corrigió cada vuelta: `referencia/compleja.md`.

**Aprobada por Leandro el 20/10/26**: 08 v4 ("La v4 va bien. Seguí con los clips 16 y 09 en este estilo"), y 16 v3 y
09 v3 con sus correcciones. Ejemplos en `~/Trabajo/1 Clientes/UTN Pablo/03-produccion/2026-10-19 edicion compleja
tengo un plan prueba/` (copias livianas en `para ver en el celular/`).

## Dónde está el código
Los scripts viven en **edicion-simple** porque reusan su corte, cámara, subtítulo, marca, música y control
(`simple.py` no se toca). Esta skill necesita edicion-simple instalada.
- `~/.claude/skills/edicion-simple/scripts/compleja2.py`: el render ("cine"). Formato de `eventos.json` en su cabecera.
- `compleja.py`: solo para sacar los subtítulos (`--solo-subs`). Su render (la v1) sacó 1 de 10: no usarlo.
- `cine.py` (color), `broll.py` (hoja de portadas del b-roll).
- Reusa también `edicion-franja/scripts/franja.py`, `clipear-podcast` (`cortes.py`, verificador de bordes) y
  `~/Claude-bases/musica-sin-copyright/musica.py` (música gratis, no repite tema entre videos).
- Recursos: `/Volumes/KINGSTON/Recursos edicion` (FILM BURNS, RECTÁNGULOS SUPER 8MM) y el b-roll del cliente
  (Manu: `/Volumes/KINGSTON/Entrevista/B-Roll Manu`). Sin el KINGSTON conectado, frena con "falta el b-roll".

```bash
PY=~/.local/share/demucs-venv/bin/python; S=~/.claude/skills/edicion-simple/scripts
```

## Pasos
1. **Crudo**: si es HDR (`ffprobe ... stream=color_transfer`), pasarlo a SDR antes (ver `~/.claude/CLAUDE.md`).
2. **Subtítulos primero**: `$PY $S/compleja.py --spec <spec> --clip N --salida <carpeta> --solo-subs` (o
   `--archivo <clip>`). Leer `_trabajo/NN/subtitulos.txt` y **escucharlo**: si la transcripción tapa una muletilla
   ("no", "eeee") dentro de una palabra larga, corregir los tiempos en una copia de la transcripción (no en la
   compartida) y apuntar el spec a esa copia con `"palabras"`.
3. **B-roll real de la persona**, nunca stock: hoja de portadas con `broll.py`, elegir por tema. Mirar HDR.
4. **Plan de eventos** en `_trabajo/NN/eventos.json`, con tiempos de `subtitulos.txt`. Reglas:
   - Ningún plano de la persona hablando de más de ~3 s; algo cambia cada 1-2 s (control pide ≥ 30 por minuto).
   - b-roll con la palabra clave en minúscula, mediana y subrayada en amarillo (`"texto"`). El script baja el texto
     solo si pisa una cara (detector de caras); igual mirarlo en la hoja.
   - Palabra sola (`palabra`, `"estilo": "subrayado"`) sobre el podcast para las ideas fuertes.
   - `tv` (recuadro de archivo), `super8` con cartel del nombre, `dato` que cuenta: uno de cada uno por clip, no más.
   - **Quemado rojo a pantalla completa** (`quemado` sin `lado`, `film burns.mp4` o `film burns(3).mp4`, dur 0,7,
     alfa 0,85) **justo en el corte al b-roll** (t0 = inicio del b-roll menos ~0,08 s): 1 o 2 por clip. Si arranca
     antes, tiñe la cara de amarillo. Quemados a un costado (`lado`) en los otros cortes secos de b-roll.
   - **No usar `duotono` ni `fondo` de color con la persona recortada**: Leandro los sacó ("queda horrible").
   - Primer evento con `"seco": true` para que la portada (cuadro 0) salga nítida.
5. **Prueba rápida** sin audio: `--prueba a:b` del tramo dudoso, mirar con `vistazo.py` del kit de analizar-edicion.
6. **Render** (antes `python3 ~/Claude-bases/kit-cortes/regulador.py esperar`):
   ```bash
   $PY $S/compleja2.py --spec <spec> --clip N --plan eventos.json --broll "<b-roll del cliente>" \
       --musica auto --mood <confiado|inspirador|tenso> --marca "Nombre|Podcast" --salida <carpeta> --nombre "<NN vX - título>"
   ```
   Escribe el control (cortes, sonoridad -14 LUFS, música 14-18 LU bajo la voz, cambios por minuto) y la copia para
   el celular. `--remezclar` cambia solo el audio sobre el video ya hecho.
7. **Revisar antes de mostrar**: hoja de cuadros en cada quemado, cada texto sobre b-roll y cada corte del spec.
   0 ❌ en cortes. Cada 🟡: escuchar.

## Lo que Leandro marcó (no repetir)
- **Encuadre**: plano medio casi siempre, con aire sobre el pelo; cerrados cortos. "Se acerca demasiado a la cara."
- **Persona recortada sobre color plano** y **tinte naranja (duotono)**: afuera. El rojo del original son quemados
  de película a pantalla completa en el cambio de plano, no un tinte.
- **Muletillas**: ni "no" ni "eeee" en ningún borde. Whisper las pega a la palabra de al lado: escuchar los bordes.
- **Cortes antes de tiempo**: la frase termina entera ("surgir oportunidades... se entere de eso"). Si el
  verificador recorta una palabra, fijar el borde a mano con `"salida"`/`"entrada"` (segundos de la fuente) en la
  pieza del spec. Si dos frases no tienen silencio entre medio, partir la pieza en dos.
- **Texto sobre la cara** en el b-roll: el script lo baja, pero mirarlo.
- **Música**: oscura y con pulso (115-150 BPM), no más fuerte que 14 LU bajo la voz; un clic cada 2 entradas, sin
  whoosh al cierre.
- Si la música dice "ya se usó" al re-renderizar una versión nueva del mismo clip, renombrar su fila en
  `~/Claude-bases/musica-sin-copyright/usadas.tsv` a la versión nueva (mismo tema).

## Entrega
Videos en `03-produccion` del cliente con la fecha adelante; copia liviana en `para ver en el celular/`. Nada se
manda a un cliente o grupo sin el OK de Leandro.
