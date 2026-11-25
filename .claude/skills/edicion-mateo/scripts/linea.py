"""Mapa de la línea de tiempo del corte: cuadro de salida -> cuadro de la cámara (los dos a los fps del crudo)."""
import json

from comun import AQUI, CRUDO, FPS

PIEZAS = json.load(open(AQUI / "tmp/piezas.json"))          # [inicio en la línea, desde, hasta] en tiempo de cámara
PALABRAS = json.load(open(AQUI / "tmp/palabras_linea.json"))
DUR = PIEZAS[-1][0] + PIEZAS[-1][2] - PIEZAS[-1][1]
N = int(DUR * FPS)
CORTES = [round(p[0] * FPS) for p in PIEZAS]


def cuadro_camara(n):
    """La imagen cambia de pieza en el mismo cuadro que los subtítulos y las fotos (CORTES, redondeado); si cambia un
    cuadro después queda un cuadro de la pieza vieja con el subtítulo nuevo (08/10/26)."""
    t = n / FPS
    t0, a, b = PIEZAS[max(i for i, c in enumerate(CORTES) if c <= n)]
    return int(round((a + t - t0) * FPS))
