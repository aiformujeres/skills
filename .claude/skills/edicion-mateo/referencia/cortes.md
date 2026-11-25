# Control de cortes (obligatorio en cada versión)

Regla de Leandro (08/10/26): **"los cortes tienen que ser perfectos; si queda mal, no lo pongas"**.

## Las tres miradas (PY = `~/.local/share/demucs-venv/bin/python`, K = `~/.claude/skills/edicion-mateo/scripts/auditar`)
Se corren sobre el mp4 que sale de `mezcla.py`. Salen en `<proyecto>/control/cortes/<VERSION>/`.

1. **auditar_cortes.py** (la de Manu v4): `PY $K/auditar_cortes.py --proyecto "<proyecto>" [mp4]`
   - Por corte: hueco callado entre la voz de A y la de B (< 0,05 s = PEGADA; buscar >= ~70 ms), trozos aislados
     (chasquido < 25 ms, residuo 25-120, respiración > 120), dB de los bordes en la fuente (callados), |muestra| en la
     unión (fundido de 8 ms), Whisper ±1 s y ±2,5 s contra lo esperado (sim < 0,8 imprime las dos versiones).
   - Hojas `pares_N.jpg` (último cuadro de A | primer cuadro de B): mirarlas.
2. **kit-cortes** (segunda opinión, código 1 si hay ❌), desde `<proyecto>/trabajo/`:
   ```
   python3 ~/Claude-bases/kit-cortes/chequear_cortes.py "<mp4>" --salida ../control/cortes/<VERSION>/kit \
     --piezas tmp/piezas.json --voz tmp/voz.wav --texto tmp/palabras_linea.json --fuente <VOZ> --desfase <DESFASE>
   ```
   Deja `informe.md` (✅/🟡/❌ por corte), `pares_N.jpg`, `audio_N.jpg`. Cada 🟡 se escucha.
3. **oido.py** (lo que el oído nota y los bordes no): `PY $K/oido.py --proyecto "<proyecto>"` -> `oido.txt`.
   Transcribe toda la voz editada con `wh.py` (caché `whisper_voz.json`, se rehace si cambió `tmp/voz.wav`).
   - Huecos >= 90 ms DENTRO de una pieza entre palabras SIN puntuación: titubeo o reinicio que quedó adentro.
   - Palabras estiradas (> 2,2x la mediana por sílaba) y vocales sostenidas (>= 220 ms).
   - Por corte: salto de tono, nivel y ritmo contra los de las pausas naturales (marca TONO / NIVEL / RITMO).
   - Bordes en la fuente: respiración (RESP?) o voz justo afuera de cada pieza; murmullos con tono a ~-35 dB en colas.

Los tres pueden correr en paralelo mientras Leandro ya mira el video (subagente `mecanico`).

## Cómo decidir (casos de Manu)
- **Sin silencio limpio, se saca la frase.** "charlar" en la v4 no tenía hueco: salió.
- **Reinicio** ("No..." + "No lo cambies"): no se emparcha, se usa otra toma.
- **Duda natural** de < 0,35 s: dejarla (MAX_PAUSA de esa toma). Sacarla da salto de tono.
- **"-l" con soplido** ("tss" de 40-50 ms al final): es como habla la persona. No cortarlo ni filtrarlo; comparar con
  sus otras "-l" en la fuente antes de tocar.
- Murmullo con tono en la cola de una pieza: correr el borde (FIN en tomas.py) o SACAR ese tramo.
- `chequear_cortes.py` tiene el piso descalibrado en algunos casos: si discrepa con auditar_cortes.py, escuchar y mirar
  `audio_N.jpg` y los pares antes de creerle a uno.

## Después de cambiar cortes
`cortar.py` -> `mascaras.py` (cuadros nuevos) -> `mascaras.py --verificar` -> render. Sin máscaras, la foto de arriba
tapa la cara (bug de la v4 en 1:07; render.py ahora frena).
