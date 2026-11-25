# plan() mínimo para el spec.py de edicion-heras cuando el video va en estilo Casaubon.
#
# El motor de Heras corre plan() también con --solo-audio (de ahí sale la música). Para este estilo la imagen la hace
# edicion-casaubon, así que acá va solo la música. Se pega en el spec.py del video EN LUGAR del plan() de
# spec_ejemplo_agencia.py (ese usa palabras del anuncio de la agencia y con BLOQUES nuevos da KeyError).
# Arriba del spec tienen que estar también las opciones de fluidez v4 (líneas 17-24 de spec_ejemplo_agencia.py:
# COLA_LIBRE, PAUSA_FIN_FRASE, PAUSA_FIN_COMA, ZOOM_POR_FRASE, MUSICA_EXTRA_DB, MUSICA_DUCKING_DB, MUSICA_EQ_MEDIOS_DB)
# y MUSICAS con UN tema por video, del catálogo sin copyright y sin usar en otro video (08/10/26, regla de Leandro):
#   $PY ~/Claude-bases/musica-sin-copyright/musica.py elegir --mood confiado --dur <segundos del video>
#   MUSICAS = {"A": [(os.path.expanduser("~/Claude-bases/musica-sin-copyright/pistas/<tema>.mp3"), <desde>)]}
# (<desde> = el que da `elegir`: el tramo más parejo, sin drops). control.py frena si el tema ya se usó o no es libre.
#
# Música como Rolón y como la v4 aprobada: el hook va sin música y entra con la primera pantalla de color (~3-7 s);
# silencio corto antes del remate; 14-18 LU bajo la voz mientras habla (objetivo 15,5; lo mide control.py). Cambiar los bloques y palabras de ejemplo por las del video
# (at("palabra", "Bxx") = segundo de salida de esa palabra en ese bloque; fin_bloque("Bxx") = donde termina el bloque).
# Probado el 30/09/26 con el spec del 06.


def plan(at, fin_bloque, dur):
    archivo, desde = MUSICAS[os.environ.get("MUSICA", "A")][0]  # noqa: F821 (os y MUSICAS están en el spec)
    entra = fin_bloque("B02")            # donde termina el hook: ahí arranca la música
    remate = at("14", "B08")             # la palabra del remate: la música se corta antes y vuelve después
    vuelve = fin_bloque("B09")
    musica = [   # un solo tema: después del remate sigue desde donde habría llegado (no arranca otro)
        {"archivo": archivo, "desde_pista": desde, "ini": entra, "fin": remate - 0.35, "debajo_db": 10,
         "fade_out": 0.02},
        {"archivo": archivo, "desde_pista": desde + (vuelve - entra), "ini": vuelve, "fin": dur, "debajo_db": 10,
         "fade_out": 0.4},
    ]
    return {"modos": [], "eventos": [], "gigantes": [], "sonido": {"musica": musica, "efectos": []},
            "ocultar_sub": []}
