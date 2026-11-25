#!/usr/bin/env python3
"""EJEMPLO REAL (Manu v4c, entregado el 08/10/26; va en <proyecto>/trabajo/plan.py). Las rutas "p:pinterest/..."
son de la carpeta de Manu: sirven de modelo, no para otro video.

Plan de "La guerra del arte" (Manu) en estilo Mateo, formas de Ddh0JsbNJ7D (sentado, primer plano medio):
clip ancho detrás de la cabeza + fotos sobre el pecho, par, trío y cuatro en cascada, una sobre el cuerpo, chica arriba
+ abajo, racimo arriba, solo el clip, ráfaga en "todo el mundo" y vacío en las frases fuertes. Todo con b-roll de Manu
(catálogo en broll/catalogo.md; n = fila de _indice.csv).

JUEGOS: (frase, forma, [(palabra que la dispara, lugar, imagen)]). La primera imagen entra con la frase; las demás en el
bloque de subtítulo de su palabra; al empezar la frase siguiente se va todo en un cuadro.
Imagen: "f:n" foto · "v:n:x" cuadro del video n al x (0-1) de su duración · "c:n:x" clip que se mueve desde x.
Lugares: clip (detrás de la cabeza), A / C / B / D (cascada: izquierda desde el mentón, derecha más abajo, centro la más
baja, cuarta abajo a la izquierda), izq / der (a los costados, sin tapar el libro), cuerpo, chica (arriba al costado),
r0-r2 (racimo arriba), rafaga (pila que entra de a una cada 3 cuadros). Arriba (clip, chica, racimo) va detrás de Manu."""

JUEGOS = [
    ("Steven Pressfield escribió sin querer uno de los mejores libros de marca personal que existe.", "clip + costados",
     [("Steven", "clip", "c:505:0.15"), ("de", "izq", "p:pinterest/00-escribio/c/pinterest_14707136282656647_1293644097.png"), ("de", "der", "f:17")]),
    ("El libro se llama La guerra del arte.", "vacío", []),                                   # el libro lo muestra él
    ("Y aunque no habla literalmente de marca personal,", "par",
     [("Y", "A", "p:pinterest/02-no-habla/b/pinterest_591730838559269783.jpg"), ("de", "C", "p:pinterest/02-no-habla/b/pinterest_563018700077084_3197540659.jpg")]),
    ("para mí es una masterclass de por qué tanta gente con talento y experiencia", "clip + abajo",
     [("para", "clip", "c:22:0.35"), ("de", "A", "p:pinterest/03-talento/a/pinterest_34621490882024917_3907725297.jpg"), ("con", "C", "p:pinterest/03-talento/b/pinterest_4292562141357340_2517676557.jpg"), ("y", "B", "v:483:0.8")]),
    ("nunca termina mostrándose al mundo como quisieran.", "racimo",
     [("nunca", "r0", "p:pinterest/04-mostrarse/b/pinterest_492649955156175_530815736.png"), ("al", "r1", "p:pinterest/04-mostrarse/b/pinterest_3518505955636156_2723966446.jpg"), ("como", "r2", "p:pinterest/04-mostrarse/a/pinterest_93942342227457126_1708503069.jpg")]),
    ("Si no lo leíste deberías,", "vacío", []),
    ("pero en este video te lo voy a resumir en cinco puntos.", "chica",
     [("pero", "chica", "p:pinterest/04-mostrarse/a/pinterest_5066618331718981_203271152.jpg")]),
    ("Lección número uno del libro, no te faltan ideas.", "trío",
     [("Lección", "A", "p:pinterest/07-ideas/a/pinterest_11188699073625257.jpg"), ("no", "C", "p:pinterest/07-ideas/a/pinterest_4601623410401260608.jpg"), ("ideas", "B", "p:pinterest/07-ideas/a/pinterest_36521446973697864.jpg")]),
    ("Tu problema en realidad es la resistencia.", "solo clip", [("Tu", "clip", "c:511:0.4")]),
    ("La resistencia es una fuerza invisible que te impide hacer eso que viniste a hacer al mundo.", "chica + abajo",
     [("La", "chica", "p:pinterest/09-resistencia/b/pinterest_2251868559387536_4218016673.jpg"), ("fuerza", "A", "p:pinterest/09-resistencia/a/pinterest_338262622036644281.png"), ("que", "C", "p:pinterest/09-resistencia/a/pinterest_22518066882348457_807411706.jpg"), ("eso", "B", "p:pinterest/09-resistencia/b/pinterest_12455336472003464_2426148448.png")]),
    ("Es el famoso tengo que pensar un poco más, tengo que armar una mejor estrategia.", "cuatro",
     [("Es", "A", "p:pinterest/10-pensar/a/pinterest_102386591523350461.jpg"), ("tengo", "C", "p:pinterest/10-pensar/a/pinterest_297800594132013642.jpg"), ("tengo", "B", "p:pinterest/10-pensar/b/pinterest_1970393584027109.jpg"), ("una", "D", "p:pinterest/10-pensar/b/pinterest_50313720831977172_2678136431.jpg")]),
    ("El mes que viene va a ser ideal que yo arranque con esto, pero ahora no.", "par",
     [("El", "A", "p:pinterest/11-ahora-no/p/pinterest_1145532855466543616.png"), ("pero", "C", "p:pinterest/11-ahora-no/p/pinterest_21251429488168733_662016128.png")]),
    ("Y no es que te falta claridad, es que estás cayendo en la resistencia.", "una",
     [("Y", "cuerpo", "p:pinterest/12-claridad/a/pinterest_e1_AfqPShwrz_0gZpm7XRnF3iL85aIOdQFopYtIZ4RrN1nBlbUPfW8.jpg")]),
    ("Lección número dos. Dejá de esperar a sentirte listo.", "racimo",
     [("Lección", "r0", "p:pinterest/13-esperar/b/pinterest_26599454046741760_3913652805.png"), ("Dejá", "r1", "p:pinterest/13-esperar/a/pinterest_12244230231333427.jpg"), ("sentirte", "r2", "p:pinterest/13-esperar/b/pinterest_4011087182120144.jpg")]),
    ("Ya estás listo para comunicar, simplemente tenés que prender la cámara y ya está.", "clip + abajo",
     [("Ya", "clip", "c:510:0.1"), ("simplemente", "A", "v:7:0.3"), ("la", "C", "v:108:0.8")]),
    ("Pressfield separa a dos personas.", "una", [("Pressfield", "cuerpo", "p:pinterest/15-dos-personas/a/pinterest_146155950402770529_2235792377.png")]),
    ("A los amateurs y a los profesionales.", "par",
     [("A", "A", "p:pinterest/16-amateur-pro/a/pinterest_e1_AfqPShwAo4hUQv9pcQr5slqk8FT-D-PO2AOxeYE_6z9LI2LVpTk.jpg"), ("profesionales", "C", "p:pinterest/16-amateur-pro/b/pinterest_8162843069391320.jpg")]),
    ("El amateur es el que piensa que algo le falta y que, bueno, puede ir haciéndolo de a poquito.", "trío",
     [("El", "A", "p:pinterest/17-de-a-poquito/b/pinterest_1688918607061533.jpg"), ("algo", "C", "p:pinterest/17-de-a-poquito/a/pinterest_77687162325464715.jpg"), ("puede", "B", "p:pinterest/21-importante/b/pinterest_102808803989418472_2416308588.jpg")]),
    ("Y el profesional es el que se lo toma en serio, aunque todavía no sea perfecto lo que hace.", "clip + abajo",
     [("Y", "clip", "c:32:0.3"), ("se", "A", "p:pinterest/18-en-serio/a/pinterest_22447698139480309.jpg"), ("perfecto", "C", "p:pinterest/18-en-serio/b/pinterest_115686284175607578.png")]),
    ("Lección número tres. Tenés que tratar a tu marca como un oficio.", "una", [("Lección", "cuerpo", "p:pinterest/19-oficio/a/pinterest_703756189605443_2236504153.jpg")]),
    ("No podés construir tu marca personal en tu tiempo libre.", "par",
     [("No", "A", "p:pinterest/20-tiempo-libre/b/pinterest_303570831156141664_1932143838.jpg"), ("en", "C", "p:pinterest/20-tiempo-libre/a/pinterest_937945059907682956_2505824254.jpg")]),
    ("Tenés que tratarlo literalmente como un punto de mejora e importante en tu vida.", "cuatro",
     [("Tenés", "A", "v:509:0.2"), ("literalmente", "B", "p:pinterest/21-importante/a/pinterest_916201117960212896_83256292.jpg"), ("punto", "C", "p:pinterest/21-importante/b/pinterest_296322850506569367.jpg"), ("en", "D", "p:pinterest/21-importante/a/pinterest_1117033513863099869.png")]),
    ("Lección número cuatro. No negocies nunca con la resistencia.", "solo clip", [("Lección", "clip", "c:525:0.3")]),
    ("Si te propusiste grabar el jueves,", "una", [("Si", "cuerpo", "v:669:0.5")]),
    ("No negocies con ese horario que te propusiste.", "par",
     [("No", "A", "p:pinterest/24-horario/a/pinterest_378654281195688928_2949448888.png"), ("negocies", "C", "p:pinterest/24-horario/b/pinterest_357825132921409528_369030485.jpg")]),
    ("No lo cambies por algo del trabajo.", "chica + abajo",
     [("No", "chica", "p:pinterest/25-trabajo/a/pinterest_329185054037539724_1618312554.png"), ("lo", "A", "p:pinterest/25-trabajo/b/pinterest_1121537113486392430_3970901960.png"), ("algo", "C", "p:pinterest/25-trabajo/a/pinterest_98727416830756315.jpg")]),
    # v4 (08/10/26): fuera "No lo cambies porque alguien te pidió charlar." (no tenía corte limpio)
    ("Porque si cambiás tu horario de grabar y de ponerte a crear con tu marca personal,", "clip + abajo",
     [("Porque", "clip", "c:527:0.2"), ("horario", "A", "p:pinterest/27-crear/a/pinterest_750482725451048230_3327590433.jpg"), ("y", "C", "p:pinterest/33-contenido/a/pinterest_158259374403765166_256298224.jpg"), ("con", "B", "p:pinterest/27-crear/a/pinterest_60376451249405535_1230294353.jpg")]),
    ("es porque estás cayendo en la resistencia.", "vacío", []),
    ("Lección número cinco. Tu trabajo no es gustarle a todos.", "trío",
     [("Lección", "A", "p:pinterest/29-gustarle/b/pinterest_166351779982746454.jpg"), ("Tu", "C", "p:pinterest/29-gustarle/b/pinterest_43628690137614960_232638360.png"), ("gustarle", "B", "p:pinterest/29-gustarle/a/pinterest_905997650063033087_3421111938.jpg")]),
    ("Es hacer tu trabajo.", "una", [("Es", "cuerpo", "p:pinterest/30-tu-trabajo/a/pinterest_281543726635177.jpg")]),
    ("No tenés que hacer contenido para que a todo el mundo le guste.", "ráfaga",
     [("No", "A", "p:pinterest/31-todo-el-mundo/c/pinterest_26529085301155932.jpg"),
      ("todo", "rafaga", ["p:pinterest/31-todo-el-mundo/a/pinterest_9359111722737883_816984951.jpg", "p:pinterest/31-todo-el-mundo/b/pinterest_588493876353094137_1852439429.jpg", "p:pinterest/31-todo-el-mundo/b/pinterest_9499849211270765_3676799445.jpg", "p:pinterest/31-todo-el-mundo/b/pinterest_8514686786554134.jpg", "p:pinterest/31-todo-el-mundo/b/pinterest_469852173647853469_2725334159.jpg"])]),
    ("Sacate esa presión.", "solo clip", [("Sacate", "clip", "c:653:0.2")]),
    ("Tenés que hacer contenido.", "par", [("Tenés", "A", "p:pinterest/33-contenido/a/pinterest_166773992449174713.jpg"), ("contenido", "C", "p:pinterest/33-contenido/b/pinterest_303430093673293834.png")]),
    ("Punto.", "vacío", []),
    ("Este libro, la verdad, te puede cambiar la vida.", "solo clip", [("Este", "clip", "c:637:0.3")]),
    ("Si querés un video donde explico en profundidad las claves de este libro, te va a servir muchísimo para tu marca.",
     "clip + abajo", [("Si", "clip", "c:549:0.2"), ("las", "A", "p:pinterest/36-claves/a/pinterest_19703317115848732.jpg"), ("para", "C", "p:pinterest/36-claves/b/pinterest_55521007903050346_637073082.jpg")]),
    ("Comentá la palabra resistencia y te lo mando por privado.", "vacío", []),
]

# videos grabados de costado (el catálogo dice para qué lado): ffmpeg transpose 2 = 90° antihorario
GIRAR = {95: 2, 102: 2, 99: 2}

# lugares base (x0, y0, x1, y1) en 1080x1920; las frases impares van espejadas y todo se corre ±20 px
LUGARES = {
    "clip": (90, 110, 990, 616),        # 900x506 detrás de la cabeza (la gorra arranca en y ~380)
    "A": (50, 965, 470, 1445),          # 420x480, izquierda desde el mentón
    "C": (650, 1075, 1010, 1475),       # 360x400, derecha, más abajo
    "B": (330, 1215, 720, 1665),        # 390x450, centro, la más baja
    "D": (110, 1300, 450, 1690),        # 340x390, cuarta
    "izq": (40, 985, 370, 1385),        # costados del libro (frase 1)
    "der": (725, 1045, 1040, 1445),
    "cuerpo": (300, 1010, 780, 1570),   # una sola, mediana, sobre el pecho
    "chica": (700, 170, 990, 500),      # arriba al costado de la cabeza
    "r0": (70, 160, 370, 490), "r1": (320, 110, 620, 440), "r2": (580, 170, 880, 490),
    "rafaga": (150, 1010, 520, 1430),   # cada una +80 x, +10 y sobre la anterior
}
SUB = {"x": 540, "base": 925, "cap": 33, "ancho": 860}

# CTA (última frase): la palabra a comentar en mayúsculas con comillas, y bloques nuevos en "resistencia" e "y"
# (antes estaba fijo en render.py; ahora render.py lo lee de acá)
RESALTAR = {"resistencia": "«RESISTENCIA»"}
CORTAR_ANTES = {"resistencia", "y"}
