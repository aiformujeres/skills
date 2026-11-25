#!/usr/bin/env python3
"""Plan de UNA entrevista de edicion-yt-entrevista (preparar.py lo copia a <T>/plan.py). Se reescribe para cada video.
Necesita antes cortar.py (tmp/cortes.json). Escribe proyecto/src/datos.json y palabras.txt (salida | crudo | palabra).
uso: ~/.local/share/demucs-venv/bin/python <T>/plan.py              arma datos.json y controla las reglas
     ~/.local/share/demucs-venv/bin/python <T>/plan.py --proponer   borrador de PLANOS por quién habla (crudo/quien.json)
Tiempos de PLANOS en segundos del CRUDO (maestro) o "palabra~segundo". Reglas y claves: scripts/planos.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude/skills/edicion-yt-entrevista/scripts"))
import planos  # noqa: E402

T = Path(__file__).resolve().parent

TEMA, BAJADA = "Data Analytics", "¿Qué hace y cuánto gana?"          # pastilla de arriba (fija en doble, solo y placa)
ROTULOS = {"manu": ["Manu Casaubon", "@estudiarconmanu"],             # nombre + rol (rol: el puesto del invitado)
           "invitado": ["Nombre Apellido", "Puesto"]}

# Preguntas de Manu (segundo del crudo donde la empieza a decir, texto con la clave entre *): para --proponer
PREGUNTAS = [
    # (95.0, "¿A qué se dedica un *data analyst*?"),
]

PLANOS = [
    # Entrada a la llamada (Leandro 19/10/26 "se ve medio raro"): la intro termina en un cuadro nítido
    # ("congelar_desde" = segundo del crudo donde la cámara se queda quieta hasta el corte, antes del blur/fundido de la
    # grabación) y la doble entra con congelar < 0,4 s (lo tapa la animación de las tarjetas): nunca Manu quieto hablando.
    {"c": 0, "tipo": "intro"},                                    # p. ej. {"c": 0, "tipo": "intro", "congelar_desde": 75.17}
    # {"c": "Estamos~76", "tipo": "doble", "congelar": [76.80, 76.80]},  # entrada a la llamada (anima sola)
    # Una placa por pregunta, numeradas 1, 2, 3... en orden aunque vengan seguidas (Leandro 19/10/26): planos.py pone
    # "Pregunta N" solo. Cada una entra ~0,15 s antes de que Manu la diga; la siguiente la reemplaza cuando arranca.
    # {"c": 87.85, "tipo": "placa", "texto": "¿A qué te *dedicás*?"},                    # -> Pregunta 1
    # {"c": 90.17, "tipo": "placa", "texto": "¿Cómo terminaste *trabajando* en esto?"},  # -> Pregunta 2
    # {"c": 92.05, "tipo": "placa", "texto": "¿A qué se dedica un *data analyst*?"},     # -> Pregunta 3
    # La placa dura lo que dura la pregunta + 0,3-1 s, sin mínimo fijo: vuelve a la cámara ahí (final por energía).
    # {"c": 94.5, "tipo": "doble"},
    # {"c": 110, "tipo": "solo", "quien": "invitado"},
    # {"c": 130, "tipo": "broll", "fondo": "media/broll_1.mp4", "fondo_desde": 2.0},
    # {"c": 790, "tipo": "placa", "etiqueta": "Gracias por mirarlo", "texto": "Si te sirvió, *suscribite*"},
]

# Encuadre dentro de cada tarjeta: centro (x, y) en fracción de la cámara. Subir y si queda mucho techo.
FOCO = {"manu": [0.5, 0.45], "invitado": [0.5, 0.45], "intro": [0.5, 0.45]}

# Música: None o {"tema": id de musica.py elegir, "desde": None, "entra": 0}. 14,5 LU bajo la voz (render.sh).
# Si el audio ya trae música (la prueba con la referencia), None.
MUSICA = None
EFECTOS = []          # (segundo, nombre del banco de Tiago); el formato casi no usa

if __name__ == "__main__":
    if "--proponer" in sys.argv:
        planos.proponer(T, PREGUNTAS)
    else:
        sys.exit(0 if planos.armar(T, TEMA, BAJADA, ROTULOS, PLANOS, FOCO, MUSICA, EFECTOS) else 1)
