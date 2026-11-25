# Tanda: mismo estilo pero distinto (19/10/26)

Vale para toda tanda de 2 o más videos, clips o carruseles del mismo cliente: todas las skills `edicion-*`,
`clipear-podcast` y `generar-carrusel`.

Leandro: *"que se vean diferentes cada uno, que es el mismo formato, pero la edición un poco distinta; si no se ve
como que es un copy paste uno del otro"*.


## Qué se mantiene y qué cambia
- **Igual en toda la tanda (el estilo):** letra, paleta, caja, subtítulo, ritmo, recursos firma.
- **Distinto en cada pieza:**
  1. **Hook** (primeros 2,5 a 3,5 s): tipo de arranque (cámara, palabra gigante, pantalla de color con la frase, foto o
     b-roll, par invertido) y lo que dice.
  2. **Orden de arranque:** qué entra primero (cámara / palabra / foto) y cómo se intercalan los primeros ~2,5 s.
  3. **Orden de pantallas:** dónde caen los recursos a lo largo del video.
  4. **Forma de las listas:** número gigante, píldora "1 / 3", fotos con número chico, texto que se apila, o sin lista.
     Una forma rara (ej. número gigante) va en UN solo video de la tanda.
  5. **Color dominante:** dentro de la paleta del cliente, cada pieza con su fondo principal.
  6. **Fotos y b-roll:** ninguno repetido entre piezas.
  7. **Música:** un tema distinto por pieza.

## Cómo se hace
1. **Antes de editar la primera,** armar `BRIEF_tanda.md` (o la sección "Asignación" del brief de la tanda) con una
   fila por pieza:

   | Pieza | Hook | Arranque | Lista | Color dominante | Lo que nombra, se ve | Música |
   |---|---|---|---|---|---|---|

   Mirar la tabla entera antes de seguir: dos filas con el mismo hook, el mismo arranque o el mismo color, se cambian.
   Si el texto real no tiene lo asignado (otra lista, otro par), seguir lo que dice el creador y mantener la FORMA.
2. **Usados, en la carpeta de la tanda:**
   - `usadas.txt`: fotos y b-roll usados (una ruta por línea). Leerlo justo antes de elegir: otras piezas se editan a
     la vez. Lo gastado por una pieza no va en otra.
   - `usadas.tsv` de la música (lo llena `musica.py` al pasar el control; si no, anotar a mano el tema elegido).
   - Los hooks ya hechos, en la tabla del brief (marcar "hecho").
3. **Al terminar cada pieza,** tira de cuadros (`fps=1/3`) y compararla con las ya hechas: ¿arranca igual que otra? ¿se
   repite una foto o la forma de lista? Si se parece, cambiar antes de mostrar.
4. **Al mostrar la tanda,** una línea por pieza con hook, lista, color y música, para que se vea que son distintas.

## Modelos
  (`BRIEF_comun.md` y la tabla "Asignación por clip" de `BRIEF_clip.md`).
- Logística 4: `~/Trabajo/1 Clientes/Logistica en 7 dias (amigo)/03-produccion/2026-10-18 clips Logistica 4 estilo
  comunicadores/LEEME.md`.
