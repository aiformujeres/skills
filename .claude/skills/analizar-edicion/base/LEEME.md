# Base común de estilos (19/10/26)

Lo que 8 estilos aprobados tenían copiado, en un solo lugar. Un estilo nuevo arranca de acá y solo escribe lo propio
del creador (recursos firma, ritmo, look).

## Arrancar un estilo
```bash
python3 ~/.claude/skills/analizar-edicion/base/nuevo_estilo.py <nombre> --creador "Nombre"
```
Crea `~/.claude/skills/edicion-<nombre>/` con todo andando: corte de Heras, cámara de Casaubon (HDR, encuadre),
subtítulo y zona de Tiago, mezcla, entrega y control. Falta completar `SKILL.md`, `estilo.json` (`cambios`),
`referencia/estilo.md` y los recursos firma en `remotion/src/Estilo.tsx`.

## `comun.py`
Se importa (`sys.path.insert(0, ".../analizar-edicion/base"); import comun as B`) o se usa por terminal:

| Función | Qué hace |
|---|---|
| `info(video)` | códec, tamaño, cps, color, rotación, duración y `hdr` |
| `sdr(crudo, salida)` | HDR a SDR con VideoToolbox (ProRes, sin doble rotación); si no es HDR, devuelve el crudo |
| `voz(entrada, salida)` | cadena de voz: highpass 80, compresor 3:1, loudnorm -14 |
| `nivelar(entrada, salida)` | ganancia lineal a -14 LUFS, limitador solo si el pico pasa -1,5 |
| `revisar_efectos(efectos)` | máx. 5 por sonido, nunca dos iguales seguidos ni el mismo en menos de 10 s |
| `mezclar(voz, salida, musica, efectos)` | voz + música + efectos del banco de Tiago (pico en su cuadro, nivel por tipo) |
| `exportar(mudo, audio, salida)` | h264 con etiquetas bt709 tv, AAC 256k, nivela y hace la copia del celular |
| `controlar(mp4, ...)` | tarjeta ✅/❌: formato, color, sonoridad, brillo final, celular, voz, música, cortes |
| `cortes(C, video)` | recorrido de cortes con `chequear_cortes.py` (pares en `C/cortes/`) |

Terminal: `python3 comun.py info|sdr|voz|nivelar|exportar|celular|controlar ...` (sale 1 si el control da rojo).

## `plantilla/`
La skill vacía que copia `nuevo_estilo.py`. Si se mejora algo que vale para todos los estilos, va acá y en `comun.py`,
no en una skill suelta. Los valores y por qué están en `piezas/LISTA_COMUN.md`.

## Plantilla 16:9 (19/10/26)
`python3 nuevo_estilo.py <nombre> --creador "X" --formato 16x9` copia `plantilla-16x9/` (sin `--formato`, la vertical de siempre).
- Corte de YouTube con los scripts de `edicion-youtube` llamados desde ahí, sin copiarlos (transcribir, cortar con pausa 0,5 y
  respiro 0,3, control_cortes obligatorio, clics, caras, bundle). `<T>` tiene la forma de edicion-youtube (`plan.json`, `tmp/`, `proyecto/`).
- Remotion 1920x1080 a 30 cps: cámara entera con punch-in o zoom suave por tramo (desde la cara), `<Recurso>` por `case`
  (trae una `tarjeta` de ejemplo), subtítulo abajo-centro de 54 px que baja solo si la boca llega (corta en fin de frase),
  `zona.ts` con título seguro 5 % y la esquina inferior derecha libre.
- `comun.py`: `exportar`, `celular`, `controlar` y `brillo_final` aceptan `formato="16x9"` (celular 1280x720) y
  `controlar(cortes_yt=T)` corre el control de cortes de edicion-youtube sobre el render. Por defecto, todo igual que antes
  (copias: `comun.py.antes-16x9-2026-10-19`, `nuevo_estilo.py.antes-16x9-2026-10-19`).
- Probada de punta a punta con Andre Guevara (27 s): 1920x1080, 30 cps, -14,0 LUFS, cortes ✅ 3 sin ❌, tarjeta toda en
  verde. Salida en `~/Claude-bases/2026-10-19 analisis edicion formatos YouTube Manu/prueba-plantilla-16x9/`.
- Pendiente: srt y capítulos para YouTube (los hace `armar.py` de edicion-youtube, no esta plantilla); probar un crudo HDR
  y uno que no sea 16:9.
