"""Plan de edicion estilo Heras v2: todo dentro de la zona segura de Reels (y 270-1248, x 65-1015),
con imagenes y clips generados en Higgsfield y dos versiones de musica (MUSICA=A beats, MUSICA=B corporativo)."""
import os

CRUDO = "crudo/crudo.mov"
PALABRAS = "palabras/crudo.json"
# crudo ya girado (ancho, alto) y filtro ffmpeg para girarlo: este se grabo de costado ("null" si ya viene vertical)
SRC = (1080, 1620)
GIRO = "transpose=1"
# segundos de entrada con IA antes del video (intro.py); 0 si no hay
INTRO_S = 1.2

UMBRAL_DB = -48.0
HUECO = 0.22
PRE, POST = 0.05, 0.09

# Fluidez y musica (aprobado 30/09/26 con el 06 de Persona: "quedo excelente"). Ver SKILL.md seccion G.
COLA_LIBRE = True           # la ultima pieza de cada bloque termina donde termina de verdad la palabra (tope 120 ms)
PAUSA_FIN_FRASE = 0.24      # aire al cerrar una idea (solo donde suena musica debajo: el motor lo decide solo)
PAUSA_FIN_COMA = 0.0
ZOOM_POR_FRASE = True       # en cara, el zoom cambia al empezar una frase, no en cada pieza
MUSICA_EXTRA_DB = 2.0       # musica ~13,5 dB debajo de la voz mientras habla
MUSICA_DUCKING_DB = 4.0     # baja cuando el habla y vuelve en las pausas
MUSICA_EQ_MEDIOS_DB = -3.0  # recorte de 2,5 kHz en la musica
UNIONES_PAREJAS = True      # 01/10/26: tope al silencio real de cada union (0,16 s en frase, 0,30 al cerrar idea con
                            # musica, PAUSA_REMATE antes del remate). Sin esto el 07 de Persona quedo con uniones de 0,4 s
TRANSICION = 0.32

# camara a pantalla completa: ojos del crudo girado (y=617) quedan en y=589 de salida
CARA = (530, 617)
OJOS_SRC, OJOS_OUT = 617, 589
ZOOM_A, ZOOM_B = 1.12, 1.24

# hablante en circulo (modo "panel"): abajo a la izquierda, dentro de la zona segura
# recuadro grande como la v1 (pedido 28/09): ancho completo, cara y subtitulo dentro de la zona segura;
# la parte de abajo del recuadro (pecho) puede quedar bajo la interfaz de Meta
PIP_RECT = (120, 690, 840, 840)      # cuadrado grande como la v1 (pedido 28/09), subido a la zona segura
PIP_VENT = (0, 300, 1080, 1080)
PIP_RADIO = 56
PIP_ANILLO = False

SUB_TAM, SUB_Y_CARA = 62, 1130          # bajo el menton, por encima de 1248
SUB_TAM_PIP, SUB_X_PIP, SUB_Y_PIP, SUB_W_PIP = 58, 540, 1216, 780
GIG_Y_CARA, GIG_TAM_CARA = 1150, 175
GIG_Y_PANEL = 440

# look premium (29/09): su video desenfocado de fondo, tarjetas de vidrio, serif en etiquetas, entradas suaves
FONDO_VIDEO = True
VIDRIO = True
SERIF_ETIQUETAS = True
ENTRADA_DESENFOQUE = True
POP_GIGANTE = 1.04
PIP_BORDE_FINO = True
SERIF = "InstrumentSerif-Regular.ttf"
SERIF_I = "InstrumentSerif-Italic.ttf"
BLANCO = (255, 255, 255, 255)

BLOQUES = [
    {"id": "B01", "ini": 0.10, "fin": 5.40, "texto": "Pero, pero, pero. Coaches, consultores, infoproductores y negocios de servicio."},
    {"id": "B02", "ini": 7.00, "fin": 8.85, "texto": "Quiero hacer los anuncios para ti."},
    {"id": "B03", "ini": 10.45, "fin": 13.25, "texto": "Y así es como funciona. Mi equipo escribe los guiones,"},
    {"id": "B04", "ini": 18.40, "fin": 20.99, "texto": "edita tus anuncios, configuramos tus campañas"},
    {"id": "B05", "ini": 21.67, "fin": 24.15, "texto": "y lanzamos una estrategia comprobada"},
    {"id": "B06", "ini": 25.70, "fin": 27.80, "texto": "y en menos de 14 días estamos activos."},
    {"id": "B07", "ini": 29.30, "fin": 38.40, "texto": "Después trabajamos contigo uno a uno durante 16 semanas optimizando mes a mes"},
    {"id": "B08", "ini": 39.90, "fin": 42.95, "texto": "hasta que esos anuncios estén trayendo clientes calificados."},
    {"id": "B09", "ini": 53.90, "fin": 59.55, "texto": "Y lo podemos hacer porque hemos trabajado con más de 50 negocios de coaching, consultoría y servicio online"},
    {"id": "B10", "ini": 62.20, "fin": 65.10, "texto": "en toda Latinoamérica, Europa y Estados Unidos."},
    {"id": "B11", "ini": 67.45, "fin": 70.15, "texto": "Y nos destacamos con respecto a todas las agencias"},
    {"id": "B12", "ini": 73.60, "fin": 75.95, "texto": "porque hacemos creativos todos los días."},
    {"id": "B13", "ini": 77.15, "fin": 80.25, "texto": "Literal, cada día probamos algo nuevo."},
    {"id": "B14", "ini": 80.95, "fin": 82.50, "texto": "Y eso no lo hace nadie."},
    {"id": "B15", "ini": 83.00, "fin": 84.45, "texto": "Y eso te da volumen."},
    {"id": "B16", "ini": 86.05, "fin": 94.45, "texto": "Que tus anuncios nunca se fatiguen y que puedas delegar la coordinación y la operación para poder escalar tus anuncios."},
    {"id": "B17", "ini": 96.70, "fin": 101.60, "texto": "Y así fue como hemos ayudado a más de 5 ganadores de los Skool Games."},
    {"id": "B18", "ini": 113.90, "fin": 119.35, "texto": "De hecho, hemos trabajado con más de 10 negocios que han facturado más de 200 mil dólares al mes."},
    {"id": "B19", "ini": 122.65, "fin": 125.20, "texto": "Y si quieres escalar con anuncios que realmente funcionan,"},
    {"id": "B20", "ini": 132.25, "fin": 133.40, "texto": "haz clic acá abajo"},
    {"id": "B21", "ini": 135.15, "fin": 136.25, "texto": "y agenda una reunión."},
    {"id": "B22", "ini": 137.80, "fin": 139.95, "texto": "Así te vamos a mostrar el paso a paso"},
    {"id": "B23", "ini": 144.30, "fin": 145.72, "texto": "de cómo es trabajar con nosotros."},
    {"id": "B24", "ini": 149.35, "fin": 149.85, "texto": "Nos vemos."},
]

# dB que se suman al pico de cada efecto segun el tipo (29/09: con los picos de abajo sin ajustar, el whoosh_barrido
# quedaba a -0,7 dB del promedio de la voz). efectos_premiere.py ve este dict y no vuelve a bajarlos.
AJUSTE_EFECTOS = {"whoosh": -10, "riser": -10, "impacto": -8, "resto": -4}

VERDE = (83, 255, 29, 255)
DORADO = (245, 197, 66, 255)

MUSICAS = {
    "A": [("audio_lib/pixabay/melodigne-dopamine-579147.mp3", 22.0),
          ("audio_lib/pixabay/melodigne-structure-286462.mp3", 28.0),
          ("audio_lib/pixabay/melodigne-victory-road-455776.mp3", 9.0)],
    "B": [("audio_lib/pixabay/audiocopper-confident-608253.mp3", 34.0),
          ("audio_lib/pixabay/nickogloire-inspirational-pop-upbeat-250548.mp3", 36.0),
          ("audio_lib/pixabay/jeremusic70-inspiring-cinematic-journey-no-copyright-music-186481.mp3", 125.0)],
}


def plan(at, fin_bloque, dur):
    M, E, G, SFX = [], [], [], []

    def sfx(nombre, t, pico=-14, **kw):
        # ajuste por tipo (pedido 29/09: los whoosh y los golpes tapaban la voz)
        tipo = next((k for k in AJUSTE_EFECTOS if k in nombre), "resto")
        SFX.append({"archivo": nombre, "t": t, "pico_db": pico + AJUSTE_EFECTOS[tipo], **kw})

    def tics(t0, dur_, n, pico=-24):
        for i in range(n):
            sfx("tic", t0 + dur_ * (1 - (1 - (i + 1) / n) ** 3), pico)

    def a_panel(t):
        M.append({"t": t, "modo": "panel"}); sfx("whoosh_barrido", t, -15, adelanto=0.12)

    def a_cara(t, zoom=ZOOM_A, fijo=False, whoosh=True):
        M.append({"t": t, "modo": "cara", "zoom": zoom, "fijo": fijo})
        if whoosh: sfx("whoosh_barrido", t, -17, adelanto=0.12)

    def imagen(nombre, ini, fin, x, y, ancho, t=None, **kw):
        E.append({"tipo": "imagen", "archivo": nombre, "ini": ini, "fin": fin, "x": x, "y": y, "ancho": ancho,
                  "t": ini if t is None else t, **kw})

    # ---------------- HOOK (sin musica): PERO x3 con zoom que empuja
    p = [at("pero", "B01", i) for i in range(3)]
    M.append({"t": 0.0, "modo": "cara", "zoom": ZOOM_A, "fijo": True})
    M.append({"t": p[1], "modo": "cara", "zoom": 1.24, "fijo": True})
    M.append({"t": p[2], "modo": "cara", "zoom": 1.36, "fijo": True})
    coaches = at("coaches", "B01")
    textos = ["PERO", "PERO, PERO", "PERO, PERO, PERO"]
    for i in range(3):
        G.append({"ini": 0.0 if i == 0 else p[i], "fin": p[i + 1] if i < 2 else coaches, "chica": [],
                  "grande": textos[i], "t_grande": 0.0 if i == 0 else p[i], "pop": 1.18})
        sfx("impacto_zoom", max(p[i] - 0.02, 0), -13 + 2 * i)
    a_panel(coaches)
    quiero = at("quiero", "B02")
    items = [("Coaches", "coaches", 300, 375), ("Consultores", "consultores", 770, 375),
             ("Infoproductores", "infoproductores", 265, 500), ("Negocios de servicio", "negocios", 755, 500)]
    E.append({"tipo": "pildoras", "ini": coaches, "fin": quiero, "items": [
        {"txt": t, "t": at(w, "B01"), "x": x, "y": y, "tam": 38, "alto": 88} for t, w, x, y in items]})
    for _, w, _, _ in items:
        sfx("pop_burbuja", at(w, "B01"), -17)
    # promesa con numero antes del segundo 8 (palabra 3D)
    y_b03 = at("y", "B03")
    E.append({"tipo": "titulo", "ini": quiero, "fin": y_b03, "y": 312, "lineas": [
        ("En menos de", SERIF_I, 76, 0, BLANCO)]})
    E.append({"tipo": "titulo", "ini": quiero + 0.12, "fin": y_b03, "y": 520, "lineas": [
        ("14 DÍAS", "Anton-Regular.ttf", 250, 0, BLANCO)]})
    sfx("brillo_whoosh", quiero - 0.15, -18)

    # ---------------- SECCION A (musica 1): como funciona
    sfx("impacto_grave", y_b03, -7)
    a_cara(y_b03, whoosh=False)
    G.append({"ini": y_b03, "fin": at("mi", "B03"), "chica": [], "grande": "ASÍ FUNCIONA", "t_grande": at("así", "B03")})
    sfx("pop_duro", at("así", "B03"), -15)
    mi = at("mi", "B03")
    a_panel(mi)
    chk = [("Escribe los guiones", at("escribe", "B03"), "guion"), ("Edita tus anuncios", at("edita", "B04"), "edicion"),
           ("Configura tus campañas", at("configuramos", "B04"), "campana"),
           ("Estrategia comprobada", at("lanzamos", "B05"), "estrategia")]
    y_b06 = at("y", "B06")
    E.append({"tipo": "checklist", "ini": mi, "fin": y_b06, "y": 420, "uno_por_vez": True, "alto": 170,
              "letra": 54, "tam_icono": 150, "items": [{"txt": t, "t": tt, "icono": ic} for t, tt, ic in chk]})
    for _, tt, _ in chk:
        sfx("clic_check", tt + 0.18, -13)
    estamos = at("estamos", "B06")
    despues = at("después", "B07")
    E.append({"tipo": "titulo", "ini": y_b06, "fin": estamos, "y": 405, "lineas": [
        ("14 DÍAS", "Anton-Regular.ttf", 200, 0, BLANCO)]})
    E.append({"tipo": "calendario", "ini": y_b06, "fin": estamos, "y": 546, "n": 14, "sin_titulo": True,
              "cols": 14, "celda": 52, "gap": 8, "color_lleno": (245, 245, 245, 255),
              "t_llenar": at("menos", "B06"), "cada": 0.05, "t_ok": 999})
    tics(at("menos", "B06"), 0.7, 7)
    # golpe IA: el cohete despega en "estamos activos"
    E.append({"tipo": "clip", "archivo": "higgsfield/v_cohete.mp4", "modo": "area", "rect": (390, 290, 300, 300),
              "ini": estamos, "fin": despues, "desde": 0.3, "velocidad": 1.25})
    E.append({"tipo": "pildoras", "ini": at("activos", "B06"), "fin": despues, "items": [
        {"txt": "Activos", "t": at("activos", "B06"), "x": 540, "y": 555, "icono": "check", "tam": 46, "alto": 96}]})
    sfx("whoosh_rapido", estamos, -12, recorte=(0, 1.2), fade_out=0.3)
    sfx("ding_logro", at("activos", "B06"), -15)

    a_cara(despues)
    G.append({"ini": at("durante", "B07"), "fin": at("optimizando", "B07"), "chica": [],
              "grande": "16 SEMANAS", "t_grande": at("16", "B07")})
    sfx("impacto_zoom", at("16", "B07"), -11)
    opt = at("optimizando", "B07")
    a_panel(opt)
    y_b09 = at("y", "B09")
    t_mes = at("mes", "B07", 0)
    E.append({"tipo": "linea", "ini": opt, "fin": y_b09, "y": 362, "alto": 196, "tam_titulo": 80, "sep_titulo": 48,
              "titulo": "MES A MES", "t_dibujar": t_mes, "dur": max(1.0, at("calificados", "B08") - t_mes),
              "etiquetas_x": ["Mes 1", "Mes 2", "Mes 3", "Mes 4"],
              "etiqueta": "Clientes calificados", "t_etiqueta": at("clientes", "B08"),
              "color": (255, 255, 255, 255), "fondo_etiqueta": (255, 255, 255, 235), "color_etiqueta": (12, 12, 16, 255)})
    sfx("brillo_whoosh", at("clientes", "B08") - 0.3, -20)
    sfx("ding_atencion", at("clientes", "B08"), -16)

    # prueba: +50 negocios, rubros y regiones
    a_cara(y_b09)
    mas = at("más", "B09")
    a_panel(mas)
    y_b11 = at("y", "B11")
    t50 = at("50", "B09")
    coach = at("coaching", "B09")
    imagen("mundo", mas, coach, 260, 440, 170, flotar=True, circulo_vidrio=True)
    E.append({"tipo": "contador", "ini": mas, "fin": coach, "x": 620, "y": 405, "desde": 0, "hasta": 50, "fmt": "+{}",
              "t_contar": t50 - 0.25, "dur": 0.9, "tam": 190, "sub": "negocios", "tam_txt": 50})
    tics(t50 - 0.25, 0.9, 8)
    en10 = at("latinoamérica", "B10")
    rub = [("Coaching", "coaching", 300, 380), ("Consultoría", "consultoría", 770, 380), ("Servicio online", "servicio", 540, 505)]
    E.append({"tipo": "pildoras", "ini": at("coaching", "B09"), "fin": en10, "items": [
        {"txt": t, "t": at(w, "B09"), "x": x, "y": y, "icono": "check", "tam": 48, "alto": 102} for t, w, x, y in rub]})
    reg = [("Latinoamérica", "latinoamérica", 300, 380), ("Europa", "europa", 790, 380), ("Estados Unidos", "estados", 540, 505)]
    E.append({"tipo": "pildoras", "ini": en10, "fin": y_b11, "items": [
        {"txt": t, "t": at(w, "B10"), "x": x, "y": y, "tam": 48, "alto": 102} for t, w, x, y in reg]})
    for _, w, _, _ in rub: sfx("pop_burbuja", at(w, "B09"), -17)
    for _, w, _, _ in reg: sfx("pop_burbuja", at(w, "B10"), -17)

    # nosotros contra todas las agencias
    a_cara(y_b11)
    todas = at("todas", "B11")
    a_panel(todas)
    lit = at("literal", "B13")
    dias = at("días", "B12")
    E.append({"tipo": "duelo", "ini": todas, "fin": lit, "y": 448, "t_revelar": dias, "ancho": 430, "alto": 280,
              "letra": 44, "icono_dy": 48, "r_icono": 30,
              "a": {"txt": "Todas las\nagencias", "t": todas}, "b": {"txt": "Creativos\ntodos\nlos días", "t": at("creativos", "B12")}})
    sfx("ding_servicio", dias, -14)
    y_b14 = at("y", "B14")
    E.append({"tipo": "grilla", "ini": lit, "fin": y_b14, "y": 372, "cols": 10, "filas": 3, "celda": 70, "gap": 8,
              "titulo": "CADA DÍA", "tam_titulo": 70, "sep_titulo": 48, "t_llenar": at("cada", "B13"), "cada": 0.03})
    tics(at("cada", "B13"), 0.9, 10, -26)

    # remate con la musica cortada
    a_cara(y_b14, ZOOM_B, fijo=True, whoosh=False)
    G.append({"ini": y_b14, "fin": fin_bloque("B14"), "chica": [], "grande": "NADIE", "t_grande": at("nadie", "B14")})
    sfx("pop_duro", at("nadie", "B14"), -14)

    # ---------------- SECCION B (musica 2): volumen, golpe IA a pantalla completa
    y_b15 = at("y", "B15")
    fin15 = fin_bloque("B15")
    a_cara(y_b15, ZOOM_A, whoosh=False)
    # como la v1: cara, flash y VOLUMEN gigante (sin los celulares de IA, pedido 28/09)
    E.append({"tipo": "flash", "ini": y_b15, "fin": y_b15 + 0.1})
    sfx("impacto_intro", y_b15, -6, fade_out=1.5)
    G.append({"ini": y_b15, "fin": fin15, "chica": [], "grande": "VOLUMEN", "t_grande": at("volumen", "B15"),
              "glow": ((255, 255, 255, 120), 22)})
    sfx("pop_duro", at("volumen", "B15"), -13)
    nunca = at("nunca", "B16")
    a_panel(nunca)
    y_b17 = at("y", "B17")
    ben = [("Nunca se fatiguen", "nunca", 326), ("Delegar la coordinación", "delegar", 413),
           ("y la operación", "operación", 500), ("Escalar tus anuncios", "escalar", 587)]
    E.append({"tipo": "pildoras", "ini": nunca, "fin": y_b17, "items": [
        {"txt": t, "t": at(w, "B16"), "x": 540, "y": y, "icono": "check", "tam": 42, "alto": 76} for t, w, y in ben]})
    for _, w, _ in ben: sfx("clic_check", at(w, "B16") + 0.05, -13)

    # ---------------- SECCION C (musica 3): resultados
    sfx("riser_reverso", y_b17, -15, recorte=(8.2, 10.07), adelanto=1.85)
    sfx("impacto_grave", y_b17, -7)
    a_cara(y_b17, whoosh=False)
    mas17 = at("más", "B17")
    a_panel(mas17)
    t10 = at("10", "B18")
    t5 = at("5", "B17")
    imagen("trofeo", mas17, t10, 300, 450, 150, t=t5 - 0.2, flotar=True, circulo_vidrio=True)
    E.append({"tipo": "contador", "ini": mas17, "fin": t10, "x": 650, "y": 452, "desde": 0, "hasta": 5, "fmt": "{}",
              "t_contar": t5 - 0.2, "dur": 0.6, "tam": 240, "sobre": "Más de", "tam_txt": 64})
    E.append({"tipo": "titulo", "ini": at("ganadores", "B17"), "fin": t10, "y": 588, "lineas": [
        ("ganadores de los Skool Games", SERIF, 64, 0, BLANCO)]})
    tics(t5 - 0.2, 0.6, 5)
    sfx("brillo", at("ganadores", "B17"), -19, recorte=(0, 1.8), fade_out=0.6)
    fin18 = fin_bloque("B18")
    t200 = at("200", "B18")
    fin_cuenta = t200 - 0.5 + 1.3
    fase2 = t200 - 0.55
    imagen("dinero", t10, fase2, 330, 445, 170, circulo_vidrio=True)
    E.append({"tipo": "pildoras", "ini": t10, "fin": fase2, "items": [
        {"txt": "+10 negocios", "t": t10, "x": 700, "y": 445, "tam": 60, "alto": 124}]})
    sfx("pop_burbuja", t10, -16)
    E.append({"tipo": "titulo", "ini": fase2, "fin": fin18, "y": 316, "lineas": [
        ("facturan más de", SERIF_I, 66, 0, BLANCO)]})
    E.append({"tipo": "contador", "ini": fase2, "fin": fin18, "y": 452, "desde": 0, "hasta": 200000,
              "fmt": "${:,}", "t_contar": t200 - 0.5, "dur": 1.3, "tam": 200})
    E.append({"tipo": "titulo", "ini": fase2, "fin": fin18, "y": 590, "lineas": [
        ("dólares al mes", SERIF, 62, 0, BLANCO)]})
    tics(t200 - 0.5, 1.3, 11)
    sfx("ding_logro", fin_cuenta, -15)

    # ---------------- CTA (sin boton propio: Meta pone el suyo abajo)
    y_b19 = at("y", "B19")
    a_cara(y_b19, whoosh=False)
    haz = at("haz", "B20")
    E.append({"tipo": "cta", "ini": haz, "fin": fin_bloque("B21") + 0.1, "y": 1215, "boton": None, "t_tap": 999})
    sfx("whoosh_aire", haz, -18, adelanto=0.1, recorte=(0, 0.9))
    sfx("clic_select", at("agenda", "B21"), -12)
    asi22 = at("así", "B22")
    a_panel(asi22)
    E.append({"tipo": "regalo", "ini": asi22 + 0.15, "fin": fin_bloque("B23") + 0.05, "y": 445, "escala": 0.4,
              "titulo": "PASO A PASO"})
    sfx("brillo_whoosh", asi22, -19)
    nos = at("nos", "B24")
    M.append({"t": nos, "modo": "cara", "zoom": ZOOM_A, "corte": True})
    E.append({"tipo": "cta", "ini": nos, "fin": dur + 1, "y": 1215, "boton": None, "t_tap": 999})

    # ---------------- musica por secciones (version por variable MUSICA)
    pistas = MUSICAS[os.environ.get("MUSICA", "A")]
    musica = [
        {"archivo": pistas[0][0], "desde_pista": pistas[0][1], "ini": y_b03, "fin": y_b14 - 0.12, "debajo_db": 10,
         "fade_out": 0.02},
        {"archivo": pistas[1][0], "desde_pista": pistas[1][1], "ini": y_b15, "fin": y_b17 - 0.05, "debajo_db": 9,
         "fade_out": 0.08},
        {"archivo": pistas[2][0], "desde_pista": pistas[2][1], "ini": y_b17, "fin": dur, "debajo_db": 9,
         "fade_out": 0.4, "bajar": [{"ini": y_b19, "fin": haz, "db": 9}, {"ini": haz, "fin": dur, "db": 15}]},
    ]
    return {"modos": M, "eventos": E, "gigantes": G, "sonido": {"musica": musica, "efectos": SFX},
            "ocultar_sub": []}
