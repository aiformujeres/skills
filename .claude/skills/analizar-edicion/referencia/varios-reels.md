# Un estilo se saca de varios reels, nunca de uno (03/10/26)

**Por qué:** todo lo que Leandro aprobó salió de analizar de 4 a 31 reels del creador: Heras 31 ("quedó excelente"),
Inmenta 10 (v8 aprobada), John 7 ("me encantó"), Barsol 6 ("está muy bueno"), Casaubon 4 + Loom (a la primera). La
tanda de 11 estilos del 03/10, con 1 reel cada uno y 5 vueltas criticadas por Claude, quedó entre 5,5 y 7, y Leandro
dijo que "quedaron muy mal". Con un solo reel no se sabe qué es el estilo y qué es casualidad de ese video.

## El método
1. **De 6 a 10 reels del formato que se copia.** Hay que hacer el cuadro por cuadro de todos, en
   `_analisis/por_video/` (JSON y MD). Si ya existen, no se rehacen. Con menos de 6 en ese formato, se usan los que
   haya (4 como mínimo) y se avisa.
2. **Regla del estilo:** lo que aparece en la mayoría (6 de 10 o más). Si aparece en 2 a 5, es una variante. Si
   aparece en 1, no se copia. Cada recurso del análisis y del plan lleva "en N de M".
3. **La prueba se compara contra todos los reels, en texto:** la tarjeta (`numeros.py --comparar "<Creador>"`, sin
   restringir `--videos` a uno) y el cuadro por cuadro de la prueba, en el mismo formato JSON, cruzado con los M
   (veces por minuto de cada recurso, tamaño, duración, en qué palabra entra). Es barato porque son textos, no imágenes.
4. **Las imágenes lado a lado, solo contra los 2 o 3 reels más parecidos al crudo** (mismo formato, a cámara), en
   los momentos clave. Primero se hacen los pares y después el video entero (así salió Casaubon a la primera).
5. **Lo que se puede medir lo frena `chequeo.py`** antes de mostrar y antes de cada crítica: 0 FALLA. Ruta:
   `kit/chequeo/chequeo.py`; mientras no esté subido a la skill,
   `~/Claude-bases/2026-10-03 aprendizaje aplicado - kit chequeo y prueba/kit/chequeo/chequeo.py`.
6. **Leandro ve la v1.** No hay vueltas automáticas criticadas por Claude antes de que él la mire. Después de su
   veredicto, 3 vueltas como máximo. Un estilo por chat, y 2 chats a la vez como mucho.

## Cuándo no
- Un creador con un solo formato y pocos reels (como Casaubon comunicadores, 4 + Loom): alcanza si hay tutorial o
  Loom del editor que confirme las reglas.
- Variantes sobre un video ya editado (montajes, titular-video...): no copian un estilo, no aplica.
