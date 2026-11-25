"""Plan del 06 de Persona (v8 aprobada el 03/10/26: "Quedó bien, la verdad"). Es el modelo para el plan de cada video:
copiarlo a T/plan.py (preparar.sh lo hace) y reescribir los bloques para el guion nuevo (referencia/estilo.md, tabla de
técnicas por frase). Escribe remotion/src/datos.ts y trabajo/efectos.json.
source "$T/config.sh" && python plan.py"""
import os, sys
sys.path.insert(0, os.path.expanduser("~/.claude/skills/edicion-inmenta/scripts"))
from inmenta import t, w, titulo, recortado, mano, libre, grot, serif, manus, puntos_mano, planos, escribir, FPS

# hook (0-1,8 s): la frase entera desde el cuadro 0, detrás de la persona; la cabeza entra en INFOPRODUCTOR mientras la
# cámara se acerca 6 % (inmenta 01)
HOOK = 1.8
B = [libre(0.0, HOOK, grot(540, 442, 120, "COACH", ls=4), grot(540, 586, 88, "CONSULTOR", ls=3),
           grot(540, 700, 66, "INFOPRODUCTOR", ls=2), detras=True)]
# bloque de dos líneas del 08: complemento en serif arriba, clave en grotesca abajo
B.append(titulo(1.8, 3.85, [w("si", t("si")), w("hoy", t("hoy")), w("estás", t("estás")), w("haciendo", t("haciendo")),
                            w("tus", t("tus"))], w("ANUNCIOS", t("anuncios")), cap=75))
# cada verbo sale de la mano de la IA y sube a su lugar (inmenta 09); cuadro = el que aparece, desde = punto del dedo
# en el cuadro siguiente (manos.swift sobre remotion/public/cuadros)
MANO = [("ESCRIBES", 116, "pulgar", 540, 370), ("EDITAS", 129, "indice", 540, 465), ("LANZAS", 148, "indice", 441, 560),
        ("TÚ", 160, "indice", 792, 560)]
B.append(mano(3.85, 6.04, [dict(txt=x, cuadro=c, desde=puntos_mano(d, c + 1), x=px, top=top) for x, c, d, px, top in MANO]))
# escalera en diagonal con cuatro tamaños (inmenta 01, toma 3)
B.append(libre(6.04, 7.45, serif(110, 378, 72, "déjame", anchor="start"), grot(112, 396, 58, "HACERLOS", anchor="start", ls=2),
               serif(430, 512, 112, w("yo", t("yo", 6)), anchor="start"),
               manus(548, 540, 250, w("por", t("por", 6)), w("ti", t("ti")), anchor="start")))
# título recortado (inmenta 10)
B.append(recortado(7.45, 9.86, [w("dedícate", 7.45), w("a", 7.45), w("tus", t("tus", 7.5))], w("CLIENTES", t("clientes"))))
B += [titulo(9.86, 11.2, [w("hacer", 9.86), w("tus", t("tus", 10.0))], w("GUIONES", t("guiones")), cap=88),
      titulo(11.2, 12.333, [w("editar", t("editar")), w("tus", t("tus", 11.3))], w("VÍDEOS", t("vídeos")), cap=100, techo=420),
      titulo(12.333, 13.6, [w("configurar", 12.333), w("tus", t("tus", 12.5))], w("CAMPAÑAS", t("campañas")), cap=72, techo=420),
      titulo(13.6, 15.7, [w("implementar", 13.6), w("una", t("una", 13.6))], w("ESTRATEGIA", t("estrategia")), cap=64)]
# el 50 partido por la cabeza, a la altura de la cara (detrás), y su complemento delante
B += [libre(15.7, 17.5, grot(260, 860, 230, w("5", t("50"))), grot(810, 860, 230, w("0", t("50"))), detras=True),
      libre(15.7, 17.5, serif(145, 840, 70, w("más de", t("más")), anchor="start"),
            serif(925, 1150, 70, w("negocios", t("negocios")), anchor="end"))]
# lista de países: serif con la palabra clave en grotesca en el medio
co = t("coaching"); eu = t("europa")
B.append(libre(17.5, 21.4,
               serif(540, 430, 70, w("coaching", co), w("y", t("y", co)), w("consultoría", t("consultoría")), w("en", t("en", t("consultoría")))),
               grot(540, 448, 52, w("LATINOAMÉRICA", t("latinoamérica")), ls=2),
               serif(540, 566, 70, w("Europa", eu), w("y", t("y", eu)), w("Estados Unidos", t("estados")))))

# cámara: un plano por corte; el golpe del blanco y negro en 11,2 s (336, donde arranca el tramo B de la IA)
GOLPE = 336
CAM = planos(golpes=[GOLPE], hook=HOOK, abierto={"B": 1.07})
# blanco y negro desde el golpe hasta "configurar"; el color vuelve en 4 cuadros
GRIS = (GOLPE, round(t("configurar") * FPS))
# efectos (casi sin sonido agregado, como inmenta): pop al aterrizar cada verbo (+3 cuadros), whoosh en el golpe, clic
# al volver el color
EF = [(c + 3, s, db) for (_, c, *_), (s, db) in zip(MANO, [("pop_burbuja.mp3", 8), ("pop_duro.mp3", 9),
                                                            ("clic_burbuja.mp3", 8), ("brillo.mp3", 10)])]
EF += [(GRIS[1], "clic_select.mp3", 6), (GOLPE + 2, "whoosh_rapido.mp3", 14)]
escribir(B, CAM, GRIS, EF)
