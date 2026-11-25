"""Tomas y bordes de ESTE video (lo lee cortar.py). Ver ejemplo_manu/tomas.py para uno real y comentado.
Índices = posiciones en palabras/voz_large.json (palabras/indices.txt los lista: "i  inicio  fin  palabra").
Tiempos de INICIO / FIN / SACAR en tiempo de CÁMARA (= tiempo de VOZ - DESFASE)."""

# rangos de palabras (i, j) inclusive, en el orden en que se escuchan. Si una frase se dijo varias veces, la mejor toma
# (completa, sin reinicio "No... No lo cambies"); sin silencio limpio en el borde, la frase no va.
TOMAS = [(0, 10)]
# bordes a mano (índice de la primera / última palabra de la toma -> segundo de cámara), medidos sobre la energía
INICIO = {}
FIN = {}
# pausa máxima por toma (índice de su primera palabra): dejar una duda natural < 0,35 s si sacarla salta el tono
MAX_PAUSA = {}
# tramos que se sacan (t0, t1) en tiempo de cámara: ruidos, murmullos, soplidos sin palabra
SACAR = []
# texto corregido por índice (nombres propios, puntuación); None = la palabra se une a la anterior (no se muestra)
CORREGIR = {}
